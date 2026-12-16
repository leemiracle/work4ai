# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/bug-triage/SKILL.md](.agents/skills/bug-triage/SKILL.md)
- [.agents/skills/bug-triage/scripts/push_fix_to_github.py](.agents/skills/bug-triage/scripts/push_fix_to_github.py)
- [.agents/skills/pr-description/SKILL.md](.agents/skills/pr-description/SKILL.md)
- [.claude/skills/bug-triage/SKILL.md](.claude/skills/bug-triage/SKILL.md)
- [.claude/skills/bug-triage/scripts/push_fix_to_github.py](.claude/skills/bug-triage/scripts/push_fix_to_github.py)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DESIGN.md](DESIGN.md)
- [README.md](README.md)
- [backend/internal/adapters/chatdriver/acp/session_setup.go](backend/internal/adapters/chatdriver/acp/session_setup.go)
- [backend/internal/adapters/chatdriver/kimchiacp/driver.go](backend/internal/adapters/chatdriver/kimchiacp/driver.go)
- [backend/internal/adapters/chatdriver/kimchiacp/driver_test.go](backend/internal/adapters/chatdriver/kimchiacp/driver_test.go)
- [backend/internal/adapters/chatdriver/kimchiacp/live_test.go](backend/internal/adapters/chatdriver/kimchiacp/live_test.go)
- [backend/internal/adapters/chatdriver/kimchiacp/version.go](backend/internal/adapters/chatdriver/kimchiacp/version.go)
- [backend/internal/adapters/chatdriver/kimchiacp/version_test.go](backend/internal/adapters/chatdriver/kimchiacp/version_test.go)
- [backend/internal/adapters/chatdriver/nativeacp/driver.go](backend/internal/adapters/chatdriver/nativeacp/driver.go)
- [backend/internal/adapters/chatdriver/registry/registry.go](backend/internal/adapters/chatdriver/registry/registry.go)
- [backend/internal/adapters/chatdriver/registry/registry_test.go](backend/internal/adapters/chatdriver/registry/registry_test.go)
- [docs/README.md](docs/README.md)
- [docs/STATUS.md](docs/STATUS.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/backend-code-structure.md](docs/backend-code-structure.md)
- [docs/documentation-map.md](docs/documentation-map.md)
- [docs/posthog-cost-controls.md](docs/posthog-cost-controls.md)
- [docs/stack.md](docs/stack.md)
- [frontend/tsconfig.json](frontend/tsconfig.json)
- [translations/README.de.md](translations/README.de.md)
- [translations/README.es.md](translations/README.es.md)
- [translations/README.fr.md](translations/README.fr.md)
- [translations/README.ja.md](translations/README.ja.md)
- [translations/README.ko.md](translations/README.ko.md)
- [translations/README.pt-BR.md](translations/README.pt-BR.md)
- [translations/README.zh-CN.md](translations/README.zh-CN.md)

</details>



Orchestrator.inc is a desktop application designed to streamline agent-driven development. It coordinates multiple coding agents over a Git repository, providing a unified workspace for planning, executing, and supervising coding tasks. The system comprises a local Go daemon, an Electron/React user interface, a mobile companion app, and an optional cloud control plane. This page provides a high-level overview of the system, with links to child pages for detailed information on each component.

Orchestrator.inc aims to transform a collection of disconnected terminals, branches, and browser tabs into a shared, live view of a project [README.md:33-35](). It allows developers to assign each coding task its own agent, workspace, and feedback loop, facilitating the planning and delegation of larger outcomes with a project-aware orchestrator [README.md:16-18]().

## System Architecture

The core of Orchestrator.inc consists of a long-running Go backend daemon and an Electron + TypeScript frontend [docs/README.md:3-4](). The backend (`backend/`) supervises coding-agent sessions, manages project and session state, handles terminal streaming, and provides change data capture (CDC) and event infrastructure [docs/README.md:4-6](). The frontend (`frontend/`) acts as a thin supervisor and UI surface, communicating with the daemon through a generated typed client [AGENTS.md:8]().

For a detailed breakdown of the system's components and how a task flows end-to-end, see [System Architecture](#1.2).

### System Overview Diagram

```mermaid
graph TD
    subgraph Frontend["Frontend (Electron + React UI)"]
        FE[Electron + React UI]
        Mobile[Expo + React Native UI]
        CLI[ao CLI]
    end

    subgraph HTTP["HTTP Daemon (127.0.0.1)"]
        Controllers[REST Controllers]
        SSE[SSE Events]
        Terminal[Terminal WebSocket]
    end

    subgraph Core["Core Services"]
        SessionSvc[Session Service]
        ProjectSvc[Project Service]
        PRSvc[PR Service]
        ReviewSvc[Review Service]
        SessionMgr[Session Manager]
        ChatSvc[Chat Service]
        LCM[Lifecycle Manager]
    end

    subgraph Observe["Observation Layer"]
        SCMObserver[SCM Observer]
        Reaper[Runtime Reaper]
    end

    subgraph Storage["Persistence Layer"]
        SQLite[(SQLite DB)]
        CDC[CDC Poller]
        Broadcaster[Event Broadcaster]
    end

    subgraph Adapters["Adapters"]
        AgentAdapter[Agent Adapters]
        RuntimeAdapter[Runtime native PTY / ConPTY / tmux]
        ChatDriver[Native Chat / ACP Drivers]
        WorkspaceAdapter[Git worktree / standalone directory]
        SCMAdapter[SCM GitHub/GitLab]
    end

    FE -->|REST/SSE| Controllers
    Mobile -->|Authenticated LAN REST/SSE| Controllers
    Mobile -->|Authenticated mux| Terminal
    CLI -->|REST| Controllers
    Controllers --> SessionSvc
    Controllers --> ProjectSvc
    Controllers --> PRSvc

    SessionSvc --> SessionMgr
    SessionMgr --> ChatSvc
    SessionMgr --> LCM
    SessionMgr --> AgentAdapter
    SessionMgr --> RuntimeAdapter
    SessionMgr --> WorkspaceAdapter
    ChatSvc --> ChatDriver

    LCM --> SQLite
    LCM --> AgentAdapter

    SCMObserver --> SCMAdapter
    SCMObserver --> SQLite
    SCMObserver --> LCM

    Reaper --> RuntimeAdapter
    Reaper --> SQLite
    Reaper --> LCM

    CDC -->|poll| SQLite
    CDC --> Broadcaster
    Broadcaster --> SSE
```
Sources: [docs/architecture.md:86-159]()

## Backend Daemon

The Go daemon (`backend/`) is responsible for supervising coding agent sessions. It exposes a loopback HTTP daemon with REST controllers, Server-Sent Events (SSE), and a WebSocket for terminal communication [docs/STATUS.md:29-34](). It manages session lifecycle, project configuration, pull requests, and reviews. The daemon uses SQLite for persistent storage and implements a change data capture (CDC) mechanism to broadcast events to connected clients [docs/STATUS.md:31-34]().

For more information on the daemon's components, including its HTTP API, services, storage, and lifecycle management, see [Backend Daemon](#2).

## Desktop Application (Electron)

The desktop application is built with Electron and React, serving as the primary user interface for Orchestrator.inc [AGENTS.md:8](). It supervises the local daemon and provides a rich interactive experience for managing coding agents, projects, and sessions. The Electron app handles daemon supervision, inter-process communication (IPC) with the renderer process, and features like an embedded browser for agent interactions [CLAUDE.md:28-35]().

For details on the Electron app's main process, IPC bridge, embedded browser, and packaging, see [Desktop Application (Electron)](#4).

## Renderer UI

The React-based renderer UI provides the visual interface for Orchestrator.inc. It includes components for the application shell, session views, chat interfaces, settings, and more. The UI interacts with the backend daemon through a generated API client, consuming data via REST and SSE streams [docs/STATUS.md:33-34]().

For a comprehensive look at the React renderer's components, data flow, and internationalization, see [Renderer UI](#5).

## Agent Harness Integrations

Orchestrator.inc integrates with various coding agents, allowing them to execute focused tasks within isolated workspaces [README.md:57-62](). The system provides a flexible architecture for integrating agents through adapters and chat drivers. Supported agents include Claude Code, Codex, Cursor, and many others, each with specific capabilities and interface modes (TUI or Chat) [docs/STATUS.md:71-72]().

For a list of supported agents and details on how they are integrated, see [Agent Harness Integrations](#3).

### Agent Integration Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Prompt"
        "Agent Response"
    end

    subgraph "Code Entity Space"
        subgraph "Frontend (Electron/React)"
            FE_Chat["ChatWorkspace (frontend/src/renderer/components/ChatWorkspace)"]
            FE_Terminal["XtermTerminal (frontend/src/renderer/components/XtermTerminal)"]
        end

        subgraph "Backend Daemon (Go)"
            HTTP_API["HTTP API (backend/internal/httpd/controllers)"]
            SessionMgr["sessionmanager.Manager (backend/internal/service/sessionmanager)"]
            ChatSvc["Chat Service (backend/internal/service/chat)"]
            AgentAdapterRegistry["Agent Adapter Registry (backend/internal/adapters/agent/registry.go)"]
            ChatDriverRegistry["Chat Driver Registry (backend/internal/adapters/chatdriver/registry/registry.go)"]
            SQLite_DB["SQLite DB (backend/internal/storage/sqlite)"]
        end

        subgraph "Agent Harnesses"
            AgentAdapter["ports.Agent interface (backend/internal/ports/agent.go)"]
            ChatDriver["ports.ChatDriver interface (backend/internal/ports/chatdriver.go)"]
            ClaudeCode["Claude Code (backend/internal/adapters/chatdriver/claudeacp)"]
            Codex["Codex (backend/internal/adapters/chatdriver/codex)"]
            Kimchi["Kimchi (backend/internal/adapters/chatdriver/kimchiacp)"]
            UnrealAgent["Unreal Agent (backend/internal/adapters/chatdriver/unreal)"]
            MiMoCode["MiMo Code (backend/internal/adapters/agent/mimocode)"]
        end
    end

    "User Prompt" --> FE_Chat
    FE_Chat --> HTTP_API
    HTTP_API --> ChatSvc
    ChatSvc --> SessionMgr
    SessionMgr --> AgentAdapterRegistry
    SessionMgr --> ChatDriverRegistry

    AgentAdapterRegistry --> AgentAdapter
    ChatDriverRegistry --> ChatDriver

    ChatDriver --> ClaudeCode
    ChatDriver --> Codex
    ChatDriver --> Kimchi
    ChatDriver --> UnrealAgent
    AgentAdapter --> MiMoCode

    ClaudeCode --> "Agent Response"
    Codex --> "Agent Response"
    Kimchi --> "Agent Response"
    UnrealAgent --> "Agent Response"
    MiMoCode --> "Agent Response"

    ChatSvc --> SQLite_DB
    SessionMgr --> SQLite_DB
```
Sources: [backend/internal/adapters/chatdriver/registry/registry.go](), [backend/internal/adapters/chatdriver/registry/registry_test.go](), [backend/internal/adapters/chatdriver/acp/session_setup.go](), [backend/internal/adapters/chatdriver/nativeacp/driver.go](), [backend/internal/adapters/chatdriver/kimchiacp/driver.go](), [backend/internal/adapters/chatdriver/kimchiacp/driver_test.go](), [backend/internal/adapters/chatdriver/kimchiacp/version.go](), [backend/internal/adapters/chatdriver/kimchiacp/version_test.go](), [docs/STATUS.md:71-72]()

## Shared Packages

The monorepo includes shared packages that are utilized across different parts of the application. These include UI components, cloud client libraries, and the mobile companion app.

For more information on shared components, see [Shared Packages](#6).

## AO Cloud

Orchestrator.inc offers an optional hosted control plane and remote workers, referred to as AO Cloud. This cloud service provides additional capabilities for managing agents and projects in a distributed environment.

For details on the cloud control plane, client integration, and deployment, see [AO Cloud](#7).

## Cross-Cutting Concerns

This section covers aspects that span across the entire codebase, including telemetry, CI/CD pipelines, testing strategies, and documentation.

For more information on these cross-cutting concerns, see [Cross-Cutting Concerns](#8).

## Getting Started & Development Setup

To get started with Orchestrator.inc, you can download the latest desktop app for your platform [README.md:39-48](). The desktop app automatically runs the local daemon, so no separate CLI setup is required for basic usage [README.md:53](). For development, the repository is structured with `backend/` for the Go daemon, `frontend/` for the Electron/React UI, and `docs/` for documentation [AGENTS.md:6-9]().

For detailed instructions on cloning the repository, setting up prerequisites, running the daemon and desktop app, understanding the repository layout, and contributing to documentation and agent skills, see [Getting Started & Development Setup](#1.1).

Sources: [README.md:39-48](), [README.md:53](), [AGENTS.md:6-9]()

---

# Page: Getting Started & Development Setup

# Getting Started & Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/bug-triage/SKILL.md](.agents/skills/bug-triage/SKILL.md)
- [.agents/skills/bug-triage/scripts/push_fix_to_github.py](.agents/skills/bug-triage/scripts/push_fix_to_github.py)
- [.agents/skills/pr-description/SKILL.md](.agents/skills/pr-description/SKILL.md)
- [.claude/skills/bug-triage/SKILL.md](.claude/skills/bug-triage/SKILL.md)
- [.claude/skills/bug-triage/scripts/push_fix_to_github.py](.claude/skills/bug-triage/scripts/push_fix_to_github.py)
- [.github/workflows/gitleaks.yml](.github/workflows/gitleaks.yml)
- [.github/workflows/go.yml](.github/workflows/go.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DESIGN.md](DESIGN.md)
- [backend/internal/storage/sqlite/sqlc_config_test.go](backend/internal/storage/sqlite/sqlc_config_test.go)
- [cloud/Dockerfile](cloud/Dockerfile)
- [cloud/test/expat-buffer-bounds.c](cloud/test/expat-buffer-bounds.c)
- [docs/README.md](docs/README.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/backend-code-structure.md](docs/backend-code-structure.md)
- [docs/development.md](docs/development.md)
- [docs/documentation-map.md](docs/documentation-map.md)
- [docs/posthog-cost-controls.md](docs/posthog-cost-controls.md)
- [docs/stack.md](docs/stack.md)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/tsconfig.json](frontend/tsconfig.json)
- [package.json](package.json)

</details>



This page provides a comprehensive technical guide to help you clone the Agent Orchestrator repository, install prerequisites, run the backend daemon and desktop app, understand the repository layout, and contribute effectively by following the coding conventions, development workflow, and using agent skills. It covers essential commands, build steps, and system layout to enable smooth local development and debugging.

---

## 1. Cloning the Repository

Clone the official Agent Orchestrator repository from GitHub:

```bash
git clone https://github.com/Untrivial-ai/agent-orchestrator.git
cd agent-orchestrator
npm ci
```

This installs all dependencies for the frontend and prepares your environment for development.

**Notes:**

- The recommended default branch is `main`.
- Use `git worktree` for isolated experimental or feature branches when running the desktop app to avoid conflicts with your main tree state.
- Keep your public data and build artifacts separated by configuring the data directory environment variable (`AO_DATA_DIR`) when running tests or forks.

Sources: [docs/development.md:49-53](), [AGENTS.md:50-61]()

---

## 2. Prerequisites

For running and building Agent Orchestrator from source you need:

| Tool       | Minimum Version | Notes                                             |
|------------|-----------------|---------------------------------------------------|
| Go         | 1.27.1          | Use `go version`; install from https://go.dev/dl/|
| Node.js    | 24              | Use `node --version`; install from nodejs.org     |
| npm        | 10              | Comes bundled with Node.js                         |
| git        | Latest          | Required for worktree creation and agent lifecycle|
| Optional: Nix | Any          | For development shell environment (`nix develop`) |

Additional runtime prerequisites:

- A running agent CLI such as Claude Code, Codex, or Aider (setup via https://docs.orchestrator.inc/installation)
- On macOS, install and configure tmux (or use the bundled build). Native PTY hosts are preferred, tmux fallback is supported.

Sources: [docs/development.md:5-24]()

---

## 3. Running the Backend Daemon

The backend is a long-running Go service exposing a local HTTP API. To build and run:

```bash
cd backend
go build ./...
go run ./cmd/ao daemon
```

This starts the daemon listening on `127.0.0.1` with REST endpoints, event streams, and terminal multiplexing support.

You can explore commands by running:

```bash
go run ./cmd/ao --help
```

and check status during operation with:

```bash
go run ./cmd/ao status
```

**Testing and Linting**

Run backend tests with:

```bash
go test ./...              # all tests
go test -race ./...        # with race detection
go test -v ./internal/cli/ # specific package tests
```

Lint with:

```bash
npm run lint
```

Sources: [docs/development.md:100-135](), [AGENTS.md:27-34]()

---

## 4. Running the Desktop Application (Electron + React)

The desktop app gives a full UI built with Electron (main process + renderer).

### Setup

From the repository root:

```bash
cd frontend
npm install
```

### Development Mode

Start Electron app in dev mode with hot reload:

```bash
npm run dev
```

For renderer-only rapid iteration (no Electron):

```bash
npm run dev:web
```

### Build and Packaging

To build distributables for your platform:

```bash
npm run package
```

To create platform-specific packages (requires packaging tools like `rpm`, `rpmbuild`, or native packaging toolchain):

```bash
npm run make
```

### Running a Lab Environment

Use isolated worktrees to run an experimental/development desktop lab without corrupting user data:

```bash
git worktree add /tmp/ao-lab <branch>
cd /tmp/ao-lab/frontend
npm ci
npm run build:daemon -- --dev
AO_DATA_DIR=/tmp/ao-lab-data ./node_modules/.bin/electron-forge start
```

- Always run a fresh `npm ci` to avoid hooking to unrelated node_modules directories.
- Use `AO_DATA_DIR` to isolate runtime data.
- If Electron window is blank, enable renderer logs with `ELECTRON_ENABLE_LOGGING=1`.
- Terminate lingering Electron processes explicitly (`pkill -f electron-forge` may not suffice).
- Dynamic imports like `mermaid` are lazy-loaded and may only log warnings.

Sources: [AGENTS.md:46-63](), [frontend/package.json:15-37]()

---

## 5. Repository Layout and Key Code Areas

The repo is laid out to separate backend, frontend, documentation, and shared packages clearly:

```
agent-orchestrator/
├── backend/              # Go daemon, services, CLI, HTTP controllers, storage
│   ├── cmd/ao/           # CLI entrypoints
│   ├── internal/         # Core implementation code
│   │   ├── cli/          # CLI commands
│   │   ├── httpd/        # HTTP API controllers & middleware
│   │   ├── service/      # Business logic services
│   │   ├── domain/       # Domain models and types
│   │   ├── ports/        # Interface definitions for adapters and drivers
│   │   └── storage/      # SQLite schema, migrations, query code
│   └── go.mod
├── frontend/             # Electron + React desktop app
│   ├── src/
│   │   ├── main.ts       # Electron main process bootstrap and supervision
│   │   ├── preload.ts    # Electron preload scripts for IPC bridge
│   │   └── renderer/     # React app UI source
│   ├── e2e/              # Playwright UI end-to-end tests
│   └── package.json
├── packages/             # Shared packages, mobile app, legacy CLI wrapper
│   ├── mobile/           # Expo + React Native mobile companion app
│   └── product-ui/       # Shared React UI components
├── docs/                 # Documentation and architecture notes
│   ├── README.md
│   ├── development.md
│   ├── architecture.md
│   ├── AGENTS.md
│   └── CONTRIBUTING.md
├── .github/              # GitHub Actions CI pipelines
├── .gitignore
└── package.json          # Root npm scripts and tooling
```

Sources: [docs/development.md:24-45](), [AGENTS.md:5-11](), [docs/README.md:2-33]()

---

## 6. Building and Testing Frontend

From `frontend/` directory:

- Run tests with `npm run test` (Vitest unit tests).
- Run browser-based E2E tests with `npm run test:e2e` (Playwright).
- Typecheck TS code using `npm run typecheck`.
- Build the frontend for production with `npm run package`.

For quick UI iteration without Electron, use `npm run dev:web`.

Frontend is an Electron app bundling React + TypeScript, using modern libraries such as TailwindCSS, React Query, and Codemirror for code editing.

Sources: [frontend/package.json:15-37](), [docs/development.md:145-194]()

---

## 7. Contributing to the Project

### Where to Start

- Join the Discord community (invite link in [CONTRIBUTING.md](CONTRIBUTING.md))
- Read `AGENTS.md` for operational guidance, repo layout, hard coding conventions, and command workflows.
- Follow branch and commit message conventions: branch from `main`, use conventional commit tags (`feat`, `fix`, `docs`, etc.), keep changes isolated.

### Workflow

```bash
git checkout -b ao/my-feature-branch origin/main
# Make incremental commits
git add <files>
git commit -m "feat: add new session manager feature"
# Rebase on main frequently
git fetch origin
git rebase origin/main
git push origin ao/my-feature-branch
```

Open a PR with a clear description linking relevant issues and tests.

### Coding Guidelines

- Backend CLI commands live in `backend/internal/cli/*.go`
- HTTP API controllers are in `backend/internal/httpd/controllers`
- Business logic in `backend/internal/service`
- Domain types in `backend/internal/domain`
- Use typed DTOs and avoid leaking HTTP layer types into CLI directly.
- Preserve atomic commits with explanatory messages including footers like `Signed-off-by`.

### Agent Skills

- Agent skills live outside the main repo source in `.agents/skills`
- Use skills like `.agents/skills/bug-triage` to automate issue triage or testing.
- Keep skills curated and separate from core repo state.

Sources: [CONTRIBUTING.md:1-70](), [AGENTS.md:1-98](), [.agents/skills/bug-triage/SKILL.md]()

---

## 8. Key Development Commands Summary

| Command                     | Description                               | Location        |
|-----------------------------|-------------------------------------------|-----------------|
| `npm ci`                    | Install frontend dependencies              | repo root/front |
| `cd backend && go build ./...` | Build backend daemon                      | backend         |
| `cd backend && go run ./cmd/ao daemon` | Run backend daemon                 | backend         |
| `cd backend && go test ./...`| Run backend tests                           | backend         |
| `npm run lint`              | Lint backend Go code                        | repo root       |
| `cd frontend && npm run dev`| Launch Electron + React desktop app         | frontend        |
| `cd frontend && npm run dev:web` | Run frontend React UI without Electron  | frontend        |
| `cd frontend && npm run test`| Run frontend unit tests                      | frontend        |
| `cd frontend && npm run package`| Build frontend distributable               | frontend        |
| `npm run sqlc`              | Generate Go SQL code from queries           | repo root       |
| `npm run api`               | Generate OpenAPI spec + frontend types      | repo root       |

Sources: [docs/development.md:17-210](), [AGENTS.md:14-43](), [frontend/package.json:15-37]()

---

## 9. Data Flow Overview: Backend Daemon to Frontend Desktop

The system is composed of a long-running backend daemon and a rich UI desktop app communicating over a loopback HTTP REST API with Supplementary SSE event streams and WebSocket terminals.

### Backend Daemon

- Implemented in Go (`backend/internal/`).
- Exposes HTTP API controllers managing sessions, projects, PRs, review data via REST.
- Handles session manager lifecycle, agent adapters, runtime multiplexing, and storage (SQLite).
- Emits event streams for frontend sync.
- Contains core services: SessionService, ProjectService, ReviewService.

### Frontend App (Electron + React)

- Main process launches and supervises the backend daemon.
- Provides a preload IPC bridge exposing typed API clients.
- Renderer React UI consumes typed auto-generated APIs.
- Supports advanced UI components: sessions board, terminal UI, chat workspace, settings.
- Connects to backend via secure loopback REST + SSE + WebSockets.

```mermaid
flowchart LR
    subgraph BackendDaemon
        direction TB
        HTTPD[HTTP API Controller Layer]
        Services[Services (Session, Project, Review)]
        SessionMgr[Session Manager]
        Storage[SQLite Storage Layer]
        Adapters[Agent & Runtime Adapters]
    end
    subgraph FrontendApp
        direction TB
        MainProc[Electron Main Process]
        PreloadIPC[Preload IPC Bridge]
        Renderer[React Renderer UI]
    end
    subgraph Network["Loopback Interface (127.0.0.1)"]
        HTTPAPI["REST / SSE / WS"]
    end

    BackendDaemon -->|Expose| HTTPAPI
    HTTPAPI --> |Consume| FrontendApp
    FrontendApp --> |Invoke| HTTPAPI
```

Sources: [docs/architecture.md:87-159](), [docs/development.md:109-230](), [AGENTS.md:76-88]()

---

## 10. Natural Language Systems to Code Entity Mapping

This diagram links conceptual system parts and user-facing terms to their corresponding code entities, making it easier to search, debug, and develop.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A1["Agent Sessions"]
        A2["Projects & Workspaces"]
        A3["PR Reviews"]
        A4["Terminals / Runtimes"]
        A5["Desktop App UI"]
        A6["Mobile Companion"]
    end

    subgraph CodeEntitySpace
        B1["backend/internal/session_manager.Manager"]
        B2["backend/internal/service/ProjectService"]
        B3["backend/internal/service/ReviewService"]
        B4["backend/internal/adapters/runtime.*"]
        B5["frontend/src/renderer/components/"]
        B6["packages/mobile/"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
    A5 --> B5
    A6 --> B6
```

Sources: [docs/architecture.md:3-80](), [AGENTS.md:7-20](), [docs/development.md:24-45]()

---

## 11. Agent Skills and Contribution Docs

### Agent Skills

- Custom code for automating and enhancing agent behavior.
- Live in the `.agents/skills/` directory.
- Example: `.agents/skills/bug-triage/SKILL.md` provides a framework for agent-driven bug triage question workflows.
- Keep them separate from main source code; skills adjust agent prompts and assist with issue triage, PR descriptions, testing, and more.

### Contribution Docs

- The repo includes `docs/` with key technical documents:
  - `architecture.md` – Detailed backend architectures, lifecycle.
  - `development.md` – Setup and build instructions.
  - `AGENTS.md` – Operational policies, repo layout, coding conventions.
  - `CONTRIBUTING.md` – How to contribute code and docs.
  - `README.md` – Introductory overview and references.
- Contribution guidelines emphasize small atomic commits, clear commit messages, sync via Discord for scope clarification, and proper issue triage via agent-assisted bug triage skill.

Sources: [CONTRIBUTING.md:1-70](), [.agents/skills/bug-triage/SKILL.md](), [docs/README.md:3-39](), [AGENTS.md:2-75]()

---

# Summary

This getting started guide has covered:

- Cloning and installing dependencies.
- Backend and frontend build, run, and test commands.
- Key repo layout and code organization details.
- Development workflows including branch strategy and conventions.
- How to run and debug the desktop Electron app alongside the backend daemon.
- High-level data flow between backend REST API and frontend React UI.
- Mapping of user concepts to core code entities.
- Agent skills and contribution guidance.

Following these instructions and understanding the repo layout allows effective contribution to the Agent Orchestrator, building a complex desktop and backend system coordinating multiple coding AI agents in a project-centric workflow.

---

_Sources:_

- [docs/development.md:1-210]()
- [AGENTS.md:1-98]()
- [CONTRIBUTING.md:1-70]()
- [docs/architecture.md:1-159]()
- [docs/README.md:1-45]()
- [frontend/package.json:1-142]()
- [.gitignore:1-105]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/bug-triage/SKILL.md](.agents/skills/bug-triage/SKILL.md)
- [.agents/skills/bug-triage/scripts/push_fix_to_github.py](.agents/skills/bug-triage/scripts/push_fix_to_github.py)
- [.agents/skills/pr-description/SKILL.md](.agents/skills/pr-description/SKILL.md)
- [.claude/skills/bug-triage/SKILL.md](.claude/skills/bug-triage/SKILL.md)
- [.claude/skills/bug-triage/scripts/push_fix_to_github.py](.claude/skills/bug-triage/scripts/push_fix_to_github.py)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DESIGN.md](DESIGN.md)
- [backend/internal/daemon/daemon.go](backend/internal/daemon/daemon.go)
- [backend/internal/daemon/lifecycle_wiring.go](backend/internal/daemon/lifecycle_wiring.go)
- [backend/internal/daemon/wiring_test.go](backend/internal/daemon/wiring_test.go)
- [backend/internal/httpd/apispec/openapi.yaml](backend/internal/httpd/apispec/openapi.yaml)
- [backend/internal/httpd/apispec/specgen/build.go](backend/internal/httpd/apispec/specgen/build.go)
- [backend/internal/httpd/controllers/dto.go](backend/internal/httpd/controllers/dto.go)
- [backend/internal/httpd/controllers/sessions.go](backend/internal/httpd/controllers/sessions.go)
- [backend/internal/httpd/controllers/sessions_test.go](backend/internal/httpd/controllers/sessions_test.go)
- [backend/internal/service/session/service.go](backend/internal/service/session/service.go)
- [backend/internal/service/session/service_test.go](backend/internal/service/session/service_test.go)
- [backend/internal/service/session/workspace_files.go](backend/internal/service/session/workspace_files.go)
- [backend/internal/session_manager/manager.go](backend/internal/session_manager/manager.go)
- [backend/internal/session_manager/manager_test.go](backend/internal/session_manager/manager_test.go)
- [docs/README.md](docs/README.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/backend-code-structure.md](docs/backend-code-structure.md)
- [docs/documentation-map.md](docs/documentation-map.md)
- [docs/posthog-cost-controls.md](docs/posthog-cost-controls.md)
- [docs/stack.md](docs/stack.md)
- [frontend/e2e/support/fake-bridge.ts](frontend/e2e/support/fake-bridge.ts)
- [frontend/src/api/schema.ts](frontend/src/api/schema.ts)
- [frontend/src/main.ts](frontend/src/main.ts)
- [frontend/src/main/browser-view-host.test.ts](frontend/src/main/browser-view-host.test.ts)
- [frontend/src/main/browser-view-host.ts](frontend/src/main/browser-view-host.ts)
- [frontend/src/preload.ts](frontend/src/preload.ts)
- [frontend/src/renderer/components/BrowserPanel.test.tsx](frontend/src/renderer/components/BrowserPanel.test.tsx)
- [frontend/src/renderer/components/BrowserPanel.tsx](frontend/src/renderer/components/BrowserPanel.tsx)
- [frontend/src/renderer/hooks/useBrowserView.test.tsx](frontend/src/renderer/hooks/useBrowserView.test.tsx)
- [frontend/src/renderer/hooks/useBrowserView.ts](frontend/src/renderer/hooks/useBrowserView.ts)
- [frontend/src/renderer/hooks/useSessionWorkspaceFiles.test.ts](frontend/src/renderer/hooks/useSessionWorkspaceFiles.test.ts)
- [frontend/src/renderer/hooks/useSessionWorkspaceFiles.ts](frontend/src/renderer/hooks/useSessionWorkspaceFiles.ts)
- [frontend/src/renderer/lib/bridge.ts](frontend/src/renderer/lib/bridge.ts)
- [frontend/src/renderer/test/setup.ts](frontend/src/renderer/test/setup.ts)
- [frontend/tsconfig.json](frontend/tsconfig.json)

</details>



This page provides a high-level overview of the Agent Orchestrator (AO) system architecture, detailing its main components, their interactions, and how a task progresses from initiation to completion.

## High-Level Topology

The Agent Orchestrator is a desktop application that coordinates multiple coding agents. Its architecture is composed of several key components:

*   **Electron Desktop Application**: This is the user-facing application, split into a main process and a renderer process.
*   **Go Daemon**: A local backend service that handles core logic, persistent storage, and agent orchestration.
*   **Agent Adapters**: Integrations that allow the daemon to communicate with various coding agents.
*   **Cloud Control Plane (Optional)**: A remote service for advanced features and remote workers.
*   **Mobile Bridge**: Enables interaction with a mobile companion application.

The following diagram illustrates the high-level topology of these components:

```mermaid
graph TD
    subgraph "Electron Desktop Application"
        R[Renderer Process (React UI)]
        M[Main Process (Electron)]
    end

    subgraph "Local Machine"
        M -- IPC --> R
        M -- "Supervises & Communicates via HTTP" --> D(Go Daemon)
        D -- "HTTP API" <--> R
        D -- "Reads/Writes" <--> S(SQLite Database)
        D -- "Communicates with" --> AA(Agent Adapters)
        D -- "Communicates with" --> MB(Mobile Bridge)
    end

    subgraph "Cloud Services (Optional)"
        CCP(Cloud Control Plane)
    end

    AA -- "Agent-specific APIs" <--> ExternalAgents[External Coding Agents]
    D -- "Cloud Client" <--> CCP
    MB -- "Network" <--> MobileApp[Mobile Companion App]

    style R fill:#e0f2f7,stroke:#333,stroke-width:2px
    style M fill:#e0f2f7,stroke:#333,stroke-width:2px
    style D fill:#fff3e0,stroke:#333,stroke-width:2px
    style S fill:#fff3e0,stroke:#333,stroke-width:2px
    style AA fill:#f3e0ff,stroke:#333,stroke-width:2px
    style MB fill:#e6ffe6,stroke:#333,stroke-width:2px
    style CCP fill:#ffe0e0,stroke:#333,stroke-width:2px
    style ExternalAgents fill:#f0f0f0,stroke:#333,stroke-width:2px
    style MobileApp fill:#f0f0f0,stroke:#333,stroke-width:2px
```
Title: High-Level System Topology
Sources: [frontend/src/main.ts:1-3042](), [backend/internal/daemon/daemon.go:1-144]()

### Electron Desktop Application

The Electron application serves as the primary user interface. It is divided into two main processes:

*   **Main Process**: This is the Node.js environment that controls the lifecycle of the Electron application. It manages native OS interactions, window creation, and supervises the Go daemon. It also provides an IPC bridge for the renderer process to communicate with native features and the daemon. [frontend/src/main.ts:1-3042]()
*   **Renderer Process**: This is a Chromium browser environment that renders the React-based user interface. It interacts with the main process via IPC and communicates with the Go daemon's HTTP API to fetch and send data. [frontend/src/renderer/components/BrowserPanel.tsx:1-168]()

### Go Daemon

The Go daemon is the core backend service running locally on the user's machine. It is responsible for:

*   **HTTP API**: Exposes a RESTful API for the Electron renderer process and other clients to interact with. This API is defined by an OpenAPI specification. [backend/internal/httpd/apispec/openapi.yaml:1-220](), [frontend/src/api/schema.ts:1-228]()
*   **SQLite Database**: Provides persistent storage for session data, project configurations, agent settings, and other application-related information.
*   **Session Manager**: Manages the lifecycle of coding sessions, including spawning, restoring, and terminating agent processes. [backend/internal/session_manager/manager.go:1-117]()
*   **Agent Adapters**: Interfaces with various external coding agents, translating generic commands into agent-specific API calls.
*   **Services**: A collection of Go services that implement the business logic for different domains like chat, projects, SCM, and system checks. [backend/internal/daemon/daemon.go:52-70]()

### Agent Adapters

Agent adapters are crucial for integrating different coding agents into the Orchestrator. They implement the `ports.Agent` interface and handle agent-specific authentication, model cataloging, and interaction protocols. [backend/internal/session_manager/manager.go:49-52]()

### Cloud Control Plane (Optional)

The optional cloud control plane provides advanced features such as remote worker orchestration and GitHub App integration. The local daemon can connect to this cloud service to extend its capabilities.

### Mobile Bridge

The mobile bridge facilitates communication with a companion mobile application, allowing users to interact with their coding sessions from a mobile device. [backend/internal/mobilebridge/mobilebridge.go]()

## Task Flow End-to-End

This section describes the journey of a task from user initiation in the Electron UI to execution by a coding agent and back.

### 1. User Initiates a Task

1.  **UI Interaction**: The user interacts with the React UI in the Electron renderer process to create a new task or select an existing one. This might involve providing a natural language prompt or selecting a project.
2.  **API Call**: The renderer process makes an HTTP API call to the local Go daemon, typically to an endpoint like `/api/v1/sessions` to create a new session or `/api/v1/sessions/{id}/messages` to send a message to an existing session. [frontend/src/api/schema.ts:1-228]()

### 2. Daemon Processes the Request

1.  **HTTP Controller**: The Go daemon's HTTP server receives the request. A controller (e.g., `sessions.go` for session-related requests) handles the incoming data. [backend/internal/httpd/controllers/sessions.go]()
2.  **Service Layer**: The controller delegates the request to the appropriate service, such as `sessionsvc.Service` for session management. [backend/internal/httpd/controllers/dto.go:16-17]()
3.  **Session Manager**: For task execution, the `sessionmanager.Manager` is invoked. It is responsible for:
    *   **Session Creation/Restoration**: If it's a new task, a new session record is created in the SQLite database. If it's an existing task, the session state is retrieved. [backend/internal/session_manager/manager_test.go:96-105]()
    *   **Agent Selection**: Determines which agent adapter to use based on the task configuration. [backend/internal/session_manager/manager.go:49-52]()
    *   **Workspace Preparation**: Sets up the necessary Git worktree or scratch workspace for the agent.
    *   **Prompt Assembly**: Constructs the initial prompt for the agent, potentially injecting skill assets.
    *   **Agent Launch**: Spawns the selected agent process.

### 3. Agent Execution

1.  **Agent Adapter**: The `sessionmanager.Manager` uses the chosen agent adapter (e.g., `claudecodeagent`, `codexagent`) to communicate with the external coding agent. [backend/internal/daemon/daemon.go:23-24]()
2.  **Agent Interaction**: The adapter sends the task prompt to the agent and receives responses. This interaction might involve multiple turns of conversation or code generation.
3.  **Runtime Environment**: Agents operate within a controlled runtime environment, potentially using tools like `tmux` for terminal management.

### 4. Feedback and Updates

1.  **Agent Reports**: As the agent works, it sends reports back to the daemon, indicating progress, status changes (e.g., `checkpoint`, `needs_input`, `stuck`, `done`), or generated outputs. These reports are structured and attributed to a session. [backend/internal/httpd/controllers/dto.go:27-33]()
2.  **Daemon Storage**: The daemon stores these reports and updates the session record in the SQLite database.
3.  **Real-time Updates**: The daemon pushes updates to the Electron renderer process via Server-Sent Events (SSE) or other real-time mechanisms, allowing the UI to reflect the agent's progress.
4.  **Browser Integration**: If the agent needs to interact with a web browser (e.g., for research or testing), the daemon's `browsersvc` interacts with the Electron main process's `BrowserViewHost` to control an embedded browser. [frontend/src/main/browser-view-host.ts:1-175]()

### 5. User Review and Iteration

1.  **UI Display**: The Electron UI displays the agent's progress, outputs, and any requests for user input. This might include code diffs, terminal output, or browser views. [frontend/src/renderer/components/BrowserPanel.tsx:1-168]()
2.  **User Input**: The user can provide further instructions, approve changes, or request modifications through the UI.
3.  **Loop Continuation**: This user input is sent back to the daemon, initiating another cycle of agent execution until the task is complete.

### End-to-End Task Flow Diagram

```mermaid
sequenceDiagram
    actor User
    participant R as "Electron Renderer (React UI)"
    participant M as "Electron Main Process"
    participant D as "Go Daemon"
    participant S as "SQLite DB"
    participant AA as "Agent Adapter"
    participant EA as "External Coding Agent"
    participant EB as "Embedded Browser"

    User->>R: Initiates Task (e.g., "Fix bug in X")
    R->>D: POST /api/v1/sessions (Create Session)
    activate D
    D->>S: Create SessionRecord
    S-->>D: SessionID
    D->>D: Select Agent Adapter (AA)
    D->>D: Prepare Workspace (Git Worktree)
    D->>D: Assemble Prompt
    D->>AA: Launch Agent Process
    activate AA
    AA->>EA: Send Prompt
    activate EA
    EA-->>AA: Agent Response (e.g., code changes, questions)
    AA-->>D: Report Progress/Output
    D->>S: Update SessionRecord, Store Reports
    D-->>R: SSE: Session Updates (e.g., new message, file changes)
    deactivate D
    R->>User: Displays Agent Progress/Output

    alt Agent Needs Browser Interaction
        EA->>AA: Request Browser Action (e.g., "Go to docs.example.com")
        AA->>D: Request Browser Navigation
        activate D
        D->>M: IPC: Navigate BrowserView
        activate M
        M->>EB: Navigate to URL
        activate EB
        EB-->>M: Page Loaded Event
        M-->>D: IPC: Browser State Update
        deactivate M
        D-->>R: SSE: Browser State Update
        deactivate D
        R->>User: Displays Embedded Browser
        User->>R: Interacts with Browser (e.g., clicks link)
        R->>M: IPC: Browser Action
        M->>EB: Perform Action
        EB-->>M: Action Result
        M-->>D: IPC: Browser State Update
        D-->>R: SSE: Browser State Update
    end

    User->>R: Provides Feedback/New Instruction
    R->>D: POST /api/v1/sessions/{id}/messages (Send Message)
    activate D
    D->>S: Store Message
    D->>AA: Send Message to Agent
    AA->>EA: Send Message
    EA-->>AA: Agent Response
    AA-->>D: Report Progress/Output
    D->>S: Update SessionRecord, Store Reports
    D-->>R: SSE: Session Updates
    deactivate D

    User->>R: Marks Task Complete
    R->>D: POST /api/v1/sessions/{id}/terminate
    activate D
    D->>AA: Terminate Agent Process
    AA-->>D: Agent Terminated
    D->>S: Mark Session as Terminated
    D-->>R: SSE: Session Terminated
    deactivate D
    deactivate AA
    deactivate EA
    deactivate EB
```
Title: End-to-End Task Flow
Sources: [frontend/src/main.ts:1-3042](), [backend/internal/daemon/daemon.go:1-144](), [backend/internal/session_manager/manager.go:1-117](), [backend/internal/session_manager/manager_test.go:96-105](), [backend/internal/httpd/controllers/sessions.go]()

Sources: [backend/internal/daemon/daemon.go:1-144](), [backend/internal/httpd/apispec/openapi.yaml:1-220](), [backend/internal/httpd/controllers/dto.go:16-17](), [backend/internal/httpd/controllers/dto.go:27-33](), [backend/internal/httpd/controllers/sessions.go](), [backend/internal/session_manager/manager.go:1-117](), [backend/internal/session_manager/manager_test.go:96-105](), [frontend/src/api/schema.ts:1-228](), [frontend/src/main.ts:1-3042](), [frontend/src/main/browser-view-host.ts:1-175](), [frontend/src/renderer/components/BrowserPanel.tsx:1-168]()

---

# Page: Backend Daemon

# Backend Daemon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/go.mod](backend/go.mod)
- [backend/go.sum](backend/go.sum)
- [backend/internal/config/config.go](backend/internal/config/config.go)
- [backend/internal/config/config_test.go](backend/internal/config/config_test.go)
- [backend/internal/daemon/tracker_intake_wiring.go](backend/internal/daemon/tracker_intake_wiring.go)
- [backend/internal/httpd/log.go](backend/internal/httpd/log.go)
- [backend/internal/httpd/log_test.go](backend/internal/httpd/log_test.go)
- [backend/internal/httpd/recover.go](backend/internal/httpd/recover.go)
- [backend/internal/httpd/server.go](backend/internal/httpd/server.go)
- [backend/internal/httpd/server_test.go](backend/internal/httpd/server_test.go)
- [backend/internal/runfile/rename_windows.go](backend/internal/runfile/rename_windows.go)
- [backend/internal/runfile/runfile.go](backend/internal/runfile/runfile.go)
- [backend/internal/runfile/runfile_test.go](backend/internal/runfile/runfile_test.go)
- [backend/internal/service/systeminstall/agentplans.go](backend/internal/service/systeminstall/agentplans.go)
- [backend/internal/service/systeminstall/agentplans_test.go](backend/internal/service/systeminstall/agentplans_test.go)
- [backend/internal/service/systeminstall/systeminstall.go](backend/internal/service/systeminstall/systeminstall.go)
- [backend/internal/service/systeminstall/systeminstall_test.go](backend/internal/service/systeminstall/systeminstall_test.go)
- [backend/internal/workspacewatch/descriptors_test.go](backend/internal/workspacewatch/descriptors_test.go)
- [backend/main.go](backend/main.go)
- [frontend/src/docs/content/configuration/index.mdx](frontend/src/docs/content/configuration/index.mdx)
- [frontend/src/docs/content/configuration/projects.mdx](frontend/src/docs/content/configuration/projects.mdx)
- [frontend/src/docs/content/plugins/index.mdx](frontend/src/docs/content/plugins/index.mdx)
- [frontend/src/docs/content/plugins/trackers/github.mdx](frontend/src/docs/content/plugins/trackers/github.mdx)
- [frontend/src/docs/content/plugins/trackers/index.mdx](frontend/src/docs/content/plugins/trackers/index.mdx)
- [frontend/src/main/daemon-owner.test.ts](frontend/src/main/daemon-owner.test.ts)
- [frontend/src/main/daemon-owner.ts](frontend/src/main/daemon-owner.ts)
- [frontend/src/shared/daemon-attach.test.ts](frontend/src/shared/daemon-attach.test.ts)
- [frontend/src/shared/daemon-attach.ts](frontend/src/shared/daemon-attach.ts)
- [frontend/src/shared/daemon-discovery.test.ts](frontend/src/shared/daemon-discovery.test.ts)
- [frontend/src/shared/daemon-discovery.ts](frontend/src/shared/daemon-discovery.ts)
- [frontend/src/shared/daemon-launch.test.ts](frontend/src/shared/daemon-launch.test.ts)
- [frontend/src/shared/daemon-launch.ts](frontend/src/shared/daemon-launch.ts)

</details>



This section provides a high-level overview of the Backend Daemon, a core Go service forming the local backend for the Orchestrator.inc desktop and mobile applications. The daemon exposes an HTTP API to local clients, manages session lifecycles, coordinates storage, and orchestrates internal domain logic and services. It acts as a loopback-only sidecar, binding exclusively to 127.0.0.1 or localhost for security and access control.

The purpose of this page is to introduce the major subsystems and architectural roles of the daemon, serving as a parent entry point linking to detailed child pages covering HTTP API routing, session management, storage design, chat and project services, source control observer, terminal multiplexing, CLI interface, and integration with agent adapters.

---

## Daemon Purpose and Scope

The daemon is responsible for:

- **HTTP API Server:** Provides RESTful and websocket endpoints consumed by Electron/React UI, mobile companion, and CLI, handling requests related to sessions, projects, chats, reviews, terminals, installation, and lifecycle control.

- **Domain & Services Coordination:** Implements business logic of session lifecycle, project/workspace modeling, source control integration, agent switching, and system prerequisite installation.

- **Storage Management:** Encapsulates durable state persistence using SQLite (via sqlc-generated queries), including migration/versioning workflows and domain entities representing sessions, reviews, PRs, usage records, and terminals.

- **Lifecycle & Supervision:** Manages controlled startup, graceful shutdown, inactivity and signal monitoring, and interaction with the supervising Electron process.

- **Security & Environment:** Runs as a loopback-local trusted service, consuming configuration from environment variables with sane defaults and validating settings for agent compatibility and telemetry.

The daemon anchors the local developer workflow by coordinating agent adapters, worktrees, and terminals, exposing a robust HTTP API, and managing session state for multi-agent orchestration.

---

## Process Lifecycle and Configuration

The daemon is started either standalone (e.g., `go run .` in development) or via the `ao` CLI. Its main entrypoint is in `backend/main.go`, which delegates to the daemon package entry `daemon.Run()` [backend/main.go:1-18](). 

At startup, it loads immutable configuration via `internal/config`:

- Binds the HTTP server to a loopback address (`127.0.0.1`) at a configured port (default 3001). 
- Applies request and shutdown timeouts.
- Controls telemetry (events, remote PostHog reporting).
- Validates agent adapter selection (`AO_AGENT`) for compatibility.
- Sets paths for persistent storage (`AO_DATA_DIR`) and a handshake file (`running.json`) used by the desktop supervisor to discover and manage the daemon process [backend/internal/config/config.go:1-149]().

The daemon is designed to refuse to bind publicly and to protect itself by only permitting local connections, preserving the user’s security boundary.

---

## HTTP API Server

The daemon embeds an HTTP server that multiplexes multiple API surfaces:

- REST API handlers (JSON, OpenAPI-based)
- Health probes for readiness and liveness
- Terminal multiplexing via a custom /mux protocol
- Control routes for shutdown and agent management

This HTTP server is implemented in the `internal/httpd` package, particularly the `Server` struct in `server.go`. `Server` encapsulates listen binding, lifecycle management, and serves a chi router configured with all endpoint handlers and middleware [backend/internal/httpd/server.go:1-177]().

Key features:

- Binds configured TCP port on loopback (`127.0.0.1:<port>`). If the port is in use by a non-AO process, it falls back silently to an ephemeral port to avoid conflicts and hangs [internal/httpd/server.go:44-77]().
- Exposes `/healthz` and `/readyz` endpoints reporting status, PID and daemon identity info, verified by frontend and supervisor to confirm the daemon is live and healthy [internal/httpd/server_test.go:19-133]().
- Supports graceful shutdown triggered via POST `/shutdown` or OS signals, bounded by a configured timeout to avoid hanging [internal/httpd/server.go:88-160]().
- Implements structured logging of every HTTP request with error capture and telemetry event emission for 5xx errors [internal/httpd/log.go:1-137]().
- Shares identical handler logic for loopback and optional LAN listeners, maintaining consistency for mobile and desktop clients [internal/httpd/server.go:83-86]().

The HTTP API and controllers are explored in detail on the child page [HTTP API & Controllers](#2.1).

---

### HTTP Server Lifecycle Diagram

```mermaid
flowchart TD
  subgraph "Daemon Lifecycle"
    A[Start daemon, load config]
    B[Bind loopback port (default 127.0.0.1:3001)]
    C{Is port free?}
    C -- No --> D[Bind ephemeral port]
    C -- Yes --> E[Start HTTP server]
    E --> F[Serve requests]
    F --> G{Shutdown signal?}
    G -- Yes --> H[Graceful shutdown with timeout]
    H --> I[Cleanup run-file]
    I --> J[Exit process]
    G -- No --> F
  end

  A --> B --> C
  D --> E
```

Sources: backend/internal/httpd/server.go:22-178, backend/internal/httpd/server_test.go:19-133

---

## Domain and Services Overview

The daemon hosts multiple domain services that encapsulate major business logic areas like:

- **Session Manager:** Orchestrates lifecycle of coding sessions including spawning, restoring, killing, and agent switching. Integrates PR/SCM reactions and interface transitions.

- **Projects & Workspaces:** Manages project metadata, integrations with Git worktrees, workspace registration, and outbound contracts.

- **SCM, PRs, Reviews:** Tracks source control changes, integrates with GitHub provider, manages PR claiming and review workflows.

- **Chat Service:** Handles conversation state, chat controller coordination, chat spawn lifecycles, and ports interfaces.

- **Terminals & Runtimes:** Manages terminal multiplexing, protocol dispatch, and platform-specific terminal runtimes (tmux, ConPTY, shell terminals).

- **System Installation:** Installs system prerequisites and agent harnesses from a fixed allowlist, ensuring safe and controlled system operations.

- **Storage Layer:** A SQLite-backed persistence layer that stores data for sessions, reviews, projects, terminals, and usage. Migration and domain model management is centralized here.

This multi-service architecture is designed for modularity and clear boundaries between domain concerns.

For details see child pages:

- [Session Manager & Lifecycle](#2.2)
- [Storage Layer (SQLite)](#2.3)
- [Chat Service & Conversations](#2.4)
- [Projects, Workspaces & Git Worktrees](#2.5)
- [SCM, PRs, Reviews & Trackers](#2.6)
- [Terminals & Runtimes](#2.7)
- [System Installation Service](#2.9) <!-- Not explicitly listed but implied by systeminstall -->

---

### Domain Service to Code Package Mapping Diagram

```mermaid
graph LR
  UI["Electron/React UI"] -->|calls HTTP| HTTPd["internal/httpd.Server"]
  HTTPd -->|routes to| SessionMgr["sessionmanager.Manager (spawn/restore/switch)"]
  HTTPd --> ProjectSrv["Project Service"]
  HTTPd --> ChatSrv["Chat Service"]
  HTTPd --> SCM["SCM Observer & GitHub provider"]
  HTTPd --> TerminalMgr["Terminal Manager & Runtime mux"]
  HTTPd --> SysInstall["systeminstall.Service"]
  HTTPd --> Storage["SQLite Storage Layer"]

  subgraph "Backend packages"
    SessionMgr
    ProjectSrv
    ChatSrv
    SCM
    TerminalMgr
    SysInstall
    Storage
  end
```

Sources: backend/internal/httpd/server.go, backend/internal/service/systeminstall/systeminstall.go, backend/internal/config/config.go

---

## Storage Layer (SQLite)

The daemon uses SQLite as its primary durable state backend:

- Encapsulated in the `storage` directory (referenced in child page [Storage Layer (SQLite)](#2.3))
- Applies strict schema migrations and burn versions to manage schema evolution
- Implements sqlc-generated query interfaces for sessions, PRs, reviews, usage stats, and shell terminals
- Models domain entities used by services like the session manager and review system

Storage setup occurs early, and the `DataDir` config path ensures SQLite files are suitably isolated per user, with WAL and locking configured.

---

## Telemetry and Logging

The daemon implements structured logging and telemetry tied to HTTP requests and key internal events:

- Logs every HTTP request with method, path, status, bytes transferred, duration and remote address via a middleware wrapping `chi` [internal/httpd/log.go]().
- Emits telemetry events on HTTP 5xx errors to PostHog with fingerprinting, grouping error kinds and codes, and forwarding to Sentry optionally
- Supplies configuration for telemetry toggles, remote sinks, Sentry DSN, and app version stamping [internal/config/config.go]()

---

## CLI Integration

Although the backend daemon primarily runs as a trusted loopback service, it is also integrated with the `ao` CLI command implemented with Cobra:

- CLI commands wrap daemon control: start, stop, status, spawning sessions and projects, accessing browser and review UIs.
- E2E container-based tests cover CLI and daemon interaction.
- CLI code resides outside the daemon package (see [CLI (`ao`)](#2.8) child page for details).

---

## Daemon Identity and Attach Logic

The daemon exposes `/healthz` and `/readyz` endpoints that provide JSON status reports including:

- Daemon service name (hardcoded to "agent-orchestrator-daemon")
- Process ID and identity info such as executable path and working directories.
- Optional AppImage path if running within an AppImage launcher.

This enables the Electron supervisor and other clients to:

- Detect if a daemon is already running on the expected port
- Confirm if the daemon is ready to serve
- Avoid spawning a duplicate daemon when one exists
- Fall back to ephemeral port binding if the configured port is taken by another process [frontend/src/shared/daemon-attach.ts]().

---

### Daemon Attach Decision Diagram

```mermaid
flowchart TD
  A[Check running.json handshake file]
  B[Parse handshake to get PID and port]
  C{Is PID alive?}
  D[HTTP /healthz probe to port]
  E{Probe returned valid AO daemon?}
  F{Daemon ready (/readyz)?}
  G[Attach to existing daemon]
  H[Spawn new daemon]

  A --> B --> C
  C -- No --> H
  C -- Yes --> D --> E
  E -- No --> H
  E -- Yes --> F
  F -- Yes --> G
  F -- No --> "Reported error" --> H
```

Sources: frontend/src/shared/daemon-attach.ts, backend/internal/httpd/server.go

---

## Child Pages

This overview links to comprehensive child pages that detail each major backend subsystem:

- [HTTP API & Controllers](#2.1) — HTTP router, OpenAPI spec, auth, controllers for sessions, projects, reviews, browser, mobile, LAN listener, schema codegen.
- [Session Manager & Lifecycle](#2.2) — sessionmanager.Manager lifecycle flows including spawn, restore, kill, switch; activity signals; PR/SCM reactions.
- [Storage Layer (SQLite)](#2.3) — SQL schema migrations, sqlc queries, session/PR/review/usage/shell-terminal stores, domain models.
- [Chat Service & Conversations](#2.4) — chat controller/service, conversation store, chat interfaces, chat spawn paths.
- [Projects, Workspaces & Git Worktrees](#2.5) — project service, workspace registration, git worktree adapter.
- [SCM, PRs, Reviews & Trackers](#2.6) — SCM observer, GitHub provider, PR claiming, review service, issue trackers.
- [Terminals & Runtimes](#2.7) — terminal manager, protocol multiplexing, tmux and ConPTY runtimes, shell terminal service.
- [CLI (`ao`)](#2.8) — Cobra CLI commands for managing the daemon and orchestrator operations.

---

# Summary

The Backend Daemon is the heart of Orchestrator.inc’s local backend, implementing a loopback HTTP API server, domain services for session and project orchestration, persistent storage, and lifecycle management. It shields core domain logic behind modular service packages, coordinates tightly with Electron and CLI clients, and offers robust telemetry and install safety.

For full technical implementation details, please explore the linked child pages focused on the individual subsystems within the backend daemon.

---

Sources:

- backend/main.go:1-18  
- backend/internal/config/config.go:1-149  
- backend/internal/httpd/server.go:1-178  
- backend/internal/httpd/server_test.go:19-133  
- backend/internal/httpd/log.go:1-137  
- backend/internal/service/systeminstall/systeminstall.go:1-172  
- frontend/src/shared/daemon-attach.ts:1-143

---

# Page: HTTP API & Controllers

# HTTP API & Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/daemon/daemon.go](backend/internal/daemon/daemon.go)
- [backend/internal/daemon/lifecycle_wiring.go](backend/internal/daemon/lifecycle_wiring.go)
- [backend/internal/daemon/wiring_test.go](backend/internal/daemon/wiring_test.go)
- [backend/internal/httpd/apispec/openapi.yaml](backend/internal/httpd/apispec/openapi.yaml)
- [backend/internal/httpd/apispec/specgen/build.go](backend/internal/httpd/apispec/specgen/build.go)
- [backend/internal/httpd/controllers/dto.go](backend/internal/httpd/controllers/dto.go)
- [backend/internal/httpd/controllers/mobile.go](backend/internal/httpd/controllers/mobile.go)
- [backend/internal/httpd/controllers/mobile_concurrency_test.go](backend/internal/httpd/controllers/mobile_concurrency_test.go)
- [backend/internal/httpd/controllers/mobile_test.go](backend/internal/httpd/controllers/mobile_test.go)
- [backend/internal/httpd/controllers/sessions.go](backend/internal/httpd/controllers/sessions.go)
- [backend/internal/httpd/controllers/sessions_test.go](backend/internal/httpd/controllers/sessions_test.go)
- [backend/internal/httpd/lan_listener.go](backend/internal/httpd/lan_listener.go)
- [backend/internal/httpd/lan_listener_test.go](backend/internal/httpd/lan_listener_test.go)
- [backend/internal/httpd/lan_shutdown_test.go](backend/internal/httpd/lan_shutdown_test.go)
- [backend/internal/httpd/server.go](backend/internal/httpd/server.go)
- [backend/internal/httpd/server_test.go](backend/internal/httpd/server_test.go)
- [backend/internal/mobilebridge/config.go](backend/internal/mobilebridge/config.go)
- [backend/internal/runfile/runfile.go](backend/internal/runfile/runfile.go)
- [backend/internal/runfile/runfile_test.go](backend/internal/runfile/runfile_test.go)
- [backend/internal/service/session/service.go](backend/internal/service/session/service.go)
- [backend/internal/service/session/service_test.go](backend/internal/service/session/service_test.go)
- [backend/internal/service/session/workspace_files.go](backend/internal/service/session/workspace_files.go)
- [backend/internal/service/systeminstall/agentplans.go](backend/internal/service/systeminstall/agentplans.go)
- [backend/internal/service/systeminstall/agentplans_test.go](backend/internal/service/systeminstall/agentplans_test.go)
- [backend/internal/service/systeminstall/systeminstall.go](backend/internal/service/systeminstall/systeminstall.go)
- [backend/internal/service/systeminstall/systeminstall_test.go](backend/internal/service/systeminstall/systeminstall_test.go)
- [backend/internal/session_manager/manager.go](backend/internal/session_manager/manager.go)
- [backend/internal/session_manager/manager_test.go](backend/internal/session_manager/manager_test.go)
- [frontend/src/api/schema.ts](frontend/src/api/schema.ts)
- [frontend/src/main/daemon-owner.test.ts](frontend/src/main/daemon-owner.test.ts)
- [frontend/src/main/daemon-owner.ts](frontend/src/main/daemon-owner.ts)
- [frontend/src/renderer/hooks/useSessionWorkspaceFiles.test.ts](frontend/src/renderer/hooks/useSessionWorkspaceFiles.test.ts)
- [frontend/src/renderer/hooks/useSessionWorkspaceFiles.ts](frontend/src/renderer/hooks/useSessionWorkspaceFiles.ts)
- [frontend/src/shared/daemon-attach.test.ts](frontend/src/shared/daemon-attach.test.ts)
- [frontend/src/shared/daemon-attach.ts](frontend/src/shared/daemon-attach.ts)
- [frontend/src/shared/daemon-discovery.test.ts](frontend/src/shared/daemon-discovery.test.ts)
- [frontend/src/shared/daemon-discovery.ts](frontend/src/shared/daemon-discovery.ts)
- [frontend/src/shared/daemon-launch.test.ts](frontend/src/shared/daemon-launch.test.ts)
- [frontend/src/shared/daemon-launch.ts](frontend/src/shared/daemon-launch.ts)
- [packages/mobile/app/pair.tsx](packages/mobile/app/pair.tsx)
- [packages/mobile/app/sheets/connect.tsx](packages/mobile/app/sheets/connect.tsx)

</details>



This page provides an in-depth technical overview of the HTTP API and controllers implemented in the Agent Orchestrator backend daemon. This subsystem is the core HTTP router responsible for exposing all daemon functionality to client components like the Electron desktop, mobile companion app, and the frontend UI. It includes OpenAPI specification generation, request routing, authentication, and coordination between multiple controllers for sessions, projects, reviews, browser integration, mobile LAN connectivity, and more. It also manages schema code generation to the frontend and runs a LAN listener for mobile and local communication.

---

## 1. Purpose & Scope

The HTTP API is a loopback-only (local) network service implemented in Go that exposes all the backend daemon's capabilities via a RESTful JSON API. It enables operational commands around managing agent sessions, projects, reviews, terminal and browser interactions, and authentication flows. The API is constructed code-first, guaranteeing consistency between Go service types and the generated OpenAPI specification used by the frontend.

Controllers act as the HTTP handler layer, decoding incoming JSON requests, performing authentication and authorization, invoking service-layer business logic, and encoding JSON responses. This layer enforces request size limits, validates inputs, and manages usage telemetry and error handling.

The HTTP API subsystem also runs a LAN listener for tethering mobile companion devices and generates TypeScript schema types for the frontend to ensure type-safe API usage.

---

## 2. Core Components

### 2.1 HTTP Server & Router

- Implemented mainly in `backend/internal/httpd/server.go`.
- The HTTP server listens on `127.0.0.1:3001` (loopback only).
- Uses `chi` router to dispatch requests to different controller handlers.
- The router’s structure matches the OpenAPI `paths` definition to individual controller methods.
- The API is secured by design as a local loopback service, with no remote exposure.

### 2.2 OpenAPI Specification Generation

- The OpenAPI spec defines all endpoints with request body and response schemas.
- Generated automatically from Go controller request and response structs using internal reflection.
- The spec generation logic lives in `backend/internal/httpd/apispec/specgen/build.go`.
- A static copy of the generated OpenAPI YAML is embedded in `backend/internal/httpd/apispec/openapi.yaml` (served by the daemon).
- The specification includes tags for categorizing routes (e.g., `agents`, `projects`, `sessions`, `reviews`, `browser`, `mobile`).
- Ensures the frontend and API remain synchronized with zero manual duplication.

### 2.3 Controllers Overview

Controllers decode inputs, enforce constraints, call domain/use-case services, and format responses. Controllers cover distinct API surfaces:

- **Session controller** (`backend/internal/httpd/controllers/sessions.go`): Lifecycle operations for agent sessions (spawn, get, list, kill, rename, messaging, workspace files, task delegation, attachments, terminal handoffs, agent switching).
  
- **Project controller** (not shown in this slice but referenced in imports): Handles project registry, configuration, and lifecycle (create, update, query).

- **Review controller** (implicit via services and agent switch handling): Related to code reviews and pull-request interactions.

- **Browser controller** (`backend/internal/httpd/controllers/browser.go`): Manages a desktop-embedded browser runtime isolated by session for annotations and profiling.

- **Mobile controller** (`backend/internal/httpd/controllers/mobile.go`): LAN listener and pairing support with the mobile companion app.

- **Agent Auth controller** (within agents routes): Manages agent adapters' native authentication workflows and install jobs.

Each controller takes advantage of various services from the `internal/service` package to perform business logic.

### 2.4 Authentication & Authorization

- Since the API is loopback-only, conventional user-level auth is not implemented here.
- Agent adapters implement their own native authentication flows through the API (e.g., OAuth terminals).
- Authentication plans and flows for agents are exposed with dedicated agent auth endpoints.
  
### 2.5 LAN Listener for Mobile Companion App

- Mobile devices can discover and pair with the daemon over LAN.
- `backend/internal/httpd/lan_listener.go` implements a special HTTP listener for LAN traffic.
- This service handles request forwarding, connection upgrades, and pairing negotiation in cooperation with mobile bridge packages.
  
### 2.6 Schema Code Generation to Frontend

- The frontend (TypeScript) API client and types are generated based on the OpenAPI spec.
- The generated schema is located at `frontend/src/api/schema.ts`.
- This process is fully automated ensuring type-safe use of the API by the React renderer and other frontend consumers.

---

## 3. Data Flow & Key Interactions

### 3.1 API Request Handling Flow

1. **HTTP Server** receives an HTTP request on a loopback port.
2. The **`chi` router** matches the request path and method to a specific controller handler.
3. The **controller**:
   - Decodes JSON request body into strongly-typed Go structs defined in `controllers/dto.go` and controller files.
   - Validates constraints such as maximum field lengths, attachment sizes, MIME types, etc.
   - Invokes business logic via service interfaces (`sessionsvc.Service`, `projectsvc.Service`, `agentsvc.Service`, etc.).
4. The **service layer** calls into domain and session manager packages (`session_manager.Manager`) to perform operations such as spawning or switching agents, workspace management, messaging, etc.
5. The **service returns structured domain models** which controllers encode as JSON responses or error HTTP envelopes.
6. The **response is sent** back to the API client (Electron UI, CLI, mobile app).

### 3.2 Example: Session Spawn Endpoint

- The `/api/v1/sessions` POST handler is served by the session controller `Spawn` method.
- The handler receives a JSON `ports.SpawnConfig` request type.
- Calls `sessionsvc.Service.Spawn` which delegates to the `sessionmanager.Manager.Spawn`.
- The session manager allocates app resources, launches the agent process, initializes session data in storage.
- The controller returns a JSON representation of the created session with HTTP 201 status.

### 3.3 Agent Switching Workflow

- Sessions can switch between different agent harnesses (e.g., from Codex to Claude).
- Controller endpoints `/sessions/{id}/agent-switch` and related methods allow switching, recovering switches, and submitting semantic handoffs.
- The switch is coordinated by the `sessionmanager.Manager` which handles clean termination and launching of new agent processes.
- Switch lifecycle events report back asynchronously and update session state via the API.

---

## 4. Important Classes and Interfaces

| Symbol                         | Role/Description                                                                                       | Location                                        |
|--------------------------------|----------------------------------------------------------------------------------------------------|------------------------------------------------|
| `sessionmanager.Manager`       | Core session lifecycle manager: spawn, restore, kill, switch agents, task workspace management     | `backend/internal/session_manager/manager.go`  |
| `controllers.SessionService`   | Interface representing session service methods for controllers (list, spawn, get, send message)     | `backend/internal/httpd/controllers/sessions.go` (lines 88-125) |
| `apispec.Build()`              | Function to generate OpenAPI spec byte array from code-first Go types and annotations               | `backend/internal/httpd/apispec/specgen/build.go` |
| `controllers.CreateReportRequest` | DTO for report submission from worker agents                                                        | `backend/internal/httpd/controllers/dto.go`    |
| `backend/internal/httpd/server.go` | HTTP server and router setup, wiring controllers to routes and HTTP server                        | `backend/internal/httpd/server.go` (not fully shown) |
| `lan_listener`                 | LAN listener for mobile companion device connectivity                                               | `backend/internal/httpd/lan_listener.go`       |
| `frontend/src/api/schema.ts`  | Auto-generated TypeScript API type definitions from OpenAPI                                        | `frontend/src/api/schema.ts`                     |

---

## 5. OpenAPI Spec Structure & Generation

The OpenAPI document (partially shown in `backend/internal/httpd/apispec/openapi.yaml`) defines a comprehensive RESTful API surface such as:

- `/api/v1/agents` (GET): Lists agent adapters with their capabilities.
- `/api/v1/agents/{agent}/auth` (POST): Starts native authentication for an agent.
- `/api/v1/agents/{agent}/install` (GET, POST): Query and start installation jobs for agent harnesses.
- `/api/v1/sessions` and `/api/v1/sessions/{id}`: CRUD and lifecycle operations for sessions.
- `/api/v1/projects`: Project lifecycle management.
- `/api/v1/mobile`: Mobile companion app LAN bridge APIs.
- `/api/v1/browser`: Embedded browser runtime control APIs.

The spec is built dynamically by reflecting on controller request and response structs. Metadata such as HTTP methods, path, tags, and summaries are centrally defined in `specgen/build.go`. This modular approach ensures the API documentation and client contracts always match the implementation.

---

## 6. Mermaid Diagrams: Bridging Natural Language and Code Entities

### 6.1 High-Level HTTP API & Controller Entity Map

```mermaid
graph TB
  AO_Daemon["Agent Orchestrator Daemon (Go)"]
  HTTP_Server["HTTP Server (net/http + chi)"]
  OpenAPI_Spec["OpenAPI Spec (apispec/openapi.yaml)"]
  Session_Controller["Session Controller (sessions.go)"]
  Project_Controller["Project Controller"]
  Review_Controller["Review Controller"]
  Browser_Controller["Browser Controller"]
  Mobile_Controller["Mobile Controller (LAN Listener)"]
  Services["Service Layer (session, project, agent, etc.)"]
  Session_Manager["Session Manager (session_manager.Manager)"]
  Frontend_TS_Schema["Frontend TS Schema (schema.ts auto-generated)"]

  AO_Daemon --> HTTP_Server
  HTTP_Server -->|routes to| Session_Controller
  HTTP_Server -->|routes to| Project_Controller
  HTTP_Server -->|routes to| Review_Controller
  HTTP_Server -->|routes to| Browser_Controller
  HTTP_Server -->|routes to| Mobile_Controller
  OpenAPI_Spec <-- generated from -- Session_Controller
  OpenAPI_Spec <-- generated from -- Project_Controller
  OpenAPI_Spec <-- generated from -- Review_Controller
  OpenAPI_Spec <-- generated from -- Browser_Controller
  OpenAPI_Spec <-- generated from -- Mobile_Controller

  Session_Controller --> Services
  Project_Controller --> Services
  Review_Controller --> Services
  Browser_Controller --> Services
  Mobile_Controller --> Services

  Services --> Session_Manager

  OpenAPI_Spec --> Frontend_TS_Schema
```

### 6.2 Data Flow for Session Spawn & Agent Switching

```mermaid
sequenceDiagram
  participant Client as API Client (Electron/Mobile)
  participant HTTP as HTTP Server
  participant Controller as Session Controller
  participant Service as Session Service (sessionsvc)
  participant Manager as Session Manager (session_manager.Manager)

  Client->>HTTP: POST /api/v1/sessions (Spawn request)
  HTTP->>Controller: Decode & validate request
  Controller->>Service: Spawn(session config)
  Service->>Manager: Spawn agent session process
  Manager-->>Service: Session record, ports, PIDs
  Service-->>Controller: Domain session object
  Controller-->>HTTP: Encode JSON 201 Created response
  HTTP-->>Client: Session created

  Client->>HTTP: POST /api/v1/sessions/{id}/agent-switch
  HTTP->>Controller: Decode & validate switch request
  Controller->>Service: SwitchAgent(session ID, target harness)
  Service->>Manager: SwitchAgent logic (terminate old, launch new)
  Manager-->>Service: Agent switch record
  Service-->>Controller: AgentSwitch domain event
  Controller-->>HTTP: JSON response with switch details
  HTTP-->>Client: Agent switched confirmation
```

---

## 7. Detailed Description of Session Controller (Core Example)

`backend/internal/httpd/controllers/sessions.go` is the largest and most complex controller. It manages the following:

- Session lifecycle: spawn, retrieve, list, restore, exit agent, resume, kill, rollback spawn.
- Agent switching: switch agents, recover switches, submit semantic handoffs.
- Task management: task preparation and cancellation.
- Messaging: sending messages with optional attachments, delivery options.
- Workspace file operations: list files, get file content, update, diff, history.
- Preview URL and browser runtime integration management.
- PR and review-related session queries.

The controller enforces multiple limits on request sizes, prompt/message lengths, and attachment counts/types to protect daemon stability. It also handles various error scenarios gracefully, mapping internal errors to appropriate HTTP status codes and JSON error envelopes.

The controller defines a `SessionService` interface (lines 88–125) which the actual implementation fulfills by delegating to session service packages and ultimately to `sessionmanager.Manager`.

---

## 8. Authentication & Agent Adapters

The API surface offers endpoints for managing agent adapter authentication:

- `/api/v1/agents/{agent}/auth` POST begins native auth flows, possibly launching terminal input sessions.
- `/api/v1/agents/auth-plans` GET returns display-safe auth flow configurations for supported adapters.
- Agents themselves handle auth tokens and install state internally, reflected via monitoring endpoints.

This design centralizes agent-auth integration under the API's agent paths while respecting native platform auth UI and experience.

---

## 9. LAN Listener & Mobile Companion Support

The mobile companion app pairs over LAN with the daemon:

- `backend/internal/httpd/lan_listener.go` runs a separate listener bound to a LAN interface.
- It handles mobile app discovery, pairing, and message relaying.
- Works with the `mobilebridge` package for protocol and connection multiplexing.
- Supports the mobile app in connecting to sessions, forwarding agent messages, and receiving push notifications.

---

## 10. Summary

The HTTP API & Controllers subsystem of Agent Orchestrator backend daemon:

- Implements a loopback HTTP server routed by chi, serving a rich JSON REST API.
- Is strictly code-first with an auto-generated OpenAPI spec, ensuring consistency.
- Implements fine-grained controllers for sessions, projects, reviews, browsers, agents, and mobile.
- Enforces request validation, auth flows, usage telemetry, and error handling.
- Drives domain business logic by delegating through service layers into core runtime session managers.
- Provides a mobile LAN listener for companion app integration.
- Outputs TypeScript schema code to guarantee type-safe frontend API use.

This subsystem is the primary API gateway for all client-facing interactions with the daemon's powerful session orchestration and agent management capabilities.

---

# Sources

- `backend/internal/httpd/controllers/sessions.go:1-125`  
- `backend/internal/httpd/controllers/dto.go:1-162`  
- `backend/internal/httpd/apispec/openapi.yaml:1-220`  
- `backend/internal/httpd/apispec/specgen/build.go:1-145`  
- `frontend/src/api/schema.ts:1-92`  
- `backend/internal/session_manager/manager.go:1-117`  
- `backend/internal/daemon/daemon.go:1-144`  
- `backend/internal/httpd/lan_listener.go` (referenced but not fully shown)  
- `backend/internal/httpd/server.go` (referenced but not fully shown)

---

# Page: Session Manager & Lifecycle

# Session Manager & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/adapters/agent/codex/terminal_activity.go](backend/internal/adapters/agent/codex/terminal_activity.go)
- [backend/internal/adapters/agent/codex/terminal_activity_test.go](backend/internal/adapters/agent/codex/terminal_activity_test.go)
- [backend/internal/adapters/agent/terminalui/composer.go](backend/internal/adapters/agent/terminalui/composer.go)
- [backend/internal/adapters/agent/terminalui/composer_test.go](backend/internal/adapters/agent/terminalui/composer_test.go)
- [backend/internal/daemon/daemon.go](backend/internal/daemon/daemon.go)
- [backend/internal/daemon/lifecycle_wiring.go](backend/internal/daemon/lifecycle_wiring.go)
- [backend/internal/daemon/wiring_test.go](backend/internal/daemon/wiring_test.go)
- [backend/internal/httpd/apispec/openapi.yaml](backend/internal/httpd/apispec/openapi.yaml)
- [backend/internal/httpd/apispec/specgen/build.go](backend/internal/httpd/apispec/specgen/build.go)
- [backend/internal/httpd/controllers/dto.go](backend/internal/httpd/controllers/dto.go)
- [backend/internal/httpd/controllers/sessions.go](backend/internal/httpd/controllers/sessions.go)
- [backend/internal/httpd/controllers/sessions_test.go](backend/internal/httpd/controllers/sessions_test.go)
- [backend/internal/integration/lifecycle_sqlite_test.go](backend/internal/integration/lifecycle_sqlite_test.go)
- [backend/internal/lifecycle/manager.go](backend/internal/lifecycle/manager.go)
- [backend/internal/lifecycle/manager_test.go](backend/internal/lifecycle/manager_test.go)
- [backend/internal/lifecycle/reactions.go](backend/internal/lifecycle/reactions.go)
- [backend/internal/service/session/service.go](backend/internal/service/session/service.go)
- [backend/internal/service/session/service_test.go](backend/internal/service/session/service_test.go)
- [backend/internal/service/session/workspace_files.go](backend/internal/service/session/workspace_files.go)
- [backend/internal/session_manager/interface_transition.go](backend/internal/session_manager/interface_transition.go)
- [backend/internal/session_manager/interface_transition_test.go](backend/internal/session_manager/interface_transition_test.go)
- [backend/internal/session_manager/manager.go](backend/internal/session_manager/manager.go)
- [backend/internal/session_manager/manager_test.go](backend/internal/session_manager/manager_test.go)
- [frontend/src/api/schema.ts](frontend/src/api/schema.ts)
- [frontend/src/renderer/components/SessionInterfaceSwitch.test.tsx](frontend/src/renderer/components/SessionInterfaceSwitch.test.tsx)
- [frontend/src/renderer/components/SessionInterfaceSwitch.tsx](frontend/src/renderer/components/SessionInterfaceSwitch.tsx)
- [frontend/src/renderer/hooks/useSessionWorkspaceFiles.test.ts](frontend/src/renderer/hooks/useSessionWorkspaceFiles.test.ts)
- [frontend/src/renderer/hooks/useSessionWorkspaceFiles.ts](frontend/src/renderer/hooks/useSessionWorkspaceFiles.ts)
- [packages/mobile/lib/session/terminalInterfaceRecovery.test.ts](packages/mobile/lib/session/terminalInterfaceRecovery.test.ts)
- [packages/mobile/lib/session/terminalInterfaceRecovery.ts](packages/mobile/lib/session/terminalInterfaceRecovery.ts)

</details>



This section provides a high-level overview of the **session manager** and **lifecycle** mechanisms within the Agent Orchestrator backend daemon. It covers the responsibilities and flows managed by the `sessionmanager.Manager`, the lifecycle reducer's role in maintaining session state, activity signals relevant to session health and progress, how the system reacts to PR/SCM events, and the transitions between user interfaces and session modes.

This page is a **parent** overview and links to detailed child pages for specialized topics like agent switching, prompt assembly, and interface transitions.

---

## Purpose and Scope

The session manager and lifecycle components orchestrate the complex flows that govern agent-backed coding sessions. These managed flows include:

- **Spawn**: Launching new agent sessions potentially linked to projects or discrete tasks.
- **Restore**: Reattaching to or reviving previously launched sessions and their runtimes.
- **Kill / Terminate**: Gracefully or forcefully stopping agent sessions and cleaning up resources.
- **Agent Switch**: Coordinating the transition of an active session from one agent harness to another.
- **Lifecycle State Management**: Maintaining and persisting session activity states, termination status, and controller epochs via the lifecycle reducer.
- **Activity Signals**: Receiving and processing real-time feedback from agents to detect states like idle, waiting for input, or permission dialogs.
- **Pull Request (PR)/Source Control Management (SCM) Reactions**: Reacting to source control events (such as PR merges or status changes) that affect session lifecycle or behavior.
- **Interface Transitions**: Managing session mode changes and UI transitions, especially around text-based or TUI interfaces.

Together, these components ensure the reliable operation and state consistency of coding sessions managed by the Orchestrator backend daemon.

---

## Session Manager (sessionmanager.Manager)

At the core of session lifecycle operations is the `sessionmanager.Manager` type. This manager combines runtime, agent, workspace, messenger, storage, and lifecycle interfaces to implement commands across session establishment, restoration, shutdown, and switching.

The manager implements flows such as:

- Creating new sessions with spawn configurations including project bindings, agent harness selection, and workspace setup.
- Restoring sessions by reconnecting to agents and preserving session identity where supported.
- Killing sessions including resource cleanup and potentially container reaping to avoid orphaned compute.
- Switching between agents within a session, carefully coordinating termination of the old harness and launch of the new, ensuring handoff of context and messaging continuity.

The Manager uses various internal abstractions representing harnesses, signals, and session metadata. It also handles guarding against concurrent session teardown attempts and enforces switching policies. It surfaces sentinel errors representing detailed session states (e.g., `ErrSwitchInProgress`, `ErrNotResumable`, `ErrTerminated`) that are used to control API behavior and client user feedback.

Together with lifecycle components, the session manager enforces system consistency under complex operational scenarios such as agent switches or user-initiated session termination.

*See the detailed `sessionmanager.Manager` implementation for comprehensive flow logic: [backend/internal/session_manager/manager.go:1-117]() (Note: the full file is extensive.)*

---

## Lifecycle Reducer (`lifecycle.Manager`)

The lifecycle package defines a synchronous **reducer** that manages the durable facts representing session lifecycle state. The lifecycle reducer is the narrow, authoritative write path for session activity state updates and termination flags.

Key responsibilities of the lifecycle reducer include:

- Persisting only essential status like `activity_state` and `is_terminated` on session rows to keep the model lean.
- Handling updates from activity signals reported by agents to reflect real-time session health.
- Supporting narrow scoped writes for artifact output metadata, and session mode/epoch transitions.
- Reacting to multiple PR states (open, merged, conflicted) to conditionally terminate sessions or nudge agents.
- Guarding concurrent writes with optimistic concurrency (e.g., revision checks).
- Coordinating durable transitions when sessions switch their native conversation or runtime controller epochs.

The lifecycle reducer depends on a composite store interface that provides session, project, PR, review, and comment queries and updates. The store's isolation guarantees enable safe concurrent and asynchronous session state management.

For details about lifecycle store interfaces and the reducer's transaction boundaries, see: [backend/internal/lifecycle/manager.go:1-157]()

---

## Activity Signals & PR/SCM Reactions

The lifecycle reducer processes **activity signals**, which are narrowly scoped session state updates triggered by agents. These signals inform whether the session is idle, stuck, waiting for input, or blocked by permission dialogs. This real-time feedback is critical to steer agent messaging and UI user prompts.

Simultaneously, the lifecycle reducer monitors PR and SCM events through the store:

- It evaluates the open/merged/closed status of PRs linked to sessions.
- Applies business rules about terminating sessions when the related PR is merged.
- Implements policies to suppress nudges on PRs that are stacked behind others with unresolved merge conflicts.
- Persists last nudge signatures to avoid redundant notification floods.

This integration ensures sessions react sensibly to source control changes and maintain relevant state synchronized with external workflows.

---

## Interface Transitions

Agent Orchestrator supports various **interface modes** (e.g., TUI sessions, orchestrator mode). The lifecycle layer tracks transitions between these modes, managing controller epochs that record which native conversation or runtime is active for a session.

Interface transitions coordinate with the session manager and agent adapters to:

- Reject or delay ownerless TUI callbacks during active interface handoffs.
- Trigger UI updates and state resets when modes switch.
- Facilitate handoff signaling when changing agent harnesses or session workloads.

This abstraction underpins fluid user experiences across textual, terminal, and orchestrator UI frontends.

---

## Integration & Wiring in the Daemon

The session manager and lifecycle components are wired into the backend daemon process, which runs the HTTP API and orchestrates services:

- The lifecycle stack is initialized with a lifecycle manager, runtime reaper, activity and artifact pollers, and Herdr server support for headless observability.
- Lifecycle components receive agent messenger references to nudge agents based on SCM and activity observations.
- The daemon passes configuration and logger contexts into lifecycle and session managers.
- The lifecycle manager provides concurrency-safe reducers to update session state based on incoming signals or external triggers.

This wiring establishes the main operational backbone that sustains durable, robust agent session management and lifecycle across the Orchestrator system.

See this initialization and lifecycle wiring in: [backend/internal/daemon/lifecycle_wiring.go:1-146]()

---

## Natural Language to Code Entity Mapping Diagrams

### Diagram 1: High-Level System Context — Session Manager and Lifecycle Components

```mermaid
graph LR
    UI["Electron & React UI / Mobile UI"] -->|User triggers| API["Daemon HTTP API (controllers/sessions.go)"]
    API -->|Invokes| SessionService["Service Layer: session.Service"]
    SessionService -->|Uses| SessionManager["sessionmanager.Manager (spawn, restore, kill, switch)"]
    SessionManager -->|Writes state via| LifecycleManager["lifecycle.Manager (reducer, activity signals)"]
    SessionManager -->|Uses| RuntimeAdapters["Agent adapters & runtime adapters"]
    LifecycleManager -->|Persists state to| Store["SQLite Store (domain.SessionRecord)"]
    LifecycleManager -->|Observes| SCMReactions["PR/SCM events"]
    LifecycleManager -->|Drives| Notifications["Notification sink & telemetry"]
```

This diagram shows the end-to-end flow from UI session commands through the API, into the session manager performing lifecycle operations, backed by the lifecycle reducer and durable storage. PR/SCM events feed into lifecycle reactions that influence session state.

### Diagram 2: Session Manager & Lifecycle Code Entities and Flows

```mermaid
graph TD
    SM["sessionmanager.Manager"]
    LM["lifecycle.Manager"]
    Store["Store (sessionStore interface)"]
    AgentMessenger["ports.AgentMessenger"]
    Runtime["ports.Runtime & adapters"]
    Herdr["herdr.Server"]
    Notifications["notificationSink"]
    Telemetry["ports.EventSink"]

    SM -->|Calls| LM
    LM -->|UpdateSession(), UpdateSessionFromActivitySignal()| Store
    LM -->|SendNotifications()| Notifications
    LM -->|EmitTelemetry()| Telemetry
    SM -->|Nudge agents| AgentMessenger
    SM -->|Launch/kill agent runtimes| Runtime
    LM -->|Run reaper| Runtime
    LM -->|Coordinate with| Herdr
```

This diagram illustrates the internal object relationships in the backend. The session manager commands lifecycle updates. The lifecycle manager updates the store and manages notifications, telemetry, and runtime cleanup (reaper). The herdr server is part of the lifecycle observability stack.

---

## Related Child Pages

For a deeper dive into agent switching, prompt construction, and handoff protocols, see:

- **Agent Switching & Prompt Assembly (#2.2.1)**: Covers the agent switch saga, handoffs, prompt assembly, and injecting skill assets into sessions.  
  See [Agent Switching & Prompt Assembly](#2.2.1)

---

## Summary Table of Relevant Key Types and Concepts

| Concept                    | Associated Code Entity / File        | Description                                            |
|----------------------------|------------------------------------|--------------------------------------------------------|
| Session Management Core     | `sessionmanager.Manager`            | Orchestrates session spawn, restore, kill, switch flows.    |
| Lifecycle Management        | `lifecycle.Manager`                 | Reducer tracking session activity, termination, updates.    |
| Activity Signal Processing  | Lifecycle reducer interfaces        | Processes agent signals to update session state realtime.    |
| PR/SCM Reactions           | Lifecycle reducer, PR interfaces    | Handles session reactions to PR status and review feedback. |
| Agent Switching             | Session manager, lifecycle stores   | Coordinates agent harness switch flows and validations.     |
| Interface Transitions       | Lifecycle Interface Transition types| Manages session UI/prompt mode changes and handoffs.          |
| Daemon Integration          | `daemon/lifecycle_wiring.go`        | Wiring of session manager and lifecycle into the daemon runtime. |

---

## References

- Session manager and sentinel errors, main definition and flows:  
  [backend/internal/session_manager/manager.go:1-117]()

- Lifecycle reducer state and store interfaces:  
  [backend/internal/lifecycle/manager.go:1-157]()

- Lifecycle reactions and handling of PR nudges etc.:  
  [backend/internal/lifecycle/reactions.go] (not fully shown)

- Lifecycle wiring and integration with runtime, messenger, notifier:  
  [backend/internal/daemon/lifecycle_wiring.go:1-146]()

- Session service HTTP API controller interface:  
  [backend/internal/httpd/controllers/sessions.go:1-125]()

- Session service business logic and tests:  
  [backend/internal/service/session/service.go and service_test.go]()

---

This high-level overview establishes how the Orchestrator backend daemon manages session lifecycles holistically, with the session manager as the command center and the lifecycle reducer as the authoritative state writer. The integration of activity signals, SCM reactions, and interface transitions further enhances robustness and user experience.

For detailed internal behaviors, error handling, and switch saga mechanics, consult the child pages and referenced source files.

---

# Page: Agent Switching & Prompt Assembly

# Agent Switching & Prompt Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/cli/preview.go](backend/internal/cli/preview.go)
- [backend/internal/cli/preview_test.go](backend/internal/cli/preview_test.go)
- [backend/internal/session_manager/agent_switching.go](backend/internal/session_manager/agent_switching.go)
- [backend/internal/session_manager/agent_switching_chat.go](backend/internal/session_manager/agent_switching_chat.go)
- [backend/internal/session_manager/agent_switching_test.go](backend/internal/session_manager/agent_switching_test.go)
- [backend/internal/session_manager/prompt.go](backend/internal/session_manager/prompt.go)
- [backend/internal/session_manager/prompt_test.go](backend/internal/session_manager/prompt_test.go)
- [backend/internal/skillassets/skillassets_test.go](backend/internal/skillassets/skillassets_test.go)
- [backend/internal/skillassets/using-ao/SKILL.md](backend/internal/skillassets/using-ao/SKILL.md)
- [backend/internal/skillassets/using-ao/commands/preview.md](backend/internal/skillassets/using-ao/commands/preview.md)
- [backend/internal/skillassets/using-ao/commands/report.md](backend/internal/skillassets/using-ao/commands/report.md)
- [backend/internal/skillassets/using-ao/commands/session.md](backend/internal/skillassets/using-ao/commands/session.md)
- [backend/internal/skillassets/using-ao/references.md](backend/internal/skillassets/using-ao/references.md)
- [backend/internal/storage/sqlite/store/agent_switching_store.go](backend/internal/storage/sqlite/store/agent_switching_store.go)
- [backend/internal/storage/sqlite/store/agent_switching_store_test.go](backend/internal/storage/sqlite/store/agent_switching_store_test.go)
- [frontend/e2e/session-terminal-focus.spec.ts](frontend/e2e/session-terminal-focus.spec.ts)
- [frontend/src/docs/content/cli.mdx](frontend/src/docs/content/cli.mdx)
- [frontend/src/docs/content/examples.mdx](frontend/src/docs/content/examples.mdx)
- [frontend/src/renderer/components/SessionActionsMenu.switch-agent.test.tsx](frontend/src/renderer/components/SessionActionsMenu.switch-agent.test.tsx)
- [frontend/src/renderer/components/SwitchAgentDialog.test.tsx](frontend/src/renderer/components/SwitchAgentDialog.test.tsx)
- [frontend/src/renderer/components/SwitchAgentDialog.tsx](frontend/src/renderer/components/SwitchAgentDialog.tsx)
- [frontend/src/renderer/components/TerminalSwitchAgentButton.test.tsx](frontend/src/renderer/components/TerminalSwitchAgentButton.test.tsx)
- [frontend/src/renderer/components/TerminalSwitchAgentButton.tsx](frontend/src/renderer/components/TerminalSwitchAgentButton.tsx)
- [frontend/src/renderer/components/ui/context-menu.tsx](frontend/src/renderer/components/ui/context-menu.tsx)
- [frontend/src/renderer/components/ui/dropdown-menu.tsx](frontend/src/renderer/components/ui/dropdown-menu.tsx)
- [frontend/src/renderer/components/ui/menu-focus.test.tsx](frontend/src/renderer/components/ui/menu-focus.test.tsx)
- [frontend/src/renderer/components/ui/menu-focus.ts](frontend/src/renderer/components/ui/menu-focus.ts)
- [frontend/src/renderer/hooks/useAgentSwitchProviderCatalogs.test.tsx](frontend/src/renderer/hooks/useAgentSwitchProviderCatalogs.test.tsx)
- [frontend/src/renderer/hooks/useAgentSwitchProviderCatalogs.ts](frontend/src/renderer/hooks/useAgentSwitchProviderCatalogs.ts)
- [frontend/src/renderer/hooks/useAgentSwitches.test.ts](frontend/src/renderer/hooks/useAgentSwitches.test.ts)
- [frontend/src/renderer/hooks/useAgentSwitches.ts](frontend/src/renderer/hooks/useAgentSwitches.ts)
- [frontend/src/renderer/hooks/useSwitchAgent.test.tsx](frontend/src/renderer/hooks/useSwitchAgent.test.tsx)
- [packages/product-ui/src/GithubAvatar.tsx](packages/product-ui/src/GithubAvatar.tsx)
- [packages/product-ui/src/index.ts](packages/product-ui/src/index.ts)

</details>



This section (2.2.1) provides a deep technical overview of the Agent Switching saga, handoff mechanism, prompt assembly process, and injection of skill assets into sessions within the AO backend. It details how the system gracefully migrates active sessions between different agent harnesses, constructs system and task prompts with injected project and orchestrator rules, and manages injected assets ("skills") vital for session orchestration and capabilities.

---

## Purpose and Scope

Orchestrator.inc employs multiple AI-based agent harnesses ("workers") to perform coding-related tasks. The system architecture supports switching between these agent harnesses dynamically during session lifetime, enabling flexible AI tooling upgrades, fallback, or capability expansions without losing session continuity. Integral to this is constructing comprehensive prompts embedding context, project rules, and orchestrator coordination instructions.

This page explains the:

- **Agent switch saga:** How the backend daemon admits, coordinates, and completes durable agent switch operations with strict ownership and recovery semantics.
- **Handoff strategy:** How session state, user context, and semantic conversation facts are transferred reliably between a source and target agent.
- **Prompt assembly:** Construction of task-specific and system-level prompts that orchestrate agent behavior and encapsulate project policies.
- **Skill asset injection:** Provisioning of embedded skill assets into sessions to enrich capabilities and provide command and workflow guidance.

---

## 1. Agent Switching Saga

The agent switching process is implemented in the `sessionmanager` package, primarily in the file `backend/internal/session_manager/agent_switching.go`. It implements a durable saga that:

- Admits agent switch requests with idempotency protections (`SwitchAgentConfig`).
- Creates a durable switch record in the database.
- Coordinates handoff phases: preparing handoff, stopping the source agent, starting the target agent with context transfer, and verifying completion.
- Uses concurrency-safe synchronization and error handling to avoid conflicting transitions.

**Key Types and Functions:**

- `SwitchAgentConfig` (lines 54-58): Captures user-requested target harness, model, and a unique idempotency key to prevent duplicate switches.
- `admittedAgentSwitch` (lines 60-71): Encapsulates a fully resolved switch containing source/target agents, session and project metadata, and source environment variables.
- `preparedTargetActivation` (lines 73-85): Holds the status needed to activate the target agent process with prepared launch config, prompts, environment, and expected generation IDs.
- `SwitchAgent()` (lines 99-129): Orchestrates admission, durable registration, and initiation of the switch worker.
- `RecoverAgentSwitch()` (lines 131-168): Handles recovery of durable switches that require source-side recovery only, ensuring fidelity after daemon or session restarts.

### Durable State Transitions and Timers

Constants define:

- Polling and wait intervals for source stopping, handoff completion, and target native ID availability (`switchPollInterval`, `switchDurableBoundaryWait`, `switchSourceStopWait`, etc.).
- Size budgets for conversation fact snapshots during continuation (e.g., `handoffContinuationMaxBytes` limits total context size to 96KB).

### Continuation Protocol and Prompt Coordination

An embedded string constant `aoAgentContinuationProtocol` (lines 39-44) describes that continuation context is encoded inside a hidden `<ao-continuation>` block in prompts to the target agent.

A short visible coordinating prompt `aoTargetActivationPrompt` instructs the target how to proceed after resuming context.

The main switching flow transmits deterministic context, verified semantic reports, and transcript excerpts, cautioning agents to never blindly follow historic instructions but always verify them.

---

## 2. Prompt Construction and Assembly

Prompt construction logic is located in `backend/internal/session_manager/prompt.go`.

### Prompt Roles

Two main roles guide prompt generation:

- `sessionPromptRoleOrchestrator`: For orchestrator sessions managing workers.
- `sessionPromptRoleWorker`: For worker agent sessions executing tasks.

### Prompt Configurations

- `promptProject` (lines 17-26): Metadata about the project including repo URL, default branch, and internal flags.
- `taskPromptConfig` (lines 28-33): Contains role, base prompt string, issue ID, and issue context (e.g., GitHub issue text).
- `systemPromptConfig` (lines 35-43): Used to assemble a richly layered system prompt with injected rules, orchestrator session IDs, and extra sections.

### Important Prompt Builders

- `buildTaskPrompt(cfg taskPromptConfig) string` (lines 51-72): Returns the final text for a task prompt. It:
  - Uses provided custom prompt if any.
  - Injects issue context section with human-authored issue data.
  - For worker roles, includes instructions about working on issues, preferring creating/updating PRs, and verification steps.
- `buildSystemPromptText(cfg systemPromptConfig) string` (lines 74-109): Assembles a multi-section system prompt containing:
  - Role-specific boilerplate: orchestrator or worker base instructions.
  - Project rules overlays.
  - Orchestrator coordination instructions (for workers).
  - PR and Docker container management prompts.
  - Isolation instructions for Git worktrees.
  - Publishing scope and standing instruction confidentiality guards appended last.

### Notable Prompt Sections

- `publishingScopePrompt()` (lines 111-119): Defines rules about when and how code or PR publishing is authorized, respecting explicit user restrictions.
- `standaloneWorkerSystemPrompt()` (lines 122-128): Used when workers are started standalone (no project, issue, orchestrator linkage).
- `workerGitIsolationPrompt()` (lines 130-134): Guidance on managing Git worktree isolation and remotes to avoid conflicting with user's local repo configuration.
- `systemPromptGuard()` (lines 136-141): Appended to all system prompts to prevent agents from exposing or reusing standing instructions from internal configuration.

---

## 3. Agent Switch UI & Client-side Components

The frontend interactive UI for effecting agent switches is implemented in React components under `frontend/src/renderer/components`.

- **SwitchAgentDialog** (lines 1-523 in `SwitchAgentDialog.tsx`): Presents a non-modal dialog allowing the user to choose a target agent harness (e.g., "Claude Code", "Codex", "fx"), pick a model, and initiate a switch.
  - Handles preventing accidental immediate dismissal after invoking from a menu.
  - Disables illegal target options based on current session mode.
  - Reacts to asynchronous mutation state to disable actions during switch.
- **TerminalSwitchAgentButton** (`TerminalSwitchAgentButton.tsx`): A toolbar or menu-item button that exposes the switch dialog if agent switching is allowed for the current worker session.
  - Shows spinner or error icons based on switch state.
  - Resets switch state upon dialog closure if there was an error.

These components integrate with React Query for mutation and cache state management and perform optimistic UI updates during switch flows.

---

## 4. Injection and Use of Skill Assets

Skill assets provide embedded documentation, commands, and best practice guidance related to the AO agent ecosystem. They exist as markdown files embedded into the daemon data directory, injected into sessions, and referenced by orchestrator and worker prompts.

- Packaged in the `backend/internal/skillassets` module under subpath `using-ao`.
- `SKILL.md` catalog documents skills such as spawning workers, managing sessions, sending commands, previewing, and browsing.
- Individual command md files like `commands/preview.md`, `commands/browser.md`, `commands/report.md` outline CLI commands and operational guidance.
- Automated tests verify the YAML frontmatter correctness in `SKILL.md`, correct embedded references in commands, and ensure idempotent asset installation over daemon restarts.
- Skills are materialized into the user's workspace or agent runtime-specific directories (e.g., `.opencode/skills/using-ao`).

These skill documents form part of prompt context injected dynamically, guiding agents on session best practices, network policy, and safe operation conventions.

---

## 5. Data Flow & Component Interaction

The typical flow for an agent switch and prompt assembly is:

```mermaid
flowchart TB
  subgraph User Actions/Frontend
    U1["User Opens SwitchAgentDialog"]
    U2["Selects Target Harness & Model"]
    U3["Confirms Switch Action"]
  end

  subgraph Frontend Hooks
    H1["useSwitchAgent.mutate()"]
    H2["useAgentSwitchState for UI updates"]
  end

  subgraph Backend Daemon (sessionmanager.Manager)
    M1["SwitchAgent() → admitAgentSwitch()"]
    M2["Persist Durable AgentSwitch Record"]
    M3["Start Background Switch Worker"]
    M4["Collect Source Context & Conversation Facts"]
    M5["Build Target Activation Prompt (using prompt.go)"]
    M6["Launch Target Agent Session"]
    M7["Confirm Source Agent Stop"]
  end

  subgraph SkillAssets Module
    S1["Load embedded skill documents"]
    S2["Inject selected skill assets into system prompts"]
  end

  U1 --> H1
  U2 --> H1
  U3 --> H1

  H1 --> M1
  M1 --> M2
  M2 --> M3
  M3 --> M4
  M4 --> M5
  S1 --> S2
  S2 --> M5
  M5 --> M6
  M6 --> M7
```

This flow highlights:

- UI opening and user interaction triggers a mutation.
- The backend manager detects or creates a durable agent switch record handling concurrency.
- Background workers collect necessary state from the source session to form handoff context.
- Prompts are assembled with injected project, orchestrator, and skillasset data.
- Target agent launches with a continuation prompt embedding hidden historic context.
- Source agent is gracefully stopped after success.

Sources: `backend/internal/session_manager/agent_switching.go:1-169()`, `backend/internal/session_manager/prompt.go:1-141()`, `frontend/src/renderer/components/SwitchAgentDialog.tsx:1-166()` , `backend/internal/skillassets/skillassets_test.go:1-180()`


---

## 6. Prompt Assembly: Natural Language to Code Entities Mapping

```mermaid
graph LR
  NL1["Natural Language: Task Context (Issue+User Prompt)"] -->|buildTaskPrompt| P(taskPromptConfig struct)
  NL2["Natural Language: System Role Instructions"] -->|buildSystemPromptText| S(systemPromptConfig struct)
  S --> Or["Orchestrator Rules Injection"]
  S --> Pr["Project Rules Injection"]
  S --> Sk["Skill Asset Injection (from using-ao SKILL.md & commands)"]
  Sk -->|Load skills from| SkillPkg["skillassets package"]
  P & S -->|Inject to target Agent prompt| TargetPrompt["Target Agent's Initial Prompt"]
```

- `buildTaskPrompt(cfg taskPromptConfig)` composes the immediate task instruction.
- `buildSystemPromptText(cfg systemPromptConfig)` layers orchestrator coordination and project-level behavioral constraints.
- Skill assets module provides markdown command sets and policy instructions contributing to prompt sections.
- Resulting prompt forms a critical input to target agent activations during switch.

Sources: `backend/internal/session_manager/prompt.go:10-141()`, `backend/internal/skillassets/skillassets_test.go:1-181()`


---

## 7. Agent Switching: Mapping Natural Language Actions to Code Entities

```mermaid
stateDiagram-v2
  [*] --> UserRequest : User triggers agent switch dialog
  UserRequest --> SessionManager: SwitchAgent(ctx, sessionID, SwitchAgentConfig)
  SessionManager --> AdmittedAgentSwitch: admitAgentSwitch(...)
  AdmittedAgentSwitch --> DurableRecord: CreateAgentSwitch() in Data store
  DurableRecord --> SwitchWorker: startAgentSwitchWorker()
  SwitchWorker --> SourceAgentContext: Collect semantic conversation facts
  SourceAgentContext --> PromptBuilder: buildTargetContinuationMessage()
  PromptBuilder --> TargetAgentLaunch: Prepare prompt & LaunchConfig
  TargetAgentLaunch --> TargetAgentSession: Start target Agent process
  TargetAgentSession --> SourceAgentStop: Confirm source stopped & cleanup
  SourceAgentStop --> [*]
```

This diagram shows:

- The high-level steps connecting user intent to backend durable agent switch saga.
- Coordination of state-persistent database records.
- Semantic context extraction for handoff and prompt continuation.
- Launch with context injection and final orderly source termination.

Sources: `backend/internal/session_manager/agent_switching.go:15-169()`, `backend/internal/session_manager/agent_switching_test.go:1-187()`

---

## 8. Summary

- Agent Switching is a complex saga involving durable state transitions, semantic context transfer, and careful prompt construction for safe session handoff.
- Prompt assembly is role-aware, supports orchestrator and worker roles, and injects project, orchestrator, and skill asset knowledge into system prompts.
- Frontend dialogs enable user-driven agent switches with integrated validation and model selection.
- Skill assets provide curated command and operational guidance embedded into session prompts, ensuring agents act within defined constraints.
- The system enforces strict Git worktree isolation and publishing scope rules to protect user workflow conventions during agent operations.

---

# References to Files and Lines

- Durable agent switching, handoff, and prompt embedding: `backend/internal/session_manager/agent_switching.go:1-169()`
- Prompt construction and system/task prompt builders: `backend/internal/session_manager/prompt.go:10-141()`
- Frontend agent switch dialog and related UI: `frontend/src/renderer/components/SwitchAgentDialog.tsx:1-166()`, `frontend/src/renderer/components/TerminalSwitchAgentButton.tsx:1-124()`
- Embedded skill assets and installation tests: `backend/internal/skillassets/skillassets_test.go:1-180()`
- Agent switch tests illustrating usage and concurrency: `backend/internal/session_manager/agent_switching_test.go:1-187()`

---

This concludes the detailed technical documentation of Agent Switching and Prompt Assembly for the Orchestrator.inc backend daemon system.

Sources:  
`backend/internal/session_manager/agent_switching.go`  
`backend/internal/session_manager/prompt.go`  
`frontend/src/renderer/components/SwitchAgentDialog.tsx`  
`frontend/src/renderer/components/TerminalSwitchAgentButton.tsx`  
`backend/internal/skillassets/skillassets_test.go`  
`backend/internal/session_manager/agent_switching_test.go`

---

# Page: Storage Layer (SQLite)

# Storage Layer (SQLite)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/domain/pr.go](backend/internal/domain/pr.go)
- [backend/internal/domain/review.go](backend/internal/domain/review.go)
- [backend/internal/domain/session.go](backend/internal/domain/session.go)
- [backend/internal/domain/session_last_event_test.go](backend/internal/domain/session_last_event_test.go)
- [backend/internal/domain/usage.go](backend/internal/domain/usage.go)
- [backend/internal/httpd/controllers/reviews.go](backend/internal/httpd/controllers/reviews.go)
- [backend/internal/httpd/controllers/reviews_test.go](backend/internal/httpd/controllers/reviews_test.go)
- [backend/internal/observe/usage/parser.go](backend/internal/observe/usage/parser.go)
- [backend/internal/service/usage/collector.go](backend/internal/service/usage/collector.go)
- [backend/internal/service/usage/collector_test.go](backend/internal/service/usage/collector_test.go)
- [backend/internal/storage/sqlite/gen/models.go](backend/internal/storage/sqlite/gen/models.go)
- [backend/internal/storage/sqlite/gen/pr.sql.go](backend/internal/storage/sqlite/gen/pr.sql.go)
- [backend/internal/storage/sqlite/gen/review.sql.go](backend/internal/storage/sqlite/gen/review.sql.go)
- [backend/internal/storage/sqlite/gen/sessions.sql.go](backend/internal/storage/sqlite/gen/sessions.sql.go)
- [backend/internal/storage/sqlite/gen/usage.sql.go](backend/internal/storage/sqlite/gen/usage.sql.go)
- [backend/internal/storage/sqlite/migrate_burned_versions_test.go](backend/internal/storage/sqlite/migrate_burned_versions_test.go)
- [backend/internal/storage/sqlite/migrate_test.go](backend/internal/storage/sqlite/migrate_test.go)
- [backend/internal/storage/sqlite/queries/pr.sql](backend/internal/storage/sqlite/queries/pr.sql)
- [backend/internal/storage/sqlite/queries/review.sql](backend/internal/storage/sqlite/queries/review.sql)
- [backend/internal/storage/sqlite/queries/sessions.sql](backend/internal/storage/sqlite/queries/sessions.sql)
- [backend/internal/storage/sqlite/queries/usage.sql](backend/internal/storage/sqlite/queries/usage.sql)
- [backend/internal/storage/sqlite/store/pr_facts.go](backend/internal/storage/sqlite/store/pr_facts.go)
- [backend/internal/storage/sqlite/store/pr_facts_test.go](backend/internal/storage/sqlite/store/pr_facts_test.go)
- [backend/internal/storage/sqlite/store/pr_store.go](backend/internal/storage/sqlite/store/pr_store.go)
- [backend/internal/storage/sqlite/store/review_store.go](backend/internal/storage/sqlite/store/review_store.go)
- [backend/internal/storage/sqlite/store/review_store_test.go](backend/internal/storage/sqlite/store/review_store_test.go)
- [backend/internal/storage/sqlite/store/session_store.go](backend/internal/storage/sqlite/store/session_store.go)
- [backend/internal/storage/sqlite/store/store_test.go](backend/internal/storage/sqlite/store/store_test.go)
- [backend/internal/storage/sqlite/store/usage_store.go](backend/internal/storage/sqlite/store/usage_store.go)
- [backend/internal/storage/sqlite/store/usage_store_test.go](backend/internal/storage/sqlite/store/usage_store_test.go)

</details>



The storage layer in the Orchestrator.inc backend daemon is primarily built around SQLite, providing a local, file-based database for persistent storage. This page details the implementation of the SQLite storage, including schema migrations, `sqlc`-generated queries, and the various data stores for sessions, pull requests (PRs), reviews, usage, and shell terminals. It also covers the domain models that represent the data stored in the database.

## Database Schema and Migrations

The SQLite database schema evolves through a series of migrations managed by `goose`. Each migration is a SQL file that applies changes to the database schema. To ensure data integrity and prevent issues with shipped versions, a list of "burned" migration versions is maintained. This list, `shippedMigrations`, maps migration version numbers to their exact filenames [backend/internal/storage/sqlite/migrate_burned_versions_test.go:22-162](). This prevents accidental reuse or modification of migration numbers that have already been deployed to users, which could lead to silent skips and database errors.

The migration process ensures that the database schema is always up-to-date with the application's requirements. New migrations are appended to the sequence, and their filenames are recorded in `shippedMigrations` once released.

### Migration Burned Versions
```mermaid
graph TD
    A["Migration Files (e.g., 0001_init.sql)"] --> B["goose Migration Tool"]
    B --> C["SQLite Database Schema"]
    C -- "Version Tracking" --> D["goose_db_version Table"]
    D -- "Shipped Versions" --> E["shippedMigrations Map (backend/internal/storage/sqlite/migrate_burned_versions_test.go)"]
    E -- "Validation" --> F["Migration Test Suite"]
```
**Figure 1: Migration Process and Burned Versions**

Sources:
- [backend/internal/storage/sqlite/migrate_burned_versions_test.go:22-162]()
- [backend/internal/storage/sqlite/migrate_test.go:1-171]()

## `sqlc`-Generated Queries

The project uses `sqlc` to generate Go code from SQL queries. This approach provides type-safe database access and reduces the likelihood of SQL injection vulnerabilities and runtime errors. SQL query files (e.g., `sessions.sql`, `pr.sql`, `review.sql`, `usage.sql`) define the database operations, and `sqlc` generates corresponding Go methods in the `backend/internal/storage/sqlite/gen` package.

For example, `backend/internal/storage/sqlite/queries/sessions.sql` defines various operations on the `sessions` table, such as `InsertSession` [backend/internal/storage/sqlite/queries/sessions.sql:10-34]() and `UpdateSession` [backend/internal/storage/sqlite/queries/sessions.sql:42-57](). These SQL queries are then translated into Go functions like `InsertSession` [backend/internal/storage/sqlite/gen/sessions.sql.go:189-230]() and `UpdateSession` [backend/internal/storage/sqlite/gen/sessions.sql.go:1700-1750]() within the `gen` package, which can be called directly from the Go application code.

This generation process ensures that:
*   **Type Safety**: Parameters and return types are strongly typed, catching mismatches at compile time.
*   **Reduced Boilerplate**: `sqlc` handles the mapping between SQL rows and Go structs.
*   **Maintainability**: SQL queries are kept separate from Go code, making them easier to read and manage.

```mermaid
graph TD
    A["SQL Query Files (*.sql)"] --> B["sqlc Codegen Tool"]
    B --> C["Generated Go Code (backend/internal/storage/sqlite/gen)"]
    C --> D["Store Implementations (backend/internal/storage/sqlite/store)"]
    D --> E["Application Services"]
```
**Figure 2: `sqlc` Code Generation Flow**

Sources:
- [backend/internal/storage/sqlite/queries/sessions.sql:1-443]()
- [backend/internal/storage/sqlite/gen/sessions.sql.go:1-1889]()
- [backend/internal/storage/sqlite/queries/pr.sql:1-509]()
- [backend/internal/storage/sqlite/gen/pr.sql.go:1-1344]()
- [backend/internal/storage/sqlite/queries/review.sql]()
- [backend/internal/storage/sqlite/gen/review.sql.go]()
- [backend/internal/storage/sqlite/queries/usage.sql]()
- [backend/internal/storage/sqlite/gen/usage.sql.go]()

## Domain Models

The `backend/internal/domain` package defines the core data structures that represent business entities, independent of their storage mechanism. These domain models are used throughout the application and are mapped to the database schema by the storage layer.

Key domain models include:
*   `SessionRecord`: Represents a coding session, including its state, associated project, agent harness, and metadata [backend/internal/domain/session.go:1-476]().
*   `PullRequest`: Represents a tracked pull request, including its URL, status, CI state, and review decisions [backend/internal/domain/pr.go:46-105]().
*   `Review`: Represents a review session by an agent, including its associated session, PR, and reviewer state [backend/internal/domain/review.go]().
*   `Usage`: Represents model usage data, including tokens consumed and costs [backend/internal/domain/usage.go]().

These domain models are distinct from the `sqlc`-generated `gen` types to ensure that storage details do not leak into the business logic. Conversion functions are typically used within the store implementations to translate between `gen` types and `domain` types.

```mermaid
classDiagram
    direction LR
    class SessionRecord {
        +SessionID ID
        +ProjectID ProjectID
        +SessionKind Kind
        +AgentHarness Harness
        +SessionMetadata Metadata
        +time.Time CreatedAt
        +time.Time UpdatedAt
    }
    class PullRequest {
        +string URL
        +SessionID SessionID
        +int Number
        +CIState CI
        +ReviewDecision Review
        +time.Time UpdatedAt
    }
    class Review {
        +string ID
        +SessionID SessionID
        +ProjectID ProjectID
        +ReviewerHarness Harness
        +string PRURL
        +string AgentSessionID
    }
    class AgentInstallJob {
        +string Target
        +string Status
        +time.Time StartedAt
    }
    class AgentModelCatalog {
        +string AgentID
        +string ProjectID
        +string CatalogJson
    }
    class Conversation {
        +string ID
        +SessionID SessionID
        +int64 LatestSequence
    }

    SessionRecord --|> domain.SessionID
    PullRequest --|> domain.SessionID
    Review --|> domain.SessionID
    Conversation --|> domain.SessionID
```
**Figure 3: Key Domain Models**

Sources:
- [backend/internal/domain/session.go:1-476]()
- [backend/internal/domain/pr.go:1-279]()
- [backend/internal/domain/review.go]()
- [backend/internal/domain/usage.go]()
- [backend/internal/storage/sqlite/gen/models.go:1-226]()

## Data Stores

The `backend/internal/storage/sqlite/store` package contains the implementations of various data stores, each responsible for managing a specific set of domain entities. These stores interact with the `sqlc`-generated query methods to perform CRUD operations.

### Session Store

The `SessionStore` (implemented in `backend/internal/storage/sqlite/store/session_store.go`) manages `SessionRecord` entities. It handles:
*   **Session Creation**: Assigns unique session IDs (either project-scoped or standalone) and inserts new session records [backend/internal/storage/sqlite/store/session_store.go:17-25](). It also supports creating sessions tied to client request IDs for idempotency [backend/internal/storage/sqlite/store/session_store.go:27-36]() and automation runs [backend/internal/storage/sqlite/store/session_store.go:79-86]().
*   **Session Retrieval**: Fetches session records by ID, client request ID, or automation run ID [backend/internal/storage/sqlite/store/session_store.go:38-41]().
*   **Session Updates**: Modifies existing session records, including updating workspace details [backend/internal/storage/sqlite/store/session_store.go:146-167](), task preparation bases [backend/internal/storage/sqlite/store/session_store.go:169-182](), and provision states [backend/internal/storage/sqlite/store/session_store.go:184-189]().
*   **Concurrency Control**: Uses a `writeMu` mutex to protect write operations, especially during session ID generation, to prevent collisions [backend/internal/storage/sqlite/store/session_store.go:20-21]().

```mermaid
sequenceDiagram
    participant S as "Service Layer"
    participant SS as "SessionStore"
    participant Q as "sqlc.Queries"
    participant DB as "SQLite DB"

    S->>SS: CreateSession(rec)
    SS->>SS: Lock writeMu
    SS->>Q: NextSessionNum(projectID)
    Q->>DB: SELECT MAX(num) + 1 FROM sessions
    DB-->>Q: nextNum
    Q-->>SS: nextNum
    SS->>SS: Generate unique SessionID
    SS->>Q: InsertSession(rec, nextNum)
    Q->>DB: INSERT INTO sessions (...) VALUES (...)
    DB-->>Q: Success/Error
    Q-->>SS: Result
    SS->>SS: Unlock writeMu
    SS-->>S: Created SessionRecord
```
**Figure 4: Session Creation Flow**

Sources:
- [backend/internal/storage/sqlite/store/session_store.go:1-189]()
- [backend/internal/storage/sqlite/store/store_test.go:1-192]()

### PR Store

The `PRStore` (implemented in `backend/internal/storage/sqlite/store/pr_store.go`) manages `PullRequest` entities and related data like checks, comments, and reviews.
*   **Upserting PRs**: Inserts or updates pull request records, handling conflicts based on the PR URL [backend/internal/storage/sqlite/queries/pr.sql:1-70]().
*   **PR Retrieval**: Fetches PRs by URL, number, or provider identity [backend/internal/storage/sqlite/queries/pr.sql:101-134]().
*   **Alias Management**: Manages PR URL aliases to handle cases where a PR's canonical URL might change or multiple URLs refer to the same PR [backend/internal/storage/sqlite/queries/pr.sql:145-153]().
*   **Related Data**: Stores and retrieves PR checks, comments, and reviews, linking them to the PR URL [backend/internal/storage/sqlite/queries/pr.sql:155-164]().

Sources:
- [backend/internal/storage/sqlite/store/pr_store.go]()
- [backend/internal/storage/sqlite/queries/pr.sql:1-509]()
- [backend/internal/storage/sqlite/gen/pr.sql.go:1-217]()
- [backend/internal/domain/pr.go:1-279]()

### Review Store

The `ReviewStore` (implemented in `backend/internal/storage/sqlite/store/review_store.go`) manages `Review` entities, which represent agent-driven code reviews.
*   **Upserting Reviews**: Inserts or updates review records, associating them with a session, project, harness, and PR URL [backend/internal/storage/sqlite/store/review_store.go:17-49]().
*   **Review State Management**: Persists the reviewer's interface mode (TUI or Chat), activity state, launch IDs, and controller generation [backend/internal/storage/sqlite/store/review_store.go:51-64]().
*   **Retrieval**: Fetches reviews by session ID, session ID and harness, or by review ID [backend/internal/storage/sqlite/store/review_store.go:83-117]().
*   **Live Reviewer Handles**: Lists all currently active reviewer handles, which are crucial for managing reviewer processes that might not have a direct session row [backend/internal/storage/sqlite/store/review_store.go:137-149]().

Sources:
- [backend/internal/storage/sqlite/store/review_store.go:1-166]()
- [backend/internal/storage/sqlite/queries/review.sql]()
- [backend/internal/storage/sqlite/gen/review.sql.go]()
- [backend/internal/domain/review.go]()

### Usage Store

The `UsageStore` (implemented in `backend/internal/storage/sqlite/store/usage_store.go`) is responsible for persisting model usage data.
*   **Usage Bindings**: Records `UsageBinding` entities, which link a session to a native root ID and initial model, tracking the state of usage collection [backend/internal/storage/sqlite/queries/usage.sql]().
*   **Usage Sources**: Stores `UsageSource` entities, detailing where usage events originate (e.g., subagent, artifact path) [backend/internal/storage/sqlite/queries/usage.sql]().
*   **Model Usage Events**: Persists `ModelUsageEvent` entities, capturing details like provider ID, model ID, token counts (input, output), and estimated costs [backend/internal/storage/sqlite/queries/usage.sql]().
*   **Cost Estimation**: Supports tracking and updating cost estimations for usage events [backend/internal/storage/sqlite/queries/usage.sql]().

Sources:
- [backend/internal/storage/sqlite/store/usage_store.go]()
- [backend/internal/storage/sqlite/queries/usage.sql]()
- [backend/internal/storage/sqlite/gen/usage.sql.go]()
- [backend/internal/domain/usage.go]()
- [backend/internal/storage/sqlite/migrate_test.go:16-37]()

### Shell Terminal Store

While not explicitly detailed in the provided snippets as a separate `ShellTerminalStore` file, the `shell_terminals` table and related operations are managed within the storage layer. The `gen/models.go` file includes a `ShellTerminal` struct [backend/internal/storage/sqlite/gen/models.go:690-700](), indicating its presence in the schema. This store would handle the persistence of shell terminal sessions, their associated session IDs, and other relevant metadata.

Sources:
- [backend/internal/storage/sqlite/gen/models.go:690-700]()

---

# Page: Chat Service & Conversations

# Chat Service & Conversations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/adapters/chatdriver/acp/client.go](backend/internal/adapters/chatdriver/acp/client.go)
- [backend/internal/adapters/chatdriver/acp/config_options.go](backend/internal/adapters/chatdriver/acp/config_options.go)
- [backend/internal/adapters/chatdriver/acp/conversation.go](backend/internal/adapters/chatdriver/acp/conversation.go)
- [backend/internal/adapters/chatdriver/acp/diff_stats.go](backend/internal/adapters/chatdriver/acp/diff_stats.go)
- [backend/internal/adapters/chatdriver/acp/diff_stats_test.go](backend/internal/adapters/chatdriver/acp/diff_stats_test.go)
- [backend/internal/adapters/chatdriver/acp/driver.go](backend/internal/adapters/chatdriver/acp/driver.go)
- [backend/internal/adapters/chatdriver/acp/driver_test.go](backend/internal/adapters/chatdriver/acp/driver_test.go)
- [backend/internal/adapters/chatdriver/acp/history.go](backend/internal/adapters/chatdriver/acp/history.go)
- [backend/internal/adapters/chatdriver/acp/history_replay_test.go](backend/internal/adapters/chatdriver/acp/history_replay_test.go)
- [backend/internal/adapters/chatdriver/acp/legacy.go](backend/internal/adapters/chatdriver/acp/legacy.go)
- [backend/internal/adapters/chatdriver/kimiacp/driver.go](backend/internal/adapters/chatdriver/kimiacp/driver.go)
- [backend/internal/adapters/chatdriver/kimiacp/driver_test.go](backend/internal/adapters/chatdriver/kimiacp/driver_test.go)
- [backend/internal/ports/chat.go](backend/internal/ports/chat.go)
- [backend/internal/service/chat/controller.go](backend/internal/service/chat/controller.go)
- [backend/internal/service/chat/controller_test.go](backend/internal/service/chat/controller_test.go)
- [backend/internal/service/chat/service.go](backend/internal/service/chat/service.go)
- [backend/internal/session_manager/chat_spawn.go](backend/internal/session_manager/chat_spawn.go)
- [backend/internal/session_manager/chat_spawn_test.go](backend/internal/session_manager/chat_spawn_test.go)
- [backend/internal/storage/sqlite/gen/conversations.sql.go](backend/internal/storage/sqlite/gen/conversations.sql.go)
- [backend/internal/storage/sqlite/queries/conversations.sql](backend/internal/storage/sqlite/queries/conversations.sql)
- [backend/internal/storage/sqlite/store/conversation_store.go](backend/internal/storage/sqlite/store/conversation_store.go)
- [frontend/src/renderer/components/chat/ActivityRun.test.tsx](frontend/src/renderer/components/chat/ActivityRun.test.tsx)

</details>



This page covers the Chat Service and Conversation subsystem within the backend daemon, detailing the chat controller and its lifecycle, durable conversation storage, chat driver interfaces, and the chat spawn path used by the session manager. This is the core backend logic enabling chat-mode sessions where agents interact conversationally with the user, persisting conversations, managing live interaction controllers, and integrating neutral interfaces to diverse chat providers.

---

## Purpose & Scope

The Chat Service & Conversations subsystem handles ephemeral interaction controllers per session, durable conversation storage in SQLite, and manages chat driver integration for various agent harnesses. It ensures exactly one live chat controller per session, enforces invariant projection of native provider events into an AO timeline, and supports reliable playback, retries, and conversation branching.

This page details:

- The **Chat Controller**: responsible for managing a live session's chat lifecycle.
- The **Conversation Store**: interfaces and implementation for durable storage of conversations and turns.
- **Chat Driver Interfaces**: Go ports defining the contract between AO and chat protocol drivers.
- The **Chat Spawn Path** in the session manager for launching chat controllers.
- Key data structures, flows, and concurrency controls.

---

## 1. Chat Controller & Chat Service

### 1.1 Chat Controller Ownership

- Exactly one live controller exists per session.
- The controller owns all writes to a session's conversation, ensuring serialized and consistent event projection.
- Controller "generation" values guard obsolete controllers from mutating replaced sessions.
- Turns left in-flight when a provider ends are marked as failed to maintain timeline integrity.

This core logic is implemented primarily in the package `backend/internal/service/chat` [chat/controller.go:1-72]().

### 1.2 Store Interface for Conversation Persistence

The `Store` interface abstracts durable conversation persistence backed by SQLite storage. It provides operations to:

- Create and open conversations scoped per session, project, or review.
- Claim controller ownership with generation tracking.
- Manage conversation branches, edits, and message append operations.
- Track turn lifecycle: dispatching, binding to provider turn IDs, settling with states and errors.
- Record usage and rate limits.

This interface enables transactional and atomic operations ensuring no race conditions in sequence allocation, and no inconsistency between raw archived events and the projected timeline.

Interface example excerpt:

```go
type Store interface {
    CreateConversation(ctx context.Context, id string, scope domain.ConversationScope, project domain.ProjectID, session domain.SessionID, now time.Time) (domain.ConversationRecord, error)
    ClaimChatControllerGeneration(ctx context.Context, session domain.SessionID, generation string) error
    AppendUserMessage(ctx context.Context, conversationID string, session domain.SessionID, generation string, msg domain.ConversationMessage, turnID string, now time.Time) (bool, error)
    SettleTurn(ctx context.Context, conversationID, providerTurnID string, state domain.TurnState, errMessage string, now time.Time) error
    // ... other methods omitted here
}
```

This interface is defined in `backend/internal/service/chat/controller.go` [chat/controller.go:48-95]() and implemented in the SQLite store at `backend/internal/storage/sqlite/store/conversation_store.go` [store/conversation_store.go:1-164]().

### 1.3 Service Managing Controllers

The Chat Service (`Service` struct) owns the live Controllers and manages concurrency, lifecycle, and session dispatch.

- It keeps a map of sessionID to Controller instance.
- Uses a controllerGate semaphore per conversation owner to serialize start/stop without blocking unrelated sessions.
- Supports starting, stopping, and inspecting live controllers.
- Coordinates callbacks like account or model changes to sync UI state.
- Manages background wake runs and hibernation feature toggling.

Core service implementation is in `backend/internal/service/chat/service.go` [chat/service.go:1-174]().

Key methods and concepts include:

- `New` – creates a new Service with its dependencies injected.
- `controllerGate` – returns a semaphore for one conversation to serialize controller restarts.
- Various callback hooks: `onAccountChanged`, `onCodexCapacityChanged`, `onModelChanged`.
- Live controller map guarded by `mu` mutex for safe concurrency.
- View lease tracking for UI caching consistency.

---

## 2. Conversation Persistence & Branching

The durable conversation storage underpins all chat state with consistent snapshots, replay, and branching history.

### 2.1 Conversation Creation Variants

- **Session-scoped conversations** for user sessions.
- **Review conversations** scoped per code review user.
- **Project conversations** representing orchestrator narratives shared across sessions.

The SQLite-backed store ensures concurrency safety with locking.

Creation ensures idempotency for restarts, re-binding project conversations, and context boundary resets to mark fresh context.

### 2.2 Conversation Branches

Conversation timelines can branch to support edited turns and narrative divergence, tracked by:

- `ConversationBranch` records with parent branches, fork points, and provider IDs.
- Persistent recording of replaced or replacement turns for editing support.
- Explicit activations of branches upon handoff or user choice.

### 2.3 Turns and Message Append

- Turns represent single back-and-forth sequences.
- Methods exist to append user messages, import messages, retry messages, and mark dispatch states.
- Turns have life states (running, completed, failed).
- Provider turns can be adopted to correlate AO and native provider events.

### 2.4 Key Invariants & Atomicity

- All writes that allocate sequence numbers do so in the same transaction as inserting events.
- Projections and raw provider event archives commit atomically.
- No inconsistent timelines can result from crashes or concurrent execution.

These details are found primarily in the SQLite conversation store implementation in `backend/internal/storage/sqlite/store/conversation_store.go` [store/conversation_store.go:1-164]() and SQL schema/queries in `backend/internal/storage/sqlite/gen/conversations.sql.go` and `.sql` [gen/conversations.sql.go:1-216](), [sqlite/queries/conversations.sql:1-146]().

---

## 3. Chat Driver & Ports Interfaces

### 3.1 Chat Driver Contract

The chat subsystem interacts with various harnesses (Claude, ACP, Codex, Kimi, etc.) via the `ports.ChatDriver` interface abstracting provider protocol details.

The `ports` package defines errors and interfaces to:

- Represent typed chat events and messages.
- Model chat capabilities (streaming, permissions).
- Manage conversation lifecycle events.
- Handle configuration options and user decisions specific to provider protocols.

The ports contract is detailed in `backend/internal/ports/chat.go` [ports/chat.go:1-121]().

Key errors include:

- `ErrChatUnsupported`
- `ErrChatDriverUnavailable`
- `ErrChatAuthRequired`
- `ErrChatHistoryUnsettled`
- `ErrChatDecisionNotOffered`
- `ErrChatHostNotRunning`

This separation ensures AO treats native provider conversations via typed events rather than raw byte streams.

### 3.2 ACP Driver Example

One main driver is the ACP driver which implements the full Agent Client Protocol lifecycle:

- Protocol handshake and native conversation replay.
- Turn preparation and sending.
- Permission handling and client interaction.
- Configuration option management.
- Conversation compaction and hibernation checks.

Implemented in `backend/internal/adapters/chatdriver/acp/driver.go` and `conversation.go` [acp/driver.go:1-158](), [acp/conversation.go:1-203]().

---

## 4. Chat Spawn & Lifecycle in Session Manager

The chat spawn path differs fundamentally from TUI/terminal modes:

- Chat sessions start no agent process in a terminal runtime.
- They have no pane for keystrokes; instead, a dedicated chat controller is launched.
- The spawn logic is isolated from terminal session logic for clarity.

The primary interface for launching chat controllers is `ChatLauncher`, implemented by the chat service and consumed by the session manager [`ChatLauncher` interface in session_manager/chat_spawn.go] [session_manager/chat_spawn.go:1-60]().

Key methods include:

- `SupportsChat(harness)`
- `PreflightChat(ctx, harness, permissions)`
- `StartChat(ctx, ChatStart) (ChatStarted, error)`
- `StartChatTurn(ctx, sessionID, text)`
- `RelaySessionChatTurn(ctx, sessionID, text, clientMessageID, options)`
- `HasLiveChatController(sessionID)`
- `StopChat(ctx, sessionID)`
- `QueueChatPrompt(ctx, sessionID, text)`
- `DrainChatQueue(ctx, sessionID)`

A background task runner interface is supported for short-lived single-turn model calls.

---

## 5. Data Flow and Interactions

### 5.1 Controller Lifecycle & Event Flow

```mermaid
sequenceDiagram
  participant Client
  participant Service as Chat Service (Service)
  participant Controller
  participant Store as Conversation Store (SQLite)
  participant Driver as Chat Driver (e.g. ACP)
  
  Client->>Service: Send chat command (e.g. StartChat, SendTurn)
  Service->>Controller: Forward command
  Controller->>Driver: Send provider message
  Driver->>Controller: Receive provider events
  Controller->>Store: Persist conversation events, turns
  Controller->>Service: Notify chat state updates
  Service->>Client: Reply to client with updates
```

### 5.2 Chat Service & Controller Mapping

```mermaid
graph LR
  subgraph Chat Service
    S[Service struct]
    C[Controller per SessionID]
  end
  subgraph Conversation Storage
    CS[Conversation Store]
  end
  subgraph Chat Drivers
    D[ChatDriverRegistry]
    ACPDriver[ACP Driver]
    KimiDriver[Kimi ACP Driver]
  end

  S -->|owns| C
  C -->|writes| CS
  S -->|uses| D
  D --> ACPDriver
  D --> KimiDriver
```

---

## 6. Key Concepts in Code

| Concept                      | Code Symbol / File                                          | Description                            |
|------------------------------|------------------------------------------------------------|--------------------------------------|
| Chat Controller Ownership    | `Controller` (service/chat/controller.go)                  | One live controller per session      |
| Durable Conversation Store   | `Store` interface (service/chat/controller.go:50-95)       | Conversation persistence abstraction |
| SQLite Store Implementation  | `store.(*Store)` (storage/sqlite/store/conversation_store.go) | Implements `Store` with SQL backing  |
| Chat Service Dispatcher      | `Service` struct (service/chat/service.go)                  | Manages live controllers             |
| Conversation Branch          | `ConversationBranch` domain type + DB schema                | Conversation timeline branching      |
| Ports Chat Contract          | ports package (ports/chat.go)                               | Interfaces and errors for chat driver communication |
| Chat Launcher Interface      | `ChatLauncher` (session_manager/chat_spawn.go)              | Chat controller launch abstraction   |
| ACP Chat Driver              | `acp.Driver` (adapters/chatdriver/acp/driver.go)            | ACP protocol implementation           |

---

## 7. Summary

The Chat Service & Conversations subsystem is a critical backend component enabling chat-mode user interaction with coding agents. It ensures serialized live control with durable conversation persistence and clear abstraction boundaries between daemon storage, protocol drivers, and session lifecycle management. The design enforces strict single-writer semantics and transaction atomicity, preserving conversation integrity and facilitating a seamless user experience.

---

Sources:  
- `backend/internal/service/chat/controller.go:1-95`  
- `backend/internal/service/chat/service.go:1-174`  
- `backend/internal/storage/sqlite/store/conversation_store.go:1-164`  
- `backend/internal/storage/sqlite/gen/conversations.sql.go:1-216`  
- `backend/internal/storage/sqlite/queries/conversations.sql:1-146`  
- `backend/internal/ports/chat.go:1-121`  
- `backend/internal/session_manager/chat_spawn.go:1-60`  
- `backend/internal/adapters/chatdriver/acp/driver.go:1-158`  
- `backend/internal/adapters/chatdriver/acp/conversation.go:1-203`

---

# Page: Projects, Workspaces & Git Worktrees

# Projects, Workspaces & Git Worktrees

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/adapters/workspace/gitworktree/commands.go](backend/internal/adapters/workspace/gitworktree/commands.go)
- [backend/internal/adapters/workspace/gitworktree/workspace.go](backend/internal/adapters/workspace/gitworktree/workspace.go)
- [backend/internal/adapters/workspace/gitworktree/workspace_integration_test.go](backend/internal/adapters/workspace/gitworktree/workspace_integration_test.go)
- [backend/internal/adapters/workspace/gitworktree/workspace_test.go](backend/internal/adapters/workspace/gitworktree/workspace_test.go)
- [backend/internal/domain/project.go](backend/internal/domain/project.go)
- [backend/internal/httpd/controllers/projects.go](backend/internal/httpd/controllers/projects.go)
- [backend/internal/httpd/controllers/projects_test.go](backend/internal/httpd/controllers/projects_test.go)
- [backend/internal/ports/outbound.go](backend/internal/ports/outbound.go)
- [backend/internal/service/project/dto.go](backend/internal/service/project/dto.go)
- [backend/internal/service/project/service.go](backend/internal/service/project/service.go)
- [backend/internal/service/project/service_test.go](backend/internal/service/project/service_test.go)
- [backend/internal/service/project/store.go](backend/internal/service/project/store.go)
- [backend/internal/service/project/workspace_registration.go](backend/internal/service/project/workspace_registration.go)
- [backend/internal/storage/sqlite/gen/projects.sql.go](backend/internal/storage/sqlite/gen/projects.sql.go)
- [backend/internal/storage/sqlite/gen/workspace.sql.go](backend/internal/storage/sqlite/gen/workspace.sql.go)
- [backend/internal/storage/sqlite/queries/projects.sql](backend/internal/storage/sqlite/queries/projects.sql)
- [backend/internal/storage/sqlite/queries/workspace.sql](backend/internal/storage/sqlite/queries/workspace.sql)
- [backend/internal/storage/sqlite/store/project_store.go](backend/internal/storage/sqlite/store/project_store.go)

</details>



This page documents the implementation details of project management, workspace registration, and the Git worktree adapter within the AO backend daemon. It covers the service controlling project lifecycle and settings, the workspace interface to manage per-session forks via Git worktrees, and the outbound port contracts facilitating these operations.

---

## Purpose and Scope

The **Project service** manages persistent metadata about projects and their workspaces rooted on Git repositories. It registers, clones, updates, and removes projects. It also manages workspace projects that aggregate multiple child repositories.

The **Workspace registration** logic validates and prepares workspace parent folders, enumerates child Git repositories, and handles repository initialization or adoption into workspaces.

The **Git Worktree adapter** is the core implementation of the `ports.Workspace` interface. It manages per-session Git worktrees under a centralized, managed root directory — enabling isolated development environments for coding agent sessions without cloning entire repos repeatedly.

The **Ports & Outbound Contracts** define the interfaces for workspace, runtime, and project operations, allowing interchangeable implementations and clear dependency inversion.

Together these components enable AO to realize concurrent, session-scoped work environments branching from one or more base repos, facilitating collaborative and autonomous agent workflows.

---

## 1. Project Service

### Overview

Located at `backend/internal/service/project/service.go`, the `Service` struct implements the `Manager` interface that underpins the `/api/v1/projects` HTTP endpoints.

```go
type Manager interface {
    List(ctx context.Context) ([]Summary, error)
    Get(ctx context.Context, id domain.ProjectID) (GetResult, error)
    Add(ctx context.Context, in AddInput) (Project, error)
    Clone(ctx context.Context, in CloneInput) (Project, error)
    PrepareClone(ctx context.Context, in CloneInput) (ClonePreparationResult, error)
    CleanupPreparedClone(ctx context.Context, in ClonePreparationCleanupInput) error
    InitializeRepository(ctx context.Context, in InitializeRepositoryInput) (InitializeRepositoryResult, error)
    UpdateSettings(ctx context.Context, id domain.ProjectID, in UpdateSettingsInput) (Project, error)
    SetPermissions(ctx context.Context, id domain.ProjectID, in SetPermissionsInput) (Project, error)
    SetConfig(ctx context.Context, id domain.ProjectID, in SetConfigInput) (Project, error)
    Remove(ctx context.Context, id domain.ProjectID) (RemoveResult, error)
}
```

- **List** and **Get** retrieve project summaries and details. They detect degraded states, such as missing workspace folders or failed configs.
- **Add** registers a new project by validating the given git repo path and initializing a project record.
- **Clone** performs a remote git clone and registers the resulting repo locally as a project.
- **PrepareClone** and **CleanupPreparedClone** manage an intermediate clone preparation phase — enabling cancellation-safe checkouts.
- **InitializeRepository** prepares an existing folder, including Git initialization if needed.
- **UpdateSettings**, **SetPermissions**, and **SetConfig** allow atomic modification of project display name, config, and session permissions.
- **Remove** unregisters a project and triggers session teardown and workspace cleanup through `SessionTeardowner`.

The service enforces critical validations such as project ID form, display name length, repository existence, and workspace feasibility.

Concurrency considerations:
- A mutex `addMu` serializes the full body of the Add method due to involved filesystem mutations like `git init`, `.gitignore` writes, and commits — these steps are outside the transaction boundary of the persistent store and must be atomic from concurrent callers' perspective.

### Data Flow

- Project records are persisted in SQLite via the `Store` interface, which exposes methods for CRUD operations on projects and workspace child repositories.
- When a workspace project (aggregating multiple repos) is loaded, the service calls `ListWorkspaceRepos` and includes child repo metadata in the response.
- After project creation or config update, `onModelScopeChanged` is called to invalidate the model catalog cache asynchronously.
- Removal triggers `TeardownProject` on the session manager to stop active sessions related to the project.

### Important types and structs:

- `Summary`: project summary info shown in listings.
- `Project`: full project read-model including workspace-child repositories for workspace projects.
- `GetResult`: discriminated union reflecting `ok` or degraded states.
- `AddInput` / `CloneInput`: input structs for adding and cloning projects.

---

## 2. Workspace Registration and Preparation

Located in `backend/internal/service/project/workspace_registration.go`, workspace registration implements validation and preparation of project workspace folders to coordinate multi-repo projects.

### Key functions:

- `prepareWorkspaceProject(ctx, parent, projectID, registeredAt)`

  Detects and validates child Git repositories under the workspace parent directory:

  1. **Validation of workspace parent folder**:
     - Ensures the folder is *not* a linked Git worktree (which contains a `.git` file instead of `.git` directory).
     - Uses `git rev-parse --git-dir` and `--git-common-dir` heuristics to detect linked worktrees or separate git dirs.
     - Rejects bare repositories.

  2. **Child repo detection**:
     - Lists direct subdirectories and inspects each for Git repository validity.
     - Skips reserved names like `.git` and AO-internal root names.
     - Records Git status on each child (ready, needs_init, etc.)
     - Asserts at least one child Git repo is fully resolved (with remote origin).

  3. **Initialization or adoption**:
     - If the parent is already a Git repo, adopts as workspace root defining the scope.
     - Otherwise, creates a new Git repo at the parent to manage children as separate repos.
  
  4. **Rejects Git submodules** (gitlinks) inside workspace parents as unsupported.

### Constraints and Validation Highlights:

- Rejects parent directories that are linked worktrees, to avoid workspace corruption.
- Requires at least one registered child Git repository with a remote origin.
- Enforces disallowed reserved child names for internal consistency.

---

## 3. Git Worktree Adapter - `gitworktree.Workspace`

The core implementation of the `ports.Workspace` interface that manages session worktrees is located in `backend/internal/adapters/workspace/gitworktree/workspace.go`.

### Design Summary:

- Worktrees for individual sessions are created as Git worktrees under a **single managed root directory** on disk, structured as:

  ```
  managedRoot/
    <project-id>/
      orchestrator/
      <session-id>/
  ```

- This avoids repeated cloning of entire repos, enabling session isolation with lightweight checkouts.

- Uses the `git worktree` command to add, list, prune, and remove worktrees.

- Ensures safe filesystem operations by validating worktree paths do not escape the managed root (preventing path traversal attacks).

- Serializes teardown operations with a per-repo mutex to prevent concurrent modifications to `.git/worktrees/*` metadata files.

### Important types and interfaces:

- `Workspace` struct:

  - Fields:
    - `binary string` - Git executable binary path (defaults to `git` in PATH).
    - `managedRoot string` - Absolute managed root directory.
    - `repos RepoResolver` - Maps project IDs to absolute repo paths on disk.
    - `run commandRunner` - Executes git commands (injectable for tests).
    - `logger *slog.Logger` - Optional logger for background cleanup.

  - Implements:
    - `ports.Workspace`
    - `ports.WorkspaceDefaultBranchRefresher`
    - `ports.WorkspaceProject`
    - `ports.WorkspaceObserver`
    - `ports.WorkspaceReclaimer`
    - `ports.WorkspacePreparationBranchCleaner`

- `Options`:

  Configures a new Workspace instance. Requires:

  - `ManagedRoot` directory (must be absolute).
  - `RepoResolver` implementation.

### Lifecycle operations:

- `New(opts Options) (*Workspace, error)`

  Creates the workspace, resolving the managed root path to an absolute, symlink-free directory. Cleans up any leftover discarded worktree directories to prevent resource leaks.

- `Create(ctx, WorkspaceConfig) (WorkspaceInfo, error)`

  Creates or reuses a git worktree for a session, branching off the configured base branch or commit. Supports fresh branches and forced registration overrides.

- `Restore(ctx, WorkspaceConfig) (WorkspaceInfo, error)`

  Restores a previously registered worktree for a session by path and branch.

- `Destroy(ctx, WorkspaceInfo) error`

  Removes a worktree from the repo metadata and deletes the directory, unless the worktree is dirty with uncommitted changes, in which case it returns a `ports.ErrWorkspaceDirty` error.

- `ForceDestroy(ctx, WorkspaceInfo) error`

  Forcibly removes a worktree and its branch by ignoring dirty state. Intended only after uncommitted work is captured by agent stashing.

- `ResolveDefaultBranch(ctx, repoPath, configuredBranch string) (WorkspaceDefaultBranch, error)`

  Resolves a canonical remote-tracking reference for the repo's default branch based on local Git state.

### Safety:

- Path safety is enforced by `validateManagedPath(string) error`, which checks resolved paths stay within the managed root.

- All teardown operations acquire a `repoTeardownLock(repo string)` mutex preventing concurrent `.git/worktrees` metadata races.

- Intermediate partial worktrees left after cancellation are preserved unless explicitly cleaned up, safeguarding user data.

---

## 4. Outbound Ports and Contracts

Defined in `backend/internal/ports/outbound.go`, the outbound packages specify core runtime and workspace contracts with error sentinel values and type definitions:

- `ports.Workspace` interface (implemented by `gitworktree.Workspace`):

  Defines operations on workspaces: create, restore, destroy, prune, etc.

- Error sentinels supported (defined both in ports and aliased in gitworktree package):

  - `ErrWorkspaceDirty` - flagged on dirty worktrees refusing removal.
  - `ErrWorkspaceBranchCheckedOutElsewhere` - branch is checked out outside the adapter's control.
  - `ErrWorkspaceBranchNotFetched` - base branch is missing/unfetched.
  - `ErrWorkspaceLocked` - worktree lock is active, disallowing operations.
  - `ErrPreservedConflict` - preserved workspace path conflicts.

- Runtime contracts and fenced liveness checks relate to session runtime management (outside the scope of this page, but called in workspace cleanup).

---

## 5. Integration and Data Flow Diagram

```mermaid
flowchart TB
  subgraph "Natural Language Space"
    A[User/Controller Requests]
    B[Project Registry]
    C[Workspace Preparation]
    D[Session Worktrees]
    E[Git Repositories on Disk]
  end

  subgraph "Code Entity Space"
    P[project.Service<br/>Manager Interface<br/>(service/project/service.go)]
    W[gitworktree.Workspace<br/>(adapters/workspace/gitworktree/workspace.go)]
    S[project.store Interface<br/>(storage/sqlite/store/project_store.go)]
    R[RepoResolver Interface<br/>(gitworktree)]
    C1[Workspace Registration<br/>(service/project/workspace_registration.go)]
    HC[HTTP Controller<br/>(httpd/controllers/projects.go)]
  end

  %% User flow to controller
  A -->|HTTP API Calls| HC

  %% Controller uses service
  HC --> P

  %% Service persists project records and queries store
  P --> S

  %% Workspace registration invoked during project add/init
  P --> C1

  %% Workspace registration validates, lists children, prepares workspace state
  C1 --> E

  %% Workspace adapter manages per-session git worktrees under managed root
  P --> W

  %% Workspace adapter uses RepoResolver to find repo path per project
  W --- R

  %% Workspace adapter manipulates Git repositories on disk
  W --> E
```

- The **HTTP Controller** invokes the **Project Service** for project lifecycle operations.
- The **Project Service** delegates persistence to the **SQLite Project Store**.
- Workspace projects trigger **Workspace Registration** code, which verifies workspace structure and child repos on disk.
- The **Git Worktree Workspace adapter** implements workspace session operations, managing git worktrees on disk.
- The adapter uses a **RepoResolver** to map project IDs to git repositories for worktree operations.

Sources:  
- `backend/internal/service/project/service.go:1-184`  
- `backend/internal/service/project/workspace_registration.go:1-175`  
- `backend/internal/adapters/workspace/gitworktree/workspace.go:1-183`  
- `backend/internal/ports/outbound.go:1-163`  
- `backend/internal/httpd/controllers/projects.go:1-202`  
- `backend/internal/storage/sqlite/store/project_store.go:1-190`  

---

## 6. Project Service Workflow - Add Project Example

```mermaid
sequenceDiagram
  participant Controller as ProjectsController
  participant Service as project.Service
  participant Store as project.Store
  participant WorkspaceReg as WorkspaceRegistration
  participant Workspace as gitworktree.Workspace

  Controller->>Service: Add(ctx, AddInput)
  Service->>Store: Validate & upsert project record
  Store-->>Service: new project record stored
  Service->>WorkspaceReg: prepareWorkspaceProject(ctx, path, projectID, timestamp)
  WorkspaceReg->>filesystem: Check workspace parent & children repos
  WorkspaceReg-->>Service: return child repos list
  Service->>Service: update model cache invalidation
  Service-->>Controller: return created Project
```

- Adding a project performs internal validation on directory structure and Git state.
- Workspace registration detects and initializes workspace children if applicable.
- The project persistence happens atomically in the database.
- Model catalog invalidation occurs asynchronously after updates.

Sources:  
- `backend/internal/service/project/service.go:179-199`  
- `backend/internal/service/project/workspace_registration.go:32-71`  
- `backend/internal/storage/sqlite/store/project_store.go:16-75`  

---

## 7. Workspace Adapter - Create and Destroy Flow

```mermaid
sequenceDiagram
  participant Manager as Project Service
  participant Workspace as gitworktree.Workspace
  participant Git as "git CLI"
  participant FS as Filesystem

  Manager->>Workspace: Create(ctx, WorkspaceConfig)
  Workspace->>Workspace: managedPath(cfg)
  Workspace->>Git: git worktree add -b <branch> <path> <base>
  Git-->>Workspace: create worktree at <path>
  Workspace->>FS: write seed files (e.g. README.md)
  Workspace-->>Manager: WorkspaceInfo

  Manager->>Workspace: Destroy(ctx, WorkspaceInfo)
  Workspace->>Git: git worktree remove <path>
  alt dirty worktree
    Git-->>Workspace: failure with ports.ErrWorkspaceDirty
    Workspace-->>Manager: ErrWorkspaceDirty
  else success
    Workspace->>FS: remove directory <path>
    Workspace-->>Manager: success
  end
```

- The workspace adapter performs Git commands through subprocess calls.
- Creation can clone a fresh branch or reuse an existing registered worktree.
- Destruction checks for uncommitted changes and refuses if dirty to prevent data loss.
- ForceDestroy bypasses dirty checks after capturing uncommitted state.

Sources:  
- `backend/internal/adapters/workspace/gitworktree/workspace.go:1-183`  
- `backend/internal/adapters/workspace/gitworktree/commands.go:1-150`  
- `backend/internal/adapters/workspace/gitworktree/workspace_integration_test.go`  

---

## Summary Table of Key Components

| Component                   | Purpose                                      | Location (file)                              | Interfaces & Types                                |
|----------------------------|----------------------------------------------|---------------------------------------------|--------------------------------------------------|
| Project Service             | Project CRUD, clone, update, remove          | `service/project/service.go`                 | `Manager`, `Service`                             |
| Workspace Registration      | Validate and prepare workspace project folders | `service/project/workspace_registration.go` | `prepareWorkspaceProject`                       |
| Git Worktree Workspace Adapter | Sessionwise workspace management via git worktrees | `adapters/workspace/gitworktree/workspace.go` | `Workspace` (implements `ports.Workspace`)      |
| Ports Outbound Contracts    | Contracts for workspace and SCM outbound operations | `ports/outbound.go`                          | `Workspace`, error sentinels                     |
| Project Persistence Store   | SQLite store for project metadata             | `storage/sqlite/store/project_store.go`      | `Store` interface, SQL queries                   |
| HTTP Project Controller     | HTTP API layer delegating to project service  | `httpd/controllers/projects.go`               | `ProjectsController`                            |

---

This integration of project metadata management, workspace registration validation, and precise session isolation via git worktrees forms a robust backend subsystem enabling AO's coding agent orchestration on Git repositories.

Sources for entire page:  
- `backend/internal/service/project/service.go`  
- `backend/internal/service/project/workspace_registration.go`  
- `backend/internal/adapters/workspace/gitworktree/workspace.go`  
- `backend/internal/adapters/workspace/gitworktree/commands.go`  
- `backend/internal/ports/outbound.go`  
- `backend/internal/storage/sqlite/store/project_store.go`  
- `backend/internal/httpd/controllers/projects.go`  
- `backend/internal/adapters/workspace/gitworktree/workspace_integration_test.go`  
- `backend/internal/service/project/service_test.go`

---

# Page: SCM, PRs, Reviews & Trackers

# SCM, PRs, Reviews & Trackers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/adapters/reviewer/claudecode/claudecode.go](backend/internal/adapters/reviewer/claudecode/claudecode.go)
- [backend/internal/adapters/reviewer/claudecode/claudecode_test.go](backend/internal/adapters/reviewer/claudecode/claudecode_test.go)
- [backend/internal/adapters/reviewer/codex/codex.go](backend/internal/adapters/reviewer/codex/codex.go)
- [backend/internal/adapters/reviewer/codex/codex_test.go](backend/internal/adapters/reviewer/codex/codex_test.go)
- [backend/internal/adapters/reviewer/opencode/opencode.go](backend/internal/adapters/reviewer/opencode/opencode.go)
- [backend/internal/adapters/reviewer/opencode/opencode_test.go](backend/internal/adapters/reviewer/opencode/opencode_test.go)
- [backend/internal/adapters/scm/github/observer_provider.go](backend/internal/adapters/scm/github/observer_provider.go)
- [backend/internal/adapters/scm/github/provider_test.go](backend/internal/adapters/scm/github/provider_test.go)
- [backend/internal/adapters/tracker/github/auth.go](backend/internal/adapters/tracker/github/auth.go)
- [backend/internal/adapters/tracker/github/doc.go](backend/internal/adapters/tracker/github/doc.go)
- [backend/internal/adapters/tracker/github/tracker.go](backend/internal/adapters/tracker/github/tracker.go)
- [backend/internal/adapters/tracker/github/tracker_test.go](backend/internal/adapters/tracker/github/tracker_test.go)
- [backend/internal/cli/session.go](backend/internal/cli/session.go)
- [backend/internal/cli/session_test.go](backend/internal/cli/session_test.go)
- [backend/internal/domain/tracker.go](backend/internal/domain/tracker.go)
- [backend/internal/observe/scm/observer.go](backend/internal/observe/scm/observer.go)
- [backend/internal/observe/scm/observer_test.go](backend/internal/observe/scm/observer_test.go)
- [backend/internal/ports/reviewer.go](backend/internal/ports/reviewer.go)
- [backend/internal/ports/scm_observations.go](backend/internal/ports/scm_observations.go)
- [backend/internal/ports/tracker.go](backend/internal/ports/tracker.go)
- [backend/internal/review/launcher.go](backend/internal/review/launcher.go)
- [backend/internal/review/launcher_test.go](backend/internal/review/launcher_test.go)
- [backend/internal/review/review.go](backend/internal/review/review.go)
- [backend/internal/review/review_test.go](backend/internal/review/review_test.go)
- [backend/internal/service/review/review.go](backend/internal/service/review/review.go)
- [backend/internal/service/review/review_test.go](backend/internal/service/review/review_test.go)
- [backend/internal/service/session/claim_pr.go](backend/internal/service/session/claim_pr.go)

</details>



This page provides an in-depth technical overview of the source control management (SCM) observer, GitHub provider integrations, pull request (PR) claiming mechanisms, reviewer agents alongside the review service, and issue tracker integrations within the Orchestrator.inc backend daemon. The scope covers all core code concepts, dataflows, and critical classes and functions involved in tracking SCM state, managing PR lifecycle, orchestrating review processes, and linking issue trackers.

---

## 1. SCM Observer

The SCM observer is a provider-neutral component that monitors the SCM state through a polling loop, manages ETag caching, performs semantic diffing, persists observations in the database, and manages notifications about SCM changes. It orchestrates these through normalized SCMObservation values provided by specialized provider implementations.

### Key Responsibilities:
- Poll SCM providers periodically for PR and CI state.
- Cache ETag headers to avoid unnecessary refreshes.
- Semantic hash calculations detect changes to PRs, checks, and review data.
- Persist SCM observations transactionally in the database.
- Notify lifecycle components of updates for further processing.

### Core Interfaces and Types:
- **Provider** (interface): Normalizes provider-specific SCM behavior into a common API for parsing repository URLs, guarding against stale PR and commit data via ETags, listing and fetching PRs, retrieving check logs and review threads.  
- **Store** (interface): Persistence contract for SCM state—storing PRs, checks, reviews, review threads, comments, and related metadata.  
- **Lifecycle** (interface): Receives notifications with updated SCMObservations, reacting accordingly in session lifecycles.  
- **SCMObservation** (struct): A provider-neutral DTO bundling PR, CI, review, and mergeability information for a PR observed at a point in time.

### Polling Cadence Constants:
- `DefaultTickInterval` (30s): Fast PR/CI polling interval.
- `DefaultReviewInterval` (2 min): Slower interval for review-thread refreshes.
- `DefaultCacheMax` (512): Max entries in ETag and review caches.
- `DefaultPRMaxAge` (5 min): Max age for force refetching locally-open tracked PRs.

### Rate Limiting Handling:
- Rate limit errors from SCM providers are optionally inspects for Retry-After and RateLimit-Reset fields.
- Cooldown is bounded to a sane window (30 seconds to 10 minutes, with jitter).
- This avoids hammering SCM APIs when rate-limited.

```mermaid
%% Diagram: SCM Observer Flow and Roles
flowchart LR
  subgraph scm [SCM Observer]
    direction LR
    provider[Provider Interface]
    store[Store Interface]
    lifecycle[Lifecycle Interface]
    observer[Observer (polling loop)]
  end
  subgraph scm_provider ["Provider Impl (GitHub, GitLab, etc)"]
  end
  subgraph persistence [SQLite DB]
  end

  observer -->|ParseRepository, FetchPullRequests, CommitChecksGuard| provider
  observer -->|ListAllSessions, WriteSCMObservation, ListPRsBySession, ListChecks| store
  observer -->|ApplySCMObservation| lifecycle
  provider --> scm_provider
  store --> persistence
```

Sources:  
- `backend/internal/observe/scm/observer.go:1-157`  
- `backend/internal/observe/scm/observer_test.go:1-209`

---

## 2. GitHub SCM Provider Adapter

The GitHub adapter is a key implementation of the generic SCM Provider interface, which performs all provider-specific operations such as repository URL parsing, PR listing, ETag guarding using GitHub REST API, batch fetching of PR state via GraphQL, check runs queries, and review thread pagination.

### Key Features:
- Recognizes GitHub repo remote URLs in multiple formats (HTTPS, SSH, path-only).
- Uses REST API ETag guards on open PR listing and commit check runs to minimize polling.
- Fetches full batch of PRs in pages with sorting to get the latest updated PRs.
- Retrieves check run data to form the aggregate CI status of a commit.
- Handles review thread fetching with paging and comment limits to limit GraphQL costs.

### Important Constants:
- `githubReviewThreadPageSize = 50`
- `githubReviewCommentLimitPerThread = 5`
- `githubCheckRunsPageSize = 100` (max check runs fetched per request)
- `githubCheckRunsMaxPages = 10` (limit pagination depth to avoid infinite loops)

### Example Functions:
- `ParseRepository(remote string) (SCMRepo, bool)` parses a GitHub-specific remote into normalized `SCMRepo`.
- `RepoPRListGuard(ctx, repo, etag)` queries GitHub for open PR list with ETag for cache validation.
- `ListPRsByRepo(ctx, repo, updatedAfter)` paginates GitHub pulls endpoint for open PRs.
- `CommitChecksGuard(ctx, repo, headSHA, etag)` fetches check runs for a commit with ETag guards, falling back to a full fingerprint hash in case of pagination.

```mermaid
%% Diagram: GitHub SCM Provider Call Flow
flowchart TD
  A[ParseRepository(remote)] --> B[Generate ports.SCMRepo]
  C[RepoPRListGuard(ctx, repo, etag)] --> D[GitHub REST /pulls?per_page=1 ETag check]
  E[ListPRsByRepo(ctx, repo, updatedAfter)] --> F[GitHub REST /pulls paginated listing]
  G[CommitChecksGuard(ctx, repo, headSHA, etag)] --> H[GitHub REST /commits/{sha}/check-runs paginated]
  B -->|normalizedRepo| upstream
  D -->|ETag -> NotModified| upstream
  F -->|List of SCMPRObservation| upstream
  H -->|ETag/fingerprint| upstream
```

Sources:  
- `backend/internal/adapters/scm/github/observer_provider.go:1-164`  
- `backend/internal/adapters/scm/github/provider_test.go:1-149`

---

## 3. PR Claiming Service

This service manages claims of live SCM pull requests to local worker sessions, recording the current SCM facts persistently and enforcing ownership and project validation.

### Process Steps:
1. Validate the worker session exists and is not terminated or an orchestrator kind.
2. Validate the session has an associated workspace path.
3. Ensure the target PR repository matches the session's project repository or workspace repos.
4. Normalize the PR reference to canonical URL and number.
5. Fetch SCM observation for the PR live, checking PR state (open, merged, draft).
6. Enrich observation with review metadata.
7. Persist PR state with checks, reviews, threads, and comments atomically.
8. Determine owned PRs and reorder, responding with the PR claim result.
9. Optionally allow takeover of a PR claimed by another session.

### Key Types:
- `ClaimPRResult`: includes the list of PRs owned by session, branch change bool, and takeover metadata.
- `ClaimPROptions`: toggles allowing takeover of PRs held by another active session.

### Error Handling:
- `ErrInvalidPRRef`: Invalid or unparseable PR reference.
- `ErrPRNotFound`: PR not found in SCM.
- `ErrPRNotOpen`: PR merged or closed, cannot claim.
- `ErrSCMUnavailable`: SCM provider offline/unreachable.
- `ErrProjectMismatch`: PR repo does not belong to session project.

```mermaid
%% Diagram: PR Claiming Workflow Sequence
sequenceDiagram
    participant CLI as Client (CLI/UI)
    participant SessionService as session.Service
    participant Store as Store (SQLite)
    participant SCM as SCM Provider
    participant Lifecycle as Lifecycle Manager

    CLI->>SessionService: ClaimPR(sessionID, PRRef, options)
    SessionService->>Store: GetSession(sessionID)
    Store-->>SessionService: SessionRecord
    SessionService->>Store: GetProject(session.ProjectID)
    Store-->>SessionService: ProjectRecord
    SessionService->>SCM: FetchClaimObservation(PRRef standardized)
    SCM-->>SessionService: SCMObservation or error
    SessionService->>Store: WriteSCMObservation(PR data, reviews, checks)
    Store-->>SessionService: success
    SessionService->>Store: ListPRsBySession(sessionID)
    Store-->>SessionService: PR list
    SessionService-->>CLI: ClaimPRResult with owned PRs
```

Sources:  
- `backend/internal/service/session/claim_pr.go:1-171`  
- `backend/internal/cli/session.go:1-224` (CLI command structure)

---

## 4. Review Engine and Service

The review engine orchestrates launching, managing, and tracking reviewer agents that analyze PR code and provide review results back to the system.

### Architecture:
- The engine is independent of transport layers.
- The daemon's HTTP review service (`internal/service/review`) delegates to the engine.
- The engine relies on store interfaces for persistence of reviews and runs.
- Reviewers are launched on worker sessions, tied to PR commits.
- ReviewRun entities represent a single review pass, capable of success, failure, or cancellation.
- Reviews can be synchronous or chat-driven with persistent review controllers.

### Core Concepts:
- `Engine`: Orchestrates review lifecycle, enforces uniqueness and concurrency control per session.
- `Store` (interface): Implements persistence of reviews, runs, reviewer configuration, and chat recovery state.
- `Launcher` (interface): Spawns and manages reviewer agent runtime or chat controller.
- `Trigger` method: Initiates a review run, managing concurrency and idempotency.
- Errors such as `ErrReviewAlreadyRunning` prevent duplicate reviews for the same commit.

### Review Modes:
- Terminal-based UI reviewers.
- Chat-based interactive reviewers.
- Support for automatic retries and chat recovery after daemon restarts.

```mermaid
%% Diagram: Review Engine Core Components
flowchart LR
  subgraph review_engine [Review Engine]
    direction LR
    engine[Engine]
    store[Store Interface]
    launcher[Launcher Interface]
    chatController[ReviewerChatController Interface]
  end
  client[API Controller] --> |Trigger review| engine
  engine --> |Persist reviews| store
  engine --> |Start reviewer| launcher
  launcher --> chatController
  chatController --> |Chat interaction| engine
```

Sources:  
- `backend/internal/review/review.go:1-155`  
- `backend/internal/service/review/review.go:1-135`  
- `backend/internal/review/launcher.go:1-152`

---

## 5. Issue Trackers Integration

Orchestrator.inc supports integrations with GitHub issues and other issue trackers via adapters that implement normalized interfaces, enabling session and project linking to issue data.

### Key Elements:
- Tracker adapters normalize query and mutation protocols.
- Support GitHub issues with authentication and API clients.
- Integrated into session and project management to correlate work with issue references.

### Example:
- GitHub tracker adapter providing issue listing and detail fetching.
- Mapping external issue IDs to internal domain types.

This system ties together SCM workflows and issue tracking for unified project status.

Sources:  
- Adapter packages: `backend/internal/adapters/tracker/github/tracker.go` (not fully shown)  
- Domain models: `backend/internal/domain/tracker.go` (not fully shown)

---

## Summary Diagram: From Natural Language Concepts to Code Entities in SCM, PRs, Reviews & Trackers

```mermaid
graph TD
    NL_SCM["Natural Language: SCM (Repos, PRs, Checks)"]
    NL_PR_CLAIM["Natural Language: PR Claiming"]
    NL_REVIEW["Natural Language: Reviews & Reviewer Agents"]
    NL_TRACKER["Natural Language: Issue Trackers"]
    
    CE_SCM_OBSERVER["Code Entity: internal/observe/scm/observer.go\nType: Observer, Provider, Store, Lifecycle"]
    CE_GITHUB_PROVIDER["Code Entity: internal/adapters/scm/github/observer_provider.go\nGitHub Provider implementation"]
    CE_CLAIM_PR_SERVICE["Code Entity: internal/service/session/claim_pr.go\nService: ClaimPR(), ClaimPROptions"]
    CE_REVIEW_ENGINE["Code Entity: internal/review/review.go\nEngine struct and methods"]
    CE_REVIEW_SERVICE["Code Entity: internal/service/review/review.go\nHTTP-facing Review Service"]
    CE_REVIEW_LAUNCHER["Code Entity: internal/review/launcher.go\nLauncher Interface"]
    CE_CLI_SESSION["Code Entity: internal/cli/session.go\nSession CLI commands (pr claim)"]
    CE_TRACKER_GITHUB["Code Entity: internal/adapters/tracker/github/tracker.go\nGitHub issue tracker adapter"]
    
    NL_SCM --> CE_SCM_OBSERVER
    CE_SCM_OBSERVER --> CE_GITHUB_PROVIDER
    NL_PR_CLAIM --> CE_CLAIM_PR_SERVICE
    CE_CLAIM_PR_SERVICE --> CE_SCM_OBSERVER
    NL_REVIEW --> CE_REVIEW_ENGINE
    CE_REVIEW_ENGINE --> CE_REVIEW_SERVICE
    CE_REVIEW_ENGINE --> CE_REVIEW_LAUNCHER
    CE_REVIEW_SERVICE --> CE_CLAIM_PR_SERVICE
    CE_CLI_SESSION --> CE_CLAIM_PR_SERVICE
    NL_TRACKER --> CE_TRACKER_GITHUB
```

---

# Detailed Code and Data Flow Highlights:

- SCM observer continuously polls repositories for PR and commit updates, caching ETags and managing rate limit cooldowns.
- GitHub provider adapter implements REST and GraphQL calls for PR list, commit checks, and review comments, ensuring efficient data fetching and cache validation.
- PR claim service enforces session ownership and repository validation, atomically writing fresh SCM state snapshots.
- Review engine serializes review triggers per session to avoid duplicate or concurrent reviews, manages durable state in SQL store, and interfaces with launcher implementations to spawn terminal or chat-based reviewers.
- Review service exposes HTTP API contracts for triggering and managing reviews, including recovery of chat-based review instances after restart.
- CLI session commands leverage the service layers to list sessions and claim PRs with conflict detection and takeover options.
- Trackers like GitHub issues integrate tightly for project and session context, allowing work to be linked to external issue systems.

---

# Summary Tables of Core Interfaces

| Interface/Type       | Package                               | Description                                             |
|---------------------|-------------------------------------|---------------------------------------------------------|
| `Provider`           | `internal/observe/scm/observer.go`  | SCM provider abstraction for polling and fetching PRs/checks. |
| `Store` (SCM)        | `internal/observe/scm/observer.go`  | SCM data persistence for PRs, checks, reviews, threads. |
| `Lifecycle`          | `internal/observe/scm/observer.go`  | SCM event lifecycle notifications interface.             |
| `Service` (PR Claim) | `internal/service/session/claim_pr.go` | PR claim logic checking session rights, project, and SCM. |
| `Engine` (Review)    | `internal/review/review.go`          | Core code-review engine managing launch and submission.  |
| `Launcher`           | `internal/review/launcher.go`        | Reviewer agent runtime launcher interface.               |
| `Service` (Review)   | `internal/service/review/review.go`  | HTTP service delegating to review engine.                |
| `Tracker`            | `internal/adapters/tracker/github`   | GitHub issue tracker adapter.                             |

---

# Conclusion

This chapter documents the comprehensive backend subsystems dedicated to SCM integration, PR claiming, review orchestration, and issue tracking. Together, these form the foundational plumbing that Orchestrator.inc uses to provide a coordinated multi-agent review and coding assistant environment seamlessly integrated with git-hosted repositories and issue trackers.

---

# Sources

- `backend/internal/observe/scm/observer.go:1-157`  
- `backend/internal/observe/scm/observer_test.go:1-209`  
- `backend/internal/adapters/scm/github/observer_provider.go:1-164`  
- `backend/internal/adapters/scm/github/provider_test.go:1-149`  
- `backend/internal/service/session/claim_pr.go:1-171`  
- `backend/internal/cli/session.go:1-224`  
- `backend/internal/review/review.go:1-155`  
- `backend/internal/service/review/review.go:1-135`  
- `backend/internal/review/launcher.go:1-152`  
- `backend/internal/adapters/tracker/github/tracker.go` (file overview)  
- `backend/internal/domain/tracker.go` (file overview)

---

# Page: Terminals & Runtimes

# 2.7 Terminals & Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/adapters/agent/kimi/trust.go](backend/internal/adapters/agent/kimi/trust.go)
- [backend/internal/adapters/agent/kimi/trust_test.go](backend/internal/adapters/agent/kimi/trust_test.go)
- [backend/internal/adapters/runtime/conpty/host.go](backend/internal/adapters/runtime/conpty/host.go)
- [backend/internal/adapters/runtime/conpty/host_main_test.go](backend/internal/adapters/runtime/conpty/host_main_test.go)
- [backend/internal/adapters/runtime/conpty/host_test.go](backend/internal/adapters/runtime/conpty/host_test.go)
- [backend/internal/adapters/runtime/conpty/modes.go](backend/internal/adapters/runtime/conpty/modes.go)
- [backend/internal/adapters/runtime/conpty/modes_test.go](backend/internal/adapters/runtime/conpty/modes_test.go)
- [backend/internal/adapters/runtime/tmux/commands.go](backend/internal/adapters/runtime/tmux/commands.go)
- [backend/internal/adapters/runtime/tmux/tmux.go](backend/internal/adapters/runtime/tmux/tmux.go)
- [backend/internal/adapters/runtime/tmux/tmux_integration_test.go](backend/internal/adapters/runtime/tmux/tmux_integration_test.go)
- [backend/internal/adapters/runtime/tmux/tmux_test.go](backend/internal/adapters/runtime/tmux/tmux_test.go)
- [backend/internal/daemon/cwd_test.go](backend/internal/daemon/cwd_test.go)
- [backend/internal/httpd/terminal_mux_test.go](backend/internal/httpd/terminal_mux_test.go)
- [backend/internal/service/agentauth/plans.go](backend/internal/service/agentauth/plans.go)
- [backend/internal/service/agentauth/plans_test.go](backend/internal/service/agentauth/plans_test.go)
- [backend/internal/service/agentauth/service.go](backend/internal/service/agentauth/service.go)
- [backend/internal/service/agentauth/service_test.go](backend/internal/service/agentauth/service_test.go)
- [backend/internal/service/shellterm/service.go](backend/internal/service/shellterm/service.go)
- [backend/internal/service/shellterm/service_test.go](backend/internal/service/shellterm/service_test.go)
- [backend/internal/service/shellterm/types.go](backend/internal/service/shellterm/types.go)
- [backend/internal/terminal/attachment_integration_test.go](backend/internal/terminal/attachment_integration_test.go)
- [backend/internal/terminal/doc.go](backend/internal/terminal/doc.go)
- [backend/internal/terminal/fakes_test.go](backend/internal/terminal/fakes_test.go)
- [backend/internal/terminal/manager.go](backend/internal/terminal/manager.go)
- [backend/internal/terminal/manager_test.go](backend/internal/terminal/manager_test.go)
- [backend/internal/terminal/protocol.go](backend/internal/terminal/protocol.go)
- [backend/internal/terminal/protocol_test.go](backend/internal/terminal/protocol_test.go)

</details>



This section details the terminal management and runtime execution subsystems within the Orchestrator.inc backend daemon. It covers the terminal manager which multiplexes protocol streams to clients, the tmux and Windows ConPTY runtime adapters responsible for running shell terminals, and the shell terminal service that orchestrates standalone shell terminals with session coordination, lifecycle, and input authorization.

---

## Purpose and Scope

Orchestrator.inc supports interactive shell terminals attached to coding sessions or standalone use cases. These terminals must run reliably, preserve scrollback independently from child process liveness, multiplex multiple viewers, and enforce access control on terminal input.

This is accomplished by:

- A **Terminal Manager** which manages concurrent WebSocket clients attaching to one or more terminal PTYs, handling input/output multiplexing, scrollback replay, and client resizing to synchronize terminal grid sizes.

- Multiple **Runtime Implementations** providing PTY-backed shell environments. Currently supported are:
  - **tmux Runtime**: runs shells in tmux sessions on Unix-like systems (Darwin/Linux).
  - **ConPTY Runtime**: Windows-native pseudo terminal host with a custom binary protocol over loopback TCP.

- A **Shell Terminal Service**, which manages shell terminals outside of coding sessions for authenticated users, using runtime adapters to spawn, destroy, send input, and check liveness.

---

## 1. Terminal Manager

### Overview

The terminal manager exposes a WebSocket-based protocol for clients to open interactive terminal sessions. Each session corresponds to a PTY provided by a runtime. The manager handles:

- **Attachment multiplexing:** Multiple clients can view one terminal simultaneously (e.g., desktop + mobile).
- **Grid size arbitration:** The shared PTY size matches the largest attached client, with smaller clients scaling output.
- **Input coordination:** Protected by input leases from session guards to ensure authorized mutation.
- **Scrollback replay:** New clients receive the full scrollback stored in an internal ring buffer.
- **Heartbeat:** Periodic pings to maintain WebSocket liveliness.

### Key Types

- `Manager` (type at `backend/internal/terminal/manager.go:47-75`): Core manager struct maintaining active attachments and shared terminal state.

- `sharedTerm` (lines 77-86): Tracks all clients attached to a single terminal PTY, their respective grids, and which client currently drives the authoritative grid size.

- `termMember` (lines 87-95): Represents a single client's attachment to a terminal, including size preferences.

### Data Flow

1. Client connects via WebSocket, requests to open an attachment to a terminal id.
2. Manager opens an attach `Stream` from the runtime for the PTY.
3. The PTY output is broadcast to all attached clients after encoding as base64 frames.
4. Input from clients is sequenced and gated via the `sessionguard.InputLease` to prevent unauthorized input during session transitions.
5. Terminal size changes are tracked per client. The manager sets the shared PTY size to match the largest attached client.

### Notable Methods/Functions

- `NewManager(src Source, events EventSource, log *slog.Logger, opts ...Option) *Manager` creates a new manager instance with optional configuration.

- `BeginInputDrain(terminalID string) (time.Time, func())` blocks new user input temporarily, used during session controller switches.

- `Serve(ctx context.Context, conn wsConn)` starts a loop for reading/writing terminal protocol frames over a single WebSocket.

- `Close()` stops all active connections and cleans up.

A detailed test (`backend/internal/terminal/manager_test.go`) shows the manager opens attach streams, buffers input until ready, rejects input when the session gate is closed, and holds an input lease during PTY writes.

---

## 2. Runtime Implementations

The runtime interface abstracts a shell environment with PTY semantics. It supports:

- Spawning shell sessions with controlled command arguments and environment.
- Sending typed input or messages.
- Querying output scrollback.
- Checking child process and runtime liveness.
- Destroying sessions cleanly (with reaping background processes).

### Core Interface

```go
type Runtime interface {
    Create(ctx context.Context, cfg RuntimeConfig) (RuntimeHandle, error)
    Destroy(ctx context.Context, handle RuntimeHandle) error
    SendInput(ctx context.Context, handle RuntimeHandle, input string) error
    SendMessage(ctx context.Context, handle RuntimeHandle, message string) error
    GetOutput(ctx context.Context, handle RuntimeHandle, lines int) (string, error)
    IsAlive(ctx context.Context, handle RuntimeHandle) (bool, error)
    IsChildAlive(ctx context.Context, handle RuntimeHandle) (bool, error)
}
```

---

### 2.1 tmux Runtime

- Implemented in `backend/internal/adapters/runtime/tmux/tmux.go`.
- Runs agent sessions inside tmux sessions via the CLI.
- Sessions are created with custom shell commands inside `tmux new-session`.
- Supports respawning the pane process to keep the session alive.
- Provides exact session matching when checking alive state.
- Supports SIGTERM-based reaping with grace periods before SIGKILL.
- Uses environment variables and socket names configured by AO.
- Has a default 5-second timeout, 300ms enter delay after pasting multiline input, and 16 KiB chunk size for data.
- Manages legacy and bundled tmux binaries via environment vars like `AO_TMUX_BINARY` and `AO_TMUX_SOCKET_NAME`.

#### Data Flow

1. `Create` runs `tmux new-session -d` with parameters like session ID, working directory, shell, and custom launch command using `-c`.
2. Sends input with `tmux send-keys`.
3. Gets output by capturing pane scrollback or history via `tmux capture-pane`.
4. Destroys session using `tmux kill-session -t =<id>`, ensuring exact target to prevent collisions.
5. Probes session existence via `tmux has-session -t =<id>`.

#### Tests and Integration

- Comprehensive integration tests validate create, send, alive check, output read, and destroy lifecycle.
- Guarantees exact session matching eliminating false positive alive states from prefix collisions.
- Provides safe reaping behavior to clean child processes correctly.

#### Commands Helper

The `commands.go` file encapsulates common tmux CLI argument building functions: e.g., `newSessionArgs`, `respawnPaneArgs`, `killSessionArgs`, `panePIDArgs`.

---

### 2.2 Windows ConPTY Runtime

- Native Windows implementation exposing a detached PTY host.
- Implements a loopback TCP server hosting a single PTY.
- Protocol fans out output to all connected clients, replays scrollback buffers.
- Clients resize the shared PTY, which adapts live.
- Uses async surface rendering and DEC private mode trackers.
- Clients communicate via a custom binary protocol.
- Fallthrough to `fakePTY` for cross-platform testing.

---

## 3. Shell Terminal Service

### Overview

The shell terminal service (`backend/internal/service/shellterm/service.go`) provides logic to open, close, list, and interact with **standalone shell terminals**. These terminals:

- Survive restarts of the desktop app or daemon.
- Are scoped by an `appRunID` for trusted authentication ownership.
- Use a `ShellRuntime` adapter to spawn and manage PTYs.
- Resolve working directories using project roots via `ProjectRootLocator` and session workspaces via `SessionWorkspaceLocator`.
- Manage access to terminals with session-scoped gates to avoid races with teardown operations.
- Maintain a store for persistent metadata about open shell terminals.

### Key Components

- `Service` struct managing terminals lifecycle, input gating, and previews.
- `sessionGate` type implements a capacity-1 channel as a mutex replacement for session shell terminal coordination.
- "Open" and "Close" terminal endpoints acquire a session gate ensuring atomicity relative to session teardowns.

### Lifecycle

1. Client requests to open a shell terminal.
2. Service acquires the session gate for the lifetime of the terminal.
3. Determines working directory and environment variables.
4. Invokes `ShellRuntime.Create` to spawn the PTY with the shell command.
5. Records terminal metadata persistently.
6. Clients attach via Terminal Manager to same shell session.
7. Input gated by session input lease.
8. On close, destroys runtime session via runtime adapter, releases gates.

---

## Mermaid Diagrams

### Diagram 1: Mapping Terminal Concepts to Go Code Entities

```mermaid
graph TB
  subgraph TerminalManager
    Manager["terminal.Manager\n(backend/internal/terminal/manager.go)"]
    sharedTerm["sharedTerm struct"]
    termMember["termMember struct"]
    wsConn["wsConn interface"]
    InputLease["sessionguard.InputLease"]
  end

  subgraph RuntimeAdapters
    TmuxRuntime["tmux.Runtime\n(backend/internal/adapters/runtime/tmux/tmux.go)"]
    ConPTYRuntime["conpty.host (PTY Host)\n(backend/internal/adapters/runtime/conpty/host.go)"]
  end

  subgraph ShellTerminalService
    ShellService["shellterm.Service\n(backend/internal/service/shellterm/service.go)"]
    sessionGate["sessionGate struct (capacity-1 channel lock)"]
    ShellRuntimeIface["ShellRuntime interface"]
  end

  wsConn --WebSocket transport--> Manager
  Manager --opens attach Stream--> RuntimeAdapters
  Manager --uses--> InputLease
  ShellService --uses--> ShellRuntimeIface
  ShellRuntimeIface --implemented_by--> TmuxRuntime
  ShellRuntimeIface --implemented_by--> ConPTYRuntime
  ShellService --manages lifecycle via--> sessionGate
```

**Sources:**  
`backend/internal/terminal/manager.go:47-75`,  
`backend/internal/adapters/runtime/tmux/tmux.go:66-83`,  
`backend/internal/adapters/runtime/conpty/host.go:130-180`,  
`backend/internal/service/shellterm/service.go:57-95`


### Diagram 2: Shell Terminal Service Lifecycle Flow

```mermaid
sequenceDiagram
    participant Client
    participant ShellService as shellterm.Service
    participant SessionGate as sessionGate
    participant ShellRuntime as ShellRuntime (tmux/conpty)
    participant TerminalManager as terminal.Manager

    Client->>ShellService: Request OpenShellTerminal
    ShellService->>SessionGate: acquire gate (blocking)
    SessionGate-->>ShellService: release function
    ShellService->>ShellRuntime: Create(runtime config)
    ShellRuntime-->>ShellService: RuntimeHandle (PTY session)
    ShellService->>TerminalManager: Terminal session available for clients
    Client->>TerminalManager: Attach via WebSocket
    TerminalManager-->>Client: Stream PTY output
    Client->>TerminalManager: Send input
    TerminalManager->>ShellRuntime: SendInput (if lease allowed)
    Client->>ShellService: Request CloseShellTerminal
    ShellService->>ShellRuntime: Destroy
    ShellService->>SessionGate: release gate
```

**Sources:**  
`backend/internal/service/shellterm/service.go:57-95, 100-148`  
`backend/internal/terminal/manager.go:47-75`  
`backend/internal/adapters/runtime/tmux/tmux.go:66-83`  


---

## Summary

- The **terminal manager** (`terminal.Manager`) multiplexes PTY streams across WebSocket clients per terminal PTY id and manages grid sizing, access control, and scrollback.

- The **tmux runtime adapter** runs agent terminals atop tmux sessions, communicating through tmux CLI, carefully handling session exact matching, reaping, and pane management. It is the default runtime on Unix-like OSes.

- The **ConPTY runtime adapter** provides a native Windows PTY host exposing terminal sessions over TCP with custom protocol support.

- The **shell terminal service** manages standalone user shell terminals, coordinating lifecycle, session gating, working directory resolution, and forwarding shell runtime operations.

Collectively, these layers provide resilient, scalable, and secure shell terminal support integrated tightly with the session and agent frameworks of Orchestrator.inc.

---

# References

- Terminal Manager: `backend/internal/terminal/manager.go:47-75`  
- Tmux Runtime Adapter: `backend/internal/adapters/runtime/tmux/tmux.go:1-164` and helpers `commands.go`  
- Tmux Integration Tests: `backend/internal/adapters/runtime/tmux/tmux_integration_test.go`  
- Windows ConPTY host: `backend/internal/adapters/runtime/conpty/host.go:1-184`  
- Shell Terminal Service: `backend/internal/service/shellterm/service.go:1-148`  
- Terminal Manager Tests: `backend/internal/terminal/manager_test.go:1-219`  
- Shell Terminal Service Tests: `backend/internal/service/shellterm/service_test.go:1-76`

---

# Page: CLI (`ao`)

# CLI (`ao`)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cli-e2e.yml](.github/workflows/cli-e2e.yml)
- [backend/cmd/ao/main.go](backend/cmd/ao/main.go)
- [backend/internal/adapters/agent/activitydispatch/dispatch.go](backend/internal/adapters/agent/activitydispatch/dispatch.go)
- [backend/internal/adapters/agent/activitydispatch/dispatch_test.go](backend/internal/adapters/agent/activitydispatch/dispatch_test.go)
- [backend/internal/adapters/agent/registry/registry.go](backend/internal/adapters/agent/registry/registry.go)
- [backend/internal/adapters/agent/registry/registry_test.go](backend/internal/adapters/agent/registry/registry_test.go)
- [backend/internal/cli/client.go](backend/internal/cli/client.go)
- [backend/internal/cli/completion.go](backend/internal/cli/completion.go)
- [backend/internal/cli/doctor.go](backend/internal/cli/doctor.go)
- [backend/internal/cli/doctor_test.go](backend/internal/cli/doctor_test.go)
- [backend/internal/cli/e2e_test.go](backend/internal/cli/e2e_test.go)
- [backend/internal/cli/hooks.go](backend/internal/cli/hooks.go)
- [backend/internal/cli/hooks_test.go](backend/internal/cli/hooks_test.go)
- [backend/internal/cli/process.go](backend/internal/cli/process.go)
- [backend/internal/cli/process_unix.go](backend/internal/cli/process_unix.go)
- [backend/internal/cli/process_windows.go](backend/internal/cli/process_windows.go)
- [backend/internal/cli/project.go](backend/internal/cli/project.go)
- [backend/internal/cli/project_test.go](backend/internal/cli/project_test.go)
- [backend/internal/cli/review.go](backend/internal/cli/review.go)
- [backend/internal/cli/review_test.go](backend/internal/cli/review_test.go)
- [backend/internal/cli/spawn.go](backend/internal/cli/spawn.go)
- [backend/internal/cli/spawn_test.go](backend/internal/cli/spawn_test.go)
- [backend/internal/cli/status.go](backend/internal/cli/status.go)
- [backend/internal/cli/stop.go](backend/internal/cli/stop.go)
- [backend/internal/cli/stop_test.go](backend/internal/cli/stop_test.go)
- [backend/internal/domain/harness.go](backend/internal/domain/harness.go)
- [backend/internal/domain/harness_test.go](backend/internal/domain/harness_test.go)
- [backend/internal/skillassets/using-ao/commands/review.md](backend/internal/skillassets/using-ao/commands/review.md)
- [backend/internal/storage/sqlite/db.go](backend/internal/storage/sqlite/db.go)
- [docs/cli/README.md](docs/cli/README.md)
- [frontend/src/renderer/assets/agents/unreal-agent.png](frontend/src/renderer/assets/agents/unreal-agent.png)
- [frontend/src/renderer/components/AgentAvatar.test.tsx](frontend/src/renderer/components/AgentAvatar.test.tsx)
- [frontend/src/renderer/components/AgentAvatar.tsx](frontend/src/renderer/components/AgentAvatar.tsx)
- [frontend/src/renderer/lib/agent-options.test.ts](frontend/src/renderer/lib/agent-options.test.ts)
- [packages/product-ui/src/agents.ts](packages/product-ui/src/agents.ts)
- [test/cli/Dockerfile](test/cli/Dockerfile)
- [test/cli/README.md](test/cli/README.md)
- [test/cli/install-check.sh](test/cli/install-check.sh)

</details>



The `ao` CLI is a Go-based command-line interface implemented using the Cobra framework. It acts as a client to the local Agent Orchestrator daemon, providing commands to control the daemon lifecycle and to interact with its core functionality such as spawning new agent sessions, managing projects, reviews, sessions, and other subsystems. This CLI avoids directly accessing internal services or databases, instead communicating exclusively via the daemon's HTTP API over a loopback interface. This clean separation ensures robustness, client-server consistency, and facilitates scripting and automated workflows.

---

## Purpose and Scope

The `ao` CLI focuses on:

- Controlling the daemon lifecycle (`start`, `stop`, `status`, `doctor`).
- Spawning new agent sessions with fine-grained control (`spawn`).
- Managing projects (`project` command family).
- Controlling and querying sessions (`session`).
- Managing reviews, browsing agent states, hooks invocation, and preview features.
- Providing completions for shell integration.
- Running end-to-end containerized tests of its functionality.

All commands send HTTP requests to the daemon endpoints and handle JSON responses, displaying human-readable or JSON-formatted output accordingly.

---

## Implementation Overview

The CLI is implemented in the `backend/internal/cli` package, structured as follows:

### Command Structure

- The root command `ao` initializes the CLI.
- Subcommands are implemented as separate `*cobra.Command` returned from constructors named `newXXXCommand`.
- The subcommands include `spawn`, `project`, `session`, `review`, `stop`, `status`, `doctor`, `hooks`, `preview`, `browser`, and several others.
- Each command performs argument validation locally, then constructs and sends appropriate HTTP requests to the daemon.
  
### Command Context (`commandContext`)

- A `commandContext` contains common runtime dependencies such as an HTTP client, IO writers, and OS process liveness checks.
- It has methods for executing HTTP API calls (`getJSON`, `postJSON`, `patchJSON`, `putJSON`, `deleteJSON`) which handle daemon handshake via `running.json` and PID liveness checks.
- Commands invoke these methods to interact with the daemon safely and reliably.

### Communication with Daemon

- The CLI never accesses SQLite storage or internal services directly.
- It uses HTTP semantics on the internal address and port pair recorded in the daemon handshake file (`running.json`).
- It applies timeouts per command type: quick status probes vs. longer spawn or mutation calls.

---

## Key Commands and Classes

### `spawn` Command

- Purpose: Spawn an agent session.
- Accepts parameters to specify project, harness (agent type), kind (worker/orchestrator), mode (chat/TUI), branch, PR claim, name, model, prompt, tracker provider, among others.
- Validates mutually exclusive options (e.g., `--standalone` requires no project, `--claim-pr` requires a name).
- Resolves project context if not standalone.
- Calls a POST `/api/v1/sessions` endpoint with a `spawnRequest` JSON containing the parameters.
- On success, optionally claims a pull request if specified.
- Outputs the spawned session details including prompt token size.
- Validates response strictly for empty session ID.

The `spawnOptions` struct collects flag inputs; `spawnRequest` mirrors the daemon's expected HTTP JSON body; `spawnResult` captures the daemon response.

```mermaid
flowchart TD
  A[CLI User Input] --> B[main ao spawn command]
  B --> C[Parse spawnOptions flags]
  C --> D[Validate options]
  D --> E{Standalone or Project context?}
  E -->|Project| F[resolveSpawnProject -> projectDetails]
  E -->|Standalone| G[validate no project options]
  F --> H[resolveSpawnHarness]
  G --> H
  H --> I[preflightSpawnAgentAuth unless skipped]
  I --> J[Construct spawnRequest JSON]
  J --> K[POST /api/v1/sessions]
  K --> L[Receive spawnResult]
  L --> M{Claim PR?}
  M -->|Yes| N[POST /api/v1/sessions/{id}/pr/claim]
  M -->|No| O[Output session info]
```

- Input: CLI flags and env vars (`--project`, `--agent`, `--name`, `--claim-pr`).
- Output: Spawned session ID and optional PR claim URL notification.

### `stop` Command

- Purpose: Stop the running daemon gracefully.
- Sends a POST `/shutdown` request to the daemon's HTTP endpoint.
- Waits with timeout for the PID to terminate and the runfile to disappear.
- Handles stale runfiles cleanup.
- Outputs status or JSON result accordingly.

### `status` and `doctor`

- `status` queries the daemon's `/healthz` and `/readyz` endpoints plus verifies the runfile and process liveness.
- `doctor` performs a comprehensive health check: config, data directory, SQLite DB presence, git, tmux/conpty availability and reports results.
- Both provide JSON and human-readable output.

### `hooks` Command

- An internal, hidden command used by agent adaptations.
- Dispatches native agent lifecycle callbacks into AO activity state signals.
- Uses the `activitydispatch` package to route callbacks per agent harness.
- Supports reliable increment reporting of agent session lifecycle events and tool use metadata.

---

## Data Flow Architecture

### CLI Request Flow to Daemon

Each command maps to an HTTP API endpoint:

```mermaid
flowchart LR
  subgraph CLI Process
    AO[ao command]
    CC[commandContext]
    Client[HTTP Client]
  end
  subgraph Daemon Process
    HTTPAPI[HTTP API Router]
    Controller[API Controller]
    Service[Domain Service]
    Storage[SQLite Storage]
  end
  AO --> CC
  CC --> Client
  Client -- HTTP API Request --> HTTPAPI
  HTTPAPI --> Controller --> Service --> Storage
  Storage --> Service --> Controller --> HTTPAPI
  HTTPAPI -- HTTP API Response --> Client --> CC --> AO
```

- CLI commands prepare data and invoke `commandContext` HTTP helpers.
- Helpers locate `running.json` and validate daemon presence.
- Request sent with timeout to daemon HTTP API.
- Daemon processes request, querying or mutating SQLite storage and domain services.
- JSON response returned and handled by CLI, presenting formatted output.

### Agent Hook Dispatching via `hooks`

```mermaid
graph TD
  AOHooks["ao hooks <agent> <event>"]
  Dispatch["activitydispatch.Derivers"]
  Adapter1["agent/claudecode.DeriveActivityState"]
  Adapter2["agent/cursor.DeriveActivityState"]
  AdapterN["..."]
  AOActivity["domain.ActivityState"]

  AOHooks --> Dispatch
  Dispatch --> Adapter1
  Dispatch --> Adapter2
  Dispatch --> AdapterN
  Adapter1 --> AOActivity
  Adapter2 --> AOActivity
  AdapterN --> AOActivity
```

- The hidden `hooks` command receives raw event data from agents.
- It uses the registered DeriveFunc for the declared agent.
- These functions parse event payloads into AO domain activity states.
- Enables daemon to track agent lifecycle across various harnesses.

---

## Details on Command Implementations

### Command Registration

The `NewRootCommand` sets up all CLI commands in the main entrypoint `backend/cmd/ao/main.go`. Each subcommand is implemented in a dedicated file in `backend/internal/cli/`:

- `spawn.go` implements the `spawn` command.
- `stop.go` implements `stop`.
- `project.go` defines `project` subcommands (`add`, `ls`, `get`, `set-config`, `rm`).
- `review.go`, `session.go`, `browser.go`, `doctor.go` implement respective commands.
- `hooks.go` underpins agent lifecycle callback processing.
- `completion.go` generates shell completions.
- `e2e_test.go` runs containerized CLI end-to-end integration tests.

The CLI commands use `cobra.Command` objects configured with flags, argument validation, and `RunE` handlers that perform the actual invocation.

### HTTP Client Interactions

The `commandContext` struct in `client.go` (~lines 97-195) centralizes HTTP calls:

- It loads current `ao` config including data directory and runfile path.
- Reads the `running.json` file to get daemon PID and listen port.
- Checks PID liveliness via a user-injected `ProcessAlive` function.
- Constructs full HTTP URLs for daemon API endpoints.
- Marshals and unmarshals JSON payloads.
- Wraps errors with diagnostic messages for daemon availability.

This indirection allows all commands to uniformly interact with the daemon and handle common failure modes, such as daemon not running or stale runfile.

### Spawn Command Internals

The `spawn.go` command (lines 1-195 shown) follows this flow:

- Defines `spawnOptions` struct for CLI flags.
- Defines `spawnRequest` struct representing the daemon's session creation API.
- Implements option validation (e.g. mutually exclusive and required flags).
- Resolves project context using `ctx.resolveSpawnProject`.
- Selects harness based on agent type or standalone mode.
- Ensures the agent authentication with `preflightSpawnAgentAuth`.
- Constructs the `spawnRequest` and posts JSON to `/sessions`.
- Checks the response, verifies a valid session id.
- Optionally calls the PR claim endpoint `/sessions/{id}/pr/claim`.
- Handles errors including rolling back the spawned session if claim fails.
- Prints spawn result including any PR claim URL, prompt bytes size as usage info.

This command encapsulates spawning a new agent session in a disposable isolated workspace with version control integration or in standalone mode.

---

## CLI Command to Daemon Endpoint Mapping

| CLI Command                 | Daemon API Endpoint                                        | Description                                                |
|----------------------------|-----------------------------------------------------------|------------------------------------------------------------|
| `ao start`                 | Desktop app launch, supervises daemon                     | Starts desktop app and daemon                              |
| `ao stop`                  | `POST /shutdown`                                          | Graceful daemon shutdown                                   |
| `ao status`                | `GET /healthz`, `GET /readyz`                            | Daemon health and readiness status                         |
| `ao doctor`                | Various system checks via daemon API                      | Comprehensive diagnostic reports                           |
| `ao spawn`                 | `POST /api/v1/sessions`                                  | Spawn new agent session                                    |
| `ao project add`           | `POST /api/v1/projects`                                  | Add a new project                                         |
| `ao project ls`            | `GET /api/v1/projects`                                   | List all projects                                        |
| `ao project get <id>`      | `GET /api/v1/projects/{id}`                              | Get project details                                     |
| `ao project set-config`    | `PUT /api/v1/projects/{id}/config`                       | Update project config                                  |
| `ao project rm <id>`       | `DELETE /api/v1/projects/{id}`                           | Remove a project                                      |
| `ao session ls`            | `GET /api/v1/sessions`                                   | List active sessions                                    |
| `ao session kill <id>`     | `POST /api/v1/sessions/{id}/kill`                        | Kill a session                                       |
| `ao hooks <agent> <event>` | `POST /api/v1/sessions/{id}/activity`                    | Agent lifecycle hook callbacks                         |
| `ao browser ...`           | `GET/POST /api/v1/browser/...`                           | Embedded browser control                              |
| `ao preview ...`           | `POST /api/v1/sessions/{id}/preview`                     | Preview UI sessions                                  |
| `ao completion <shell>`    | n/a (local generation)                                   | Shell completion scripts                              |

---

## End-to-End Container CLI Tests

- The test suite uses Docker containers with a pre-built AO environment.
- Executes CLI commands as a user would, capturing stdout/stderr.
- Validates expected interactions in a live environment.
- Ensures correctness of the loopback API, spawn, project add/list, hooks, and more.
- The e2e tests are defined under `backend/internal/cli/e2e_test.go` and `test/cli/Dockerfile`.

---

## Mermaid Diagrams Illustrating `ao` CLI Key Concepts

### Diagram 1: CLI Command and HTTP API Interaction for `spawn`

```mermaid
flowchart TD
  CLI[ao spawn CLI command] --> Flags[Parse flags -> spawnOptions]
  Flags --> Validate[Validate options]
  Validate --> Project[Resolve project context (if any)]
  Project --> Harness[Resolve harness for agent]
  Harness --> Auth[Check agent auth]
  Auth --> Request[Construct spawnRequest JSON]
  Request --> HTTP[POST /api/v1/sessions]
  HTTP --> Response[Receive spawnResult JSON]
  Response --> ClaimPR{--claim-pr specified?}
  ClaimPR -->|Yes| POSTClaim[POST /api/v1/sessions/{id}/pr/claim]
  POSTClaim --> Success[Success - output session + PR info]
  ClaimPR -->|No| Success
```

### Diagram 2: General CLI Command HTTP Flow and Daemon Backend

```mermaid
flowchart LR
  subgraph "CLI Process"
    AO[ao CLI command]
    Ctx["commandContext"]
    HttpClient["http.Client"]
  end
  subgraph "Daemon Process"
    Router[/API HTTP Router/]
    Ctrl[Controller Layer]
    Service[Domain Services]
    DB[SQLite Storage Layer]
  end

  AO --> Ctx
  Ctx --> HttpClient
  HttpClient -- "HTTP JSON request" --> Router
  Router --> Ctrl --> Service --> DB
  DB --> Service --> Ctrl --> Router
  Router -- "HTTP JSON response" --> HttpClient --> Ctx --> AO
```

---

## References to Source Code

- `spawn` command: `backend/internal/cli/spawn.go:1-195`  
- HTTP client and JSON requests helper methods: `backend/internal/cli/client.go:97-255`  
- `stop` command: `backend/internal/cli/stop.go:22-151`  
- Agent lifecycle hook dispatching and state derivation: `backend/internal/cli/hooks.go:1-164`, `backend/internal/adapters/agent/activitydispatch/dispatch.go:1-137`  
- CLI command registration: `backend/internal/cli/project.go:1-206` (partial)  
- CLI usage and documentation overview: `docs/cli/README.md:1-97`  
- CLI command e2e tests container setup: `backend/internal/cli/e2e_test.go` (not fully shown)

---

## Summary

The `ao` CLI leverages the powerful Cobra framework and a rich internal library to provide user-friendly, consistent control over the Agent Orchestrator daemon. It isolates direct system interactions, relying on the daemon's HTTP APIs. This design allows the CLI to function both as an interactive shell tool and a scriptable interface, supporting advanced workflows around agent lifecycle, project management, session orchestration, and real-time activity hooks. The CLI is also thoroughly tested via end-to-end containerized tests ensuring reliability in diverse environments.

---

Sources:  
`backend/internal/cli/spawn.go`  
`backend/internal/cli/client.go`  
`backend/internal/cli/stop.go`  
`backend/internal/cli/hooks.go`  
`backend/internal/adapters/agent/activitydispatch/dispatch.go`  
`backend/internal/cli/project.go`  
`docs/cli/README.md`

---

# Page: Agent Harness Integrations

# Agent Harness Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/adapters/agent/binaryutil/binaryutil.go](backend/internal/adapters/agent/binaryutil/binaryutil.go)
- [backend/internal/adapters/agent/binaryutil/binaryutil_test.go](backend/internal/adapters/agent/binaryutil/binaryutil_test.go)
- [backend/internal/adapters/agent/goose/auth.go](backend/internal/adapters/agent/goose/auth.go)
- [backend/internal/adapters/agent/goose/goose.go](backend/internal/adapters/agent/goose/goose.go)
- [backend/internal/adapters/agent/goose/goose_test.go](backend/internal/adapters/agent/goose/goose_test.go)
- [backend/internal/adapters/agent/goose/install.go](backend/internal/adapters/agent/goose/install.go)
- [backend/internal/adapters/agent/hooksjson/hooksjson_test.go](backend/internal/adapters/agent/hooksjson/hooksjson_test.go)
- [backend/internal/ports/agent.go](backend/internal/ports/agent.go)
- [backend/internal/service/agent/catalog_test.go](backend/internal/service/agent/catalog_test.go)
- [backend/internal/service/agent/service.go](backend/internal/service/agent/service.go)

</details>



This section provides a high-level overview of how coding agents are modeled and integrated within the Orchestrator.inc system. It covers the conceptual model of agents as harnessed command-line interfaces, coordination of their readiness and lifecycle, and their interaction with prompt delivery and authentication mechanisms. Detailed technical information and concrete adapter implementations, as well as protocol drivers and model management, are delegated to specialized child pages.

---

## Purpose and Scope

The "Agent Harness Integrations" act as the core integration layer where coding AI agents—such as Claude Code, Codex, and others—are modeled as harnessed command-line processes (agent harnesses) that can be launched, restored, monitored, and communicated with via a uniform interface.

This parent section introduces the:
- Contract that all agent adapters must implement (`ports.Agent` interface).
- Orchestration and cataloging of agents for readiness and model metadata.
- Coordination of authentication status and binary installation detection.
- The relationship of adapters with chat protocol drivers and the broader model and account management systems.

For detailed descriptions and in-depth technical information, see the child pages:
- [Agent Adapters Catalog](#3.1)
- [Chat Drivers (ACP & Codex App Server)](#3.2)
- [Model Catalog, Pricing & Accounts](#3.3)

---

## 3.1 Agent Adapters: Modeling Coding Agents as Harnesses

Coding agents are modeled as CLI processes wrapped and managed by **agent adapters**. Each adapter implements the `Agent` interface defined in `backend/internal/ports/agent.go`. This interface specifies how to:

- Obtain agent-specific configuration schema exposed in the application (`GetConfigSpec`).
- Build a command-line invocation to launch or restore an agent session (`GetLaunchCommand`, `GetRestoreCommand`).
- Define prompt delivery strategies (inline at launch vs. after session start).
- Inject or merge lifecycle hooks into agent workspaces (`GetAgentHooks`).
- Retrieve runtime session metadata (`SessionInfo`).

### Key Concepts of the `Agent` interface:

```go
type Agent interface {
    GetConfigSpec(ctx context.Context) (ConfigSpec, error)
    GetLaunchCommand(ctx context.Context, cfg LaunchConfig) (cmd []string, err error)
    GetPromptDeliveryStrategy(ctx context.Context, cfg LaunchConfig) (PromptDeliveryStrategy, error)
    GetAgentHooks(ctx context.Context, cfg WorkspaceHookConfig) error
    GetRestoreCommand(ctx context.Context, cfg RestoreConfig) (cmd []string, ok bool, err error)
    SessionInfo(ctx context.Context, session SessionRef) (info SessionInfo, ok bool, err error)
}
```

Several optional interfaces support capabilities like authentication probing (`AgentAuthChecker`), launch-time credential validation (`AgentLaunchAuthValidator`), and binary presence and resolution caching (`AgentBinaryResolver`, `AgentBinaryPresenceResolver`).

This model ensures all coding agents conform to a standardized lifecycle amenable to session management, authentication handling, prompt injection, and adapter registry coordination.

#### Binary Resolution and Readiness

Adapters rely on a standardized binary resolution mechanism—centralized in the `binaryutil` package—which attempts to locate the agent CLI binary on the user’s machine either via the environment PATH or from well-known install locations for the platform. Adapters may perform identity validation on found binaries to avoid false matches.

Agents also expose readiness coordination objects to manage installed states, authentication, and model catalog freshness, ensuring that the system is aware of the real-time availability and status of each harnessed agent.

---

## 3.2 Chat Drivers: Protocols and Conversation Mapping

The communication with agents over established chat protocols is abstracted via **chat drivers**. These drivers implement handling of conversation lifecycle, message history mapping, and runtime orchestration specific to protocols like ACP (Agent Communication Protocol) or Codex App Server.

This layer bridges the prompt and conversation model of the backend with the low-level textual message streams and session states of the actual agent processes.

---

## 3.3 Model Catalog, Pricing, and Account Management

Agent integrations also encompass cataloging and managing the many available underlying AI models. This includes handling:

- A persistent and cached **model catalog** describing models an agent can use.
- Pricing catalog JSON manifests detailing cost and quota information.
- Collecting and accounting usage per session and user.
- Managing agent-specific accounts (e.g., for Codex), including credentials, authentication lifecycle, and account switching.

Together these catalogs and account management subsystems equip the orchestrator to select appropriate agents and models based on user context, usage, and pricing considerations.

---

## Integration Overview Diagram: Natural Language Space to Code Entity Space

```mermaid
graph TD
  NL[Natural Language Space]
  CE[Code Entity Space]

  NL -->|Agent user config| CE[ports.Agent interface in backend/internal/ports/agent.go]
  NL -->|Agent CLI Discovery| CE[binaryutil.ResolveBinary in backend/internal/adapters/agent/binaryutil]
  NL -->|Prompt injection| CE[Agent.GetPromptDeliveryStrategy and SessionManager]

  subgraph Agent Harness Layer
    portsAgent["ports.Agent interface"]
    binaryUtil["binaryutil package (ResolveBinary)"]
    agentHooks["hooksjson Manager (Agent Hooks)"]
  end

  subgraph Chat Driver Layer
    chatDrivers["ACP driver, Codex app-server driver"]
  end

  subgraph Model and Account Layer
    modelCatalog["Model Catalog Cache and Discoverer"]
    codexAccounts["CodexAccountManager and SwitchCoordinator"]
  end

  CE -->|Adapter registry (agentregistry.Harnessed)| agentAdapters["Agent Adapters Catalog (#3.1)"]

  modelCatalog --> codexAccounts
  portsAgent --> chatDrivers
  agentAdapters --> chatDrivers
  chatDrivers --> modelCatalog

  style NL fill:#f9f,stroke:#333,stroke-width:2px
  style CE fill:#bbf,stroke:#333,stroke-width:2px
```

---

## How These Layers Interrelate

- The **Agent Adapters Catalog** (#3.1) contains concrete implementations of the `ports.Agent` interface, each wrapping a provider's CLI agent with strategies for launching, restoring, and authenticating.

- The **Chat Drivers** (#3.2) translate conversations into a protocol the agents understand and handle the mapping of histories and sessions between the backend and the native agent runtime.

- The **Model Catalog & Accounts** (#3.3) maintain the data about which models agents can use at any time, how to price and quota them, and manage account credentials tied to individual agents or users.

Together, these components form the **Agent Harness Integrations** subsystem that enables users to work seamlessly with multiple coding AI providers under a unified orchestration.

---

## Summary Table of Core Integration Concepts

| Concept                      | Description                                                                                   | Key Code Artifacts                                |
| ---------------------------- | --------------------------------------------------------------------------------------------- | ------------------------------------------------ |
| Agent Interface              | Contract for all CLI coding agent adapters                                                   | `ports.Agent` (backend/internal/ports/agent.go)  |
| Binary Resolution           | Unified search for installed binaries via PATH and known installation locations              | `binaryutil.ResolveBinary` (backend/internal/adapters/agent/binaryutil) |
| Agent Lifecycle Hooks       | Inject AO lifecycle hooks into agent workspaces to track sessions                            | `hooksjson.Manager` (backend/internal/adapters/agent/hooksjson)         |
| Authentication Probes       | Local probes and launch-time validation of credential status                                 | `AgentAuthChecker` and `AgentLaunchAuthValidator` interfaces            |
| Model Catalog Management    | Persistent catalog, background model refresh, cache coordination                             | `agent.Service` (backend/internal/service/agent/service.go)              |
| Chat Drivers                | Protocol drivers handling conversation multiplexing and message mapping to native agents    | Referenced in Chat Drivers (#3.2) child page                             |
| Model Catalog & Pricing     | Manifest JSONs listing available models and related cost/pricing info                        | Referenced in Model Catalog (#3.3) child page                            |
| Account Management          | Handling user and project credentials, session accounting, and account switching mechanisms | Referenced in Model Catalog (#3.3) child page                            |

---

## Related Pages

For deeper technical insights, code examples, and implementation details, see:

- [Agent Adapters Catalog](#3.1) — Detailed explanation of the ports.Agent interface, the adapter registry, and per-agent adapters including Claude Code, Codex, Goose, and others. Covers authentication probes and install plans.

- [Chat Drivers (ACP & Codex App Server)](#3.2) — Discussion of chat protocol drivers responsible for managing conversation state and bridging with agent protocols. Includes ACP protocol driver and Codex app-server integration.

- [Model Catalog, Pricing & Accounts](#3.3) — Explanation of the model catalog system, pricing manifests, usage data collection, and Codex account management subsystems.

---

# References / Sources

- `backend/internal/ports/agent.go:1-137` — Agent interface definition and error types.
- `backend/internal/service/agent/service.go:1-179` — Agent catalog service, readiness coordination, model discovery.
- `backend/internal/adapters/agent/goose/goose.go:1-171` — Example agent adapter implementation (Goose).
- `backend/internal/adapters/agent/binaryutil/binaryutil.go:1-203` — Binary resolution utilities shared across adapter implementations.
- `backend/internal/adapters/agent/goose/auth.go:1-147` — Authentication probe example in Goose adapter.
- `backend/internal/service/agent/catalog_test.go:1-240` — Tests illustrating model catalog freshness and agent readiness coordination.

---

This overview establishes how the Orchestrator backend models and integrates diverse coding assistant agents using a consistent harnessing abstraction, supported by robust binary resolution, authentication checks, lifecycle hooks, plus adjacent chat protocol drivers and model/account management layers. Visit the child pages for concrete implementation details and examples.

---

# Page: Agent Adapters Catalog

# Agent Adapters Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/adapters/agent/aider/aider.go](backend/internal/adapters/agent/aider/aider.go)
- [backend/internal/adapters/agent/aider/aider_test.go](backend/internal/adapters/agent/aider/aider_test.go)
- [backend/internal/adapters/agent/amp/activity.go](backend/internal/adapters/agent/amp/activity.go)
- [backend/internal/adapters/agent/amp/activity_test.go](backend/internal/adapters/agent/amp/activity_test.go)
- [backend/internal/adapters/agent/amp/amp.go](backend/internal/adapters/agent/amp/amp.go)
- [backend/internal/adapters/agent/amp/amp_test.go](backend/internal/adapters/agent/amp/amp_test.go)
- [backend/internal/adapters/agent/amp/hooks.go](backend/internal/adapters/agent/amp/hooks.go)
- [backend/internal/adapters/agent/auggie/activity.go](backend/internal/adapters/agent/auggie/activity.go)
- [backend/internal/adapters/agent/auggie/activity_test.go](backend/internal/adapters/agent/auggie/activity_test.go)
- [backend/internal/adapters/agent/auggie/auggie.go](backend/internal/adapters/agent/auggie/auggie.go)
- [backend/internal/adapters/agent/auggie/auggie_test.go](backend/internal/adapters/agent/auggie/auggie_test.go)
- [backend/internal/adapters/agent/authprobe/account_status_test.go](backend/internal/adapters/agent/authprobe/account_status_test.go)
- [backend/internal/adapters/agent/authprobe/authprobe.go](backend/internal/adapters/agent/authprobe/authprobe.go)
- [backend/internal/adapters/agent/autohand/autohand.go](backend/internal/adapters/agent/autohand/autohand.go)
- [backend/internal/adapters/agent/autohand/autohand_test.go](backend/internal/adapters/agent/autohand/autohand_test.go)
- [backend/internal/adapters/agent/claudecode/claudecode.go](backend/internal/adapters/agent/claudecode/claudecode.go)
- [backend/internal/adapters/agent/claudecode/claudecode_test.go](backend/internal/adapters/agent/claudecode/claudecode_test.go)
- [backend/internal/adapters/agent/claudecode/hooks.go](backend/internal/adapters/agent/claudecode/hooks.go)
- [backend/internal/adapters/agent/cline/cline.go](backend/internal/adapters/agent/cline/cline.go)
- [backend/internal/adapters/agent/cline/cline_test.go](backend/internal/adapters/agent/cline/cline_test.go)
- [backend/internal/adapters/agent/codex/codex.go](backend/internal/adapters/agent/codex/codex.go)
- [backend/internal/adapters/agent/codex/codex_test.go](backend/internal/adapters/agent/codex/codex_test.go)
- [backend/internal/adapters/agent/codex/hooks.go](backend/internal/adapters/agent/codex/hooks.go)
- [backend/internal/adapters/agent/continueagent/continueagent.go](backend/internal/adapters/agent/continueagent/continueagent.go)
- [backend/internal/adapters/agent/continueagent/continueagent_test.go](backend/internal/adapters/agent/continueagent/continueagent_test.go)
- [backend/internal/adapters/agent/copilot/auth.go](backend/internal/adapters/agent/copilot/auth.go)
- [backend/internal/adapters/agent/copilot/copilot.go](backend/internal/adapters/agent/copilot/copilot.go)
- [backend/internal/adapters/agent/copilot/copilot_test.go](backend/internal/adapters/agent/copilot/copilot_test.go)
- [backend/internal/adapters/agent/copilot/hooks.go](backend/internal/adapters/agent/copilot/hooks.go)
- [backend/internal/adapters/agent/crush/activity.go](backend/internal/adapters/agent/crush/activity.go)
- [backend/internal/adapters/agent/crush/activity_test.go](backend/internal/adapters/agent/crush/activity_test.go)
- [backend/internal/adapters/agent/crush/crush.go](backend/internal/adapters/agent/crush/crush.go)
- [backend/internal/adapters/agent/crush/crush_test.go](backend/internal/adapters/agent/crush/crush_test.go)
- [backend/internal/adapters/agent/crush/hooks.go](backend/internal/adapters/agent/crush/hooks.go)
- [backend/internal/adapters/agent/cursor/activity.go](backend/internal/adapters/agent/cursor/activity.go)
- [backend/internal/adapters/agent/cursor/activity_test.go](backend/internal/adapters/agent/cursor/activity_test.go)
- [backend/internal/adapters/agent/cursor/cursor.go](backend/internal/adapters/agent/cursor/cursor.go)
- [backend/internal/adapters/agent/cursor/cursor_test.go](backend/internal/adapters/agent/cursor/cursor_test.go)
- [backend/internal/adapters/agent/cursor/hooks.go](backend/internal/adapters/agent/cursor/hooks.go)
- [backend/internal/adapters/agent/devin/devin.go](backend/internal/adapters/agent/devin/devin.go)
- [backend/internal/adapters/agent/devin/devin_test.go](backend/internal/adapters/agent/devin/devin_test.go)
- [backend/internal/adapters/agent/droid/droid.go](backend/internal/adapters/agent/droid/droid.go)
- [backend/internal/adapters/agent/droid/droid_test.go](backend/internal/adapters/agent/droid/droid_test.go)
- [backend/internal/adapters/agent/droid/hooks.go](backend/internal/adapters/agent/droid/hooks.go)
- [backend/internal/adapters/agent/goose/hooks.go](backend/internal/adapters/agent/goose/hooks.go)
- [backend/internal/adapters/agent/grok/grok.go](backend/internal/adapters/agent/grok/grok.go)
- [backend/internal/adapters/agent/grok/grok_test.go](backend/internal/adapters/agent/grok/grok_test.go)
- [backend/internal/adapters/agent/hooksjson/hooksjson.go](backend/internal/adapters/agent/hooksjson/hooksjson.go)
- [backend/internal/adapters/agent/hookutil/hookutil.go](backend/internal/adapters/agent/hookutil/hookutil.go)
- [backend/internal/adapters/agent/kilocode/assets/ao-activity.ts](backend/internal/adapters/agent/kilocode/assets/ao-activity.ts)
- [backend/internal/adapters/agent/kilocode/auth.go](backend/internal/adapters/agent/kilocode/auth.go)
- [backend/internal/adapters/agent/kilocode/auth_test.go](backend/internal/adapters/agent/kilocode/auth_test.go)
- [backend/internal/adapters/agent/kilocode/hooks.go](backend/internal/adapters/agent/kilocode/hooks.go)
- [backend/internal/adapters/agent/kilocode/kilocode.go](backend/internal/adapters/agent/kilocode/kilocode.go)
- [backend/internal/adapters/agent/kilocode/kilocode_test.go](backend/internal/adapters/agent/kilocode/kilocode_test.go)
- [backend/internal/adapters/agent/kimi/auth.go](backend/internal/adapters/agent/kimi/auth.go)
- [backend/internal/adapters/agent/kimi/auth_test.go](backend/internal/adapters/agent/kimi/auth_test.go)
- [backend/internal/adapters/agent/kimi/hooks.go](backend/internal/adapters/agent/kimi/hooks.go)
- [backend/internal/adapters/agent/kimi/kimi.go](backend/internal/adapters/agent/kimi/kimi.go)
- [backend/internal/adapters/agent/kimi/kimi_test.go](backend/internal/adapters/agent/kimi/kimi_test.go)
- [backend/internal/adapters/agent/kiro/auth.go](backend/internal/adapters/agent/kiro/auth.go)
- [backend/internal/adapters/agent/kiro/auth_whoami_test.go](backend/internal/adapters/agent/kiro/auth_whoami_test.go)
- [backend/internal/adapters/agent/kiro/hooks.go](backend/internal/adapters/agent/kiro/hooks.go)
- [backend/internal/adapters/agent/kiro/kiro.go](backend/internal/adapters/agent/kiro/kiro.go)
- [backend/internal/adapters/agent/kiro/kiro_test.go](backend/internal/adapters/agent/kiro/kiro_test.go)
- [backend/internal/adapters/agent/modelcatalog/kiro_signin_classification_test.go](backend/internal/adapters/agent/modelcatalog/kiro_signin_classification_test.go)
- [backend/internal/adapters/agent/opencode/opencode.go](backend/internal/adapters/agent/opencode/opencode.go)
- [backend/internal/adapters/agent/opencode/opencode_test.go](backend/internal/adapters/agent/opencode/opencode_test.go)
- [backend/internal/adapters/agent/pi/pi.go](backend/internal/adapters/agent/pi/pi.go)
- [backend/internal/adapters/agent/pi/pi_test.go](backend/internal/adapters/agent/pi/pi_test.go)
- [backend/internal/adapters/agent/qwen/hooks.go](backend/internal/adapters/agent/qwen/hooks.go)
- [backend/internal/adapters/agent/qwen/qwen.go](backend/internal/adapters/agent/qwen/qwen.go)
- [backend/internal/adapters/agent/qwen/qwen_test.go](backend/internal/adapters/agent/qwen/qwen_test.go)
- [backend/internal/adapters/chatdriver/opencodeacp/driver.go](backend/internal/adapters/chatdriver/opencodeacp/driver.go)
- [backend/internal/adapters/chatdriver/opencodeacp/driver_test.go](backend/internal/adapters/chatdriver/opencodeacp/driver_test.go)
- [backend/internal/lifecycle/toolflight_test.go](backend/internal/lifecycle/toolflight_test.go)
- [backend/internal/preview/markdown.go](backend/internal/preview/markdown.go)
- [backend/internal/preview/markdown_test.go](backend/internal/preview/markdown_test.go)
- [backend/internal/service/chat/service_config_options_test.go](backend/internal/service/chat/service_config_options_test.go)
- [backend/internal/session_manager/model_restore_test.go](backend/internal/session_manager/model_restore_test.go)
- [backend/pkg/agentruntime/command.go](backend/pkg/agentruntime/command.go)
- [backend/pkg/agentruntime/command_test.go](backend/pkg/agentruntime/command_test.go)
- [backend/pkg/agentruntime/process.go](backend/pkg/agentruntime/process.go)
- [backend/pkg/agentruntime/process_test.go](backend/pkg/agentruntime/process_test.go)
- [backend/pkg/agentruntime/process_unix.go](backend/pkg/agentruntime/process_unix.go)
- [backend/pkg/agentruntime/process_windows.go](backend/pkg/agentruntime/process_windows.go)

</details>



This section catalogs the implementation details of the various agent adapters integrated into the AO backend daemon. It covers the `ports.Agent` interface and its conformance by multiple adapters, the agent adapter registry, installation and authentication probing mechanisms, and session launch and restore command generation. The catalog includes adapters for prominent coding agents and frameworks such as Claude Code, Codex, Cursor, Copilot, Kimi, Qwen, Crush, Amp, and Grok, among others.

---

## 1. Overview

Agent adapters encapsulate the logic required to interface with an individual coding agent runtime. Each adapter implements the `ports.Agent` interface (and often additional related interfaces) to launch agent processes with correct arguments, resume sessions, extract session metadata, and manage authentication state. Adapters are registered by their unique string ID and can be spawned by the session manager according to the agent selection policy.

This model promotes loose coupling and uniform handling in the daemon, letting the orchestrator support a wide variety of agent types without bespoke core logic.

---

## 2. The `ports.Agent` Interface and Agent Adapters

At the core, each agent adapter implements `ports.Agent` which requires methods such as:

- `GetLaunchCommand(ctx, cfg) ([]string, error)` — returns the argument vector to launch a new agent session.
- `GetRestoreCommand(ctx, cfg) ([]string, bool, error)` — returns the argv to resume a native session using its ID, with `ok` indicating if resumption is possible.
- `SessionInfo(ctx, sessionRef) (SessionInfo, bool, error)` — extracts native agent session metadata from stored hooks or logs.
- `GetConfigSpec(ctx) (ConfigSpec, error)` — returns agent-specific per-project config keys to support model or mode overrides.

Adapters may also implement supplementary interfaces for auth checking, prompt delivery strategy, terminal I/O inspection, interface handoff, and others, enhancing the daemon's capability to orchestrate complex session lifecycles.

---

## 3. Agent Registry and Adapter Instantiation

The registry maps the adapter ID strings to concrete adapter constructors, for example:

| Agent Name   | Adapter ID    | Package Path                                      |
|--------------|---------------|--------------------------------------------------|
| Claude Code  | `claude-code` | `internal/adapters/agent/claudecode`             |
| Codex        | `codex`       | `internal/adapters/agent/codex`                   |
| Cursor       | `cursor`      | `internal/adapters/agent/cursor`                  |
| Copilot      | `copilot`     | `internal/adapters/agent/copilot`                 |
| Kimi         | `kimi`        | `internal/adapters/agent/kimi`                     |
| Qwen         | `qwen`        | `internal/adapters/agent/qwen`                     |
| Crush        | `crush`       | `internal/adapters/agent/crush`                    |
| Amp          | `amp`         | `internal/adapters/agent/amp`                      |
| Grok         | `grok`        | `internal/adapters/agent/grok`                     |

These adapters are instantiated via their exposed `New()` function, returning a *Plugin struct implementing the interfaces. The daemon uses this factory pattern in its spawn flows.

---

## 4. Per-Agent Adapter Implementation Patterns

While each adapter is specialized, they share common design patterns. Below is an outline of frequent responsibilities and strategies with examples drawn from Claude Code and Codex as illustrative cases.

### 4.1. Binary Resolution and Caching

Adapters locate their agent's CLI binary through environment lookup, PATH scanning, and hardcoded known install locations. For example, the Claude Code adapter caches the located binary path (`resolvedBinary`) guarded with a mutex (`binaryMu`) to avoid repeated resolution overhead:

```go
type Plugin struct {
	agentbase.Base
	binaryMu       sync.Mutex
	resolvedBinary string
}

func (p *Plugin) claudeBinary(ctx context.Context) (string, error) {
	p.binaryMu.Lock()
	defer p.binaryMu.Unlock()

	if p.resolvedBinary != "" {
		return p.resolvedBinary, nil
	}
	path, err := ResolveClaudeBinary(ctx)
	if err != nil {
		return "", err
	}
	p.resolvedBinary = path
	return path, nil
}
```

Similar patterns exist in Codex (`codexBinary`) and other agents. Binary specs (`binaryutil.BinarySpec`) define candidate binary names and platform-specific paths.

### 4.2. Launch and Restore Command Construction

Each adapter builds its launch argv using rules matching the agent's CLI:

- **Claude Code** launches with args like `claude [--session-id <uuid>] [--permission-mode <mode>] -- <prompt>`
- **Codex** launches similarly, including session hooks and permission flags.
- **Kimi** launches `kimi [--auto|-y]` and resumes by `kimi --session <sessionid>`.
- **Cursor** launches with a positional prompt argument `cursor-agent [permission flags] <prompt>` and resumes with `cursor-agent [perm flags] --resume <id>`.

These commands are built programmatically with helper functions to append flags for permissions, models, system prompts, and other agent-specific options, as shown in `claudecode.GetLaunchCommand` and `codex.GetLaunchCommand`.

### 4.3. Session Metadata via Hooks

Adapters typically install per-workspace lifecycle hooks (shell scripts, JS plugins, etc.) which capture native agent session IDs, titles, summaries, and activity signals into AO's normalized store. This allows:

- Extracting native session IDs to support resuming native sessions (`GetRestoreCommand` vs fresh launch).
- Detecting when a session is "active" or "blocked" based on agent-specific hook signals.
- Correlating user prompts semantically for telemetry with accepted inputs.

### 4.4. Authentication Probes and Status

Several adapters implement `ports.AgentAuthChecker` to probe local environment and agent state for authentication credentials or tokens validity, providing `AgentAuthStatus` such as Authorized, Unauthorized, or Unknown.

Examples:

- The Opencode adapter inspects environment variables, auth files, or SQLite account DBs.
- Codex parses output messages from its CLI to detect logged-in status.
- Claude Code and Kimi similarly detect auth readiness.

---

## 5. Key Adapters Summary

### 5.1 Claude Code

- Implements interactive `claude` TUI sessions with session-resume capability.
- Emits semantic acceptance and active/blocked activity signals.
- Binary resolution favors local NPM shims on Windows or standard Unix locations.
- Launch argv supports permission modes: default, acceptEdits, auto, bypassPermissions.
- Uses workspace hooks to report session metadata.
- See `internal/adapters/agent/claudecode/claudecode.go:1-171`()

### 5.2 Codex

- Runs `codex` CLI sessions with session hooks and terminal compatibility flags.
- Steers active turns to allow runtime steering input.
- Emits semantic acceptance but no blocked state.
- Manages session resumption via native session IDs from hooks.
- Auth probe parses known auth output strings.
- See `internal/adapters/agent/codex/codex.go:1-182`()

### 5.3 OpenCode

- Uses JS/TS plugins (not JSON hooks) installed to `.opencode/plugins/`.
- Session sessions launched with environment variable `OPENCODE_CONFIG`.
- Supports a singular approval flag `--dangerously-skip-permissions`.
- Extracts native session IDs via plugin metadata.
- See `internal/adapters/agent/opencode/opencode.go:1-170`()

### 5.4 Kimi

- Launches `kimi` CLI with interactive mode, approval flags (`--auto`, `-y`).
- Delivers tasks after startup; prompt is not passed inline to maintain TUI.
- Resumes sessions via `--session <id>`.
- No documented CLI system prompt flag; standing instructions installed by project files.
- See `internal/adapters/agent/kimi/kimi.go:1-184`()

### 5.5 Cursor

- Launches `cursor-agent` CLI, isolated by environment to user AO profile.
- Permissions flags and model overrides passed accordingly.
- Hook signals used for startup input readiness and session metadata.
- Supports session resume with `--resume <id>`.
- See `internal/adapters/agent/cursor/cursor.go:1-193`()

### 5.6 Amp

- Launches `amp` CLI with non-interactive implicit permissions (no CLI flags).
- Supports mode flags (low, medium, high, ultra).
- Injects standing instructions per workspace plugins.
- Session resumes use `--resume <id>`.
- See `internal/adapters/agent/amp/amp.go:1-191`()

---

## 6. Auth Probes and Install Plans

The system runs periodic or on-demand probes of installed agents to detect their presence and authentication status. This includes probing environment variables, config files, data directories, SQLite stores, and parsing CLI outputs. Results are used to update agent install states and readiness within AO's session lifecycle and provisioning flows.

Install plans and lifecycle management ensure that:

- Binary paths are resolved and invalidated upon change.
- Hooks/plugins are installed or updated into workspace local directories.
- Per-project agent configs are respected during launches.
- Native session UUIDs are captured to support reliable resume.

---

## 7. Data Flow Diagram: From Natural Language to Agent Adapter Invocation

```mermaid
flowchart LR
    NL["Natural Language Task"] -->|User triggers| UI["AO Desktop UI (Electron/React)"]
    UI -->|API calls| DAEMON["Backend Daemon (Go)"]
    DAEMON -->|Session manager| SESSION["Session Manager"]
    SESSION --> AGENT_REG["Agent Adapter Registry"]
    AGENT_REG --> AGENT_ADAPTER["Adapter Instance (e.g. claudecode.Plugin)"]
    AGENT_ADAPTER -->|GetLaunchCommand(ctx, LaunchConfig)| CMD["Command Line Args"]
    CMD -->|Spawn process with| PROC["Agent Worker Process (e.g. `claude`)"]
    PROC -->|Hooks / Session metadata| AO_STORE["AO Session Store (SQLite)"]
    PROC -.->|User prompt input/output| UI

    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class AGENT_REG,AGENT_ADAPTER,SESSION,DAEMON codeEntity;
```
*This diagram shows the flow from a user natural language request to the instantiation of a specific agent adapter, command generation, and spawning the native agent binary process. Communication via hooks and metadata updates enable session state management and UI synchronization.*

Sources: `backend/internal/adapters/agent/claudecode/claudecode.go:1-171`, `backend/internal/adapters/agent/codex/codex.go:1-182`()

---

## 8. System to Adapter Mapping Diagram

```mermaid
graph TD
    AO_DAEMON["AO Daemon (go/backend)"] -->|Agent Registry lookup| ADAPTER_CLAUDE["claude-code Plugin"]
    AO_DAEMON --> ADAPTER_CODEX["codex Plugin"]
    AO_DAEMON --> ADAPTER_KIMI["kimi Plugin"]
    AO_DAEMON --> ADAPTER_CURSOR["cursor Plugin"]
    AO_DAEMON --> ADAPTER_AMP["amp Plugin"]

    subgraph Adapters
        ADAPTER_CLAUDE
        ADAPTER_CODEX
        ADAPTER_KIMI
        ADAPTER_CURSOR
        ADAPTER_AMP
    end

    ADAPTER_CLAUDE -->|GetLaunchCommand| CLAUDE_BINARY["`claude` binary"]
    ADAPTER_CODEX -->|GetLaunchCommand| CODEX_BINARY["`codex` binary"]
    ADAPTER_KIMI -->|GetLaunchCommand| KIMI_BINARY["`kimi` binary"]
    ADAPTER_CURSOR -->|GetLaunchCommand| CURSOR_BINARY["`cursor-agent` binary"]
    ADAPTER_AMP -->|GetLaunchCommand| AMP_BINARY["`amp` binary"]

    AO_DAEMON -.->|Hook install and probe| AO_STORE["AO Session Metadata Store (SQLite)"]

    style AO_DAEMON fill:#eef,stroke:#333,stroke-width:2px
```

*This diagram bridges the concept of AO's daemon agent registry to concrete `ports.Agent` adapter objects, then mapping to native binaries and the session metadata store.*

Sources: Multiple adapter source files including `claudecode/claudecode.go`, `codex/codex.go`, `kimi/kimi.go`, `cursor/cursor.go`, `amp/amp.go`.

---

## 9. Common Key Concepts and Code Entities

| Concept                     | Code Entities                             | Description                                                               |
|-----------------------------|-----------------------------------------|---------------------------------------------------------------------------|
| Agent Interface              | `ports.Agent`                           | Interface defining launch, restore, session info extraction               |
| Adapter Plugin               | `{adapter}/Plugin` structs              | Concrete adapter implementations for each agent                           |
| Launch Configuration         | `ports.LaunchConfig`                    | Config struct holding per-launch parameters                              |
| Session Reference            | `ports.SessionRef`                      | References active session metadata including native session IDs          |
| Hook Installation            | `GetAgentHooks` (per adapter)           | Install lifecycle hooks or plugins to capture session metadata           |
| Binary Resolution            | `Resolve{Agent}Binary`                  | Functions resolving actual CLI binary paths                               |
| Permission Modes             | `ports.PermissionMode`                  | Flags controlling execution approval for actions by agents              |
| Prompt Delivery Strategy     | `ports.PromptDeliveryStrategy`          | Indicates when the agent accepts prompt input (inline or after startup)  |
| Activity Signaling Interfaces| `ports.SubmitActivitySignaler`, etc.    | Interfaces for adapters to declare hook-driven activity notifications    |
| Authentication Checking      | `ports.AgentAuthChecker`                | Interface to probe agent binary or environment for auth state            |

---

## 10. Summary Table of Selected Adapters

| Adapter      | ID           | Binary(s)                   | Launch Arg Highlights           | Supports Resume via           | Auth Probe          | Prompt Delivery       |
|--------------|--------------|-----------------------------|--------------------------------|------------------------------|---------------------|----------------------|
| Claude Code  | `claude-code`| `claude`                    | `--session-id`, `--permission-mode`, `--append-system-prompt` | `--resume <session-id>`       | Yes (local session files) | After start or inline  |
| Codex        | `codex`      | `codex`                    | Session hooks, `--no-update-check`, permission flags           | `codex resume <session-id>`  | Yes (CLI output)     | Inline                |
| OpenCode     | `opencode`   | `opencode`                 | Environment var `OPENCODE_CONFIG`, `--dangerously-skip-permissions` | `--session <agentSessionId>` | Yes (env, db, files) | Inline                |
| Kimi         | `kimi`       | `kimi`                     | `--auto`/`-y`, post-start prompt injection                      | `kimi --session <id>`         | Yes (env)            | After start           |
| Cursor       | `cursor`     | `cursor-agent`             | Permission flags, positional prompt argument                    | `cursor-agent --resume <id>` | No explicit auth probe| After start           |
| Amp          | `amp`        | `amp`                      | `--mode <low|medium|high|ultra>`, no permission flags           | `amp --resume <id>`           | No explicit auth probe| After start           |

---

## 11. Conclusion

The AO backend leverages a comprehensive adapter catalog modeling many distinct coding agent runtimes. Each adapter encapsulates configuration, command composition, hook installation, session metadata extraction, and authentication probing logic conforming to the `ports.Agent` interface and related extension interfaces.

This modular architecture enables the AO platform to launch, resume, monitor, and control task sessions across heterogeneous agents transparently within a unified session manager and lifecycle.

---

# Appendix: Code References

- Claude Code adapter: `backend/internal/adapters/agent/claudecode/claudecode.go:1-171`  
- Codex adapter: `backend/internal/adapters/agent/codex/codex.go:1-182`  
- OpenCode adapter: `backend/internal/adapters/agent/opencode/opencode.go:1-170`  
- Kimi adapter: `backend/internal/adapters/agent/kimi/kimi.go:1-184`  
- Cursor adapter: `backend/internal/adapters/agent/cursor/cursor.go:1-193`  
- Amp adapter: `backend/internal/adapters/agent/amp/amp.go:1-191`  

Sources: All references are from the above source files, including their internal helper functions, tests, and constants used throughout these packages in the repository at https://github.com/OrchestratorInc/agent-orchestrator.

---

# Page: Chat Drivers (ACP & Codex App Server)

# Chat Drivers (ACP & Codex App Server)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/adapters/chatdriver/acp/client.go](backend/internal/adapters/chatdriver/acp/client.go)
- [backend/internal/adapters/chatdriver/acp/config_options.go](backend/internal/adapters/chatdriver/acp/config_options.go)
- [backend/internal/adapters/chatdriver/acp/conversation.go](backend/internal/adapters/chatdriver/acp/conversation.go)
- [backend/internal/adapters/chatdriver/acp/diff_stats.go](backend/internal/adapters/chatdriver/acp/diff_stats.go)
- [backend/internal/adapters/chatdriver/acp/diff_stats_test.go](backend/internal/adapters/chatdriver/acp/diff_stats_test.go)
- [backend/internal/adapters/chatdriver/acp/driver.go](backend/internal/adapters/chatdriver/acp/driver.go)
- [backend/internal/adapters/chatdriver/acp/driver_test.go](backend/internal/adapters/chatdriver/acp/driver_test.go)
- [backend/internal/adapters/chatdriver/acp/history.go](backend/internal/adapters/chatdriver/acp/history.go)
- [backend/internal/adapters/chatdriver/acp/history_replay_test.go](backend/internal/adapters/chatdriver/acp/history_replay_test.go)
- [backend/internal/adapters/chatdriver/acp/legacy.go](backend/internal/adapters/chatdriver/acp/legacy.go)
- [backend/internal/adapters/chatdriver/codexappserver/conversation.go](backend/internal/adapters/chatdriver/codexappserver/conversation.go)
- [backend/internal/adapters/chatdriver/codexappserver/driver.go](backend/internal/adapters/chatdriver/codexappserver/driver.go)
- [backend/internal/adapters/chatdriver/codexappserver/driver_test.go](backend/internal/adapters/chatdriver/codexappserver/driver_test.go)
- [backend/internal/adapters/chatdriver/kimiacp/driver.go](backend/internal/adapters/chatdriver/kimiacp/driver.go)
- [backend/internal/adapters/chatdriver/kimiacp/driver_test.go](backend/internal/adapters/chatdriver/kimiacp/driver_test.go)
- [backend/internal/adapters/chatdriver/opencodeacp/live_test.go](backend/internal/adapters/chatdriver/opencodeacp/live_test.go)
- [frontend/scripts/build-acp-runtime-helpers.mjs](frontend/scripts/build-acp-runtime-helpers.mjs)
- [frontend/scripts/build-acp-runtime-helpers.test.mjs](frontend/scripts/build-acp-runtime-helpers.test.mjs)
- [frontend/scripts/build-acp-runtime.mjs](frontend/scripts/build-acp-runtime.mjs)
- [frontend/src/renderer/components/chat/ActivityRun.test.tsx](frontend/src/renderer/components/chat/ActivityRun.test.tsx)
- [frontend/src/renderer/components/chat/ContextMeter.test.tsx](frontend/src/renderer/components/chat/ContextMeter.test.tsx)
- [frontend/src/renderer/components/chat/ContextMeter.tsx](frontend/src/renderer/components/chat/ContextMeter.tsx)
- [packages/mobile/app/sheets/conversation-actions.tsx](packages/mobile/app/sheets/conversation-actions.tsx)

</details>



This page documents the **Chat Drivers** within the Orchestrator Inc agent-orchestrator backend, focusing on the **ACP (Agent Client Protocol) driver** and the **Codex App Server driver**. These drivers handle the integration and management of conversations, turn and event handling, conversations and history mapping, and process lifecycle management for their respective agent harnesses.

We explain the core driver implementations, how conversation and history management is modeled, the driver registry design, and the packaging of the ACP runtime helper used to isolate the ACP protocol interaction.

---

## 1. Overview and Purpose

Orchestrator Inc's agent-orchestrator integrates with various coding assistant agents via drivers that abstract interaction protocols and agent specifics. Two key drivers serve distinct but related roles:

- **ACP Driver**: Implements AO's provider-neutral driver over the Agent Client Protocol (ACP). It owns the ACP lifecycle and translates ACP messages into AO's common conversation model. It supports multiple ACP-based agents (e.g., Claude Code, Cursor, OpenCode).

- **Codex App Server Driver**: Implements a driver over the `codex app-server` IPC protocol, harnessing the Codex agent plugin for binary resolution and authentication, while managing conversations over app-server threads.

Together, they form essential components in the universal chat agent harness architecture, enabling AO to support multiple agent protocols seamlessly.

---

## 2. ACP Protocol Driver

### 2.1. Driver Core

Defined primarily in `backend/internal/adapters/chatdriver/acp/driver.go`, the ACP driver:

- Uses the official [ACP SDK](https://github.com/coder/acp-go-sdk) client as the core interaction layer.
- Owns the agent process lifecycle, conversation sessions, and event translation.
- Provides configuration option discovery and session management.
- Supports launch configurability per AO session.
- Provides permission policy mappings and runtime turn settings validation.
- Supports a client extension mechanism for provider-specific JSON-RPC methods.
- Wraps the protocol lifecycle and error handling.

```go
type Driver struct {
	cfg         Config
	log         *slog.Logger
	spawn       spawnFunc
	openProcess func(context.Context, LaunchConfig, func(context.Context) (map[string]string, error)) (*process, error)
	connectHost func(context.Context, persistenthost.Config) (*persistenthost.Transport, error)
}
```

New instances are created with the `New` constructor that fully configures the expected hooks for launch, probe, and connection establishment.

### 2.2. Conversation & History Mapping

The `conversation` type in `backend/internal/adapters/chatdriver/acp/conversation.go` is the primary stateful object for a live ACP conversation.

- It manages the underlying ACP client connection.
- Tracks session and turn state, including prepared turns, active turns, permissions, nested messages, and tool calls.
- Manages concurrency with multiple mutexes to protect shared mutable state.
- Implements a rich set of interfaces for chat conversation behavior, history reading, deferred turns, config option controlling, skills listing, steering, input responding, preservation, termination, hibernation, reconnection, event acknowledgment, and compaction.
- Buffers incoming events and normalizes them into AO domain events.
- Supports replaying conversation history using `session/load`.
- Tracks permission requests and approvals with parking and timeout semantics.

**Key struct excerpts:**

```go
type conversation struct {
	conn       *acpsdk.ClientSideConnection
	proc       *process
	log        *slog.Logger
	sessionID  string
	capabilities ports.ChatCapabilities

	mu      sync.Mutex
	activeTurn string
	pending map[string]*parkedPermission
	events  chan ports.ChatEvent
	closed  bool
	// ... other internal states like tools, skills, history, replay
}
```

The conversation listens for provider notifications, state changes, messages, and tool updates, converting them into normalized AO chat events for consumption by the daemon and UI.

### 2.3. Configuration Options and Turn Settings

ACP agents advertise config options during session/new. The driver exposes:

- `ListConfigOptions` to fetch the current config option catalog.
- `SetConfigOption` to update a session config option with validation against known options.
- Support for legacy ACP model/mode flags in some agents.
- Preservation of accepted config option values from incompletely echoed responses.
- Session mode and per-turn turn settings translated into ACP session options.

This improves UX for runtime model/effort/mode switching and fine-tuning agent behavior mid-session.

### 2.4. Process Launch and Host Connection

The driver uses a spawn function and persistent host helper to minimize protocol discovery costs:

- The persistent host is a helper process (`persistenthost`) that manages the ACP protocol bridge process lifecycle.
- `connectHost` handles connecting or starting this persistent host.
- `openProcess` establishes the ACP client connection over pipes from the spawned process.

This design supports detached agent processes, graceful restarts, and multi-session concurrency.

### 2.5. Driver Testing and Protocol Validation

The `driver_test.go` file includes extensive integration and protocol tests simulating persistent ACP provider helpers, permission parking, turn sending, and process detach survivability.

---

### Diagram 1: ACP Driver — Natural Language to Code Entity Mapping

```mermaid
flowchart LR
    NLAgent["Natural Language: ACP-based Coding Agent"]
    ACPDriver["acp.Driver (backend/internal/adapters/chatdriver/acp/driver.go)"]
    Conversation["acp.conversation (conversation.go)"]
    PersistentHost["persistenthost (persistenthost package)"]
    ACPClient["acpsdk.ClientSideConnection"]
    ConfigOptions["Config Options APIs"]
    PermissionPolicy["Permission Policy Func"]
    EventStream["ports.ChatEvent Stream"]

    NLAgent -->|Uses Protocol ACP| ACPDriver
    ACPDriver -->|Manages| Conversation
    Conversation --> ACPClient
    ACPDriver --> PersistentHost
    Conversation --> ConfigOptions
    Conversation --> PermissionPolicy
    Conversation --> EventStream
```

**Explanation:**

- The driver binds AO's generic chat driver interface to the ACP-based agent protocol.
- Each conversation instance wraps an ACP client connection and handles session state, events, and config options.
- The persistent host component abstracts spawning and connecting to the ACP bridge executable.
- Permission policies and config options enable AO to automate and customize permission flows.
- Events from ACP are normalized and emitted via the AO chat event stream.

Sources:  
`backend/internal/adapters/chatdriver/acp/driver.go:1-158`  
`backend/internal/adapters/chatdriver/acp/conversation.go:1-203`  
`backend/internal/adapters/chatdriver/acp/config_options.go:1-178`  
`backend/internal/adapters/chatdriver/acp/driver_test.go:1-179`  

---

## 3. Codex App Server Driver

### 3.1. Driver Core

The Codex App Server driver is implemented in `backend/internal/adapters/chatdriver/codexappserver/driver.go`.

- It integrates with the Codex agent plugin for binary discovery and auth probing.
- Manages conversations over app-server threads instead of ACP sessions.
- Supports rich capabilities including streaming, approvals, history, compaction, usage reporting, and tool interaction.
- Maintains a persistent connection abstraction (`proc`) with stdin/stdout pipes.
- Implements protocol handshake, thread start/resume, turn start/interrupt, and lifecycle events.
- Requires version compatibility with a minimum Codex version `0.146.0`.

The driver exposes a `Driver` type with methods to start conversations and discover models:

```go
type Driver struct {
	plugin       codexPlugin
	log          *slog.Logger
	spawn        spawnFunc
	versionProbe versionProbeFunc
	persistent   bool
	connectHost  persistentConnectFunc
}
```

### 3.2. Conversation Implementation

`conversation` in `codexappserver/conversation.go` represents an active Codex thread interaction:

- Tracks thread ID, history pointer, permission state, and model defaults.
- Coordinates request/response flows with serialized turn dispatch locks.
- Maintains event channel for AO to read normalized chat events.
- Supports live reconnection, hibernation, compaction, and MCP reload.
- Buffers events and handles approval methods distinctly.
- Uses mutexes to protect mutable shared state.

### 3.3. Integration with Agent Plugin and Process Spawn

- Binary resolution and auth probing defer to the existing Codex agent plugin to avoid duplication.
- Process spawning and environment setup are customizable, employing persistent host connection helpers.
- The driver ensures safe upgrades by requiring tested minimum versions and exercising all mutating protocol calls during discovery.

### 3.4. Test Infrastructure and Coverage

The `driver_test.go` provides a scripted in-memory server emulation that responds to expected protocol methods, enabling reliability testing without external dependencies.

---

### Diagram 2: Codex App Server Driver — Mapping Natural Language Concepts to Code Entities

```mermaid
flowchart LR
    CodexAgent["Natural Language: Codex App Server Coding Agent"]
    CodexDriver["codexappserver.Driver (codexappserver/driver.go)"]
    CodexConv["codexappserver.conversation (conversation.go)"]
    AgentPlugin["Codex Agent Plugin (plugin interface)"]
    Proc["process struct (pipes & lifecycle)"]
    EventStream["ports.ChatEvent Stream"]

    CodexAgent -->|Codex IPC Protocol| CodexDriver
    CodexDriver --> CodexConv
    CodexDriver --> AgentPlugin
    CodexConv --> Proc
    CodexConv --> EventStream
```

**Explanation:**

- AO's Codex driver wraps communications with `codex app-server` processes.
- The driver references the agent plugin for binary and auth status.
- Each conversation ties to a process managing stdin/stdout IPC.
- Event stream normalization bridges Codex protocol details to AO abstractions.

Sources:  
`backend/internal/adapters/chatdriver/codexappserver/driver.go:1-167`  
`backend/internal/adapters/chatdriver/codexappserver/conversation.go:1-171`  
`backend/internal/adapters/chatdriver/codexappserver/driver_test.go:1-234`  

---

## 4. Driver Registry

Within the system, chat drivers are registered per agent harness, allowing a single dispatcher to instantiate the appropriate driver.

- ACP driver fulfills many agent harnesses such as Claude Code, Cursor, OpenCode.
- Codex App Server driver is dedicated to the Codex harness.
- This separation permits flexible extension and consistent interface adherence (`ports.ChatDriver`).

---

## 5. ACP Runtime Helper Build

AO bundles a lightweight Node.js runtime environment housing an ACP protocol bridge adapter script (`claude-agent-acp`).

- The build scripts (`frontend/scripts/build-acp-runtime.mjs` and helpers) create a minimal Node environment pinned to Node.js v22.23.2.
- It installs necessary `package.json` and patches the published ACP adapter JavaScript.
- Patching adjusts runtime behaviors:
  - Preserves retry delays in session failure events.
  - Enhances the SDK context usage reporting.
  - Adds a native task hibernation check to avoid premature sleep.
- The build extracts the Node runtime, prunes development tools and optional dependencies, and verifies integrity by checksum.
- This runtime is shipped within AO resources, isolating the ACP bridge and ensuring compatibility.

---

### Diagram 3: Build ACP Runtime Helper Packaging Flow

```mermaid
flowchart TD
    StartBuild["Start ACP Runtime Packaging"]
    CopySources["Copy runtimeSourceFiles: package.json, package-lock.json"]
    RunNPM["Run npm ci --omit=dev"]
    PatchRetry["Patch Claude retry delay in acp-agent.js"]
    PatchContext["Patch context usage reporting"]
    PatchHibernation["Patch native-task hibernation check"]
    DownloadNode["Download Node.js v22.23.2 binary archive"]
    ExtractNode["Extract Node archive to work directory"]
    PruneNode["Prune node dev tools & optional deps"]
    RemoveNativeClaudePackages["Remove native Claude SDK executables"]
    WriteMarker["Write build signature marker file"]
    EndBuild["ACP Runtime Ready for Packaging"]

    StartBuild --> CopySources --> RunNPM
    RunNPM --> PatchRetry --> PatchContext --> PatchHibernation
    PatchHibernation --> DownloadNode --> ExtractNode --> PruneNode
    PruneNode --> RemoveNativeClaudePackages --> WriteMarker --> EndBuild
```

**Explanation:**

- The scripts automate packaging the minimal Node runtime and the required ACP JavaScript adapter with clarifying patches.
- Final output is a clean, fingerprinted packaged runtime to be used by AO at runtime.

Sources:  
`frontend/scripts/build-acp-runtime.mjs:1-156`  
`frontend/scripts/build-acp-runtime-helpers.mjs:1-179`  

---

## 6. Summary of Key Interfaces and Functions

| Component                          | Role/Responsibility                                                                                           | Location                                              |
|----------------------------------|-------------------------------------------------------------------------------------------------------------|-------------------------------------------------------|
| `acp.Driver`                     | Manages the lifecycle and communication with ACP agents, session, and conversation states.                  | `backend/internal/adapters/chatdriver/acp/driver.go` |
| `acp.conversation`               | Stateful handler of an ACP chat conversation, event normalization, history replay, and concurrency control.| `backend/internal/adapters/chatdriver/acp/conversation.go` |
| `codexappserver.Driver`          | Controls Codex app-server IPC agent lifecycle and sessions.                                                 | `backend/internal/adapters/chatdriver/codexappserver/driver.go` |
| `codexappserver.conversation`    | Handles conversation logic over Codex app-server protocol with thread and turn management.                   | `backend/internal/adapters/chatdriver/codexappserver/conversation.go` |
| `persistenthost`                 | Helper process that abstracts process spawn and protocol multiplexing for ACP and persistent drivers.       | `backend/internal/adapters/chatdriver/persistenthost` |
| ACP Runtime Helper Build Scripts | Packages and patches a minimal Node runtime with ACP JavaScript adapter for use in AO.                       | `frontend/scripts/build-acp-runtime*.mjs`              |

---

This page completes the detailed description of the ACP and Codex App Server chat drivers, their conversation and history integration, driver registry role, and ACP runtime packaging for Orchestrator Inc's agent-orchestrator codebase.

---

# Additional References for Deep Dive

- To understand full chat event handling, explore `acp/conversation.go` and `codexappserver/conversation.go`.
- To trace process lifecycle and spawn logic, see driver implementations under `driver.go`.
- For testing examples simulating IPC and protocol negotiation flows, check `driver_test.go` files.
- For runtime helper build details and patch rationale, consult frontend build script files.

---

Sources:  
`backend/internal/adapters/chatdriver/acp/driver.go:1-158`  
`backend/internal/adapters/chatdriver/acp/conversation.go:1-203`  
`backend/internal/adapters/chatdriver/acp/config_options.go:1-178`  
`backend/internal/adapters/chatdriver/codexappserver/driver.go:1-167`  
`backend/internal/adapters/chatdriver/codexappserver/conversation.go:1-171`  
`backend/internal/adapters/chatdriver/acp/driver_test.go:1-179`  
`backend/internal/adapters/chatdriver/codexappserver/driver_test.go:1-234`  
`frontend/scripts/build-acp-runtime-helpers.mjs:1-179`  
`frontend/scripts/build-acp-runtime.mjs:1-156`

---

# Page: Model Catalog, Pricing & Accounts

# Model Catalog, Pricing & Accounts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/adapters/agent/modelcatalog/catalog.go](backend/internal/adapters/agent/modelcatalog/catalog.go)
- [backend/internal/adapters/agent/modelcatalog/catalog_test.go](backend/internal/adapters/agent/modelcatalog/catalog_test.go)
- [backend/internal/adapters/agent/modelcatalog/claude_provider_test.go](backend/internal/adapters/agent/modelcatalog/claude_provider_test.go)
- [backend/internal/service/agent/codex_account_bootstrap_test.go](backend/internal/service/agent/codex_account_bootstrap_test.go)
- [backend/internal/service/agent/codex_account_catalog.go](backend/internal/service/agent/codex_account_catalog.go)
- [backend/internal/service/agent/codex_account_launch_readiness_test.go](backend/internal/service/agent/codex_account_launch_readiness_test.go)
- [backend/internal/service/agent/codex_account_reconcile.go](backend/internal/service/agent/codex_account_reconcile.go)
- [backend/internal/service/agent/codex_account_service.go](backend/internal/service/agent/codex_account_service.go)
- [backend/internal/service/agent/codex_accounts.go](backend/internal/service/agent/codex_accounts.go)
- [backend/internal/service/agent/codex_accounts_test.go](backend/internal/service/agent/codex_accounts_test.go)
- [backend/internal/service/agent/codex_secure_file.go](backend/internal/service/agent/codex_secure_file.go)
- [docs/screenshots/pr-4924/README.md](docs/screenshots/pr-4924/README.md)
- [docs/screenshots/pr-4924/test-output.txt](docs/screenshots/pr-4924/test-output.txt)
- [docs/screenshots/pr-4924/verification.png](docs/screenshots/pr-4924/verification.png)
- [frontend/src/renderer/components/settings/CodexAccountLoginTerminalPanel.tsx](frontend/src/renderer/components/settings/CodexAccountLoginTerminalPanel.tsx)
- [frontend/src/renderer/components/settings/CodexAccountRow.tsx](frontend/src/renderer/components/settings/CodexAccountRow.tsx)
- [frontend/src/renderer/components/settings/CodexAccountsSection.test.tsx](frontend/src/renderer/components/settings/CodexAccountsSection.test.tsx)
- [frontend/src/renderer/components/settings/CodexAccountsSection.tsx](frontend/src/renderer/components/settings/CodexAccountsSection.tsx)
- [frontend/src/renderer/hooks/codex-accounts-state.ts](frontend/src/renderer/hooks/codex-accounts-state.ts)
- [pricing/catalog/v1/manifest.json](pricing/catalog/v1/manifest.json)
- [pricing/catalog/v1/providers/anthropic/11fc6828fe9e6d29c02667558a09fa9631ed853bba62d7edc3b99ecf4560635a.json](pricing/catalog/v1/providers/anthropic/11fc6828fe9e6d29c02667558a09fa9631ed853bba62d7edc3b99ecf4560635a.json)
- [pricing/catalog/v1/providers/anthropic/1557921104600daafcbc91ce1d43a23623cc1d334399813ebd1a098b0727a9b0.json](pricing/catalog/v1/providers/anthropic/1557921104600daafcbc91ce1d43a23623cc1d334399813ebd1a098b0727a9b0.json)
- [pricing/catalog/v1/providers/anthropic/271d3115c3eb5f5f264fbf6362f1c1571bef60ca92e249ef396856df0b9a93d8.json](pricing/catalog/v1/providers/anthropic/271d3115c3eb5f5f264fbf6362f1c1571bef60ca92e249ef396856df0b9a93d8.json)
- [pricing/catalog/v1/providers/anthropic/33d165bb4c4cabf0cdbf924e34181fb8da0b898f9fe69ef769422b91e25ccba4.json](pricing/catalog/v1/providers/anthropic/33d165bb4c4cabf0cdbf924e34181fb8da0b898f9fe69ef769422b91e25ccba4.json)
- [pricing/catalog/v1/providers/anthropic/6fca7bcb2bb49c03513a71a47eeb21fc5d2fafe642bc9723beed2d18f7223f52.json](pricing/catalog/v1/providers/anthropic/6fca7bcb2bb49c03513a71a47eeb21fc5d2fafe642bc9723beed2d18f7223f52.json)
- [pricing/catalog/v1/providers/openai/4533a965c1db87dc06954c062378f08c621934f009d28407c5366e2512911ea2.json](pricing/catalog/v1/providers/openai/4533a965c1db87dc06954c062378f08c621934f009d28407c5366e2512911ea2.json)
- [pricing/catalog/v1/providers/openai/62eed0ad2d9aa6e3dbe893017c4079f0537daf9160329f474b8215594fd11213.json](pricing/catalog/v1/providers/openai/62eed0ad2d9aa6e3dbe893017c4079f0537daf9160329f474b8215594fd11213.json)
- [pricing/catalog/v1/providers/openai/8323006ec3d72ef1d01964cea30ae3002b3e3dc897acfc20b5d6af2393b3e331.json](pricing/catalog/v1/providers/openai/8323006ec3d72ef1d01964cea30ae3002b3e3dc897acfc20b5d6af2393b3e331.json)
- [pricing/catalog/v1/providers/openai/ec9b5a1eb1d8715c7ecca28c4ec7fcd8cd5e523b29b3b89f5587c15f8f73f238.json](pricing/catalog/v1/providers/openai/ec9b5a1eb1d8715c7ecca28c4ec7fcd8cd5e523b29b3b89f5587c15f8f73f238.json)
- [pricing/catalog/v1/providers/openai/ed63638d5b23c60b6b4f99daf95236a039036bf7fc0939fd45d24a5e12bdfbae.json](pricing/catalog/v1/providers/openai/ed63638d5b23c60b6b4f99daf95236a039036bf7fc0939fd45d24a5e12bdfbae.json)
- [pricing/catalog/v1/providers/zai/165b784ca0da2669bff1bcf461c0fb0b7ffbaefaae86fb88644e3e13de894d3c.json](pricing/catalog/v1/providers/zai/165b784ca0da2669bff1bcf461c0fb0b7ffbaefaae86fb88644e3e13de894d3c.json)

</details>



This section documents the implementation details and concepts around the **Model Catalog**, **Pricing Catalog JSON manifests**, **usage collection**, and **Codex account management** within the AO Agent Orchestrator codebase. It covers how multiple model catalogs from diverse providers and agent CLIs are normalized and exposed, how pricing information is loaded and utilized, and how Codex accounts are managed for authentication and usage tracking.

---

## 1. Purpose and Scope

- Provide a unified **model catalog** interface that consolidates heterogeneous model lists from various agent CLIs and remote providers, supporting user selection and discovery.
- Manage **pricing catalogs** loaded from JSON manifests per provider and model, enabling cost calculations and telemetry.
- Track usage data for API calls with associated accounts, enabling cost-aware orchestration.
- Coordinate **Codex account management** for authentication, device reconciliation, session lifecycle, and terminal-based login flows.
- Expose these capabilities as services consumed by the daemon API and UI layers.

---

## 2. Model Catalog

### 2.1 Overview

The **Model Catalog** system normalizes diverse model listing methods exposed by various agent command line interfaces (CLIs) into a common catalog format. Each coding agent (Claude Code, Codex, Cursor, etc.) has its own method of listing supported models, often via CLI commands or JSON manifests. The goal is to unify these heterogenous surfaces into a consistent API.

The core package responsible for this is `backend/internal/adapters/agent/modelcatalog`.

### 2.2 Key Concepts and Data Flow

- **Discovery mechanism**: Each agent adapter runs the agent's CLI command to list models (e.g., `models`, `--list-models`, or JSON commands). These commands may involve initialization, network refresh, or authentication checks.
- **Command specifications**: `commandSpecs` maps agent names to the CLI arguments and parsers used to obtain their model catalogs.
- **Sign-in checks**: For CLIs that open a browser sign-in page if unauthorized, a `signInCheck` pre-flight command verifies login status before running model discovery.
- **Timeout and cancellation**: Long-running CLI commands are bounded by a 20s timeout to ensure responsiveness.
- **Normalization**: Model entries are normalized to ensure consistent IDs, labels, and marking defaults.
- **Fallback aliases**: When discovery fails, static aliases fallback to avoid empty catalogs.

### 2.3 Core Implementation Details

- The main discovery function orchestrates running CLI commands using Go's `exec` package with designated `args` from `commandSpecs`.
- Output is parsed by agent-specific parsers (e.g., `parseIDLines`, `parseJSONModels`, `parseCursorModels`).
- The discovery command can be blocked if a user is not signed in, detected via `signInCheck.check`.
- Errors are wrapped and sanitized to remove ANSI escape codes and manage output length.
- The `Base` function provides a hardcoded catalog view for agents without CLI discovery or unavailable commands.
- The `catalog.go` file contains the majority of this logic in lines [backend/internal/adapters/agent/modelcatalog/catalog.go:1-157]().

### 2.4 Example Diagram: Natural Language "Model Catalog" to Code Entities

```mermaid
graph TD
  A["Natural Language: 'Model Catalog'"] --> B["Go Package: modelcatalog"]
  B --> C["commandSpecs (map[string]commandSpec)"]
  B --> D["signInCheck - login preflight"]
  B --> E["modelCommand - runs CLI"]
  B --> F["Parsers: parseIDLines, parseJSONModels, parseCursorModels, etc."]
  B --> G["Base() - static fallback catalog"]
  E --> H["exec.Command"]
```

---

## 3. Pricing Catalog

### 3.1 Pricing JSON Manifests Structure

- Providers publish JSON pricing manifests under `pricing/catalog/v1/providers/{provider}/{sha256}.json`.
- The top-level manifest, like `pricing/catalog/v1/manifest.json`, references source repository metadata and lists all provider manifests.
- Each provider manifest lists models with per-token pricing for different token categories (e.g., uncached input, cache reads, output).
- Example pricing rates include:
  - `uncachedInputUsdPerToken`
  - `cacheReadUsdPerToken`
  - `cacheWriteUsdPerToken`
  - `outputUsdPerToken`
- These provide granular cost metrics allowing AO to meter and bill users accurately.

### 3.2 Usage in the Codebase

- Pricing manifests are consumed by the daemon to apply cost calculations per request results.
- Currently, pricing data is statically embedded by loading JSON files from the `pricing/catalog/v1/` directory in builds.
- The full JSON manifests are designed for easy update and caching.

---

## 4. Usage Collection

- The system tracks usage metrics for API calls per model, provider, and account.
- This enables telemetry on token consumption, cost accumulation, and resetting usage credits.
- Usage summaries are cached and refreshed periodically.
- The usage tracking interacts closely with the Codex account system for per-account quota management.

---

## 5. Codex Account Management

### 5.1 Overview

The **Codex account management** subsystem handles authentication, login sessions, capability detection, and usage reconciliation for Codex-related agents (e.g., OpenAI Codex, GPT-based providers).

### 5.2 Main Components

- `codexAccountManager` (`backend/internal/service/agent/codex_accounts.go`) is the core struct managing accounts.
- Maintains synchronized state maps of active accounts, authentication states, account snapshots, usage data, and device-wide account reconciliation.
- Manages terminal sessions for login flows via `codexAccountLoginTerminalService`.
- Exposes thread-safe methods to:
  - Wait for account store readiness.
  - Refresh accounts and their authentication states.
  - Trigger device global reconciliations.
  - Consume usage reset credits.

### 5.3 Data Models

- `CodexAccounts`: a display-safe account snapshot with active IDs, capabilities, and reconciliation status.
- `codexAccountDescriptor` and `codexAccountRecord`: internal descriptors with filesystem-backed storage of accounts.
- `CodexActiveLogin`: in-memory login state including ephemeral shell terminal metadata.
  
### 5.4 Account Lifecycle and Reconciliation

- Upon startup, the manager initializes the account store from disk.
- Periodically or on demand runs device reconciliation to verify stored credentials against system state.
- Account login flows are terminal-driven with command execution isolating credentials.
- Accounts can be switched or refreshed selectively.
- Authentication verification adjusts account readiness states used by the daemon to authorize agent use.

### 5.5 Synchronization and Concurrency

- Uses mutexes and channels to serialize store access, reconcile calls, and authentication state mutations.
- Supports cancelable operations and exponential backoff retry for failures.

### 5.6 Service Integration

- The Service layer (`codex_account_service.go`) calls `EnsureCodexAccounts` or `CachedCodexAccounts` to query up-to-date account info.
- Applies authentication verification logic to gate agent readiness for Codex-based agents.
- Allows consuming reset credits for usage limits, enhancing resilient usage billing.
  
### 5.7 Example Diagram: Codex Account System Natural Language to Code

```mermaid
graph TD
  AO["AO 'Codex Account Management' subsystem"] --> M["codexAccountManager (struct)"]
  M --> A["codexAccountCatalog (account storage)"]
  M --> T["codexAccountLoginTerminalService (shell terminal management)"]
  M --> U["Usage states & capacity coordinator"]
  M --> R["Background reconciliation & state refresh"]
  M --> SVC["Service Layer (codex_account_service.go)"]
  SVC --> M
  M --> FS["Disk JSON descriptors & credential files"]
```

---

## 6. Summary Table of Key Files & Components

| Component                  | File Path                                           | Description                                              |
|----------------------------|----------------------------------------------------|----------------------------------------------------------|
| Model Catalog core         | `backend/internal/adapters/agent/modelcatalog/catalog.go` [1-157]() | Model CLI command execution, output parsing, normalization       |
| Pricing manifests          | `pricing/catalog/v1/manifest.json` and provider JSONs | Pricing data for models per provider                      |
| Codex Account Manager      | `backend/internal/service/agent/codex_accounts.go` [1-173]() | Main account coordination, state, synchronization       |
| Codex Account Catalog      | `backend/internal/service/agent/codex_account_catalog.go` [1-216]() | File-backed account metadata storage                      |
| Codex Account Service      | `backend/internal/service/agent/codex_account_service.go` [1-155]() | Service layer integration exposed to higher level APIs  |
| Account Reconciliation     | `backend/internal/service/agent/codex_account_reconcile.go` [1-199]() | Device-wide account state verification and refresh       |

---

## 7. Data Flow Overview: Model Discovery and Codex Account Authentication

```mermaid
flowchart TD
  UserAction["User in UI requests model list or account info"]
  UserAction --> Service["Agent Service Layer (`Service`)"]
  Service --> ModelCatalog["modelcatalog Package\n- Runs agent CLI commands\n- Parses output\n- Normalizes models"]
  ModelCatalog --> DaemonCache["Daemon caches normalized models"]

  UserAction --> Service
  Service --> CodexAccounts["CodexAccountManager"]
  CodexAccounts --> AccountStore["Local File Storage of account JSON descriptors"]
  CodexAccounts --> TerminalService["Shell Terminal Login Flows"]
  CodexAccounts --> Reconcile["Device-wide Credential Reconciliation"]
  CodexAccounts --> UsageTracking["Usage Collection & Quota Tracking"]

  DaemonCache --> UI["Renderer UI Model Picker"]
  CodexAccounts --> UI["Renderer UI Account Display"]

  style Service fill:#f9f9f9,stroke:#333,stroke-width:2px
  style ModelCatalog fill:#eef,stroke:#333
  style CodexAccounts fill:#efe,stroke:#333
```

---

# Appendix: Highlights of Specific Implementation Details

### Model Catalog: Sign-in Check Logic

- Certain CLIs (e.g., Kiro) run a pre-check CLI command (`whoami --format json`) to verify if the user is signed in.
- If unauthorized, the model discovery command is suppressed, avoiding unexpected browser sign-in popups.
- Implemented in `signInCheck.check` [backend/internal/adapters/agent/modelcatalog/catalog.go:49-98]().

### Codex Account Descriptor Management

- Account descriptors live in JSON files named `account.json` containing metadata like ID, auth method, creation and verification timestamps.
- Descriptor updates occur atomically with synchronized locks.
- Verified states update last-seen timestamps and labels adapted from the email field if safe.
- Managed inside `codexAccountCatalog` with strict controls around reading and writing these files [backend/internal/service/agent/codex_account_catalog.go:34-216]().

### Account Login via Shell Terminal

- Login flows spawn shell terminals linked to specific terminals tracked safely via handles.
- Terminal commands handle interactive OAuth flows or token writing.
- The manager controls concurrent login operations, respecting process limits.
- Defined via the interface `codexAccountLoginTerminalService` with implementations inside `codex_accounts.go` [backend/internal/service/agent/codex_accounts.go:33-173]().

### Usage and Capability Checks

- Cached usage records include token consumption and credit reset info.
- Capabilities describe what actions (read capacity, reset credits) are supported by an account/provider.
- Usage states expire after a TTL, prompting background refresh.
- Used by service layer to verify readiness of Codex agents before launch [backend/internal/service/agent/codex_account_service.go:17-87]().

---

## References

Sources:

- `backend/internal/adapters/agent/modelcatalog/catalog.go:1-157`  
- `pricing/catalog/v1/manifest.json` and `pricing/catalog/v1/providers/*/*.json`  
- `backend/internal/service/agent/codex_accounts.go:1-173`  
- `backend/internal/service/agent/codex_account_catalog.go:1-216`  
- `backend/internal/service/agent/codex_account_service.go:1-155`  
- `backend/internal/service/agent/codex_account_reconcile.go:1-199`  
- `backend/internal/adapters/agent/modelcatalog/claude_provider_test.go:1-186`  

---

This completes the detailed technical overview of the Model Catalog, Pricing, and Account management within the AO Agent Orchestrator backend system.

---

# Page: Desktop Application (Electron)

# Desktop Application (Electron)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/e2e/support/fake-bridge.ts](frontend/e2e/support/fake-bridge.ts)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/main.ts](frontend/src/main.ts)
- [frontend/src/main/browser-view-host.test.ts](frontend/src/main/browser-view-host.test.ts)
- [frontend/src/main/browser-view-host.ts](frontend/src/main/browser-view-host.ts)
- [frontend/src/preload.ts](frontend/src/preload.ts)
- [frontend/src/renderer/components/BrowserPanel.test.tsx](frontend/src/renderer/components/BrowserPanel.test.tsx)
- [frontend/src/renderer/components/BrowserPanel.tsx](frontend/src/renderer/components/BrowserPanel.tsx)
- [frontend/src/renderer/hooks/useBrowserView.test.tsx](frontend/src/renderer/hooks/useBrowserView.test.tsx)
- [frontend/src/renderer/hooks/useBrowserView.ts](frontend/src/renderer/hooks/useBrowserView.ts)
- [frontend/src/renderer/lib/bridge.ts](frontend/src/renderer/lib/bridge.ts)
- [frontend/src/renderer/test/setup.ts](frontend/src/renderer/test/setup.ts)

</details>



This section provides a high-level overview of the desktop application built with Electron for Agent Orchestrator. The desktop app integrates tightly with the local Go daemon and offers a rich user interface using React. It consists of several coordinated parts: the Electron main process, a safe preload bridge exposing native functionality to the renderer, the React-based renderer UI, and packaging for distribution. Detailed technical aspects are covered in dedicated child pages linked below.

---

## Architecture Overview

The desktop application is structured in classical Electron style with three main components:

- **Main Process**: This is the Node.js environment that controls the app lifecycle, window creation, daemon supervision, IPC protocols, keyboard shortcuts, notifications, and more.
- **Preload Bridge**: A secure bridge injected into renderer web pages to expose limited Electron and app-specific APIs via the global `window.ao` object, enabling controlled communication between renderer and main process.
- **Renderer (React UI)**: The user interface is implemented as a modern React Single Page Application, running in the browser context provided by the Electron window and communicating with main and backend services through the preload bridge.

The main process is defined in `frontend/src/main.ts` and orchestrates starting and supervising the local backend daemon, as well as setting up protocol handlers and preload contexts. The preload script (`frontend/src/preload.ts`) exposes a rich API surface, including daemon control, editor handoff, telemetry, browser embedding, and shortcut handling. The renderer UI consumes this via a typed bridge proxy (`frontend/src/renderer/lib/bridge.ts`) and delivers the user experience.

The browser embedding subsystem, which hosts Chromium `BrowserView` components for agent browsing and annotation, is managed partially by main process modules and exposed for consumption by the renderer.

Packaging and update management is implemented with Electron Forge using custom build and maker configurations defined in the repository, supporting multiple platforms and auto-update features.

---

## Main Process

The main process lifecycle starts in `frontend/src/main.ts`. It handles:

- Launching and supervising the Go daemon process providing the core HTTP API backend.
- Setting up Electron app lifecycle events, windows, menus, and IPC channels.
- Implementing a rich preload protocol to expose controlled APIs safely to the renderer.
- Managing app-level features like keyboard shortcuts, tray integration, notifications, Sentry error reporting, telemetry, and cloud sign-in.
- Handling Electron protocols and resource interception necessary for integrated browser views.

This ensures the renderer UI remains decoupled from Node.js internals but fully empowered through the controlled preload bridge.

For complete technical details about the main process lifecycle, daemon supervision, IPC bridge, shortcuts, and notifications, see the child page [Main Process & IPC Bridge](#4.1).

---

## Preload Bridge

Electron security best practices dictate that direct access to Node.js or Electron APIs from the renderer context is unsafe. Instead, the preload script, loaded into the renderer context, exposes a carefully curated API surface via `window.ao`. This bridge exposes desktop app facilities such as:

- Daemon lifecycle operations (`start`, `stop`, `getStatus`).
- Editor handoff support (e.g., opening files in external editors).
- Telemetry bootstrap and policy settings.
- Browser embedding navigation, tab management, find-in-page, developer tools toggling.
- Shortcuts and settings event handlers.
- Clipboard operations and menu actions.

This division allows the React renderer to run in a secure sandbox, communicating asynchronously with Electron native code via IPC under the hood.

The preload bridge is implemented in `frontend/src/preload.ts` and designed to mirror the interfaces expected by the renderer. The React components access this API through the typed proxy exposed in `frontend/src/renderer/lib/bridge.ts`.

For more details on the preload API surface and IPC contracts, see [Main Process & IPC Bridge](#4.1).

---

## Renderer React Application

The renderer is a React-based frontend application running in Electron's renderer process. It communicates with the backend and main process exclusively via the preload bridge. The UI layers include:

- Browsing and interacting with agent sessions.
- Embedded browser panels featuring multi-tabbed Chromium views with annotation.
- Settings and update management interfaces.
- Terminal emulation and session controls.
- Rich Kanban-style task boards and session inspectors.

A complexity of the renderer is managing embedded Chromium BrowserViews which run isolated web runtime environments for agent browsing (managed by the main process but controlled via IPC and React state).

The renderer code relies heavily on hooks like `useBrowserView.ts` to mediate state synchronization with the browser runtime exposed by main process modules.

For detailed exploration of the renderer UI and its browser embedding, see the child pages [Embedded Browser & Annotations](#4.2) and [Updates & Packaging](#4.3).

---

## Packaging & Update System

The Electron application uses Electron Forge for packaging and creating distributable installers across platforms including macOS, Windows, and Linux.

Key aspects handled in packaging include:

- Build pipelines for the desktop app assets, including the daemon, tmux binaries, and browser runtime.
- Configuration of maker targets such as DMG (macOS), NSIS (Windows), AppImage (Linux).
- Integration of auto-updater logic with update preferences UI, update notifications, and restart flows.
- Release workflows configured to produce and publish signed official releases.

The packaging setup is driven by scripts and configs referenced in `package.json` and build-related scripts in the `scripts/` directory.

Further detailed explanations about packaging configuration, auto-update integration, and release automation are in the child page [Updates & Packaging](#4.3).

---

## Crystal View: System Components and Code Entities

```mermaid
flowchart TB
	subgraph ElectronApp
		MainProcess["Main Process\n(frontend/src/main.ts)"]
		PreloadBridge["Preload Bridge\n(frontend/src/preload.ts)"]
		RendererUI["Renderer React App\n(frontend/src/renderer/)"]
	end

	subgraph BackendDaemon
		GoDaemon["Local Go Daemon\nProvides REST API"]
	end

	MainProcess -->|Manages| GoDaemon
	MainProcess -->|Exposes secure APIs| PreloadBridge
	PreloadBridge -->|Typed APIs| RendererUI
	RendererUI -->|Control & UI| PreloadBridge
	RendererUI -->|Native UI & React Components| RendererUI
	RendererUI ---|Calls APIs| MainProcess
```

---

## Browser Embedding High-level Interaction

```mermaid
flowchart LR
	MainProcess[Main Process\n(browser-view-host.ts)]
	EmbeddedBrowser[Embedded Browser Views]
	AnnotationSubsystem[Annotations & Profiles]
	RendererUI[Renderer Components\n(BrowserPanel, Hooks)]

	MainProcess -->|Creates & manages| EmbeddedBrowser
	EmbeddedBrowser -->|Exposes state & events| RendererUI
	RendererUI -->|Sends commands| MainProcess
	EmbeddedBrowser --> AnnotationSubsystem
	AnnotationSubsystem --> RendererUI
```

---

## Summary & Child Pages

This parent page provides a structured view of the entire Electron desktop app and its major subsystems. For deep dives into specific aspects, refer to the following child pages:

- **[Main Process & IPC Bridge](#4.1)** — Lifecycle and flows in `main.ts`, daemon supervision, IPC protocol definitions, preload API, command shortcuts, and notifications.
- **[Embedded Browser & Annotations](#4.2)** — BrowserViewHost implementation details, Chromium DevTools Protocol integration, BrowserPanel UI in React, profiles management, import features, and annotation handling.
- **[Updates & Packaging](#4.3)** — Auto-update service, settings UI, release notes, Electron Forge configuration, makers for different OSes, and automated release workflows.

---

**Sources:**  
- `frontend/src/main.ts:1-172`  
- `frontend/src/preload.ts:1-184`  
- `frontend/src/renderer/lib/bridge.ts:1-66`  
- `frontend/package.json:1-142`  
- `frontend/src/main/browser-view-host.ts:1-255`  
- `frontend/src/renderer/hooks/useBrowserView.ts:1-195`  
- `frontend/src/renderer/components/BrowserPanel.tsx:1-168`

---

# Page: Main Process & IPC Bridge

# Main Process & IPC Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/httpd/server.go](backend/internal/httpd/server.go)
- [backend/internal/httpd/server_test.go](backend/internal/httpd/server_test.go)
- [backend/internal/runfile/runfile.go](backend/internal/runfile/runfile.go)
- [backend/internal/runfile/runfile_test.go](backend/internal/runfile/runfile_test.go)
- [backend/internal/service/systeminstall/agentplans.go](backend/internal/service/systeminstall/agentplans.go)
- [backend/internal/service/systeminstall/agentplans_test.go](backend/internal/service/systeminstall/agentplans_test.go)
- [backend/internal/service/systeminstall/systeminstall.go](backend/internal/service/systeminstall/systeminstall.go)
- [backend/internal/service/systeminstall/systeminstall_test.go](backend/internal/service/systeminstall/systeminstall_test.go)
- [frontend/e2e/support/fake-bridge.ts](frontend/e2e/support/fake-bridge.ts)
- [frontend/src/main.ts](frontend/src/main.ts)
- [frontend/src/main/app-shortcuts.ts](frontend/src/main/app-shortcuts.ts)
- [frontend/src/main/browser-view-host.test.ts](frontend/src/main/browser-view-host.test.ts)
- [frontend/src/main/browser-view-host.ts](frontend/src/main/browser-view-host.ts)
- [frontend/src/main/daemon-owner.test.ts](frontend/src/main/daemon-owner.test.ts)
- [frontend/src/main/daemon-owner.ts](frontend/src/main/daemon-owner.ts)
- [frontend/src/main/new-session-shortcut.test.ts](frontend/src/main/new-session-shortcut.test.ts)
- [frontend/src/preload.test.ts](frontend/src/preload.test.ts)
- [frontend/src/preload.ts](frontend/src/preload.ts)
- [frontend/src/renderer/components/BrowserPanel.test.tsx](frontend/src/renderer/components/BrowserPanel.test.tsx)
- [frontend/src/renderer/components/BrowserPanel.tsx](frontend/src/renderer/components/BrowserPanel.tsx)
- [frontend/src/renderer/components/KeyboardShortcutsDialog.test.tsx](frontend/src/renderer/components/KeyboardShortcutsDialog.test.tsx)
- [frontend/src/renderer/components/KeyboardShortcutsDialog.tsx](frontend/src/renderer/components/KeyboardShortcutsDialog.tsx)
- [frontend/src/renderer/hooks/useBrowserView.test.tsx](frontend/src/renderer/hooks/useBrowserView.test.tsx)
- [frontend/src/renderer/hooks/useBrowserView.ts](frontend/src/renderer/hooks/useBrowserView.ts)
- [frontend/src/renderer/lib/bridge.ts](frontend/src/renderer/lib/bridge.ts)
- [frontend/src/renderer/test/setup.ts](frontend/src/renderer/test/setup.ts)
- [frontend/src/shared/daemon-attach.test.ts](frontend/src/shared/daemon-attach.test.ts)
- [frontend/src/shared/daemon-attach.ts](frontend/src/shared/daemon-attach.ts)
- [frontend/src/shared/daemon-discovery.test.ts](frontend/src/shared/daemon-discovery.test.ts)
- [frontend/src/shared/daemon-discovery.ts](frontend/src/shared/daemon-discovery.ts)
- [frontend/src/shared/daemon-launch.test.ts](frontend/src/shared/daemon-launch.test.ts)
- [frontend/src/shared/daemon-launch.ts](frontend/src/shared/daemon-launch.ts)
- [frontend/src/shared/shortcuts.test.ts](frontend/src/shared/shortcuts.test.ts)
- [frontend/src/shared/shortcuts.ts](frontend/src/shared/shortcuts.ts)

</details>



This section documents the Electron desktop application's main process lifecycle, daemon supervision mechanisms, IPC protocols, the preload `window.ao` bridge for secure renderer-main communication, as well as keyboard shortcuts and notification handling.

---

## 1. Overview

The main process in the desktop app serves as the orchestrator for setting up core Electron facilities, supervising the local Go backend daemon, defining custom protocols, managing app shortcuts, and establishing IPC channels. It also configures a secure preload bridge exposed at `window.ao` enabling tightly controlled communication between renderer processes and the main process.

Key responsibilities:

- Launch and monitor the Go daemon lifecycle, restarting it on failure or config changes.
- Register app-specific `electron://` protocols and handle custom URL schemes.
- Configure global keyboard shortcuts for session and terminal management.
- Handle operating system notifications with silent or attention-grabbing triggers.
- Install and expose a preload API bridge (`window.ao`) to the renderer for rich app integration.
- Enable features like auto-updates, telemetry, and cloud authentication through modular IPC handlers.

All main process logic is implemented primarily in `frontend/src/main.ts`. The preload bridge code is in `frontend/src/preload.ts`. Renderer-side access to the bridge is through the typed stub in `frontend/src/renderer/lib/bridge.ts`.

---

## 2. Main Process Lifecycle (`main.ts`)

### 2.1. App Initialization

At app start, `main.ts` imports required Electron modules and internal utilities such as window chrome management, auto-updater, daemon launch helpers, and telemetry controllers.

The main execution programmatically:

- Initializes crash/error reporting via Sentry.
- Sets up daemon telemetry client and desktop telemetry controller.
- Resolves the daemon launch parameters, including environment and path resolution.
- Starts the daemon process and attaches to its status via supervisor link.
- Configures custom `electron://` schemes for embedding resources securely.
- Establishes system-wide keyboard shortcuts.
- Sets up tray icon and lifecycle if tray is enabled.
- Launches the main application window (`BaseWindow`).

This initialization sequence ensures the daemon is running and the main window is ready before declaring the app ready.

### 2.2. Daemon Supervision

`main.ts` supervises the lifecycle of the local Go daemon process with several helpers:

- `resolveDaemonLaunch()` determines how to launch or connect to the daemon given config and environment.
- The daemon is spawned with environment variables merged from resolved shell environments, daemon-specific env, and telemetry settings.
- A watch keeps the daemon alive (`keepDaemonAlive()`) and reattaches on port or state changes.
- If the daemon crashes or exits unexpectedly, `main.ts` schedules a restart unless the app is quitting.
- Startup details for slow daemon launches are updated and surfaced to the renderer.

This robust supervision ensures the local backend agent stays operational as the trusted command and data source for the desktop app.

### 2.3. Protocol Registration

The app defines custom Electron protocols:

- `electron://` for loading app resources with additional security headers.
- `cloud://` schemes are registered and handled for deep linking and cloud auth (see `cloud-auth.ts`).
  
These protocols allow embedding resources and communicating securely across app components and instances.

### 2.4. Keyboard Shortcuts and Tray

The main process attaches a rich set of global keyboard shortcuts related to:

- Creating new sessions or shell terminals.
- Navigating between sessions and tabs.
- Opening settings or help dialogs.
- Closing terminals with a shortcut toggle feature.

Shortcut handlers dispatch IPC signals to renderer windows to trigger UI actions accordingly.

When enabled, system tray icons and lifecycle management allow background operation with click/interaction integration.

### 2.5. Notification Handling

The main process receives app notification signals indicating:

- When to bounce the dock icon (macOS) for attention.
- When to display native system notifications with silent or alerting options.
- When to cancel or update notifications based on app state changes.

The notification system respects user focus and quiet states to minimize annoyance.

---

## 3. IPC Bridge (Preload Script)

### 3.1. Preload Bridge (`window.ao`)

The preload script (`frontend/src/preload.ts`) defines a secure context bridge exposing the `window.ao` object to all renderer processes. This bridge implements a comprehensive namespace subdivided into areas such as:

- `app`: general app operations (version, directory picker, repo checks, external URL opening)
- `daemon`: daemon lifecycle controls (start, stop, restart, status updates)
- `terminal`: terminal interactions and shortcuts
- `window`: window state and zoom handling
- `theme`: UI theme setting and persistence
- `menu`: menu actions and notifications
- `clipboard`: read/write clipboard text
- `editorHandoff`: editor handoff targets and open invocations
- `telemetry`: telemetry bootstrap, policy, event capture
- `browser`: browser preview control, tabs, navigation, devtools, and annotations
- `tray`: system tray interactions (open sessions, attention states)

Communication is implemented using `ipcRenderer` channels and `invoke` calls, abstracting message passing into typed async methods and event subscriptions.

### 3.2. Early Path Opening Capture

The preload captures early invocations of opening folder paths before the renderer app is fully ready by buffering paths and dispatching them once the listener is registered.

### 3.3. Telemetry Policy and Queue Management

The bridge listens and dispatches telemetry policy changes and queue purge requests to support policy enforcement and telemetry data management transparently to the UI.

---

## 4. Data Flow Diagram: Desktop Main Process and Preload Bridge

```mermaid
flowchart TB
  subgraph MainProcess[Electron Main Process (main.ts)]
    MP1[Initialize app & Sentry]
    MP2[Resolve daemon launch spec]
    MP3[Spawn local Go daemon]
    MP4[Keep daemon alive & supervise]
    MP5[Register protocols: electron://, cloud://]
    MP6[Setup global keyboard shortcuts]
    MP7[Create main app window]
    MP8[Install tray & notification handlers]
  end

  subgraph Preload[Preload Script (preload.ts)]
    PL1[Expose window.ao bridge]
    PL2[Implement typed IPC invoke & on handlers]
    PL3[Buffer early open folder paths]
    PL4[Listen for telemetry policy via ipcRenderer]
    PL5[Relay shortcut & daemon status events]
  end

  subgraph Renderer[Renderer Process (React UI)]
    R1[Access window.ao APIs]
    R2[Send commands: daemon/start, navigate, edit, etc.]
    R3[Receive updates: daemon status, notifications]
  end

  MP1 --> MP2 --> MP3 --> MP4
  MP4 --> MP5 --> MP6 --> MP7 --> MP8

  MP7 -->|Attaches preload script| PL1
  PL1 --> PL2 --> PL3 --> PL4 --> PL5
  PL5 -->|IPC messages| MP4 & MP6 & MP8
  PL2 -->|Invoke calls| MP3 & MP4 & MP6

  R1 -->|Calls| PL2
  R3 <--|Events| PL5
```

Sources: `frontend/src/main.ts:1-172`(), `frontend/src/preload.ts:1-184`()


---

## 5. Key Classes and Functions

### 5.1 `BaseWindow` (Electron main window class)

- Represents the main application window.
- Handles window lifecycle events, titlebar integration (`window-chrome.ts`), and composition.
- Registers keyboard shortcut listeners for UI-focused actions.

### 5.2 Daemon Launch and Supervision

- `resolveDaemonLaunch()` (shared module) determines binary path, env, and launch args.
- The main process launches the daemon child process with `spawn`.
- `keepDaemonAlive()` monitors daemon process health and triggers restarts.
- HTTP API port and status are monitored for readiness and takeover logic.

### 5.3 Preload IPC Bridge Handlers

- The preload exposes typed async methods to start/stop daemon, open directories, interact with terminals, and manage app windows.
- Event subscriptions allow the renderer to react to updates in daemon status, keyboard shortcuts, telemetry policy changes, and more.
- Early open folder paths are buffered in `bufferedOpenFolderPath` to avoid losing events before UI ready.

---

## 6. Keyboard Shortcuts Implementation

The main process attaches global shortcuts such as:

- **New Session:** Creates a new coding session.
- **New Shell Terminal:** Opens a new shell terminal tab.
- **Next/Previous Session/Tab:** Navigates between sessions or browser tabs.
- **Close Shell Terminal Shortcut:** Toggle-enabled shortcut to close terminals quickly.

Shortcut presses result in IPC messages dispatched via `ipcMain` to renderer windows, invoking UI mutations accordingly.

---

## 7. Notification and Dock Bounce Handling

Notification signals from app logic tell the main process to:

- Bounce the Dock icon on macOS to signal attention (using `dockBounceType` logic).
- Show native notifications using Electron's `Notification` API.
- Toggle silent vs alerting notification types based on context.
- Cancel existing notifications or update them.

The notification system integrates tightly with renderer state signals and user focus to optimize UX.

---

## 8. Renderer Access via `aoBridge`

The renderer uses a stub in `frontend/src/renderer/lib/bridge.ts` to access the preload API via `window.ao`. This provides seamless fallback stubs in browser preview mode or test environments.

This bridge layer supports:

- Invocations of main process commands.
- Async event listeners for daemon status, telemetry, notifications.
- Access to the local daemon HTTP API via internal multiplexing.
- Keyboard shortcut and terminal focus controls.

---

## 9. Summary Diagram: Natural Language Components to Code Entities

```mermaid
graph TD
  DesktopApp["Desktop Application (Electron)"] -->|manages| MainProcess["main.ts"]
  MainProcess -->|launches & monitors| DaemonProcess["Go Daemon (local backend)"]
  MainProcess -->|registers| Protocols["electron://, cloud:// protocols"]
  MainProcess -->|exposes| PreloadBridge["preload.ts (window.ao bridge)"]
  PreloadBridge -->|used by| Renderer["Renderer (React UI)"]
  Renderer -->|calls| PreloadBridge
  Renderer -->|receives events| PreloadBridge
  Renderer -->|invokes via aoBridge| windowAo["window.ao (preload API surface)"]

  Shortcuts["App Keyboard Shortcuts"] -->|listened by| MainProcess
  Notifications["Notification & Dock Bounce"] -->|handled by| MainProcess

  DaemonProcess -. sends status & health .-> MainProcess
  MainProcess -. forwards status .-> Renderer
```

Sources: `frontend/src/main.ts`(), `frontend/src/preload.ts`(), `frontend/src/renderer/lib/bridge.ts`()


---

# Appendix: Important Source File References

| Topic                         | Primary Source File(s) & Lines                   |
|-------------------------------|-------------------------------------------------|
| Main process lifecycle         | `frontend/src/main.ts:1-172`                     |
| IPC Preload bridge             | `frontend/src/preload.ts:1-184`                  |
| Renderer bridge stub           | `frontend/src/renderer/lib/bridge.ts:1-66`       |
| Keyboard shortcuts             | `frontend/src/main/app-shortcuts.ts` (see import)|
| Daemon supervision & launch   | `frontend/src/main.ts` (lines 71-164)           |
| Protocol registration          | `frontend/src/main.ts` (lines 17-24, 120-130)   |
| Notifications & dock bounce    | `frontend/src/main.ts` (lines 166-172)           |

---

This completes the full technical detail coverage for the "Main Process & IPC Bridge" in section 4.1.

---

# Page: Embedded Browser & Annotations

# Embedded Browser & Annotations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/frontend.yml](.github/workflows/frontend.yml)
- [backend/internal/cli/browser.go](backend/internal/cli/browser.go)
- [backend/internal/cli/browser_test.go](backend/internal/cli/browser_test.go)
- [backend/internal/httpd/controllers/browser.go](backend/internal/httpd/controllers/browser.go)
- [backend/internal/httpd/controllers/browser_test.go](backend/internal/httpd/controllers/browser_test.go)
- [backend/internal/skillassets/using-ao/commands/browser.md](backend/internal/skillassets/using-ao/commands/browser.md)
- [frontend/e2e/support/fake-bridge.ts](frontend/e2e/support/fake-bridge.ts)
- [frontend/scripts/run-browser-postcondition-integration.mjs](frontend/scripts/run-browser-postcondition-integration.mjs)
- [frontend/src/annotate-preload.test.ts](frontend/src/annotate-preload.test.ts)
- [frontend/src/annotate-preload.ts](frontend/src/annotate-preload.ts)
- [frontend/src/main.ts](frontend/src/main.ts)
- [frontend/src/main/agent-browser-runtime.test.ts](frontend/src/main/agent-browser-runtime.test.ts)
- [frontend/src/main/agent-browser-runtime.ts](frontend/src/main/agent-browser-runtime.ts)
- [frontend/src/main/browser-action-postconditions.integration.ts](frontend/src/main/browser-action-postconditions.integration.ts)
- [frontend/src/main/browser-profile-import.test.ts](frontend/src/main/browser-profile-import.test.ts)
- [frontend/src/main/browser-profile-import.ts](frontend/src/main/browser-profile-import.ts)
- [frontend/src/main/browser-profile-ipc.test.ts](frontend/src/main/browser-profile-ipc.test.ts)
- [frontend/src/main/browser-profile-ipc.ts](frontend/src/main/browser-profile-ipc.ts)
- [frontend/src/main/browser-view-host.test.ts](frontend/src/main/browser-view-host.test.ts)
- [frontend/src/main/browser-view-host.ts](frontend/src/main/browser-view-host.ts)
- [frontend/src/preload.ts](frontend/src/preload.ts)
- [frontend/src/renderer/components/BrowserPanel.test.tsx](frontend/src/renderer/components/BrowserPanel.test.tsx)
- [frontend/src/renderer/components/BrowserPanel.tsx](frontend/src/renderer/components/BrowserPanel.tsx)
- [frontend/src/renderer/components/settings/BrowserImportDialog.test.tsx](frontend/src/renderer/components/settings/BrowserImportDialog.test.tsx)
- [frontend/src/renderer/components/settings/BrowserImportDialog.tsx](frontend/src/renderer/components/settings/BrowserImportDialog.tsx)
- [frontend/src/renderer/hooks/useBrowserView.test.tsx](frontend/src/renderer/hooks/useBrowserView.test.tsx)
- [frontend/src/renderer/hooks/useBrowserView.ts](frontend/src/renderer/hooks/useBrowserView.ts)
- [frontend/src/renderer/lib/bridge.ts](frontend/src/renderer/lib/bridge.ts)
- [frontend/src/renderer/test/setup.ts](frontend/src/renderer/test/setup.ts)
- [frontend/src/shared/browser-annotations.test.ts](frontend/src/shared/browser-annotations.test.ts)
- [frontend/src/shared/browser-annotations.ts](frontend/src/shared/browser-annotations.ts)
- [frontend/src/shared/browser-profile-import.ts](frontend/src/shared/browser-profile-import.ts)

</details>



This page covers the embedded browser runtime and annotations subsystem within the Orchestrator desktop application. It details the implementation and data flow of the `BrowserViewHost` in Electron, integration with the agent browser runtime (based on the Chrome DevTools Protocol), the `BrowserPanel` UI in React, management of browser profiles and profile imports, and the annotation preload script that supports visual annotation features over web content.

---

## 1. Overview & Purpose

Orchestrator ships with an embedded browser that runs inside Electron to preview arbitrary web content linked to coding sessions and code workspaces. This browser layer is tightly integrated for agent interaction, task execution, and user annotation of pages.

Key components:

- **BrowserViewHost:** Main Electron process component managing native `BrowserView` instances and connecting them to agent runtimes and IPC channels.
- **Agent Browser Runtime / CDP Bridge:** Runtime link that manages the Chrome DevTools Protocol (CDP) connection facilitating agent control and observation of web pages.
- **BrowserPanel:** React UI component that renders the browser panel in the renderer process, exposing tabs, navigation, annotation UI, device emulation, devtools, and more.
- **Profiles & Import:** Management of browser profiles (contexts with separate cookies/storage) and user-driven import of existing browser profiles for reuse.
- **Annotation Preload:** A DOM-injected preload script that enables in-page annotation features, styling, capturing screenshot interactions, and a rich annotation UI.

---

## 2. Embedded Browser Runtime: BrowserViewHost

The `BrowserViewHost` serves as the central native host for the embedded browser in the Electron main process, orchestrating renderer communication, browser lifecycle, and annotation states.

### 2.1 Core Responsibilities

- Creating and managing `BrowserView` instances linked to sessions and workspaces.
- Synchronizing navigation state, tabs, find-in-page, and devtools states.
- Handling browser profile (partition/session) management and profile switching.
- Mediating annotation mode toggling and managing annotation session data.
- Connecting to the `AgentBrowserRuntime` (CDP bridge) which facilitates agent-driven page interactions.

### 2.2 Types & Validation

Important types maintained include:

- `BrowserNavState`: URL, navigation controls (back/forward), loading status.
- `BrowserTabsState`: Tabs in the current view, active tab, tab changes.
- `BrowserAnnotationSession`: Tracks annotations and drafts on a page.
- `BrowserRuntimeState`: Connection status to the browser runtime.
- `BrowserDevToolsState`: DevTools open/close state, placement.
- Helper functions verify annotation session and context validity: see `isValidAnnotationContext()` and `isValidAnnotationSession()`.

### 2.3 Interaction Flow

- The main process listens for IPC calls from the renderer for browser operations (navigate, tabs, find, devtools).
- It updates internal state and broadcasts changes back to the renderer.
- Annotation mode toggles enable inject/removal of annotation UI overlays.
- The `AgentBrowserRuntime` is linked and synchronized to provide agent control of page DOM and act execution. 

See code details in `frontend/src/main/browser-view-host.ts` [frontend/src/main/browser-view-host.ts:1-255]().

---

## 3. Agent Browser Runtime and CDP

`AgentBrowserRuntime` implements a bridge to the embedded Chromium instance via CDP. It allows agents embedded in Orchestrator to inspect and mutate the DOM, capture events, and perform scripted navigation and actions.

- Established and linked within `BrowserViewHost`.
- Supports active agent command phases and browser lifecycle integration.
- Emits activity signals to the UI for status display and debugging.

See `frontend/src/main/agent-browser-runtime.ts` (not shown in excerpts) for detailed runtime logic.

---

## 4. BrowserPanel – React UI Component

The `BrowserPanel` is the main React UI component that provides the embedded browser user interface within the renderer process.

### 4.1 Features

- Tab management: open, close, reorder tabs with drag-and-drop restricted to the tab strip.
- Navigation controls: back, forward, reload, stop.
- Device frame emulation for responsive testing – multiple presets corresponding to common phones/tablets with width/height.
- Annotation integration: UI state for annotation mode, status, and submitting annotations.
- DevTools toggle with position placement.
- Preview URL syncing from session states and daemon-originated preview revisions.

### 4.2 Key Hooks and Models

- Uses `useBrowserView` hook to subscribe to browser runtime state and events.
- Manages annotation queue state.
- Uses features from `@dnd-kit` for drag and drop tab reordering.
- Restricts tab drag and drop movement to horizontal X-axis within tab strip bounds (`restrictBrowserTopTabDragToTabStrip`).
- Sanitizes URLs and titles to redact sensitive tokens and credentials before display.

### 4.3 Tab Reordering Example

Reorders tabs on drop target index changes, ensuring valid tab IDs and bounds.

```ts
// Example reorder function signature
function reorderBrowserTabs(
  ids: string[],
  draggedId: string,
  targetId: string
): string[] | null
```

### 4.4 Device Emulation Presets

```ts
// Example device presets excerpt
const DEVICE_PRESETS = [
  { id: "iphone-se", label: "iPhone SE", width: 375, height: 667, category: "phone" },
  { id: "ipad-mini", label: "iPad Mini", width: 768, height: 1024, category: "tablet" },
  // ... other devices
];
```

See full implementation in `frontend/src/renderer/components/BrowserPanel.tsx` [frontend/src/renderer/components/BrowserPanel.tsx:1-168]().

---

## 5. Profiles & Profile Import

Browser profiles isolate browsing data like cookies, local storage, and tabs. Orchestrator maintains profiles per session or user demand.

- Profiles are stored with unique session ids and partitions.
- The system allows importing existing browser profiles from local browser data, detected asynchronously.
- Profile switching triggers native view session partition changes and reloads.
- IPC handlers support Profile menu interactions and import dialogs in the UI.

See `frontend/src/main/browser-profile-store.ts`, `browser-profile-import.ts`, `browser-profile-ipc.ts` (not fully shown but referenced).

---

## 6. Annotation Preload Script

The `annotate-preload.ts` script is injected into all embedded web pages loaded within the browser views to enable user annotations.

### 6.1 Main Responsibilities

- Enable annotation mode UI overlays over DOM elements.
- Capture element hover and selection states.
- Allow capture and display of adjustment controls for properties like color, font, size, margin, padding, layout.
- Provide comment input and rich text markdown support for annotation comments.
- Manage annotation sessions, drafts, and saving annotations back to the host.

### 6.2 Annotation Adjustments

Supports a broad range of CSS property adjustments grouped by:

- Content (e.g. textContent)
- Appearance (color, fill, opacity, font-family/size/weight, border radius/color/width)
- Size (width, height)
- Spacing (padding and margin for all edges)
- Layout (flex flow, align items, justify content, gaps)

Example of adjustment metadata:

```ts
const ADJUSTMENTS: AdjustmentDefinition[] = [
  { property: "textContent", label: "Text content", short: "Text", group: "Content" },
  { property: "color", label: "Text color", short: "Color", group: "Appearance" },
  // others...
];
```

### 6.3 Animation & Compositor

Uses the `motion` library for animating expand/collapse of the annotation composer panel with custom easing curves to maintain visual stability.

See full file in `frontend/src/annotate-preload.ts` [frontend/src/annotate-preload.ts:1-123](), partial shown above.

---

## 7. Data Flow and IPC Integration

### 7.1 BrowserViewHost ↔ Renderer

- Renderer browser panel calls IPC methods exposed by `BrowserViewHost` to perform navigation, tab management, find operations, and annotation actions.
- `BrowserViewHost` listens for browser events and state changes, then sends updates via IPC events to renderer components.
- Renderer subscribes to updates in `useBrowserView` hook which listens to IPC events and exposes a reactive model.

### 7.2 Agent Browser Runtime Integration

- `AgentBrowserRuntime` is created and linked inside `BrowserViewHost`.
- It receives runtime state changes and emits agent activity which updates the renderer UI.
- Agent commands can perform CDP actions to manipulate page content, drive interactions, and collect annotations.

---

## 8. Diagrams

### 8.1 System Names to Code Entities: Embedded Browser Core

```mermaid
graph TD
  AOApp["Orchestrator Desktop App"]
  BrowserViewHost["BrowserViewHost (Electron Main)"]
  AgentRuntime["AgentBrowserRuntime (CDP Bridge)"]
  Renderer["Renderer React UI"]
  BrowserPanel["BrowserPanel Component"]
  Preload["Annotation Preload Script"]
  ProfileStore["BrowserProfileStore & Import"]
  IPC["IPC Messaging"]

  AOApp --> BrowserViewHost
  BrowserViewHost -->|manages| AgentRuntime
  BrowserViewHost -->|communicates via IPC| Renderer
  Renderer --> BrowserPanel
  Renderer -->|uses| ProfileStore
  Renderer -->|injects| Preload
  Preload -.->|runs in page| BrowserPanel
  IPC -- bi-dir --> BrowserViewHost
  IPC -- bi-dir --> Renderer
```

### 8.2 Data Flow for Browser Navigation and Annotations

```mermaid
sequenceDiagram
  participant Renderer
  participant BrowserViewHost
  participant AgentRuntime
  participant PreloadScript

  Renderer->>BrowserViewHost: navigate(url)
  BrowserViewHost->>AgentRuntime: CDP Page.navigate(url)
  AgentRuntime-->>BrowserViewHost: Page.navigate response
  BrowserViewHost-->>Renderer: navState update (URL, title, loading)
  Renderer->>BrowserViewHost: toggleAnnotationMode(enabled)
  BrowserViewHost-->>PreloadScript: inject/remove annotation UI overlay
  PreloadScript->>Renderer: UI events (hover/select/annotation data)
  Renderer->>BrowserViewHost: submitAnnotation(payload)
  BrowserViewHost->>AgentRuntime: store or emit annotation events
```

---

## 9. Summary

Orchestrator incorporates a sophisticated embedded browser system designed for seamless integration with agent runtimes and powerful user annotation tooling. The `BrowserViewHost` manages Electron native browser views and coordinates between the native runtime, agent CDP bridge, and renderer processes.

The renderer's `BrowserPanel` presents a rich browser UI including tabs, navigation, profiles, and device emulation. It also integrates annotation features powered by the preload script that overlays editable annotation UIs directly inside browser contents.

This synergy of native Electron browser hosting, agent runtime control, and advanced annotation UI distinguishes Orchestrator as a tool for interactive code workspace previews and collaborative coding agent workflows.

---

## References

Sources:

- `frontend/src/main/browser-view-host.ts:1-255`
- `frontend/src/renderer/components/BrowserPanel.tsx:1-168`
- `frontend/src/renderer/hooks/useBrowserView.ts:1-195`
- `frontend/src/annotate-preload.ts:1-123`
- `frontend/src/preload.ts:1-203`
- `frontend/src/main.ts:1-172`

---

# Page: Updates & Packaging

# Updates & Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-artifacts.yml](.github/workflows/build-artifacts.yml)
- [.github/workflows/mac-update-e2e.yml](.github/workflows/mac-update-e2e.yml)
- [backend/internal/cli/start.go](backend/internal/cli/start.go)
- [backend/internal/cli/start_test.go](backend/internal/cli/start_test.go)
- [frontend/docs/desktop-release.md](frontend/docs/desktop-release.md)
- [frontend/forge.config.test.ts](frontend/forge.config.test.ts)
- [frontend/forge.config.ts](frontend/forge.config.ts)
- [frontend/makers/macho-archs.test.ts](frontend/makers/macho-archs.test.ts)
- [frontend/makers/macho-archs.ts](frontend/makers/macho-archs.ts)
- [frontend/makers/maker-appimage.test.ts](frontend/makers/maker-appimage.test.ts)
- [frontend/makers/maker-appimage.ts](frontend/makers/maker-appimage.ts)
- [frontend/makers/maker-dmg.test.ts](frontend/makers/maker-dmg.test.ts)
- [frontend/makers/maker-dmg.ts](frontend/makers/maker-dmg.ts)
- [frontend/makers/maker-nsis.test.ts](frontend/makers/maker-nsis.test.ts)
- [frontend/makers/maker-nsis.ts](frontend/makers/maker-nsis.ts)
- [frontend/release-workflows.test.ts](frontend/release-workflows.test.ts)
- [frontend/scripts/build-tmux.mjs](frontend/scripts/build-tmux.mjs)
- [frontend/scripts/e2e-mac-update.mjs](frontend/scripts/e2e-mac-update.mjs)
- [frontend/scripts/e2e-mac-update.test.mjs](frontend/scripts/e2e-mac-update.test.mjs)
- [frontend/scripts/tmux-version.d.mts](frontend/scripts/tmux-version.d.mts)
- [frontend/scripts/tmux-version.mjs](frontend/scripts/tmux-version.mjs)
- [frontend/scripts/verify-mac-artifact.sh](frontend/scripts/verify-mac-artifact.sh)
- [frontend/scripts/verify-mac-artifact.test.mjs](frontend/scripts/verify-mac-artifact.test.mjs)
- [frontend/src/main/auto-updater.test.ts](frontend/src/main/auto-updater.test.ts)
- [frontend/src/main/auto-updater.ts](frontend/src/main/auto-updater.ts)
- [frontend/src/main/update-settings.ts](frontend/src/main/update-settings.ts)
- [frontend/src/renderer/components/DesktopReleaseNotes.test.ts](frontend/src/renderer/components/DesktopReleaseNotes.test.ts)
- [frontend/src/renderer/components/DesktopReleaseNotes.tsx](frontend/src/renderer/components/DesktopReleaseNotes.tsx)
- [frontend/src/renderer/components/GlobalSettingsForm.test.tsx](frontend/src/renderer/components/GlobalSettingsForm.test.tsx)
- [frontend/src/renderer/components/RestartToUpdateDialog.test.tsx](frontend/src/renderer/components/RestartToUpdateDialog.test.tsx)
- [frontend/src/renderer/components/RestartToUpdateDialog.tsx](frontend/src/renderer/components/RestartToUpdateDialog.tsx)
- [frontend/src/renderer/components/settings/UpdatesSection.test.tsx](frontend/src/renderer/components/settings/UpdatesSection.test.tsx)
- [frontend/src/renderer/components/settings/UpdatesSection.tsx](frontend/src/renderer/components/settings/UpdatesSection.tsx)
- [frontend/src/renderer/lib/build-channel.test.ts](frontend/src/renderer/lib/build-channel.test.ts)
- [frontend/src/renderer/lib/build-channel.ts](frontend/src/renderer/lib/build-channel.ts)
- [frontend/src/renderer/lib/desktop-release-notes.ts](frontend/src/renderer/lib/desktop-release-notes.ts)

</details>



This page describes the implementation details of the update system and packaging setup for the Agent Orchestrator desktop application. It covers the auto-updater integration, update settings UI, release notes rendering, Electron Forge configuration, platform-specific makers for installers, and the release workflows that build and publish the app.

---

## 1. Auto-Updater in the Electron Main Process

The desktop app uses the [`electron-updater`](https://www.electron.build/auto-update) package with significant customizations, especially on macOS for differential updates.

### 1.1 Updater Initialization and Policy

- The main updater instance `autoUpdater` is a conditional object:
  - On macOS with the `macDifferentialRollout` flag enabled, a custom subclass `MacDifferentialV2Updater` supports a new differential update protocol.
  - On other platforms or rollout-disabled macOS, the standard `electron-updater` autoUpdater is used.

- The updater disables differential downloads on macOS unless exactly eligible (nightly channel, developer mode, macDifferentialUpdates enabled).

- Update settings reflect whether developer mode for differential updates is enabled; the application controls this with settings persisted to a file.

- The updater logs and reacts to specific messages to track differential update attempts, fallbacks, and failures.

Relevant code is in `frontend/src/main/auto-updater.ts` lines 1-160.

### 1.2 Update Settings Persistence

- User preferences for updates live in a JSON file (`update-settings.json`) in the app state directory (`~/.ao`).

- The settings include:
  - `enabled`: whether auto-updates are enabled.
  - `channel`: stable ("latest") or nightly.
  - `nightlyAck`: whether user acknowledged nightly updates.
  - `feature`: optional PR number pin for testing.
  - `macDifferentialUpdates`: developer mode flag for mac differential updater.

- Access and writes to settings file are atomic and serialized to avoid races.

- The updater reconciles pins to feature builds: if a pinned PR is merged/closed/expired, the pin is cleared, and the channel falls back to home automatically.

The data structures and file I/O logic are implemented in `frontend/src/main/update-settings.ts` lines 1-170.

### 1.3 Update Lifecycle Functions

- Key exported functions from the auto-updater module include:
  - `startAutoUpdates(stateDir)`: begins background periodic checking.
  - `checkForUpdatesNow(stateDir, options)`: manual check with optional override settings.
  - `downloadUpdateNow()`: starts downloading the available update.
  - `installUpdate(version)`: triggers installation or requests confirmation if needed.
  - `returnToHome(stateDir)`: clears feature pin and resets channel.
  - `setUpdateSettings(stateDir, settings)`: applies preferences.
  - Event subscription via updater event emitter and wrapped IPC channels.

- The class `MacDifferentialV2Updater` (imported and used internally) extends electron-updater to implement the macOS diff update protocol.

- Updater state flows and events are reported and persisted, including requests origin, status updates, errors, and transfer metrics.

This logic is concentrated in `frontend/src/main/auto-updater.ts` (lines 40-2900 approx).

---

## 2. Update Settings UI: `UpdatesSection` React Component

- UI for update preferences is implemented in `frontend/src/renderer/components/settings/UpdatesSection.tsx`.

- It retrieves current settings via a query from the main process bridge (`aoBridge.updateSettings.get()`).

- Components:
  - Toggle to enable/disable auto-update.
  - Dropdown to select update channel (latest, nightly, feature pin).
  - Status display for current update state (idle, checking, available, downloading, downloaded, error).
  - Manual check button with timeout and error feedback.
  - Auto progressive download & install for pinned updates or user-approved states.

- Tracks request IDs to correlate manual check/dowloads with UI.

- Uses React Query for caching and mutation of settings.

- Emits telemetry for analytic tracking of channel changes and update events.

- Supports display and user pinning of feature PR builds for testing.

- UI reacts live to status changes from `useUpdateStatus` hook which listens on an IPC channel connected to the main process updater events.

---

## 3. Update Installation Confirmation Dialog

- Component `RestartToUpdateDialog` (`frontend/src/renderer/components/RestartToUpdateDialog.tsx`) presents a confirmation UI before restarting the app to install an update.

- It lists:
  - The version and release notes of the staged build.
  - A warning about any open sessions at risk of losing state on restart.
  - Buttons to confirm installation or retry the restart if a previous attempt fails.

- Uses `useUpdateStatus` and workspace session data to identify sessions at risk.

- Calls bridge methods `aoBridge.updates.install` and `aoBridge.updates.relaunch` to carry out the install and relaunch process.

- This introduces a safer, explicit user flow versus the previous immediate restart behavior.

---

## 4. Release Notes Rendering

- The release notes text from the update feed is sanitized and markdown-parsed by the `DesktopReleaseNotes` component (`frontend/src/renderer/components/DesktopReleaseNotes.tsx`).

- Uses `react-markdown` with custom renderers to style headings, code blocks, links, lists, and quotes consistently with the UI design.

- Links to GitHub PRs, commits, and compare URLs are preserved and linked only when they match the official repo pattern, removing user handles and arbitrary URLs for security and UI cleanliness.

---

## 5. Electron Forge Configuration and Makers

- The packaging config is housed in `frontend/forge.config.ts`.

- It defines:

  - Packager config options (asar packaging, app bundle ID, executable name, icon files, protocols).

  - Extra resources inside the app bundle such as the daemon, agent browser, update-helper (only macOS), tmux binaries (macOS/Linux), and icons.

  - Signing overrides on macOS for the bundled ACP runtime node binary, to avoid crashes by adding entitlements if it contains x86_64 slices.

  - Post package hooks and scripts to bake the update feed repo URL into `app-update.yml`, ensuring the update feed targets the correct GitHub repo.

- Makers included:

  - **MakerNSIS**: custom maker for Windows NSIS installer with codesign optionally enabled by environment variables.

  - **MakerDMG**: creates macOS DMG installer, supporting signing and notarization processes if configured. Verifies the signed artifact.

  - **MakerAppImage**: for Linux, creating AppImage installers.

---

## 6. Release Workflows

- GitHub workflow `.github/workflows/build-artifacts.yml` dispatches public, unsigned builds of the desktop app for all supported platforms (macOS arm64/intel, Windows x64, Linux x64).

- Operates with read-only repo permissions and without signing secrets, producing short-lived artifacts and SHA256 digests.

- The private conductor repository then consumes these await artifacts, verifies them, signs/macOS notarizes where appropriate, and publishes the final release.

- The workflow stamps the version string in package.json from input, builds installers with `npm run make` (which triggers Electron Forge), verifies channels baked in `app-update.yml`, and uploads installers alongside digests.

- Windows signing is enabled downstream in the conductor with environment variables; the public workflow produces unsigned binaries to maintain security boundaries.

- macOS build artifacts include DMG for initial installation and ZIPs for electron-updater.

For full release process details, see the "Desktop release architecture" document (`frontend/docs/desktop-release.md`).

---

## 7. CLI Support for Auto-Update Launch

- The `ao start` CLI command in `backend/internal/cli/start.go` supports fetching the latest released desktop app and launching it, matching the current release repo (default `Untrivial-ai/agent-orchestrator`).

- It resolves the app path either from the marker file (`~/.ao/app-state.json`), known installation locations (macOS /Applications), or scans for bundles.

- If missing, it downloads the latest release from GitHub, verifies the app bundle, registers protocol handlers on Linux, and launches the desktop app.

- This mechanism ensures the user always launches a usable up-to-date desktop GUI, handling initial install or upgrades automatically.

---

## Data Flow Summary & Key Entities Diagram

```mermaid
flowchart TD
  UI["Renderer Settings UI (UpdatesSection.tsx)"] -->|Queries/Mutations via IPC| Bridge["Electron Bridge (aoBridge.updateSettings)"]
  Bridge -->|Get/Set Update Settings, Request Update Actions| Main["Electron Main Process (auto-updater.ts)"]
  Main -->|Update Status Events| Bridge
  Bridge --> UI

  subgraph Packaging
    Forge["Forge Config (forge.config.ts)"] --> Makers["Platform Makers\n(DMG/NSIS/AppImage)"]
  end

  subgraph Release Workflow
    Build["GitHub Actions build-artifacts.yml"] --> Artifacts["Unsigned install artifacts + digests"]
  end

  UI -. User Action .-> Bridge
  Bridge -. IPC Call .-> Main
  Main -. Auto-update checks .-> GitHub["GitHub Releases (Update Feed)"]

  CLI["CLI start (start.go)"] -->|Resolve| LocalApp["Installed Desktop Bundle"]
  CLI -->|Fetch if missing| GitHub

  GitHub -->|Releases| CLI
  GitHub -->|Releases| Main

  style Main fill:#eee,stroke:#333,stroke-width:1px
  style Bridge fill:#f9f9f9,stroke:#333,stroke-width:1px
  style UI fill:#fff,stroke:#333,stroke-width:1px
  style Forge fill:#fefefe,stroke:#333,stroke-width:1px
  style Makers fill:#fff,stroke:#333,stroke-width:1px
  style Build fill:#fefefe,stroke:#333,stroke-width:1px
  style CLI fill:#fff,stroke:#333,stroke-width:1px
```

---

## Key Classes and Functions

| Name                              | Location                                | Role                                                                                      |
|----------------------------------|---------------------------------------|------------------------------------------------------------------------------------------|
| `MacDifferentialV2Updater`        | `frontend/src/main/mac-differential-v2-updater.ts` (imported in auto-updater.ts) | Subclass of electron-updater for macOS differential update protocol.                      |
| `applyUpdaterPolicy(settings)`    | `frontend/src/main/auto-updater.ts` lines 80-100+        | Applies mac updater differential download policy depending on user/dev mode.             |
| `readUpdateSettings(stateDir)`   | `frontend/src/main/update-settings.ts` lines 160-170     | Reads persisted update settings from disk.                                               |
| `writeUpdateSettings(stateDir)`  | `frontend/src/main/update-settings.ts` lines 165-170     | Writes update settings atomically to disk.                                               |
| `UpdatesSection` React component | `frontend/src/renderer/components/settings/UpdatesSection.tsx` | Update preferences UI with live update status and control buttons.                       |
| `RestartToUpdateDialog`           | `frontend/src/renderer/components/RestartToUpdateDialog.tsx` | User confirmation dialog for restarting app to install update.                           |
| `DesktopReleaseNotes`             | `frontend/src/renderer/components/DesktopReleaseNotes.tsx` | Render sanitized markdown release notes for updates.                                    |
| Electron Forge Config (`config`) | `frontend/forge.config.ts`             | Describes packaging options, platform makers, signing, and extra resources.              |
| `newStartCommand()` & `runStart()` | `backend/internal/cli/start.go`       | CLI command to resolve, fetch, and open desktop app bundle, used for automatic desktop launch. |

---

## Additional Notes

- The macOS differential update implementation is explicitly disabled in public releases until the private conductor and signing infrastructure are fully in place. It is gated by `macDifferentialRollout.enabled`.

- The update feed URL is baked into the app at build time from environment variables specifying the release repository—ensuring that clients check the correct GitHub repo for updates.

- The release build workflow and artifact verification prevent broken or mismatched releases from publishing.

- The CLI `ao start` is now the recommended way for users to launch the desktop app, replacing older daemon or direct app launching workflows.

---

# Sources

- `frontend/src/main/auto-updater.ts:1-160`  
- `frontend/src/main/update-settings.ts:1-170`  
- `frontend/src/renderer/components/settings/UpdatesSection.tsx:1-155`  
- `frontend/src/renderer/components/RestartToUpdateDialog.tsx:1-180`  
- `frontend/src/renderer/components/DesktopReleaseNotes.tsx:1-56`  
- `frontend/forge.config.ts:1-148`  
- `.github/workflows/build-artifacts.yml:1-159`  
- `frontend/docs/desktop-release.md:1-136`  
- `backend/internal/cli/start.go:1-194`

---

# Page: Renderer UI

# Renderer UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/e2e/resize-clamp.spec.ts](frontend/e2e/resize-clamp.spec.ts)
- [frontend/src/renderer/__tests__/integration/board-empty-states.test.tsx](frontend/src/renderer/__tests__/integration/board-empty-states.test.tsx)
- [frontend/src/renderer/components/SessionsBoard.test.tsx](frontend/src/renderer/components/SessionsBoard.test.tsx)
- [frontend/src/renderer/components/SessionsBoard.tsx](frontend/src/renderer/components/SessionsBoard.tsx)
- [frontend/src/renderer/components/ShellTopbar.test.tsx](frontend/src/renderer/components/ShellTopbar.test.tsx)
- [frontend/src/renderer/components/ShellTopbar.tsx](frontend/src/renderer/components/ShellTopbar.tsx)
- [frontend/src/renderer/components/Sidebar.test.tsx](frontend/src/renderer/components/Sidebar.test.tsx)
- [frontend/src/renderer/components/Sidebar.tsx](frontend/src/renderer/components/Sidebar.tsx)
- [frontend/src/renderer/components/TitlebarNav.linux.test.tsx](frontend/src/renderer/components/TitlebarNav.linux.test.tsx)
- [frontend/src/renderer/components/TitlebarNav.test.tsx](frontend/src/renderer/components/TitlebarNav.test.tsx)
- [frontend/src/renderer/components/TitlebarNav.tsx](frontend/src/renderer/components/TitlebarNav.tsx)
- [frontend/src/renderer/components/TopbarButton.tsx](frontend/src/renderer/components/TopbarButton.tsx)
- [frontend/src/renderer/components/settings/SettingsOptionMenu.tsx](frontend/src/renderer/components/settings/SettingsOptionMenu.tsx)
- [frontend/src/renderer/i18n/renderer-coverage.test.ts](frontend/src/renderer/i18n/renderer-coverage.test.ts)
- [frontend/src/renderer/routes/_shell.tsx](frontend/src/renderer/routes/_shell.tsx)
- [frontend/src/renderer/styles.css](frontend/src/renderer/styles.css)
- [frontend/src/renderer/test/shell-new-session-shortcut.test.tsx](frontend/src/renderer/test/shell-new-session-shortcut.test.tsx)
- [frontend/src/styles/tokens.css](frontend/src/styles/tokens.css)

</details>



The Renderer UI is the React-based graphical interface that constitutes the core user experience of the Orchestrator Inc desktop application. It powers the rich interactions users have with projects, sessions, terminals, and settings. This section provides a high-level overview of the main subsystems within the React renderer: the application shell, session and chat views, settings management, and the design system. Each area is supported by specialized UI components and robust data-fetching and state-management hooks.

The Renderer UI is hosted within Electron's renderer process and communicates with the backend daemon and other services via a typed API client and custom hooks. It is structured into distinct child pages, each focusing on a specific aspect of the UI, enabling modular documentation and clear separation of concerns.

---

## Application Shell & Navigation

At the foundation of the Renderer UI is the Application Shell, defined by the `_shell` route. The shell provides the persistent user interface elements that remain consistent across page transitions, such as:

- **Sidebar**: Manages project and session navigation with drag-and-drop session reordering and grouping, visual status indicators, and context menus.
- **ShellTopbar**: Displays global controls, session actions, notifications, and project-level commands, with platform-specific adaptations (e.g., macOS window-drag regions).
- **TitlebarNav**: On macOS and Linux, integrates window control buttons, sidebar toggle, and navigation arrows into a fixed region near the native window controls.
- **HomePage and Command Palette**: Provide central entry points for task creation and fast keyboard-driven navigation.

Styling is based on a design token system integrated with Tailwind CSS and custom CSS variables for colors, typography, spacing, and elevation. The theme is dynamically switchable between dark and light modes, with smooth transitions handled by view transition strategies.

The shell also integrates global components like daemon status banners, update dialogs, notifications, and the terminal session cache provider, ensuring a seamless user experience.

For more details, see [Application Shell & Navigation](#5.1).

Sources:  
- `frontend/src/renderer/routes/_shell.tsx:1-127`  
- `frontend/src/renderer/components/Sidebar.tsx:1-165`  
- `frontend/src/renderer/components/ShellTopbar.tsx:1-138`  
- `frontend/src/renderer/components/TitlebarNav.tsx:1-163`  
- `frontend/src/renderer/styles.css:1-163`  
- `frontend/src/styles/tokens.css:1-159`  

---

## Sessions Board & Task Creation

The Sessions Board provides a Kanban-style view of active and archived coding sessions within projects. It supports:

- Visual lanes for session statuses such as building, validating, reviewing, ready, and archived.
- Session cards with status chips, cost estimations, agent readiness status, and timeline insights.
- Board adapters to adapt raw data for UI display.
- Task creation flows including `TaskComposer`, `NewTaskDialog`, and `CreateProjectFlow`, facilitating project onboarding and session spawning.
- Session mutations for archiving, restarting, or terminating sessions, with real-time updates reflected on cards.

The board manages local and remote workspace sessions and respects platform conventions for input handling and drag interactions.

For more details, see [Sessions Board & Task Creation](#5.2).

Sources:  
- `frontend/src/renderer/components/SessionsBoard.tsx:1-148`  
- `frontend/src/renderer/components/SessionsBoard.test.tsx:1-180`  

---

## Session View & Chat Workspace

The Session View is the central workspace for interacting with individual coding sessions, particularly orchestrators and workers. Key UI areas:

- **SessionView Layout**: Organizes the main panels including the chat workspace, file explorers, terminals, and inspector tabs.
- **ChatWorkspace**: Contains the chat timeline, message composer, markdown rendering, and interaction controls.
- **Data Flow**: Uses `useConversation` hooks to stream and update chat data dynamically.
- **Turn Settings**: Manage agent turn configurations, model selections, and conversation parameters.

The chat subsystem handles message rendering with rich markdown and syntax highlighting, supporting a conversational interface tailored for AI-driven coding agents.

For more details, see [Session View & Chat Workspace](#5.3).

Sources:  
- (Not directly shown here; detailed coverage in child page 5.3)  

---

## Session Inspector, Files & Diffs

The Inspector pane offers a multi-tabbed detailed view to analyze and navigate session contents:

- Summary, Reviews, Browser, and Files tabs.
- File explorer and tabs for opened files.
- Diffs and review panes for code changes and annotations.
- Support for cloud-based workspace variants, integrating with remote sessions and shared projects.

This UI aids developers in managing code reviews, file browsing, and patch inspection alongside their chat-driven sessions.

For more details, see [Session Inspector, Files & Diffs](#5.4).

Sources:  
- (Not directly shown here; detailed coverage in child page 5.4)  

---

## Terminal UI

Terminals are embedded in the renderer with features including:

- `XtermTerminal` and `TerminalPane` components for interactive shell sessions.
- Terminal pane caching for efficient reuse.
- Attachments to PTY sessions via `useTerminalSession`.
- Customizable themes and keyboard shortcuts.
- Support for resizing and multiple terminal tabs for concurrent shell workflows.

The terminal UI bridges the terminal emulation layer with the agent orchestrator, enabling direct code execution and OS shell interactions.

For more details, see [Terminal UI](#5.5).

Sources:  
- (Not directly shown here; detailed coverage in child page 5.5)  

---

## Settings & Project Configuration

Settings management is provided through modals and forms, supporting:

- Global and project-scoped configurables.
- Harness and agent settings dialogs.
- Model selection combos, editor handoff options.
- Mobile companion app connection flows.
- Integration with persisted settings stores and user preferences.

This area ensures deep customization and environment tuning from within the UI.

For more details, see [Settings & Project Configuration](#5.6).

Sources:  
- (Not directly shown here; detailed coverage in child page 5.6)  

---

## Data Layer: API Client, Queries & Events

The Renderer UI's data layer is based on autogenerated API clients from OpenAPI schemas:

- Typed API clients for backend interaction.
- React Query hooks for managing caching, mutations, and subscriptions.
- Event transport using server-sent events (SSE) for daemon status updates and notifications.
- Workspace and session types with typing comprehensions.

This infrastructure enables real-time, efficient communication between the renderer and the backend daemon while maintaining type safety.

For more details, see [Data Layer: API Client, Queries & Events](#5.7).

Sources:  
- (Not directly shown here; detailed coverage in child page 5.7)  

---

## Internationalization

The UI uses i18n to support multilanguage rendering and testing:

- JSON resource files for all UI strings.
- Key naming conventions aligned to components and routes.
- Coverage tests to ensure full localization.
- Documentation and patterns for adding new languages.

This system ensures the renderer can adapt to different locales and user preferences.

For more details, see [Internationalization](#5.8).

Sources:  
- (Not directly shown here; detailed coverage in child page 5.8)  

---

## Renderer UI Relational Diagram

This diagram maps the key React components and hooks to their user-facing subsystem names.

```mermaid
flowchart TB
	subgraph Renderer_UI
		Shell["_shell Route\nApplication Shell"]
		Sidebar[Sidebar Component\nProject & Session Navigation]
		ShellTopbar[ShellTopbar Component\nGlobal Controls & Session Actions]
		TitlebarNav[TitlebarNav Component\nWindow Controls & Sidebar Toggle]
		SessionsBoard[Kanban SessionsBoard\nSessions & Task View]
		SessionView[SessionView & ChatWorkspace\nSession Interaction & Chat]
		SessionInspector[SessionInspector Tabs\nFiles & Diffs]
		TerminalPane[TerminalPane & XtermTerminal\nShell Terminal UI]
		SettingsDialog[SettingsDialog & Forms\nUser & Project Configuration]
		APIHooks[useWorkspaceQuery, useConversation,\nuseSessionUsageSummaries, etc.]
		DesignTokens[Design Tokens & Tailwind CSS\nStyles & Theming]

		Shell --> Sidebar
		Shell --> ShellTopbar
		Shell --> TitlebarNav
		Shell --> SessionsBoard
		Shell --> SessionView
		Shell --> SessionInspector
		Shell --> TerminalPane
		Shell --> SettingsDialog
		Sidebar --> APIHooks
		SessionsBoard --> APIHooks
		SessionView --> APIHooks
		SettingsDialog --> APIHooks
		TerminalPane --> APIHooks
	end
	subgraph Design_System
		DesignTokens
	end
```

---

## Bridging Natural Language Concepts to Code Entities

**1. Application Shell Mapping**

```mermaid
flowchart LR
	"Natural Language:Application Shell" -->|Routed at| "_shell Route"["frontend/src/renderer/routes/_shell.tsx"]
	"_shell Route" --> "Sidebar Component"["frontend/src/renderer/components/Sidebar.tsx"]
	"_shell Route" --> "ShellTopbar Component"["frontend/src/renderer/components/ShellTopbar.tsx"]
	"_shell Route" --> "TitlebarNav Component"["frontend/src/renderer/components/TitlebarNav.tsx"]
	"_shell Route" --> "SettingsDialog Component"["frontend/src/renderer/components/SettingsDialog.tsx"]
	"Sidebar Component" --> "Sidebar Hooks & UI"["useWorkspaceQuery(), useUiStore()"]
```

**2. Sessions Board & Task Creation**

```mermaid
flowchart LR
	"Sessions Board" --> "SessionsBoard Component"["frontend/src/renderer/components/SessionsBoard.tsx"]
	"SessionsBoard Component" --> "Kanban Board Adapters"["SessionsBoardAdapters.tsx"]
	"Sessions Board" --> "Task Creation Dialogs"["NewTaskDialog.tsx", "CreateProjectFlow.tsx"]
	"SessionsBoard Component" --> "Session Management Hooks"["useSessionUsageSummaries()", "useTerminateSession()"]
```

---

This parent page offers a concise architectural snapshot of the Renderer UI space. Each child page delves into implementation specifics, API contracts, UI components, and interaction details.

For detailed implementation, component code, and testing strategies, browse the respective child pages listed at the top of this section.

---

*End of Renderer UI Section.*

---

# Page: Application Shell & Navigation

# 5.1 Application Shell & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/e2e/resize-clamp.spec.ts](frontend/e2e/resize-clamp.spec.ts)
- [frontend/e2e/titlebar-alignment.spec.ts](frontend/e2e/titlebar-alignment.spec.ts)
- [frontend/src/renderer/__tests__/_shell-index-home.test.tsx](frontend/src/renderer/__tests__/_shell-index-home.test.tsx)
- [frontend/src/renderer/__tests__/integration/board-empty-states.test.tsx](frontend/src/renderer/__tests__/integration/board-empty-states.test.tsx)
- [frontend/src/renderer/components/CenterPanelShell.test.tsx](frontend/src/renderer/components/CenterPanelShell.test.tsx)
- [frontend/src/renderer/components/CenterPanelShell.tsx](frontend/src/renderer/components/CenterPanelShell.tsx)
- [frontend/src/renderer/components/CommandPalette.test.tsx](frontend/src/renderer/components/CommandPalette.test.tsx)
- [frontend/src/renderer/components/CommandPalette.tsx](frontend/src/renderer/components/CommandPalette.tsx)
- [frontend/src/renderer/components/HomePage.tsx](frontend/src/renderer/components/HomePage.tsx)
- [frontend/src/renderer/components/SessionsBoard.test.tsx](frontend/src/renderer/components/SessionsBoard.test.tsx)
- [frontend/src/renderer/components/SessionsBoard.tsx](frontend/src/renderer/components/SessionsBoard.tsx)
- [frontend/src/renderer/components/ShellTopbar.test.tsx](frontend/src/renderer/components/ShellTopbar.test.tsx)
- [frontend/src/renderer/components/ShellTopbar.tsx](frontend/src/renderer/components/ShellTopbar.tsx)
- [frontend/src/renderer/components/Sidebar.test.tsx](frontend/src/renderer/components/Sidebar.test.tsx)
- [frontend/src/renderer/components/Sidebar.tsx](frontend/src/renderer/components/Sidebar.tsx)
- [frontend/src/renderer/components/TitlebarNav.linux.test.tsx](frontend/src/renderer/components/TitlebarNav.linux.test.tsx)
- [frontend/src/renderer/components/TitlebarNav.test.tsx](frontend/src/renderer/components/TitlebarNav.test.tsx)
- [frontend/src/renderer/components/TitlebarNav.tsx](frontend/src/renderer/components/TitlebarNav.tsx)
- [frontend/src/renderer/components/TopbarButton.tsx](frontend/src/renderer/components/TopbarButton.tsx)
- [frontend/src/renderer/components/settings/SettingsOptionMenu.tsx](frontend/src/renderer/components/settings/SettingsOptionMenu.tsx)
- [frontend/src/renderer/components/ui/command.tsx](frontend/src/renderer/components/ui/command.tsx)
- [frontend/src/renderer/hooks/useSidebarChromeGeometry.test.tsx](frontend/src/renderer/hooks/useSidebarChromeGeometry.test.tsx)
- [frontend/src/renderer/hooks/useSidebarChromeGeometry.ts](frontend/src/renderer/hooks/useSidebarChromeGeometry.ts)
- [frontend/src/renderer/i18n/renderer-coverage.test.ts](frontend/src/renderer/i18n/renderer-coverage.test.ts)
- [frontend/src/renderer/lib/command-palette-icons.ts](frontend/src/renderer/lib/command-palette-icons.ts)
- [frontend/src/renderer/lib/command-palette.test.ts](frontend/src/renderer/lib/command-palette.test.ts)
- [frontend/src/renderer/lib/command-palette.ts](frontend/src/renderer/lib/command-palette.ts)
- [frontend/src/renderer/lib/platform.test.ts](frontend/src/renderer/lib/platform.test.ts)
- [frontend/src/renderer/lib/platform.ts](frontend/src/renderer/lib/platform.ts)
- [frontend/src/renderer/lib/session-reviews.test.ts](frontend/src/renderer/lib/session-reviews.test.ts)
- [frontend/src/renderer/lib/session-reviews.ts](frontend/src/renderer/lib/session-reviews.ts)
- [frontend/src/renderer/routes/_shell.tsx](frontend/src/renderer/routes/_shell.tsx)
- [frontend/src/renderer/styles.css](frontend/src/renderer/styles.css)
- [frontend/src/renderer/test/shell-new-session-shortcut.test.tsx](frontend/src/renderer/test/shell-new-session-shortcut.test.tsx)
- [frontend/src/styles/tokens.css](frontend/src/styles/tokens.css)

</details>



This page documents the application shell and primary navigation components of the Agent Orchestrator's Electron/React UI renderer, focusing on the `_shell` route layout, the Sidebar, ShellTopbar, TitlebarNav, HomePage, the command palette, and design tokens for consistent styling across the app. It explains the implementation details, key components, data flow, and styling conventions that realize the core app container and navigation experience.

---

## Purpose and Scope

The application shell presents the primary UI structure and navigation chrome that persists throughout the main usage of the desktop app. It manages project and session context selection, navigates among views like session boards, session inspectors, and settings, and provides universal features such as the command palette and notification center.

Key goals include:

- Providing a persistent Sidebar for project and session management with drag-and-drop reordering and rich status indicators.
- Showing a Topbar (ShellTopbar) with contextual controls for navigation, session actions, and notifications.
- Integrating a TitlebarNav for macOS and Linux that controls sidebar toggle and window traffic-light placements.
- Supporting a HomePage landing layout for new or empty states.
- Employing a unified design token system for styling consistency and theming.
- Coordinating data fetching and UI state through React Query and router contexts.
- Supporting command palette as a universal launcher.

---

## 1. The `_shell` Route Layout

The `_shell` route is the top-level renderer route wrapping the entire main UI shell. It acts as the container for Sidebar, ShellTopbar, TitlebarNav, content outlets, modals, and global UI components.

### Key Responsibilities:

- **Workspace query data**: Preloads workspace/project lists for Sidebar and other UI.
- **Status banners and loaders**: Shows daemon startup status or failure banners.
- **Shell UI state**: Manages visibility of Sidebar and ShellTopbar according to platform heuristics and user preferences.
- **Global dialogs**: Includes Settings, Keyboard shortcuts, New task dialogs, telemetry consent, orchestrator replacement dialogs, etc.
- **Providers**: Supplies SidebarProvider for drag-and-drop context, ShellProvider for shell context, and TerminalCacheProvider for terminal session management.
- **Window and tray runtime**: Manages system tray and notifications components.
- **Command Palette**: Mounted globally to enable invocation anywhere in shell.

#### Implementation Highlights:

- Uses `createFileRoute` from `@tanstack/react-router` to define the `/shell` route.
- The component `ShellLayout` composes Sidebar, ShellTopbar, TitlebarNav, and router `Outlet` for nested routes.
- Uses hooks like `useWorkspaceQuery` to fetch workspaces and sessions, providing data for Sidebar and children.
- Adjusts visibility and layout based on platform (macOS, Windows, Linux), fullscreen state, and sidebar open/close state.

```tsx
export const Route = createFileRoute("/_shell")({
  loader: async ({ context }) => {
    await refreshDaemonStatus().catch(() => undefined);
    if (!usesPreviewWorkspaceData && !hasTrustedApiBaseUrl()) return;
    return context.queryClient.fetchQuery({ ...workspaceQueryOptions, staleTime: 0 });
  },
  component: ShellLayout,
});
```

(Simplified excerpt of loader and routing setup) [frontend/src/renderer/routes/_shell.tsx:1-127]()

---

### ShellLayout component structure:

- **Sidebar**: Collapsible sidebar hosting projects, sessions, remote hosts, and controls.
- **ShellTopbar**: Top application bar with project/session navigation, actions, and notifications.
- **TitlebarNav**: Platform-specific trailing bar with sidebar toggle and history arrows.
- **Outlet**: Nested routed UI content.
- **Global UI**: Notifications, toasts, dialogs, and shell providers.

This compositional structure supports a flexible, platform-adaptive layout that centers content inside a resizable panel when the sidebar is expanded or hidden.

Sources: [frontend/src/renderer/routes/_shell.tsx:71-127](https://github.com/OrchestratorInc/agent-orchestrator/blob/main/frontend/src/renderer/routes/_shell.tsx#L71-L127)

---

## 2. Sidebar Component

The `Sidebar` is the left navigation rail, presenting projects and active sessions along with controls and status indicators. The sidebar implements:

- Workspace and session display grouped by projects
- Support for drag-and-drop reordering using `@dnd-kit`
- Dynamic buttons for creating new projects or sessions
- Status dots and session health icons
- Remote workspace section with special UX
- Pin/unpin sessions actions
- Filtering via command palette
- Resizable width with minimum and default constants
- Platform-specific tweaks to drag behavior

### Data Flow and State

- Obtains workspace summaries including sessions from React Query cache via `useWorkspaceQuery`.
- Handles user interaction for selecting, opening, pinning, and archiving sessions.
- Calls `spawnOrchestrator` or `resumeOrchestrator` helpers to start background orchestrators on-demand.
- Uses UI store hooks (Zustand) for sidebar visibility toggling, width resizing, and update status.

### Drag-and-Drop

- Employs DndContext and SortableContext from `@dnd-kit/core` and `@dnd-kit/sortable` for drag management.
- Provides row-level drag handles with `useSortable` hook.
- Applies modifiers for axis-restricted drag movement.
- Synchronizes drag end events with session ordering state updates.

### Visual Styling

- Uses a combination of Tailwind CSS classes and custom CSS variables for color, spacing, and font.
- Adopts neutral graphite tones for background with accent colors conveying active state.
- Row highlights and status indicators emphasize selected and active sessions.
- Transition animations use `motion/react` for smooth appearance and resizing.

```tsx
export function Sidebar() {
  // Query workspace data
  const workspaces = useWorkspaceQuery().data ?? [];

  // React to drag events to reorder sessions
  function handleDragEnd(event: DragEndEvent) {
    // Update session order logic here
  }

  return (
    <SidebarRoot>
      <DndContext onDragEnd={handleDragEnd}>
        <SortableContext items={sessions} strategy={verticalListSortingStrategy}>
          {sessions.map((session) => (
            <SidebarSessionRow key={session.id} session={session} />
          ))}
        </SortableContext>
      </DndContext>
    </SidebarRoot>
  );
}
```

(Excerpt showing drag-and-drop context and session rows) [frontend/src/renderer/components/Sidebar.tsx:1-165]()

---

## 3. ShellTopbar Component

The `ShellTopbar` is the persistent top navigation bar usually located inside the center panel above main content. It adapts based on platform (shown or hidden on macOS), current route, and active session context.

### Features:

- Displays project or session breadcrumbs with titles and status pills.
- Houses session action buttons: kill, archive, restart orchestrator.
- Shows notification center bell or task progress.
- Supports embedded mode variants for smaller spaces.
- Applies smooth horizontal padding animations during sidebar open/close and fullscreen.
- Hooks into project orchestrator state to surface errors or provisioning statuses.
- Integrates `TopbarButton` components for consistent action styling.
- Uses React Motion for spring animation and reduced-motion preferences.

### Data and Logic:

- Reads current project, session, and orchestrator data through `useWorkspaceScope`.
- Dependent on React Router params to show session-specific controls.
- Listens to UI store for sidebar open state and inspector panel presence.
- Provides a callback interface to handle session termination and UI updates.

```tsx
export function ShellTopbar({ embedded = false, sessionAction }: { embedded?: boolean; sessionAction?: ReactNode }) {
  const workspaceScope = useWorkspaceScope();
  const session = workspaceScope?.session;
  const isSessionRoute = Boolean(session);

  // Calculate left padding based on sidebar state and fullscreen
  const paddingLeft = useMotionValue(calculatePadding());

  // Animate padding changes smoothly
  useEffect(() => {
    const controls = animate(paddingLeft, calculatePadding());
    return controls.stop;
  }, [paddingLeft]);

  return (
    <header style={{ paddingLeft }}>
      {/* Breadcrumb, session info, buttons, notifications */}
      {/* E.g. Project title, status pill, kill button */}
    </header>
  );
}
```

(Excerpt showing padding and session awareness in topbar) [frontend/src/renderer/components/ShellTopbar.tsx:81-138]()

---

## 4. TitlebarNav Component

On macOS and Linux, the application window uses custom frameless window controls. The `TitlebarNav` provides the sidebar toggle button and history navigation arrows positioned alongside native window traffic lights.

### Key Details:

- Fixed-position container with platform-specific class allocations.
- Shows "expand/collapse sidebar" toggle button with icon (`PanelLeft`).
- Shows browser history back and forward arrows when sidebar is collapsed.
- Displays brand/logo text when sidebar is fully expanded.
- Adjusts maximal brand width dynamically based on sidebar resizing using `ResizeObserver`.
- Implements custom hook `useCanGoForward()` to correctly track router forward history availability despite quirks in `@tanstack/react-router`.

```tsx
export function TitlebarNav({ historyLocked = false, isFullScreen = false }) {
  const isSidebarOpen = useUiStore(sidebarIsVisible);
  const toggleSidebar = useUiStore((state) => state.toggleSidebar);
  const canGoBack = useCanGoBack();
  const canGoForward = useCanGoForward();

  return (
    <div className="fixed titlebar-nav">
      <TitlebarButton onClick={toggleSidebar} label={isSidebarOpen ? "Collapse Sidebar" : "Expand Sidebar"}>
        <PanelLeft />
      </TitlebarButton>
      {/* Conditionally render brand or history arrows */}
    </div>
  );
}
```

(Partial example illustrating sidebar toggle and brand display) [frontend/src/renderer/components/TitlebarNav.tsx:29-163]()

---

## 5. HomePage Component

The `HomePage` provides a landing screen for users when no project or session is open, or for initial onboarding.

### Characteristics:

- Displays recent projects sorted by last activity timestamp.
- Shows action cards to create or clone projects, including standalone and cloud options.
- Integrates badges and warnings (e.g., folder missing alerts).
- Uses centered, constrained layout with clean spacing and accessible buttons.
- Shares design with Sidebar for consistent row highlighting using `NavRowHighlight`.
- Uses internationalization via `react-i18next`.
- Incorporates gating hooks like `useCloudGate` and `useSystemRequirementsGate` to surface notices or enable/disable actions.

```tsx
export function HomePage() {
  const navigate = useNavigate();
  const projects = useWorkspaceQuery().data ?? [];

  // Sort projects by recent activity
  const sortedProjects = sortProjectsByActivity(projects);

  return (
    <main className="home-page">
      <h1>Get started</h1>
      <section>
        {sortedProjects.map((project) => (
          <ProjectRow key={project.id} project={project} onClick={() => navigateToProject(project.id)} />
        ))}
      </section>
      <section>
        <HomeActionCard icon={<FolderPlus />} label="Create New Project" onClick={openCreateProjectDialog} />
      </section>
    </main>
  );
}
```

(Excerpt illustrating project list and action cards) [frontend/src/renderer/components/HomePage.tsx:20-153]()

---

## 6. Command Palette

The app includes a global `CommandPalette` component accessible from anywhere inside the shell that provides fuzzy navigation for commands, projects, sessions, and UI actions.

- Mounted at the `_shell` route level for universal availability.
- Uses global keyboard shortcut listeners for open/close.
- Executes command handlers defined throughout the renderer.
- Integrates with workspace, session, and UI stores for context-aware suggestions.
- Styles are styled with the app design token system for consistency.

(Specifics on command palette code and hooks were referenced but not fully included; see [frontend/src/renderer/components/CommandPalette.tsx]() for full details.)

---

## 7. Design Tokens and Styling

The app uses a centralized design token CSS file `tokens.css` imported by the main stylesheet `styles.css` which drives all colors, typography, elevation, border radii, and spacing.

### Important aspects:

- Dark-first theme with light mode override using CSS custom properties and data attributes
- Semantic color roles: background, foreground, muted, accent, destructive, terminal colors, sidebar colors
- Typography scales aligned to Tailwind utility classes: multiple text sizes including micro and caption
- Radius tokens matching Tailwind rounded utilities for panels, badges, and controls
- Breakpoints for responsive layout (e.g., layout-narrow <= 680px)
- Elevation tokens tie to box shadows consistent with Figma design
- Theme transitions and view transition hacks to suppress flicker on theme switch
- Overrides for platform-specific font families and monospace fonts including Geist and JetBrains Mono
- UI elements like Sidebar and ShellTopbar use these tokens for consistent appearance
- CSS imports also bring in Tailwind utilities and animation libraries

```css
:root {
  --color-bg-primary: oklch(0.210 0.002 250);
  --color-text-primary: oklch(0.970 0.002 250);
  --radius-md: 0.625rem;
  --font-family-base: "Geist Variable", "Geist", ui-sans-serif, system-ui, sans-serif;
  /* ... other tokens ... */
}
```

(Summary excerpt from tokens.css showing dark mode scheme and semantic naming) [frontend/src/styles/tokens.css:1-159]()

---

## 8. System Platforms and Styling Variants

Several components customize behavior and styles based on detected platform using `isMacPlatform()`, `isLinuxPlatform()`, and `isWindowsPlatform()` helpers.

- Sidebar drag behavior is conditioned: macOS uses `WebkitAppRegion` drag/no-drag CSS to avoid Chromium drag capture conflicts.
- ShellTopbar padding and positioning adjust for macOS traffic light and window frames.
- TitlebarNav limited to macOS and Linux platforms only.
- Board and sidebar show different notification center ownership depending on Linux vs macOS.
- Some react-motion spring durations and reductions honor user's reduce motion preference.
  
These conditional variants ensure native look and feel in Electron frameless window scenarios.

---

## Mermaid Diagrams

### System Overview: Application Shell Components

```mermaid
graph TD
  subgraph ShellRoute["_shell route"]
    A[Sidebar]
    B[ShellTopbar]
    C[TitlebarNav]
    D[Outlet (rendered page)]
    E[CommandPalette]
    F[Global dialogs & notifications]
  end
  A --> D
  B --> D
  C --> A
  E --> A
  E --> B
  E --> D
  F --> D
```

This diagram illustrates the main shell layout composition at the `_shell` route level, showing Sidebar, ShellTopbar, TitlebarNav, command palette, and dialogs all contributing to the rendered UI.

Sources: [frontend/src/renderer/routes/_shell.tsx:71-127](), [frontend/src/renderer/components/Sidebar.tsx:1-165](), [frontend/src/renderer/components/ShellTopbar.tsx:81-138](), [frontend/src/renderer/components/TitlebarNav.tsx:29-163]()

---

### Natural Language Concepts to Code Entities: Navigation UI Mapping

```mermaid
flowchart TD
  NL_Shell["Application Shell"]
  NL_Sidebar["Sidebar Navigation"]
  NL_Topbar["Shell Topbar"]
  NL_Titlebar["Titlebar Navigation (macOS/Linux)"]
  NL_Homepage["Home Landing Page"]
  NL_CommandPalette["Command Palette"]

  CE_ShellRoute["_shell route layout\n(ShellLayout component)"]
  CE_Sidebar["Sidebar.tsx\n(DndContext, Workspace Sessions)"]
  CE_ShellTopbar["ShellTopbar.tsx\n(Project and Session Controls)"]
  CE_TitlebarNav["TitlebarNav.tsx\n(Sidebar toggle, History arrows)"]
  CE_HomePage["HomePage.tsx\n(Recent projects, action cards)"]
  CE_CommandPalette["CommandPalette.tsx\n(Global launcher)"]

  NL_Shell --> CE_ShellRoute
  NL_Sidebar --> CE_Sidebar
  NL_Topbar --> CE_ShellTopbar
  NL_Titlebar --> CE_TitlebarNav
  NL_Homepage --> CE_HomePage
  NL_CommandPalette --> CE_CommandPalette
```

This diagram bridges common UI concepts to their corresponding React components and modules in the codebase.

Sources: [frontend/src/renderer/routes/_shell.tsx:1-127](), [frontend/src/renderer/components/Sidebar.tsx:1-165](), [frontend/src/renderer/components/ShellTopbar.tsx:81-138](), [frontend/src/renderer/components/TitlebarNav.tsx:29-163](), [frontend/src/renderer/components/HomePage.tsx:20-153](), [frontend/src/renderer/components/CommandPalette.tsx]()

---

# Summary

The application shell and navigation system in the Agent Orchestrator renderer establish a solid, consistent base UI framework for project and session management with fluid, platform-adaptive components. These include:

- `_shell` route that bootstraps workspace data and renders persistent chrome around nested views.
- `Sidebar` delivering project/session list management, with mouse, keyboard, and drag-drop interactivity.
- `ShellTopbar` providing context-sensitive controls and status indicators aligned with the current navigation state.
- `TitlebarNav` enhancing macOS and Linux platform integration with traffic light placements and sidebar toggles.
- `HomePage` for onboarding and project discovery.
- Global command palette supporting quick navigation and UI actions.
- Design tokens in CSS ensure consistent visual theming with respect to dark/light mode and platform conventions.

This layered architecture follows best practices in React router, React Query fetching, state management (Zustand), and modular componentization.

---

### Sources

- [frontend/src/renderer/routes/_shell.tsx:1-127]()
- [frontend/src/renderer/components/Sidebar.tsx:1-165]()
- [frontend/src/renderer/components/ShellTopbar.tsx:81-138]()
- [frontend/src/renderer/components/TitlebarNav.tsx:29-163]()
- [frontend/src/renderer/components/HomePage.tsx:20-153]()
- [frontend/src/renderer/styles.css:1-163]()
- [frontend/src/styles/tokens.css:1-159]()

---

# Page: Sessions Board & Task Creation

# Sessions Board & Task Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/e2e/cross-platform-focus.spec.ts](frontend/e2e/cross-platform-focus.spec.ts)
- [frontend/e2e/new-task-focus.spec.ts](frontend/e2e/new-task-focus.spec.ts)
- [frontend/src/renderer/components/CreateProjectFlow.test.tsx](frontend/src/renderer/components/CreateProjectFlow.test.tsx)
- [frontend/src/renderer/components/CreateProjectFlow.tsx](frontend/src/renderer/components/CreateProjectFlow.tsx)
- [frontend/src/renderer/components/NewTaskDialog.test.tsx](frontend/src/renderer/components/NewTaskDialog.test.tsx)
- [frontend/src/renderer/components/NewTaskDialog.tsx](frontend/src/renderer/components/NewTaskDialog.tsx)
- [frontend/src/renderer/components/OrchestratorChildrenSection.tsx](frontend/src/renderer/components/OrchestratorChildrenSection.tsx)
- [frontend/src/renderer/components/SessionsBoardAdapters.tsx](frontend/src/renderer/components/SessionsBoardAdapters.tsx)
- [frontend/src/renderer/components/TaskComposer.test.tsx](frontend/src/renderer/components/TaskComposer.test.tsx)
- [frontend/src/renderer/components/TaskComposer.tsx](frontend/src/renderer/components/TaskComposer.tsx)
- [frontend/src/renderer/hooks/useRestoreSession.ts](frontend/src/renderer/hooks/useRestoreSession.ts)
- [frontend/src/renderer/hooks/useSwitchAgent.ts](frontend/src/renderer/hooks/useSwitchAgent.ts)
- [frontend/src/renderer/hooks/useTerminateSession.ts](frontend/src/renderer/hooks/useTerminateSession.ts)
- [packages/product-ui/src/SessionsBoardView.test.tsx](packages/product-ui/src/SessionsBoardView.test.tsx)
- [packages/product-ui/src/SessionsBoardView.tsx](packages/product-ui/src/SessionsBoardView.tsx)
- [packages/product-ui/src/TaskComposerView.test.tsx](packages/product-ui/src/TaskComposerView.test.tsx)
- [packages/product-ui/src/TaskComposerView.tsx](packages/product-ui/src/TaskComposerView.tsx)
- [packages/product-ui/src/icons.tsx](packages/product-ui/src/icons.tsx)

</details>



This page documents the implementation details of the Sessions Board with Kanban-style UI, board adapters, task creation components including `TaskComposer`, `NewTaskDialog`, and the `CreateProjectFlow`, along with session mutations related to task session management in the renderer React UI.

---

## 1. Overview

The Sessions Board and Task Creation features provide the user with a visual Kanban interface displaying coding agent sessions sorted into columns by session lifecycle state, and offer intuitive, rich components for creating new tasks within projects. This functionality bridges user interaction expressed in natural language and GUI actions to underlying session mutations and API calls managing orchestrated coding agent workloads.

Key code entities implementing these features reside predominantly in the frontend renderer under `frontend/src/renderer/components/` and the shared UI library `@aoagents/product-ui`. These components rely heavily on React Query for data fetching/manipulation, React hooks for state management, and Radix UI + motion for dialogs and animation.

---

## 2. Sessions Board: Kanban and Board Adapters

### 2.1 SessionsBoardGridView

The main Kanban board UI is presented by the generic component `SessionsBoardGridView` from `@aoagents/product-ui/src/SessionsBoardView.tsx`. This component accepts a list of sessions (`BoardSessionPresentation` type) and divides them into columns representing `KanbanColumn`s, such as "building", "ready", "validating", "in review", etc.

```tsx
export function SessionsBoardGridView<TSession extends BoardSessionPresentation>({
    columns,
    labels,
    renderSessionCard,
    sessions,
}: SessionsBoardGridViewProps<TSession>) {
    const byColumn = new Map<KanbanColumn, TSession[]>();
    for (const session of sessions) {
        const column = toKanbanColumn(session.kanbanColumn, session.status);
        const sessionsForColumn = byColumn.get(column);
        if (sessionsForColumn) sessionsForColumn.push(session);
        else byColumn.set(column, [session]);
    }
    // ...
}
```

- The board shows horizontal scroll with 4-column grid.
- Each `BoardColumnView` renders sorted sessions for efficiency and functionality like highlighting sessions needing attention.
- Sessions are visually sorted by attention requirement and update time.

### 2.2 BoardSession presentations and Adapter

The data shape `BoardSessionPresentation` models daemon-derived session state in a rich manner reflecting workflow semantics and statuses while decoupling specific UI translations/presentations.

In `SessionsBoardAdapters.tsx`, adapter functions transform backend `WorkspaceSession` domain objects into this frontend presentation view using `toBoardSessionPresentation(session, t)` by combining:

- Session agent switch visual cues.
- Status readiness and provisioning state rendering.
- Titles, branches, issue IDs, and update timestamps.

```tsx
export function toBoardSessionPresentation(session: WorkspaceSession, t?: TFunction): BoardSessionPresentation {
    // Derives UI presentation state from Session domain object
}
```

The session cards themselves are rendered through adapters like `BoardSessionCardAdapter` and `ArchivedSessionCardAdapter` which supply props and handlers correlating to management actions like termination or restoration.

```tsx
export function BoardSessionCardAdapter({ session, usage, onOpen, onTerminate, ... }) {
    return (
        <DesktopSessionCard 
          session={session} usage={usage} onOpen={onOpen} onTerminate={onTerminate} 
        />
    );
}
```

---

## 3. Task Creation Components

### 3.1 TaskComposer

`TaskComposer` (defined in `TaskComposer.tsx`) is a React component that provides a rich form experience to compose a new task prompt for an agent session. It integrates:

- Agent selection (validated readiness).
- Model and mode selection, effort levels, and attachments.
- Task prompt input with placeholder cycling.
- Intelligent fallback and error handling.
- Support for cloud-sandbox project tasks or local daemon projects.

Key state and logic highlights:

- Tracks fields: `agent`, `model`, `effort`, `mode`, and attached files.
- Checks agent readiness by querying through stores and APIs.
- Supports aborting task preparation with `cancelTaskPreparation()`.
- Creates sessions by POSTing `/api/v1/orchestrators/delegate` or via cloud control plane.
- Falls back gracefully on agent readiness errors or session mode mismatches by prompting UI updates or switching fallback mode.
- Keeps preferences and dirtiness states for UX continuity.

Event handlers manage:

- Prompt submission (`onSubmit`), invoking the API and reacting to success/failure.
- Agent/model/effort changes with side effects caching readiness state.

```tsx
export function TaskComposer({ projectId, hostId, onCreated, ... }) {
    // Manages UI states, side-effect api calls
    // Calls apiClient or cloudClient to create the session task
}
```

### 3.2 TaskComposerView

This presentational component (`TaskComposerView.tsx` in `@aoagents/product-ui`) handles UI layout of the task composer — text area input, controls for agent/model/effort, file attachment UI, and submission buttons with animated transitions.

It accepts multiple render props for custom controls, allowing flexibility for integration in dialogs or embedded within flows.

### 3.3 NewTaskDialog

`NewTaskDialog.tsx` is a modal dialog wrapper around the `TaskComposer` for explicit creation of tasks in a controlled UI context.

- Fetches local and remote workspace/project data.
- Allows switching projects from a dropdown that includes special standalone scratchpad.
- Displays project avatar icons inferred from repository URLs.
- Synchronizes project selection with outer props and triggers `onProjectChange`.
- Integrates freshly fetched project details and avatars on open.
- Ensures the dialog title highlights the project name, while the composer is the main interaction surface.

```tsx
export function NewTaskDialog({ open, projectId, hostId, onProjectChange, onCreated, onOpenChange }) {
    // Loads projects and workspace queries
    // Wraps TaskComposer inside Radix Dialog UI components
}
```

### 3.4 CreateProjectFlow

`CreateProjectFlow.tsx` manages the user flow for creating new projects, including:

- Selecting project mode (clone, local, cloud).
- Managing git repository import/preparation steps.
- Agent selection for the new project.
- Handling clone destination, validation, and progress stages.
- Using Radix dialogs and animated transition states for an onboarding-friendly UX.

It integrates with various hooks for cloud sandbox providers, gitHub integrations, and prepared clone states.

---

## 4. Session Mutations and Lifecycle Changes

Session mutations relevant to session lifecycle management on the board include termination and restoration flows using react-query mutations, such as:

- `useTerminateSession` (in `frontend/src/renderer/hooks/useTerminateSession.ts`):
  - Issues kill requests for local or cloud sessions.
  - Manages optimistic UI updates to remove or mark sessions terminated instantly.
  - Rolls back on error and refreshes caches on success.
  - Uses `react-query` for reliable state synchronization.

---

## 5. Data Flow Summary

Below is a high-level data and control flow focusing on Task Creation interacting with Session Board components:

```mermaid
flowchart TD
    A[User clicks "+ New Task"] --> B[Open NewTaskDialog]
    B --> C[Fetch projects (local & remote)]
    C -->|projects data| B
    B --> D[Render TaskComposer with projectId & hostId]
    D --> E[User inputs task prompt, selects agent/model/effort]
    E --> F[TaskComposer validates agent readiness]
    F -->|agent ready| G[Invoke API: POST /orchestrators/delegate]
    G -->|success| H[Create new session]
    H --> I[Update SessionsBoard queries]
    I --> J[SessionsBoardGridView updates with new session card]

    F -->|agent not ready| K[Show error and fallback options]

    subgraph UI Components
        B
        D
        J
    end

    subgraph Backend API
        G
    end
```

### Terminology Mapping from Natural Language Terms to Code Entities

```mermaid
graph LR
    NL["Natural Language Concepts"] --- UI["UI Components (React)"]
    UI --- API["Backend API & Session Management"]
    
    NL -->|Kanban Sessions Board| SessionsBoardGridView["SessionsBoardGridView (product-ui)"]
    NL -->|Task creation form| TaskComposer["TaskComposer (TaskComposer.tsx)"]
    NL -->|Modal dialog for task| NewTaskDialog["NewTaskDialog (NewTaskDialog.tsx)"]
    NL -->|New Project flow UI| CreateProjectFlow["CreateProjectFlow (CreateProjectFlow.tsx)"]
    NL -->|Session termination| useTerminateSession["useTerminateSession hook"]

    UI -->|Fetch projects, sessions| useWorkspaceQuery["useWorkspaceQuery hook"]
    UI -->|Call task create| apiClient["apiClient POST /orchestrators/delegate"]
    UI -->|Render session cards| BoardSessionCardAdapter["BoardSessionCardAdapter (SessionsBoardAdapters.tsx)"]
```

---

## 6. Important Classes and Functions

| Entity | File & Lines | Role / Description |
| --- | --- | --- |
| `TaskComposer` | `frontend/src/renderer/components/TaskComposer.tsx:121-926` | Core controlled React component to create task prompt with agent/model/effort selection and attachment support. Coordinates API calls for task session creation with fallbacks. |
| `TaskComposerView` | `packages/product-ui/src/TaskComposerView.tsx:214-452` | Presentational component rendering text prompt, controls, attachment UI, submission buttons with animation and ARIA labeling. |
| `NewTaskDialog` | `frontend/src/renderer/components/NewTaskDialog.tsx:65-193` | Modal dialog wrapper presenting a fully featured TaskComposer with project selector and avatar integration. Loads workspace/project info react-query based. |
| `CreateProjectFlow` | `frontend/src/renderer/components/CreateProjectFlow.tsx:1-2742 (partial)` | Manages complex multi-step project creation including repo cloning, agent selection, import validation, cloud/local distinction. Implements onboarding-friendly UI. |
| `SessionsBoardGridView` | `packages/product-ui/src/SessionsBoardView.tsx:135-171` | Generic React component rendering Kanban session grid columns with scroll and proper sorting. |
| `toBoardSessionPresentation` | `frontend/src/renderer/components/SessionsBoardAdapters.tsx:44-84` | Converts backend session objects to UI presentation rich data including status, agent switch transitions, termination flags. |
| `useTerminateSession` | `frontend/src/renderer/hooks/useTerminateSession.ts:104-155` | Hook/mutation to terminate sessions, managing optimistic cache updates and rolling back failures, unified for local and cloud sessions. |

---

## 7. Session Mutations and Telemetry

Session mutations such as starting and terminating sessions are carefully orchestrated:

- `TaskComposer` after successful session creation triggers `onCreated(sessionId)` callback.
- Termination calls to `useTerminateSession` internally mutate react-query cache, optimistically removing the session from UI before backend confirms.
- Events like `ao.renderer.session_kill_requested` and `ao.renderer.session_kill_succeeded` are captured for telemetry.
- Optimistic cache updates are carefully coordinated with query keys like `workspaceQueryKeyForHost` and `cloudSessionsQueryKey` to maintain coherent UI state.

---

## 8. Summary

This feature set integrates lower-level data APIs with rich React UI components and state management to enable a cohesive session-oriented task management experience. The Kanban Sessions Board (`SessionsBoardGridView`) presents a visual overview, while `TaskComposer` and its companions allow the creation of new sessions/tasks within local or cloud projects. Session lifecycle events are propagated with optimistic mutations for responsive UI feedback and integrated telemetry for auditing and insights.

---

# Sources

- `frontend/src/renderer/components/TaskComposer.tsx:1-172`  
- `frontend/src/renderer/components/CreateProjectFlow.tsx:1-142`  
- `frontend/src/renderer/components/NewTaskDialog.tsx:1-142`  
- `packages/product-ui/src/SessionsBoardView.tsx:1-212`  
- `packages/product-ui/src/TaskComposerView.tsx:1-243`  
- `frontend/src/renderer/components/SessionsBoardAdapters.tsx:1-204`  
- `frontend/src/renderer/hooks/useTerminateSession.ts:1-155`  
- `frontend/src/renderer/components/NewTaskDialog.test.tsx:1-183` (for context)  
- `frontend/src/renderer/components/TaskComposer.test.tsx:1-187` (for behavior context)

---

# Diagrams

### Sessions Board & Task Creation - Code Entity Relationship

```mermaid
graph LR
    TaskCreate["TaskComposer (TaskComposer.tsx)"]
    NewTaskDlg["NewTaskDialog (NewTaskDialog.tsx)"]
    CreateProjectFlow["CreateProjectFlow (CreateProjectFlow.tsx)"]
    SessionsBoard["SessionsBoardGridView (SessionsBoardView.tsx)"]
    SessionsAdapter["toBoardSessionPresentation & adapters (SessionsBoardAdapters.tsx)"]
    TerminateHook["useTerminateSession (useTerminateSession.ts)"]
    API["Backend API (apiClient)"]

    User[Natural Language User Action/Intent]

    User --> TaskCreate
    User --> NewTaskDlg
    User --> CreateProjectFlow
    
    TaskCreate --> API
    CreateProjectFlow --> API
    NewTaskDlg --> TaskCreate
    
    API --> SessionsAdapter
    SessionsAdapter --> SessionsBoard
    User --> SessionsBoard
    SessionsBoard --> TerminateHook
    TerminateHook --> API
```

### High-Level Data Flow from User to Backend in Task Creation and Board Update

```mermaid
flowchart TD
    UserClick["User clicks 'New Task'"]
    ModalOpen["NewTaskDialog opens"]
    LoadProjects["Fetch projects (local & cloud)"]
    ShowComposer["Show TaskComposer with selected project"]
    EnterPrompt["User enters prompt and selects agent/model/effort"]
    CheckReadiness["Check agent readiness"]
    IfReady{"Agent ready?"}
    ApiCreateTask["Call POST /orchestrators/delegate or cloud createSession API"]
    Success["Create new session"]
    UpdateCache["Update sessions cache (react-query)"]
    BoardUpdate["SessionsBoardGridView re-renders with new session"]
    ShowError["Show fallback UI error"]
    
    UserClick --> ModalOpen --> LoadProjects --> ShowComposer --> EnterPrompt --> CheckReadiness
    CheckReadiness --> IfReady
    IfReady -- Yes --> ApiCreateTask --> Success --> UpdateCache --> BoardUpdate
    IfReady -- No --> ShowError
```

---

This concludes the detailed technical documentation for the "5.2 Sessions Board & Task Creation" feature.

---

# Page: Session View & Chat Workspace

# Session View & Chat Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/httpd/controllers/conversations.go](backend/internal/httpd/controllers/conversations.go)
- [backend/internal/httpd/controllers/conversations_test.go](backend/internal/httpd/controllers/conversations_test.go)
- [docs/performance/chat-responsiveness/README.md](docs/performance/chat-responsiveness/README.md)
- [docs/screenshots/issue-5280/README.md](docs/screenshots/issue-5280/README.md)
- [docs/screenshots/issue-5280/desktop-before.png](docs/screenshots/issue-5280/desktop-before.png)
- [docs/screenshots/issue-5280/desktop-catalog.png](docs/screenshots/issue-5280/desktop-catalog.png)
- [docs/screenshots/issue-5280/desktop-filtered.png](docs/screenshots/issue-5280/desktop-filtered.png)
- [docs/screenshots/issue-5280/desktop-search.gif](docs/screenshots/issue-5280/desktop-search.gif)
- [docs/screenshots/issue-5280/desktop-search.mp4](docs/screenshots/issue-5280/desktop-search.mp4)
- [frontend/e2e/chat-composer-text-selection.spec.ts](frontend/e2e/chat-composer-text-selection.spec.ts)
- [frontend/src/renderer/components/CenterPane.test.tsx](frontend/src/renderer/components/CenterPane.test.tsx)
- [frontend/src/renderer/components/CenterPane.tsx](frontend/src/renderer/components/CenterPane.tsx)
- [frontend/src/renderer/components/SessionView.test.tsx](frontend/src/renderer/components/SessionView.test.tsx)
- [frontend/src/renderer/components/SessionView.tsx](frontend/src/renderer/components/SessionView.tsx)
- [frontend/src/renderer/components/chat/ActivityRun.tsx](frontend/src/renderer/components/chat/ActivityRun.tsx)
- [frontend/src/renderer/components/chat/ChatCompaction.test.tsx](frontend/src/renderer/components/chat/ChatCompaction.test.tsx)
- [frontend/src/renderer/components/chat/ChatComposer.test.tsx](frontend/src/renderer/components/chat/ChatComposer.test.tsx)
- [frontend/src/renderer/components/chat/ChatComposer.tsx](frontend/src/renderer/components/chat/ChatComposer.tsx)
- [frontend/src/renderer/components/chat/ChatMarkdown.test.tsx](frontend/src/renderer/components/chat/ChatMarkdown.test.tsx)
- [frontend/src/renderer/components/chat/ChatMarkdown.tsx](frontend/src/renderer/components/chat/ChatMarkdown.tsx)
- [frontend/src/renderer/components/chat/ChatProviderSignal.test.tsx](frontend/src/renderer/components/chat/ChatProviderSignal.test.tsx)
- [frontend/src/renderer/components/chat/ChatSteer.test.tsx](frontend/src/renderer/components/chat/ChatSteer.test.tsx)
- [frontend/src/renderer/components/chat/ChatTimelineItems.test.tsx](frontend/src/renderer/components/chat/ChatTimelineItems.test.tsx)
- [frontend/src/renderer/components/chat/ChatTimelineItems.tsx](frontend/src/renderer/components/chat/ChatTimelineItems.tsx)
- [frontend/src/renderer/components/chat/ChatWorkspace.test.tsx](frontend/src/renderer/components/chat/ChatWorkspace.test.tsx)
- [frontend/src/renderer/components/chat/ChatWorkspace.tsx](frontend/src/renderer/components/chat/ChatWorkspace.tsx)
- [frontend/src/renderer/components/chat/ComposerEditor.tsx](frontend/src/renderer/components/chat/ComposerEditor.tsx)
- [frontend/src/renderer/components/chat/ModelMenuChoices.tsx](frontend/src/renderer/components/chat/ModelMenuChoices.tsx)
- [frontend/src/renderer/components/chat/QueuedMessageDock.tsx](frontend/src/renderer/components/chat/QueuedMessageDock.tsx)
- [frontend/src/renderer/components/chat/SessionChatSurface.test.tsx](frontend/src/renderer/components/chat/SessionChatSurface.test.tsx)
- [frontend/src/renderer/components/chat/SessionChatSurface.tsx](frontend/src/renderer/components/chat/SessionChatSurface.tsx)
- [frontend/src/renderer/components/chat/TurnChangedFiles.test.tsx](frontend/src/renderer/components/chat/TurnChangedFiles.test.tsx)
- [frontend/src/renderer/components/chat/TurnSettingsBar.test.tsx](frontend/src/renderer/components/chat/TurnSettingsBar.test.tsx)
- [frontend/src/renderer/components/chat/TurnSettingsBar.tsx](frontend/src/renderer/components/chat/TurnSettingsBar.tsx)
- [frontend/src/renderer/components/chat/activity-command.ts](frontend/src/renderer/components/chat/activity-command.ts)
- [frontend/src/renderer/components/ui/option-menu.tsx](frontend/src/renderer/components/ui/option-menu.tsx)
- [frontend/src/renderer/hooks/useConversation.test.tsx](frontend/src/renderer/hooks/useConversation.test.tsx)
- [frontend/src/renderer/hooks/useConversation.ts](frontend/src/renderer/hooks/useConversation.ts)
- [frontend/src/renderer/lib/rehype-stream-fade.test.ts](frontend/src/renderer/lib/rehype-stream-fade.test.ts)
- [frontend/src/renderer/lib/rehype-stream-fade.ts](frontend/src/renderer/lib/rehype-stream-fade.ts)
- [frontend/src/renderer/lib/workspace-file-path.test.ts](frontend/src/renderer/lib/workspace-file-path.test.ts)
- [frontend/src/renderer/lib/workspace-file-path.ts](frontend/src/renderer/lib/workspace-file-path.ts)
- [frontend/src/renderer/stores/ui-store.ts](frontend/src/renderer/stores/ui-store.ts)
- [frontend/src/renderer/types/conversation.ts](frontend/src/renderer/types/conversation.ts)

</details>



This page provides an in-depth technical overview of the **Session View** and **Chat Workspace** components in the Orchestrator.inc desktop app. It covers the layout and composition of the `SessionView`, the architecture of the `ChatWorkspace` including its main subcomponents (`ChatComposer`, `ChatTimeline`), the React hook `useConversation` that manages data flow, markdown rendering via `ChatMarkdown`, and the per-turn turn settings configuration UI.

---

## 1. Overview and Purpose

The Session View is the main UI container presenting an active session's interaction surface, including chat-based sessions and various inspector panes. Within chat-mode sessions, the `ChatWorkspace` component renders the conversation, input composer, timeline of turns, and related controls.

The implementation ensures the UI stays thin and performant by relying heavily on durable snapshots from the backend daemon. The frontend components focus on reactive rendering with minimal local inference about conversation state, instead using holistic conversation snapshots.

Key hooks like `useConversation` provide data and command wiring that synchronizes with the backend conversation store, enabling features like streaming updates, turn queueing, message editing, and user approvals. The chat content is rendered with markdown support tailored for agent prose, enhanced with safe links and mermaid diagram rendering.

Turn-level settings such as model selection, reasoning effort, and approval mode are presented inline in the composer via a dedicated UI bar. This respects that these settings are attached per turn on providers’ backends and do not cause agent restarts when changed.

---

## 2. SessionView: Layout and Composition

The `SessionView` component is the main container coordinating the session UI.

- It imports and composes multiple functional components including:
  - `SessionChatSurface` for chat-mode sessions,
  - `SessionInspectorRail` on the side,
  - `SessionFileExplorer` and file tabs,
  - `TerminalSwitchAgentButton` and terminal components,
  - `NotificationCenter` for in-session notifications.
  
- It handles complex layout details and interaction signals such as tab ordering, auxiliary panes, handoff dialogs, and agent switching.

- It uses hooks like `useAgentSwitchRouteVisibility` and `useSessionInterfaceTransitionStatus` to manage UI visibility and transitions.

- The component observes the daemon session state, its readiness, connection to shell terminals, and workspace files to emerge the full experience.

- The state includes center-file open requests and inspector sizing transitions.

The architecture ensures that various session modalities (chat, terminal, review) are rendered consistently but separated logically within the composite UI.

**Mermaid diagram: SessionView Relationships**

```mermaid
graph TB
  SessionView["SessionView"]
  ChatSurface["SessionChatSurface"]
  Inspector["SessionInspectorRail"]
  FileExplorer["SessionFileExplorer"]
  Terminals["TerminalSwitchAgentButton & Terminals"]
  Notifications["NotificationCenter"]

  SessionView --> ChatSurface
  SessionView --> Inspector
  SessionView --> FileExplorer
  SessionView --> Terminals
  SessionView --> Notifications
```

Sources: `frontend/src/renderer/components/SessionView.tsx:1-139`()

---

## 3. ChatWorkspace: Core Chat Interaction Surface

### 3.1 Overview

`ChatWorkspace` is the principal visual area inside a chat session, showing a durable snapshot of the conversation state served by the backend daemon.

- It receives a complete `ConversationSnapshot` that includes ordered items representing messages, activities, approvals, etc.

- No local sorting or state inference is done; all conversation sequencing and turn state management are done backend-side, ensuring consistency and correctness.

- It handles multiple conversation states including empty, streaming, awaiting approval, live turn in progress, or stopped turn.

### 3.2 Component Responsibilities

- Renders streamed chat history using virtualized scroll for performance.

- Contains the message timeline, a live update surface that efficiently re-renders streaming message updates.

- Manages "turns" (conversation units corresponding to agent or user actions).

- Supports display and interaction modes for approvals, commands, and steerings.

- Integrates with the `ChatComposer` for user input.

- Facilitates attachments, inline edits, and queued messages.

- Is test-covered with snapshot-driven fixtures (`chatFixture`, `chatFixtureEmpty`, etc.).

Sources: `frontend/src/renderer/components/chat/ChatWorkspace.tsx:1-179`()

---

## 4. ChatComposer: Input and Composition

The `ChatComposer` is the user’s text input and control surface:

- Supports typed sending of messages (no "Enter to nudge" semantics).

- Accepts inline commands (`/`), file attachments, and skill triggers (`@`).

- Handles message queueing while agent turns execute (one-turn concurrency).

- Provides UI controls for model, effort, and approval per turn (configured via `TurnSettingsBar` inside).

- Integrates deeply with the `chat-drafts` system for message staging, delivery, and recovery.

- Enforces attachment limits and handles native image embedding and upload.

- Uses a lexical editor for rich typing behavior, ensuring local typing does not cause expensive re-renders.

Sources: `frontend/src/renderer/components/chat/ChatComposer.tsx:1-198`()

---

## 5. useConversation Hook: Data Flow and State Management

`useConversation` is a key React hook that manages the conversation's interaction with the backend:

- Subscribes to the backend daemon’s conversation snapshot for a session.

- Provides the current snapshot and derived state (controller busy, running turn presence, queued turn count).

- Supplies callbacks and state setters for chat commands, draft messages, and turn settings.

- Supports streaming updates and restart logic, ensuring smooth UX during agent response flows.

- Coordinates updating and acknowledging inline message edits, queued message sending, and approval workflows.

- Helps synchronize Conversation UI components (`ChatWorkspace`, `SessionChatSurface`) and commands with backend events.

Sources: `frontend/src/renderer/hooks/useConversation.ts` (not fully shown but referenced)  
`frontend/src/renderer/components/chat/SessionChatSurface.tsx:25-31`()

---

## 6. Markdown Rendering with ChatMarkdown

Agent messages are authored in markdown. The `ChatMarkdown` component implements a restricted, safe markdown renderer with these principles:

- Renders GitHub-flavored markdown (tables, strikethrough, task lists) via `remark-gfm`.

- Escapes raw HTML for security; no `rehype-raw` to avoid injection.

- Special support for mermaid fenced codeblocks that are rendered as SVG diagrams via `MermaidBlock`.

- Streaming prose handling: partial content renders as preformatted and gains styling as it settles.

- Context-aware link handling with safe link opening logic, workspace file paths linking, and session link recognition.

- Inline elements such as code spans, emphasis, and strong formatting rendered as expected.

This approach allows rich agent output including structural plans, tables, and diagrams while maintaining security and fidelity with backend markdown.

Sources: `frontend/src/renderer/components/chat/ChatMarkdown.tsx:1-171`()

---

## 7. Turn Settings Bar: Per-turn Configuration

Turn settings are configured in the `TurnSettingsBar` component:

- Provides UI for model selection, reasoning effort levels, and approval mode for the *next* turn.

- These settings do not restart the agent; the running turn inherits its own chosen values.

- The available catalog of models and settings is derived from the active provider — AO does not hardcode models or their metadata.

- Approval modes express access permissions semantics (e.g., "auto-approve" vs "ask for approval").

- Effort levels adjust agent reasoning intensity.

- Supports configuration options advertised by ACP agents (in-session runtime turn configuration).

- The settings bar also exposes hooks for remembering permission modes and handles error and disabled states.

- The bar is tightly coupled with conversaton-level hooks and the provider catalog, ensuring up-to-date options.

Sources: `frontend/src/renderer/components/chat/TurnSettingsBar.tsx:1-174`()

---

## 8. Component Interaction and Data Flow Diagram

This diagram shows the flow of data and control among the key components and hooks in the Session View’s chat workspace context:

```mermaid
flowchart LR
  subgraph SessionView_Scope ["SessionView Scope"]
    SV[SessionView Component]
    SCS[SessionChatSurface]
    SR[SessionInspectorRail]
  end
  subgraph ChatWorkspace_Scope ["ChatWorkspace Scope"]
    CW[ChatWorkspace]
    CT[ChatTimeline (Virtualized)]
    CC[ChatComposer]
    TS[TurnSettingsBar]
    CM[ChatMarkdown]
  end
  subgraph ConversationData ["Conversation Data & Commands"]
    UC[useConversation Hook]
    BDS[Backend Daemon Snapshot]
    CMDS[Chat Commands]
  end

  SV --> SCS
  SCS --> CW
  CW --> CT
  CW --> CC
  CC --> TS
  CT --> CM

  BDS -. Provides durable snapshot .-> UC
  UC -. Supplies snapshot & commands .-> SCS
  UC -. Supplies snapshot & commands .-> CW
  UC -. Supplies snapshot state .-> CC
  UC -. Sends commands .-> CMDS
  CMDS -. Delivers to daemon .-> BDS

  CC -. User input flows .-> UC
  TS -. Turn settings update .-> UC
```

**Explanation:**

- `SessionView` mounts `SessionChatSurface` in chat sessions.

- `SessionChatSurface` owns `ChatWorkspace`.

- `ChatWorkspace` composes the message timeline (`ChatTimeline`), message input (`ChatComposer`), and per-turn config (`TurnSettingsBar`).

- `useConversation` provides the current conversation snapshot and command handling hooks, sourcing data from the backend daemon.

- Commands (e.g., sending messages, turn edits) are routed through conversation command APIs back to the daemon.

- The `ChatMarkdown` component is used within chat timeline message entries to render agent output safely and richly.

Sources:  
- `frontend/src/renderer/components/SessionView.tsx:1-139`  
- `frontend/src/renderer/components/chat/SessionChatSurface.tsx:1-177`  
- `frontend/src/renderer/components/chat/ChatWorkspace.tsx:1-179`  
- `frontend/src/renderer/components/chat/ChatComposer.tsx:1-198`  
- `frontend/src/renderer/hooks/useConversation.ts` (inferred usage)  
- `frontend/src/renderer/components/chat/ChatMarkdown.tsx:1-171`  
- `frontend/src/renderer/components/chat/TurnSettingsBar.tsx:1-174`  

---

## 9. Detailed Breakdown: ChatWorkspace & useConversation (Data Flow)

### 9.1 Conversation Snapshot and UI Model

The backend daemon pushes durable `ConversationSnapshot` objects representing the entire ordered state of the chat session. Key snapshot parts:

- `items`: Ordered conversation items (messages, activities, approvals).
- `turns`: Details of each conversational turn, including state (running, completed, stopped).
- `controller`: Status of the chat agent controller (e.g., `ready`, busy).
- `queuedTurnIds`: IDs of turns queued for dispatch.

The frontend components consume this snapshot verbatim:

- `ChatWorkspace` renders these items without modifying order.
- Turn state (running, stopped) comes directly from daemon signals.
- Inline edits and message streaming states are represented explicitly in the snapshot.

### 9.2 Hook `useConversation`

This hook manages:

- Subscription to the conversation snapshot via React Query or internal streams.
- State for draft composition, attachments, and inline edit delivery.
- Command dispatchers to the backend (send message, cancel turn, apply approval).
- Memoized computed flags (`controllerBusy`, `hasRunningTurn`, `queuedTurnCount`).
- Config options for models, effort, and approval modes per turn.

### 9.3 Integration with ChatWorkspace

- The `ChatWorkspace` receives `useConversation`'s data and renders accordingly.
- It renders the message timeline with streaming text support.
- It renders the `ChatComposer` with per-turn settings UI.
- It manages scroll and virtualizer state to handle large chat histories efficiently.
- It interacts with workflows for approvals and ongoing turn management.

Sources:  
- `frontend/src/renderer/components/chat/ChatWorkspace.tsx:1-179`  
- `frontend/src/renderer/components/chat/SessionChatSurface.tsx:25-133`  
- `frontend/src/renderer/hooks/useConversation.ts` (referenced in `SessionChatSurface`)  

---

## 10. Markdown Rendering Specifics (ChatMarkdown)

The markdown component for agent prose, `ChatMarkdown`, follows these design principles:

- **Security**: Sanitizes all raw HTML input (no raw HTML parsing).
- **Fidelity**: Renders exactly the markdown text persisted by the daemon (no re-ordering or mutation).
- **Support**:
  - Uses `remark-gfm` for GitHub flavored markdown (tables, task lists).
  - Supports `mermaid` code blocks rendered as SVG diagrams via `MermaidBlock`.
  - Streaming transitions use `rehype-stream-fade` to animate appearing text.
- **Links**:
  - Session links and workspace file links are handled specially.
  - External links open in the system browser safely.
  - Links are transformed to maintain context and reflect workspace-hosted content.

By combining these, agent output can be richly structured with diagrams, code blocks, and clickable links without risking unsanitized HTML or inconsistent rendering.

Sources: `frontend/src/renderer/components/chat/ChatMarkdown.tsx:1-171`()

---

## 11. Turn Settings: Model, Effort, and Approval Mode

The `TurnSettingsBar` component offers selectors for:

- **Model**: Lists models from the provider catalog, allowing user selection.
- **Effort**: Represents the reasoning intensity (e.g., default vs deep thinking).
- **Approval Mode**: Controls the agent's permission profile (ask for approval, auto, etc.).

Key behaviors:

- The running turn is unaffected by changes here; only the *next* turn uses updated settings.
- The model list and approval options are dynamically driven by the agent harness/provider.
- Errors, pending states, and remembered permission modes surface through UI hints.
- The bar supports ACC agents' config options hierarchically grouped.

This allows per-turn customization while preserving agent session continuity.

Sources: `frontend/src/renderer/components/chat/TurnSettingsBar.tsx:1-174`()

---

# Summary

This page covers the following critical components that enable rich chat interactions in Orchestrator.inc:

- **SessionView**: Main container with session-wide UI including chat and inspector rails.
- **ChatWorkspace**: Core chat UI presenting durable conversation snapshots.
- **ChatComposer**: User input and message composition with command and attachment support.
- **useConversation**: React hook providing durable conversation data and command bindings.
- **ChatMarkdown**: Secure, enhanced markdown rendering for agent messages.
- **TurnSettingsBar**: Inline UI for configuring next-turn model, effort, and approval modes.

These components collaborate closely to implement an agent-driven chat interface aligned with the backend daemon's state and capabilities, prioritizing correctness, security, and responsive updates.

---

# Glossary of Key Components and Terms

| Name               | Description                                                     | Location/Reference                           |
|--------------------|-----------------------------------------------------------------|---------------------------------------------|
| `SessionView`      | React component: main session UI container                      | `frontend/src/renderer/components/SessionView.tsx` |
| `SessionChatSurface` | React component: chat session view with useConversation hook  | `frontend/src/renderer/components/chat/SessionChatSurface.tsx` |
| `ChatWorkspace`    | React component: chat timeline + composer + attachments UI      | `frontend/src/renderer/components/chat/ChatWorkspace.tsx` |
| `ChatComposer`     | React component: message input box, inline commands, attachments| `frontend/src/renderer/components/chat/ChatComposer.tsx` |
| `useConversation`  | React hook managing conversation snapshot subscription and commands | `frontend/src/renderer/hooks/useConversation.ts` (inferred) |
| `ChatMarkdown`     | React component: safe agent markdown rendering                  | `frontend/src/renderer/components/chat/ChatMarkdown.tsx` |
| `TurnSettingsBar`  | React component: per-turn settings UI (model, effort, approval) | `frontend/src/renderer/components/chat/TurnSettingsBar.tsx` |

---

# References

- `frontend/src/renderer/components/SessionView.tsx:1-139`  
- `frontend/src/renderer/components/chat/ChatWorkspace.tsx:1-179`  
- `frontend/src/renderer/components/chat/SessionChatSurface.tsx:1-177`  
- `frontend/src/renderer/components/chat/ChatComposer.tsx:1-198`  
- `frontend/src/renderer/hooks/useConversation.ts` (not fully shown but referenced)  
- `frontend/src/renderer/components/chat/ChatMarkdown.tsx:1-171`  
- `frontend/src/renderer/components/chat/TurnSettingsBar.tsx:1-174`

---

# Page: Session Inspector, Files & Diffs

# Session Inspector, Files & Diffs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/renderer/components/CloudWorkspaceDiff.test.tsx](frontend/src/renderer/components/CloudWorkspaceDiff.test.tsx)
- [frontend/src/renderer/components/FileContentPane.test.tsx](frontend/src/renderer/components/FileContentPane.test.tsx)
- [frontend/src/renderer/components/FileContentPane.tsx](frontend/src/renderer/components/FileContentPane.tsx)
- [frontend/src/renderer/components/ReadOnlyFileView.test.tsx](frontend/src/renderer/components/ReadOnlyFileView.test.tsx)
- [frontend/src/renderer/components/ReadOnlyFileView.tsx](frontend/src/renderer/components/ReadOnlyFileView.tsx)
- [frontend/src/renderer/components/SessionFileExplorer.test.tsx](frontend/src/renderer/components/SessionFileExplorer.test.tsx)
- [frontend/src/renderer/components/SessionFileExplorer.tsx](frontend/src/renderer/components/SessionFileExplorer.tsx)
- [frontend/src/renderer/components/SessionFileTabs.test.tsx](frontend/src/renderer/components/SessionFileTabs.test.tsx)
- [frontend/src/renderer/components/SessionFileTabs.tsx](frontend/src/renderer/components/SessionFileTabs.tsx)
- [frontend/src/renderer/components/SessionFileWorkspace.test.tsx](frontend/src/renderer/components/SessionFileWorkspace.test.tsx)
- [frontend/src/renderer/components/SessionFileWorkspace.tsx](frontend/src/renderer/components/SessionFileWorkspace.tsx)
- [frontend/src/renderer/components/SessionInspector.test.tsx](frontend/src/renderer/components/SessionInspector.test.tsx)
- [frontend/src/renderer/components/SessionInspector.tsx](frontend/src/renderer/components/SessionInspector.tsx)
- [frontend/src/renderer/components/ShellTerminalTab.test.tsx](frontend/src/renderer/components/ShellTerminalTab.test.tsx)
- [frontend/src/renderer/components/ShellTerminalTab.tsx](frontend/src/renderer/components/ShellTerminalTab.tsx)
- [frontend/src/renderer/components/WorkspaceDiffView.test.tsx](frontend/src/renderer/components/WorkspaceDiffView.test.tsx)
- [frontend/src/renderer/components/WorkspaceDiffView.tsx](frontend/src/renderer/components/WorkspaceDiffView.tsx)
- [frontend/src/renderer/components/cloud-workspace/CloudDiffFile.test.tsx](frontend/src/renderer/components/cloud-workspace/CloudDiffFile.test.tsx)
- [frontend/src/renderer/components/cloud-workspace/CloudDiffFile.tsx](frontend/src/renderer/components/cloud-workspace/CloudDiffFile.tsx)
- [frontend/src/renderer/components/cloud-workspace/CloudFileContentPane.test.tsx](frontend/src/renderer/components/cloud-workspace/CloudFileContentPane.test.tsx)
- [frontend/src/renderer/components/cloud-workspace/CloudFileContentPane.tsx](frontend/src/renderer/components/cloud-workspace/CloudFileContentPane.tsx)
- [frontend/src/renderer/components/cloud-workspace/CloudWorkspaceExplorer.tsx](frontend/src/renderer/components/cloud-workspace/CloudWorkspaceExplorer.tsx)
- [frontend/src/renderer/components/cloud-workspace/CloudWorkspaceReviewPane.test.tsx](frontend/src/renderer/components/cloud-workspace/CloudWorkspaceReviewPane.test.tsx)
- [frontend/src/renderer/components/cloud-workspace/CloudWorkspaceReviewPane.tsx](frontend/src/renderer/components/cloud-workspace/CloudWorkspaceReviewPane.tsx)
- [frontend/src/renderer/components/diffs/AoDiffFile.tsx](frontend/src/renderer/components/diffs/AoDiffFile.tsx)
- [frontend/src/renderer/components/diffs/WorkspaceReviewPane.test.tsx](frontend/src/renderer/components/diffs/WorkspaceReviewPane.test.tsx)
- [frontend/src/renderer/components/diffs/WorkspaceReviewPane.tsx](frontend/src/renderer/components/diffs/WorkspaceReviewPane.tsx)
- [packages/product-ui/src/SessionInspectorView.test.tsx](packages/product-ui/src/SessionInspectorView.test.tsx)
- [packages/product-ui/src/SessionInspectorView.tsx](packages/product-ui/src/SessionInspectorView.tsx)

</details>



This page describes the detailed implementation, data flow, and key components of the **Session Inspector** feature in the Orchestrator.inc desktop application. This feature provides a multi-tabbed inspector UI panel beside the terminal, showing session summaries, reviews, embedded browser, and files with an explorer, tabs, diff view, and review pane. It also includes support for cloud workspace variants with a separate file content pane and review UI.

---

## 1. Overview and Purpose

The **Session Inspector** provides a unified sidebar panel in the renderer UI for inspecting a coding session's state and resources. It consists of four primary tabs:

- **Summary**: Overview of session activity, branches, and pull requests.
- **Reviews**: Code review comments, approvals, and reviewer activity.
- **Browser**: An embedded browser view with annotations and runtime agent integration.
- **Files**: File explorer, open file tabs, and diff/review panes for workspace or artifact files.

This panel integrates closely with the session data and SCM state, providing detailed file diffs, review comments, and editing capabilities in a split or single-pane mode. Additionally, for cloud-hosted workspaces, it supplies variants of file content and review panes that communicate with the cloud control plane.

---

## 2. SessionInspector Tabs and Shell View

The tabbed inspector UI is implemented primarily in:

- `frontend/src/renderer/components/SessionInspector.tsx`
- `packages/product-ui/src/SessionInspectorView.tsx`

### 2.1 Inspector Tab Definition

Tabs are defined as a set of IDs with internationalized labels and icons:

```tsx
const VIEW_DEFS: {
  id: InspectorView;
  labelKey: "inspector.summary" | "inspector.reviewTab" | "inspector.browser" | "inspector.files";
  icon: ReactNode;
}[] = [
  { id: "summary", labelKey: "inspector.summary", icon: /*list icon */},
  { id: "reviews", labelKey: "inspector.reviewTab", icon: <MessageSquare /> },
  { id: "browser", labelKey: "inspector.browser", icon: /*globe icon*/},
  { id: "files", labelKey: "inspector.files", icon: /*folder icon*/ },
];
```

Tabs have badges and counts indicating e.g. changed files or review activity.

### 2.2 SessionInspectorShellView Component

The `SessionInspectorShellView` component renders the tabs as a horizontal tablist with appropriate ARIA roles and keyboard navigation support (ArrowLeft/Right, Home, End):

- The active tab has a sliding indicator animated using `motion.react`.
- Header actions (buttons, toggles) are placed to the right.
- Each tab can show badges (dot indicators) or counts for quick info.
- The main panel area shows the content view corresponding to the active tab.

It handles specialized styling for "browser" and "files" tabs for full-height, no-scroll container presentation, while other tabs have scrollable content.

```tsx
<aside className="session-inspector">
  <div className="topbar" role="tablist">
    {tabs.map((tab) => (
      <button role="tab" aria-selected={active} onClick={() => onViewChange(tab.id)}>
        {tab.icon}
        {tab.count && <span>{tab.count}</span>}
      </button>
    ))}
    {headerActions}
  </div>
  <div className="content-area">
    {activeView === "summary" && summaryView}
    {activeView === "reviews" && reviewsView}
    {activeView === "browser" && browserView}
    {activeView === "files" && filesView}
  </div>
</aside>
```

### Data Flow

- The inspector component receives current session data, SCM summaries, review states, and browser view models from hooks and query clients.
- The current active tab view is controlled via state and user interaction.
- Loading states and error fallbacks are handled gracefully with messages.

---

## 3. File Explorer, Tabs & Content

Files tab in the inspector provides a full-featured file explorer and file content area including diff and review panes.

### 3.1 SessionFileExplorer Component

The file tree explorer and tabbed file workspace are implemented in:

- `frontend/src/renderer/components/SessionFileExplorer.tsx`
- `frontend/src/renderer/components/SessionFileWorkspace.tsx`
- `frontend/src/renderer/components/SessionFileTabs.tsx`

Key features:

- Supports filtering, toggling viewing changed-only files, and switching file source (workspace or pull request).
- Supports artifact files (e.g. markdown artifacts) alongside workspace files.
- Uses `FileTree` component to render hierarchical file structure.
- Maintains selected file path state, with handlers for opening files and switching tabs.
- Supports maximized state to overlay review panes on explorer.

### 3.2 File Tabs & Workspace

The file workspace manages multiple open files in tabs:

- Each tab shows the file name and status icon.
- Tabs can be closed or split to open file content side-by-side.
- The current open file is loaded into a `FileContentPane` for diff, full file, or rendered markdown views.
- State of split view and file display mode persisted in UI store.

### 3.3 FileContentPane for File Content & Diff

Implemented in `frontend/src/renderer/components/FileContentPane.tsx`:

- Displays content of a selected file path in the session's workspace.
- Chooses mode: diff of changes, full file text, or rendered markdown.
- Editable mode supports rich text editing with feedback annotations.
- Loads file content and diff from backend queries keyed by session, path, commit SHA, and source.
- Handles image previews for binary files.
- Provides toolbar tabs to switch file display modes.
- Supports saving edits back to workspace.

---

## 4. Diff and Review Panes

The review pane shows detailed reviews of the workspace files, including diffs with inline comments.

### 4.1 WorkspaceReviewPane Component

Located in `frontend/src/renderer/components/diffs/WorkspaceReviewPane.tsx`:

- Displays grouped file diffs parsed from patches using `@pierre/diffs`.
- Supports batched loading and caching of file diffs.
- Shows commit diffs and workspace sections (staged, unstaged, untracked).
- Integrates annotations and inline feedback comments.
- Shows binary images with preview.
- Contains filtering and diff viewing options.
- Interacts with user events for expanding file diffs or selecting revisions.

### 4.2 CodeView and Diff Rendering

Utilizes `CodeView` component from `@pierre/diffs/react` for syntax-highlighted diff rendering, partial patches hydration, and gutters supporting inline annotations.

### 4.3 Review Feedback Management

Annotation models track review comments' states (idle, draft, submitting), with UI components to compose and save comments attached to diff lines.

---

## 5. Cloud Workspace Variants

For workspaces hosted in the AO Cloud control plane, there are specialized components:

- `frontend/src/renderer/components/cloud-workspace/CloudFileContentPane.tsx`
- `frontend/src/renderer/components/cloud-workspace/CloudWorkspaceReviewPane.tsx`

These communicate with the cloud control plane API client for:

- Loading file content and diffs.
- Saving file changes with cloud API calls.
- Handling revision scopes and commit SHAs.
- Supporting read-only and editing modes with cloud synchronization.

Cloud file pane mimics local file pane but uses cloud query hooks and client methods for data.

---

## 6. Key Data Flow Mermaid Diagram

```mermaid
flowchart TB
  subgraph "Session Inspector UI"
    SI[SessionInspector Component]
    ShellView[SessionInspectorShellView]
    SummaryView[SessionInspectorSummaryView]
    ReviewsView[InspectorReviewsView]
    BrowserView[BrowserPanelView]
    FilesView[SessionFileExplorer]
    FileTabs[SessionFileTabs]
    FileWorkspace[SessionFileWorkspace]
    FileContent[FileContentPane / CloudFileContentPane]
    ReviewPane[WorkspaceReviewPane / CloudWorkspaceReviewPane]
  end

  subgraph "Backend & Hooks"
    SessionDataHooks[useSessionScmSummary, useSessionWorkspaceFiles, useSessionReviews]
    CloudHooks[useCloudCp, cloudWorkspaceReviewFileQueryOptions]
    DaemonAPI[Backend daemon HTTP API]
  end

  SI --> ShellView
  ShellView -->|tab-select| {SummaryView, ReviewsView, BrowserView, FilesView}
  FilesView --> FileTabs --> FileWorkspace --> FileContent
  FileWorkspace -->|review panel| ReviewPane

  SessionDataHooks --> DaemonAPI
  ShellView --> SessionDataHooks
  FilesView --> SessionDataHooks

  CloudHooks --> DaemonAPI
  FileContent --> CloudHooks
  ReviewPane --> CloudHooks
```

---

## 7. Mapping Natural Language Concepts to Code Entities

### 7.1 Session Inspector Tabs Mapped to Components

```mermaid
graph TD
  Summary["Summary Tab"]
  Reviews["Reviews Tab"]
  Browser["Browser Tab"]
  Files["Files Tab"]

  Summary -->|implemented in| SessionInspectorSummaryView["SessionInspectorSummaryView (product-ui)"]
  Reviews -->|implemented in| InspectorReviewsView["InspectorReviewsView (product-ui)"]
  Browser -->|implemented in| BrowserPanelView["BrowserPanelView"]
  Files -->|implemented in| SessionFileExplorer["SessionFileExplorer"]

  SessionFileExplorer --> SessionFileTabs["SessionFileTabs"]
  SessionFileExplorer --> SessionFileWorkspace["SessionFileWorkspace"]
  SessionFileWorkspace --> FileContentPane["FileContentPane / CloudFileContentPane"]
  SessionFileWorkspace --> WorkspaceReviewPane["WorkspaceReviewPane / CloudWorkspaceReviewPane"]
```

### 7.2 File Exploration and Diff Flow

```mermaid
graph LR
  UserClicksFile["User selects file in FileTree"]

  FileTree["FileTree Component"]
  SessionFileExplorer["SessionFileExplorer"]
  FileTabs["SessionFileTabs"]
  FileWorkspace["SessionFileWorkspace"]
  FileContent["FileContentPane / CloudFileContentPane"]
  ReviewPane["WorkspaceReviewPane / CloudWorkspaceReviewPane"]

  UserClicksFile --> FileTree
  FileTree -->|selection event| SessionFileExplorer
  SessionFileExplorer --> FileTabs
  FileTabs --> FileWorkspace
  FileWorkspace --> FileContent
  FileWorkspace --> ReviewPane
```

---

## 8. Detailed Component Descriptions

### 8.1 `SessionInspector` (frontend/src/renderer/components/SessionInspector.tsx)

- Central component managing active tab state and rendering tab content.
- Uses data hooks such as `useSessionScmSummary`, `useSessionWorkspaceFiles`, and session review hooks.
- Handles review triggers, navigation after session kill, and status indicators.
- Renders `SessionInspectorShellView` with tab data and renders corresponding content views.
- Integrates telemetry event capture and error handling for API calls.

### 8.2 `SessionInspectorShellView` (product-ui/src/SessionInspectorView.tsx)

- Pure UI presentation for the inspector rail.
- Receives tab set, active view, and renders tab buttons with accessibility support and keyboard navigation.
- Conditionally applies CSS classes for browser or files tab for layout.
- Shows loading message or empty state.

### 8.3 `SessionFileExplorer` (frontend/src/renderer/components/SessionFileExplorer.tsx)

- Provides the file explorer tree with filtering and selected path management.
- Allows toggling between workspace files and pull request source files.
- Synchronizes with UI state to persist 'changed only' filter and file source.
- Uses `FileTree` to render hierarchical file structure.
- Coordinates opening files through `onOpenFile` handlers.

### 8.4 `SessionFileWorkspace` (frontend/src/renderer/components/SessionFileWorkspace.tsx)

- Manages multiple open file tabs and renders the selected file's content pane.
- Supports split-view mode to show side-by-side file diffs or file content.
- Forwards editing state and line consumption events.
- Preserves scroll position state and restores on file/tab switches.

### 8.5 `FileContentPane` (frontend/src/renderer/components/FileContentPane.tsx)

- Displays file content with modes: diff, full file, rendered markdown.
- Uses backend queries keyed by session, path, commit SHA, and file source.
- Supports inline editing, saving, and transition between display modes.
- Integrates syntax highlighting readiness and performance marks.
- Handles image previews for binary files.
- Provides tab buttons to toggle display mode.

### 8.6 `WorkspaceReviewPane` (frontend/src/renderer/components/diffs/WorkspaceReviewPane.tsx)

- Shows the diff review for the current session's files.
- Uses `@pierre/diffs` package to parse patches and render code views.
- Loads diffs in batches and caches parsed patches for performance.
- Supports commit history review and scope selection.
- Displays file status, review comments, and annotations.
- Handles user interaction for expanding/collapsing hunks and creating comments.

### 8.7 Cloud Workspace Variants

- `CloudFileContentPane` communicates with `CloudCpClient` to fetch and update file content from the cloud.
- Uses cloud-specific query keys and API endpoints.
- Supports cloud review scopes and commit SHAs.
- Mirrors local file pane UI and behavior adapted for cloud data.

---

## 9. Summary

The Session Inspector in Orchestrator.inc is a multifaceted feature integrating session metadata, SCM summaries, file system state, and code reviews into a single sidebar. This includes complex interactions between local and cloud-hosted sessions, rich file diff and review presentations, and a powerful explorer and multi-tab editing experience.

The implementation involves deeply coupled React components, React Query hooks for data fetching and caching, and usage of the `@pierre/diffs` library for diff rendering. Accessibility, keyboard navigation, and telemetry are integrated throughout.

---

**Sources:**  
- frontend/src/renderer/components/SessionInspector.tsx:1-181()  
- packages/product-ui/src/SessionInspectorView.tsx:1-201()  
- frontend/src/renderer/components/SessionFileExplorer.tsx:1-148()  
- frontend/src/renderer/components/FileContentPane.tsx:1-168()  
- frontend/src/renderer/components/diffs/WorkspaceReviewPane.tsx:1-134()  
- frontend/src/renderer/components/cloud-workspace/CloudFileContentPane.tsx:1-86()  
- frontend/src/renderer/components/SessionFileWorkspace.tsx (partial)

---

# Page: Terminal UI

# 5.5 Terminal UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/daemon/shellterm_wiring.go](backend/internal/daemon/shellterm_wiring.go)
- [backend/internal/httpd/controllers/shell_terminals.go](backend/internal/httpd/controllers/shell_terminals.go)
- [backend/internal/httpd/controllers/shell_terminals_test.go](backend/internal/httpd/controllers/shell_terminals_test.go)
- [backend/internal/service/shellterm/store.go](backend/internal/service/shellterm/store.go)
- [backend/internal/storage/sqlite/gen/shell_terminals.sql.go](backend/internal/storage/sqlite/gen/shell_terminals.sql.go)
- [backend/internal/storage/sqlite/queries/shell_terminals.sql](backend/internal/storage/sqlite/queries/shell_terminals.sql)
- [backend/internal/storage/sqlite/store/shell_terminal_store.go](backend/internal/storage/sqlite/store/shell_terminal_store.go)
- [backend/internal/storage/sqlite/store/shell_terminal_store_test.go](backend/internal/storage/sqlite/store/shell_terminal_store_test.go)
- [frontend/src/renderer/components/ResizeHandle.tsx](frontend/src/renderer/components/ResizeHandle.tsx)
- [frontend/src/renderer/components/TerminalPane.test.tsx](frontend/src/renderer/components/TerminalPane.test.tsx)
- [frontend/src/renderer/components/TerminalPane.tsx](frontend/src/renderer/components/TerminalPane.tsx)
- [frontend/src/renderer/components/XtermTerminal.test.tsx](frontend/src/renderer/components/XtermTerminal.test.tsx)
- [frontend/src/renderer/components/XtermTerminal.tsx](frontend/src/renderer/components/XtermTerminal.tsx)
- [frontend/src/renderer/hooks/useResizable.test.ts](frontend/src/renderer/hooks/useResizable.test.ts)
- [frontend/src/renderer/hooks/useResizable.ts](frontend/src/renderer/hooks/useResizable.ts)
- [frontend/src/renderer/hooks/useShellTerminals.test.tsx](frontend/src/renderer/hooks/useShellTerminals.test.tsx)
- [frontend/src/renderer/hooks/useShellTerminals.ts](frontend/src/renderer/hooks/useShellTerminals.ts)
- [frontend/src/renderer/hooks/useTerminalSession.test.tsx](frontend/src/renderer/hooks/useTerminalSession.test.tsx)
- [frontend/src/renderer/hooks/useTerminalSession.ts](frontend/src/renderer/hooks/useTerminalSession.ts)
- [frontend/src/renderer/lib/terminal-themes.ts](frontend/src/renderer/lib/terminal-themes.ts)

</details>



This section documents the Terminal UI components and hooks in the Orchestrator Inc. agent-orchestrator renderer. It covers the implementation details of the terminal rendering surface (`XtermTerminal`), terminal pane caching, the `useTerminalSession` hook that manages PTY attachment over terminal multiplexers (mux), terminal theming and resizing, and management of shell terminal tabs.

---

## Overview

The Terminal UI in Orchestrator Inc.'s desktop app utilizes `xterm.js` as the terminal rendering library, embedded within React components. Terminal sessions can be attached to either agent sessions, shell terminals explicitly opened by the user, or cloud-hosted sandboxes.

Key concerns include:

- Efficient mounting, unmounting, and caching to minimize terminal redraw and stabilize layout.
- Handling PTY attachment/resume over multiplexed WebSocket connections (`TerminalMux`).
- Synchronizing terminal font sizing and styling with application theme tokens.
- Supporting multiple terminal tabs for shell terminals with full lifecycle management.
- Providing responsive resizing with pointer-driven panels and CSS custom property control.

---

## 1. XtermTerminal: The Terminal Renderer Component

`XtermTerminal` is a self-contained React component embedding an `xterm.js` terminal surface. It is designed for performance, stability, and smooth interaction with the PTY multiplexer layer.

### Design Principles

- **Stable Mounting**: The terminal instance is created once per mount and **never torn down** unless the cache lifetime expires. This avoids costly DOM operations or loss of scrollback on rerenders caused by state or prop changes.
- **No direct buffer writes on mount**: Initial status or empty states are rendered outside the terminal buffer to prevent layout crashes due to zero-sized terminal viewport.
- **Robust resizing and fitting**: The component uses multiple triggers—`ResizeObserver`, font metrics readiness, animation frames, and internal convergence loops—to precisely fit the terminal to the container and adjust grid size until stable.
- **Renderer Choice**: Attempts to load the WebGL renderer to maintain stable box drawing while gracefully falling back to DOM renderer if WebGL is unavailable.
- **Theming**: The terminal applies color themes extracted from CSS custom properties and app themes to harmonize its palette with the application UI.

### Key Features and Callbacks

- `onReady`: Exposes the terminal instance post-creation to the parent hook/component for PTY attachment and lifecycle binding.
- `onVisibleContent` / `onVisibleSize`: Hooks to detect when the visible terminal viewport has painted actual output, and its stable size.
- `onLinkOpen` / `onSessionLinkOpen`: Callbacks for hyperlink activation, routing to native browsers or internal app navigation respectively.
- Font size and fullscreen toggling controls for user interface interaction.

### Implementation Details

- Uses `xterm.js` core plus addons: `FitAddon` (for layout), `SearchAddon` (search UI), `Unicode11Addon` (unicode support), `WebLinksAddon` (automatic web links).
- Integrates with app-level theme stores via `useUiStore` and applies terminal palette dynamically.
- Manages paste bracket modes, clipboard interactions, and multi-stage fits driven by font load events and ResizeObservers.
- Implements a careful event system around keyboard, mouse wheel, and input dispatch to the underlying PTY.

This component is implemented mainly in [frontend/src/renderer/components/XtermTerminal.tsx:1-146]() and tested in [frontend/src/renderer/components/XtermTerminal.test.tsx:1-202]().

---

## 2. TerminalPane: Terminal UI Caching and Lifecycle Component

`TerminalPane` wraps `XtermTerminal` to handle **terminal caching**, orchestration, and reuse of mounted terminal surfaces keyed by handle/session IDs.

### Caching Model

- Terminals are distinguished and cached by a `TerminalCacheDescriptor` that includes session, handle IDs, kind (`shell` or `worker`), generation, and ownership keys.
- Cached terminals survive route and tab switches to preserve scrollback and reduce redraws.
- `TerminalPane` maintains and activates terminal entries with properties and terminals pooled in memory.
- When deactivated, terminal instances are "parked" but remain alive to allow instant reactivation and smooth user experience.

### Terminal Target Matching

- Terminals are matched comparing kinds (`shell` or `reviewer`), handle ids, generation, and session ownership.
- This enables differentiating terminals that belong to different sessions or worker processes.

### Props and Features

- Supports full control over font size, fullscreen toggle, and input enable/disable flags.
- Integrates with `useTerminalSession` hook to attach terminals to PTYs.
- Supports input request lifecycle: one-shot user inputs triggered by explicit UI actions.
- Manual mux creation overrides supported.

### Terminal Cache Controller

- Provides `activate`, `deactivate`, and `update` methods to manage terminal lifecycle.
- Selects and creates appropriate mux factories for local daemon or cloud terminals.

`TerminalPane` implementation details are found in [frontend/src/renderer/components/TerminalPane.tsx:1-171]() and tested in [frontend/src/renderer/components/TerminalPane.test.tsx:1-214]().

---

## 3. useTerminalSession: PTY Attachment Hook

`useTerminalSession` is a React hook responsible for managing the lifecycle of terminal attachment to PTYs via a terminal multiplexer (mux).

### Responsibilities

- Open/close/reconnect the WebSocket terminal connection with automatic retry and backoff.
- Track and expose attachment states: `idle`, `connecting`, `attached`, `reattaching`, `exited`, and `error`.
- Handle terminal input dispatch, output replay, and graceful session exit.
- Accept options for daemon readiness, input gating, replay coverage, visibility, and this hook also supports attaching to standalone shell terminals identified by a `shellTerminalHandleId`.
  
### Design Notes

- The hook abstracts away the details of socket lifecycle and attachment errors.
- Provides a thin API to the consuming component for sending user input, subscribing to output, and resizing terminal dimensions.
- Coordinates with the terminal mux implementation in `lib/terminal-mux`.
- Uses React state and effects to manage mounting and unmounting behavior with proper cleanup.

The hook type defines interfaces such as `AttachableTerminal` that specify exposed methods expected by `XtermTerminal`.

This hook's core logic and types are implemented in [frontend/src/renderer/hooks/useTerminalSession.ts:1-133]() and tested in [frontend/src/renderer/hooks/useTerminalSession.test.tsx:1-191]().

---

## 4. Terminal Themes

Terminal colors and theme synchronization are extracted from the app's CSS custom properties (defined in `tokens.css`). The `buildTerminalThemes` function returns harmonious light and dark palettes implementing `xterm.js`'s `ITheme` interface.

### Theme Details

- Collapses ANSI black to the terminal background for consistent visual plates.
- Cursor color adapts depending on light or dark themes.
- Selection highlights and bright ANSI variants are carefully mapped to semantic token colors.
  
This theming approach enables smooth and consistent visual integration of terminal components with the rest of the app UI.

The theming function is coded in [frontend/src/renderer/lib/terminal-themes.ts:1-82]().

---

## 5. Resizing Support: `useResizable` & ResizeHandle

### useResizable Hook

- Manages pointer-driven panel resizes.
- Persists terminal pane widths to `localStorage`.
- Applies widths through CSS custom properties to enable efficient, synchronous layout changes without React rerenders.
- Provides minimum/maximum constraints, drag capture/release, and window resize adjustment (e.g., reclamping widths as window size changes).
- Supports edge selection (left or right) to anchor drag handles properly.

### ResizeHandle Component

- Implements the visual drag grip and hit strip for terminal panes or sidebars.
- Positioned precisely on panel borders.
- Uses `ResizeObserver` and `MutationObserver` to synchronize handle layout with the DOM safely.
- Provides pointer capture and event handling to coordinate drags with `useResizable`.

These utilities are shared for sidebar and terminal pane resizes in the renderer UI.

They are implemented in [frontend/src/renderer/hooks/useResizable.ts:1-173]() and [frontend/src/renderer/components/ResizeHandle.tsx:1-189]() respectively, with tests validating behavior in [frontend/src/renderer/hooks/useResizable.test.ts:1-228]().

---

## 6. Shell Terminal Tabs

Shell terminals are standalone terminal tabs, explicitly created by user actions, such as pressing ⌘T/Ctrl+T or from the top bar. They are distinct from agent sessions and isolated from workspace queries.

### Features

- Shell terminals have their own lifecycle, maintain working directories, titles, creation timestamps, and optional host daemon ownership or cloud sandbox info.
- The terminal panes hosting shell terminals use the cache system but are managed separately to avoid polluting session state queries.
- The useShellTerminals hook enables querying, opening, renaming, and closing shell terminals, scoped optionally by host ID (local or remote).
- Supports optimistic tab UI state while PTY sessions are spawned asynchronously on the backend.
- Handles conflicts where shell handle IDs overlap across local and remote daemon contexts.

Shell terminal data structures and hooks are defined in [frontend/src/renderer/hooks/useShellTerminals.ts:1-149]() and tested in [frontend/src/renderer/hooks/useShellTerminals.test.tsx:1-154]().

---

## Data & Control Flow Mermaid Diagrams

```mermaid
flowchart TD
  subgraph Renderer_UI
    XT[XtermTerminal]
    TP[TerminalPane]
    UTS[useTerminalSession Hook]
    UST[useShellTerminals Hook]
    RSH[ResizeHandle & useResizable]
    TT[Terminal Themes]
  end

  subgraph Mux_Layer
    TM[TerminalMux Client]
  end

  subgraph Backend_Daemon
    PTY[Shell / Agent PTY process]
  end

  %% Connections

  TP --> XT
  TP --> UTS
  TP -->|creates| TM
  XT -->|exposes terminal instance| UTS
  UTS --> TM
  TM --> PTY

  TP --> UST
  TP --> RSH
  XT --> TT

  classDef component fill:#f9f9f9,stroke:#ccc,stroke-width:1px;
  class XT,TP,UTS,UST,RSH,TT component;
```
*Diagram 1: Terminal UI main components and their communication flow*

```mermaid
stateDiagram-v2
  direction LR

  [*] --> Idle : Initial state
  Idle --> Connecting : Attach requested
  Connecting --> Attached : Socket open, PTY attached
  Attached --> Reattaching : Socket dropped
  Reattaching --> Connecting : Retry timeout
  Reattaching --> Exited : PTY exists but closed
  Attached --> Exited : PTY closed cleanly
  Attached --> Error : Socket error, server error
  Connecting --> Error : Socket open error
  Error --> Idle : Reset or new attach

  note right of Attached: Writing/reading terminal data
  note right of Idle: Waiting for terminal session

```
*Diagram 2: Terminal attachment lifecycle states managed by `useTerminalSession`*

---

## Summary Table of Primary Terminal UI Artifacts

| Artifact            | Role                                                    | Location                                       | Notes                                         |
|---------------------|---------------------------------------------------------|------------------------------------------------|-----------------------------------------------|
| `XtermTerminal`     | React component wrapping `xterm.js` terminal renderer   | `frontend/src/renderer/components/XtermTerminal.tsx` | Stable mount, font/theme integration          |
| `TerminalPane`      | Terminal caching, activation, and mux ownership         | `frontend/src/renderer/components/TerminalPane.tsx`  | Reuses retained terminals to preserve state  |
| `useTerminalSession`| Hook managing attachment lifecycle to PTY via mux       | `frontend/src/renderer/hooks/useTerminalSession.ts` | Handles reconnect, states, input gating       |
| `buildTerminalThemes`| Builds terminal color palettes from CSS tokens          | `frontend/src/renderer/lib/terminal-themes.ts`       | Synchronizes terminal UI with app themes       |
| `useResizable` & `ResizeHandle`| Provide pointer-driven resizing UI and persistence      | `frontend/src/renderer/hooks/useResizable.ts`, `ResizeHandle.tsx` | Panel width control via CSS vars and localStorage |
| `useShellTerminals` | Hook managing shell tabs separate from agent sessions   | `frontend/src/renderer/hooks/useShellTerminals.ts`   | Isolates shell tabs from main session queries |

---

# Details Summary

The Terminal UI architecture balances performance, user experience, and complexity by isolating terminal rendering (`XtermTerminal`), multiplexed PTY connection lifecycle (`useTerminalSession`), and terminal container caching (`TerminalPane`).

Color themes and font sizing are carefully integrated with app-wide tokens, while resizing is delegated to reusable hooks and components applying CSS custom properties. Shell terminals add a special set of tabs managed asynchronously from the agent session system but hosted with the same terminal rendering technology.

The combined system allows for smooth interactive coding agent and shell terminal sessions embedded within the Orchestrator Inc. desktop application.

---

### Sources

- `frontend/src/renderer/components/XtermTerminal.tsx:1-146`  
- `frontend/src/renderer/components/XtermTerminal.test.tsx:1-202`  
- `frontend/src/renderer/components/TerminalPane.tsx:1-171`  
- `frontend/src/renderer/components/TerminalPane.test.tsx:1-214`  
- `frontend/src/renderer/hooks/useTerminalSession.ts:1-133`  
- `frontend/src/renderer/hooks/useTerminalSession.test.tsx:1-191`  
- `frontend/src/renderer/lib/terminal-themes.ts:1-83`  
- `frontend/src/renderer/hooks/useResizable.ts:1-173`  
- `frontend/src/renderer/components/ResizeHandle.tsx:1-189`  
- `frontend/src/renderer/hooks/useResizable.test.ts:1-228`  
- `frontend/src/renderer/hooks/useShellTerminals.ts:1-149`  
- `frontend/src/renderer/hooks/useShellTerminals.test.tsx:1-154`

---

# Page: Settings & Project Configuration

# Settings & Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/renderer/components/ConfirmDialog.test.tsx](frontend/src/renderer/components/ConfirmDialog.test.tsx)
- [frontend/src/renderer/components/ConfirmDialog.tsx](frontend/src/renderer/components/ConfirmDialog.tsx)
- [frontend/src/renderer/components/ConnectMobileModal.telemetry.test.tsx](frontend/src/renderer/components/ConnectMobileModal.telemetry.test.tsx)
- [frontend/src/renderer/components/ConnectMobileModal.test.tsx](frontend/src/renderer/components/ConnectMobileModal.test.tsx)
- [frontend/src/renderer/components/CreateProjectAgentSheet.test.tsx](frontend/src/renderer/components/CreateProjectAgentSheet.test.tsx)
- [frontend/src/renderer/components/CreateProjectAgentSheet.tsx](frontend/src/renderer/components/CreateProjectAgentSheet.tsx)
- [frontend/src/renderer/components/IntakeFields.tsx](frontend/src/renderer/components/IntakeFields.tsx)
- [frontend/src/renderer/components/ProjectSettingsForm.test.tsx](frontend/src/renderer/components/ProjectSettingsForm.test.tsx)
- [frontend/src/renderer/components/ProjectSettingsForm.tsx](frontend/src/renderer/components/ProjectSettingsForm.tsx)
- [frontend/src/renderer/components/SettingsDialog.integration.test.tsx](frontend/src/renderer/components/SettingsDialog.integration.test.tsx)
- [frontend/src/renderer/components/SettingsDialog.test.tsx](frontend/src/renderer/components/SettingsDialog.test.tsx)
- [frontend/src/renderer/components/SettingsDialog.tsx](frontend/src/renderer/components/SettingsDialog.tsx)
- [frontend/src/renderer/components/TopbarOpenEditorButton.test.tsx](frontend/src/renderer/components/TopbarOpenEditorButton.test.tsx)
- [frontend/src/renderer/components/TopbarOpenEditorButton.tsx](frontend/src/renderer/components/TopbarOpenEditorButton.tsx)
- [frontend/src/renderer/components/settings/AgentModelCombobox.tsx](frontend/src/renderer/components/settings/AgentModelCombobox.tsx)
- [frontend/src/renderer/components/settings/ConnectMobileContent.tsx](frontend/src/renderer/components/settings/ConnectMobileContent.tsx)
- [frontend/src/renderer/components/settings/HarnessSettingsSection.test.tsx](frontend/src/renderer/components/settings/HarnessSettingsSection.test.tsx)
- [frontend/src/renderer/components/settings/HarnessSettingsSection.tsx](frontend/src/renderer/components/settings/HarnessSettingsSection.tsx)
- [frontend/src/renderer/components/settings/PairingQr.tsx](frontend/src/renderer/components/settings/PairingQr.tsx)
- [frontend/src/renderer/components/settings/StyledQRCode.tsx](frontend/src/renderer/components/settings/StyledQRCode.tsx)
- [frontend/src/renderer/components/ui/badge.test.tsx](frontend/src/renderer/components/ui/badge.test.tsx)
- [frontend/src/renderer/components/ui/badge.tsx](frontend/src/renderer/components/ui/badge.tsx)
- [frontend/src/renderer/components/ui/button.tsx](frontend/src/renderer/components/ui/button.tsx)
- [frontend/src/renderer/components/ui/dialog.tsx](frontend/src/renderer/components/ui/dialog.tsx)
- [frontend/src/renderer/components/ui/input.tsx](frontend/src/renderer/components/ui/input.tsx)
- [frontend/src/renderer/components/ui/resizable.tsx](frontend/src/renderer/components/ui/resizable.tsx)
- [frontend/src/renderer/components/ui/sheet.tsx](frontend/src/renderer/components/ui/sheet.tsx)
- [frontend/src/renderer/components/ui/sidebar.tsx](frontend/src/renderer/components/ui/sidebar.tsx)
- [frontend/src/renderer/components/ui/switch.tsx](frontend/src/renderer/components/ui/switch.tsx)
- [frontend/src/renderer/components/ui/tabs.tsx](frontend/src/renderer/components/ui/tabs.tsx)
- [frontend/src/renderer/hooks/useEditorHandoff.test.ts](frontend/src/renderer/hooks/useEditorHandoff.test.ts)
- [frontend/src/renderer/hooks/useEditorHandoff.ts](frontend/src/renderer/hooks/useEditorHandoff.ts)
- [frontend/src/renderer/lib/agent-select-options.test.ts](frontend/src/renderer/lib/agent-select-options.test.ts)
- [frontend/src/renderer/lib/agent-select-options.ts](frontend/src/renderer/lib/agent-select-options.ts)
- [packages/product-ui/README.md](packages/product-ui/README.md)
- [packages/product-ui/src/ProjectViews.test.tsx](packages/product-ui/src/ProjectViews.test.tsx)
- [packages/product-ui/src/ProjectViews.tsx](packages/product-ui/src/ProjectViews.tsx)
- [packages/product-ui/src/project-models.ts](packages/product-ui/src/project-models.ts)

</details>



## Purpose & Scope
This page details the implementation of settings and project configuration systems within the Orchestrator.inc desktop renderer. It covers the root configuration overlay (`SettingsDialog`), global and project-specific settings forms (`ProjectSettingsForm`), harness management integrations (`HarnessSettingsSection`), advanced model and effort selection (`AgentModelCombobox`), mobile companion pairing (`ConnectMobileContent`), and external editor handoffs (`TopbarOpenEditorButton`).

---

## 1. Settings Architecture & `SettingsDialog`

The settings interface is implemented as a modal dialog layer controlled by the global UI state store (`useUiStore`). The component dynamically switches between global scope configurations and project-specific configuration scopes based on user actions.

### Implementation and Scope Resolution
The root `SettingsDialog` component inspects the active UI store modal state. If the scope is set to a project, it delegates rendering to `SettingsDialogLayer`, which validates whether the project belongs to the local daemon workspace state or requires cloud control plane resolution via `useCloudProjectsQuery`.

```mermaid
graph TD
    A["SettingsDialog"] --> B{"settingsModal?.scope"}
    B -- "global" --> C["GlobalSettingsForm"]
    B -- "project" --> D{"Explicit Cloud Org ID?"}
    D -- "Yes" --> E["CloudProjectSettingsAdapter"]
    D -- "No" --> F{"Known Local Workspace?"}
    F -- "Yes" --> G["LocalProjectSettingsAdapter"]
    F -- "No" --> H["useCloudProjectsQuery Lookup"]
    H --> E

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Settings modal scope resolution data flow.*

Sources: `frontend/src/renderer/components/SettingsDialog.tsx:35-110` [frontend/src/renderer/components/SettingsDialog.tsx:35-110]()

---

## 2. Project Configuration & Local/Cloud Adapters

Project settings are split between local daemon-backed projects and cloud-managed projects. The primary entry point `ProjectSettingsForm` acts as a dispatcher:

```mermaid
graph TD
    A["ProjectSettingsForm"] --> B{"cloudOrgId !== undefined?"}
    B -- "Yes" --> C["CloudProjectSettingsAdapter"]
    B -- "No" --> D["LocalProjectSettingsAdapter"]
    D --> E["useQuery GET /api/v1/projects/{id}"]
    E --> F["SettingsBody"]
    F --> G["ProjectSettingsEditor"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Project settings form dispatching between local and cloud backends.*

### Key Features of `SettingsBody`
- **Configuration Drafts**: Maintains state for display names, default branches (`defaultBranch`), session prefixes (`sessionPrefix`), and dual-agent configurations (`workerAgent`, `orchestratorAgent`, along with model and effort parameters).
- **Tracker Integration**: Gated by `trackerIntakeEnabled` preferences fetched from daemon settings (`useSettings`), rendering `TrackerIntakeConfig` properties.

Sources: `frontend/src/renderer/components/ProjectSettingsForm.tsx:52-155` [frontend/src/renderer/components/ProjectSettingsForm.tsx:52-155]()

---

## 3. Harness Settings & Agent Management (`HarnessSettingsSection`)

The harness settings panel controls installed coding agents, installer scripts, authentication probes, and interactive authentication terminal sessions.

### Installation and Authentication Probes
`HarnessSettingsSection` queries agent installation plans via `fetchInstallers()` and monitors installation worker jobs via `fetchInstallJobs()`. Authentication states are classified into hierarchical ranks:
- `authorized` / `not_applicable` (Rank 0)
- `unauthorized` (Rank 1)
- `configured` / `unknown` (Rank 2)

```typescript
const AUTH_STATE_RANK = {
	authorized: 0,
	not_applicable: 0,
	unauthorized: 1,
	configured: 2,
	unknown: 2,
} as const;
```
*Source: `frontend/src/renderer/components/settings/HarnessSettingsSection.tsx:60-66` [frontend/src/renderer/components/settings/HarnessSettingsSection.tsx:60-66]()*

### Auth Terminal Workflows
When an agent requires an interactive login flow, the system launches a `ShellTerminal` instance inside `TerminalPane` to execute authentication commands interactively. The component tracks lifecycle transitions (`running`, `verifying`, `unauthorized`, `unverified`, `closing`) with automatic polling timeouts (`AUTH_TERMINAL_LIFETIME_MS`).

Sources: `frontend/src/renderer/components/settings/HarnessSettingsSection.tsx:43-100` [frontend/src/renderer/components/settings/HarnessSettingsSection.tsx:43-100]()

---

## 4. Advanced Model Selection (`AgentModelCombobox`)

The model combobox provides deep integration with provider-specific model lists, reasoning effort tuning, and custom model definitions.

### Indexing and Searching
Models are filtered for concrete IDs (`isConcreteModelID`) and indexed using a custom multi-strategy search index (`ModelSearchIndex`) supporting direct ID matches, provider-bucketed retrieval, trigram indexing, and fuzzy fallback.

### Tuning & Reasoning Effort
Callers opt into combined model and reasoning-effort menus via the `ModelEffortSelection` interface. Effort defaults are managed automatically via `useApplyEffortDefault()` based on model provider metadata.

Sources: `frontend/src/renderer/components/settings/AgentModelCombobox.tsx:57-145` [frontend/src/renderer/components/settings/AgentModelCombobox.tsx:57-145]()

---

## 5. Mobile Companion Connection (`ConnectMobileContent`)

The mobile settings panel generates pairing payloads and QR codes to link local daemon instances with the Expo mobile companion app.

### QR Code and Pairing Payload Generation
The app generates v2 pairing deep links using `qrValueFor()` which embeds a `PairingOffer` payload inside the URI fragment. This ensures connection secrets never traverse a remote server.

```mermaid
graph TD
    A["ConnectMobileContent"] --> B["mobileStatusQueryKey Query"]
    B --> C["qrIsReady Validation"]
    C --> D["qrValueFor Input Generation"]
    D --> E["buildPairingOffer Payload"]
    E --> F["pairingCodeUrl URI Construction"]
    F --> G["StyledQRCode Component"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Mobile pairing payload generation and QR rendering workflow.*

### Status Polling
While pairing state changes are transient (e.g., waiting for tailscale tunnels or network binding), `mobileStatusRefetchInterval()` polls the daemon API every `2,000ms`.

Sources: `frontend/src/renderer/components/settings/ConnectMobileContent.tsx:50-155` [frontend/src/renderer/components/settings/ConnectMobileContent.tsx:50-155]()

---

## 6. Editor Handoff (`TopbarOpenEditorButton`)

The editor handoff subsystem allows users to open active session worktrees directly in external editors (e.g., Cursor, VS Code) or local file managers (Finder/Terminal).

### IPC Integration
The renderer communicates with the Electron main process via the preload bridge `window.ao.editorHandoff`:
- `getState()` retrieves target availability and preferred editor preferences (`EditorHandoffState`).
- `open()` executes the system handoff command for a target session ID (`OpenSessionTargetInput`).

If an open request fails (for instance, due to a deleted worktree directory), the component catches the error, forces a state refresh, and updates availability attributes to prevent subsequent failed interaction loops.

Sources: `frontend/src/renderer/components/TopbarOpenEditorButton.tsx:1-79` [frontend/src/renderer/components/TopbarOpenEditorButton.tsx:1-79]()

---

# Page: Data Layer: API Client, Queries & Events

# Data Layer: API Client, Queries & Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/service/systemcheck/systemcheck.go](backend/internal/service/systemcheck/systemcheck.go)
- [backend/internal/service/systemcheck/systemcheck_test.go](backend/internal/service/systemcheck/systemcheck_test.go)
- [frontend/src/renderer/__tests__/integration/pr-hydration.test.tsx](frontend/src/renderer/__tests__/integration/pr-hydration.test.tsx)
- [frontend/src/renderer/components/NotificationCenter.test.tsx](frontend/src/renderer/components/NotificationCenter.test.tsx)
- [frontend/src/renderer/components/NotificationCenter.tsx](frontend/src/renderer/components/NotificationCenter.tsx)
- [frontend/src/renderer/components/PRSummaryDisplay.test.tsx](frontend/src/renderer/components/PRSummaryDisplay.test.tsx)
- [frontend/src/renderer/hooks/useConversationConnecting.test.tsx](frontend/src/renderer/hooks/useConversationConnecting.test.tsx)
- [frontend/src/renderer/hooks/useDaemonStatus.test.tsx](frontend/src/renderer/hooks/useDaemonStatus.test.tsx)
- [frontend/src/renderer/hooks/useDaemonStatus.ts](frontend/src/renderer/hooks/useDaemonStatus.ts)
- [frontend/src/renderer/hooks/useNotificationsQuery.ts](frontend/src/renderer/hooks/useNotificationsQuery.ts)
- [frontend/src/renderer/hooks/useSystemRequirementsGate.test.tsx](frontend/src/renderer/hooks/useSystemRequirementsGate.test.tsx)
- [frontend/src/renderer/hooks/useSystemRequirementsGate.ts](frontend/src/renderer/hooks/useSystemRequirementsGate.ts)
- [frontend/src/renderer/hooks/useWorkspaceQuery.test.tsx](frontend/src/renderer/hooks/useWorkspaceQuery.test.tsx)
- [frontend/src/renderer/hooks/useWorkspaceQuery.ts](frontend/src/renderer/hooks/useWorkspaceQuery.ts)
- [frontend/src/renderer/lib/api-client.test.ts](frontend/src/renderer/lib/api-client.test.ts)
- [frontend/src/renderer/lib/api-client.ts](frontend/src/renderer/lib/api-client.ts)
- [frontend/src/renderer/lib/daemon-status.ts](frontend/src/renderer/lib/daemon-status.ts)
- [frontend/src/renderer/lib/event-transport.test.ts](frontend/src/renderer/lib/event-transport.test.ts)
- [frontend/src/renderer/lib/event-transport.ts](frontend/src/renderer/lib/event-transport.ts)
- [frontend/src/renderer/lib/mock-data.ts](frontend/src/renderer/lib/mock-data.ts)
- [frontend/src/renderer/lib/notifications.test.ts](frontend/src/renderer/lib/notifications.test.ts)
- [frontend/src/renderer/lib/notifications.ts](frontend/src/renderer/lib/notifications.ts)
- [frontend/src/renderer/lib/pr-display.test.ts](frontend/src/renderer/lib/pr-display.test.ts)
- [frontend/src/renderer/lib/pr-display.ts](frontend/src/renderer/lib/pr-display.ts)
- [frontend/src/renderer/main.tsx](frontend/src/renderer/main.tsx)
- [frontend/src/renderer/types/workspace.test.ts](frontend/src/renderer/types/workspace.test.ts)
- [frontend/src/renderer/types/workspace.ts](frontend/src/renderer/types/workspace.ts)
- [frontend/src/shared/daemon-status.ts](frontend/src/shared/daemon-status.ts)
- [packages/product-ui/src/PRSummaryDisplay.tsx](packages/product-ui/src/PRSummaryDisplay.tsx)
- [packages/product-ui/src/components.test.tsx](packages/product-ui/src/components.test.tsx)
- [packages/product-ui/src/pull-request-models.ts](packages/product-ui/src/pull-request-models.ts)

</details>



This page documents the data layer of the Orchestrator.inc desktop application, focusing on how the Electron renderer communicates with the Go daemon through the OpenAPI-generated type-safe client, manages server-state via TanStack Query hooks, handles workspace and session models, and streams real-time updates via Server-Sent Events (SSE).

---

## 1. Generated API Schema & Client Integration

The renderer communicates with the local Go daemon (or remote daemon hosts) via an HTTP API client wrapped around `openapi-fetch` [frontend/src/renderer/lib/api-client.ts:1-3](). The OpenAPI specification generated by the daemon maps directly to TypeScript types (`components` and `paths`), ensuring full type safety across HTTP calls.

### Base URL and Trust Management

The client manages the runtime API base URL through `runtimeApiBaseUrl`, tracking whether a valid daemon connection has been established [frontend/src/renderer/lib/api-client.ts:15-26](). 

- `getApiBaseUrl()` returns the active endpoint or an empty string [frontend/src/renderer/lib/api-client.ts:20-22]().
- `hasTrustedApiBaseUrl()` verifies if a non-null base URL is active [frontend/src/renderer/lib/api-client.ts:24-26]().
- `subscribeApiBaseUrl(listener)` implements an external store subscription pattern used by long-lived streaming connections (like terminal WebSockets and SSE streams) to rebind automatically when the daemon restarts or changes ports [frontend/src/renderer/lib/api-client.ts:28-38]().
- `setApiBaseUrl(nextBaseUrl)` normalizes and updates the active base URL, triggering all registered socket/stream listeners [frontend/src/renderer/lib/api-client.ts:40-45]().

### Telemetry Normalization

To ensure user-specific data (such as project IDs or session IDs) never leaks into telemetry logs, `api-client.ts` matches requested endpoint paths against static `ROUTE_TEMPLATES` [frontend/src/renderer/lib/api-client.ts:62-136](). The helper `matchRouteTemplate(pathname, template)` parses parameters like `{sessionId}` and converts them into standardized telemetry tags (e.g., `:id`) [frontend/src/renderer/lib/api-client.ts:156-170]().

```mermaid
graph TD
    sub1["Renderer Action"] -->|"apiClient.GET"| sub2["openapi-fetch client"]
    sub2 -->|"HTTP Request"| sub3["getApiBaseUrl()"]
    sub3 -->|"URL Pathname"| sub4["matchRouteTemplate"]
    sub4 -->|"Normalized Route Tag"| sub5["ROUTE_TEMPLATES"]
```

*Sources:* `frontend/src/renderer/lib/api-client.ts`

---

## 2. Workspace Types and TanStack Query Hooks

The frontend models workspaces, projects, sessions, and artifacts in `frontend/src/renderer/types/workspace.ts`, bridging raw wire shapes from the Go daemon into rich TypeScript domain models.

### Core Domain Types

- `WorkspaceSession`: Represents an active coding session, holding properties like `id`, `provider`, `mode`, `status`, `kanbanColumn`, `branch`, and `prs` [frontend/src/renderer/types/workspace.ts:106-181]().
- `PullRequestFacts`: Mirrors the daemon's pull request wire shape (`url`, `number`, `state`, `ci`, `review`, `mergeability`) [frontend/src/renderer/types/workspace.ts:40-55]().
- `SessionArtifact`: Represents durable outputs generated by a worker [frontend/src/renderer/types/workspace.ts:72-80]().

### Data Hydration (`useWorkspaceQuery`)

The `useWorkspaceQuery` hook fetches projects and sessions from the daemon and transforms them using mapping functions:

- `toWorkspaceSession(...)`: Maps OpenAPI `ControllersSessionView` responses into `WorkspaceSession` objects, handling fallback states for status readiness, activities, and agent switches [frontend/src/renderer/hooks/useWorkspaceQuery.ts:86-153]().
- `toPullRequestFacts(...)`: Converts daemon schema PR facts into renderer-ready objects [frontend/src/renderer/hooks/useWorkspaceQuery.ts:61-72]().
- `toSessionArtifact(...)`: Maps session artifact records [frontend/src/renderer/hooks/useWorkspaceQuery.ts:74-84]().

```mermaid
graph TD
    sub1["Daemon API /api/v1/sessions"] -->|"ControllersSessionView"| sub2["toWorkspaceSession"]
    sub2 -->|"WorkspaceSession"| sub3["useWorkspaceQuery Cache"]
    sub3 -->|"TanStack Query"| sub4["SessionsBoard & Sidebar UI"]
```

*Sources:* `frontend/src/renderer/types/workspace.ts`, `frontend/src/renderer/hooks/useWorkspaceQuery.ts`

---

## 3. Event Transport and Server-Sent Events (SSE)

Real-time synchronization between the daemon and renderer is handled by `createEventTransport(...)` in `frontend/src/renderer/lib/event-transport.ts` [frontend/src/renderer/lib/event-transport.ts:59]().

### Change Data Capture (CDC) Events

The daemon pushes change data capture (CDC) frames over an SSE endpoint (`/api/v1/events`). The transport listens to specific named events defined in `CDC_EVENT_TYPES` [frontend/src/renderer/lib/event-transport.ts:37-48]():

- `session_created`, `session_updated`
- `pr_created`, `pr_updated`, `pr_check_recorded`, `pr_session_changed`, `pr_review_thread_added`, `pr_review_thread_resolved`
- `review_run_created`, `review_run_updated`

### Cache Invalidation Strategy

Because a single user interaction can trigger a burst of CDC events, the transport batches cache invalidations using `invalidate(queryKey)` [frontend/src/renderer/lib/event-transport.ts:103-125](). It checks for in-flight requests (`queryClient.isFetching`) to prevent redundant network traffic while ensuring that mutations and background sync events settle correctly [frontend/src/renderer/lib/event-transport.ts:113-124]().

```mermaid
graph TD
    sub1["Daemon SSE Stream"] -->|"event: session_updated"| sub2["createEventTransport"]
    sub2 -->|"Batched Invalidation"| sub3["QueryClient.invalidateQueries"]
    sub3 -->|"Workspace Key"| sub4["useWorkspaceQuery Refetch"]
    sub3 -->|"Conversation Key"| sub5["useConversation Refresh"]
```

*Sources:* `frontend/src/renderer/lib/event-transport.ts`

---

## 4. Daemon Status & Notification Subsystem

### Daemon Status Tracking

The renderer continuously monitors supervisor status via `frontend/src/renderer/lib/daemon-status.ts` and `frontend/src/renderer/hooks/useDaemonStatus.ts`, reacting immediately to daemon crashes, restarts, or port re-allocations.

### Notification Center

The Notification Center combines local workspace notifications with remote cloud control plane alerts:

- `NotificationCenter.tsx` renders the notification popover shell and manages user interactions [frontend/src/renderer/components/NotificationCenter.tsx:61-63]().
- `useNotificationsQuery.ts` fetches notification items and unread counters.
- `NotificationWorkspaceState` observes workspace sessions to determine if target workers are active, terminated, or require session restoration before navigation [frontend/src/renderer/components/NotificationCenter.tsx:133-180]().

```mermaid
graph TD
    sub1["NotificationCenter.tsx"] -->|"useNotificationsQuery"| sub2["Daemon Notifications API"]
    sub1 -->|"NotificationWorkspaceState"| sub3["useWorkspaceQuery"]
    sub3 -->|"WorkspaceSummary[]"| sub4["Session Termination Lookup"]
    sub4 -->|"Navigation Action"| sub5["useNavigateToSession"]
```

*Sources:* `frontend/src/renderer/components/NotificationCenter.tsx`, `frontend/src/renderer/hooks/useNotificationsQuery.ts`, `frontend/src/renderer/lib/daemon-status.ts`

---

# Page: Internationalization

# 5.8 Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/renderer/i18n/de.json](frontend/src/renderer/i18n/de.json)
- [frontend/src/renderer/i18n/en.json](frontend/src/renderer/i18n/en.json)
- [frontend/src/renderer/i18n/es.json](frontend/src/renderer/i18n/es.json)
- [frontend/src/renderer/i18n/fr.json](frontend/src/renderer/i18n/fr.json)
- [frontend/src/renderer/i18n/ja.json](frontend/src/renderer/i18n/ja.json)
- [frontend/src/renderer/i18n/ko.json](frontend/src/renderer/i18n/ko.json)
- [frontend/src/renderer/i18n/pt-BR.json](frontend/src/renderer/i18n/pt-BR.json)
- [frontend/src/renderer/i18n/zh-CN.json](frontend/src/renderer/i18n/zh-CN.json)

</details>



## Purpose and Scope

This section details the implementation of internationalization (i18n) in the Agent Orchestrator codebase, focusing on the JSON resource files used for localization, conventions for translation keys, testing for coverage of translations, and the procedure to add a new locale. The implementation is primarily within the React renderer UI, enabling the desktop Electron app and related UI components to support multiple languages dynamically via JSON resource files.

---

## 5.8.1 i18n JSON Resources

### Structure

Internationalized strings are stored in JSON files under the path:

```
frontend/src/renderer/i18n/
```

Each supported locale has a separate JSON file named by the locale code (e.g., `en.json`, `zh-CN.json`, `fr.json`, `de.json`, `es.json`, `ko.json`, `pt-BR.json`, `ja.json`).

Each file comprises a flat key-value map of string identifiers to localized text:

```json
{
    "chat.startup.queuePlaceholder": "{{agent}} is starting. Messages send in order",
    "settings.coder11x.navLabel": "Coder",
    "home.getStarted": "Get started",
    ...
}
```

The keys follow a dot-separated namespace convention indicating context or UI area (more in the next section). Values are strings that may include Mustache-style placeholders like `{{agent}}` for runtime interpolation.

### Example Keys and Translations

For instance, the English `"en.json"` defines:

```json
"chat.startup.queuePlaceholder": "{{agent}} is starting. Messages send in order",
"settings.coder11x.navLabel": "Coder",
"settings.coder11x.templatesListLabel": "Templates on your Coder",
"home.getStarted": "Get started",
"common.close": "Close",
```

Corresponding French (`fr.json`) translates these keys:

```json
"chat.startup.queuePlaceholder": "{{agent}} démarre. Les messages sont envoyés dans l’ordre",
"settings.coder11x.navLabel": "Coder",
"home.getStarted": "Commencer",
"common.close": "Fermer",
```

Chinese Simplified (`zh-CN.json`) uses:

```json
"chat.startup.queuePlaceholder": "{{agent}} 正在启动. 消息将按顺序发送",
"settings.coder11x.navLabel": "Coder",
"home.getStarted": "开始使用",
"common.close": "关闭",
```

---

## 5.8.2 Key Naming Conventions

The translation keys conform to a consistent and descriptive namespace convention, structured as dot-separated tokens indicating the UI area or component. Common prefixes include:

| Prefix                   | Description                                                                                       |
|--------------------------|-------------------------------------------------------------------------------------------------|
| `chat.`                  | Chat workspace and related UI strings                                                           |
| `settings.`              | Configuration dialogs and settings panel                                                        |
| `settings.coder11x.`     | Nested under settings for the Coder integration                                                  |
| `activity.`              | Application activity states (e.g., active, idle)                                                 |
| `common.`                | Shared or generic UI strings like buttons and labels                                            |
| `home.`                  | Home screen or dashboard UI elements                                                            |
| `agentSelector.`         | UI for selecting and managing coding agents                                                     |
| `cloudCredential.`       | Control plane credential management dialogs                                                     |
| `markdownEditor.`        | Markdown formatting toolbar and editing UI                                                      |
| `cloud.lifecycle.`       | Cloud session lifecycle state descriptions                                                      |
| `board.empty.`           | Empty state messages for boards or task sessions                                                |
| `browser.`               | Embedded browser UI strings                                                                     |

This hierarchical key structure helps organize the i18n resources by feature/module, improves discoverability, and reduces key collisions.

---

## 5.8.3 Implementation and Data Flow

### Loading and Using Locales

The React renderer UI dynamically loads the appropriate JSON resource file based on the user's locale setting. This typically integrates with a localization library (such as `i18next` or similar), which is configured to:

- Load the base English keys (`en.json`) as the fallback
- Load additional locale files (e.g. `fr.json`, `zh-CN.json`)
- Perform runtime string lookups by translation keys, substituting placeholders as needed

The UI components request translated strings by calling a function that accepts the i18n key and an optional parameters object for substitutions.

---

### Runtime

1. **Locale Detection**: At app startup or user preference setting, the frontend selects an active locale.
2. **Resource Loading**: The JSON file for that locale is loaded into memory.
3. **String Lookup**: UI components call an i18n function (e.g., `t('key.path', {param: value})`) providing a key and interpolation object.
4. **Rendering**: The localized string with placeholders replaced is rendered in the UI.

This flow allows seamless switching of languages without rebuilding the app.

---

### Relevant Code Entities

- JSON resource files: `frontend/src/renderer/i18n/*.json`
- React renderer components calling localization functions (implied usage)
- Localization runtime (not directly visible in provided files, but typical in React apps)

---

### Mermaid Diagram: Natural Language Space to Code Entity Space (i18n resources)

```mermaid
graph LR
    NL["Natural Language Strings"]
    JSON_EN["frontend/src/renderer/i18n/en.json"]
    JSON_ZH["frontend/src/renderer/i18n/zh-CN.json"]
    JSON_FR["frontend/src/renderer/i18n/fr.json"]
    ReactUI["React UI Components"]
    i18nLib["Localization Library Runtime"]

    NL --> JSON_EN
    NL --> JSON_ZH
    NL --> JSON_FR
    JSON_EN --> i18nLib
    JSON_ZH --> i18nLib
    JSON_FR --> i18nLib
    i18nLib --> ReactUI
```

---

## 5.8.4 Coverage Tests

While no direct test code excerpts were provided for i18n coverage, best practices in this codebase would include:

- Automated tests verifying all keys in the base `en.json` file exist in other locale files (e.g., `zh-CN.json`, `fr.json`), alerting if any translations are missing or incomplete.
- UI tests ensuring that rendering a component with a locale selected leads to readable translations instead of fallback keys.
- Possibly snapshot tests or linting in CI pipelines for i18n resource consistency.

The presence of comprehensive JSON files for languages such as Chinese, French, German, Spanish, Korean, Portuguese-Brazilian, and Japanese indicates attention to multi-locale support quality.

---

## 5.8.5 Adding a New Locale

To add support for a new language or locale:

1. **Create a JSON Resource File**

   Under `frontend/src/renderer/i18n/`, add a new file named with the new locale code. For example, for Italian:

   ```
   frontend/src/renderer/i18n/it.json
   ```

2. **Populate Keys**

   Copy the full key set from `en.json` into the new file.

3. **Translate Values**

   Provide localized translations for each key. Must preserve placeholders like `{{variable}}`.

4. **Register Locale**

   Update localization runtime configuration (not shown in provided code) to include the new locale so it can be selected by users or detected.

5. **Test**

   Run coverage tests to ensure complete key mapping and perform UI verification.

---

## 5.8.6 Summary Table of Locale Files Provided

| Locale Code | File Path                                            | Status           |
|-------------|-----------------------------------------------------|------------------|
| English     | `frontend/src/renderer/i18n/en.json`                | Base reference   |
| Chinese (Simplified) | `frontend/src/renderer/i18n/zh-CN.json`               | Provided         |
| French      | `frontend/src/renderer/i18n/fr.json`                | Provided         |
| German      | `frontend/src/renderer/i18n/de.json`                | Provided         |
| Spanish     | `frontend/src/renderer/i18n/es.json`                | Provided         |
| Korean      | `frontend/src/renderer/i18n/ko.json`                | Provided         |
| Portuguese (Brazil) | `frontend/src/renderer/i18n/pt-BR.json`              | Provided         |
| Japanese    | `frontend/src/renderer/i18n/ja.json`                | Provided         |

---

## 5.8.7 Detailed Key Lookup Flow in the Renderer

```mermaid
flowchart TD
    UserLocale["User Locale Setting"]
    I18nLib["Localization Library"]
    LocaleFile["Locale JSON file (e.g., en.json, zh-CN.json)"]
    ReactComponent["Renderer React Component"]
    UIRendered["Localized UI String Rendered"]

    UserLocale -->|select locale| I18nLib
    I18nLib -->|load locale file| LocaleFile
    ReactComponent -->|call t('key', {params})| I18nLib
    I18nLib -->|lookup & interpolate| LocaleFile
    I18nLib -->|return localized string| ReactComponent
    ReactComponent --> UIRendered
```

---

This covers the internationalization design, resource structure, key naming conventions, runtime data flow, testing approach, and step-by-step guidance for adding new locales in the Orchestrator Inc agent-orchestrator codebase.

---

### Sources:

- `frontend/src/renderer/i18n/en.json:1-37`  
- `frontend/src/renderer/i18n/zh-CN.json:1-52`  
- `frontend/src/renderer/i18n/fr.json:1-50`  
- `frontend/src/renderer/i18n/de.json:1-52`  
- `frontend/src/renderer/i18n/es.json:1-52`  
- `frontend/src/renderer/i18n/ko.json:1-52`  
- `frontend/src/renderer/i18n/pt-BR.json:1-52`  
- `frontend/src/renderer/i18n/ja.json:1-52`

---

# Page: Shared Packages

# 6. Shared Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/renderer/components/SessionsBoardAdapters.tsx](frontend/src/renderer/components/SessionsBoardAdapters.tsx)
- [package.json](package.json)
- [packages/product-ui/src/SessionsBoardView.test.tsx](packages/product-ui/src/SessionsBoardView.test.tsx)
- [packages/product-ui/src/SessionsBoardView.tsx](packages/product-ui/src/SessionsBoardView.tsx)

</details>



This section provides a high-level overview of the primary shared packages within the Orchestrator.inc monorepo. These packages offer reusable components and utilities that are leveraged across the desktop Electron app, backend systems, mobile companion app, and cloud integrations. This page introduces the purpose and relationships of four key shared packages:

- `product-ui`
- `cloud-client`
- `mobile`
- `ao` binary wrappers

For detailed information and implementation specifics, please refer to the child pages linked at the end of each package overview.

---

## 6.1 product-ui: Design Components for Desktop Renderer

The `product-ui` package supplies a comprehensive set of presentational React components and UI utilities designed to be shared primarily by the desktop renderer application. It focuses on the Orchestrator's core user interface constructs such as session boards, session inspectors, project views, icons, and models used throughout the UI.

### Key Characteristics
- Implements React components like `SessionsBoardGridView`, which arranges sessions into Kanban-style lanes with advanced sorting and status presentations.
- Provides iconography and presentation utilities related to session lifecycle, status visualization, and user avatars.
- Exports types like `BoardSessionPresentation` to structure the session data shaping UI elements.
- Supports animations and interactive components using packages like `motion/react`.
- Acts as a foundational design layer enabling consistent UI presentation across desktop views.

The package is designed with composability and flexibility, allowing adaptors to transform backend or workspace session data into UI-ready presentation formats (`toBoardSessionPresentation` in frontend code). This separation maintains a clean boundary between data and visuals.

For in-depth coverage of design components and usage patterns, see child page **6.1 product-ui Design Components**.

```mermaid
%% Diagram: product-ui Components and Related Entities
graph TD
  PUI[product-ui Package]
  SBV[SessionsBoardGridView Component]
  BSP[BoardSessionPresentation Type]
  Icons[Icon Components]
  Utils[UI Utilities (e.g. session-presentation)]
  Adaptors[Session Data Adaptor (frontend/src/renderer/components/SessionsBoardAdapters.tsx)]
  
  PUI --> SBV
  PUI --> BSP
  PUI --> Icons
  PUI --> Utils
  Adaptors -- transforms --> BSP
  SBV -- renders --> BSP
  SBV -- uses --> Icons
  SBV -- utilizes --> Utils
```

Sources:  
- `packages/product-ui/src/SessionsBoardView.tsx` [1-212]()  
- `frontend/src/renderer/components/SessionsBoardAdapters.tsx` [1-204]()  

---

## 6.2 cloud-client: Client for Cloud Control Plane Integration

The `cloud-client` package is a shared client library designed to interface with the optional Orchestrator.inc cloud control plane service. It provides generated API clients, types, and helpers that allow the desktop and other clients to authenticate, manage sessions, credentials, and interact with remote cloud resources and workers.

Key purposes include:
- Handling OpenAPI-generated TypeScript client code for the cloud backend HTTP APIs.
- Facilitating session synchronization and cloud credential usage transparently within the UI.
- Supporting integration workflows that depend on cloud-hosted control planes, including authentication (e.g., WorkOS), project orchestration, and remote worker coordination.

This package plays a critical role in bridging the standalone desktop app with the remote cloud environment when the control plane is active.

For detailed technical specifics, refer to child page **7.2 Cloud Client & Desktop Integration** (not repeated here to keep focus on shared packages overview).

Sources:  
- `package.json` scripts mention `cloud-client` handling codegen, type checks, tests, and builds [1-23]()

---

## 6.3 mobile: Mobile Companion Application

The `mobile` package provides the Expo React Native application targeting mobile platforms. It acts as an adjunct companion to the desktop and daemon, enabling operations such as:

- Pairing with the local LAN daemon listener for live session updates.
- Providing UI screens for boards, chat, terminal sessions, and settings.
- Handling telemetry and configuration remotely from mobile devices.
  
This package is critical for users who require access and control of Orchestrator.inc functionality on-the-go, maintaining session continuity and terminal access from mobile UI components.

It leverages React Native and shares certain UI concepts with `product-ui` but tailors components and UX patterns optimized for mobile devices.

For implementation details and UX flow, see child page **6.2 Mobile Companion App**.

Sources:  
- Overall repo layout and child page pointer (no explicit source for mobile package code given here, but implied by TOC and structure).

---

## 6.4 ao: Binary Wrappers and CLI Utilities

The `ao` binaries represent the command-line interface and daemon wrapper tooling that interface with the backend Go daemon, manage lifecycle commands, and provide local CLI operations. These include:

- Cobra CLI commands implementing `start`, `stop`, `status`, session management, project workflows, review processes, browser automation, and other utility commands.
- Test suites for containerized environments ensuring operational correctness.
- Integration with backend HTTP APIs and local environment signals.

This package is essential for users and developers needing direct programmatic and shell access to orchestrator functions beyond GUI interactions.

While tightly coupled with backend daemon components, the CLI workflows are exposed through this shared package as command entry points and helpers.

Sources:  
- Mentioned in the main repo README and `package.json` scripts  
- Referenced in backend CLI section of the ToC  
- CLI implementation details are covered in section 2.8 and not detailed here explicitly.

---

## Relationships and Integration between Shared Packages

The four shared packages maintain clear roles but are tightly integrated to form a cohesive full-stack solution.

```mermaid
%% Diagram: Shared Packages Integration in Orchestrator.inc
graph LR
  DesktopApp[Electron Desktop App]
  ProductUI[product-ui]
  BackendDaemon[Go Backend Daemon]
  AOCLI[ao CLI & Binary Wrappers]
  CloudClient[cloud-client]
  CloudControlPlane[AO Cloud Control Plane]
  MobileApp[mobile Expo App]

  DesktopApp --> ProductUI
  DesktopApp --> CloudClient
  DesktopApp --> BackendDaemon
  BackendDaemon --> AOCLI
  AOCLI --> BackendDaemon
  DesktopApp --> AOCLI
  DesktopApp <-- LocalLAN --> MobileApp
  MobileApp --> BackendDaemon
  DesktopApp <--> CloudControlPlane
  CloudClient --> CloudControlPlane
```

- `product-ui` is the foundational React component library fed by session and project data surfaced from the backend or via cloud.
- The `cloud-client` empowers cloud interaction functionalities in the desktop and possibly mobile apps.
- The `ao` CLI bridges terminal and developer-oriented workflows with the daemon.
- The `mobile` app provides remote access and controls, bridging to backend daemon over local network or cloud.

This layout ensures modularity and separation of concerns while enabling fluid interoperation across desktop, server, and mobile environments.

---

## Summary

- **product-ui:** A design system and component library shared primarily by desktop renderer UI for session boards, inspectors, and core visual elements.
- **cloud-client:** The TypeScript client to interact with the optional cloud control plane for remote orchestration and credential management.
- **mobile:** A React Native Expo app providing a mobile companion experience integrating with the local daemon or cloud backends.
- **ao:** CLI commands and binary wrappers managing daemon lifecycle, session orchestration, and local development tasks.

For detailed technical documentation, implementations, and API references, consult the specific child pages:

- [product-ui Design Components](#6.1)  
- [Mobile Companion App](#6.2)

--- 

Sources:  
- `packages/product-ui/src/SessionsBoardView.tsx` [1-212]()  
- `frontend/src/renderer/components/SessionsBoardAdapters.tsx` [1-204]()  
- `package.json` [1-23]()

---

# Page: product-ui Design Components

# product-ui Design Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/renderer/components/CreateProjectAgentSheet.test.tsx](frontend/src/renderer/components/CreateProjectAgentSheet.test.tsx)
- [frontend/src/renderer/components/CreateProjectAgentSheet.tsx](frontend/src/renderer/components/CreateProjectAgentSheet.tsx)
- [frontend/src/renderer/components/IntakeFields.tsx](frontend/src/renderer/components/IntakeFields.tsx)
- [frontend/src/renderer/components/ProjectSettingsForm.test.tsx](frontend/src/renderer/components/ProjectSettingsForm.test.tsx)
- [frontend/src/renderer/components/ProjectSettingsForm.tsx](frontend/src/renderer/components/ProjectSettingsForm.tsx)
- [frontend/src/renderer/components/SessionInspector.test.tsx](frontend/src/renderer/components/SessionInspector.test.tsx)
- [frontend/src/renderer/components/SessionInspector.tsx](frontend/src/renderer/components/SessionInspector.tsx)
- [frontend/src/renderer/components/SessionsBoardAdapters.tsx](frontend/src/renderer/components/SessionsBoardAdapters.tsx)
- [frontend/src/renderer/components/SettingsDialog.integration.test.tsx](frontend/src/renderer/components/SettingsDialog.integration.test.tsx)
- [frontend/src/renderer/lib/agent-select-options.test.ts](frontend/src/renderer/lib/agent-select-options.test.ts)
- [frontend/src/renderer/lib/agent-select-options.ts](frontend/src/renderer/lib/agent-select-options.ts)
- [packages/product-ui/README.md](packages/product-ui/README.md)
- [packages/product-ui/src/ProjectViews.test.tsx](packages/product-ui/src/ProjectViews.test.tsx)
- [packages/product-ui/src/ProjectViews.tsx](packages/product-ui/src/ProjectViews.tsx)
- [packages/product-ui/src/SessionInspectorView.test.tsx](packages/product-ui/src/SessionInspectorView.test.tsx)
- [packages/product-ui/src/SessionInspectorView.tsx](packages/product-ui/src/SessionInspectorView.tsx)
- [packages/product-ui/src/SessionsBoardView.test.tsx](packages/product-ui/src/SessionsBoardView.test.tsx)
- [packages/product-ui/src/SessionsBoardView.tsx](packages/product-ui/src/SessionsBoardView.tsx)
- [packages/product-ui/src/project-models.ts](packages/product-ui/src/project-models.ts)

</details>



## Purpose and Scope

This page documents the architecture, implementation, and data flow of `packages/product-ui`, the centralized presentational design package for Orchestrator.inc. The `product-ui` package supplies pure, framework-agnostic React view components, state models, and design tokens. These components are consumed by desktop adapters in `frontend/src/renderer` (such as `SessionsBoardView`, `SessionInspectorView`, and `ProjectViews`) and the mobile companion app, separating pure rendering logic from Electron/IPC data layers, React Query caches, and daemon RPC states.

Sources: [packages/product-ui/src/SessionsBoardView.tsx:1-212](), [frontend/src/renderer/components/SessionInspector.tsx:1-45]()

---

## 1. Package Monorepo Architecture & Rendering Boundary

The codebase separates pure presentational UI components from stateful data-fetching logic. `packages/product-ui` contains components that accept immutable view models, callback props, and layout configurations. The desktop renderer wraps these components with state stores, React Query hooks, and bridge APIs.

```mermaid
graph TD
    DataLayer["ReactQueryCache_OrStateStore"] -->|WorkspaceSession_Or_ProjectConfig| RendererAdapter["RendererAdapter_Or_Component"]
    RendererAdapter -->|BoardSessionPresentation_Or_InspectorTab| ProductUI["packages_product-ui_ViewComponents"]
    ProductUI -->|UserEvents_Or_Callbacks| RendererAdapter
    RendererAdapter -->|DaemonRPC_Or_IPC_Calls| GoDaemon["Go_Daemon_HTTP_API"]

    subgraph "Code Entity Space"
        DataLayer
        RendererAdapter
        ProductUI
    end
    
    subgraph "System Boundary"
        GoDaemon
    end
```
*Figure 1: Architectural boundary bridging data-fetching renderer adapters to pure `product-ui` views.*

Sources: [frontend/src/renderer/components/SessionInspector.tsx:1-60](), [frontend/src/renderer/components/SessionsBoardAdapters.tsx:44-84]()

---

## 2. Sessions Board & Kanban Grid Presentation

The Kanban board UI is structured around `SessionsBoardGridView` and supporting card view components defined in `packages/product-ui`. 

### Kanban Layout and Grid Logic
`SessionsBoardGridView` accepts a collection of columns and session presentation objects (`BoardSessionPresentation`), sorting sessions within each column by attention priority and last updated timestamp [packages/product-ui/src/SessionsBoardView.tsx:135-188](). Empty columns continue to render to prevent layout collapse across the four-column grid [packages/product-ui/src/SessionsBoardView.tsx:135-170]().

The desktop adapter `toBoardSessionPresentation` maps backend domain sessions (`WorkspaceSession`) into the presentational `BoardSessionPresentation` expected by `product-ui` [frontend/src/renderer/components/SessionsBoardAdapters.tsx:44-84]().

```mermaid
graph TD
    WorkspaceSession["WorkspaceSession_Domain_Model"] -->|toBoardSessionPresentation| BoardSessionPresentation["BoardSessionPresentation_View_Model"]
    BoardSessionPresentation -->|SessionsBoardGridView| KanbanGrid["SessionsBoardGridView"]
    KanbanGrid -->|byColumn_Map| BoardColumnView["BoardColumnView_Lanes"]
    BoardColumnView -->|renderSessionCard| DesktopSessionCard["DesktopSessionCard_Adapter"]

    subgraph "Natural Language Space to Code Entity Space"
        WorkspaceSession
        toBoardSessionPresentation["toBoardSessionPresentation()"]
        BoardSessionPresentation
        SessionsBoardGridView["SessionsBoardGridView()"]
        BoardColumnView["BoardColumnView()"]
        DesktopSessionCard["DesktopSessionCard()"]
    end
```
*Figure 2: Data flow mapping domain sessions to Kanban board grid components.*

Sources: [packages/product-ui/src/SessionsBoardView.tsx:35-212](), [frontend/src/renderer/components/SessionsBoardAdapters.tsx:44-118]()

---

## 3. Session Inspector & Tabbed Rail Component

The session inspector (`SessionInspectorView.tsx`) provides a responsive, tabbed rail adjacent to the terminal workspace [packages/product-ui/src/SessionInspectorView.tsx:25-39](). 

### Shell View & Tab Management
`SessionInspectorShellView` manages four primary inspector tabs:
1. `summary`: Execution context, PR cards, and timeline events [packages/product-ui/src/SessionInspectorView.tsx:25]().
2. `reviews`: Review groups, comments, and action buttons [packages/product-ui/src/SessionInspectorView.tsx:25]().
3. `browser`: Agent browser runtime and annotation stream [packages/product-ui/src/SessionInspectorView.tsx:25]().
4. `files`: File explorer and change diffs [packages/product-ui/src/SessionInspectorView.tsx:25]().

Keyboard navigation (`ArrowLeft`, `ArrowRight`, `Home`, `End`) is fully integrated into the tablist component to support accessibility mandates [packages/product-ui/src/SessionInspectorView.tsx:84-108]().

```mermaid
graph TD
    SessionInspector["SessionInspector.tsx"] -->|useQuery_Or_Hooks| SessionInspectorShellView["SessionInspectorShellView"]
    SessionInspectorShellView -->|summary_View| InspectorSummary["InspectorSummaryView"]
    SessionInspectorShellView -->|reviews_View| InspectorReviews["InspectorReviewsView"]
    SessionInspectorShellView -->|browser_View| BrowserPanel["BrowserPanelView"]
    SessionInspectorShellView -->|files_View| FilesHost["FilesTopbarHostContext"]

    subgraph "Code Entity Space"
        SessionInspector["SessionInspector()"]
        SessionInspectorShellView["SessionInspectorShellView()"]
        InspectorSummary["InspectorActivityTimelineView()"]
        InspectorReviews["InspectorReviewsView()"]
        BrowserPanel["BrowserPanelView()"]
    end
```
*Figure 3: Component hierarchy for the session inspector rail.*

Sources: [frontend/src/renderer/components/SessionInspector.tsx:1-181](), [packages/product-ui/src/SessionInspectorView.tsx:25-201]()

---

## 4. Project Setup & Configuration Views

Project creation and configuration are mediated via views in `product-ui` (`ProjectSetupFormView`, `ProjectSetupHeaderView`) and instantiated by renderer components such as `CreateProjectAgentSheet` and `ProjectSettingsForm` [frontend/src/renderer/components/CreateProjectAgentSheet.tsx:1-5](), [frontend/src/renderer/components/ProjectSettingsForm.tsx:23-65]().

### Agent Selection and Readiness Validation
`CreateProjectAgentSheet` queries agent readiness via `useAgentReadinessQuery`, filtering launchable and authorized agents for project initialization [frontend/src/renderer/components/CreateProjectAgentSheet.tsx:138-160](). It handles error states corresponding to repository roots, bare repositories, and git setup failures [frontend/src/renderer/components/CreateProjectAgentSheet.tsx:72-108]().

Sources: [frontend/src/renderer/components/CreateProjectAgentSheet.tsx:1-176](), [frontend/src/renderer/components/ProjectSettingsForm.tsx:1-121]()

---

## 5. Icons, Models, and Design Tokens

The `product-ui` package exports standardized design assets to maintain visual consistency across platforms:
- **Icons**: Shared SVG icon wrappers (`BotIcon`, `GitPullRequestIcon`, `ChevronIcon`, `LoaderCircleIcon`) [packages/product-ui/src/icons.ts]().
- **Domain Models**: TypeScript interfaces defining kanban columns (`KanbanColumn`), session states (`SessionStatus`), and review metadata [packages/product-ui/src/session-models.ts]().
- **Tokens**: Tailwind CSS tokens for sizing, spacing, and semantic tone palettes.

Sources: [packages/product-ui/src/icons.ts](), [packages/product-ui/src/session-models.ts]()

---

# Page: Mobile Companion App

# Mobile Companion App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/adapters/chatdriver/claudeacp/checkpoint.go](backend/internal/adapters/chatdriver/claudeacp/checkpoint.go)
- [backend/internal/adapters/chatdriver/claudeacp/checkpoint_test.go](backend/internal/adapters/chatdriver/claudeacp/checkpoint_test.go)
- [backend/internal/adapters/chatdriver/claudeacp/reconnect_test.go](backend/internal/adapters/chatdriver/claudeacp/reconnect_test.go)
- [backend/internal/httpd/auth.go](backend/internal/httpd/auth.go)
- [backend/internal/httpd/auth_test.go](backend/internal/httpd/auth_test.go)
- [backend/internal/httpd/controllers/mobile.go](backend/internal/httpd/controllers/mobile.go)
- [backend/internal/httpd/controllers/mobile_concurrency_test.go](backend/internal/httpd/controllers/mobile_concurrency_test.go)
- [backend/internal/httpd/controllers/mobile_test.go](backend/internal/httpd/controllers/mobile_test.go)
- [backend/internal/httpd/lan_listener.go](backend/internal/httpd/lan_listener.go)
- [backend/internal/httpd/lan_listener_test.go](backend/internal/httpd/lan_listener_test.go)
- [backend/internal/httpd/lan_shutdown_test.go](backend/internal/httpd/lan_shutdown_test.go)
- [backend/internal/mobilebridge/config.go](backend/internal/mobilebridge/config.go)
- [packages/mobile/README.md](packages/mobile/README.md)
- [packages/mobile/app.config.js](packages/mobile/app.config.js)
- [packages/mobile/app.json](packages/mobile/app.json)
- [packages/mobile/app/(tabs)/index.tsx](packages/mobile/app/(tabs)/index.tsx)
- [packages/mobile/app/(tabs)/projects.tsx](packages/mobile/app/(tabs)/projects.tsx)
- [packages/mobile/app/(tabs)/prs.tsx](packages/mobile/app/(tabs)/prs.tsx)
- [packages/mobile/app/_layout.tsx](packages/mobile/app/_layout.tsx)
- [packages/mobile/app/notifications.tsx](packages/mobile/app/notifications.tsx)
- [packages/mobile/app/pair.tsx](packages/mobile/app/pair.tsx)
- [packages/mobile/app/session/[id].tsx](packages/mobile/app/session/[id].tsx)
- [packages/mobile/app/settings.tsx](packages/mobile/app/settings.tsx)
- [packages/mobile/app/sheets/chat-settings.tsx](packages/mobile/app/sheets/chat-settings.tsx)
- [packages/mobile/app/sheets/connect.tsx](packages/mobile/app/sheets/connect.tsx)
- [packages/mobile/app/spawn.tsx](packages/mobile/app/spawn.tsx)
- [packages/mobile/assets/AO.icon/icon.json](packages/mobile/assets/AO.icon/icon.json)
- [packages/mobile/assets/android-icon-foreground.png](packages/mobile/assets/android-icon-foreground.png)
- [packages/mobile/assets/android-icon-monochrome.png](packages/mobile/assets/android-icon-monochrome.png)
- [packages/mobile/assets/favicon.png](packages/mobile/assets/favicon.png)
- [packages/mobile/assets/icon.png](packages/mobile/assets/icon.png)
- [packages/mobile/assets/splash-icon.png](packages/mobile/assets/splash-icon.png)
- [packages/mobile/fingerprint.config.js](packages/mobile/fingerprint.config.js)
- [packages/mobile/lib/ManualConnectSheet.tsx](packages/mobile/lib/ManualConnectSheet.tsx)
- [packages/mobile/lib/ModelPickerSheet.tsx](packages/mobile/lib/ModelPickerSheet.tsx)
- [packages/mobile/lib/UnpairedState.tsx](packages/mobile/lib/UnpairedState.tsx)
- [packages/mobile/lib/agentsView.test.ts](packages/mobile/lib/agentsView.test.ts)
- [packages/mobile/lib/agentsView.ts](packages/mobile/lib/agentsView.ts)
- [packages/mobile/lib/android-compatibility.source.test.ts](packages/mobile/lib/android-compatibility.source.test.ts)
- [packages/mobile/lib/api.ts](packages/mobile/lib/api.ts)
- [packages/mobile/lib/chat/ChatSessionScreen.source.test.ts](packages/mobile/lib/chat/ChatSessionScreen.source.test.ts)
- [packages/mobile/lib/chat/ChatSessionScreen.tsx](packages/mobile/lib/chat/ChatSessionScreen.tsx)
- [packages/mobile/lib/chat/ChatSettingsModal.android.source.test.ts](packages/mobile/lib/chat/ChatSettingsModal.android.source.test.ts)
- [packages/mobile/lib/chat/ChatSettingsModal.android.test.tsx](packages/mobile/lib/chat/ChatSettingsModal.android.test.tsx)
- [packages/mobile/lib/chat/ChatSettingsModal.android.tsx](packages/mobile/lib/chat/ChatSettingsModal.android.tsx)
- [packages/mobile/lib/chat/ChatSettingsModal.tsx](packages/mobile/lib/chat/ChatSettingsModal.tsx)
- [packages/mobile/lib/chat/ConversationActionsSheet.tsx](packages/mobile/lib/chat/ConversationActionsSheet.tsx)
- [packages/mobile/lib/chat/api.ts](packages/mobile/lib/chat/api.ts)
- [packages/mobile/lib/chat/autoResume.test.ts](packages/mobile/lib/chat/autoResume.test.ts)
- [packages/mobile/lib/chat/autoResume.ts](packages/mobile/lib/chat/autoResume.ts)
- [packages/mobile/lib/chat/chatSheetRegistry.ts](packages/mobile/lib/chat/chatSheetRegistry.ts)
- [packages/mobile/lib/chat/turnSettingsModel.test.ts](packages/mobile/lib/chat/turnSettingsModel.test.ts)
- [packages/mobile/lib/chat/turnSettingsModel.ts](packages/mobile/lib/chat/turnSettingsModel.ts)
- [packages/mobile/lib/chatModeApi.test.ts](packages/mobile/lib/chatModeApi.test.ts)
- [packages/mobile/lib/configLoading.test.ts](packages/mobile/lib/configLoading.test.ts)
- [packages/mobile/lib/configLoading.ts](packages/mobile/lib/configLoading.ts)
- [packages/mobile/lib/connectRuntime.test.ts](packages/mobile/lib/connectRuntime.test.ts)
- [packages/mobile/lib/connectRuntime.ts](packages/mobile/lib/connectRuntime.ts)
- [packages/mobile/lib/connectionError.test.ts](packages/mobile/lib/connectionError.test.ts)
- [packages/mobile/lib/connectionError.ts](packages/mobile/lib/connectionError.ts)
- [packages/mobile/lib/desktopStatus.test.ts](packages/mobile/lib/desktopStatus.test.ts)
- [packages/mobile/lib/desktopStatus.ts](packages/mobile/lib/desktopStatus.ts)
- [packages/mobile/lib/icons.tsx](packages/mobile/lib/icons.tsx)
- [packages/mobile/lib/projectFilter.test.ts](packages/mobile/lib/projectFilter.test.ts)
- [packages/mobile/lib/projectFilter.ts](packages/mobile/lib/projectFilter.ts)
- [packages/mobile/lib/session/TerminalSessionScreen.tsx](packages/mobile/lib/session/TerminalSessionScreen.tsx)
- [packages/mobile/lib/session/interfaceTransition.test.ts](packages/mobile/lib/session/interfaceTransition.test.ts)
- [packages/mobile/lib/session/interfaceTransition.ts](packages/mobile/lib/session/interfaceTransition.ts)
- [packages/mobile/lib/session/sessionLookup.ts](packages/mobile/lib/session/sessionLookup.ts)
- [packages/mobile/lib/session/sessionRoute.test.ts](packages/mobile/lib/session/sessionRoute.test.ts)
- [packages/mobile/lib/session/sessionRoute.ts](packages/mobile/lib/session/sessionRoute.ts)
- [packages/mobile/lib/session/useInterfaceTransition.ts](packages/mobile/lib/session/useInterfaceTransition.ts)
- [packages/mobile/lib/settings-density.source.test.ts](packages/mobile/lib/settings-density.source.test.ts)
- [packages/mobile/lib/spawn-composer-controls.android.tsx](packages/mobile/lib/spawn-composer-controls.android.tsx)
- [packages/mobile/lib/spawn-composer-controls.ios.source.test.ts](packages/mobile/lib/spawn-composer-controls.ios.source.test.ts)
- [packages/mobile/lib/spawn-composer-controls.ios.tsx](packages/mobile/lib/spawn-composer-controls.ios.tsx)
- [packages/mobile/lib/spawn-composer-controls.types.ts](packages/mobile/lib/spawn-composer-controls.types.ts)
- [packages/mobile/lib/spawn.source.test.ts](packages/mobile/lib/spawn.source.test.ts)
- [packages/mobile/lib/staleTunnel.test.ts](packages/mobile/lib/staleTunnel.test.ts)
- [packages/mobile/lib/staleTunnel.ts](packages/mobile/lib/staleTunnel.ts)
- [packages/mobile/lib/store.tsx](packages/mobile/lib/store.tsx)
- [packages/mobile/lib/telemetry/events.ts](packages/mobile/lib/telemetry/events.ts)
- [packages/mobile/lib/telemetry/rateLimit.test.ts](packages/mobile/lib/telemetry/rateLimit.test.ts)
- [packages/mobile/lib/telemetry/rateLimit.ts](packages/mobile/lib/telemetry/rateLimit.ts)
- [packages/mobile/lib/telemetry/runtime.ts](packages/mobile/lib/telemetry/runtime.ts)
- [packages/mobile/lib/telemetry/sanitize.test.ts](packages/mobile/lib/telemetry/sanitize.test.ts)
- [packages/mobile/lib/telemetry/telemetry.test.ts](packages/mobile/lib/telemetry/telemetry.test.ts)
- [packages/mobile/lib/telemetry/telemetry.ts](packages/mobile/lib/telemetry/telemetry.ts)
- [packages/mobile/lib/ui.tsx](packages/mobile/lib/ui.tsx)
- [packages/mobile/lib/useBoardFailure.ts](packages/mobile/lib/useBoardFailure.ts)
- [packages/mobile/lib/worker-board-list.tsx](packages/mobile/lib/worker-board-list.tsx)
- [packages/mobile/package-lock.json](packages/mobile/package-lock.json)
- [packages/mobile/package.json](packages/mobile/package.json)
- [packages/mobile/scripts/generate-icons.sh](packages/mobile/scripts/generate-icons.sh)

</details>



The mobile companion app (`@agent-orchestrator/mobile`) is an Expo application built with `expo-router` that acts as a thin supervisor for Agent Orchestrator running on a host computer `[packages/mobile/README.md:1-8](), [packages/mobile/package.json:1-16]()`. It never executes coding agents locally; instead, it connects to the desktop daemon over a local area network (LAN) or secure endpoint, rendering boards, chat conversations, live terminal sessions, and project telemetry `[packages/mobile/README.md:25-48]()`.

---

## 1. Architecture & Pairing with LAN Listener

The mobile app reaches the desktop daemon via an opt-in LAN listener (`MobileLAN`) managed by the backend daemon `[packages/mobile/README.md:25-32](), [backend/internal/httpd/lan_listener_test.go:73-87]()`. By default, the daemon binds to loopback (`127.0.0.1:3001`), which is inaccessible to mobile devices. When **Connect Mobile** is enabled in the desktop application, a secondary LAN listener (default port `3011`) binds to `0.0.0.0`, protecting endpoints with a rotating bearer token hash `[packages/mobile/README.md:28-31](), [backend/internal/httpd/lan_listener_test.go:73-87]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      Phone["Mobile Phone App"]
      Desktop["Desktop Daemon Host"]
      LAN["Local Network Bridge"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      MobileApp["packages/mobile/app.json"]
      LANManager["backend/internal/httpd/lan_listener.go"]
      MobileCtrl["backend/internal/httpd/controllers/mobile.go"]
      Store["packages/mobile/lib/store.tsx"]
    end

    Phone -->|"Scans QR Code"| MobileApp
    Desktop -->|"Spawns"| LANManager
    LANManager -->|"Exposes"| MobileCtrl
    MobileCtrl -->|"Polls Sessions"| Store

    style Phone fill:#fff,stroke:#000,stroke-width:1px
    style Desktop fill:#fff,stroke:#000,stroke-width:1px
    style LAN fill:#fff,stroke:#000,stroke-width:1px
    style MobileApp fill:#fff,stroke:#000,stroke-width:1px
    style LANManager fill:#fff,stroke:#000,stroke-width:1px
    style MobileCtrl fill:#fff,stroke:#000,stroke-width:1px
    style Store fill:#fff,stroke:#000,stroke-width:1px
```

*Sources: `packages/mobile/README.md:25-48](), [backend/internal/httpd/lan_listener_test.go:73-102]()`*

The Expo app is configured via `app.json`, declaring native permissions for local network usage, camera scanning (for pairing QR codes), document pickers, speech recognition, and secure storage `[packages/mobile/app.json:43-112]()`.

---

## 2. State Management & API Client

State across the mobile app is coordinated through a React context provider (`useApp`) defined in `packages/mobile/lib/store.tsx` `[packages/mobile/lib/store.tsx:77-146]()`. The store handles endpoint discovery, reconnection strategies, active project filters, and periodic polling of dashboard sessions and orchestrators `[packages/mobile/lib/store.tsx:80-144]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      StateSync["App State Synchronization"]
      SessionPoll["Periodic REST Polling"]
      ErrorRecovery["Connection Recovery"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      StoreCtx["packages/mobile/lib/store.tsx:AppContext"]
      GetSessions["packages/mobile/lib/api.ts:getSessions"]
      ApiConfig["packages/mobile/lib/config.ts"]
      ConnError["packages/mobile/lib/connectionError.ts"]
    end

    StateSync -->|"Consumes"| StoreCtx
    StoreCtx -->|"Invokes"| GetSessions
    GetSessions -->|"Relies on"| ApiConfig
    GetSessions -->|"Reports to"| ConnError

    style StateSync fill:#fff,stroke:#000,stroke-width:1px
    style SessionPoll fill:#fff,stroke:#000,stroke-width:1px
    style ErrorRecovery fill:#fff,stroke:#000,stroke-width:1px
    style StoreCtx fill:#fff,stroke:#000,stroke-width:1px
    style GetSessions fill:#fff,stroke:#000,stroke-width:1px
    style ApiConfig fill:#fff,stroke:#000,stroke-width:1px
    style ConnError fill:#fff,stroke:#000,stroke-width:1px
```

*Sources: `packages/mobile/lib/store.tsx:77-146](), [packages/mobile/lib/api.ts:1-51]()`*

### Kanban Lifecycle Grouping
Sessions are mapped onto server-authoritative delivery stages defined by `KANBAN_COLUMNS`:
```typescript
export const KANBAN_COLUMNS = ["building", "validating", "needs_review", "ready", "archive"] as const;
```
*Sources: `packages/mobile/lib/api.ts:46-51()`*

---

## 3. Boards, Task Spawning & Navigation

The primary interface provides board views, pull request summaries, and a chat-first task creation flow via `packages/mobile/app/spawn.tsx` `[packages/mobile/README.md:3-8](), [packages/mobile/app/spawn.tsx:40-77]()`.

The spawn modal handles:
- Project selection (`resolveSpawnProject` in `packages/mobile/lib/projectFilter.ts`) `[packages/mobile/app/spawn.tsx:100-110]()`.
- Agent catalog fetching (`getAgents` from `packages/mobile/lib/api.ts`) `[packages/mobile/app/spawn.tsx:115-125]()`.
- Voice dictation integration (`useVoiceInput`) appending transcripts to prompt state `[packages/mobile/app/spawn.tsx:84-86]()`.
- File attachment parsing and upload configuration `[packages/mobile/app/spawn.tsx:63-66]()`.

---

## 4. Chat & Terminal Session Screens

When a user opens a session via `packages/mobile/app/session/[id].tsx`, the route router inspects the session mode (`chat` or `tui`) and renders the appropriate screen component `[packages/mobile/app/session/[id].tsx:29-32](), [packages/mobile/app/session/[id].tsx:120-126]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      SessionRoute["Mobile Session Route"]
      ChatMode["Chat Interface"]
      TerminalMode["Terminal TUI Interface"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      RouteFile["packages/mobile/app/session/[id].tsx"]
      ChatScr["packages/mobile/lib/chat/ChatSessionScreen.tsx"]
      TermScr["packages/mobile/lib/session/TerminalSessionScreen.tsx"]
      Mux["packages/mobile/lib/mux.ts"]
    end

    RouteFile -->|"Evaluates Mode"| ChatScr
    RouteFile -->|"Evaluates Mode"| TermScr
    TermScr -->|"Attaches PTY"| Mux

    style SessionRoute fill:#fff,stroke:#000,stroke-width:1px
    style ChatMode fill:#fff,stroke:#000,stroke-width:1px
    style TerminalMode fill:#fff,stroke:#000,stroke-width:1px
    style RouteFile fill:#fff,stroke:#000,stroke-width:1px
    style ChatScr fill:#fff,stroke:#000,stroke-width:1px
    style TermScr fill:#fff,stroke:#000,stroke-width:1px
    style Mux fill:#fff,stroke:#000,stroke-width:1px
```

*Sources: `packages/mobile/app/session/[id].tsx:29-126](), [packages/mobile/lib/chat/ChatSessionScreen.tsx:78-95](), [packages/mobile/lib/session/TerminalSessionScreen.tsx:1-16]()`*

### Chat Session Screen (`ChatSessionScreen`)
`ChatSessionScreen` manages conversation histories, streaming activity indicators, banners (quota warnings, re-auth prompts, MCP alerts), and keyboard avoidance behavior through `react-native-keyboard-controller` `[packages/mobile/lib/chat/ChatSessionScreen.tsx:78-133]()`.

### Terminal Session Screen (`TerminalSessionScreen`)
`TerminalSessionScreen` integrates `@fressh/react-native-xtermjs-webview` to provide a fully interactive terminal connected via WebSocket/PTY multiplexing (`MuxClient`) `[packages/mobile/lib/session/TerminalSessionScreen.tsx:1-16]()`. It includes injected JavaScript handlers (`TERMINAL_ENHANCE_JS`) to normalize touch-scrolling and grid dimension reporting `[packages/mobile/lib/session/TerminalSessionScreen.tsx:69-114]()`.

---

## 5. Settings, Telemetry & Native Integrations

The settings interface (`packages/mobile/app/settings.tsx`) controls host pairing, connection credentials, theme selection, and debug logging. 

- **Telemetry:** Built-in telemetry tracking is handled via `posthog-react-native` and runtime wrappers in `packages/mobile/lib/telemetry/runtime.ts` `[packages/mobile/package.json:50](), [packages/mobile/lib/store.tsx:48-49]()`.
- **Notifications:** Configured using `expo-notifications` for push alerts originating from PR updates, CI failures, or agent reviews `[packages/mobile/app.json:107-111](), [packages/mobile/package.json:40]()`.

*Sources: `packages/mobile/app.json:107-112](), [packages/mobile/package.json:50](), [packages/mobile/lib/store.tsx:48-49]()`*

---

# Page: AO Cloud

# AO Cloud

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/optional-private-submodule.yml](.github/workflows/optional-private-submodule.yml)
- [.gitmodules](.gitmodules)
- [cloud/.env.example](cloud/.env.example)
- [cloud/README.md](cloud/README.md)
- [cloud/cmd/ao-cloud/main.go](cloud/cmd/ao-cloud/main.go)
- [cloud/docs/deployment.md](cloud/docs/deployment.md)
- [cloud/go.mod](cloud/go.mod)
- [cloud/internal/auth/auth.go](cloud/internal/auth/auth.go)
- [cloud/internal/auth/workos_identity_test.go](cloud/internal/auth/workos_identity_test.go)
- [cloud/internal/auth/workos_profile.go](cloud/internal/auth/workos_profile.go)
- [cloud/internal/config/config.go](cloud/internal/config/config.go)
- [cloud/internal/config/workos_test.go](cloud/internal/config/workos_test.go)
- [cloud/scripts/workos-copy-environment.py](cloud/scripts/workos-copy-environment.py)
- [contracts/cloud/openapi.yaml](contracts/cloud/openapi.yaml)
- [docs/cloud-development.md](docs/cloud-development.md)
- [docs/cloud-refactor.md](docs/cloud-refactor.md)
- [packages/cloud-client/README.md](packages/cloud-client/README.md)
- [packages/cloud-client/src/client.ts](packages/cloud-client/src/client.ts)
- [packages/cloud-client/src/index.ts](packages/cloud-client/src/index.ts)
- [packages/cloud-client/src/schema.ts](packages/cloud-client/src/schema.ts)
- [packages/cloud-client/src/types.ts](packages/cloud-client/src/types.ts)
- [packages/cloud-client/test/client.test.ts](packages/cloud-client/test/client.test.ts)
- [test/submodule/optional-private-checkout.sh](test/submodule/optional-private-checkout.sh)

</details>



## Purpose and Scope

AO Cloud provides an optional hosted control plane and remote worker infrastructure, enabling coding agent sessions to execute inside isolated cloud sandboxes rather than purely on local desktop host environments [docs/cloud-development.md:1-10](). The architecture splits into a server-side Go control plane (`cloud/`) [cloud/go.mod:1-3](), shared client SDKs and OpenAPI contracts (`contracts/cloud/`, `packages/cloud-client/`) [docs/cloud-development.md:5-7](), and infrastructure deployment runbooks (`cloud/docs/deployment.md`) [docs/cloud-development.md:47-55]().

This is a parent page providing a high-level system overview. For detailed technical specifications, configuration options, and operations, refer to the child pages:
- [Cloud Control Plane Service](#7.1)
- [Cloud Client & Desktop Integration](#7.2)
- [Cloud Deployment & Operations](#7.3)

---

## Architecture Overview

The cloud architecture bridges desktop clients and web interfaces to remote worker sandboxes via a centralized Go control plane [docs/cloud-development.md:1-10](). The system manages tenant authentication, project sync, GitHub App integrations, and dynamic sandbox provisioning [cloud/cmd/ao-cloud/main.go:1-32]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      ClientDesktop["Desktop UI Client"]
      HostedControlPlane["Hosted Control Plane"]
      SandboxWorker["Remote Sandbox Worker"]
    end

    subgraph "CodeEntitySpace"
      CC["CloudClient packages/cloud-client/src/client.ts"]
      Main["Main Entrypoint cloud/cmd/ao-cloud/main.go"]
      Cfg["Config Loader cloud/internal/config/config.go"]
      Auth["WorkOS Resolver cloud/internal/auth/workos_profile.go"]
      Rec["Sandbox Reconciler reconcile.Reconciler"]
      OpenAPI["API Contract contracts/cloud/openapi.yaml"]
    end

    ClientDesktop -->|HTTP REST| CC
    CC -.->|Implements| OpenAPI
    Main -->|Loads Config| Cfg
    Main -->|Initializes Auth| Auth
    Main -->|Spawns Reconciler| Rec
    Rec -->|Manages Lifecycles| SandboxWorker
```

*Sources: [docs/cloud-development.md:1-10](), [contracts/cloud/openapi.yaml:1-15](), [packages/cloud-client/src/client.ts:74-126](), [cloud/cmd/ao-cloud/main.go:1-32](), [cloud/go.mod:1-3]()]*

---

## Sub-Topics and Child Pages

### 7.1 Cloud Control Plane Service
The backend server (`ao-cloud`) runs as a stateless HTTP service backed by PostgreSQL [cloud/docs/deployment.md:1-8](). It coordinates API handlers, WorkOS token authentication and profile resolution [cloud/internal/auth/workos_profile.go:31-54](), durable storage schemas, sandbox worker orchestration [cloud/cmd/ao-cloud/main.go:95-176](), and GitHub App webhook event ingestion.
- For details, see [Cloud Control Plane Service](#7.1).

*Sources: [cloud/cmd/ao-cloud/main.go:1-176](), [cloud/docs/deployment.md:1-8](), [cloud/internal/auth/workos_profile.go:31-54]()*

### 7.2 Cloud Client & Desktop Integration
Desktop communication with the cloud control plane is mediated through OpenAPI specifications (`contracts/cloud/openapi.yaml`) [contracts/cloud/openapi.yaml:1-15]() and the `packages/cloud-client` TypeScript library (`packages/cloud-client/src/client.ts`) [packages/cloud-client/src/client.ts:74-126](). The Electron renderer utilizes these clients to manage remote session creation, API authentication tokens, workspace selectors, and credential storage.
- For details, see [Cloud Client & Desktop Integration](#7.2).

*Sources: [contracts/cloud/openapi.yaml:1-15](), [packages/cloud-client/src/client.ts:74-126](), [packages/cloud-client/src/schema.ts:1-20]()*

### 7.3 Cloud Deployment & Operations
Production and staging environments utilize containerized deployments orchestrated via ECS/Fargate, Dockerfiles, and compose configurations [docs/cloud-development.md:11-35](). Release flows enforce immutable image tagging, automated database migrations via `ao-cloud-migrate`, security scanning, and target health validation [cloud/docs/deployment.md:10-48]().
- For details, see [Cloud Deployment & Operations](#7.3).

*Sources: [docs/cloud-development.md:11-35](), [cloud/docs/deployment.md:10-48]()*

---

# Page: Cloud Control Plane Service

# Cloud Control Plane Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cloud/.env.example](cloud/.env.example)
- [cloud/README.md](cloud/README.md)
- [cloud/cmd/ao-cloud/main.go](cloud/cmd/ao-cloud/main.go)
- [cloud/docs/deployment.md](cloud/docs/deployment.md)
- [cloud/go.mod](cloud/go.mod)
- [cloud/internal/auth/auth.go](cloud/internal/auth/auth.go)
- [cloud/internal/auth/workos_identity_test.go](cloud/internal/auth/workos_identity_test.go)
- [cloud/internal/auth/workos_profile.go](cloud/internal/auth/workos_profile.go)
- [cloud/internal/config/config.go](cloud/internal/config/config.go)
- [cloud/internal/config/workos_test.go](cloud/internal/config/workos_test.go)
- [cloud/internal/githubapp/checkout_scope_test.go](cloud/internal/githubapp/checkout_scope_test.go)
- [cloud/internal/githubapp/client.go](cloud/internal/githubapp/client.go)
- [cloud/internal/githubapp/remote_broker.go](cloud/internal/githubapp/remote_broker.go)
- [cloud/internal/githubapp/service.go](cloud/internal/githubapp/service.go)
- [cloud/internal/githubapp/webhook_queue_test.go](cloud/internal/githubapp/webhook_queue_test.go)
- [cloud/internal/httpapi/github_handlers.go](cloud/internal/httpapi/github_handlers.go)
- [cloud/internal/httpapi/provider_handlers.go](cloud/internal/httpapi/provider_handlers.go)
- [cloud/internal/httpapi/resource_handlers.go](cloud/internal/httpapi/resource_handlers.go)
- [cloud/internal/httpapi/server.go](cloud/internal/httpapi/server.go)
- [cloud/internal/httpapi/worker_checkout_grant_test.go](cloud/internal/httpapi/worker_checkout_grant_test.go)
- [cloud/internal/httpapi/worker_github_token_test.go](cloud/internal/httpapi/worker_github_token_test.go)
- [cloud/internal/httpapi/worker_handlers.go](cloud/internal/httpapi/worker_handlers.go)
- [cloud/internal/httpapi/worker_pat_write_test.go](cloud/internal/httpapi/worker_pat_write_test.go)
- [cloud/internal/postgres/github_store.go](cloud/internal/postgres/github_store.go)
- [cloud/internal/postgres/github_webhook_tracking_test.go](cloud/internal/postgres/github_webhook_tracking_test.go)
- [cloud/internal/reconcile/reconciler.go](cloud/internal/reconcile/reconciler.go)
- [cloud/internal/reconcile/reconciler_test.go](cloud/internal/reconcile/reconciler_test.go)
- [cloud/internal/worker/checkout.go](cloud/internal/worker/checkout.go)
- [cloud/internal/worker/checkout_test.go](cloud/internal/worker/checkout_test.go)
- [cloud/scripts/workos-copy-environment.py](cloud/scripts/workos-copy-environment.py)
- [frontend/src/renderer/components/CoderTemplatePicker.test.tsx](frontend/src/renderer/components/CoderTemplatePicker.test.tsx)
- [frontend/src/renderer/components/CoderTemplatePicker.tsx](frontend/src/renderer/components/CoderTemplatePicker.tsx)
- [frontend/src/renderer/lib/cloud-cp/client.ts](frontend/src/renderer/lib/cloud-cp/client.ts)
- [frontend/src/renderer/lib/cloud-cp/types.ts](frontend/src/renderer/lib/cloud-cp/types.ts)

</details>



## Purpose and Scope

The `ao-cloud` server provides an optional hosted control plane and remote worker orchestration layer for `agent-orchestrator`. It acts as the multi-tenant backend for cloud sessions, handling HTTP API routing, authentication via WorkOS/AuthKit, durable Postgres state persistence, sandbox lifecycle management across providers (NodeOps, Coder, Docker), and GitHub App webhook integration.

Sources: `cloud/cmd/ao-cloud/main.go` [cloud/cmd/ao-cloud/main.go:1-32](), `cloud/internal/config/config.go` [cloud/internal/config/config.go:1-35]()

---

## Server Initialization and Configuration

The entrypoint `cloud/cmd/ao-cloud/main.go` initializes system configuration, sets up cryptographic keys for provider credentials, loads worker binaries, and constructs the sandbox reconciler before starting the HTTP server.

Configuration values are parsed via `config.Load()` [cloud/internal/config/config.go:16-132](), validating database URLs, WorkOS credentials, sandbox providers (`NodeOps`, `Coder`, `Docker`), and GitHub App settings.

```go
func Load() (Config, error) { ... }
```
[cloud/internal/config/config.go:16-35]()

Sources: `cloud/cmd/ao-cloud/main.go` [cloud/cmd/ao-cloud/main.go:34-177](), `cloud/internal/config/config.go` [cloud/internal/config/config.go:1-132]()

---

## HTTP API Router & Controllers

The HTTP API is built using `github.com/go-chi/chi/v5` [cloud/go.mod:11-11](). The `httpapi.Server` struct manages routing, endpoint controllers, and request validation across resource handlers (`cloud/internal/httpapi/resource_handlers.go`) and worker endpoints (`cloud/internal/httpapi/worker_handlers.go`).

### Diagram: API Routing and Handlers Architecture

```mermaid
graph TD
    Client["Client Request"] --> ChiRouter["chi.NewRouter() in cloud/internal/httpapi/server.go"]
    ChiRouter --> ResourceHandlers["Resource Handlers cloud/internal/httpapi/resource_handlers.go"]
    ChiRouter --> WorkerHandlers["Worker Handlers cloud/internal/httpapi/worker_handlers.go"]
    ResourceHandlers --> StoreInterface["Store Interface cloud/internal/httpapi/server.go"]
    WorkerHandlers --> StoreInterface
    StoreInterface --> PostgresDB["PostgreSQL Database"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: High-level request flow through the `httpapi` package router to store implementations.*

Sources: `cloud/internal/httpapi/server.go` [cloud/internal/httpapi/server.go:1-94](), `cloud/internal/httpapi/resource_handlers.go` [cloud/internal/httpapi/resource_handlers.go:1-100](), `cloud/internal/httpapi/worker_handlers.go` [cloud/internal/httpapi/worker_handlers.go:1-30]()

---

## Authentication & WorkOS Integration

Authentication relies on WorkOS tokens verified against configured JWKS endpoints or validated via user profiles. Profile and organization resolvers are defined in `cloud/internal/auth/workos_profile.go`.

* `NewWorkOSProfileResolver`: Fetches and caches WorkOS user profile metadata [cloud/internal/auth/workos_profile.go:31-65]().
* `NewWorkOSOrganizationResolver`: Resolves organization details and capability maps from WorkOS metadata [cloud/internal/auth/workos_profile.go:146-218]().

```go
func NewWorkOSProfileResolver(apiKey string, client *http.Client) (ProfileResolver, error)
func NewWorkOSOrganizationResolver(apiKey string, client *http.Client) (OrganizationResolver, error)
```
[cloud/internal/auth/workos_profile.go:31-33](), [cloud/internal/auth/workos_profile.go:146-150]()

Sources: `cloud/internal/auth/workos_profile.go` [cloud/internal/auth/workos_profile.go:1-220]()

---

## Sandbox & Worker Orchestration

Sandboxes are orchestrated via provider integrations (`NodeOps`, `Coder`, `Docker`). The reconciler loop provisions environments, verifies worker heartbeats, and manages lifecycle states.

### Diagram: Sandbox Reconciliation and Worker Bootstrap Flow

```mermaid
graph TD
    StartBoot["ao-cloud main.go"] --> NewReconciler["reconcile.New() cloud/internal/reconcile/reconciler.go"]
    NewReconciler --> ProvDefaults["sandbox.ProvisioningDefaults cloud/cmd/ao-cloud/main.go"]
    ProvDefaults --> SandboxProv["sandbox.Provider NodeOps/Coder/Docker"]
    WorkerClient["Worker Runtime"] --> BootstrapRoute["Server.workerBootstrap cloud/internal/httpapi/worker_handlers.go"]
    BootstrapRoute --> RedeemTicket["Store.RedeemWorkerBootstrapTicket"]
    RedeemTicket --> RegWorker["Store.RegisterWorkerBootstrap"]
    RegWorker --> IssueToken["worker.TokenIssuer.Issue"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Initialization of sandbox providers and the worker bootstrap verification flow.*

Sources: `cloud/cmd/ao-cloud/main.go` [cloud/cmd/ao-cloud/main.go:57-176](), `cloud/internal/httpapi/worker_handlers.go` [cloud/internal/httpapi/worker_handlers.go:95-180]()

---

## GitHub App Integration & Repository Management

The GitHub App service (`cloud/internal/githubapp/service.go`) handles webhooks, repository synchronization, installation mapping, pull request tracking, and review publication workflows.

* `MergePullRequest`: Uses the installation's repository-scoped write token to merge approved pull requests [cloud/internal/githubapp/service.go:99-108]().
* `Store`: Interface providing database operations for GitHub authentication attempts, installations, webhooks, and capability bindings [cloud/internal/githubapp/service.go:23-91]().

```go
type Store interface {
    CreateGitHubUserAuthAttempt(context.Context, string, []byte, []byte, []byte, time.Time) (domain.GitHubUserAuthAttempt, error)
    // ...
}
```
[cloud/internal/githubapp/service.go:23-91]()

Sources: `cloud/internal/githubapp/service.go` [cloud/internal/githubapp/service.go:1-108]()

---

## Deployment & Operations

`ao-cloud` deployments run as stateless ECS/Fargate services backed by Amazon RDS PostgreSQL, as defined in `cloud/docs/deployment.md`.

* **Staging Infrastructure**: ECS cluster `ao-cloud-staging`, running service `ao-cloud-staging-api` behind a public HTTPS ALB (`staging-api.aoagents.dev`) [cloud/docs/deployment.md:51-60]().
* **Secrets Management**: Sensitive parameters (WorkOS keys, database URLs, provider secrets, GitHub tokens) are injected securely via AWS Secrets Manager and resolved at task execution time [cloud/docs/deployment.md:87-104]().

Sources: `cloud/docs/deployment.md` [cloud/docs/deployment.md:1-146]()

---

# Page: Cloud Client & Desktop Integration

# Cloud Client & Desktop Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/optional-private-submodule.yml](.github/workflows/optional-private-submodule.yml)
- [.gitmodules](.gitmodules)
- [cloud/internal/httpapi/github_handlers.go](cloud/internal/httpapi/github_handlers.go)
- [cloud/internal/httpapi/provider_handlers.go](cloud/internal/httpapi/provider_handlers.go)
- [cloud/internal/httpapi/resource_handlers.go](cloud/internal/httpapi/resource_handlers.go)
- [cloud/internal/httpapi/server.go](cloud/internal/httpapi/server.go)
- [contracts/cloud/openapi.yaml](contracts/cloud/openapi.yaml)
- [docs/cloud-development.md](docs/cloud-development.md)
- [docs/cloud-refactor.md](docs/cloud-refactor.md)
- [frontend/src/renderer/components/CoderTemplatePicker.test.tsx](frontend/src/renderer/components/CoderTemplatePicker.test.tsx)
- [frontend/src/renderer/components/CoderTemplatePicker.tsx](frontend/src/renderer/components/CoderTemplatePicker.tsx)
- [frontend/src/renderer/lib/cloud-cp/client.ts](frontend/src/renderer/lib/cloud-cp/client.ts)
- [frontend/src/renderer/lib/cloud-cp/types.ts](frontend/src/renderer/lib/cloud-cp/types.ts)
- [packages/cloud-client/README.md](packages/cloud-client/README.md)
- [packages/cloud-client/src/client.ts](packages/cloud-client/src/client.ts)
- [packages/cloud-client/src/index.ts](packages/cloud-client/src/index.ts)
- [packages/cloud-client/src/schema.ts](packages/cloud-client/src/schema.ts)
- [packages/cloud-client/src/types.ts](packages/cloud-client/src/types.ts)
- [packages/cloud-client/test/client.test.ts](packages/cloud-client/test/client.test.ts)
- [test/submodule/optional-private-checkout.sh](test/submodule/optional-private-checkout.sh)

</details>



## Purpose and Scope

This page documents the architecture and implementation of the AO Cloud client-server contracts, the shared TypeScript client package (`packages/cloud-client`), the renderer's cloud control plane integration, and how cloud sessions and agent credentials are handled within the Electron desktop application.

Sources: `docs/cloud-development.md:1-10`, `docs/cloud-refactor.md:1-27`

---

## 1. OpenAPI Contract & Type Generation

The public client-facing contract for AO Cloud is defined in `contracts/cloud/openapi.yaml`. It specifies organization-scoped REST endpoints under `/api/cloud/v1/`, including accounts, providers, projects, sessions, GitHub integrations, and worker lifecycle operations.

Runtime-neutral TypeScript types are generated from this specification into `packages/cloud-client/src/schema.ts` using `openapi-typescript`. These generated types serve as the foundation for both `packages/cloud-client` and renderer components.

```text
Title: OpenAPI Contract Generation Pipeline

openapi.yaml["contracts/cloud/openapi.yaml"] -->|openapi-typescript| schema.ts["packages/cloud-client/src/schema.ts"]
schema.ts -->|types| types.ts["packages/cloud-client/src/types.ts"]
types.ts -->|Schemas| client.ts["packages/cloud-client/src/client.ts"]
```
Sources: `contracts/cloud/openapi.yaml:1-35`, `packages/cloud-client/src/schema.ts:1-10`, `packages/cloud-client/src/types.ts:1-12`, `docs/cloud-refactor.md:62-71`

---

## 2. Shared Cloud Client Package (`packages/cloud-client`)

The `packages/cloud-client` package provides a portable, typed TypeScript SDK for interacting with the AO Cloud API. Defined in `packages/cloud-client/src/client.ts`, the `CloudClient` class handles base URL validation, bearer token injection via `getAccessToken`, pagination parameters, idempotency keys, and error translation.

When the cloud control plane returns a non-2xx status code, `CloudClient` throws a `CloudApiError` containing structured error details (`code`, `requestId`, `status`, and `envelope`).

```typescript
// Example error structure thrown by CloudClient
export class CloudApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly requestId: string;
  readonly details?: Record<string, unknown>;
  readonly envelope: ErrorEnvelope;
  // ... constructor implementation ...
}
```
*Source: `packages/cloud-client/src/client.ts:93-109*`

Unit tests verifying request serialization, project settings patching, and account retrieval are located in `packages/cloud-client/test/client.test.ts`.

```text
Title: Cloud Client Request Execution Flow

CloudClient["CloudClient.ts"] -->|getAccessToken()| Token["Bearer Token"]
CloudClient -->|fetch()| Server["cloud/internal/httpapi/server.go"]
Server -->|Error Envelope| CloudApiError["CloudApiError"]
```
Sources: `packages/cloud-client/src/client.ts:111-127`, `packages/cloud-client/test/client.test.ts:14-24`, `packages/cloud-client/src/client.ts:93-110`

---

## 3. Renderer Cloud Control Plane Client & UI Integration

The Electron renderer interacts with the cloud control plane using generated client wrappers and state stores. For instance, project and session configurations incorporate workspace templates like `CoderTemplatePicker` (`frontend/src/renderer/components/CoderTemplatePicker.tsx`), which interfaces with organization sandbox parameters and provider connections.

```text
Title: Renderer Coder Template Selection Flow

CoderTemplatePicker["CoderTemplatePicker.tsx"] -->|useCoderTemplates| Hook["useCoderTemplates.ts"]
Hook -->|listTemplates| CloudClient["CloudClient.client.ts"]
CoderTemplatePicker -->|setTemplate| Store["useCoderSessionOptionsStore.ts"]
```
Sources: `frontend/src/renderer/components/CoderTemplatePicker.tsx:17-45`, `frontend/src/renderer/components/CoderTemplatePicker.test.tsx:21-32`, `docs/cloud-refactor.md:72-78`

---

## 4. Cloud Sessions & Credentials in the UI

Cloud sessions and agent provider credentials are managed securely via backend HTTP handlers in `cloud/internal/httpapi/provider_handlers.go`. Users can configure personal coding agent connections (e.g., `claude-code`, `codex`, `cursor`, `opencode`) via PUT requests to `/api/cloud/v1/me/providers/{agent}`.

Credentials are validated using `credentialValidator` and encrypted using `secretEncrypter` before being persisted in the cloud database via `UpsertProviderConnection`.

```text
Title: Provider Credential Storage and Validation

UI["CoderTemplatePicker.tsx"] -->|putAgentConnection| Handler["putAgentConnection()"]
Handler -->|Validate| Validator["credentialValidator.Validate()"]
Handler -->|Encrypt| Encrypter["secretEncrypter.Encrypt()"]
Handler -->|Persist| Store["UpsertProviderConnection()"]
```
Sources: `cloud/internal/httpapi/provider_handlers.go:117-214`, `contracts/cloud/openapi.yaml:65-95`, `packages/cloud-client/src/client.ts:132-141`

---

# Page: Cloud Deployment & Operations

# Cloud Deployment & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/gitleaks.yml](.github/workflows/gitleaks.yml)
- [.github/workflows/go.yml](.github/workflows/go.yml)
- [backend/internal/storage/sqlite/sqlc_config_test.go](backend/internal/storage/sqlite/sqlc_config_test.go)
- [cloud/Dockerfile](cloud/Dockerfile)
- [cloud/compose.yaml](cloud/compose.yaml)
- [cloud/scripts/deploy-staging.sh](cloud/scripts/deploy-staging.sh)
- [cloud/scripts/lib/deployment.py](cloud/scripts/lib/deployment.py)
- [cloud/scripts/promote-production.sh](cloud/scripts/promote-production.sh)
- [cloud/scripts/render-task-definition.py](cloud/scripts/render-task-definition.py)
- [cloud/scripts/tests/test_deployment.py](cloud/scripts/tests/test_deployment.py)
- [cloud/test/expat-buffer-bounds.c](cloud/test/expat-buffer-bounds.c)
- [docs/development.md](docs/development.md)

</details>



## Purpose and Scope
This page documents the cloud deployment architecture, container build process, local orchestration via Docker Compose, automated staging and production deployment pipelines, and ECS task definition rendering for AO Cloud. It covers the implementation details of `cloud/Dockerfile` [cloud/Dockerfile:1-129](), local compose topologies [cloud/compose.yaml:1-99](), deployment scripts [cloud/scripts/deploy-staging.sh:1-159](), [cloud/scripts/promote-production.sh:1-192](), and Python deployment validation libraries [cloud/scripts/lib/deployment.py:1-127]().

---

## 1. Container Architecture & Multi-Stage Dockerfile

The AO Cloud deployment utilizes a multi-stage `Dockerfile` defined in `cloud/Dockerfile` [cloud/Dockerfile:1-129]() to build both the worker execution environment and the distroless control plane components.

### Build Stages
1. **`build`**: Uses `golang:1.27.1-bookworm` as the build platform [cloud/Dockerfile:7-28](). It downloads Go module dependencies with cache mounts [cloud/Dockerfile:12-13]() and compiles statically linked binaries (`ao-cloud`, `ao-cloud-migrate`, `ao-cloud-healthcheck`, `ao-worker`, and `ao`) with `CGO_ENABLED=0`, `-trimpath`, and stripped symbol tables (`-ldflags="-s -w"`) [cloud/Dockerfile:18-27]().
2. **`expat-build`**: Compiles a hardened Debian Trixie Expat source package (`expat_2.9.0-1.dsc`) to mitigate upstream vulnerabilities (CVE-2026-77214) and runs buffer bounds validation via `cloud/test/expat-buffer-bounds.c` [cloud/Dockerfile:29-55](), [cloud/test/expat-buffer-bounds.c:1-25]().
3. **`worker`**: Based on `node:22-trixie-slim`, installs base system utilities (`bash`, `git`, `curl`, `jq`, `openssh-client`), the GitHub CLI (`gh`), and pinned coding agent runtimes including Claude Code, Code Agent Protocol helpers, OpenAI Codex, OpenCode CLI, and Cursor Agent [cloud/Dockerfile:56-121](). It provisions a non-root user `ao-worker` (UID 10001) and sets up isolated workspace directories [cloud/Dockerfile:97-120]().
4. **`control-plane`**: Based on `gcr.io/distroless/static-debian12:nonroot`, packages the compiled `ao-cloud` server, migration tool, healthcheck binary, and worker binaries, exposing port `8080` [cloud/Dockerfile:122-129]().

```mermaid
graph TD
  A["golang:1.27.1-bookworm"] -->|CGO_ENABLED=0 build| B["build Stage"]
  B -->|Output binaries| C["ao-cloud"]
  B -->|Output binaries| D["ao-worker"]
  E["debian:trixie-slim"] -->|dpkg-buildpackage CVE-2026-77214 fix| F["expat-build Stage"]
  F -->|libexpat1.deb| G["worker Stage"]
  H["node:22-trixie-slim"] -->|npm install agents & gh cli| G
  G -->|User ao-worker 10001| I["control-plane Stage"]
  C -->|Static binary copy| I
  I --> J["gcr.io/distroless/static-debian12:nonroot"]

  sub-title ["Container Build Pipeline Topology"]
```
*Sources: [cloud/Dockerfile:1-129](), [cloud/test/expat-buffer-bounds.c:1-25]()*

---

## 2. Local Development with Docker Compose

Local orchestration is managed via `cloud/compose.yaml` [cloud/compose.yaml:1-99](), which sets up an integrated environment (`ao-cloud-local`) containing a PostgreSQL database, migration runner, and control plane instance [cloud/compose.yaml:1-93]().

### Services
- **`postgres`**: Runs `postgres:17-bookworm` with a health check (`pg_isready`) on port `54329` (mapped to internal `5432`) and mounts runtime bootstrap scripts [cloud/compose.yaml:4-20]().
- **`migrate`**: Runs `/ao-cloud-migrate` using the target control-plane image against the PostgreSQL container [cloud/compose.yaml:22-34]().
- **`control-plane`**: Runs the backend server on port `8081` (mapped to `8080`), configured with local authentication (`AO_CLOUD_LOCAL_AUTH=true`), SQLite/PostgreSQL database connections, terminal streaming flags, and Docker socket volume mounts for local sandbox execution [cloud/compose.yaml:35-93]().

```mermaid
graph TD
  P["postgres:17-bookworm"] -->|health_check pg_isready| M["migrate Service"]
  M -->|service_completed_successfully| C["control-plane Service"]
  C -->|HTTP /healthcheck| H["ao-cloud-healthcheck"]
  C -->|Docker Socket| D["/var/run/docker.sock"]

  sub-title ["Local Docker Compose Topology"]
```
*Sources: [cloud/compose.yaml:1-93]()*

---

## 3. AWS ECS Deployment Pipelines

Automated AWS ECS deployments are driven by bash scripts interacting with AWS CLI, ECR, and Secrets Manager.

### Staging Deployments (`deploy-staging.sh`)
- Validates that the git working tree is clean and the release commit matches `HEAD` [cloud/scripts/deploy-staging.sh:58-85]().
- Verifies current ECS service health and rollback alarms via `./scripts/verify-ecs-service.py` [cloud/scripts/deploy-staging.sh:87-91]().
- Resolves AWS Secrets Manager ARNs for sandbox providers (NodeOps, Coder) and worker configuration settings [cloud/scripts/deploy-staging.sh:93-142]().
- Builds and pushes images to ECR repositories with appropriate platform specifications (`linux/amd64`) [cloud/scripts/deploy-staging.sh:143-159]().

### Production Promotion (`promote-production.sh`)
- Requires explicit administrative approval (`AO_CLOUD_APPROVE_PRODUCTION=1`) [cloud/scripts/promote-production.sh:35-38]().
- Extracts active task definitions and environment variables from staging [cloud/scripts/promote-production.sh:40-81]().
- Ensures control plane and worker images are pinned to immutable SHA256 digests (`@sha256:`) [cloud/scripts/promote-production.sh:141-168]().
- Inspects ECR container vulnerability scan results against a strict CVE allowlist before updating production ECS services [cloud/scripts/promote-production.sh:170-192]().

```mermaid
graph TD
  A["deploy-staging.sh"] -->|Validate clean git tree| B["verify-ecs-service.py"]
  B -->|Load Secrets Manager ARNs| C["Docker Build & ECR Push"]
  C -->|Render Task Definition| D["ECS Update Service (Staging)"]
  D --> E["promote-production.sh"]
  E -->|Check AO_CLOUD_APPROVE_PRODUCTION=1| F["Verify Staging Immutable Digest @sha256"]
  F -->|ECR Scan & CVE Allowlist Check| G["ECS Update Service (Production)"]

  sub-title ["AWS ECS Staging & Production Pipeline"]
```
*Sources: [cloud/scripts/deploy-staging.sh:1-159](), [cloud/scripts/promote-production.sh:1-192]()*

---

## 4. Task Definition Rendering & Validation Logic

Task definitions are dynamically assembled using `cloud/scripts/render-task-definition.py` [cloud/scripts/render-task-definition.py:1-73](), which delegates core validation and JSON transformation to `cloud/scripts/lib/deployment.py` [cloud/scripts/lib/deployment.py:1-127]().

### Key Functions
- `build_task_definition()`: Updates container definitions with image URIs, release tags, worker binary paths, log group configurations, and secure environment variable overrides [cloud/scripts/lib/deployment.py:1-127]().
- `resolve_sandbox_providers()`: Validates and aggregates multi-provider configurations (e.g., `nodeops`, `coder`), ensuring primary providers are supported and respective credentials are plumbed correctly [cloud/scripts/lib/deployment.py:72-96]().
- `validate_hosted_settings()`: Inspects provider parameters, token TTLs, quotas, and worker signing keys (requiring at least 32 characters) [cloud/scripts/lib/deployment.py:129-158]().

```mermaid
graph TD
  CLI["render-task-definition.py"] -->|Parse JSON stdin| BTD["lib.deployment.build_task_definition()"]
  BTD --> RSP["resolve_sandbox_providers()"]
  BTD --> VHS["validate_hosted_settings()"]
  BTD --> SE["secret_environment()"]
  BTD --> OUT["Rendered ECS JSON Payload"]

  sub-title ["Task Definition Rendering Data Flow"]
```
*Sources: [cloud/scripts/render-task-definition.py:1-73](), [cloud/scripts/lib/deployment.py:1-127]()*

---

# Page: Cross-Cutting Concerns

# Cross-Cutting Concerns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/adapters/telemetry/posthog.go](backend/internal/adapters/telemetry/posthog.go)
- [backend/internal/adapters/telemetry/posthog_test.go](backend/internal/adapters/telemetry/posthog_test.go)
- [backend/internal/cli/root.go](backend/internal/cli/root.go)
- [backend/internal/cli/root_test.go](backend/internal/cli/root_test.go)
- [backend/internal/httpd/api.go](backend/internal/httpd/api.go)
- [backend/internal/httpd/router.go](backend/internal/httpd/router.go)
- [backend/internal/httpd/telemetry_test.go](backend/internal/httpd/telemetry_test.go)
- [backend/internal/service/project/owner_internal_test.go](backend/internal/service/project/owner_internal_test.go)
- [docs/telemetry.md](docs/telemetry.md)
- [frontend/src/renderer/lib/telemetry.test.ts](frontend/src/renderer/lib/telemetry.test.ts)
- [frontend/src/renderer/lib/telemetry.ts](frontend/src/renderer/lib/telemetry.ts)

</details>



## Purpose and Scope
This page provides a high-level overview of the cross-cutting infrastructure, quality controls, telemetry policies, and documentation systems that span the `agent-orchestrator` repository. These concerns affect both the Go backend daemon and the Electron/React desktop client. 

For detailed technical deep-dives, see the child pages:
- [Telemetry & Privacy](#8.1)
- [CI/CD Pipelines](#8.2)
- [Testing Strategy](#8.3)
- [Documentation & Agent Skills](#8.4)

---

## 8.1 Telemetry & Privacy
Product telemetry and usage analytics are integrated across the desktop application, CLI, and Go daemon using PostHog adapters (`backend/internal/adapters/telemetry/posthog.go`) and the renderer telemetry library (`frontend/src/renderer/lib/telemetry.ts`). Telemetry collection adheres to strict privacy guardrails documented in `docs/telemetry.md`, ensuring source code, conversation payloads, file paths, and local absolute URLs are stripped or hashed before any remote transmission.

For complete details on event allowlists, anonymization, consent policies, and cost controls, see [Telemetry & Privacy](#8.1).

```mermaid
graph TD
  subgraph "Renderer Space"
    TR[frontend/src/renderer/lib/telemetry.ts] -->|sanitizeRendererProperties| PH_JS[posthog-js]
  end

  subgraph "Daemon Space"
    CLI[backend/internal/cli/root.go] -->|POST /internal/telemetry/cli-invoked| Router[backend/internal/httpd/router.go]
    Router --> Sink[backend/internal/adapters/telemetry/posthog.go]
  end

  PH_JS -->|PostHog Ingest API| Cloud[PostHog Cloud]
  Sink -->|PostHogSink.Emit| Cloud
```
Sources: [frontend/src/renderer/lib/telemetry.ts:1-163](), [backend/internal/adapters/telemetry/posthog.go:220-246](), [backend/internal/httpd/router.go:96-147](), [backend/internal/cli/root.go:171-190]()

---

## 8.2 CI/CD Pipelines
Automation for code validation, test execution, artifact packaging, and security checks is driven via GitHub Actions workflows. The pipeline verifies Go modules (`go.yml`), frontend bundles (`frontend.yml`), executes containerized CLI end-to-end tests, validates macOS updater flows (`mac-update-e2e`), and enforces security baselines using credential scanners like Gitleaks.

For full workflow YAML configurations, job dependencies, and distribution signing steps, see [CI/CD Pipelines](#8.2).

```mermaid
graph TD
  subgraph "GitHub Actions CI/CD"
    PR[Pull Request / Push] --> GoTest[go.yml Go Tests]
    PR --> FeTest[frontend.yml Vitest & Build]
    GoTest --> CLI_E2E[cli-e2e Container Tests]
    FeTest --> Artifacts[build-artifacts Package]
    PR --> Secrets[gitleaks Secret Scan]
  end
```
Sources: [backend/internal/cli/root_test.go:27-40]()

---

## 8.3 Testing Strategy
The testing architecture covers multiple execution layers: Go unit and integration tests for daemon services, Vitest suites for renderer components and utilities (`frontend/src/renderer/lib/telemetry.test.ts`), Playwright browser end-to-end tests with simulated bridge mocks, and container-based CLI test harnesses. Test fixtures and mocks ensure isolation from local host environments.

For information on running test suites, fixture layouts, and mocking strategies, see [Testing Strategy](#8.3).

```mermaid
graph TD
  subgraph "Test Execution Suites"
    GoTests[go test ./... Unit & Integration] --> Daemon[backend/internal/daemon]
    Vitest[vitest renderer tests] --> TelemetryTest[frontend/src/renderer/lib/telemetry.test.ts]
    Playwright[Playwright e2e] --> Desktop[Electron App]
    CliTest[Container CLI tests] --> CLI[backend/internal/cli]
  end
```
Sources: [frontend/src/renderer/lib/telemetry.test.ts:1-20](), [backend/internal/cli/root_test.go:1-40]()

---

## 8.4 Documentation & Agent Skills
Project documentation is structured around the `docs/` architecture tree containing ADRs, plans, and technical specifications, paired with an in-app documentation viewer located under `frontend/src/docs`. Additionally, specialized coding agent skill definitions are maintained under `.agents/.claude` to guide agent behaviors during development tasks.

For conventions on writing architectural decisions, updating the documentation site, and authoring agent skills, see [Documentation & Agent Skills](#8.4).

```mermaid
graph TD
  subgraph "Documentation & Skills Tree"
    Docs[docs/ Architecture & ADRs] --> InApp[frontend/src/docs In-App Viewer]
    Skills[.agents/.claude Agent Skills] --> Orchestrator[Agent Orchestrator Runtime]
  end
```
Sources: [docs/telemetry.md:1-15]()

---

# Page: Telemetry & Privacy

# Telemetry & Privacy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/adapters/telemetry/posthog.go](backend/internal/adapters/telemetry/posthog.go)
- [backend/internal/adapters/telemetry/posthog_test.go](backend/internal/adapters/telemetry/posthog_test.go)
- [backend/internal/cli/root.go](backend/internal/cli/root.go)
- [backend/internal/cli/root_test.go](backend/internal/cli/root_test.go)
- [backend/internal/httpd/api.go](backend/internal/httpd/api.go)
- [backend/internal/httpd/router.go](backend/internal/httpd/router.go)
- [backend/internal/httpd/telemetry_test.go](backend/internal/httpd/telemetry_test.go)
- [backend/internal/service/project/owner_internal_test.go](backend/internal/service/project/owner_internal_test.go)
- [docs/telemetry.md](docs/telemetry.md)
- [frontend/src/renderer/lib/telemetry.test.ts](frontend/src/renderer/lib/telemetry.test.ts)
- [frontend/src/renderer/lib/telemetry.ts](frontend/src/renderer/lib/telemetry.ts)

</details>



## Purpose and Scope
This page documents the telemetry, data minimization, and privacy architecture of Orchestrator.inc. The system collects limited product-usage and reliability data to assess feature adoption, release health, and application stability. Telemetry events originate from the Go backend daemon, the Electron renderer UI, and the CLI, and are processed via [PostHog](https://posthog.com/privacy). This document details event routing, strict payload allowlisting, one-way hashing of identifiers, rate-limiting safeguards, and consent management policies implemented across the codebase.

Sources: `docs/telemetry.md` [docs/telemetry.md:1-56](), `frontend/src/renderer/lib/telemetry.ts` [frontend/src/renderer/lib/telemetry.ts:1-26]()

---

## 1. Telemetry Architecture & PostHog Integration
Orchestrator.inc utilizes a structured event ingestion pipeline. The Go backend daemon defines `PostHogSink` in `backend/internal/adapters/telemetry/posthog.go` [backend/internal/adapters/telemetry/posthog.go:224-250](), which batches and exports telemetry events to PostHog over HTTP. Similarly, the Electron renderer leverages `frontend/src/renderer/lib/telemetry.ts` [frontend/src/renderer/lib/telemetry.ts:1-26]() using a bundled `posthog-js` module configured for strict privacy boundaries.

To support schema evolution without breaking downstream analytics, legacy event names are mapped to versioned aliases (`ao.v2.*`) via `remoteEventNameAliases` [backend/internal/adapters/telemetry/posthog.go:31-38](), `POSTHOG_EVENT_NAME_ALIASES` [frontend/src/renderer/lib/telemetry.ts:19-26](), and sanitized against `remotePayloadAllowlist` [backend/internal/adapters/telemetry/posthog.go:88-218]().

### Diagram: Telemetry Event Routing and Sanitization Pipeline
```mermaid
graph TD
    CLI["CLI Invocation / ao command"] -->|"/internal/telemetry/cli-invoked"| Router["httpd.NewRouterWithControl"]
    Renderer["Electron Renderer UI"] -->|"sanitizeRendererProperties()"| PostHogJS["posthog-js client"]
    Daemon["Go Daemon Services"] -->|ports.TelemetryEvent| Sink["telemetry.PostHogSink"]
    
    Router -->|Emit Event| Sink
    Sink -->|Apply remotePayloadAllowlist| PostHogAPI["PostHog Ingestion API"]
    PostHogJS -->|Apply Bounded Schemas| PostHogAPI
```
Sources: `backend/internal/adapters/telemetry/posthog.go` [backend/internal/adapters/telemetry/posthog.go:31-218](), `frontend/src/renderer/lib/telemetry.ts` [frontend/src/renderer/lib/telemetry.ts:1-26](), `backend/internal/httpd/router.go` [backend/internal/httpd/router.go:57-89]()

---

## 2. Privacy Controls, Redaction & Data Minimization
Product telemetry is intentionally designed to exclude source code, file contents, prompts, terminal histories, API keys, and plain-text local paths (`docs/telemetry.md` [docs/telemetry.md:64-74]()). 

Key protective mechanisms include:
- **Installation Identifier**: Generated on first run and stored at `~/.ao/data/telemetry_install_id` (or `AO_DATA_DIR`), isolating activity from personal accounts (`docs/telemetry.md` [docs/telemetry.md:89-93]()).
- **Identifier Hashing**: Project and session IDs are one-way SHA-256 hashed before transmission (`backend/internal/adapters/telemetry/posthog.go` [backend/internal/adapters/telemetry/posthog.go:6-7](), `docs/telemetry.md` [docs/telemetry.md:94-95]()).
- **Path Redaction**: Absolute local paths and local URLs are stripped or replaced with markers like `[redacted-local-path]` (`frontend/src/renderer/lib/telemetry.ts` [frontend/src/renderer/lib/telemetry.ts:13-18]()).
- **Person Profile Isolation**: PostHog person profiles are disabled (`person_profiles: "never"`) for general telemetry events (`frontend/src/renderer/lib/telemetry.test.ts` [frontend/src/renderer/lib/telemetry.test.ts:58-70]()). An explicit GitHub handle is attached only on session-start events with operator consent (`docs/telemetry.md` [docs/telemetry.md:104-110]()).

Sources: `docs/telemetry.md` [docs/telemetry.md:64-115](), `frontend/src/renderer/lib/telemetry.test.ts` [frontend/src/renderer/lib/telemetry.test.ts:58-70]()

---

## 3. Rate Limiting, Deduplication & Cost Controls
To protect against runaway re-render loops, recursive error events, or infinite polling causing excessive API billing, both the daemon and renderer enforce strict rate limits via token/window buckets (`frontend/src/renderer/lib/telemetry.ts` [frontend/src/renderer/lib/telemetry.ts:35-68]()).

The helper function `reserveCapture` implements a dual-window defense:
- **Per-Minute Burst Allowance**: `EVENTS_PER_NAME_PER_MINUTE` (capped at 5 events per minute) [frontend/src/renderer/lib/telemetry.ts:41-41]().
- **Hard Daily Ceiling**: `EVENTS_PER_NAME_PER_DAY` (capped at 200 events per day) [frontend/src/renderer/lib/telemetry.ts:42-42]().

Events exceeding these thresholds are silently dropped.

Sources: `frontend/src/renderer/lib/telemetry.ts` [frontend/src/renderer/lib/telemetry.ts:35-68]()

---

## 4. Consent, Policy Control & Agent-Switch Observability
The backend exposes internal HTTP control endpoints to manage agent-switch failure policies and telemetry consent dynamically without requiring a daemon restart (`backend/internal/httpd/router.go` [backend/internal/httpd/router.go:96-147]()).

The `AgentSwitchPolicyControl` interface manages policy adjustments through endpoints:
- `POST /internal/agent-switch-observability/prepare-disable` [backend/internal/httpd/router.go:107-118]()
- `POST /internal/agent-switch-observability/apply-policy` [backend/internal/httpd/router.go:119-146]()

### Diagram: Agent Switch Policy Control Flow
```mermaid
graph TD
    UIClient["Desktop / UI Settings"] -->|"POST /internal/agent-switch-observability/apply-policy"| Router["httpd.NewRouterWithControl"]
    Router -->|Extract applyAgentSwitchPolicyRequest| PolicyCtrl["AgentSwitchPolicyControl"]
    PolicyCtrl -->|"ApplyPolicy(ctx, gen, enabled)"| SwitchObs["agent-switch-observability"]
    SwitchObs -->|Returns Acknowledgement| Router
    Router -->|JSON 200 OK / Conflict| UIClient
```
Sources: `backend/internal/httpd/router.go` [backend/internal/httpd/router.go:30-147]()

---

## 5. CLI & Renderer Telemetry Mechanics
The CLI and renderer emit events tracking application health and invocation patterns. 

- **CLI Invocations**: When a user executes a command via `ao` [backend/internal/cli/root.go:172-189](), `PersistentPreRunE` checks `shouldEmitCLIInvocation(cmd)` [backend/internal/cli/root.go:183-188]() and posts invocation metrics to `/internal/telemetry/cli-invoked` [backend/internal/cli/root_test.go:100-112](), categorizing actor types as `user`, `agent`, or `system` [backend/internal/cli/root_test.go:153-171]().
- **Renderer Heartbeats**: The React client tracks active engagement via `startDailyActiveHeartbeat` and logs route transitions using `ao.renderer.route_viewed` events, subject to `sanitizeRendererProperties` validation (`frontend/src/renderer/lib/telemetry.test.ts` [frontend/src/renderer/lib/telemetry.test.ts:33-56]()).

Sources: `backend/internal/cli/root.go` [backend/internal/cli/root.go:172-189](), `backend/internal/cli/root_test.go` [backend/internal/cli/root_test.go:100-171](), `frontend/src/renderer/lib/telemetry.test.ts` [frontend/src/renderer/lib/telemetry.test.ts:33-56]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-artifacts.yml](.github/workflows/build-artifacts.yml)
- [.github/workflows/frontend.yml](.github/workflows/frontend.yml)
- [.github/workflows/gitleaks.yml](.github/workflows/gitleaks.yml)
- [.github/workflows/go.yml](.github/workflows/go.yml)
- [backend/internal/cli/browser.go](backend/internal/cli/browser.go)
- [backend/internal/cli/browser_test.go](backend/internal/cli/browser_test.go)
- [backend/internal/cli/start.go](backend/internal/cli/start.go)
- [backend/internal/cli/start_test.go](backend/internal/cli/start_test.go)
- [backend/internal/httpd/controllers/browser.go](backend/internal/httpd/controllers/browser.go)
- [backend/internal/httpd/controllers/browser_test.go](backend/internal/httpd/controllers/browser_test.go)
- [backend/internal/skillassets/using-ao/commands/browser.md](backend/internal/skillassets/using-ao/commands/browser.md)
- [backend/internal/storage/sqlite/sqlc_config_test.go](backend/internal/storage/sqlite/sqlc_config_test.go)
- [cloud/Dockerfile](cloud/Dockerfile)
- [cloud/test/expat-buffer-bounds.c](cloud/test/expat-buffer-bounds.c)
- [docs/development.md](docs/development.md)
- [frontend/release-workflows.test.ts](frontend/release-workflows.test.ts)
- [frontend/scripts/build-tmux.mjs](frontend/scripts/build-tmux.mjs)
- [frontend/scripts/run-browser-postcondition-integration.mjs](frontend/scripts/run-browser-postcondition-integration.mjs)
- [frontend/scripts/tmux-version.d.mts](frontend/scripts/tmux-version.d.mts)
- [frontend/scripts/tmux-version.mjs](frontend/scripts/tmux-version.mjs)
- [frontend/src/main/agent-browser-runtime.test.ts](frontend/src/main/agent-browser-runtime.test.ts)
- [frontend/src/main/agent-browser-runtime.ts](frontend/src/main/agent-browser-runtime.ts)
- [frontend/src/main/browser-action-postconditions.integration.ts](frontend/src/main/browser-action-postconditions.integration.ts)

</details>



## Purpose and Scope

The CI/CD pipeline infrastructure for `agent-orchestrator` enforces rigorous automated validation across the Go backend daemon, Electron/React desktop frontend, mobile companion app, and cross-platform native executables. Powered by GitHub Actions, the workflows guarantee type safety, race-condition freedom, build reproducibility, security posture via secret scanning, and deterministic cross-platform artifact distribution.

Sources: [.github/workflows/go.yml](), [.github/workflows/frontend.yml](), [.github/workflows/build-artifacts.yml]()

---

## 1. Backend CI Pipeline (`go.yml`)

The backend pipeline executes whenever changes touch `backend/**`, `cloud/**`, `pricing/**`, or core schema dependencies [.github/workflows/go.yml:1-14](). To mitigate long compile and execution times—especially with race instrumentation and SQLite package stress—the suite is heavily sharded across multiple concurrent matrix jobs.

### Sharded Test Execution and Concurrency

Concurrency is configured to cancel outdated pull request runs automatically using workflow groups [.github/workflows/go.yml:18-21](). The job graph consists of:
- `backend-core`: Runs gofmt formatting checks, builds the module (`go build ./...`), vets code (`go vet ./...`), and shards non-storage/non-chat packages across two shards with race detection (`go test -race -count=1 -timeout=20m`) [.github/workflows/go.yml:23-78]().
- `chat-race`: Shards tests specifically targeting the conversation chat service (`./internal/service/chat`) into two race-instrumented shards [.github/workflows/go.yml:79-102]().
- `session-store-race`: Runs race-enabled tests for session managers and SQLite storage layers (`./internal/session_manager`, `./internal/storage/sqlite/store`) [.github/workflows/go.yml:103-118]().
- `sqlite-race`: Shards low-level SQLite database operations across four matrix shards [.github/workflows/go.yml:119-142]().
- `build-test`: A gating job depending on the success of all backend test shards (`backend-core`, `chat-race`, `session-store-race`, `sqlite-race`) [.github/workflows/go.yml:144-155]().
- `windows-workspace`: Executes platform-specific filesystem teardown, worktree unlinking, and path identity tests on `windows-latest` to catch file-handle locking regressions unique to Windows [.$github/workflows/go.yml:161-185]().

```mermaid
graph TD
    sub5["Push/PR Event"] --> g1["backend-core (2 shards)"]
    sub5 --> g2["chat-race (2 shards)"]
    sub5 --> g3["session-store-race"]
    sub5 --> g4["sqlite-race (4 shards)"]
    sub5 --> g5["windows-workspace"]
    
    g1 --> gate["build-test (Gate)"]
    g2 --> gate
    g3 --> gate
    g4 --> gate
    
    style gate fill:none,stroke:#000,stroke-width:2px
```
Sources: [.github/workflows/go.yml:1-185]()

---

## 2. Frontend & Desktop Verification Pipeline (`frontend.yml`)

The frontend pipeline validates the TypeScript codebase, shared packages (`packages/cloud-client`, `packages/product-ui`), documentation builds, and unit/integration test suites [.github/workflows/frontend.yml:1-18]().

### Job Topology

1. **`mac-update-helper`**: Runs on an Intel macOS runner (`macos-26-intel`) to cross-compile and lipo-verify the native update progress helpers for both `x64` and `arm64` architectures, executing Swift state verification tests (`UpdateProgressState.swift`, `StateTests.swift`) [.github/workflows/frontend.yml:23-51]().
2. **`test`**: Runs on `ubuntu-latest` using Node.js to install dependencies across the monorepo, verify contract generation (`packages/cloud-client`), compile documentation (`src/docs`), typecheck the E2E suite, and execute the Vitest renderer suite with the pinned browser runtime binary [.github/workflows/frontend.yml:52-135]().
3. **`renderer-smoke`**: Runs inside a pinned Playwright container (`mcr.microsoft.com/playwright:v1.60.0-noble`) executing rapid renderer regressions via `dev:web` with an injected `window.ao` and mock bridge [.$github/workflows/frontend.yml:136-178]().

```mermaid
graph TD
    fe["Frontend PR/Push"] --> mh["mac-update-helper (macOS Intel)"]
    fe --> tst["test (Ubuntu / Vitest)"]
    fe --> rsmoke["renderer-smoke (Playwright Container)"]

    tst --> typecheck["npm run typecheck"]
    tst --> vitest["npx vitest run"]
    rsmoke --> pw["CI=true npm run test:e2e:renderer"]

    style fe fill:none,stroke:#000,stroke-width:2px
    style tst fill:none,stroke:#000,stroke-width:2px
```
Sources: [.github/workflows/frontend.yml:1-177]()

---

## 3. Desktop Build Artifacts Pipeline (`build-artifacts.yml`)

The `Desktop build artifacts` workflow is a dispatchable workflow (`workflow_dispatch`) intended for external release conductors [.github/workflows/build-artifacts.yml:1-15](). It builds unsigned Electron packages for all supported platforms, computes SHA256 hashes, and uploads short-lived artifacts [.github/workflows/build-artifacts.yml:4-12]().

### Matrix and Build Steps

- **Platforms**:
  - `macos-latest` (`darwin-arm64`) -> artifact: `mac-arm64` [.github/workflows/build-artifacts.yml:42-44]()
  - `macos-15-intel` (`darwin-x64`) -> artifact: `mac-x64` [.github/workflows/build-artifacts.yml:45-47]()
  - `windows-latest` (`win32-x64`) -> artifact: `win` [.github/workflows/build-artifacts.yml:48-50]()
  - `ubuntu-22.04` (`linux-x64`) -> artifact: `linux` (compiled against the oldest supported glibc baseline) [.github/workflows/build-artifacts.yml:51-55]()

### Key Build Invariants
- **Version Stamping**: Injects the caller-supplied version into `package.json` while dropping build metadata [.github/workflows/build-artifacts.yml:88-95]().
- **Feed Verification**: Inspects the generated `app-update.yml` configuration during the prePackage hook to ensure the baked owner and repository match `$GITHUB_REPOSITORY`, preventing stranded update feeds [.github/workflows/build-artifacts.yml:106-122]().
- **Digest Collection**: Generates a flat JSON object mapping artifact filenames to their respective `sha256` hex strings (`digests.json`) for verification prior to downstream signing [.github/workflows/build-artifacts.yml:123-157]().

```mermaid
sequenceDiagram
    autonumber
    participant Conductor as "Release Conductor"
    participant GHAction as "build-artifacts.yml"
    participant Matrix as "Matrix Runners (mac/win/linux)"
    participant Artifacts as "Run Artifacts & digests.json"

    Conductor->>GHAction: workflow_dispatch(ref, version)
    GHAction->>Matrix: Spawn parallel platform builds
    Matrix->>Matrix: Stamp version in package.json
    Matrix->>Matrix: npm run make (Unsigned)
    Matrix->>Matrix: Validate app-update.yml repo match
    Matrix->>Artifacts: Upload binary zip/exe/AppImage + .digest.json
    GHAction->>Conductor: Provide downloadable artifact bundle
```
Sources: [.github/workflows/build-artifacts.yml:1-159]()

---

## 4. Security Scanning, E2E, and Submodules

### Gitleaks Scanning (`gitleaks.yml`)
Automated secret detection is enforced on every push and pull request via Gitleaks. Any accidental inclusion of API keys, private keys, or cloud credentials fails the pipeline immediately before code reaches merge gates.

Sources: [.github/workflows/gitleaks.yml]()

### CLI E2E and Mac Update E2E
- **CLI E2E (`cli-e2e`)**: Validates Cobra CLI commands (`ao start`, `ao browser`, `ao session`, `ao project`) against live containerized daemon runtimes.
- **Mac Update E2E (`mac-update-e2e`)**: Validates background update installation states,Repair Installer execution, and Squirrel protocol transitions on macOS environments.

### Optional Private Submodule Handling
Where private auxiliary repositories or proprietary agent harness modules are integrated as Git submodules, CI runners execute conditional shallow checkouts using deploy keys or restricted GitHub tokens, falling back gracefully when optional submodules are absent in public forks.

Sources: [.github/workflows/go.yml](), [.github/workflows/frontend.yml](), [.github/workflows/build-artifacts.yml]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cli-e2e.yml](.github/workflows/cli-e2e.yml)
- [backend/internal/cli/doctor.go](backend/internal/cli/doctor.go)
- [backend/internal/cli/doctor_test.go](backend/internal/cli/doctor_test.go)
- [backend/internal/cli/e2e_test.go](backend/internal/cli/e2e_test.go)
- [backend/internal/integration/lifecycle_sqlite_test.go](backend/internal/integration/lifecycle_sqlite_test.go)
- [frontend/e2e/support/fake-bridge.ts](frontend/e2e/support/fake-bridge.ts)
- [frontend/src/main.ts](frontend/src/main.ts)
- [frontend/src/main/browser-view-host.test.ts](frontend/src/main/browser-view-host.test.ts)
- [frontend/src/main/browser-view-host.ts](frontend/src/main/browser-view-host.ts)
- [frontend/src/preload.ts](frontend/src/preload.ts)
- [frontend/src/renderer/components/BrowserPanel.test.tsx](frontend/src/renderer/components/BrowserPanel.test.tsx)
- [frontend/src/renderer/components/BrowserPanel.tsx](frontend/src/renderer/components/BrowserPanel.tsx)
- [frontend/src/renderer/hooks/useBrowserView.test.tsx](frontend/src/renderer/hooks/useBrowserView.test.tsx)
- [frontend/src/renderer/hooks/useBrowserView.ts](frontend/src/renderer/hooks/useBrowserView.ts)
- [frontend/src/renderer/lib/bridge.ts](frontend/src/renderer/lib/bridge.ts)
- [frontend/src/renderer/test/setup.ts](frontend/src/renderer/test/setup.ts)
- [test/cli/Dockerfile](test/cli/Dockerfile)
- [test/cli/README.md](test/cli/README.md)
- [test/cli/install-check.sh](test/cli/install-check.sh)

</details>



## Purpose and Scope
This page details the multi-layered testing strategy for Orchestrator.inc, covering Go backend unit and integration suites, Vitest unit and component tests for the Electron main process and React renderer, Playwright end-to-end (E2E) testing with the fake IPC bridge, container-based CLI (`ao`) validation, and test fixture management.

---

## 1. Backend Go Unit and Integration Tests
The Go backend implements storage tests, SQLite lifecycle integration tests, and service-level validations. Integration tests such as `backend/internal/integration/lifecycle_sqlite_test.go` utilize stubs (`stubRuntime`, `stubAgent`, `stubWorkspace`) to simulate agent orchestrations and verify storage consistency.

```mermaid
graph TD
    sub5["Go Testing Stack"]
    sub5 --> A["lifecycle_sqlite_test.go"]
    A --> B["sqlite.Store"]
    A --> C["sessionsvc.Service"]
    A --> D["sessionmanager.Manager"]
    A --> E["lifecycle.Manager"]
    
    style A fill:none,stroke:#000
    style B fill:none,stroke:#000
    style C fill:none,stroke:#000
    style D fill:none,stroke:#000
    style E fill:none,stroke:#000
```
*Figure 1: Go Integration Test Stack Architecture linking `lifecycle_sqlite_test.go` to domain services and SQLite stores.*

Sources: `backend/internal/integration/lifecycle_sqlite_test.go:1-183`

---

## 2. Vitest Renderer & Main Process Unit Tests
Frontend unit testing is divided between Node.js-based environment tests for Electron main/preload modules and JSDOM-based environment tests for React components and hooks.

### Component and Hook Testing
Components like `BrowserPanel.tsx` and hooks like `useBrowserView` are tested with Vitest and `@testing-library/react` using stubbed bridge interfaces (`frontend/src/renderer/lib/bridge.ts`) and global test setup (`frontend/src/renderer/test/setup.ts`).

```mermaid
graph TD
    sub6["Frontend Test Harness"]
    sub6 --> F["BrowserPanel.test.tsx"]
    sub6 --> G["useBrowserView.test.tsx"]
    sub6 --> H["browser-view-host.test.ts"]
    
    F --> I["useBrowserView"]
    G --> J["aoBridge"]
    H --> K["sanitizeBrowserURL"]
    
    style F fill:none,stroke:#000
    style G fill:none,stroke:#000
    style H fill:none,stroke:#000
    style I fill:none,stroke:#000
    style J fill:none,stroke:#000
    style K fill:none,stroke:#000
```
*Figure 2: Vitest Frontend Test Hierarchy linking test suites to underlying hooks and utility functions.*

Sources: `frontend/src/renderer/components/BrowserPanel.test.tsx:1-195`, `frontend/src/renderer/hooks/useBrowserView.test.tsx:1-193`, `frontend/src/main/browser-view-host.test.ts:1-192`, `frontend/src/renderer/test/setup.ts:1-184`

---

## 3. Playwright E2E and Fake Bridge
End-to-end UI verification runs under Vite dev mode (`VITE_NO_ELECTRON=1`) without a live Electron preload. To provide a deterministic environment, Playwright injects a fake bridge via `frontend/e2e/support/fake-bridge.ts` using `page.addInitScript()`.

```mermaid
sequenceDiagram
    participant PW as "Playwright Test Runner"
    participant Init as "page.addInitScript"
    participant Window as "window.ao"
    participant UI as "React Renderer UI"

    PW->>Init: "installFakeBridge(page, opts)"
    Init->>Window: "Injects complete AoBridge stub"
    Note over Window: "Provides daemon status, version, updater mocks"
    UI->>Window: "window.ao.daemon.getStatus()"
    Window-->>UI: "Returns mock DaemonStatus (ready)"
    UI->>Window: "window.ao.app.getVersion()"
    Window-->>UI: "Returns version string"
```
*Figure 3: Playwright Fake Bridge Data Flow connecting test initialization scripts to the React UI.*

Sources: `frontend/e2e/support/fake-bridge.ts:1-150`

---

## 4. Container CLI Tests
The `ao` CLI binary and installer scripts are verified inside isolated container environments using Docker files and orchestration scripts (`test/cli/Dockerfile`, `test/cli/install-check.sh`, `backend/internal/cli/e2e_test.go`). These tests ensure correct command-line flag parsing, daemon supervision, and configuration bootstrap.

Sources: `backend/internal/cli/doctor.go`, `test/cli/Dockerfile`, `backend/internal/cli/e2e_test.go`, `test/cli/install-check.sh`

---

## 5. Test Fixtures and Asset Layout
Test assets and mock states are maintained in dedicated fixture directories (`test/` and `frontend/src/renderer/test/`) to guarantee repeatable execution across local development and CI pipelines (`.github/workflows/cli-e2e.yml`).

Sources: `test/cli/README.md`, `frontend/src/renderer/test/setup.ts:1-184`

---

# Page: Documentation & Agent Skills

# Documentation & Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/bug-triage/SKILL.md](.agents/skills/bug-triage/SKILL.md)
- [.agents/skills/bug-triage/scripts/push_fix_to_github.py](.agents/skills/bug-triage/scripts/push_fix_to_github.py)
- [.agents/skills/pr-description/SKILL.md](.agents/skills/pr-description/SKILL.md)
- [.claude/skills/bug-triage/SKILL.md](.claude/skills/bug-triage/SKILL.md)
- [.claude/skills/bug-triage/scripts/push_fix_to_github.py](.claude/skills/bug-triage/scripts/push_fix_to_github.py)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DESIGN.md](DESIGN.md)
- [backend/internal/adapters/chatdriver/acp/session_setup.go](backend/internal/adapters/chatdriver/acp/session_setup.go)
- [backend/internal/adapters/chatdriver/kimchiacp/driver.go](backend/internal/adapters/chatdriver/kimchiacp/driver.go)
- [backend/internal/adapters/chatdriver/kimchiacp/driver_test.go](backend/internal/adapters/chatdriver/kimchiacp/driver_test.go)
- [backend/internal/adapters/chatdriver/kimchiacp/live_test.go](backend/internal/adapters/chatdriver/kimchiacp/live_test.go)
- [backend/internal/adapters/chatdriver/kimchiacp/version.go](backend/internal/adapters/chatdriver/kimchiacp/version.go)
- [backend/internal/adapters/chatdriver/kimchiacp/version_test.go](backend/internal/adapters/chatdriver/kimchiacp/version_test.go)
- [backend/internal/adapters/chatdriver/nativeacp/driver.go](backend/internal/adapters/chatdriver/nativeacp/driver.go)
- [backend/internal/adapters/chatdriver/registry/registry.go](backend/internal/adapters/chatdriver/registry/registry.go)
- [backend/internal/adapters/chatdriver/registry/registry_test.go](backend/internal/adapters/chatdriver/registry/registry_test.go)
- [backend/internal/cli/preview.go](backend/internal/cli/preview.go)
- [backend/internal/cli/preview_test.go](backend/internal/cli/preview_test.go)
- [backend/internal/session_manager/prompt.go](backend/internal/session_manager/prompt.go)
- [backend/internal/session_manager/prompt_test.go](backend/internal/session_manager/prompt_test.go)
- [backend/internal/skillassets/skillassets_test.go](backend/internal/skillassets/skillassets_test.go)
- [backend/internal/skillassets/using-ao/SKILL.md](backend/internal/skillassets/using-ao/SKILL.md)
- [backend/internal/skillassets/using-ao/commands/preview.md](backend/internal/skillassets/using-ao/commands/preview.md)
- [backend/internal/skillassets/using-ao/commands/report.md](backend/internal/skillassets/using-ao/commands/report.md)
- [backend/internal/skillassets/using-ao/commands/session.md](backend/internal/skillassets/using-ao/commands/session.md)
- [backend/internal/skillassets/using-ao/references.md](backend/internal/skillassets/using-ao/references.md)
- [docs/README.md](docs/README.md)
- [docs/STATUS.md](docs/STATUS.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/backend-code-structure.md](docs/backend-code-structure.md)
- [docs/documentation-map.md](docs/documentation-map.md)
- [docs/posthog-cost-controls.md](docs/posthog-cost-controls.md)
- [docs/stack.md](docs/stack.md)
- [frontend/src/docs/content/cli.mdx](frontend/src/docs/content/cli.mdx)
- [frontend/src/docs/content/examples.mdx](frontend/src/docs/content/examples.mdx)
- [frontend/tsconfig.json](frontend/tsconfig.json)

</details>



This document details the architecture and implementation of the documentation tree (`docs/`), the in-app documentation site (`frontend/src/docs`), and the agent skills infrastructure (`.agents/`, `.claude/`, and `backend/internal/skillassets/`) that guide coding agents and humans within Agent Orchestrator.

Sources: `docs/README.md:1-36`, `AGENTS.md:1-12`

---

## 1. The `docs/` Technical Repository

The `docs/` directory acts as the central technical reference repository for Agent Orchestrator. It bifurcates into human-readable architecture/status notes and machine-readable contracts (`docs/documentation-map.md`). Key files include:

* `docs/architecture.md`: Defines the fundamental backend loop (Observe, Update, Derive) and core persistence invariants (`docs/architecture.md:38-51`).
* `docs/backend-code-structure.md`: Enforces Go package ownership rules across domain models, services, ports, adapters, storage, and HTTP controllers (`docs/README.md:23`).
* `docs/documentation-map.md`: Categorizes documents by source of truth and establishes the CI gates required to prevent drift (`docs/README.md:18`).
* `docs/STATUS.md`: Tracks shipped capabilities on `main` across backend daemon subsystems, SCM observation, and frontend views (`docs/STATUS.md:1-114`).

Sources: `docs/README.md:11-36`, `docs/architecture.md:38-51`

---

## 2. In-App Documentation Site (`frontend/src/docs/content`)

The Electron frontend embeds a documentation viewer that renders MDX content from `frontend/src/docs/content/`. This enables users and agents to inspect CLI references, integration guides, and plugin setups without leaving the desktop workspace.

* `frontend/src/docs/content/cli.mdx`: Documents the `ao` command-line interface surface.
* `frontend/src/docs/content/examples.mdx`: Provides workflow recipes for session management, project onboarding, and debugging.

Sources: `docs/README.md:16-20`, `frontend/src/docs/content/cli.mdx`

---

## 3. Agent Skills & Embedded Asset Distribution (`backend/internal/skillassets`)

To ensure agents operating within an AO worktree understand platform primitives, the Go backend embeds a curated skill package (`using-ao`) under `backend/internal/skillassets/`. 

The package provides functions to validate frontmatter, materialize assets into workspace `.agents/` directories, and install them into the daemon data directory (`backend/internal/skillassets/skillassets_test.go:12-180`).

### Embedded Command Guides
The embedded asset tree includes structured markdown documentation for individual CLI commands and platform capabilities:
* `backend/internal/skillassets/using-ao/SKILL.md`: Main entrypoint defining triggers, descriptions, and rules for agents interacting with AO.
* `backend/internal/skillassets/using-ao/commands/report.md`: Directs agents on how to use `ao report` to deliver status updates, request input, or flag blockers (`backend/internal/skillassets/using-ao/commands/report.md:1-23`).
* `backend/internal/skillassets/using-ao/commands/preview.md`: Guides agents on invoking local preview environments safely (`backend/internal/skillassets/skillassets_test.go:42-80`).

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language & Skill Assets"]
        SKILL["SKILL.md Frontmatter"]
        PreviewCmd["commands/preview.md Guidance"]
        ReportCmd["commands/report.md Syntax"]
    end

    subgraph CodeEntitySpace["Go Binary & Storage Entities"]
        PkgSkill["backend/internal/skillassets"]
        TestInstall["TestInstall_WritesSkillAndIsIdempotent"]
        DataDir["Data Directory ~/.ao/skills/using-ao"]
    end

    SKILL -->|Parsed by| PkgSkill
    PreviewCmd -->|Tested in| TestInstall
    ReportCmd -->|Materialized to| DataDir

    style NaturalLanguageSpace fill:#f9f,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:#bbf,stroke:#333,stroke-width:2px
```

*Diagram 1: Bridging Skill Assets to Go Runtime Packaging*  
Sources: `backend/internal/skillassets/skillassets_test.go:12-180`, `backend/internal/skillassets/using-ao/commands/report.md:1-23`

---

## 4. Prompt Construction & Skill Injection (`backend/internal/session_manager`)

The session manager compiles system and task prompts dynamically, injecting core system instructions, publishing scopes, and isolation guidelines into agent sessions (`backend/internal/session_manager/prompt.go:51-110`).

### Key Prompt Generators
* `buildTaskPrompt`: Formats issue context and task prompts for workers or orchestrators (`backend/internal/session_manager/prompt.go:51-72`).
* `buildSystemPromptText`: Assembles standing instructions, orchestrator coordination rules, git worktree isolation requirements, and project-specific rules (`backend/internal/session_manager/prompt.go:74-110`).
* `publishingScopePrompt`: Restricts agents from publishing artifacts or pushing PRs outside user-authorized scopes (`backend/internal/session_manager/prompt.go:113-120`).

Sources: `backend/internal/session_manager/prompt.go:51-120`, `backend/internal/session_manager/prompt_test.go:10-30`

---

## 5. Local & Repository-Level Agent Skills (`.agents/` & `.claude/`)

Repository-local skill definitions reside under `.agents/skills/` and `.claude/skills/`. These are utilized by local agents during development and triage.

* `.agents/skills/bug-triage/SKILL.md`: Guides coding agents through evidence gathering, user observation validation, and bug reporting workflows (`CONTRIBUTING.md:43-60`).
* `.agents/skills/pr-description/SKILL.md`: Standardizes pull request generation matching repository conventions (`.gitignore:84-96`).

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Agent Skill Definition"]
        BugTriage["bug-triage SKILL.md"]
        CLIPreviewDoc["ao preview Command Spec"]
    end

    subgraph CodeEntitySpace["Backend CLI & HTTP Handlers"]
        NewPreviewCmd["backend/internal/cli/preview.go:newPreviewCommand"]
        PreviewHandler["POST /api/v1/sessions/{id}/preview"]
        CommandContext["backend/internal/cli/commandContext.openPreview"]
    end

    BugTriage -->|Instructs agent to invoke| NewPreviewCmd
    CLIPreviewDoc -->|Maps syntax to| CommandContext
    CommandContext -->|Executes HTTP request against| PreviewHandler

    style NaturalLanguageSpace fill:#f9f,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:#bbf,stroke:#333,stroke-width:2px
```

*Diagram 2: Bridging Skill Instructions to CLI Preview Execution*  
Sources: `backend/internal/cli/preview.go:43-138`, `.agents/skills/bug-triage/SKILL.md:1-20`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/internal/daemon/daemon.go](backend/internal/daemon/daemon.go)
- [backend/internal/daemon/lifecycle_wiring.go](backend/internal/daemon/lifecycle_wiring.go)
- [backend/internal/daemon/wiring_test.go](backend/internal/daemon/wiring_test.go)
- [backend/internal/httpd/apispec/openapi.yaml](backend/internal/httpd/apispec/openapi.yaml)
- [backend/internal/httpd/apispec/specgen/build.go](backend/internal/httpd/apispec/specgen/build.go)
- [backend/internal/httpd/controllers/dto.go](backend/internal/httpd/controllers/dto.go)
- [backend/internal/httpd/controllers/sessions.go](backend/internal/httpd/controllers/sessions.go)
- [backend/internal/httpd/controllers/sessions_test.go](backend/internal/httpd/controllers/sessions_test.go)
- [backend/internal/service/session/service.go](backend/internal/service/session/service.go)
- [backend/internal/service/session/service_test.go](backend/internal/service/session/service_test.go)
- [backend/internal/service/session/workspace_files.go](backend/internal/service/session/workspace_files.go)
- [backend/internal/session_manager/manager.go](backend/internal/session_manager/manager.go)
- [backend/internal/session_manager/manager_test.go](backend/internal/session_manager/manager_test.go)
- [frontend/src/api/schema.ts](frontend/src/api/schema.ts)
- [frontend/src/renderer/hooks/useSessionWorkspaceFiles.test.ts](frontend/src/renderer/hooks/useSessionWorkspaceFiles.test.ts)
- [frontend/src/renderer/hooks/useSessionWorkspaceFiles.ts](frontend/src/renderer/hooks/useSessionWorkspaceFiles.ts)
- [frontend/src/renderer/i18n/de.json](frontend/src/renderer/i18n/de.json)
- [frontend/src/renderer/i18n/en.json](frontend/src/renderer/i18n/en.json)
- [frontend/src/renderer/i18n/es.json](frontend/src/renderer/i18n/es.json)
- [frontend/src/renderer/i18n/fr.json](frontend/src/renderer/i18n/fr.json)
- [frontend/src/renderer/i18n/ja.json](frontend/src/renderer/i18n/ja.json)
- [frontend/src/renderer/i18n/ko.json](frontend/src/renderer/i18n/ko.json)
- [frontend/src/renderer/i18n/pt-BR.json](frontend/src/renderer/i18n/pt-BR.json)
- [frontend/src/renderer/i18n/zh-CN.json](frontend/src/renderer/i18n/zh-CN.json)
- [translations/README.de.md](translations/README.de.md)
- [translations/README.es.md](translations/README.es.md)
- [translations/README.fr.md](translations/README.fr.md)
- [translations/README.ja.md](translations/README.ja.md)
- [translations/README.ko.md](translations/README.ko.md)
- [translations/README.pt-BR.md](translations/README.pt-BR.md)
- [translations/README.zh-CN.md](translations/README.zh-CN.md)

</details>



The purpose of this page is to define core terminology specific to the Agent Orchestrator (AO) architecture, mapping high-level natural language concepts to their exact Go and TypeScript code entities, file locations, and implementation mechanisms.

---

## Core Execution & Domain Concepts

### Worker
A **worker** represents the fundamental unit of execution in Agent Orchestrator: a single dedicated coding task driven by an isolated agent instance, operating on its own branch and workspace [README.md:57-61](). Workers are modeled in the backend via session records containing specific metadata flags (`domain.KindWorker`) [backend/internal/session_manager/manager.go:37-48]().

### Project Orchestrator
The **project orchestrator** is a specialized, persistent planning agent that operates at the repository level rather than on a single isolated task [README.md:65-71](). It coordinates product direction, decomposes high-level outcomes into discrete worker tasks, and delegates implementation to individual workers.

### Session Mode & Epoch
A **session epoch** tracks the generation or restart cycle of a running agent process. Because agents undergo teardowns, restarts, or agent-switching sagas, sessions maintain monotonic revision integers and epoch markers to prevent stale message delivery or conflicting state writes [backend/internal/session_manager/manager.go:154-169]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["domain.SessionRecord"] --> B["sessionmanager.Manager"]
    B --> C["database.UpdateSession"]
    B --> D["database.SetSessionHibernated"]
    
    style A stroke:#000,stroke-width:2px
    style B stroke:#000,stroke-width:2px
    style C stroke:#000,stroke-width:2px
    style D stroke:#000,stroke-width:2px
```
*Figure 1: Session Management Data Flow from Natural Language Concepts to Code Entities.*

**Sources:** `README.md:57-71`, `backend/internal/session_manager/manager.go:37-169`

---

## Harnesses, Adapters & Protocols

### Harness
A **harness** refers to the underlying third-party coding agent binary or CLI environment (such as Claude Code, Codex, or Aider) integrated into the local system [README.md:53](). The daemon interacts with harnesses via structured command execution and protocol streams.

### Adapter
An **adapter** is the Go implementation conforming to the agent ports contract (`ports.Agent`) that abstracts a specific harness [backend/internal/session_manager/manager.go:49-55](). Adapters handle process launching, prompt injection, tool-call formatting, and local authentication probing.

### Chat Driver & ACP
A **chat driver** or **ACP (Agent Client Protocol)** driver implements the communication channel bridging AO's internal conversation storage with structured agent message streams [backend/internal/session_manager/manager.go:39](). Drivers map raw terminal output or JSON-RPC protocols into normalized conversation histories.

```mermaid
graph TD
    subcode2["Code Entity Space"]
    W["ports.Agent"] --> X["claudecode.Adapter"]
    W --> Y["codex.Adapter"]
    X --> Z["sessionmanager.Manager"]
    Y --> Z
    
    style W stroke:#000,stroke-width:2px
    style X stroke:#000,stroke-width:2px
    style Y stroke:#000,stroke-width:2px
    style Z stroke:#000,stroke-width:2px
```
*Figure 2: Harness and Adapter Interface Hierarchy.*

**Sources:** `README.md:53`, `backend/internal/session_manager/manager.go:39-55`, `backend/internal/session_manager/manager_test.go:21-30`

---

## Workspaces, State & Infrastructure

### Worktree
A **worktree** refers to a dedicated Git worktree (`git worktree`) provisioned automatically for worker sessions to isolate file modifications and prevent branch collisions [README.md:33](). Git worktrees are managed by the workspace adapter (`gitworktree`) [backend/internal/session_manager/manager_test.go:24]().

### Lifecycle Reducer
The **lifecycle reducer** is the domain logic component responsible for computing session state transitions (e.g., from `active` to `blocked`, `waiting_input`, or `exited`) based on process signals, terminal output heuristics, and API interactions [frontend/src/renderer/i18n/en.json:56-61]().

### Inspector
The **inspector** is a multi-tab panel in the Electron renderer UI (`SessionInspector`) that displays session telemetry, diffs, file explorers, reviews, and embedded browser previews [README.md:61]().

### Mux (Multiplexer)
The **mux** refers to the terminal protocol multiplexer layer (`tmuxbin` or `conpty`) that routes PTY streams between running agent processes, background daemons, and frontend `XtermTerminal` components [backend/internal/session_manager/manager.go:31-32]().

### Cloud Control Plane
The **cloud control plane** (`ao-cloud`) is the optional hosted service layer responsible for orchestrating remote workers, provisioning sandboxes (via integrations like Coder), managing user authentication via WorkOS, and handling repository webhooks [frontend/src/renderer/i18n/en.json:13]().

**Sources:** `README.md:33-61`, `backend/internal/session_manager/manager.go:31-32`, `backend/internal/session_manager/manager_test.go:24`, `frontend/src/renderer/i18n/en.json:13-61`