<!-- source: DeepWiki mcp.deepwiki.com · repo siteboon/claudecodeui · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.release-it.json](.release-it.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/README.de.md](docs/README.de.md)
- [docs/README.id.md](docs/README.id.md)
- [docs/README.ja.md](docs/README.ja.md)
- [docs/README.ko.md](docs/README.ko.md)
- [docs/README.ru.md](docs/README.ru.md)
- [docs/README.tr.md](docs/README.tr.md)
- [docs/README.zh-CN.md](docs/README.zh-CN.md)
- [docs/README.zh-TW.md](docs/README.zh-TW.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [server/shared/types.ts](server/shared/types.ts)
- [src/modules/project-workspace/hooks/useProjectsState.ts](src/modules/project-workspace/hooks/useProjectsState.ts)
- [src/shared/types.ts](src/shared/types.ts)

</details>



CloudCLI (formerly Claude Code UI) is a high-performance web, desktop, and mobile interface designed to unify AI-assisted coding agent CLIs including Claude Code, Cursor CLI, Codex, and OpenCode [package.json:2-6](), [README.md:3-5](). By abstracting terminal-heavy workflows into a responsive IDE-like experience, CloudCLI enables seamless multi-provider session management, real-time streaming conversations, integrated file exploration, git operations, and terminal access across devices [README.md:55-65]().

## Purpose and Scope

The primary objective of CloudCLI is to bridge the gap between headless CLI AI agents and the need for a visual, persistent workspace. It acts as an orchestration layer that discovers local sessions, manages provider configurations, and exposes a unified REST and WebSocket API surface.

Core architectural objectives include:
- **Unified Provider Interface:** Abstract multiple agent backends under a consistent WebSocket and REST contract [README.md:3-5](), [CHANGELOG.md:10]().
- **Automatic Session Discovery:** Scan and index local filesystem stores such as `~/.claude/projects/`, Cursor SQLite stores, and OpenCode databases [README.md:115-120](), [CHANGELOG.md:50]().
- **Multi-Device Mobility:** Deliver a responsive, touch-optimized user experience for desktop, tablet, and mobile browsers [README.md:57-58]().
- **Extensibility:** Support custom UI tabs, backend services, and tools via a pluggable module and plugin architecture [README.md:63-64]().

Sources: [package.json:2-6](), [README.md:1-16](), [README.md:55-65](), [CHANGELOG.md:10]()

## High-Level Architecture & Deployment Modes

CloudCLI utilizes a client-server architecture consisting of a React Single Page Application (SPA) built with Vite on the frontend [package.json:33-35]() and an Express.js backend server handling process spawning, file system watchers, and WebSocket message dispatch [package.json:99](), [package.json:126](). 

The system supports four distinct deployment modes to fit local development, isolated sandboxing, desktop environments, and fully managed cloud workflows:
1. **npx Self-Hosted:** Instant execution on local hosts via `npx @cloudcli-ai/cloudcli` [README.md:81-85]().
2. **Docker Sandboxes:** Isolated microVM execution using the `sbx` CLI for enhanced security [README.md:98-106]().
3. **Electron Desktop App:** Native companion app providing tray integration, window management, and protocol handling (`cloudcli://`) [package.json:37-43](), [package.json:88-95](), [README.md:110-117]().
4. **CloudCLI Cloud:** Containerized, fully managed cloud environments with persistent multi-user access [README.md:71-75]().

### System Architecture: Natural Language to Code Entity Space

```mermaid
graph TB
    subgraph "Natural Language Space (UI)"
        User["User Interface<br/>src/modules/chat/ChatMessagesPane.tsx"]
        WSContext["WebSocket Transport<br/>WebSocketContext.tsx"]
    end

    subgraph "Orchestration Layer (Backend)"
        Express["Express Server<br/>server/index.ts"]
        ProviderAdapter["Provider Adapters<br/>server/modules/providers/"]
        SessionStore["Session Service<br/>server/modules/sessions/"]
    end

    subgraph "Code Entity Space (System)"
        ClaudeSDK["@anthropic-ai/claude-agent-sdk"]
        CursorDB["Cursor SQLite Store<br/>store.db"]
        OpenCodeSDK["@opencode-ai/sdk"]
        FileSystem["File Watcher<br/>chokidar"]
        GitProcess["Git Runner<br/>git.routes.ts"]
    end

    User --> WSContext
    WSContext -- "JSON WS Frames" --> Express
    Express --> ProviderAdapter
    ProviderAdapter -- "SDK Query / Spawn" --> ClaudeSDK
    ProviderAdapter -- "SQL Query" --> CursorDB
    ProviderAdapter -- "SDK Execution" --> OpenCodeSDK
    Express --> GitProcess
    SessionStore -- "Filesystem Scan" --> FileSystem
```
Sources: [package.json:6-9](), [package.json:172-185](), [README.md:57-65](), [CHANGELOG.md:50]()

## Core Feature Set

CloudCLI provides a comprehensive suite of development tools integrated directly alongside agent conversations:
- **Interactive Chat Interface:** Streaming markdown, tool call rendering, background task management, and prompt queuing [README.md:58-59](), [CHANGELOG.md:77]().
- **Integrated Terminal (PTY):** Direct shell access backed by `node-pty` and `xterm.js` [package.json:59](), [package.json:194]().
- **File & Git Explorer:** Syntax-highlighted code editing via CodeMirror and visual Git staging/branch management [package.json:173-180](), [README.md:60-61]().
- **Browser Use Panel:** Built-in browser automation tools for agent web research and testing [CHANGELOG.md:10](), [README.md:62]().
- **Extensible Plugin System:** Git-based plugin installation adding custom backend routes and frontend tabs [README.md:63-64]().

Sources: [package.json:171-202](), [README.md:55-65](), [CHANGELOG.md:10]()

## Component Mapping and Code Entities

```mermaid
graph LR
    subgraph "Frontend Modules (src/)"
        Workspace["ProjectWorkspace<br/>useProjectsState.ts"]
        Editor["Code Editor<br/>@uiw/react-codemirror"]
        Terminal["Terminal Shell<br/>Terminal.tsx"]
    end

    subgraph "Backend Modules (server/)"
        ProjectRoutes["Projects API<br/>server/modules/projects/"]
        GitRoutes["Git API<br/>git.routes.ts"]
        ProviderRoutes["Providers API<br/>provider.routes.ts"]
    end

    subgraph "Persistence and Storage"
        SQLiteDB["Better-SQLite3 DB<br/>better-sqlite3"]
        ConfigFile["Claude Config<br/>~/.claude/config.json"]
        SessionTranscript["JSONL Transcripts<br/>server/modules/providers/claude/"]
    end

    Workspace --> ProjectRoutes
    Editor --> ProjectRoutes
    Terminal --> ProviderRoutes
    ProjectRoutes --> SQLiteDB
    GitRoutes --> ConfigFile
    ProviderRoutes --> SessionTranscript
```
Sources: [package.json:34](), [package.json:197](), [src/modules/project-workspace/hooks/useProjectsState.ts:1]()

## Related Child Documentation

For detailed technical specifications, implementation guides, and structural layouts, refer to the following child pages:

- **[Getting Started](#1.1)** — Installation via npx, global npm, or Docker; port and environment configuration; onboarding flows; first-run project discovery.
- **[Repository Layout and Module Conventions](#1.2)** — Detailed monorepo map covering `src/modules`, `server/modules`, shared types, `electron/`, `docker/`, `plugins/`, and `.agents` skill standards.

Sources: [Wiki Table of Contents]()

---

