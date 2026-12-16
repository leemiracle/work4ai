<!-- source: DeepWiki mcp.deepwiki.com · repo OrchestratorInc/agent-orchestrator · page 1 Overview · fetched 2026-11-16 -->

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

