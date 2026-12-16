# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [docs/README.de.md](docs/README.de.md)
- [docs/README.id.md](docs/README.id.md)
- [docs/README.ja.md](docs/README.ja.md)
- [docs/README.ko.md](docs/README.ko.md)
- [docs/README.ru.md](docs/README.ru.md)
- [docs/README.tr.md](docs/README.tr.md)
- [docs/README.zh-CN.md](docs/README.zh-CN.md)
- [docs/README.zh-TW.md](docs/README.zh-TW.md)
- [server/modules/cli/cli.service.ts](server/modules/cli/cli.service.ts)
- [server/modules/providers/services/provider-token-usage.service.ts](server/modules/providers/services/provider-token-usage.service.ts)
- [server/modules/providers/tests/claude-context-window.test.ts](server/modules/providers/tests/claude-context-window.test.ts)
- [src/modules/auth/context/AuthContext.tsx](src/modules/auth/context/AuthContext.tsx)
- [src/modules/auth/tests/authErrorMessages.test.tsx](src/modules/auth/tests/authErrorMessages.test.tsx)
- [src/modules/auth/tests/authTokenRefreshRemount.test.tsx](src/modules/auth/tests/authTokenRefreshRemount.test.tsx)
- [src/modules/chat/modals/CommandResultModal.tsx](src/modules/chat/modals/CommandResultModal.tsx)
- [src/modules/onboarding/Onboarding.tsx](src/modules/onboarding/Onboarding.tsx)
- [src/modules/onboarding/tests/onboardingErrorMessages.test.tsx](src/modules/onboarding/tests/onboardingErrorMessages.test.tsx)
- [src/shared/tests/readApiErrorMessage.test.ts](src/shared/tests/readApiErrorMessage.test.ts)
- [vite.config.js](vite.config.js)

</details>



## Purpose and Scope
This page details the installation procedures, environment configuration, port binding rules, onboarding lifecycles, and first-run project discovery mechanisms for CloudCLI (formerly Claude Code UI). It bridges user intent to internal code entities such as `AuthProvider`, `vite.config.js` proxies, and environment loaders.

Sources: [README.md:1-5](), [src/modules/auth/context/AuthContext.tsx:93-110]()

---

## Installation Methods

CloudCLI can be deployed locally or in sandboxed environments using three primary distribution channels:

1. **npx (Instant Tryout)**: Executes the package immediately without permanent global installation. Requires **Node.js v22+**.
   ```bash
   npx @cloudcli-ai/cloudcli
   ```
   Sources: [README.md:81-85](), [README.zh-CN.md:77-81]()

2. **Global npm Installation**: Installs the package globally, making the `cloudcli` CLI command available system-wide.
   ```bash
   npm install -g @cloudcli-ai/cloudcli
   cloudcli
   ```
   Sources: [README.md:87-92](), [README.ja.md:83-88]()

3. **Docker Sandboxes (Experimental)**: Runs coding agents within isolated microVM environments using the `sbx` CLI.
   ```bash
   npx @cloudcli-ai/cloudcli@latest sandbox ~/my-project
   ```
   Sources: [README.md:98-106]()

Sources: [README.md:77-106]()

---

## Port and Environment Configuration

The backend Express server and frontend Vite development server rely on configurable environment variables loaded via `.env` files. 

### Key Environment Variables
* `SERVER_PORT` / `PORT`: Specifies the backend Express API and WebSocket server port (default: `3001`).
* `VITE_PORT`: Specifies the frontend Vite dev server port (default: `5173`).
* `HOST`: Controls network binding (default: `0.0.0.0` for all interfaces; use `127.0.0.1` for loopback restriction).
* `DATABASE_PATH`: Path to the SQLite authentication and credential database.
* `CONTEXT_WINDOW` / `VITE_CONTEXT_WINDOW`: Fallback token window size per session (default: `160000`).

Sources: [.env.example:18-44](), [vite.config.js:25-25]()

### Vite Proxy and Network Mapping
During development, `vite.config.js` maps client requests to the backend using `normalizeLoopbackHost` and `getConnectableHost` utilities to proxy API routes and WebSocket connections (`/api`, `/ws`, `/shell`, `/plugin-ws`).

```mermaid
graph TD
    UserReq["Browser Request"] --> ViteServer["Vite Dev Server (VITE_PORT: 5173)"]
    ViteServer --> ProxyAPI["Proxy /api -> Express Server (SERVER_PORT: 3001)"]
    ViteServer --> ProxyWS["Proxy /ws, /shell, /plugin-ws -> WebSocket Gateway"]
    ProxyAPI --> Express["Express Backend & SQLite Database"]
    ProxyWS --> Express
    
    subgraph "Code Entity Space"
        ViteServer
        ProxyAPI
        ProxyWS
        Express
    end
```
Sources: [vite.config.js:16-54]()

Sources: [.env.example:1-45](), [vite.config.js:1-55]()

---

## Onboarding and First-Run Experience

When the user first loads the interface, the application evaluates onboarding state and session prerequisites through `AuthContext`.

### Onboarding Lifecycle and Session Hydration
The `AuthProvider` component initializes user session states, checks onboarding status via `api.user.onboardingStatus()`, and hydrates user preferences and chat drafts.

```mermaid
graph LR
    subgraph "Natural Language Space"
        StartIntent["User opens http://localhost:3001"]
    end

    subgraph "Code Entity Space"
        Provider["AuthProvider.tsx"]
        CheckStatus["checkOnboardingStatus()"]
        ApiCall["api.user.onboardingStatus()"]
        Hydrate["hydrateUserPreferences() & hydrateChatDrafts()"]
        
        Provider --> CheckStatus
        CheckStatus --> ApiCall
        Provider --> Hydrate
    end

    StartIntent --> Provider
```
Sources: [src/modules/auth/context/AuthContext.tsx:93-138]()

### First-Run Project Discovery
Upon startup, the backend automatically scans provider configuration directories (such as `~/.claude`) to discover existing projects and provider-native sessions without requiring manual re-importing.

Sources: [README.md:94-94](), [README.ja.md:90-90]()

Sources: [src/modules/auth/context/AuthContext.tsx:93-138]()

---

# Page: Repository Layout and Module Conventions

# Repository Layout and Module Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [scripts/promote-dist-server.mjs](scripts/promote-dist-server.mjs)
- [server/shared/types.ts](server/shared/types.ts)
- [server/tsconfig.json](server/tsconfig.json)
- [src/modules/project-workspace/hooks/useProjectsState.ts](src/modules/project-workspace/hooks/useProjectsState.ts)
- [src/shared/types.ts](src/shared/types.ts)
- [src/vite-env.d.ts](src/vite-env.d.ts)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and scope

This page maps the repository structure that can be established from the supplied code excerpts. It focuses on the frontend/backend boundary, shared types, project-state flow, and build configuration. The excerpts identify several other directories by name, but do not include their implementation files; those areas are called out without inferring their internal conventions. [src/modules/project-workspace/hooks/useProjectsState.ts:23-44](), [tsconfig.json:7-13](), [server/tsconfig.json:7-14]()

Sources: [src/modules/project-workspace/hooks/useProjectsState.ts:23-44](), [tsconfig.json:7-13](), [server/tsconfig.json:7-14]()

## Repository map

The supplied files show a frontend rooted at `src/`, a backend rooted at `server/`, and type files for both sides. The root TypeScript configuration includes `src`, while the server configuration includes backend and top-level `shared` files and excludes `src`. This establishes separate frontend and backend compilation scopes. [tsconfig.json:7-13](), [tsconfig.json:27-28](), [server/tsconfig.json:23-25](), [server/tsconfig.json:38-39]()

| Area | Convention visible in supplied excerpts |
|---|---|
| `src/modules/` | Frontend feature code is organized into modules; `project-workspace` contains the `useProjectsState` hook. [src/modules/project-workspace/hooks/useProjectsState.ts:1-4]() |
| `src/shared/` | Frontend shared types are imported through `@/shared/types`; the root alias maps `@/*` to `src/*`. [src/modules/project-workspace/hooks/useProjectsState.ts:4-10](), [tsconfig.json:7-13]() |
| `server/` | Backend compilation uses its own TypeScript configuration and `@/*` alias mapped to `server/*`. [server/tsconfig.json:7-14]() |
| `server/shared/` | Backend-shared types include HTTP response, WebSocket transport, and provider-model shapes. [server/shared/types.ts:4-22](), [server/shared/types.ts:25-59](), [server/shared/types.ts:62-112]() |
| Top-level `shared/` | Included with `server/` in the backend compilation output; the excerpts do not identify its modules. [server/tsconfig.json:23-25](), [server/tsconfig.json:38-39]() |
| `electron/` | The ignore rules identify desktop packaging artifacts under this directory, but the supplied excerpts do not show Electron implementation files. [.gitignore:143-149]() |
| `docker/`, `plugins/`, `docs/architecture`, `.agents` | These locations are named in the requested scope, but no contents or line-level evidence for their conventions were supplied. |

Sources: [src/modules/project-workspace/hooks/useProjectsState.ts:1-10](), [tsconfig.json:7-13](), [server/tsconfig.json:7-14](), [server/shared/types.ts:4-22](), [.gitignore:143-149]()

## Frontend modules and project workspace state

The visible frontend feature example is `src/modules/project-workspace`. Its `useProjectsState` hook accepts a session ID, navigation function, event subscription callback, mobile flag, and session-processing state. It imports the shared API client and frontend domain types, plus project-selection utilities and selected-provider handling. [src/modules/project-workspace/hooks/useProjectsState.ts:1-21]()

The hook’s local helpers normalize session-provider identity, compare project snapshots, retain TaskMaster metadata by `projectId`, and merge session pages without duplicating session IDs. These routines show a module convention in which feature state orchestration and its supporting normalization/merge logic live together within the feature area. [src/modules/project-workspace/hooks/useProjectsState.ts:81-95](), [src/modules/project-workspace/hooks/useProjectsState.ts:97-147](), [src/modules/project-workspace/hooks/useProjectsState.ts:149-205]()

The project model uses the database-assigned `projectId` as its stable identifier; `Project` also carries display and path information, optional sessions, pagination metadata, and TaskMaster information. Session rows carry provider identity and may include `__projectId` for UI matching. [src/shared/types.ts:99-109](), [src/shared/types.ts:126-141]()

Sources: [src/modules/project-workspace/hooks/useProjectsState.ts:1-21](), [src/modules/project-workspace/hooks/useProjectsState.ts:81-95](), [src/modules/project-workspace/hooks/useProjectsState.ts:97-147](), [src/modules/project-workspace/hooks/useProjectsState.ts:149-205](), [src/shared/types.ts:99-109](), [src/shared/types.ts:126-141]()

## Shared types and frontend/backend boundaries

`src/shared/types.ts` defines frontend-facing provider and workspace types. Its `LLMProvider` union includes `claude`, `cursor`, `codex`, and `opencode`; `ProjectSession` and `Project` express the session and project shapes consumed by the frontend. [src/shared/types.ts:5-8](), [src/shared/types.ts:88-109](), [src/shared/types.ts:126-141]()

`server/shared/types.ts` defines backend-facing contracts, including `ApiSuccessShape<TData>`, the minimal `RealtimeClientConnection` interface, authenticated WebSocket request/user shapes, and provider model catalog types. Its provider union contains the same four provider identifiers, although the ordering differs. [server/shared/types.ts:4-22](), [server/shared/types.ts:25-59](), [server/shared/types.ts:62-112]()

The two type files contain related concepts on each side of the application boundary. The supplied excerpts do not establish that one is generated from the other, so callers should treat them as separately maintained contracts. [src/shared/types.ts:7-8](), [server/shared/types.ts:64-69]()

Sources: [src/shared/types.ts:5-8](), [src/shared/types.ts:88-109](), [src/shared/types.ts:126-141](), [server/shared/types.ts:4-22](), [server/shared/types.ts:25-59](), [server/shared/types.ts:62-112]()

### Project-state data flow

`useProjectsState` documents `session_upserted` as a per-session delta rather than a full project-list snapshot. The hook’s event shape carries the session, provider identity, and an optional owning-project summary; its comment identifies `session-upsert-broadcast.service.ts` as the single event builder used by the sessions watcher and chat run registry. [src/modules/project-workspace/hooks/useProjectsState.ts:23-44]()

**Diagram: Project/session delta from backend builder to frontend state**

```mermaid
flowchart LR
  watcher["on-disk sessions watcher"] --> builder["session-upsert-broadcast.service.ts"]
  registry["chat run registry"] --> builder
  builder --> event["kind: session_upserted"]
  event --> hook["useProjectsState"]
  hook --> project["Project"]
  project --> session["ProjectSession"]
```

Sources: [src/modules/project-workspace/hooks/useProjectsState.ts:23-44]()

### Natural-language concepts mapped to code entities

The following diagram connects workspace concepts to the concrete type and function names present in the supplied excerpts. `projectId` is the stable project key, while session provider normalization is implemented by `getSessionProvider` and `normalizeSessionProvider`. [src/shared/types.ts:88-109](), [src/shared/types.ts:126-141](), [src/modules/project-workspace/hooks/useProjectsState.ts:81-95]()

**Diagram: Workspace concepts and their code entities**

```mermaid
flowchart LR
  workspace["workspace project"] --> projectType["Project"]
  projectType --> identity["projectId"]
  projectType --> sessions["sessions"]
  sessions --> sessionType["ProjectSession"]
  sessionType --> provider["provider / __provider"]
  provider --> normalize["getSessionProvider"]
  normalize --> normalized["normalizeSessionProvider"]
```

Sources: [src/shared/types.ts:88-109](), [src/shared/types.ts:126-141](), [src/modules/project-workspace/hooks/useProjectsState.ts:81-95]()

## Backend module boundary and shared contracts

The supplied backend evidence identifies `server/shared/types.ts` and references `server/modules/websocket/services/session-upsert-broadcast.service.ts`. It establishes a shared contract layer and one concrete WebSocket service path, but does not include backend route, service, database, or test implementations from which to derive a complete `server/modules` layout convention. [server/shared/types.ts:4-22](), [server/shared/types.ts:25-59](), [src/modules/project-workspace/hooks/useProjectsState.ts:28-30]()

**Diagram: Backend WebSocket contract to frontend consumer**

```mermaid
flowchart LR
  contract["RealtimeClientConnection"]
  service["session-upsert-broadcast.service.ts"]
  event["session_upserted"]
  frontend["useProjectsState"]
  contract --> service
  service --> event
  event --> frontend
```

Sources: [server/shared/types.ts:25-36](), [src/modules/project-workspace/hooks/useProjectsState.ts:23-44]()

## TypeScript and build layout

The root `tsconfig.json` is the frontend configuration: it uses the `@/*` alias for `src/*`, enables strict checking, and includes `src`, `shared`, and `vite.config.js`. [tsconfig.json:7-13](), [tsconfig.json:19-28]()

`server/tsconfig.json` defines a separate backend configuration. It maps `@/*` to `server/*`, allows JavaScript during the incremental TypeScript migration, and emits both server and top-level shared code under `dist-server.next`. The comments specify that `scripts/promote-dist-server.mjs` promotes the staged output to `dist-server` after compilation and alias rewriting. [server/tsconfig.json:7-25](), [server/tsconfig.json:26-39]()

`scripts/promote-dist-server.mjs` uses `dist-server.next`, `dist-server`, and `dist-server.old`. In promote mode it checks for the staged entry point, moves the current output aside, promotes the staged build, restores the previous build if promotion fails, and removes the backup after success. In recover mode it restores the previous output if an interrupted promotion left the live entry point missing. [.gitignore:9-15](), [scripts/promote-dist-server.mjs:9-24](), [scripts/promote-dist-server.mjs:32-50]()

**Diagram: Separate TypeScript scopes and staged server output**

```mermaid
flowchart LR
  frontendSources["src/"] --> frontendConfig["tsconfig.json"]
  frontendConfig --> frontendAlias["@/* -> src/*"]
  serverSources["server/ + shared/"] --> serverConfig["server/tsconfig.json"]
  serverConfig --> serverAlias["@/* -> server/*"]
  serverConfig --> staged["dist-server.next"]
  staged --> promote["promote-dist-server.mjs"]
  promote --> live["dist-server"]
```

Sources: [tsconfig.json:7-13](), [tsconfig.json:27-28](), [server/tsconfig.json:7-14](), [server/tsconfig.json:23-39](), [scripts/promote-dist-server.mjs:9-24](), [scripts/promote-dist-server.mjs:32-50]()

## Repository hygiene and evidence limits

The root `.gitignore` excludes dependency folders, generated build outputs, environment files, local databases, coverage artifacts, and desktop packaging artifacts. It also excludes local worktrees and selected agent-specific files, including `CLAUDE.md` and `.mcp.json`; these rules describe ignored artifacts, not the contents or standards of the corresponding tools or directories. [.gitignore:1-19](), [.gitignore:45-57](), [.gitignore:104-119](), [.gitignore:140-149]()

The supplied excerpts do not include source files for `docker/`, `plugins/`, `docs/architecture`, or `.agents`. Consequently, their internal module conventions, skill standards, and implementation data flows are not asserted here. The visible files support the frontend/backend type and build boundaries described above, but not a full directory-by-directory inventory. [tsconfig.json:27-28](), [server/tsconfig.json:38-39]()

Sources: [.gitignore:1-19](), [.gitignore:45-57](), [.gitignore:104-119](), [.gitignore:140-149](), [tsconfig.json:27-28](), [server/tsconfig.json:38-39]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/01-websocket-transport.md](docs/architecture/01-websocket-transport.md)
- [server/modules/providers/tests/claude-runtime-hold.test.ts](server/modules/providers/tests/claude-runtime-hold.test.ts)
- [server/modules/providers/tests/provider-runtime-side-question.test.ts](server/modules/providers/tests/provider-runtime-side-question.test.ts)
- [server/modules/websocket/services/chat-websocket.service.ts](server/modules/websocket/services/chat-websocket.service.ts)
- [server/modules/websocket/tests/chat-stop-task.test.ts](server/modules/websocket/tests/chat-stop-task.test.ts)
- [server/shared/interfaces.ts](server/shared/interfaces.ts)
- [server/shared/types.ts](server/shared/types.ts)
- [src/modules/chat/hooks/useChatRealtimeHandlers.ts](src/modules/chat/hooks/useChatRealtimeHandlers.ts)
- [src/modules/chat/tests/backgroundTasksStrip.test.tsx](src/modules/chat/tests/backgroundTasksStrip.test.tsx)
- [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx](src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx)
- [src/modules/chat/transcript/BackgroundTasksStrip.tsx](src/modules/chat/transcript/BackgroundTasksStrip.tsx)
- [src/modules/project-workspace/hooks/useProjectsState.ts](src/modules/project-workspace/hooks/useProjectsState.ts)
- [src/shared/types.ts](src/shared/types.ts)

</details>



## Purpose and Scope

This page outlines how CloudCLI separates its frontend from its backend, routes chat through a shared session gateway, and adapts provider runtimes to common application interfaces. It is a high-level map; detailed transport, frontend, backend, and storage behavior is covered in the child pages. The frontend and backend share provider identifiers, while the backend provider contract groups runtime, models, auth, skills, sessions, and synchronization facets. [src/shared/types.ts:5-8]()[server/shared/interfaces.ts:84-105]()

For details, see [WebSocket Transport and Chat Gateway](#2.1), [Frontend Architecture](#2.2), [Backend Architecture](#2.3), and [Data Storage, Sessions Database and Discovery](#2.4).

Sources: [src/shared/types.ts:5-8](), [server/shared/interfaces.ts:84-105]()

---

## High-Level Architecture

The browser uses the shared WebSocket event stream for chat and other realtime updates, while backend services resolve session context and dispatch provider work. For chat sends, `resolveSendTarget` reads the session from `sessionsDb`; the provider is resolved from that database session rather than trusted from the client frame. [src/modules/project-workspace/hooks/useProjectsState.ts:14-20]()[server/modules/websocket/services/chat-websocket.service.ts:158-200]()

**Diagram: Client-to-provider path mapped to code entities**

```mermaid
flowchart LR
    subgraph Client["Client"]
        ProjectsState["useProjectsState"]
        RealtimeHandlers["useChatRealtimeHandlers"]
        SharedTypes["src/shared/types.ts"]
    end
    subgraph Backend["Backend"]
        ChatService["chat-websocket.service.ts"]
        ResolveTarget["resolveSendTarget"]
        SessionsDb["sessionsDb.getSessionById"]
        RuntimeGateway["ProviderRuntimeGateway"]
        ProviderContract["IProviderRuntime"]
    end
    ProjectsState -->|"subscribe"| RealtimeHandlers
    RealtimeHandlers -->|"ServerEvent"| SharedTypes
    ChatService --> ResolveTarget
    ResolveTarget --> SessionsDb
    ResolveTarget --> RuntimeGateway
    RuntimeGateway -->|"run"| ProviderContract
```

Sources: [src/modules/project-workspace/hooks/useProjectsState.ts:14-20](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:20-24](), [server/modules/websocket/services/chat-websocket.service.ts:76-99](), [server/modules/websocket/services/chat-websocket.service.ts:158-200](), [server/shared/interfaces.ts:30-44]()

---

## Communication Architecture

The chat gateway is the boundary between the WebSocket client and provider runtime dispatch. `handleChatConnection` is the entry point documented for the chat socket; the client-side `useChatRealtimeHandlers` reduces the unified, `kind`-based event stream into session state and tracks per-session sequence progress for catch-up. See [WebSocket Transport and Chat Gateway](#2.1) for frame vocabulary, authentication, reconnection, replay, and run lifecycle details. [docs/architecture/01-websocket-transport.md:11-23]()[docs/architecture/01-websocket-transport.md:64-81]()[src/modules/chat/hooks/useChatRealtimeHandlers.ts:60-68]()[src/modules/chat/hooks/useChatRealtimeHandlers.ts:126-133]()

Sources: [docs/architecture/01-websocket-transport.md:11-23](), [docs/architecture/01-websocket-transport.md:64-81](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:60-68](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:126-133]()

---

## Provider Adapter Pattern

Provider integrations implement shared contracts rather than requiring the gateway to encode each provider’s runtime behavior. `IProvider` groups a provider’s runtime, model catalog, MCP, auth, skills, sessions, and session synchronizer facets; `IProviderRuntime` defines run and abort operations, with optional capabilities such as steering, side questions, and background-task handling. [server/shared/interfaces.ts:30-81]()[server/shared/interfaces.ts:84-105]()

The frontend and backend both define the provider identifiers `claude`, `cursor`, `codex`, and `opencode`. The provider contract also includes session operations for normalizing provider messages and fetching history, forming a boundary between provider-native data and application-facing chat/session behavior. [src/shared/types.ts:5-8]()[server/shared/types.ts:62-70]()[server/shared/interfaces.ts:84-105]()

**Diagram: Provider concepts mapped to adapter contracts**

```mermaid
flowchart LR
    UserIntent["Run chat or inspect history"]
    Gateway["ProviderRuntimeGateway"]
    Runtime["IProviderRuntime"]
    Adapter["IProvider"]
    Sessions["IProviderSessions"]
    Models["IProviderModels"]
    Native["Provider SDK or CLI"]
    UserIntent --> Gateway
    Gateway -->|"run"| Runtime
    Runtime --> Adapter
    Adapter --> Sessions
    Adapter --> Models
    Runtime --> Native
```

Sources: [server/modules/websocket/services/chat-websocket.service.ts:76-99](), [server/shared/interfaces.ts:30-44](), [server/shared/interfaces.ts:84-105](), [server/shared/interfaces.ts:132-155]()

---

## Run Registry and Normalized Message Model

Chat execution is separated from the socket that initiated it: the architecture overview describes server-owned runs, while the chat service exposes a `ProviderRuntimeGateway` for dispatching runs and runtime actions. The websocket architecture identifies `chatRunRegistry` as the run-level component for sequencing and replay; consult [WebSocket Transport and Chat Gateway](#2.1) for its lifecycle and buffering details. [docs/architecture/01-websocket-transport.md:19-23]()[docs/architecture/01-websocket-transport.md:64-71]()[server/modules/websocket/services/chat-websocket.service.ts:76-99]()

Provider runtime and session contracts use `NormalizedMessage` as the application-facing message shape. The frontend realtime handler appends events to the session store and converts normalized messages for background-task state, keeping event handling keyed by the app session ID rather than branching on provider-specific session identifiers. [server/shared/interfaces.ts:1-10]()[src/modules/chat/hooks/useChatRealtimeHandlers.ts:4-10]()[src/modules/chat/hooks/useChatRealtimeHandlers.ts:60-68]()

Sources: [docs/architecture/01-websocket-transport.md:19-23](), [docs/architecture/01-websocket-transport.md:64-71](), [server/modules/websocket/services/chat-websocket.service.ts:76-99](), [server/shared/interfaces.ts:1-10](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:4-10](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:60-68]()

---

## Frontend and Backend Boundaries

The frontend’s `useProjectsState` consumes the shared event subscription and owns project/session sidebar state, while `useChatRealtimeHandlers` handles chat events and session processing state. On the backend, the chat service uses the session database and runtime gateway to resolve and dispatch chat work. [src/modules/project-workspace/hooks/useProjectsState.ts:14-20]()[src/modules/project-workspace/hooks/useProjectsState.ts:23-44]()[src/modules/chat/hooks/useChatRealtimeHandlers.ts:20-24]()[src/modules/chat/hooks/useChatRealtimeHandlers.ts:60-68]()[server/modules/websocket/services/chat-websocket.service.ts:6-15]()[server/modules/websocket/services/chat-websocket.service.ts:76-99]()

For the frontend module structure and shared UI contracts, see [Frontend Architecture](#2.2). For Express and backend module organization, see [Backend Architecture](#2.3). For session persistence, synchronization, and project discovery, see [Data Storage, Sessions Database and Discovery](#2.4).

Sources: [src/modules/project-workspace/hooks/useProjectsState.ts:14-20](), [src/modules/project-workspace/hooks/useProjectsState.ts:23-44](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:20-24](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:60-68](), [server/modules/websocket/services/chat-websocket.service.ts:6-15](), [server/modules/websocket/services/chat-websocket.service.ts:76-99]()

---

# Page: WebSocket Transport and Chat Gateway

# WebSocket Transport and Chat Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/01-websocket-transport.md](docs/architecture/01-websocket-transport.md)
- [server/modules/providers/tests/claude-runtime-hold.test.ts](server/modules/providers/tests/claude-runtime-hold.test.ts)
- [server/modules/providers/tests/provider-runtime-side-question.test.ts](server/modules/providers/tests/provider-runtime-side-question.test.ts)
- [server/modules/websocket/index.ts](server/modules/websocket/index.ts)
- [server/modules/websocket/services/chat-run-registry.service.ts](server/modules/websocket/services/chat-run-registry.service.ts)
- [server/modules/websocket/services/chat-websocket.service.ts](server/modules/websocket/services/chat-websocket.service.ts)
- [server/modules/websocket/tests/chat-run-registry.test.ts](server/modules/websocket/tests/chat-run-registry.test.ts)
- [server/modules/websocket/tests/chat-stop-task.test.ts](server/modules/websocket/tests/chat-stop-task.test.ts)
- [server/shared/interfaces.ts](server/shared/interfaces.ts)
- [src/modules/chat/hooks/useChatRealtimeHandlers.ts](src/modules/chat/hooks/useChatRealtimeHandlers.ts)
- [src/modules/chat/tests/backgroundTasksStrip.test.tsx](src/modules/chat/tests/backgroundTasksStrip.test.tsx)
- [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx](src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx)
- [src/modules/chat/transcript/BackgroundTasksStrip.tsx](src/modules/chat/transcript/BackgroundTasksStrip.tsx)

</details>



## Purpose and Scope

This page documents the real-time WebSocket transport and chat gateway architecture in CloudCLI. The backend runs a single unified `WebSocketServer` attached to the main HTTP server, routing connections by pathname (`/ws` for chat, `/shell` for PTY terminals, `/desktop-notifications`, and `/plugin-ws/*`) [docs/architecture/01-websocket-transport.md:11-15](). 

This page provides a high-level overview of authentication, the client frame vocabulary (`chat.send`, `chat.edit-send`, `chat.steer`, `chat.abort`, `chat.subscribe`, `chat.stop-task`, and `chat.side_question`), reconnection logic, sequence numbers, and event replay. 

For deep technical details on run admission, event sequencing, buffering, and background work, see [Run Registry and Turn Lifecycle](#2.1.1). For details on steering, forks, and background task termination, see [Steering, Side Questions and Background Tasks](#2.1.2).

---

## Connection Routing and Authentication

WebSocket connections are authenticated once at the HTTP upgrade phase before any connection handler executes [docs/architecture/01-websocket-transport.md:11-14](). The upgrade gate is managed by `verifyWebSocketClient` [docs/architecture/01-websocket-transport.md:65](), which invokes `authenticateWebSocket` to resolve platform users or verify JWT tokens depending on the deployment mode [docs/architecture/01-websocket-transport.md:66]().

```mermaid
graph TD
    Client["Browser / Client Socket"] -->|HTTP Upgrade /ws| WS["verifyWebSocketClient\nserver/modules/websocket/services/websocket-auth.service.ts"]
    WS -->|Authenticate User| Auth["authenticateWebSocket\nserver/modules/auth/auth.middleware.ts"]
    Auth -->|Attach request.user| HB["attachWebSocketHeartbeat\n30s Ping/Pong"]
    HB --> Router{"Pathname Routing\nserver/modules/websocket/services/websocket-server.service.ts"}
    Router -->|"/ws"| ChatConn["handleChatConnection\nserver/modules/websocket/services/chat-websocket.service.ts"]
    Router -->|"/shell"| ShellConn["handleShellConnection\nserver/modules/websocket/services/shell-websocket.service.ts"]
```
Sources: [docs/architecture/01-websocket-transport.md:64-68](), [docs/architecture/01-websocket-transport.md:86-98]()

---

## Client Frame Vocabulary

The `/ws` chat gateway operates on a simple message protocol: client-to-server frames specify a `type`, while server-to-client frames use a `kind` discriminator [docs/architecture/01-websocket-transport.md:36-38](). The server trusts the client only for the `sessionId` and prompt text; underlying provider bindings, working directories, and provider-native resume IDs are resolved securely from the database [docs/architecture/01-websocket-transport.md:18-20]().

| Client Frame Type | Description |
|-------------------|-------------|
| `chat.send` | Dispatches a new turn into a session, resolving the target session and provider from the database [server/modules/websocket/services/chat-websocket.service.ts:163-175](). |
| `chat.edit-send` | Replaces a prior turn or message branch and dispatches a new run. |
| `chat.steer` | Injects a message into a running turn if supported by the provider runtime [server/modules/websocket/services/chat-websocket.service.ts:87-88](). |
| `chat.abort` | Cancels an active provider run for a given session [server/modules/websocket/services/chat-websocket.service.ts:85](). |
| `chat.subscribe` | Subscribes the client to session updates, passing `lastSeq` for replay catch-up [src/modules/chat/hooks/useChatRealtimeHandlers.ts:34-37](). |
| `chat.stop-task` | Terminates an outstanding background task (such as a workflow or agent) [server/modules/websocket/services/chat-websocket.service.ts:86](). |
| `chat.side_question` | Forks or queries a side question against the provider runtime. |

Sources: [server/modules/websocket/services/chat-websocket.service.ts:77-93](), [docs/architecture/01-websocket-transport.md:36-38]()

---

## Sequence Numbers, Replay, and Reconnection

To handle network disruptions and mid-session page refreshes, every live event emitted during a run is assigned a monotonically increasing integer sequence number (`seq`) and buffered in memory by `chatRunRegistry` [server/modules/websocket/services/chat-run-registry.service.ts:22-36](). 

When a client reconnects or switches sessions, it issues a `chat.subscribe` frame containing the highest observed sequence number (`lastSeq`) for that session [src/modules/chat/hooks/useChatRealtimeHandlers.ts:34-37](). The server replays any buffered events greater than `lastSeq`, avoiding redundant REST history fetches while ensuring lossless catch-up.

```mermaid
sequenceDiagram
    participant Client as Frontend (useChatRealtimeHandlers.ts)
    participant Gateway as Chat Gateway (/ws)
    participant Registry as chatRunRegistry (chat-run-registry.service.ts)

    Client->>Gateway: chat.subscribe { sessionId, lastSeq: 42 }
    Gateway->>Registry: Lookup run & buffered events (seq > 42)
    Registry-->>Gateway: Return missed events [43, 44, 45]
    Gateway-->>Client: Replay missed events & chat_subscribed ack
    Note over Client,Gateway: Live streaming continues seamlessly
```
Sources: [server/modules/websocket/services/chat-run-registry.service.ts:22-36](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:34-37]()

---

## Related Run Management Topics

For deeper explorations of the chat gateway's underlying subsystems, refer to the following child pages:
- For information on run admission, event sequencing, buffering, completion scoping, and background work outliving a turn, see [Run Registry and Turn Lifecycle](#2.1.1).
- For details on steering messages into active runs, side-question forks, and background task strip termination, see [Steering, Side Questions and Background Tasks](#2.1.2).

Sources: [server/modules/websocket/services/chat-websocket.service.ts:1-12](), [server/modules/websocket/services/chat-run-registry.service.ts:1-35]()

---

# Page: Run Registry and Turn Lifecycle

# Run Registry and Turn Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/01-websocket-transport.md](docs/architecture/01-websocket-transport.md)
- [server/modules/providers/tests/claude-background-work.test.ts](server/modules/providers/tests/claude-background-work.test.ts)
- [server/modules/providers/tests/claude-runtime-hold.test.ts](server/modules/providers/tests/claude-runtime-hold.test.ts)
- [server/modules/providers/tests/provider-runtime-side-question.test.ts](server/modules/providers/tests/provider-runtime-side-question.test.ts)
- [server/modules/websocket/index.ts](server/modules/websocket/index.ts)
- [server/modules/websocket/services/chat-run-registry.service.ts](server/modules/websocket/services/chat-run-registry.service.ts)
- [server/modules/websocket/services/chat-websocket.service.ts](server/modules/websocket/services/chat-websocket.service.ts)
- [server/modules/websocket/tests/chat-run-registry.test.ts](server/modules/websocket/tests/chat-run-registry.test.ts)
- [server/modules/websocket/tests/chat-stop-task.test.ts](server/modules/websocket/tests/chat-stop-task.test.ts)
- [server/shared/interfaces.ts](server/shared/interfaces.ts)
- [src/modules/chat/hooks/useChatRealtimeHandlers.ts](src/modules/chat/hooks/useChatRealtimeHandlers.ts)
- [src/modules/chat/tests/backgroundTasksStrip.test.tsx](src/modules/chat/tests/backgroundTasksStrip.test.tsx)
- [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx](src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx)
- [src/modules/chat/transcript/BackgroundTasksStrip.tsx](src/modules/chat/transcript/BackgroundTasksStrip.tsx)

</details>



## Purpose and scope

`chatRunRegistry` is the in-memory coordination point for live chat runs keyed by stable app session ID. This page covers run admission and ownership, event sequencing and replay buffering, completion and settlement notifications, detached turns, and how background work can continue after a turn completes. The available implementation excerpt shows the registry’s state and event-recording logic through `decorateAndRecordEvent`; behavior beyond that excerpt is described only where the supplied architecture documentation or other supplied files establish it. [server/modules/websocket/services/chat-run-registry.service.ts:10-25]() [docs/architecture/01-websocket-transport.md:19-23]()

Sources: [server/modules/websocket/services/chat-run-registry.service.ts:10-25](), [docs/architecture/01-websocket-transport.md:19-23]()

## Core model: a server-owned run for an app session

A `ChatRun` represents one provider run associated with an `appSessionId`. It stores the provider, the provider-native session ID when known, a `running` or `completed` status, a monotonically increasing sequence number, buffered normalized events, a `ChatSessionWriter`, and start/completion timestamps. The registry’s `runs` map is keyed by app session ID and is documented as the in-memory source of truth used by the chat handler, abort path, and subscribe path. [server/modules/websocket/services/chat-run-registry.service.ts:10-36] [server/modules/websocket/services/chat-run-registry.service.ts:53-60]()

The app session ID is the stable identifier used on the wire. The provider-native ID is captured separately for provider operations and for persisting the mapping needed by history and resume. The gateway resolves the session row from the database rather than trusting provider identity supplied by the client. [server/modules/websocket/services/chat-run-registry.service.ts:16-18] [server/modules/websocket/services/chat-run-registry.service.ts:172-178] [server/modules/websocket/services/chat-websocket.service.ts:158-175]() The architecture documentation states the same boundary: the client supplies a session ID and prompt, while provider, project path, and provider-native session ID come from the database. [docs/architecture/01-websocket-transport.md:19-23]()

A run belongs to the server, not to the socket that initiated it. The architecture documentation explicitly distinguishes closing a tab—which detaches a listener—from cancelling the run, and allows a run to have multiple viewers or no audience. [docs/architecture/01-websocket-transport.md:39-44]()

Sources: [server/modules/websocket/services/chat-run-registry.service.ts:10-36](), [server/modules/websocket/services/chat-run-registry.service.ts:53-60](), [server/modules/websocket/services/chat-run-registry.service.ts:172-178](), [server/modules/websocket/services/chat-websocket.service.ts:158-175](), [docs/architecture/01-websocket-transport.md:19-23](), [docs/architecture/01-websocket-transport.md:39-44]()

### Natural-language to code-entity map

This map links the lifecycle concepts to the names used in the implementation and architecture documentation. [server/modules/websocket/services/chat-run-registry.service.ts:10-36] [server/modules/websocket/services/chat-websocket.service.ts:158-175] [server/modules/websocket/index.ts:8-11] [docs/architecture/01-websocket-transport.md:64-81]()

**Diagram: Chat lifecycle concepts and implementation entities**

```mermaid
flowchart LR
    Admission["Run admission"] --> Gateway["handleChatSend"]
    Gateway --> Dispatch["dispatchRun"]
    Dispatch --> Registry["chatRunRegistry"]
    Registry --> Run["ChatRun"]
    Run --> Writer["ChatSessionWriter"]
    Writer --> Runtime["ProviderRuntimeGateway.run"]
    Runtime --> Events["NormalizedMessage events"]
    Events --> Decorator["decorateAndRecordEvent"]
    Decorator --> Buffer["ChatRun.events"]
    Buffer --> Replay["chat.subscribe replay"]
    Decorator --> Complete["kind complete"]
    Complete --> Settled["onRunSettled"]
    Settled --> Queue["queued-message dispatcher"]
    Detached["Scheduled-message trigger"] --> DetachedRun["runDetachedChatTurn"]
    DetachedRun --> Dispatch
```

Sources: [server/modules/websocket/services/chat-run-registry.service.ts:10-36](), [server/modules/websocket/services/chat-run-registry.service.ts:93-153](), [server/modules/websocket/services/chat-websocket.service.ts:158-175](), [server/modules/websocket/index.ts:8-11](), [docs/architecture/01-websocket-transport.md:64-81]()

## Admission and dispatch

For `chat.send`, `handleChatSend` resolves a send target and then calls `dispatchRun` with the resolved app session ID, database session row, input data, and runtime dependency. The shared `resolveSendTarget` front half is also used by `chat.edit-send`; it requires a nonempty session ID and looks up the session in `sessionsDb`. [server/modules/websocket/services/chat-websocket.service.ts:158-200]()

The gateway’s `ProviderRuntimeGateway` contract centralizes provider execution. Its `run` method takes a provider, command, options, and `ProviderRuntimeWriter`; the same contract exposes abort, steering, background-task stopping, and a background-work check. [server/modules/websocket/services/chat-websocket.service.ts:76-93]() At the provider-adapter level, `IProviderRuntime.run` accepts a command, options, writer, and runtime context. [server/shared/interfaces.ts:30-44]()

The registry excerpt identifies `runs` as the single in-memory source of truth for whether something is running for a session, and its `status` field as preventing duplicate sends into that session. The implementation lines that perform admission and construct a `ChatRun` are outside the supplied registry excerpt, so this page does not infer their exact method names or branching details. [server/modules/websocket/services/chat-run-registry.service.ts:19-24] [server/modules/websocket/services/chat-run-registry.service.ts:53-60]()

Sources: [server/modules/websocket/services/chat-websocket.service.ts:76-93](), [server/modules/websocket/services/chat-websocket.service.ts:158-200](), [server/modules/providers/tests/claude-runtime-hold.test.ts:84-105](), [server/shared/interfaces.ts:30-44](), [server/modules/websocket/services/chat-run-registry.service.ts:19-24](), [server/modules/websocket/services/chat-run-registry.service.ts:53-60]()

## Event sequencing, buffering, and replay

`decorateAndRecordEvent` performs the registry’s per-event lifecycle work. It drops a `complete` event if the run is already completed, increments `lastSeq`, remaps the outbound `sessionId` to the app session ID, and stamps the event with the new `seq`. [server/modules/websocket/services/chat-run-registry.service.ts:93-118]()

For a terminal `complete`, the function also sets `actualSessionId` to the app session ID, marks the run completed, records `completedAt`, schedules eviction, and notifies settled listeners. The outbound event is then appended to `run.events`. [server/modules/websocket/services/chat-run-registry.service.ts:120-130]() If the buffer exceeds `MAX_BUFFERED_EVENTS_PER_RUN`—5,000 events—the oldest entries are removed. [server/modules/websocket/services/chat-run-registry.service.ts:46-51] [server/modules/websocket/services/chat-run-registry.service.ts:130-134]()

Replay is driven by the client’s highest observed `seq`. `useChatRealtimeHandlers` updates `lastSeqRef` for each sequenced event, and its documentation says `chat.subscribe` sends that value as `lastSeq` so the server can replay events the client missed. [src/modules/chat/hooks/useChatRealtimeHandlers.ts:31-38] [src/modules/chat/hooks/useChatRealtimeHandlers.ts:123-132]() The architecture documentation describes the protocol as sending a `chat.subscribe` with the highest observed sequence, receiving an authoritative acknowledgement, and then receiving missed frames. [docs/architecture/01-websocket-transport.md:45-51]()

The registry retains completed runs for five minutes to cover the gap before a client refreshes transcript history over REST. The retention timer is tied to the specific `ChatRun` object; it checks that the map still points to that run and that it remains completed before acting. If the provider runtime reports background work for the session, the timer re-arms rather than evicting the run. [server/modules/websocket/services/chat-run-registry.service.ts:38-43] [server/modules/websocket/services/chat-run-registry.service.ts:63-90]()

**Diagram: Live event sequencing and catch-up**

```mermaid
sequenceDiagram
    participant Runtime as "Provider runtime"
    participant Writer as "ChatSessionWriter"
    participant Registry as "chatRunRegistry"
    participant Client as "WebSocket client"
    Runtime->>Writer: "send NormalizedMessage"
    Writer->>Registry: "record run event"
    Registry->>Registry: "decorateAndRecordEvent"
    Registry->>Registry: "increment lastSeq and buffer event"
    Registry-->>Client: "outbound event with app sessionId and seq"
    Client->>Client: "update lastSeqRef"
    Note over Client,Registry: "After reconnect, client subscribes with lastSeq"
    Client->>Registry: "chat.subscribe with lastSeq"
    Registry-->>Client: "acknowledgement and missed buffered events"
```

Sources: [server/modules/websocket/services/chat-run-registry.service.ts:93-135](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:31-38](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:123-132](), [docs/architecture/01-websocket-transport.md:45-51]()

Sources: [server/modules/websocket/services/chat-run-registry.service.ts:38-51](), [server/modules/websocket/services/chat-run-registry.service.ts:63-90](), [server/modules/websocket/services/chat-run-registry.service.ts:93-135](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:31-38](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:123-132](), [docs/architecture/01-websocket-transport.md:45-51]()

## Completion and settlement

The registry enforces an exactly-one-`complete` contract. If a run has already completed, a later `complete` is dropped; this covers the case where the chat handler emits completion on abort and the stopped runtime later emits its own completion. [server/modules/websocket/services/chat-run-registry.service.ts:103-110]() The architecture documentation also distinguishes `error` from `complete`: provider errors can occur mid-run, while only `complete` ends the run and clears processing state. [docs/architecture/01-websocket-transport.md:47-51]()

`onRunSettled(listener)` registers a listener and returns an unsubscribe function. When a run reaches terminal completion, `notifyRunSettled` queues each listener on a microtask, checks that it remains subscribed, and catches listener exceptions so they cannot disrupt the event that settled the run. [server/modules/websocket/services/chat-run-registry.service.ts:138-170]()

The registry comments identify the queued-message dispatcher as a consumer of settlement notifications: a message queued during a turn can be sent when that turn ends rather than waiting for the next poll. The websocket module exports both `chatRunRegistry` and `onRunSettled` for consumers. [server/modules/websocket/services/chat-run-registry.service.ts:138-153] [server/modules/websocket/index.ts:1-3]()

Sources: [server/modules/websocket/services/chat-run-registry.service.ts:103-110](), [server/modules/websocket/services/chat-run-registry.service.ts:120-128](), [server/modules/websocket/services/chat-run-registry.service.ts:138-170](), [server/modules/websocket/index.ts:1-3](), [docs/architecture/01-websocket-transport.md:47-51]()

## Detached turns

`runDetachedChatTurn` is exported from the websocket module for the scheduled-messages module to start a turn from a timer, without a socket to stream to or report errors on. [server/modules/websocket/index.ts:8-11]() This is consistent with the server-owned run model: a run can start without an audience and does not depend on the initiating socket staying connected. [docs/architecture/01-websocket-transport.md:19-23] [docs/architecture/01-websocket-transport.md:39-44]()

The supplied implementation excerpt does not include the body of `runDetachedChatTurn`; therefore its exact arguments, run-registration sequence, and error-handling behavior are not specified here. The codebase exposes it as a websocket-module API for the scheduled-messages module. [server/modules/websocket/index.ts:8-11]()

**Diagram: Detached scheduled turn in code-entity terms**

```mermaid
flowchart LR
    Timer["Scheduled-message timer"] --> Caller["scheduled-messages module"]
    Caller --> Export["server/modules/websocket/index.ts"]
    Export --> Detached["runDetachedChatTurn"]
    Detached --> Registry["chatRunRegistry"]
    Detached --> Runtime["ProviderRuntimeGateway"]
    Runtime --> Writer["ChatSessionWriter"]
    Writer --> Events["NormalizedMessage events"]
    Events --> Registry
```

Sources: [server/modules/websocket/index.ts:8-11](), [server/modules/websocket/services/chat-run-registry.service.ts:10-36](), [server/modules/websocket/services/chat-websocket.service.ts:76-93](), [docs/architecture/01-websocket-transport.md:19-23]()

Sources: [server/modules/websocket/index.ts:8-11](), [server/modules/websocket/services/chat-run-registry.service.ts:10-36](), [server/modules/websocket/services/chat-websocket.service.ts:76-93](), [docs/architecture/01-websocket-transport.md:19-23]()

## Background work outliving a turn

A provider runtime may keep background work alive after the chat turn itself has completed. The runtime contract allows implementations to report sessions with outstanding work through `listBackgroundWork`, and to stop one task through `stopBackgroundTask`. [server/shared/interfaces.ts:45-58]() The websocket gateway exposes `hasBackgroundWork(sessionId)` and `stopBackgroundTask(...)` on its runtime interface. [server/modules/websocket/services/chat-websocket.service.ts:85-93]()

The registry’s `retainCompletedRun` callback is intended to connect this runtime state to event delivery. When background work remains, the completed run stays registered so its writer can continue sending live events and new subscribers can attach to it; eviction is retried while the callback remains true. [server/modules/websocket/services/chat-run-registry.service.ts:63-90]() This separates *turn completion*—the client-facing terminal `complete` event—from *runtime lifetime*, which may continue while agents, workflows, or commands are active. [server/modules/websocket/services/chat-run-registry.service.ts:63-68] [server/modules/providers/tests/claude-runtime-hold.test.ts:140-152]()

On the client, `useChatRealtimeHandlers` handles completion by deriving remaining background tasks from the session’s stored messages and reporting them through `onSessionBackground`; when no tasks remain, the session can be marked idle. [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116]() The supplied test demonstrates a workflow launch followed by `complete`: the session remains background work until a task notification settles the task, after which the client reports an empty task set and synchronizes the session. [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:82-123]()

The Claude runtime hold test demonstrates the runtime-side distinction: after a `complete` event, `listClaudeSDKBackgroundWork()` still reports the task and the CLI’s input stream remains held; stopping the outstanding task is handled separately. [server/modules/providers/tests/claude-runtime-hold.test.ts:140-157]() The provider interface specifies that stopping a task returns `false` when the session does not have that live task, while a rejected stop can be reported as `TASK_STOP_FAILED`. [server/shared/interfaces.ts:53-58]()

**Diagram: Turn completion versus background-task settlement**

```mermaid
stateDiagram-v2
    [*] --> TurnRunning
    TurnRunning --> TurnComplete: "kind complete"
    TurnComplete --> BackgroundWorkRetained: "runtime reports outstanding tasks"
    TurnComplete --> Idle: "no outstanding tasks"
    BackgroundWorkRetained --> BackgroundWorkRetained: "task_status progress"
    BackgroundWorkRetained --> Idle: "task_status notification settles final task"
    BackgroundWorkRetained --> Idle: "task stopped or otherwise settled"
```

Sources: [server/modules/websocket/services/chat-run-registry.service.ts:120-128](), [server/modules/websocket/services/chat-run-registry.service.ts:63-90](), [server/shared/interfaces.ts:45-58](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116](), [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:82-123](), [server/modules/providers/tests/claude-runtime-hold.test.ts:140-157]()

Sources: [server/modules/websocket/services/chat-run-registry.service.ts:63-90](), [server/shared/interfaces.ts:45-58](), [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116](), [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:82-123](), [server/modules/providers/tests/claude-runtime-hold.test.ts:140-157]()

### Stopping background tasks

The websocket gateway’s stop operation is scoped by provider, app session ID, and task ID. [server/modules/websocket/services/chat-websocket.service.ts:85-93]() The supplied stop-task tests establish that the provider is resolved from the session row, not from the client frame; a missing task ID is rejected before reaching the runtime, an unknown task produces `NO_SUCH_TASK`, and a failed stop produces `TASK_STOP_FAILED`. [server/modules/websocket/tests/chat-stop-task.test.ts:87-143]()

The client’s `BackgroundTasksStrip` presents running tasks and sends stop requests through the chat websocket; its props include the session ID and websocket send function. [src/modules/chat/transcript/BackgroundTasksStrip.tsx:18-40] [src/modules/chat/transcript/BackgroundTasksStrip.tsx:100-119]() The strip combines running launches derived from loaded transcript messages with tasks reported by the activity map, allowing tasks to remain visible even when their launch row is not loaded. [src/modules/chat/transcript/BackgroundTasksStrip.tsx:18-27] [src/modules/chat/transcript/BackgroundTasksStrip.tsx:106-119]()

Sources: [server/modules/websocket/services/chat-websocket.service.ts:85-93](), [server/modules/websocket/tests/chat-stop-task.test.ts:87-143](), [src/modules/chat/transcript/BackgroundTasksStrip.tsx:18-40](), [src/modules/chat/transcript/BackgroundTasksStrip.tsx:100-119]()

## Lifecycle invariants

- The registry keys runs by app session ID, while retaining the provider-native session ID separately for runtime addressing and history/resume mapping. [server/modules/websocket/services/chat-run-registry.service.ts:16-18] [server/modules/websocket/services/chat-run-registry.service.ts:26-36] [server/modules/websocket/services/chat-run-registry.service.ts:172-178]()
- Each recorded live event receives the next per-run `seq` and enters the replay buffer; the buffer is capped at 5,000 events. [server/modules/websocket/services/chat-run-registry.service.ts:93-135]()
- `complete` is terminal for the turn and is emitted at most once by the registry; `error` is not the terminal completion signal. [server/modules/websocket/services/chat-run-registry.service.ts:103-110]() [docs/architecture/01-websocket-transport.md:47-51]()
- A completed run is normally retained for five minutes, but remains available while the runtime reports background work for its session. [server/modules/websocket/services/chat-run-registry.service.ts:38-43] [server/modules/websocket/services/chat-run-registry.service.ts:63-90]()
- Socket disconnection detaches a viewer; it does not cancel the server-owned run. [docs/architecture/01-websocket-transport.md:39-44]()
- `onRunSettled` runs listeners asynchronously and isolates listener failures from the event that completed the run. [server/modules/websocket/services/chat-run-registry.service.ts:138-170]()

Sources: [server/modules/websocket/services/chat-run-registry.service.ts:16-18](), [server/modules/websocket/services/chat-run-registry.service.ts:26-36](), [server/modules/websocket/services/chat-run-registry.service.ts:38-43](), [server/modules/websocket/services/chat-run-registry.service.ts:63-90](), [server/modules/websocket/services/chat-run-registry.service.ts:93-135](), [server/modules/websocket/services/chat-run-registry.service.ts:138-170](), [docs/architecture/01-websocket-transport.md:39-51]()

---

# Page: Steering, Side Questions and Background Tasks

# Steering, Side Questions and Background Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/01-websocket-transport.md](docs/architecture/01-websocket-transport.md)
- [server/modules/providers/index.ts](server/modules/providers/index.ts)
- [server/modules/providers/list/claude/claude-side-question.provider.ts](server/modules/providers/list/claude/claude-side-question.provider.ts)
- [server/modules/providers/list/codex/codex-app-server.client.ts](server/modules/providers/list/codex/codex-app-server.client.ts)
- [server/modules/providers/list/opencode/opencode-runtime.provider.ts](server/modules/providers/list/opencode/opencode-runtime.provider.ts)
- [server/modules/providers/services/provider-capabilities.service.ts](server/modules/providers/services/provider-capabilities.service.ts)
- [server/modules/providers/services/provider-runtime.service.ts](server/modules/providers/services/provider-runtime.service.ts)
- [server/modules/providers/tests/claude-runtime-hold.test.ts](server/modules/providers/tests/claude-runtime-hold.test.ts)
- [server/modules/providers/tests/codex-side-question.test.ts](server/modules/providers/tests/codex-side-question.test.ts)
- [server/modules/providers/tests/fixtures/fake-opencode-serve.ts](server/modules/providers/tests/fixtures/fake-opencode-serve.ts)
- [server/modules/providers/tests/opencode-side-question.test.ts](server/modules/providers/tests/opencode-side-question.test.ts)
- [server/modules/providers/tests/provider-runtime-side-question.test.ts](server/modules/providers/tests/provider-runtime-side-question.test.ts)
- [server/modules/websocket/services/chat-websocket.service.ts](server/modules/websocket/services/chat-websocket.service.ts)
- [server/modules/websocket/tests/chat-stop-task.test.ts](server/modules/websocket/tests/chat-stop-task.test.ts)
- [server/shared/interfaces.ts](server/shared/interfaces.ts)
- [server/shared/utils.ts](server/shared/utils.ts)
- [src/modules/chat/ChatInterface.tsx](src/modules/chat/ChatInterface.tsx)
- [src/modules/chat/composer/BackgroundSendDialog.tsx](src/modules/chat/composer/BackgroundSendDialog.tsx)
- [src/modules/chat/composer/ChatComposer.tsx](src/modules/chat/composer/ChatComposer.tsx)
- [src/modules/chat/hooks/useChatComposerState.ts](src/modules/chat/hooks/useChatComposerState.ts)
- [src/modules/chat/hooks/useChatRealtimeHandlers.ts](src/modules/chat/hooks/useChatRealtimeHandlers.ts)
- [src/modules/chat/tests/backgroundSendDialog.test.tsx](src/modules/chat/tests/backgroundSendDialog.test.tsx)
- [src/modules/chat/tests/backgroundTasksStrip.test.tsx](src/modules/chat/tests/backgroundTasksStrip.test.tsx)
- [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx](src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx)
- [src/modules/chat/tests/composerSendCleanupScope.test.ts](src/modules/chat/tests/composerSendCleanupScope.test.ts)
- [src/modules/chat/tests/composerSendOverBackgroundWork.test.ts](src/modules/chat/tests/composerSendOverBackgroundWork.test.ts)
- [src/modules/chat/tests/composerSoftKeyboardEnter.test.tsx](src/modules/chat/tests/composerSoftKeyboardEnter.test.tsx)
- [src/modules/chat/transcript/BackgroundTasksStrip.tsx](src/modules/chat/transcript/BackgroundTasksStrip.tsx)

</details>



## Purpose and scope

This page explains three ways to handle work around a chat turn: steering a message into a turn that is already running, asking a side question without replacing that turn, and tracking or stopping work that continues after the turn completes. It covers the composer-to-WebSocket flow, the provider runtime contract, capability gating, and the frontend’s background-activity state. [src/modules/chat/hooks/useChatComposerState.ts:36-76](); [server/shared/interfaces.ts:30-81](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116]()

Sources: [src/modules/chat/hooks/useChatComposerState.ts:36-76](); [server/shared/interfaces.ts:30-81](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116]()

## Concepts and boundaries

| Concept | Meaning in this flow |
| --- | --- |
| **Steering** | Deliver a message to a running turn. The runtime may accept it for the model to read at its next tool-call boundary; if it cannot accept the message, the caller falls back to an ordinary new turn. [server/shared/interfaces.ts:73-81]() |
| **Side question** | Ask a question while a session is active using a provider-native fork when available, or a history-based fallback supplied by the provider runtime service. [server/shared/interfaces.ts:59-71]() |
| **Background task** | Work launched by a turn that remains outstanding after the turn’s `complete` event. The client can represent that session as background activity rather than idle. [server/shared/interfaces.ts:45-58](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:10-17]() |
| **Session fork** | A separate capability: materializing a transcript prefix as an independent, resumable provider session. It is distinct from asking a side question. [server/shared/interfaces.ts:99-105](); [server/shared/interfaces.ts:109-128]() |

Sources: [server/shared/interfaces.ts:45-81](); [server/shared/interfaces.ts:99-128](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:10-17]()

## Code entities at a glance

The following diagram maps user-facing actions to the symbols that implement their handling. Its provider-specific path begins at the WebSocket gateway and continues through the runtime contract; the supplied excerpts do not expose the full provider capability catalog or every provider implementation. [src/modules/chat/composer/ChatComposer.tsx:35-42](); [src/modules/chat/hooks/useChatComposerState.ts:30-34](); [server/modules/websocket/services/chat-websocket.service.ts:76-92](); [server/shared/interfaces.ts:36-81]()

**Diagram: User actions mapped to chat and provider entities**

```mermaid
flowchart LR
  User["User action"]
  SendMenu["ComposerSendMenu"]
  Composer["ChatComposer"]
  State["useChatComposerState"]
  Socket["chat WebSocket frame"]
  Gateway["chat-websocket.service.ts"]
  Runtime["ProviderRuntimeGateway"]
  Contract["IProviderRuntime"]
  SideHook["useAskSideQuestion"]
  SideStore["sideQuestionStore"]
  Strip["BackgroundTasksStrip"]

  User --> SendMenu
  SendMenu --> Composer
  Composer --> State
  State --> Socket
  Socket --> Gateway
  Gateway --> Runtime
  Runtime --> Contract
  State --> SideHook
  SideHook --> SideStore
  Strip --> User
```

Sources: [src/modules/chat/composer/ChatComposer.tsx:35-42](); [src/modules/chat/hooks/useChatComposerState.ts:30-34](); [server/modules/websocket/services/chat-websocket.service.ts:76-92](); [server/shared/interfaces.ts:36-81](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:7-10]()

## Steering a message into a running turn

### Client behavior and message identity

`useChatComposerState` receives provider capability flags, the WebSocket send function, session state, and UI callbacks. Its `SubmitOptions` includes `steerIntoTurn`; the option is documented as sending into a running turn instead of queueing, with an ordinary-send fallback if the turn has ended by the time the action is handled. [src/modules/chat/hooks/useChatComposerState.ts:36-76](); [src/modules/chat/hooks/useChatComposerState.ts:97-117]()

The hook defines `createSteerMessageId` to generate a v4 UUID for a steered message. The ID becomes the transcript UUID. It uses `crypto.randomUUID` when available and falls back to `crypto.getRandomValues`, covering contexts where `randomUUID` is unavailable. [src/modules/chat/hooks/useChatComposerState.ts:123-138]()

Steered messages can appear optimistically in the composer as pending cards. `ChatComposer` accepts `pendingSteers` and renders `SteeredMessageCard`; the realtime handler accepts `onSteerOutcome` so it can report acceptance/refusal and settle the card when the live user-message echo arrives. [src/modules/chat/composer/ChatComposer.tsx:35-42](); [src/modules/chat/composer/ChatComposer.tsx:96-103](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:48-53]()

The echo matcher accounts for text-only messages using the original ID and messages with images using derived IDs that begin with the original ID plus an underscore. This lets the client correlate split text/image echoes with the optimistic steered message. [src/modules/chat/hooks/useChatComposerState.ts:140-145]()

Sources: [src/modules/chat/hooks/useChatComposerState.ts:36-76](); [src/modules/chat/hooks/useChatComposerState.ts:97-145](); [src/modules/chat/composer/ChatComposer.tsx:35-42](); [src/modules/chat/composer/ChatComposer.tsx:96-103](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:48-53]()

### Server dispatch and runtime contract

`ProviderRuntimeGateway` exposes `steer(provider, sessionId, command, options)`, returning a boolean that indicates whether the running turn could take the message. Its comment specifies that `false` means no turn can take it. The gateway also exposes `run`, `abort`, `stopBackgroundTask`, and background-work inspection through the same provider boundary. [server/modules/websocket/services/chat-websocket.service.ts:76-92]()

At the provider-adapter boundary, `IProviderRuntime.steer` is optional. Implementations that support it deliver the message into the running turn without stopping that turn; the provider reads the message at its next tool-call boundary. The options carry verified image/file descriptors and the message UUID. A provider that cannot take the message resolves `false`, allowing the caller to send an ordinary new turn instead. [server/shared/interfaces.ts:73-81]()

The WebSocket gateway resolves runtime operations using session state rather than trusting a client-supplied provider. For `chat.send` and `chat.edit-send`, the shared target resolver obtains the session row and provider from the database. The stop-task tests also verify that the provider passed to the runtime comes from the session row, not the frame. [server/modules/websocket/services/chat-websocket.service.ts:158-200](); [server/modules/websocket/tests/chat-stop-task.test.ts:87-96]()

Sources: [server/modules/websocket/services/chat-websocket.service.ts:76-92](); [server/modules/websocket/services/chat-websocket.service.ts:158-200](); [server/shared/interfaces.ts:73-81](); [server/modules/websocket/tests/chat-stop-task.test.ts:87-96]()

**Diagram: Steering from composer through the runtime contract**

```mermaid
sequenceDiagram
  participant User as "User"
  participant Composer as "ChatComposer"
  participant State as "useChatComposerState"
  participant Gateway as "chat-websocket.service.ts"
  participant Runtime as "ProviderRuntimeGateway"
  participant Adapter as "IProviderRuntime.steer"

  User->>Composer: "Choose steer"
  Composer->>State: "SubmitOptions.steerIntoTurn"
  State->>State: "Create message UUID"
  State->>Gateway: "Send steering request"
  Gateway->>Runtime: "steer(provider, sessionId, command, options)"
  Runtime->>Adapter: "Optional provider steer method"
  Adapter-->>Runtime: "true or false"
  Runtime-->>State: "Accepted or refused outcome"
  State-->>Composer: "Keep or settle pending steer card"
  Note over Runtime,Adapter: "False means fall back to an ordinary send"
```

Sources: [src/modules/chat/composer/ChatComposer.tsx:96-103](); [src/modules/chat/hooks/useChatComposerState.ts:97-145](); [server/modules/websocket/services/chat-websocket.service.ts:76-92](); [server/shared/interfaces.ts:73-81](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:48-53]()

## Side-question forks

### Provider contract and fallback

`IProviderRuntime.askSideQuestion` is optional and accepts a `SideQuestionRequest`, a `SideQuestionSink`, and the runtime context. A provider implementing it can use its native fork capability. When it is absent, the provider runtime service supplies history and drives the Claude adapter as a fallback. The contract says the method returns a `SideQuestionOutcome` for both success and error rather than rejecting. [server/shared/interfaces.ts:59-71]()

This is separate from `IProvider.fork`. The latter is an optional transcript-branching facet that copies a conversation, up to an optional anchor, into a new provider session. The side-question contract is for asking while a session is active; the fork facet is for creating an independently resumable session. [server/shared/interfaces.ts:90-105](); [server/shared/interfaces.ts:109-128]()

On the client, `useChatComposerState` imports and uses `useAskSideQuestion`. It receives `supportsSideQuestions` as a capability input, documented as gating the `/btw` branch and initially false until capabilities have loaded. `ChatComposer` passes the same capability to its send-menu and background-send UI so unsupported providers are not offered the side-question choice. [src/modules/chat/hooks/useChatComposerState.ts:30-34](); [src/modules/chat/hooks/useChatComposerState.ts:75-76](); [src/modules/chat/composer/ChatComposer.tsx:96-101]()

The composer state also receives `isConnected`; the documented reason is to avoid sending a side-question request that would be dropped while the socket is disconnected, leaving an optimistic entry pending indefinitely. [src/modules/chat/hooks/useChatComposerState.ts:53-60]()

Sources: [server/shared/interfaces.ts:59-71](); [server/shared/interfaces.ts:90-128](); [src/modules/chat/hooks/useChatComposerState.ts:30-34](); [src/modules/chat/hooks/useChatComposerState.ts:53-76](); [src/modules/chat/composer/ChatComposer.tsx:96-101]()

### Capability matrix and what it controls

The frontend consumes provider capability results through `useChatProviderState` and passes the resulting flags into the composer state. `ChatInterface` obtains `supportsSessionForking`, `supportsSideQuestions`, and `supportsSteering` from that hook. The composer state uses `supportsSteering` to gate the send-menu Steer choice, and `supportsSideQuestions` to gate the `/btw` path. [src/modules/chat/ChatInterface.tsx:104-132](); [src/modules/chat/hooks/useChatComposerState.ts:55-60](); [src/modules/chat/hooks/useChatComposerState.ts:75-76]()

The supplied code excerpts identify the capability service and provider-specific side-question implementations as additional files, but do not include their contents. Therefore, the matrix below describes the capability semantics visible in the contracts and UI, not per-provider support values. The exact provider-by-provider entries cannot be established from the excerpts. [src/modules/providers/services/provider-capabilities.service.ts](); [server/shared/interfaces.ts:59-81]()

| Capability | Contract or UI gate | Effect |
| --- | --- | --- |
| Steering | Optional `IProviderRuntime.steer`; frontend `supportsSteering` | Offers steering only when the capability is available; runtime refusal permits fallback to ordinary send. [server/shared/interfaces.ts:73-81](); [src/modules/chat/hooks/useChatComposerState.ts:55-60]() |
| Side questions | Optional `IProviderRuntime.askSideQuestion`; frontend `supportsSideQuestions` | Uses a provider-native fork when available, otherwise the documented history/Claude fallback; the UI gates the `/btw` and send-menu choices. [server/shared/interfaces.ts:59-71](); [src/modules/chat/hooks/useChatComposerState.ts:75-76](); [src/modules/chat/composer/ChatComposer.tsx:96-101]() |
| Session forking | Optional `IProvider.fork`; frontend `supportsSessionForking` | Enables transcript branching into an independent resumable provider session; it is not the side-question mechanism. [server/shared/interfaces.ts:99-105](); [server/shared/interfaces.ts:109-128](); [src/modules/chat/ChatInterface.tsx:124-128]() |

Sources: [server/shared/interfaces.ts:59-81](); [server/shared/interfaces.ts:90-128](); [src/modules/chat/ChatInterface.tsx:104-132](); [src/modules/chat/hooks/useChatComposerState.ts:55-76](); [src/modules/chat/composer/ChatComposer.tsx:96-101]()

**Diagram: Capability flags and contract-level behavior**

```mermaid
flowchart TD
  Provider["Provider adapter"]
  Runtime["IProviderRuntime"]
  Steering["steer?"]
  SideQuestion["askSideQuestion?"]
  Fork["IProvider.fork?"]
  Capability["provider capability result"]
  ProviderState["useChatProviderState"]
  Composer["ChatComposer"]
  Turn["Running turn"]
  Side["Side-question outcome"]
  NewSession["Independent provider session"]

  Provider --> Runtime
  Runtime --> Steering
  Runtime --> SideQuestion
  Provider --> Fork
  Capability --> ProviderState
  ProviderState --> Composer
  Composer -->|"supportsSteering"| Steering
  Composer -->|"supportsSideQuestions"| SideQuestion
  Steering --> Turn
  SideQuestion --> Side
  SideQuestion -->|"No native method"| Side
  Fork --> NewSession
```

Sources: [server/shared/interfaces.ts:36-81](); [server/shared/interfaces.ts:90-128](); [src/modules/chat/ChatInterface.tsx:104-132](); [src/modules/chat/composer/ChatComposer.tsx:96-103]()

## Background tasks and the task strip

### Turn completion versus session activity

`IProviderRuntime` optionally exposes `listBackgroundWork` and `stopBackgroundTask`. The first reports sessions with outstanding tasks even if their turn has ended; the second stops one task and returns `false` when that session has no live process tracking that task. A rejected stop can be surfaced by the caller as a task-stop failure. [server/shared/interfaces.ts:45-58]()

The realtime hook derives background activity from the session’s stored normalized messages. `reportRemainingBackgroundWork` calls `collectRunningBackgroundTasks` on the session store’s messages and reports the result through `onSessionBackground`. Its comment identifies this as the same task-state fold used by transcript cards. [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116]()

The background-work tests describe the expected lifecycle: after task-launch events and a successful `complete`, the session remains background activity if tasks are still running. Progress does not remove a task. A task notification that settles it triggers a history sync and leaves the session idle when no tasks remain. An aborted turn leaves the session idle. [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:10-17](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:82-123](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:125-136]()

`ChatComposer` includes `BackgroundSendDialog`, `BackgroundSendChoice`, and a send-menu callback with the choices `queue`, `steer`, `sideQuestion`, and `send`. Those controls distinguish what to do with a new message when activity is in progress; they are separate from the runtime’s later reporting of launched tasks. [src/modules/chat/composer/ChatComposer.tsx:35-42](); [src/modules/chat/composer/ChatComposer.tsx:84-103]()

Sources: [server/shared/interfaces.ts:45-58](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:10-17](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:82-136](); [src/modules/chat/composer/ChatComposer.tsx:35-42](); [src/modules/chat/composer/ChatComposer.tsx:84-103]()

**Diagram: A completed turn can leave background activity**

```mermaid
stateDiagram-v2
  [*] --> TurnRunning
  TurnRunning --> TurnComplete: "complete with no running tasks"
  TurnComplete --> Idle: "no remaining tasks"
  TurnRunning --> BackgroundOnly: "complete with tasks still running"
  BackgroundOnly --> BackgroundOnly: "task_status progress"
  BackgroundOnly --> Idle: "task notification settles final task"
  TurnRunning --> Idle: "aborted"
  Idle --> [*]
```

Sources: [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:88-136]()

### Background task strip and task state

The background task strip is part of the chat feature cluster, with `BackgroundTasksStrip` and `backgroundTasksStrip.test.tsx` identified as relevant files. The supplied excerpts do not include the component’s implementation, so details such as its exact grouping, rendering, and click behavior are not specified here. The observable state feeding background activity is gathered from normalized session messages by `collectRunningBackgroundTasks`. [src/modules/chat/hooks/useChatRealtimeHandlers.ts:9-10](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:82-105]()

For the workflow example in the test, the task is identified by `taskId`, linked to its launch using `toolUseId`, and described with fields such as `taskType`, `description`, and `workflowName`. The task starts from an asynchronous launch acknowledgement and a `task_status` event. The realtime handler’s background report includes the task ID and launch metadata. [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:82-105]()

Sources: [src/modules/chat/hooks/useChatRealtimeHandlers.ts:9-10](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:82-105]()

## Stop-task flow

### Client command and gateway validation

The WebSocket gateway exposes `stopBackgroundTask(provider, sessionId, taskId)` on `ProviderRuntimeGateway`. The server-side stop-task test sends a `chat.stop-task` frame containing `sessionId` and `taskId`; it verifies that the runtime receives the provider derived from the database session row and that a successful stop is not echoed as a direct frame to the requesting socket. [server/modules/websocket/services/chat-websocket.service.ts:76-92](); [server/modules/websocket/tests/chat-stop-task.test.ts:87-96]()

The tests specify the main protocol outcomes:

| Condition | Outcome |
| --- | --- |
| Known live task | Forward to the session’s provider runtime. [server/modules/websocket/tests/chat-stop-task.test.ts:87-96]() |
| Runtime does not track the task | `protocol_error` with `NO_SUCH_TASK`, including the session and task IDs. [server/modules/websocket/tests/chat-stop-task.test.ts:99-111]() |
| Stop operation throws | `TASK_STOP_FAILED`, including the task ID and runtime error text. [server/modules/websocket/tests/chat-stop-task.test.ts:113-123]() |
| Missing task ID | `TASK_ID_REQUIRED`; the runtime is not called. [server/modules/websocket/tests/chat-stop-task.test.ts:125-133]() |
| Unknown session | `SESSION_NOT_FOUND`; the runtime is not called. [server/modules/websocket/tests/chat-stop-task.test.ts:135-143]() |

The runtime contract says a stop can return `false` when the session has no live process tracking the task, or when that task has already settled or does not belong to that runtime. The WebSocket tests establish that an untracked task is reported as `NO_SUCH_TASK`. [server/shared/interfaces.ts:53-58](); [server/modules/websocket/tests/chat-stop-task.test.ts:99-111]()

Sources: [server/modules/websocket/services/chat-websocket.service.ts:76-92](); [server/shared/interfaces.ts:53-58](); [server/modules/websocket/tests/chat-stop-task.test.ts:87-143]()

**Diagram: Stop-task validation and runtime delegation**

```mermaid
sequenceDiagram
  participant UI as "Background task UI"
  participant WS as "chat WebSocket"
  participant Handler as "handleChatConnection"
  participant Session as "sessionsDb session row"
  participant Gateway as "ProviderRuntimeGateway.stopBackgroundTask"
  participant Runtime as "IProviderRuntime.stopBackgroundTask"

  UI->>WS: "chat.stop-task(sessionId, taskId)"
  WS->>Handler: "Handle frame"
  Handler->>Handler: "Validate sessionId and taskId"
  Handler->>Session: "Resolve session and provider"
  Session-->>Handler: "Session provider"
  Handler->>Gateway: "stopBackgroundTask(provider, sessionId, taskId)"
  Gateway->>Runtime: "Stop tracked task"
  Runtime-->>Gateway: "Stopped, not tracked, or failure"
  Gateway-->>Handler: "Result"
  alt "Task stopped"
    Handler-->>WS: "No direct success echo"
  else "Missing or unknown task"
    Handler-->>WS: "protocol_error: NO_SUCH_TASK"
  else "Stop failed"
    Handler-->>WS: "protocol_error: TASK_STOP_FAILED"
  end
```

Sources: [server/modules/websocket/services/chat-websocket.service.ts:76-92](); [server/modules/websocket/tests/chat-stop-task.test.ts:87-143](); [server/shared/interfaces.ts:53-58]()

### Claude runtime hold behavior

The Claude runtime tests document a case where `queryClaudeSDK` keeps the CLI’s prompt input open after the turn’s result while background work remains outstanding. The runtime reports completion for the turn while retaining the task in `listClaudeSDKBackgroundWork`; stopping the last outstanding task releases the held process. [server/modules/providers/tests/claude-runtime-hold.test.ts:16-21](); [server/modules/providers/tests/claude-runtime-hold.test.ts:140-156]()

This illustrates why turn completion and background-task completion are separate lifecycle events: the client can finish the assistant turn while the provider process remains available to track or stop the work it launched. The realtime tests separately show the frontend retaining background activity after `complete` and returning to idle when the task’s notification settles it. [server/modules/providers/tests/claude-runtime-hold.test.ts:140-156](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:88-123]()

Sources: [server/modules/providers/tests/claude-runtime-hold.test.ts:16-21](); [server/modules/providers/tests/claude-runtime-hold.test.ts:140-156](); [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:88-123]()

## Implementation boundaries and troubleshooting

- **Steer is not queueing.** Steering targets the active turn; the provider runtime can decline it when no turn can accept the message, after which the ordinary-send path is used. [src/modules/chat/hooks/useChatComposerState.ts:107-117](); [server/shared/interfaces.ts:73-81]()
- **Side questions are not session forks.** `askSideQuestion` may use a native provider fork or a history-based fallback; `IProvider.fork` creates a new resumable provider session. [server/shared/interfaces.ts:59-71](); [server/shared/interfaces.ts:99-128]()
- **Capability flags are UI gates, not proof of runtime success.** The composer hides or disables unsupported actions, but steering still has a runtime acceptance result. [src/modules/chat/hooks/useChatComposerState.ts:55-60](); [src/modules/chat/hooks/useChatComposerState.ts:75-76](); [server/shared/interfaces.ts:73-81]()
- **A completed turn may still be active as background work.** The realtime handler derives remaining tasks from stored session messages and reports background activity separately from idle. [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116]()
- **Stop-task errors are protocol errors.** Use the returned error code to distinguish missing IDs, unknown sessions/tasks, and failures while stopping a task. [server/modules/websocket/tests/chat-stop-task.test.ts:99-143]()

Sources: [src/modules/chat/hooks/useChatComposerState.ts:55-76](); [src/modules/chat/hooks/useChatComposerState.ts:97-117](); [server/shared/interfaces.ts:59-81](); [server/shared/interfaces.ts:99-128](); [src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116](); [server/modules/websocket/tests/chat-stop-task.test.ts:99-143]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/modules/browser-use/browser-use.routes.ts](server/modules/browser-use/browser-use.routes.ts)
- [server/shared/types.ts](server/shared/types.ts)
- [src/modules/browser-use/BrowserUsePanel.tsx](src/modules/browser-use/BrowserUsePanel.tsx)
- [src/modules/project-workspace/ProjectMainRegion.tsx](src/modules/project-workspace/ProjectMainRegion.tsx)
- [src/modules/project-workspace/WorkspaceMain.tsx](src/modules/project-workspace/WorkspaceMain.tsx)
- [src/modules/project-workspace/context/ProjectsStateContext.tsx](src/modules/project-workspace/context/ProjectsStateContext.tsx)
- [src/modules/project-workspace/hooks/useProjectsState.ts](src/modules/project-workspace/hooks/useProjectsState.ts)
- [src/modules/project-workspace/hooks/useSessionTitleRename.ts](src/modules/project-workspace/hooks/useSessionTitleRename.ts)
- [src/modules/project-workspace/tests/projectsStateRenameSession.test.ts](src/modules/project-workspace/tests/projectsStateRenameSession.test.ts)
- [src/modules/project-workspace/tests/workspaceTitleRename.test.tsx](src/modules/project-workspace/tests/workspaceTitleRename.test.tsx)
- [src/shared/api.ts](src/shared/api.ts)
- [src/shared/authToken.ts](src/shared/authToken.ts)
- [src/shared/tests/authenticatedFetch.test.ts](src/shared/tests/authenticatedFetch.test.ts)
- [src/shared/types.ts](src/shared/types.ts)

</details>



## Purpose and scope

This page describes the frontend structure visible in the supplied source: the project-workspace state boundary, the workspace shell and its feature-module composition, shared API and type contracts, and the way project state reaches the main workspace view. It does not infer unprovided app-entry, top-level routing, WebSocket-provider, or chat-hook implementations. [src/modules/project-workspace/context/ProjectsStateContext.tsx:46-76]()

Sources: [src/modules/project-workspace/context/ProjectsStateContext.tsx:46-76]()

## Architecture Overview

The project workspace is organized around `useProjectsState`, which owns project and session state and exposes selected slices through `ProjectsStateProvider`. `ProjectMainRegion` reads the main slice and adapts it into props for `WorkspaceMain`; the latter composes feature modules such as chat, file tree, shell, Git, plugins, browser use, command palette, TaskMaster, and code editor. [src/modules/project-workspace/context/ProjectsStateContext.tsx:61-76]()[src/modules/project-workspace/ProjectMainRegion.tsx:7-28]()[src/modules/project-workspace/WorkspaceMain.tsx:3-17]()

The supplied files establish this workspace composition and its typed shared API boundary, but do not show the root React entry point or route definitions. `ProjectMainRegion` does show session navigation to `/session/<id>` through its `navigate` callback. [src/modules/project-workspace/ProjectMainRegion.tsx:34-39]()

### Workspace composition

| Concern | Code entity | Responsibility |
|---|---|---|
| Project/session state | `useProjectsState` | Supplies workspace state and actions to the provider. [src/modules/project-workspace/context/ProjectsStateContext.tsx:61-76]() |
| State distribution | `ProjectsStateProvider` | Publishes memoized sidebar, main, command, effects, and active-session context values. [src/modules/project-workspace/context/ProjectsStateContext.tsx:78-162]() |
| Main-region adapter | `ProjectMainRegion` | Reads main state, prepares navigation/session callbacks, and renders `WorkspaceMain`. [src/modules/project-workspace/ProjectMainRegion.tsx:14-28]()[src/modules/project-workspace/ProjectMainRegion.tsx:30-75]() |
| Workspace shell | `WorkspaceMain` | Chooses loading, empty, or selected-project rendering and composes the project’s active tab content. [src/modules/project-workspace/WorkspaceMain.tsx:136-168]() |
| Shared request layer | `authenticatedFetch`, `api`, `readApiJson` | Provides request authentication and response/error helpers. [src/shared/api.ts:15-59]()[src/shared/api.ts:81-123]() |
| Shared frontend contracts | `Project`, `ProjectSession`, `AppTab`, `LLMProvider` | Define project/session identity, workspace tabs, and provider identifiers. [src/shared/types.ts:7-8]()[src/shared/types.ts:71-72]()[src/shared/types.ts:88-109]()[src/shared/types.ts:130-141]() |

Sources: [src/modules/project-workspace/context/ProjectsStateContext.tsx:61-162](), [src/modules/project-workspace/ProjectMainRegion.tsx:14-75](), [src/modules/project-workspace/WorkspaceMain.tsx:136-168](), [src/shared/api.ts:15-59](), [src/shared/api.ts:81-123](), [src/shared/types.ts:7-8](), [src/shared/types.ts:71-72](), [src/shared/types.ts:88-109](), [src/shared/types.ts:130-141]()

**Diagram: Workspace concepts mapped to code entities**

```mermaid
graph TD
    State["Project and session state"] --> Hook["useProjectsState"]
    Hook --> Provider["ProjectsStateProvider"]
    Provider --> Context["ProjectMainContext"]
    Context --> Region["ProjectMainRegion"]
    Region --> Shell["WorkspaceMain"]
    Shell --> Chat["ChatInterface"]
    Shell --> Files["FileTree"]
    Shell --> Git["GitPanel"]
    Shell --> Browser["BrowserUsePanel"]
    Shell --> Editor["EditorSidebar"]
```

Sources: [src/modules/project-workspace/context/ProjectsStateContext.tsx:55-76]()[src/modules/project-workspace/ProjectMainRegion.tsx:14-28]()[src/modules/project-workspace/ProjectMainRegion.tsx:52-75]()[src/modules/project-workspace/WorkspaceMain.tsx:3-17]()

## React Context Architecture

`ProjectsStateProvider` calls `useProjectsState` with the current session ID, router navigation callback, websocket event subscription, mobile flag, and session-processing predicate. It then derives five context values from that state. The slices are separately memoized, allowing consumers to access a narrower contract rather than the entire hook return value. [src/modules/project-workspace/context/ProjectsStateContext.tsx:46-76]()[src/modules/project-workspace/context/ProjectsStateContext.tsx:78-148]()

The context hooks—`useProjectSidebarState`, `useProjectMainState`, `useProjectCommandState`, `useProjectEffectsState`, and `useProjectActiveSessionState`—all pass through `useRequiredProjectContext`. Calling one outside `ProjectsStateProvider` throws an error naming the required hook/provider relationship. [src/modules/project-workspace/context/ProjectsStateContext.tsx:165-193]()

| Context slice | Exposed state |
|---|---|
| Sidebar | `sidebarOpen`, `setSidebarOpen`, `sidebarSharedProps`. [src/modules/project-workspace/context/ProjectsStateContext.tsx:10-13]() |
| Main | Selected project/session, active tab, loading state, session triggers, project selection/refresh, rename, and settings actions. [src/modules/project-workspace/context/ProjectsStateContext.tsx:15-30]() |
| Command | Selected project, new-session handler, settings action, and tab setter. [src/modules/project-workspace/context/ProjectsStateContext.tsx:32-35]() |
| Effects | Settings, silent project refresh, tab setter, and sidebar setter. [src/modules/project-workspace/context/ProjectsStateContext.tsx:37-40]() |
| Active session | `activeSessionId`, resolved from the selected session ID or route session ID. [src/modules/project-workspace/context/ProjectsStateContext.tsx:42-44]()[src/modules/project-workspace/context/ProjectsStateContext.tsx:145-148]() |

**Diagram: Context slices and their consumers’ state contracts**

```mermaid
graph TD
    Hook["useProjectsState"] --> Provider["ProjectsStateProvider"]
    Provider --> SidebarContext["ProjectSidebarContext"]
    Provider --> MainContext["ProjectMainContext"]
    Provider --> CommandContext["ProjectCommandContext"]
    Provider --> EffectsContext["ProjectEffectsContext"]
    Provider --> ActiveContext["ProjectActiveSessionContext"]
    MainContext --> MainHook["useProjectMainState"]
    SidebarContext --> SidebarHook["useProjectSidebarState"]
    CommandContext --> CommandHook["useProjectCommandState"]
    EffectsContext --> EffectsHook["useProjectEffectsState"]
    ActiveContext --> ActiveHook["useProjectActiveSessionState"]
```

Sources: [src/modules/project-workspace/context/ProjectsStateContext.tsx:55-59]()[src/modules/project-workspace/context/ProjectsStateContext.tsx:78-162]()[src/modules/project-workspace/context/ProjectsStateContext.tsx:172-193]()

## Workspace Shell and Feature Modules

`ProjectMainRegion` binds the main context slice to `WorkspaceMain`. It turns session navigation into a `/session/${targetSessionId}` route, registers newly established sessions optimistically, and exposes silent project refresh and session rename callbacks. It is wrapped in `memo`. [src/modules/project-workspace/ProjectMainRegion.tsx:14-28]()[src/modules/project-workspace/ProjectMainRegion.tsx:30-75]()

`WorkspaceMain` reads UI preferences, TaskMaster settings, and browser-use availability. It synchronizes TaskMaster with the selected project, obtains editor-sidebar operations, and resolves file references before opening them. It registers file and directory operations with the command palette. [src/modules/project-workspace/WorkspaceMain.tsx:62-94]()[src/modules/project-workspace/WorkspaceMain.tsx:111-134]()

Rendering proceeds through three broad states: a loading view, an empty view when no project is selected, or the selected-project shell with `WorkspaceHeader` and active-tab content. The tab contract includes `chat`, `files`, `shell`, `git`, `tasks`, `browser`, and plugin-namespaced tabs. Task and browser tabs are returned to chat if their corresponding feature is unavailable. [src/modules/project-workspace/WorkspaceMain.tsx:73-74]()[src/modules/project-workspace/WorkspaceMain.tsx:96-106]()[src/modules/project-workspace/WorkspaceMain.tsx:136-168]()[src/shared/types.ts:71-72]()

The visible feature composition imports `ChatInterface`, `FileTree`, `StandaloneShell`, `GitPanel`, `PluginTabContent`, `BrowserUsePanel`, `TaskMasterPanel`, `EditorSidebar`, `WorkspaceHeader`, and workspace state/error-boundary components. [src/modules/project-workspace/WorkspaceMain.tsx:3-17]()

**Diagram: Active workspace tab mapped to feature components**

```mermaid
graph LR
    WorkspaceMain["WorkspaceMain"] --> Tab["AppTab"]
    Tab --> Chat["ChatInterface"]
    Tab --> Files["FileTree"]
    Tab --> Shell["StandaloneShell"]
    Tab --> Git["GitPanel"]
    Tab --> Tasks["TaskMasterPanel"]
    Tab --> Browser["BrowserUsePanel"]
    Tab --> Plugin["PluginTabContent"]
    WorkspaceMain --> Editor["EditorSidebar"]
    WorkspaceMain --> Header["WorkspaceHeader"]
```

Sources: [src/modules/project-workspace/WorkspaceMain.tsx:3-17]()[src/modules/project-workspace/WorkspaceMain.tsx:144-168]()[src/shared/types.ts:71-72]()

## Project and Session State Flow

The provider’s `useProjectsState` input contract includes `sessionId`, `navigate`, `subscribe`, `isMobile`, and `isSessionProcessing`. The hook’s supplied source defines a `SessionUpsertedEvent` shape for a per-session sidebar delta, including session ID, provider, session payload, and nullable project metadata. [src/modules/project-workspace/context/ProjectsStateContext.tsx:46-76]()[src/modules/project-workspace/hooks/useProjectsState.ts:14-44]()

The state hook also contains helpers for normalizing provider identity and merging project/session pages. Provider identity is read from `__provider` or `provider`, with `claude` as the fallback; normalization stores the resolved provider in `__provider`. The shown merge helpers preserve previously loaded sessions when an incoming page contains fewer sessions and merge TaskMaster cache data by `projectId`. [src/modules/project-workspace/hooks/useProjectsState.ts:81-95]()[src/modules/project-workspace/hooks/useProjectsState.ts:123-147]()[src/modules/project-workspace/hooks/useProjectsState.ts:172-205]()

`ProjectMainRegion` forwards selected project/session state and the active tab to `WorkspaceMain`. When the chat establishes a session, the region calls `registerOptimisticSession`; when the UI requests session navigation, it uses the route path `/session/${targetSessionId}`. [src/modules/project-workspace/ProjectMainRegion.tsx:34-46]()[src/modules/project-workspace/ProjectMainRegion.tsx:52-71]()

**Diagram: Session update and workspace navigation code path**

```mermaid
sequenceDiagram
    participant Events as "subscribe"
    participant Hook as "useProjectsState"
    participant Provider as "ProjectsStateProvider"
    participant Region as "ProjectMainRegion"
    participant Shell as "WorkspaceMain"
    Events->>Hook: "ServerEvent"
    Hook->>Provider: "selectedProject and selectedSession state"
    Provider->>Region: "useProjectMainState"
    Region->>Shell: "WorkspaceMain props"
    Shell->>Region: "onSessionEstablished"
    Region->>Hook: "registerOptimisticSession"
    Region->>Region: "navigate /session/${targetSessionId}"
```

Sources: [src/modules/project-workspace/context/ProjectsStateContext.tsx:46-76]()[src/modules/project-workspace/context/ProjectsStateContext.tsx:61-76]()[src/modules/project-workspace/ProjectMainRegion.tsx:14-28]()[src/modules/project-workspace/ProjectMainRegion.tsx:34-46]()[src/modules/project-workspace/ProjectMainRegion.tsx:52-71]()

Sources: [src/modules/project-workspace/hooks/useProjectsState.ts:14-44]()[src/modules/project-workspace/hooks/useProjectsState.ts:81-95]()[src/modules/project-workspace/hooks/useProjectsState.ts:123-147]()[src/modules/project-workspace/hooks/useProjectsState.ts:172-205]()

## Shared API and UI Library

`authenticatedFetch` is the shared HTTP entry point shown in the supplied files. It reads the stored auth token, sets JSON content type for non-`FormData` requests, conditionally adds a bearer token outside platform builds, uses `cache: 'no-store'`, and processes refreshed-token and authentication-error response headers. [src/shared/api.ts:15-59]()

`readApiJson<T>` parses a JSON response and throws `ApiRequestError` on an unsuccessful HTTP response or a payload with `success: false`. The error carries status, optional machine-readable code, and details. `readApiErrorMessage` is the non-throwing helper for extracting a readable string from supported response shapes. [src/shared/api.ts:81-123]()[src/shared/api.ts:125-153]()

The shared UI library is imported from `@/shared/ui` by `BrowserUsePanel`, which uses `Badge`, `Button`, and `Input`. The supplied files establish those import points but do not include the library’s component implementations. [src/modules/browser-use/BrowserUsePanel.tsx:19-21]()

| Shared entity | Frontend role |
|---|---|
| `authenticatedFetch` | Adds request defaults and applies auth-token response handling. [src/shared/api.ts:15-59]() |
| `ApiRequestError` | Typed error with `code`, `details`, and HTTP `status`. [src/shared/api.ts:90-102]() |
| `readApiJson` | Parses successful JSON or throws a structured request error. [src/shared/api.ts:104-123]() |
| `readApiErrorMessage` | Extracts a non-blank human-readable error message. [src/shared/api.ts:125-153]() |
| `Badge`, `Button`, `Input` | Shared UI primitives consumed by `BrowserUsePanel`. [src/modules/browser-use/BrowserUsePanel.tsx:19-21]() |

**Diagram: Frontend request flow mapped to shared API functions**

```mermaid
flowchart LR
    Feature["Feature module"]
    Fetch["authenticatedFetch"]
    Token["getStoredAuthToken"]
    Server["HTTP API"]
    Refresh["storeAuthToken"]
    Parse["readApiJson"]
    Error["ApiRequestError"]
    Feature --> Fetch
    Fetch --> Token
    Fetch --> Server
    Server --> Refresh
    Server --> Parse
    Parse --> Error
```

Sources: [src/shared/api.ts:1-7]()[src/shared/api.ts:15-59]()[src/shared/api.ts:90-123]()

## TypeScript Types in `src/shared`

`src/shared/types.ts` supplies frontend domain types for provider selection, model catalogs, projects, sessions, workspace tabs, scheduled messages, and background-task summaries. `LLMProvider` is the union `claude | cursor | codex | opencode`; `AppTab` includes the built-in workspace tabs and a `plugin:${string}` namespace. [src/shared/types.ts:7-8]()[src/shared/types.ts:71-86]()

`Project` uses `projectId` as its identity and includes display name, full path, optional path, star state, loaded sessions, session metadata, and TaskMaster information. `ProjectSession` includes session identifiers and optional provider/project metadata, plus fork-related fields. [src/shared/types.ts:88-109]()[src/shared/types.ts:118-141]()

The frontend model types represent a selectable model with optional reasoning-effort choices, a provider catalog with default selection and optional effort/custom-only settings, custom model input, and asynchronous model mutation actions. [src/shared/types.ts:10-24]()[src/shared/types.ts:26-38]()[src/shared/types.ts:40-65]()

`src/shared/api.ts` defines request options, request helpers, `ApiRequestError`, and response parsing helpers; the frontend API module and domain types therefore provide distinct shared boundaries for transport behavior and UI data contracts. [src/shared/api.ts:9-13]()[src/shared/api.ts:90-153]()

| Type | Purpose |
|---|---|
| `LLMProvider` | Provider identifier used by frontend state and model selection. [src/shared/types.ts:7-8]() |
| `ProviderModelOption` | Model picker row with optional reasoning-effort metadata. [src/shared/types.ts:10-24]() |
| `ProviderModelsDefinition` | Provider catalog, default model, and optional catalog flags. [src/shared/types.ts:26-38]() |
| `AppTab` | Workspace pane identifier, including plugin tab namespacing. [src/shared/types.ts:71-72]() |
| `ScheduledMessage` | Scheduled session message, status, ISO schedule time, and failure reason. [src/shared/types.ts:74-86]() |
| `ProjectSession` | Session row and optional provider, project, and fork metadata. [src/shared/types.ts:88-109]() |
| `Project` | Project identity, path, display metadata, sessions, and TaskMaster state. [src/shared/types.ts:118-141]() |
| `BackgroundTaskSummary` | Summary of a task that may continue after a turn ends. [src/shared/types.ts:170-189]() |

Sources: [src/shared/types.ts:7-8]()[src/shared/types.ts:10-65]()[src/shared/types.ts:71-109]()[src/shared/types.ts:118-141]()[src/shared/types.ts:170-189]()[src/shared/api.ts:9-13]()[src/shared/api.ts:90-153]()

## Session Title Rename Hook

`useSessionTitleRename` encapsulates the workspace-header title-edit state. It associates each draft with the session ID for which editing began, so a session switch during editing cannot redirect the draft to a different session. `startEditing` initializes the draft from the current title; `saveDraft` trims input, ignores empty or unchanged values, prevents concurrent saves, and calls `onRenameSession`. [src/modules/project-workspace/hooks/useSessionTitleRename.ts:5-20]()[src/modules/project-workspace/hooks/useSessionTitleRename.ts:41-56]()[src/modules/project-workspace/hooks/useSessionTitleRename.ts:69-110]()

The hook focuses and selects the input while editing. Enter saves unless the key event is composing an IME candidate; Escape cancels. The key handler stops propagation so rename keystrokes do not reach workspace-level shortcuts. [src/modules/project-workspace/hooks/useSessionTitleRename.ts:59-67]()[src/modules/project-workspace/hooks/useSessionTitleRename.ts:112-126]()

Sources: [src/modules/project-workspace/hooks/useSessionTitleRename.ts:5-20]()[src/modules/project-workspace/hooks/useSessionTitleRename.ts:41-56]()[src/modules/project-workspace/hooks/useSessionTitleRename.ts:59-67]()[src/modules/project-workspace/hooks/useSessionTitleRename.ts:69-138]()

## Browser Use as a Feature-Module Example

`BrowserUsePanel` is consumed by the project workspace as the browser tab’s session list and live preview. Its local state tracks runtime status, sessions, selected session, refresh/action activity, installation, fullscreen state, and errors. [src/modules/browser-use/BrowserUsePanel.tsx:145-157]()

The panel uses the shared `api`, `readApiJson`, and `ApiRequestError` boundary, while its status and session types are local to the component. A shared operation lock prevents refresh and browser-input operations from overwriting each other’s results. [src/modules/browser-use/BrowserUsePanel.tsx:19-55]()[src/modules/browser-use/BrowserUsePanel.tsx:145-157]()

Sources: [src/modules/browser-use/BrowserUsePanel.tsx:19-55]()[src/modules/browser-use/BrowserUsePanel.tsx:145-157]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/01-websocket-transport.md](docs/architecture/01-websocket-transport.md)
- [server/modules/notifications/notifications.routes.ts](server/modules/notifications/notifications.routes.ts)
- [server/modules/notifications/services/notification-orchestrator.service.js](server/modules/notifications/services/notification-orchestrator.service.js)
- [server/modules/notifications/services/webhook-notifications.service.ts](server/modules/notifications/services/webhook-notifications.service.ts)
- [server/modules/notifications/tests/webhook-notifications.routes.test.ts](server/modules/notifications/tests/webhook-notifications.routes.test.ts)
- [server/modules/notifications/tests/webhook-notifications.service.test.ts](server/modules/notifications/tests/webhook-notifications.service.test.ts)
- [server/modules/providers/index.ts](server/modules/providers/index.ts)
- [server/modules/providers/list/claude/claude-side-question.provider.ts](server/modules/providers/list/claude/claude-side-question.provider.ts)
- [server/modules/providers/list/codex/codex-app-server.client.ts](server/modules/providers/list/codex/codex-app-server.client.ts)
- [server/modules/providers/list/opencode/opencode-runtime.provider.ts](server/modules/providers/list/opencode/opencode-runtime.provider.ts)
- [server/modules/providers/tests/claude-runtime-hold.test.ts](server/modules/providers/tests/claude-runtime-hold.test.ts)
- [server/modules/providers/tests/codex-side-question.test.ts](server/modules/providers/tests/codex-side-question.test.ts)
- [server/modules/providers/tests/fixtures/fake-opencode-serve.ts](server/modules/providers/tests/fixtures/fake-opencode-serve.ts)
- [server/modules/providers/tests/opencode-side-question.test.ts](server/modules/providers/tests/opencode-side-question.test.ts)
- [server/modules/providers/tests/provider-abort-notifications.test.ts](server/modules/providers/tests/provider-abort-notifications.test.ts)
- [server/modules/providers/tests/provider-runtime-side-question.test.ts](server/modules/providers/tests/provider-runtime-side-question.test.ts)
- [server/modules/websocket/services/chat-websocket.service.ts](server/modules/websocket/services/chat-websocket.service.ts)
- [server/modules/websocket/tests/chat-stop-task.test.ts](server/modules/websocket/tests/chat-stop-task.test.ts)
- [server/shared/interfaces.ts](server/shared/interfaces.ts)
- [server/shared/utils.ts](server/shared/utils.ts)
- [src/modules/chat/hooks/useChatRealtimeHandlers.ts](src/modules/chat/hooks/useChatRealtimeHandlers.ts)
- [src/modules/chat/tests/backgroundTasksStrip.test.tsx](src/modules/chat/tests/backgroundTasksStrip.test.tsx)
- [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx](src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx)
- [src/modules/chat/transcript/BackgroundTasksStrip.tsx](src/modules/chat/transcript/BackgroundTasksStrip.tsx)

</details>



The backend architecture implements a Node.js Express server providing HTTP REST APIs, a multi-service WebSocket chat and terminal gateway, robust module patterns (routes, services, db, tests), dependency injection contracts, a notification orchestrator with webhooks, and shared provider interfaces. 

Sources: [server/shared/utils.ts:1-45](), [server/shared/interfaces.ts:1-30]()

## Server Foundation and Module Pattern

The backend is built on an Express application structure organized around self-contained modules (`routes`, `services`, `db`, and `tests`). Core server bootstrap routines initialize environment variables, HTTP servers, and database pools.

### Module Pattern Layout

```mermaid
graph TD
  subgraph "Server Bootstrap"
    EI["server/index.js"] --> EX["Express App"]
    EX --> WS["WebSocket Server /ws"]
  end
  
  subgraph "Module Architecture"
    EX --> RT["Module Routes (*.routes.ts)"]
    RT --> SV["Module Services (*.service.ts)"]
    SV --> DB["Database Repositories (*.db.ts)"]
  end
  
  subgraph "Testing"
    TS["Integration/Unit Tests (*.test.ts)"] --> SV
    TS --> WS
  end
```

Sources: [server/shared/utils.ts:65-94](), [server/shared/interfaces.ts:30-45]()

## Dependency Injection and Gateway Contracts

To keep services decoupled and testable, the backend uses constructor- or option-based dependency injection. For instance, the websocket chat service accepts a `ChatWebSocketDependencies` object containing a `ProviderRuntimeGateway` interface rather than directly importing specific provider runtimes [server/modules/websocket/services/chat-websocket.service.ts:76-98]().

```mermaid
classDiagram
  class ChatWebSocketDependencies {
    +ProviderRuntimeGateway runtime
  }
  class ProviderRuntimeGateway {
    +hasRuntime(provider) boolean
    +run(provider, command, options, writer) Promise
    +abort(provider, sessionId) Promise
    +stopBackgroundTask(provider, sessionId, taskId) Promise
    +steer(provider, sessionId, command, options) Promise
    +hasBackgroundWork(sessionId) boolean
    +resolveToolApproval(requestId, payload) void
    +getPendingApprovalsForSession(sessionId) unknown[]
  }
  ChatWebSocketDependencies --> ProviderRuntimeGateway : injects
```

Sources: [server/modules/websocket/services/chat-websocket.service.ts:76-94]()

## WebSocket Module and Chat Gateway

The WebSocket subsystem attaches directly to the core HTTP server, routing incoming connections by pathname (`/ws`, `/shell`, `/plugin-ws/:name`, `/desktop-notifications`) [docs/architecture/01-websocket-transport.md:11-16](). 

The primary chat websocket handler (`handleChatConnection`) processes inbound frames (`chat.send`, `chat.edit-send`, `chat.steer`, `chat.abort`, `chat.subscribe`, `chat.stop-task`, `side_question`) and enforces security boundaries like `filterAttachmentsToUploadStore` [server/modules/websocket/services/chat-websocket.service.ts:44-66]().

### Chat Frame Flow and Security Boundaries

```mermaid
flowchart TD
  CL["Client Browser Tab"] -->|"WebSocket Frame /ws"| HC["handleChatConnection"]
  HC --> FT{"Frame Type"}
  FT -->|"chat.send"| ST["resolveSendTarget from sessionsDb"]
  ST --> AT["filterAttachmentsToUploadStore"]
  AT --> RT["ProviderRuntimeGateway.run"]
  FT -->|"chat.stop-task"| TS["runtime.stopBackgroundTask"]
  TS -->|"Success/Fail"| SK["Socket Response / Protocol Error"]
```

Sources: [server/modules/websocket/services/chat-websocket.service.ts:44-175](), [docs/architecture/01-websocket-transport.md:62-83]()

## Notification Orchestrator and Webhooks

The backend includes a notification orchestrator (`notification-orchestrator.service.js`) and webhook delivery services that handle web-push subscriptions, desktop notifications, and signed webhook notifications sent to external endpoints.

Sources: [server/modules/notifications/services/notification-orchestrator.service.js:1-50]()

## Shared Interfaces and Contracts

The system relies on strict TypeScript interfaces defined in `server/shared/interfaces.ts` and `src/shared/types.ts`. The central `IProvider` and `IProviderRuntime` contracts govern all AI adapter integrations, exposing facets for execution, models, MCP, authentication, skills, sessions, and synchronization [server/shared/interfaces.ts:30-106]().

### Provider Contract Structure

```mermaid
classDiagram
  class IProvider {
    +LLMProvider id
    +IProviderRuntime runtime
    +IProviderModels models
    +IProviderMcp mcp
    +IProviderAuth auth
    +IProviderSkills skills
    +IProviderSessions sessions
    +IProviderSessionSynchronizer sessionSynchronizer
    +IProviderFork fork
  }
  class IProviderRuntime {
    +run(command, options, writer, context) Promise
    +abort(sessionId) boolean
    +listBackgroundWork() Array
    +stopBackgroundTask(sessionId, taskId) Promise
    +askSideQuestion(request, sink, context) Promise
    +steer(sessionId, command, options) Promise
  }
  IProvider --> IProviderRuntime : owns
```

Sources: [server/shared/interfaces.ts:30-106]()

---

# Page: Data Storage, Sessions Database and Discovery

# Data Storage, Sessions Database and Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/modules/database/migrations.ts](server/modules/database/migrations.ts)
- [server/modules/database/repositories/provider-models.ts](server/modules/database/repositories/provider-models.ts)
- [server/modules/database/repositories/sessions.db.ts](server/modules/database/repositories/sessions.db.ts)
- [server/modules/database/schema.ts](server/modules/database/schema.ts)
- [server/modules/database/tests/projects.db.integration.test.ts](server/modules/database/tests/projects.db.integration.test.ts)
- [server/modules/database/tests/provider-models.db.integration.test.ts](server/modules/database/tests/provider-models.db.integration.test.ts)
- [server/modules/database/tests/sessions.db.integration.test.ts](server/modules/database/tests/sessions.db.integration.test.ts)
- [server/modules/projects/projects.routes.ts](server/modules/projects/projects.routes.ts)
- [server/modules/projects/services/projects-with-sessions-fetch.service.ts](server/modules/projects/services/projects-with-sessions-fetch.service.ts)
- [server/modules/projects/tests/project-session-forks.test.ts](server/modules/projects/tests/project-session-forks.test.ts)
- [server/modules/providers/list/cursor/cursor-sessions.provider.ts](server/modules/providers/list/cursor/cursor-sessions.provider.ts)
- [server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts](server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts)
- [server/modules/providers/list/opencode/opencode-sessions.provider.ts](server/modules/providers/list/opencode/opencode-sessions.provider.ts)
- [server/modules/providers/services/sessions-watcher.service.ts](server/modules/providers/services/sessions-watcher.service.ts)
- [server/modules/providers/tests/opencode-history-pages.test.ts](server/modules/providers/tests/opencode-history-pages.test.ts)
- [server/modules/providers/tests/opencode-sessions.test.ts](server/modules/providers/tests/opencode-sessions.test.ts)
- [server/modules/providers/tests/opencode-subagents.test.ts](server/modules/providers/tests/opencode-subagents.test.ts)
- [server/modules/providers/tests/sessions-watcher.test.ts](server/modules/providers/tests/sessions-watcher.test.ts)
- [server/modules/websocket/services/session-upsert-broadcast.service.ts](server/modules/websocket/services/session-upsert-broadcast.service.ts)
- [server/modules/websocket/tests/session-upsert-broadcast.test.ts](server/modules/websocket/tests/session-upsert-broadcast.test.ts)

</details>



## Purpose and scope

This page describes how the application indexes provider sessions and projects in its SQLite database, how app-created sessions are reconciled with provider-native IDs, and how provider storage changes reach connected clients. The available implementation details cover the sessions repository, project/session listing, OpenCode synchronization and history access, and the sessions watcher. [server/modules/database/repositories/sessions.db.ts:73-100](), [server/modules/projects/services/projects-with-sessions-fetch.service.ts:182-220](), [server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts:59-85](), [server/modules/providers/services/sessions-watcher.service.ts:13-30]()

**Sources:** [server/modules/database/repositories/sessions.db.ts:73-100](), [server/modules/projects/services/projects-with-sessions-fetch.service.ts:182-220](), [server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts:59-85](), [server/modules/providers/services/sessions-watcher.service.ts:13-30]()

## Storage Architecture Overview

The application’s `sessionsDb` repository writes provider session indexes into the application database through `getConnection()`, while `projectsDb` ensures that a project path exists before the session row is written. Provider-owned storage remains separate: the OpenCode session synchronizer reads its provider database in read-only mode, and the OpenCode history provider also opens that database read-only when present. [server/modules/database/repositories/sessions.db.ts:1-3](), [server/modules/database/repositories/sessions.db.ts:93-100](), [server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts:87-98](), [server/modules/providers/list/opencode/opencode-sessions.provider.ts:91-98]()

The watcher declares filesystem roots for Claude, Cursor, and Codex, plus OpenCode’s shared data directory. It treats `.jsonl` files as session artifacts for the first three providers and `opencode.db` as the OpenCode artifact. [server/modules/providers/services/sessions-watcher.service.ts:13-30](), [server/modules/providers/services/sessions-watcher.service.ts:105-114]()

**Storage and indexing boundaries**
```mermaid
flowchart LR
    Claude["~/.claude/projects"] --> Watcher["sessions-watcher.service.ts"]
    Cursor["~/.cursor/projects"] --> Watcher
    Codex["~/.codex/sessions"] --> Watcher
    OpenCode["~/.local/share/opencode/opencode.db"] --> Watcher
    Watcher --> SyncService["sessionSynchronizerService"]
    SyncService --> SessionsDb["sessionsDb"]
    SessionsDb --> AppDb["getConnection() application database"]
    ProjectsDb["projectsDb"] --> AppDb
    OpenCode --> OpenCodeSync["OpenCodeSessionSynchronizer"]
    OpenCodeSync --> SessionsDb
    OpenCode --> OpenCodeHistory["OpenCodeSessionsProvider"]
```
**Sources:** [server/modules/providers/services/sessions-watcher.service.ts:13-30](), [server/modules/providers/services/sessions-watcher.service.ts:105-114](), [server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts:62-98](), [server/modules/providers/list/opencode/opencode-sessions.provider.ts:91-98](), [server/modules/database/repositories/sessions.db.ts:1-3]()

The repository-level session row includes the app-facing `session_id`, provider name, optional provider-native ID, project path, optional transcript path, custom name, model and effort, fork ancestry, archive state, and timestamps. `SESSION_ROW_COLUMNS` enumerates the fields used by repository reads. [server/modules/database/repositories/sessions.db.ts:6-30]()

| Data or artifact | Role described by the implementation | Discovery or access path |
|---|---|---|
| Application `sessions` rows | Indexed session metadata, including app/provider IDs, project association, archive state, and fork metadata. [server/modules/database/repositories/sessions.db.ts:6-21]() | `sessionsDb` uses `getConnection()`. [server/modules/database/repositories/sessions.db.ts:1-3]() |
| Project paths | Project records associated with session paths. [server/modules/database/repositories/sessions.db.ts:98-100]() | `projectsDb.createProjectPath()` is called before a session write. [server/modules/database/repositories/sessions.db.ts:96-100]() |
| Claude, Cursor, Codex artifacts | Provider watcher roots; `.jsonl` files are eligible watcher targets. [server/modules/providers/services/sessions-watcher.service.ts:13-25](), [server/modules/providers/services/sessions-watcher.service.ts:105-114]() | `PROVIDER_WATCH_PATHS` and `isWatcherTargetFile()`. [server/modules/providers/services/sessions-watcher.service.ts:13-30](), [server/modules/providers/services/sessions-watcher.service.ts:108-114]() |
| OpenCode `opencode.db` | Provider-owned SQLite store read by the OpenCode synchronizer and history provider. [server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts:87-98](), [server/modules/providers/list/opencode/opencode-sessions.provider.ts:91-98]() | `getOpenCodeDatabasePath()`. [server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts:92-98](), [server/modules/providers/list/opencode/opencode-sessions.provider.ts:91-98]() |

**Sources:** [server/modules/database/repositories/sessions.db.ts:6-30](), [server/modules/providers/services/sessions-watcher.service.ts:13-30](), [server/modules/providers/services/sessions-watcher.service.ts:105-114](), [server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts:87-98]()

## Project and Session Discovery

Project/session listing is orchestrated by `getProjectsWithSessions()`. Unless `skipSynchronization` is set, it awaits `sessionSynchronizerService.synchronizeSessions()` before reading project paths from `projectsDb`. It then maps each project’s session rows into summaries; the default page size is 20 and the maximum is 200. [server/modules/projects/services/projects-with-sessions-fetch.service.ts:79-80](), [server/modules/projects/services/projects-with-sessions-fetch.service.ts:123-164](), [server/modules/projects/services/projects-with-sessions-fetch.service.ts:182-220]()

The projects router exposes this operation at `GET /` and accepts `skipSynchronization` or the alias `skipSync`, as well as `sessionsLimit` and `sessionsOffset`. The `GET /:projectId/sessions` route parses `limit` and `offset` and delegates to `getProjectSessionsPage()`. [server/modules/projects/projects.routes.ts:61-76](), [server/modules/projects/projects.routes.ts:86-95]()

### Provider synchronization logic

`OpenCodeSessionSynchronizer.synchronize()` performs a provider-wide scan; `synchronizeFile()` handles watcher changes for files named `opencode.db` and requests a one-row synchronization. Its shared `synchronizeRows()` opens the provider database read-only, selects eligible session rows, and passes each row to `upsertSession()`. Missing provider database files produce an empty result, and the database is closed in a `finally` block. [server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts:62-85](), [server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts:87-98](), [server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts:125-167]()

**Discovery path: from provider artifact to code entities**
```mermaid
flowchart TD
    Request["GET /api/projects"] --> Route["projects.routes.ts GET /"]
    Route --> Fetch["getProjectsWithSessions()"]
    Fetch --> SyncService["sessionSynchronizerService.synchronizeSessions()"]
    SyncService --> ProviderSync["OpenCodeSessionSynchronizer.synchronize()"]
    ProviderSync --> ProviderDb["getOpenCodeDatabasePath()"]
    ProviderDb --> SelectRows["synchronizeRows() session query"]
    SelectRows --> Upsert["upsertSession()"]
    Upsert --> SessionsDb["sessionsDb.createSession()"]
    SessionsDb --> ProjectsDb["projectsDb.createProjectPath()"]
    Fetch --> ProjectRead["projectsDb.getProjectPaths()"]
    ProjectRead --> SessionRead["readProjectSessionsPageByPath()"]
    SessionRead --> ApiView["ProjectListItem and SessionSummary"]
```
**Sources:** [server/modules/projects/projects.routes.ts:61-76](), [server/modules/projects/services/projects-with-sessions-fetch.service.ts:182-220](), [server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts:62-98](), [server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts:125-159](), [server/modules/database/repositories/sessions.db.ts:73-100]()

For the OpenCode scan, the query selects non-archived, top-level sessions, applies an optional `since` timestamp, and orders by activity time and ID. It also applies fork-related exclusions and, when the provider schema has an `agent` column, filters side-question agent names. The synchronizer checks for that column with `PRAGMA table_info(session)` to remain compatible with stores that lack it. [server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts:99-143](), [server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts:169-173]()

### App IDs and provider-native IDs

An app-created session is inserted before a provider run. Its app-allocated `session_id` is stable, while `provider_session_id` remains `NULL` until the provider ID is assigned. By contrast, a session discovered directly in provider storage is initially keyed by the provider-native ID. [server/modules/database/repositories/sessions.db.ts:170-185](), [server/modules/database/repositories/sessions.db.ts:73-83]()

When `sessionsDb.createSession()` encounters a matching `(provider_session_id, provider)` pair, it updates that existing row and returns its app-facing ID. This allows an app-created row to be enriched with provider transcript metadata without creating a duplicate. The update preserves a non-null custom name on an app-allocated row; synchronizer names are used for provider-indexed rows. [server/modules/database/repositories/sessions.db.ts:73-83](), [server/modules/database/repositories/sessions.db.ts:102-135]()

**Identity reconciliation: natural concepts and code entities**
```mermaid
flowchart LR
    NewChat["New app chat"] --> CreateApp["sessionsDb.createAppSession()"]
    CreateApp --> AppId["session_id app-facing ID"]
    CreateApp --> EmptyProviderId["provider_session_id NULL"]
    ProviderRun["Provider run reports native ID"] --> Assign["assignProviderSessionId()"]
    Assign --> Mapping["session_id to provider_session_id mapping"]
    DiskTranscript["Provider session discovered on disk"] --> CreateSession["sessionsDb.createSession()"]
    CreateSession --> Lookup["SELECT by provider_session_id and provider"]
    Lookup --> ExistingRow["Existing app row updated in place"]
    Lookup --> NewProviderRow["No match: provider ID keys new row"]
```
**Sources:** [server/modules/database/repositories/sessions.db.ts:73-83](), [server/modules/database/repositories/sessions.db.ts:102-135](), [server/modules/database/repositories/sessions.db.ts:170-185]()

### OpenCode history access

`OpenCodeSessionsProvider` opens the OpenCode database read-only if the file exists. Its implementation defines provider history row shapes for messages and parts and uses helpers such as `createNormalizedMessage`, `normalizeProviderTimestamp`, and `sliceTailPage` when interpreting history. [server/modules/providers/list/opencode/opencode-sessions.provider.ts:37-44](), [server/modules/providers/list/opencode/opencode-sessions.provider.ts:66-81](), [server/modules/providers/list/opencode/opencode-sessions.provider.ts:91-98]()

**Sources:** [server/modules/providers/list/opencode/opencode-sessions.provider.ts:37-44](), [server/modules/providers/list/opencode/opencode-sessions.provider.ts:66-81](), [server/modules/providers/list/opencode/opencode-sessions.provider.ts:91-98]()

## Database Schema and Migrations

The sessions repository uses the application SQLite connection and stores sessions with project-path association, provider identity, optional transcript path and naming/model metadata, fork ancestry, archive state, and timestamps. The available excerpts do not include the contents of `schema.ts` or `migrations.ts`, so this page does not infer the full application schema or enumerate migration steps. [server/modules/database/repositories/sessions.db.ts:1-3](), [server/modules/database/repositories/sessions.db.ts:6-21]()

### Key entity relationships

The repository ensures a project path exists before inserting or updating a session discovered on disk. Session summaries can include fork ancestry, which is loaded through `sessionsDb.getForkAncestors()` when a row has `forked_from_session_id`. [server/modules/database/repositories/sessions.db.ts:96-100](), [server/modules/projects/services/projects-with-sessions-fetch.service.ts:123-132]()

**Code entity space: indexed project and session relationship**
```mermaid
erDiagram
    projects ||--o{ sessions : "project_path association"
    sessions ||--o{ sessions : "forked_from_session_id ancestry"

    projects {
        string project_id
        string project_path
    }

    sessions {
        string session_id
        string provider
        string provider_session_id
        string project_path
        string jsonl_path
        string custom_name
        string model
        string effort
        string forked_from_session_id
        int isArchived
        string created_at
        string updated_at
    }
```
**Sources:** [server/modules/database/repositories/sessions.db.ts:6-21](), [server/modules/database/repositories/sessions.db.ts:96-100](), [server/modules/projects/services/projects-with-sessions-fetch.service.ts:123-132]()

### Repository behavior and timestamp normalization

The repository normalizes SQLite’s UTC timestamp form (`YYYY-MM-DD HH:MM:SS`) to canonical ISO strings when reading session rows. Invalid timestamps are rejected by the normalizer; the row-level helper retains the original value if normalization returns no value. [server/modules/database/repositories/sessions.db.ts:32-66]()

`createSession()` normalizes supplied timestamps and project paths before writing. Its update path reactivates an archived row when the incoming update timestamp is absent or later than the stored activity time; an older transcript timestamp does not meet the later-than condition. The integration tests cover both reactivation and preservation of archive state for an unchanged transcript. [server/modules/database/repositories/sessions.db.ts:84-100](), [server/modules/database/repositories/sessions.db.ts:110-132](), [server/modules/database/tests/sessions.db.integration.test.ts:56-97]()

### Migrations

The database module includes `schema.ts` and `migrations.ts`, but their contents were not included in the available source excerpts. Therefore, migration ordering, specific migration names, and schema evolution details cannot be documented here from the supplied implementation. [server/modules/database/schema.ts:72-97](), [server/modules/database/migrations.ts:49-81]()

**Sources:** [server/modules/database/repositories/sessions.db.ts:32-66](), [server/modules/database/repositories/sessions.db.ts:84-132](), [server/modules/database/tests/sessions.db.integration.test.ts:56-97](), [server/modules/database/schema.ts:72-97](), [server/modules/database/migrations.ts:49-81]()

## Real-time Discovery and Watchers

`sessions-watcher.service.ts` configures watcher roots for Claude, Cursor, Codex, and OpenCode. Its ignored-path matcher excludes directories such as `node_modules`, `.git`, `dist`, `build`, `subagents`, and `tool-results`, as well as `.DS_Store` and `.tmp`/`.swp` files. Paths outside a provider’s root are not treated as ignored descendants. [server/modules/providers/services/sessions-watcher.service.ts:13-30](), [server/modules/providers/services/sessions-watcher.service.ts:32-80]()

Watcher events are limited to `.jsonl` files for providers other than OpenCode, for which only `opencode.db` is a target. Updates are accumulated by provider and event type, and synchronizer-reported provider-native session IDs are collected for the eventual batch. The flush is debounced by 500 ms with a 2-second maximum wait. [server/modules/providers/services/sessions-watcher.service.ts:83-103](), [server/modules/providers/services/sessions-watcher.service.ts:105-114](), [server/modules/providers/services/sessions-watcher.service.ts:123-163]()

During a flush, the watcher calls `broadcastSessionUpsertedBatch()` with the collected IDs. If a refresh is already in flight, it defers another flush until the current one completes. The batch broadcaster builds one event per resolvable, non-archived session and broadcasts the resulting payloads to connected clients. [server/modules/providers/services/sessions-watcher.service.ts:165-197](), [server/modules/websocket/services/session-upsert-broadcast.service.ts:21-38](), [server/modules/websocket/services/session-upsert-broadcast.service.ts:76-93]()

**Watcher-to-client data flow**
```mermaid
sequenceDiagram
    participant Store as "Provider filesystem store"
    participant Watcher as "sessions-watcher.service.ts"
    participant Sync as "sessionSynchronizerService"
    participant Repo as "sessionsDb"
    participant Batch as "broadcastSessionUpsertedBatch()"
    participant Builder as "buildSessionUpsertedEvent()"
    participant Client as "Connected WebSocket client"

    Store->>Watcher: "add/change artifact"
    Watcher->>Watcher: "isWatcherTargetFile() and queuePendingWatcherUpdate()"
    Watcher->>Sync: "provider file-level synchronization"
    Sync->>Repo: "upsert session metadata"
    Watcher->>Batch: "debounced flush of provider session IDs"
    Batch->>Builder: "resolve app row and build session_upserted"
    Builder->>Repo: "getSessionByProviderSessionId() or getSessionById()"
    Batch->>Client: "broadcast session_upserted payloads"
```
**Sources:** [server/modules/providers/services/sessions-watcher.service.ts:105-114](), [server/modules/providers/services/sessions-watcher.service.ts:123-163](), [server/modules/providers/services/sessions-watcher.service.ts:165-197](), [server/modules/websocket/services/session-upsert-broadcast.service.ts:21-38](), [server/modules/websocket/services/session-upsert-broadcast.service.ts:76-93]()

The `session_upserted` event includes the app session ID, provider-native session ID, provider, session summary and owning project metadata when available. It is designed as a per-session delta so clients can update the affected row rather than refetching the entire project list. Archived or unresolved rows do not produce an event. [server/modules/websocket/services/session-upsert-broadcast.service.ts:8-19](), [server/modules/websocket/services/session-upsert-broadcast.service.ts:21-66]()

**Sources:** [server/modules/providers/services/sessions-watcher.service.ts:13-30](), [server/modules/providers/services/sessions-watcher.service.ts:32-80](), [server/modules/providers/services/sessions-watcher.service.ts:83-103](), [server/modules/providers/services/sessions-watcher.service.ts:105-114](), [server/modules/providers/services/sessions-watcher.service.ts:165-197](), [server/modules/websocket/services/session-upsert-broadcast.service.ts:8-19](), [server/modules/websocket/services/session-upsert-broadcast.service.ts:21-66]()

## Project Display Names and Session Drafts

`generateDisplayName()` first attempts to read a project’s `package.json` and use its `name`. If that does not succeed, it falls back to the final path segment for an absolute path, or to the path value itself for a relative path. [server/modules/projects/services/projects-with-sessions-fetch.service.ts:82-111]()

The supplied source excerpts do not include a session-drafts repository or its schema and operations. No draft persistence behavior is specified here. [server/modules/database/repositories/sessions.db.ts:6-30]()

**Sources:** [server/modules/projects/services/projects-with-sessions-fetch.service.ts:82-111](), [server/modules/database/repositories/sessions.db.ts:6-30]()

---

# Page: AI Provider Integration

# AI Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/modules/providers/index.ts](server/modules/providers/index.ts)
- [server/modules/providers/list/claude/claude-side-question.provider.ts](server/modules/providers/list/claude/claude-side-question.provider.ts)
- [server/modules/providers/list/codex/codex-app-server.client.ts](server/modules/providers/list/codex/codex-app-server.client.ts)
- [server/modules/providers/list/opencode/opencode-runtime.provider.ts](server/modules/providers/list/opencode/opencode-runtime.provider.ts)
- [server/modules/providers/provider.routes.ts](server/modules/providers/provider.routes.ts)
- [server/modules/providers/services/claude-cli-liveness.service.ts](server/modules/providers/services/claude-cli-liveness.service.ts)
- [server/modules/providers/services/sessions.service.ts](server/modules/providers/services/sessions.service.ts)
- [server/modules/providers/tests/codex-side-question.test.ts](server/modules/providers/tests/codex-side-question.test.ts)
- [server/modules/providers/tests/fixtures/fake-opencode-serve.ts](server/modules/providers/tests/fixtures/fake-opencode-serve.ts)
- [server/modules/providers/tests/opencode-side-question.test.ts](server/modules/providers/tests/opencode-side-question.test.ts)
- [server/modules/providers/tests/sessions.service.test.ts](server/modules/providers/tests/sessions.service.test.ts)
- [server/shared/utils.ts](server/shared/utils.ts)

</details>



## Purpose and Scope

The provider subsystem under `server/modules/providers` connects provider-specific runtimes and session data to CloudCLI’s shared application services. It exposes services for runtime operations, sessions, models, capabilities, authentication, MCP, skills, side questions, and session synchronization; provider-specific implementations are resolved through `providerRegistry`. [server/modules/providers/index.ts:1-29]()[server/modules/providers/services/sessions.service.ts:141-154]()

This page summarizes how those pieces fit together and where the provider HTTP routes sit. Provider implementation details belong in the child pages: [Claude Provider](#3.1), [Codex, Cursor and OpenCode Providers](#3.2), [Models, Capabilities and Permission Modes](#3.3), and [MCP, Skills and Commands](#3.4). [server/modules/providers/index.ts:1-29]()[server/modules/providers/provider.routes.ts:1-13]()

Sources: [server/modules/providers/index.ts:1-29](), [server/modules/providers/provider.routes.ts:1-13](), [server/modules/providers/services/sessions.service.ts:141-154]()

---

## Provider Subsystem at a Glance

Provider implementations expose capabilities through facets rather than requiring callers to know each provider’s implementation files. The public providers module re-exports services for runtime, models, MCP, skills, capabilities, sessions, and synchronization, while also exposing the side-question service and lifecycle helpers. [server/modules/providers/index.ts:1-29]()

`providerRegistry` is the resolution point used by `sessionsService`: it supplies provider IDs and concrete provider implementations, including runtime operations such as listing background work. This keeps session operations decoupled from provider implementation details. [server/modules/providers/services/sessions.service.ts:141-154]()[server/modules/providers/services/sessions.service.ts:163-186]()

Sources: [server/modules/providers/index.ts:1-29](), [server/modules/providers/services/sessions.service.ts:141-154](), [server/modules/providers/services/sessions.service.ts:163-186]()

### Natural Language to Code Entity Map

This diagram connects common provider tasks to the service and registry entities that implement or route them.

**Diagram: Provider Tasks and Backend Entities**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Ask["Run an agent turn"]
        History["Load conversation history"]
        Catalog["Choose a model"]
        Configure["Configure MCP or skills"]
        AskAside["Ask a side question"]
    end

    subgraph "Code Entity Space"
        Runtime["providerRuntimeService"]
        Registry["providerRegistry"]
        Sessions["sessionsService"]
        Models["providerModelsService"]
        Mcp["providerMcpService"]
        Skills["providerSkillsService"]
        Side["sideQuestionsService"]
        Sync["sessionSynchronizerService"]
    end

    Ask --> Runtime
    Ask --> Registry
    History --> Sessions
    Sessions --> Registry
    Catalog --> Models
    Configure --> Mcp
    Configure --> Skills
    AskAside --> Side
    Registry --> Sync
```

Sources: [server/modules/providers/index.ts:1-29](), [server/modules/providers/services/sessions.service.ts:141-154]()

### Provider Resolution and Session Flow

A session request can use an application-facing session ID while provider operations rely on provider-native IDs. `sessionsService` documents this distinction and resolves provider implementations through `providerRegistry`; its running-session reporting combines chat-run registry state with provider runtime background work. [server/modules/providers/services/sessions.service.ts:77-94]()[server/modules/providers/services/sessions.service.ts:141-154]()[server/modules/providers/services/sessions.service.ts:163-186]()

**Diagram: Session Work and Provider Resolution**

```mermaid
flowchart TD
    Request["Session operation"]
    Service["sessionsService"]
    Registry["providerRegistry"]
    Provider["Provider implementation"]
    Runtime["provider.runtime"]
    Runs["chatRunRegistry"]
    Status["Running-session status"]

    Request --> Service
    Service --> Registry
    Registry --> Provider
    Provider --> Runtime
    Runtime --> Service
    Runs --> Service
    Service --> Status
```

Sources: [server/modules/providers/services/sessions.service.ts:77-94](), [server/modules/providers/services/sessions.service.ts:141-154](), [server/modules/providers/services/sessions.service.ts:163-186]()

---

## Facets and Shared Services

The subsystem separates concerns into services that can be used across provider implementations. The exported services cover runtime operations, provider models and capabilities, authentication, MCP configuration, skills, sessions, side questions, and session synchronization. The provider routes import several of these services directly to serve HTTP requests. [server/modules/providers/index.ts:1-29]()[server/modules/providers/provider.routes.ts:3-13]()

| Concern | Code entity | Role |
|---|---|---|
| Runtime | `providerRuntimeService` | Shared entry point for provider runtime operations. [server/modules/providers/index.ts:4-6]() |
| Sessions | `sessionsService` | Resolves provider IDs and backs provider session operations. [server/modules/providers/index.ts:10-12]()[server/modules/providers/services/sessions.service.ts:141-154]() |
| Models | `providerModelsService` | Exposes provider model operations. [server/modules/providers/index.ts:7-8]() |
| Authentication | `providerAuthService` | Imported by the provider routes for provider authentication operations. [server/modules/providers/provider.routes.ts:3-5]() |
| Capabilities | `providerCapabilitiesService` | Exposes provider capability operations. [server/modules/providers/index.ts:3-6]() |
| MCP | `providerMcpService` | Exposes provider MCP operations. [server/modules/providers/index.ts:2-4]() |
| Skills | `providerSkillsService` | Exposes provider skills operations. [server/modules/providers/index.ts:1-3]() |
| Side questions | `sideQuestionsService` | Shared service used by WebSocket handling and provider routes. [server/modules/providers/index.ts:21-29]() |
| Synchronization | `sessionSynchronizerService` | Exposes provider session synchronization. [server/modules/providers/index.ts:1-2]() |

The separation is visible in session status handling: `sessionsService` starts with `chatRunRegistry` entries, then checks each registered provider’s `runtime.listBackgroundWork()` for work that continues after a turn. This lets session status represent both active runs and outstanding provider background tasks. [server/modules/providers/services/sessions.service.ts:163-186]()

Sources: [server/modules/providers/index.ts:1-29](), [server/modules/providers/provider.routes.ts:3-13](), [server/modules/providers/services/sessions.service.ts:163-186]()

---

## Dispatcher and HTTP Routes

`provider.routes.ts` defines an Express router and imports the services used by its provider endpoints, including authentication, capabilities, CLI operations, MCP, models, token usage, skills, side questions, and sessions. It also validates provider and session path parameters and parses MCP scope and transport values before they are used. [server/modules/providers/provider.routes.ts:1-13]()[server/modules/providers/provider.routes.ts:26-69]()[server/modules/providers/provider.routes.ts:133-170]()

The module’s dispatcher role is separate from its HTTP routes: `providerRegistry` resolves provider implementations for services such as `sessionsService`, while `provider.routes.ts` presents selected provider capabilities over HTTP. This parent page treats those as the two main entry paths into the subsystem. [server/modules/providers/services/sessions.service.ts:141-154]()[server/modules/providers/provider.routes.ts:1-13]()

Sources: [server/modules/providers/provider.routes.ts:1-13](), [server/modules/providers/provider.routes.ts:26-69](), [server/modules/providers/provider.routes.ts:133-170](), [server/modules/providers/services/sessions.service.ts:141-154]()

---

## Provider Implementations and Child Pages

Provider-specific runtimes and session formats differ, but the shared provider services provide a consistent place for callers to request operations and retrieve session data. For example, the OpenCode runtime uses the OpenCode SDK and manages a server for each turn, while the Codex app-server client provides JSON-RPC operations that the Codex SDK does not expose. [server/modules/providers/list/opencode/opencode-runtime.provider.ts:5-26]()[server/modules/providers/list/codex/codex-app-server.client.ts:13-27]()

The child pages cover these differences in detail:

| Child page | Focus |
|---|---|
| [Claude Provider](#3.1) | Claude runtime, session history, authentication, skills, models, and synchronization. |
| [Codex, Cursor and OpenCode Providers](#3.2) | Provider-specific runtime and session integrations. |
| [Models, Capabilities and Permission Modes](#3.3) | Model catalogs, capabilities, reasoning effort, and permission or thinking modes. |
| [MCP, Skills and Commands](#3.4) | Provider MCP and skills integrations, plus command-related behavior. |

The OpenCode runtime also handles provider-originated permission and question requests during turns; Codex app-server messages can include requests for input or MCP elicitation. These are examples of why provider-specific behavior is documented in the child pages rather than expanded here. [server/modules/providers/list/opencode/opencode-runtime.provider.ts:13-19]()[server/modules/providers/list/codex/codex-app-server.client.ts:142-157]()

Sources: [server/modules/providers/list/opencode/opencode-runtime.provider.ts:5-26](), [server/modules/providers/list/opencode/opencode-runtime.provider.ts:13-19](), [server/modules/providers/list/codex/codex-app-server.client.ts:13-27](), [server/modules/providers/list/codex/codex-app-server.client.ts:142-157]()

---

# Page: Claude Provider

# Claude Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/api-docs.html](public/api-docs.html)
- [server/modules/agent/agent.routes.ts](server/modules/agent/agent.routes.ts)
- [server/modules/agent/tests/agent.routes.test.ts](server/modules/agent/tests/agent.routes.test.ts)
- [server/modules/git/git.routes.ts](server/modules/git/git.routes.ts)
- [server/modules/providers/list/claude/claude-auth.provider.ts](server/modules/providers/list/claude/claude-auth.provider.ts)
- [server/modules/providers/list/claude/claude-models.provider.ts](server/modules/providers/list/claude/claude-models.provider.ts)
- [server/modules/providers/list/claude/claude-runtime.provider.ts](server/modules/providers/list/claude/claude-runtime.provider.ts)
- [server/modules/providers/list/claude/claude-session-synchronizer.provider.ts](server/modules/providers/list/claude/claude-session-synchronizer.provider.ts)
- [server/modules/providers/list/claude/claude-sessions.provider.ts](server/modules/providers/list/claude/claude-sessions.provider.ts)
- [server/modules/providers/list/cursor/cursor-runtime.provider.js](server/modules/providers/list/cursor/cursor-runtime.provider.js)
- [server/modules/providers/services/session-conversations-search.service.ts](server/modules/providers/services/session-conversations-search.service.ts)
- [server/modules/providers/tests/claude-api-request-log.test.ts](server/modules/providers/tests/claude-api-request-log.test.ts)
- [server/modules/providers/tests/claude-auth.test.ts](server/modules/providers/tests/claude-auth.test.ts)
- [server/modules/providers/tests/claude-elicitation.test.ts](server/modules/providers/tests/claude-elicitation.test.ts)
- [server/modules/providers/tests/claude-models.test.ts](server/modules/providers/tests/claude-models.test.ts)
- [server/modules/providers/tests/claude-pasted-content.test.ts](server/modules/providers/tests/claude-pasted-content.test.ts)
- [server/modules/providers/tests/claude-sdk-env.test.ts](server/modules/providers/tests/claude-sdk-env.test.ts)
- [server/modules/providers/tests/claude-sessions.test.ts](server/modules/providers/tests/claude-sessions.test.ts)
- [server/modules/websocket/services/shell-websocket.service.ts](server/modules/websocket/services/shell-websocket.service.ts)
- [server/shared/tests/strip-ansi-sequences.test.ts](server/shared/tests/strip-ansi-sequences.test.ts)
- [src/modules/chat/composer/PermissionRequestsBanner.tsx](src/modules/chat/composer/PermissionRequestsBanner.tsx)
- [src/modules/chat/tests/mcpElicitationPanel.test.tsx](src/modules/chat/tests/mcpElicitationPanel.test.tsx)
- [src/modules/chat/tools/InteractiveRenderers/McpElicitationPanel.tsx](src/modules/chat/tools/InteractiveRenderers/McpElicitationPanel.tsx)
- [src/modules/provider-auth/hooks/useProviderAuthStatus.ts](src/modules/provider-auth/hooks/useProviderAuthStatus.ts)
- [src/modules/provider-auth/tests/useProviderAuthStatusSubscriptionOverride.test.ts](src/modules/provider-auth/tests/useProviderAuthStatusSubscriptionOverride.test.ts)
- [src/modules/settings/tabs/agents-settings/sections/content/AccountContent.tsx](src/modules/settings/tabs/agents-settings/sections/content/AccountContent.tsx)
- [src/modules/settings/tests/accountContentSubscriptionOverride.test.tsx](src/modules/settings/tests/accountContentSubscriptionOverride.test.tsx)

</details>



## Purpose and Scope

The Claude Provider module implements direct SDK-based and file-based integration with Claude Code using the `@anthropic-ai/claude-agent-sdk`, managing conversational turns, session lifecycle, JSONL transcripts, background work, authentication priority, models, and MCP elicitation. It is located under `server/modules/providers/list/claude/`.

Sources: `[server/modules/providers/list/claude/claude-runtime.provider.ts:1-13]()`, `[server/modules/providers/list/claude/claude-sessions.provider.ts:1-40]()`

---

## Runtime & SDK Integration

The runtime module (`server/modules/providers/list/claude/claude-runtime.provider.ts`) manages active agent queries, process lifecycles, and tool executions.

### SDK Query Execution and Session Maps
The runtime initializes sessions via the `query` function exported by `@anthropic-ai/claude-agent-sdk` (`[server/modules/providers/list/claude/claude-runtime.provider.ts:20-22]()`). Active sessions are tracked in memory using the `activeSessions` map, while interrupted queries are tracked via `supersededInstances` and cancelled sessions via `abortedSessionIds` (`[server/modules/providers/list/claude/claude-runtime.provider.ts:124-137]()`).

### Steering
Running turns accept incoming messages via `SteerInput` (`[server/modules/providers/list/claude/claude-runtime.provider.ts:88-93]()`). A `SteerRequest` (`[server/modules/providers/list/claude/claude-runtime.provider.ts:95-101]()`) includes commands, image/file attachments, and a message identifier (`messageId`), delivering messages directly into a running turn or falling back to a subsequent turn if the current execution has concluded.

### Background Work Tracking
Background agents and tasks are governed by `backgroundWork`, created via `createBackgroundWorkTracker` (`[server/modules/providers/list/claude/claude-runtime.provider.ts:125-128]()`). The environment variable `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` and `BG_WAIT_CEILING_MS` enforce a backstop on how long stdin remains open for background processing (`[server/modules/providers/list/claude/claude-runtime.provider.ts:141-158]()`).

### Token and Context Budget
Token budgets are tracked using `TokenBudget` (`[server/modules/providers/list/claude/claude-runtime.provider.ts:113-122]()`), recording `used`, `total`, `inputTokens`, `outputTokens`, and caching statistics. Context windows are retrieved and stored via `getReportedClaudeContextWindow` and `rememberClaudeContextWindow` (`[server/modules/providers/list/claude/claude-runtime.provider.ts:43-45]()`).

### MCP Elicitation
Model Context Protocol (MCP) servers can request interactive user input during tool execution through `onElicitation` callbacks. Requests are tracked in `pendingToolApprovals` using `ToolApprovalResolver` (`[server/modules/providers/list/claude/claude-runtime.provider.ts:107-109]()`) and resolved via `resolveToolApproval` (`[server/modules/providers/tests/claude-elicitation.test.ts:11-15]()`).

```mermaid
graph TD
    A["ClientChatRequest"] --> B["queryClaudeSDK"]
    B --> C["ActiveSessionMap"]
    C --> D["claudeAgentSDKQuery"]
    D --> E["ToolApprovalResolver"]
    E --> F["McpElicitationPanel"]

    subgraph "Code Entity Space"
    B:::cls
    C:::cls
    D:::cls
    E:::cls
    end

    classDef cls stroke:#333,stroke-width:2px;
```
*Diagram 1: Natural Language Space to Code Entity Space for Claude Runtime & SDK Query Flow.*

Sources: `[server/modules/providers/list/claude/claude-runtime.provider.ts:20-158]()`, `[server/modules/providers/tests/claude-elicitation.test.ts:11-15]()`

---

## Transcript Parsing & Sessions

JSONL transcript files generated by Claude Code are parsed by `ClaudeSessionsProvider` (`server/modules/providers/list/claude/claude-sessions.provider.ts`).

### JSONL Parsing and Subagents
The `readClaudeSubagentTranscript` function reads subagent transcripts line-by-line using Node's `readline` and `fs.createReadStream` (`[server/modules/providers/list/claude/claude-sessions.provider.ts:107-117]()`). It flattens assistant text, thinking blocks, and tool uses into a unified `SubagentActivity` timeline (`[server/modules/providers/list/claude/claude-sessions.provider.ts:134-185]()`). Sidecar metadata files (`.meta.json`) are read to extract agent types and descriptions (`[server/modules/providers/list/claude/claude-sessions.provider.ts:199-204]()`).

```mermaid
graph TD
    A["TranscriptFileJSONL"] --> B["ClaudeSessionsProvider"]
    B --> C["readClaudeSubagentTranscript"]
    C --> D["SubagentActivityTimeline"]
    C --> E["SidecarMetaJson"]

    subgraph "Code Entity Space"
    B:::cls
    C:::cls
    D:::cls
    end

    classDef cls stroke:#333,stroke-width:2px;
```
*Diagram 2: Natural Language Space to Code Entity Space for Transcript Parsing and Subagent Architecture.*

Sources: `[server/modules/providers/list/claude/claude-sessions.provider.ts:1-204]()`, `[server/modules/providers/tests/claude-sessions.test.ts:75-184]()`

---

## Session Synchronizer

Session synchronization is managed by `ClaudeSessionSynchronizer` (`server/modules/providers/list/claude/claude-session-synchronizer.provider.ts`). It monitors local filesystem stores for Claude CLI session artifacts and synchronizes them into the application database (`sessionsDb`), bridging filesystem transcript discovery with unified session tracking.

Sources: `[server/modules/providers/tests/claude-sessions.test.ts:9-10]()`

---

## Authentication & Credentials

Authentication status and credential resolution are handled by `ClaudeProviderAuth` (`server/modules/providers/list/claude/claude-auth.provider.ts`).

### CLI Version and Installation Probe
The `checkInstalled()` method resolves the executable path via `resolveClaudeCodeExecutablePath` (`[server/modules/providers/list/claude/claude-auth.provider.ts:36-44]()`) and probes the installed CLI version.

### Credential Priority Order
`ClaudeProviderAuth` inspects credentials in the same priority sequence as Claude Code (`[server/modules/providers/list/claude/claude-auth.provider.ts:118-122]()`):
1. Process environment variables (`ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_API_KEY`) (`[server/modules/providers/list/claude/claude-auth.provider.ts:97-104]()`).
2. Environment blocks inside `~/.claude/settings.json` (`[server/modules/providers/list/claude/claude-auth.provider.ts:81-90]()`, `[server/modules/providers/list/claude/claude-auth.provider.ts:105-111]()`).
3. OAuth tokens (`CLAUDE_CODE_OAUTH_TOKEN`) (`[server/modules/providers/list/claude/claude-auth.provider.ts:143-149]()`).
4. OAuth session credentials file at `~/.claude/.credentials.json` via `readCredentialsFile()` (`[server/modules/providers/list/claude/claude-auth.provider.ts:155-175]()`).

Sources: `[server/modules/providers/list/claude/claude-auth.provider.ts:1-175]()`

---

## Models & Capabilities

Models and capabilities for Claude are defined in `server/modules/providers/list/claude/claude-models.provider.ts`.

### Predefined Models and Effort Levels
The `CLAUDE_PREDEFINED_MODELS` catalog specifies available options such as `default`, `best`, `fable`, `sonnet`, `opus`, and `haiku`, complete with reasoning effort ranges (`low`, `medium`, `high`, `xhigh`, `max`) (`[server/modules/providers/list/claude/claude-models.provider.ts:29-177]()`). 

### Ultracode Effort
The `CLAUDE_ULTRACODE_EFFORT` constant (`'ultracode'`) runs turns at `xhigh` effort with standing dynamic-workflow orchestration (`[server/modules/providers/list/claude/claude-models.provider.ts:16-27]()`).

### Model Extraction
The helper `extractClaudeEventModel` inspects initialization events, message content, and metadata to resolve the active model dynamically (`[server/modules/providers/list/claude/claude-models.provider.ts:200-218]()`).

Sources: `[server/modules/providers/list/claude/claude-models.provider.ts:1-225]()`

---

# Page: Codex, Cursor and OpenCode Providers

# Codex, Cursor and OpenCode Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.oxlintrc.json](.oxlintrc.json)
- [server/modules/database/repositories/sessions.db.ts](server/modules/database/repositories/sessions.db.ts)
- [server/modules/database/tests/projects.db.integration.test.ts](server/modules/database/tests/projects.db.integration.test.ts)
- [server/modules/database/tests/sessions.db.integration.test.ts](server/modules/database/tests/sessions.db.integration.test.ts)
- [server/modules/providers/list/codex/codex-auth.provider.ts](server/modules/providers/list/codex/codex-auth.provider.ts)
- [server/modules/providers/list/codex/codex-runtime.provider.ts](server/modules/providers/list/codex/codex-runtime.provider.ts)
- [server/modules/providers/list/codex/codex-session-synchronizer.provider.ts](server/modules/providers/list/codex/codex-session-synchronizer.provider.ts)
- [server/modules/providers/list/codex/codex-sessions.provider.ts](server/modules/providers/list/codex/codex-sessions.provider.ts)
- [server/modules/providers/list/cursor/cursor-auth.provider.ts](server/modules/providers/list/cursor/cursor-auth.provider.ts)
- [server/modules/providers/list/opencode/opencode-auth.provider.ts](server/modules/providers/list/opencode/opencode-auth.provider.ts)
- [server/modules/providers/list/opencode/opencode-models.provider.ts](server/modules/providers/list/opencode/opencode-models.provider.ts)
- [server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts](server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts)
- [server/modules/providers/list/opencode/opencode-sessions.provider.ts](server/modules/providers/list/opencode/opencode-sessions.provider.ts)
- [server/modules/providers/services/provider-cli.service.ts](server/modules/providers/services/provider-cli.service.ts)
- [server/modules/providers/tests/codex-fork-history.test.ts](server/modules/providers/tests/codex-fork-history.test.ts)
- [server/modules/providers/tests/codex-runtime.test.ts](server/modules/providers/tests/codex-runtime.test.ts)
- [server/modules/providers/tests/codex-sessions.test.ts](server/modules/providers/tests/codex-sessions.test.ts)
- [server/modules/providers/tests/cursor-auth.test.ts](server/modules/providers/tests/cursor-auth.test.ts)
- [server/modules/providers/tests/opencode-history-pages.test.ts](server/modules/providers/tests/opencode-history-pages.test.ts)
- [server/modules/providers/tests/opencode-models.test.ts](server/modules/providers/tests/opencode-models.test.ts)
- [server/modules/providers/tests/opencode-sessions.test.ts](server/modules/providers/tests/opencode-sessions.test.ts)
- [server/modules/providers/tests/opencode-subagents.test.ts](server/modules/providers/tests/opencode-subagents.test.ts)
- [server/modules/providers/tests/provider-cli.service.test.ts](server/modules/providers/tests/provider-cli.service.test.ts)
- [server/shared/index.ts](server/shared/index.ts)

</details>



This page documents the technical implementation of the Codex, Cursor, and OpenCode provider modules located under `server/modules/providers/list/`. These providers supply session runtimes, history synchronization, model catalogs, and authentication adapters that integrate third-party AI coding agents into CloudCLI's unified gateway architecture.

---

## 1. Codex App-Server Client and Runtime

The Codex provider integrates with OpenAI's Codex SDK (`@openai/codex-sdk`) and background app-server protocols to execute non-interactive chat sessions [server/modules/providers/list/codex/codex-runtime.provider.ts:14-16](). 

### Core Components & Data Flow
- **`codexRuntime`**: Implements the standard runtime facet, managing active thread instances via an `activeCodexSessions` map keyed by session identifier [server/modules/providers/list/codex/codex-runtime.provider.ts:32-40]().
- **Event Transformation**: `transformCodexEvent(event)` maps SDK-level events (`item.started`, `item.updated`, `item.completed`, `turn.completed`) into CloudCLI's WebSocket wire protocol format [server/modules/providers/list/codex/codex-runtime.provider.ts:85-228]().
- **Token Budget Extraction**: `extractCodexTokenBudget(event)` reads token consumption metrics (`input_tokens`, `output_tokens`, `model_context_window`) from streaming metadata [server/modules/providers/list/codex/codex-runtime.provider.ts:57-78]().
- **Permission Mapping**: Permission modes (such as `bypassPermissions` or `acceptEdits`) are translated into underlying Codex SDK options (`sandboxMode` set to `danger-full-access` or `workspace-write`, and `approvalPolicy` set to `never` or `on-request`) [server/modules/providers/list/codex/codex-runtime.test.ts:11-54]().

```mermaid
graph TD
    subcode["Natural Language / Client Request"]
    subcode -->|Run Streamed Prompt| rt["codexRuntime.run() [server/modules/providers/list/codex/codex-runtime.provider.ts:10-12]()"]
    rt -->|Start/Resume Thread| sdk["Codex SDK Thread [@openai/codex-sdk]()"]
    sdk -->|Stream Events| tr["transformCodexEvent() [server/modules/providers/list/codex/codex-runtime.provider.ts:85-228]()"]
    tr -->|Formatted JSON Payload| wr["ProviderRuntimeWriter WebSocket Sink"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Codex Runtime Data Flow bridging client requests to the Codex SDK.*

Sources: `server/modules/providers/list/codex/codex-runtime.provider.ts:1-230`, `server/modules/providers/list/codex/codex-runtime.test.ts:1-95`

---

## 2. Codex Sessions and Fork History

Codex persists chat sessions as JSONL rollout transcripts in the user's home directory (`~/.codex/sessions/`) [server/modules/providers/list/codex/codex-sessions.provider.ts:32-36](). Because individual log entries lack explicit identity, the provider manages a turn tracking mechanism.

### Key Functions and Mechanisms
- **`createCodexTurnTracker()`**: Tracks conversational turns by observing streaming boundaries (`task_started`, `turn_context`, `task_complete`) [server/modules/providers/list/codex/codex-sessions.provider.ts:89-129]().
- **Rollback Handling**: Recognizes `thread_rolled_back` event payloads to retire specific turns in place, preventing stale or abandoned fork targets from being offered to the user [server/modules/providers/list/codex/codex-sessions.provider.ts:99-106]().
- **`readCodexLiveTurnIds()`**: Scans rollout lines to extract active, non-rolled-back turn identifiers required for message editing and branching operations [server/modules/providers/list/codex/codex-sessions.provider.ts:138-157]().
- **History Source Resolution**: `findCodexHistorySource()` resolves reference-backed history across archived and active directories [server/modules/providers/list/codex/codex-sessions.provider.ts:160-185]().

```mermaid
graph TD
    jsonl["Codex Rollout JSONL File"] -->|Read Lines| tracker["createCodexTurnTracker() [server/modules/providers/list/codex/codex-sessions.provider.ts:89-129]()"]
    tracker -->|Observe event_msg| turns["Active Turn IDs & Rolled Back Set"]
    turns -->|Filter Live Turns| history["FetchHistoryResult [server/modules/providers/list/codex/codex-sessions.provider.ts:47-54]()"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Codex Session Transcript Parsing and Turn Tracking.*

Sources: `server/modules/providers/list/codex/codex-sessions.provider.ts:89-185`

---

## 3. Cursor CLI Runtime and Authentication

The Cursor provider manages CLI authentication and status probes via `CursorProviderAuth` [server/modules/providers/list/cursor/cursor-auth.provider.ts:20-21]().

### Implementation Details
- **`checkInstalled()`**: Utilizes `probeCliVersion('cursor-agent')` to verify host availability [server/modules/providers/list/cursor/cursor-auth.provider.ts:24-26]().
- **`getStatus()`**: Spawns `cursor-agent status` to inspect authentication credentials and account state [server/modules/providers/list/cursor/cursor-auth.provider.ts:31-57]().
- **Process Management & Timeouts**: Enforces a strict `STATUS_TIMEOUT_MS` (20 seconds) guard with explicit process termination to prevent hanging when upstream API checks stall [server/modules/providers/list/cursor/cursor-auth.provider.ts:18-78]().
- **Email Parsing**: Parses standard stdout regex patterns (`Logged in as <email>`) to verify active login state [server/modules/providers/list/cursor/cursor-auth.provider.ts:113-117]().

Sources: `server/modules/providers/list/cursor/cursor-auth.provider.ts:20-149`

---

## 4. OpenCode Server Runtime, Paged Session History, and Subagents

OpenCode utilizes a local SQLite database (`opencode.db`) stored under user data directories to persist projects, sessions, messages, and execution parts [server/modules/providers/list/opencode/opencode-sessions.test.ts:44-121]().

### Core Components
- **`OpenCodeSessionSynchronizer`**: Implements `IProviderSessionSynchronizer` to index active sessions from `opencode.db`, handling delta synchronizations and filtering out internal side-question subagent forks [server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts:62-167]().
- **`OpenCodeProviderModels`**: Exposes curated model options categorized by backend routing (`opencode/`, `opencode-go/`, `anthropic/`, `openai/`) along with reasoning effort variants [server/modules/providers/list/opencode/opencode-models.provider.ts:31-119]().
- **Subagent Activity Limiting**: Constrains transmitted subagent timelines using `MAX_TRANSMITTED_SUBAGENT_ACTIVITIES` (capped at 200 items) to manage payload weight over WebSocket connections [server/modules/providers/opencode-sessions.provider.ts:31-36]().
- **Tool Mapping**: Rewrites OpenCode's `question` tool calls into unified `AskUserQuestion` card data structures (`multiSelect` flags and answer payload folding) [server/modules/providers/opencode-sessions.provider.ts:167-206]().

```mermaid
graph TD
    db["opencode.db (SQLite)"] -->|Synchronize Query| sync["OpenCodeSessionSynchronizer [server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts:62-167]()"]
    sync -->|Upsert Valid Sessions| sdb["sessionsDb (CloudCLI SQLite) [server/modules/database/repositories/sessions.db.ts:73-168]()"]
    db -->|Fetch History & Parts| sess["OpenCodeSessionsProvider [server/modules/providers/list/opencode/opencode-sessions.provider.ts:7-15]()"]
    sess -->|Normalize Messages & Subagents| client["WebSocket Chat Gateway"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: OpenCode SQLite Session Indexing and History Normalization.*

Sources: `server/modules/providers/list/opencode/opencode-models.provider.ts:31-119`, `server/modules/providers/list/opencode/opencode-session-synchronizer.provider.ts:62-167`, `server/modules/providers/list/opencode/opencode-sessions.provider.ts:31-206`

---

# Page: Models, Capabilities and Permission Modes

# Models, Capabilities and Permission Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/modules/providers/list/codex/codex-models.provider.ts](server/modules/providers/list/codex/codex-models.provider.ts)
- [server/modules/providers/services/provider-models.service.ts](server/modules/providers/services/provider-models.service.ts)
- [server/modules/providers/tests/codex-models.test.ts](server/modules/providers/tests/codex-models.test.ts)
- [server/modules/providers/tests/provider-models.service.test.ts](server/modules/providers/tests/provider-models.service.test.ts)
- [server/modules/providers/tests/provider.routes.test.ts](server/modules/providers/tests/provider.routes.test.ts)
- [src/modules/chat/composer/ComposerPermissionMenu.tsx](src/modules/chat/composer/ComposerPermissionMenu.tsx)
- [src/modules/chat/hooks/useChatProviderState.ts](src/modules/chat/hooks/useChatProviderState.ts)
- [src/modules/chat/hooks/usePermissionNameFit.ts](src/modules/chat/hooks/usePermissionNameFit.ts)
- [src/modules/chat/modals/ModelLibraryPanel.tsx](src/modules/chat/modals/ModelLibraryPanel.tsx)
- [src/modules/chat/tests/codexDefaultModel.test.ts](src/modules/chat/tests/codexDefaultModel.test.ts)
- [src/modules/chat/tests/composerPermissionMenu.test.tsx](src/modules/chat/tests/composerPermissionMenu.test.tsx)
- [src/modules/chat/tests/customModelEffort.test.tsx](src/modules/chat/tests/customModelEffort.test.tsx)

</details>



### Purpose and Scope
This section details the subsystem responsible for AI provider model catalogs, custom model ingestion, reasoning/thinking effort configuration, provider capability discovery, and UI permission modes. The implementation bridges backend provider adapters and SQLite persistence with frontend chat composer controls.

---

### 1. Provider Model Catalogs and Adapters
Each supported LLM provider implements the `IProviderModels` interface, exposing static curated defaults alongside runtime discovery. For instance, the Codex provider defines `CODEX_PREDEFINED_MODELS` containing immutable slugs matching the bundled OpenAI Codex CLI catalog (`codex debug models --bundled`), paired with `CodexProviderModels` to read active settings from disk `[server/modules/providers/list/codex/codex-models.provider.ts:18-189]()`.

```typescript
export interface IProviderModels {
  getSupportedModels(): Promise<ProviderModelsDefinition>;
  getCurrentActiveModel(sessionId?: string): Promise<ProviderCurrentActiveModel>;
}
```

Tests validate that every predefined Codex slug is recognized by the underlying CLI and that the bundled CLI version satisfies minimum requirements (`[server/modules/providers/tests/codex-models.test.ts:77-118]`).

Sources:
- `server/modules/providers/list/codex/codex-models.provider.ts`
- `server/modules/providers/tests/codex-models.test.ts`

---

### 2. Custom Models and `provider-models.service.ts`
The application-wide `provider-models.service.ts` coordinates database-backed custom models with source-controlled catalog defaults. 

Key functions:
- `createProviderModelsService()`: Instantiates the service receiving `catalog`, `sessions`, and `settings` stores `[server/modules/providers/services/provider-models.service.ts:1-42]()`.
- `mergeProviderModels()`: Combines built-in options with SQLite custom model rows. If `CUSTOM_MODELS_ONLY` is enabled via `app_config` (keyed by `customModelsOnlyConfigKey`), built-in models are filtered out, restricting the catalog entirely to user-supplied custom endpoints or gateways `[server/modules/providers/services/provider-models.service.ts:45-127]()`.
- `assertEffortLevelsSupported()`: Validates that custom model effort declarations align with capabilities permitted by the specific provider runtime `[server/modules/providers/services/provider-models.service.ts:135-162]()`.

```mermaid
graph TD
    subgraph "Storage Layer"
        DB["providerModelsDb"]
        Config["appConfigDb"]
    end

    subgraph "Service Layer"
        Service["createProviderModelsService"]
        Merge["mergeProviderModels"]
        Assert["assertEffortLevelsSupported"]
    end

    subgraph "Runtime / UI"
        API["Provider Routes"]
        Panel["ModelLibraryPanel.tsx"]
    end

    DB -->|Custom Records| Service
    Config -->|customModelsOnly| Service
    Service --> Merge
    Merge --> API
    API --> Panel
    Panel -->|Custom Model Input| Assert
    Assert -->|Validation OK| DB
```

Sources:
- `server/modules/providers/services/provider-models.service.ts`
- `server/modules/providers/tests/provider-models.service.test.ts`

---

### 3. Reasoning Effort Configuration
Reasoning effort (e.g., `low`, `medium`, `high`, `xhigh`, `max`, `ultra`, `ultracode`) is managed across both backend sessions and frontend pickers. 

- **Persistence**: Active session effort levels are stored in the database and exposed via endpoints such as `POST /api/providers/:provider/sessions/:sessionId/active-effort` `[server/modules/providers/tests/provider.routes.test.ts:145-176]()`.
- **Client State**: The `useChatProviderState` hook tracks per-provider effort selections alongside local storage persistence (`${provider}-effort`) `[src/modules/chat/hooks/useChatProviderState.ts:149-154]()`.
- **Model Library Integration**: `ModelLibraryPanel.tsx` allows users to toggle supported reasoning tiers when configuring custom models, ensuring the composer dynamically exposes the Reasoning dropdown based on `EFFORT_LEVELS` provided in the catalog definition `[src/modules/chat/modals/ModelLibraryPanel.tsx:58-97]()`.

Sources:
- `src/modules/chat/hooks/useChatProviderState.ts`
- `src/modules/chat/modals/ModelLibraryPanel.tsx`
- `server/modules/providers/tests/provider.routes.test.ts`

---

### 4. Provider Capability Matrix and Permission Modes
The UI relies on a backend capability matrix (`providerCapabilitiesService`) to determine which permission modes and features are available per provider. 

#### Permission Modes
Supported permission modes include:
- `default`: Standard confirmation prompts for tool executions.
- `auto`: Automated execution within safe parameters.
- `acceptEdits`: Automatically accepts file write operations.
- `bypassPermissions`: Skips safety prompts entirely.
- `plan`: Read-only operation mode focusing on generation without side effects.

These modes are rendered by `ComposerPermissionMenu.tsx`, using visual styling definitions mapped in `MODE_APPEARANCE` `[src/modules/chat/composer/ComposerPermissionMenu.tsx:35-69]()`.

#### Responsive Layout (`usePermissionNameFit`)
To prevent permission buttons from overflowing narrow viewports (such as when side panels or code editors are docked), `usePermissionNameFit.ts` measures prompt input footer dimensions using `ResizeObserver`. It dynamically hides the text label (falling back to an icon-only `32px` trigger) unless sufficient horizontal room (`fitsPermissionName`) is available or `plan` mode is active `[src/modules/chat/hooks/usePermissionNameFit.ts:43-146]()`.

```mermaid
graph TD
    Footer["PromptInputFooter"] --> Measure["usePermissionNameFit"]
    Measure --> CheckRoom["fitsPermissionName"]
    CheckRoom -->|Enough Room| ShowText["Render Mode Label & Icon"]
    CheckRoom -->|Restricted Width| IconOnly["Render Icon-Only Button (32px)"]
    PlanCheck["permissionMode === 'plan'"] -->|Always True| ForceShow["Preserve Name If Possible"]
```

Sources:
- `src/modules/chat/composer/ComposerPermissionMenu.tsx`
- `src/modules/chat/hooks/usePermissionNameFit.ts`
- `src/modules/chat/hooks/useChatProviderState.ts`

---

### 5. Unified System Data Flow
The complete flow from static provider model definitions and custom SQLite overrides down to the chat composer UI is illustrated below:

```mermaid
graph TD
    Subscript["CODEX_PREDEFINED_MODELS"] --> Service["provider-models.service.ts"]
    CustomDB["providerModelsDb"] --> Service
    Service -->|GET /api/providers/:provider/models| ApiClient["api.ts"]
    ApiClient --> Hook["useChatProviderState.ts"]
    Hook --> Composer["ChatComposer / ComposerPermissionMenu.tsx"]
    Caps["providerCapabilitiesService"] -->|GET /api/providers/capabilities| Hook
    Hook --> Menu["ComposerPermissionMenu"]
```

Sources:
- `server/modules/providers/services/provider-models.service.ts`
- `src/modules/chat/hooks/useChatProviderState.ts`
- `src/modules/chat/composer/ComposerPermissionMenu.tsx`

---

# Page: MCP, Skills and Commands

# MCP, Skills and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/modules/commands/commands.routes.ts](server/modules/commands/commands.routes.ts)
- [server/modules/commands/tests/commands.test.ts](server/modules/commands/tests/commands.test.ts)
- [server/modules/commands/tests/customCommandArguments.test.ts](server/modules/commands/tests/customCommandArguments.test.ts)
- [server/modules/database/index.ts](server/modules/database/index.ts)
- [server/modules/providers/list/claude/claude-skills.provider.ts](server/modules/providers/list/claude/claude-skills.provider.ts)
- [server/modules/providers/list/codex/codex-skills.provider.ts](server/modules/providers/list/codex/codex-skills.provider.ts)
- [server/modules/providers/list/cursor/cursor-models.provider.ts](server/modules/providers/list/cursor/cursor-models.provider.ts)
- [server/modules/providers/list/cursor/cursor-skills.provider.ts](server/modules/providers/list/cursor/cursor-skills.provider.ts)
- [server/modules/providers/services/mcp.service.ts](server/modules/providers/services/mcp.service.ts)
- [server/modules/providers/services/skills.service.ts](server/modules/providers/services/skills.service.ts)
- [server/modules/providers/shared/skills/skills.provider.ts](server/modules/providers/shared/skills/skills.provider.ts)
- [server/modules/providers/tests/mcp.test.ts](server/modules/providers/tests/mcp.test.ts)
- [server/modules/providers/tests/skills.test.ts](server/modules/providers/tests/skills.test.ts)
- [src/modules/chat/hooks/useSlashCommands.ts](src/modules/chat/hooks/useSlashCommands.ts)
- [src/modules/chat/tests/slashCommandArguments.test.ts](src/modules/chat/tests/slashCommandArguments.test.ts)
- [src/modules/chat/tests/slashCommandTabCompletion.test.ts](src/modules/chat/tests/slashCommandTabCompletion.test.ts)
- [src/modules/git-panel/hooks/useGitPanelController.ts](src/modules/git-panel/hooks/useGitPanelController.ts)

</details>



## Purpose and Scope

This page documents the provider-backed MCP management service, the visible provider-specific skills discovery implementations, and custom slash-command listing, execution, and composer completion. MCP elicitation is in scope for the wider provider integration, but the supplied files do not show its implementation; this page therefore does not infer its flow. [server/modules/providers/services/mcp.service.ts:1-109]()

Sources: [server/modules/providers/services/mcp.service.ts:1-109]()

## MCP Service and Provider Configuration

`providerMcpService` is a service-layer facade over `providerRegistry`: it resolves a provider and delegates listing, upserting, and removal to that provider’s `mcp` facet. It can list servers grouped by scope or for one scope, and accepts an optional `workspacePath` for workspace-specific operations. [server/modules/providers/services/mcp.service.ts:6-50]()

The service also provides cross-provider add and remove operations. Adding across providers accepts only `stdio` and `http` transports, defaults the scope to `project`, and returns one result per registered provider; individual provider failures are reported in the result rather than aborting the full iteration. Removal similarly iterates the live registry and captures per-provider errors. [server/modules/providers/services/mcp.service.ts:53-108]()

### Provider-specific formats and capabilities

The provider adapters persist MCP configuration in provider-specific formats. The supplied tests exercise Claude JSON configuration, Codex TOML configuration, and OpenCode JSONC-compatible reads. They also demonstrate that supported scopes and transports differ by provider: Codex rejects `local` scope and `sse` transport with `AppError` responses. [server/modules/providers/tests/mcp.test.ts:25-29]() [server/modules/providers/tests/mcp.test.ts:99-165]() [server/modules/providers/tests/mcp.test.ts:172-178]()

| Provider | Evidence in supplied files | Configuration locations or behavior exercised |
|---|---|---|
| Claude | Tests cover `user`, `local`, and `project` scopes and `stdio`, `http`, and `sse` transports. | The project configuration is read from `[workspace]/.mcp.json`; tests also exercise add, update, list, and removal. [server/modules/providers/tests/mcp.test.ts:25-29]() [server/modules/providers/tests/mcp.test.ts:36-93]() |
| Codex | Tests cover `user` and `project` scopes, with `stdio` and `http` transports. | User configuration is read from `~/.codex/config.toml`; project configuration is read from `[workspace]/.codex/config.toml`. The tests assert rejection of `local` scope and `sse`. [server/modules/providers/tests/mcp.test.ts:95-99]() [server/modules/providers/tests/mcp.test.ts:106-165]() |
| OpenCode | Tests cover user/project config, JSONC-compatible reads, and capability validation. | The supplied excerpt does not include the test’s configuration paths or detailed supported combinations. [server/modules/providers/tests/mcp.test.ts:172-178]() |
| Cursor | Not shown in the supplied MCP service or test excerpts. | Provider-specific MCP format and capability details are not documented here. |

Sources: [server/modules/providers/services/mcp.service.ts:6-108](), [server/modules/providers/tests/mcp.test.ts:25-29](), [server/modules/providers/tests/mcp.test.ts:36-93](), [server/modules/providers/tests/mcp.test.ts:95-165](), [server/modules/providers/tests/mcp.test.ts:172-178]()

### MCP management flow: concepts mapped to code entities

This diagram maps MCP management actions to the service and provider-registry symbols used in the implementation. [server/modules/providers/services/mcp.service.ts:6-108]()

**MCP operations through the provider registry**

```mermaid
flowchart LR
    User["Manage MCP servers"]
    List["listProviderMcpServers"]
    Scope["listProviderMcpServersForScope"]
    Upsert["upsertProviderMcpServer"]
    Remove["removeProviderMcpServer"]
    AddAll["addMcpServerToAllProviders"]
    RemoveAll["removeMcpServerFromAllProviders"]
    Registry["providerRegistry"]
    Facet["provider.mcp"]
    Config["Provider-specific configuration"]

    User --> List
    User --> Scope
    User --> Upsert
    User --> Remove
    User --> AddAll
    User --> RemoveAll
    List --> Registry
    Scope --> Registry
    Upsert --> Registry
    Remove --> Registry
    AddAll --> Registry
    RemoveAll --> Registry
    Registry --> Facet
    Facet --> Config
```

Sources: [server/modules/providers/services/mcp.service.ts:6-108]()

### MCP elicitation boundary

MCP elicitation is part of the stated scope of this page, but the supplied MCP service and test excerpts show configuration management and provider capability validation—not an elicitation request/response implementation. No elicitation state machine, route, UI component, or handler can be established from these files. [server/modules/providers/services/mcp.service.ts:6-108]() [server/modules/providers/tests/mcp.test.ts:25-29]()

Sources: [server/modules/providers/services/mcp.service.ts:6-108](), [server/modules/providers/tests/mcp.test.ts:25-29]()

## Skills Providers

### Shared provider abstraction and Claude discovery

`ClaudeSkillsProvider` extends the shared `SkillsProvider` and identifies itself with provider ID `claude`. Its `listSkills` method combines results from the base provider implementation with plugin-derived skills. Its visible skill sources include user skills under `~/.claude/skills` and project skills under `[workspace]/.claude/skills`, both using `/` as the command prefix. [server/modules/providers/list/claude/claude-skills.provider.ts:5-18]() [server/modules/providers/list/claude/claude-skills.provider.ts:73-100]()

Plugin discovery reads `~/.claude/settings.json` for `enabledPlugins` and `~/.claude/plugins/installed_plugins.json` for installed plugin records. Only entries explicitly enabled with value `true` are considered. For each install record with an `installPath`, discovery examines sibling plugin folders, obtains a plugin name from `.claude-plugin/plugin.json` or a fallback derived from the plugin ID, and checks both `commands` and `skills` payloads. [server/modules/providers/list/claude/claude-skills.provider.ts:56-71]() [server/modules/providers/list/claude/claude-skills.provider.ts:110-185]()

The provider includes plugin command files ending in `.md` as well as skill markdowns. The implementation deliberately checks both payload directories, so finding a `commands` folder does not prevent discovery of skills shipped alongside it. [server/modules/providers/list/claude/claude-skills.provider.ts:161-184]() [server/modules/providers/list/claude/claude-skills.provider.ts:187-203]()

### Codex discovery

`CodexSkillsProvider` extends `SkillsProvider` with provider ID `codex`. It builds repository, user, admin, and system skill sources, using `$` as the command prefix. Repository source candidates include the workspace’s `.agents/skills`, its parent’s `.agents/skills`, and the topmost Git root’s `.agents/skills`; `addUniqueProviderSkillSource` deduplicates roots. User sources include `~/.agents/skills` and `~/.codex/skills`, with additional `/etc/codex/skills` and `~/.codex/skills/.system` sources. [server/modules/providers/list/codex/codex-skills.provider.ts:11-64]()

Its global source is `~/.agents/skills` with user scope and `$` prefix. [server/modules/providers/list/codex/codex-skills.provider.ts:66-72]()

### Skills source mapping

This diagram maps user-facing skill discovery to provider-specific classes and source-building methods shown in the supplied code. [server/modules/providers/list/claude/claude-skills.provider.ts:73-108]() [server/modules/providers/list/codex/codex-skills.provider.ts:11-72]()

**Skill discovery concepts mapped to provider classes**

```mermaid
flowchart LR
    User["Find provider skills"]
    Claude["ClaudeSkillsProvider.listSkills"]
    ClaudeSources["ClaudeSkillsProvider.getSkillSources"]
    PluginScan["ClaudeSkillsProvider.listPluginSkills"]
    Codex["CodexSkillsProvider.getSkillSources"]
    Shared["SkillsProvider"]
    ClaudeDirs["~/.claude/skills and .claude/skills"]
    PluginDirs["enabled plugin commands and skills"]
    CodexDirs[".agents/skills, ~/.codex/skills, /etc/codex/skills"]

    User --> Claude
    Claude --> Shared
    Claude --> PluginScan
    Claude --> ClaudeSources
    ClaudeSources --> ClaudeDirs
    PluginScan --> PluginDirs
    User --> Codex
    Codex --> Shared
    Codex --> CodexDirs
```

Sources: [server/modules/providers/list/claude/claude-skills.provider.ts:73-108](), [server/modules/providers/list/claude/claude-skills.provider.ts:110-203](), [server/modules/providers/list/codex/codex-skills.provider.ts:11-72]()

## Custom Slash Commands

### Backend discovery and command metadata

`createCommandsRouter` constructs the commands router from injected filesystem, home-directory, application-root, model-service, and runtime dependencies. `scanCommandsDirectory` recursively visits a directory and turns `.md` files into command records. A command name is derived from its relative path, with path separators normalized and the `.md` extension removed; descriptions come from frontmatter when present, otherwise from the first non-empty command-content line. [server/modules/commands/commands.routes.ts:8-20]() [server/modules/commands/commands.routes.ts:39-46]() [server/modules/commands/commands.routes.ts:114-182]()

The router also defines built-in commands, including `/help`, `/models`, and `/cost`, with `namespace: "builtin"`. The shown `/models` implementation resolves the current provider and model through the model service and returns the provider’s available model options. [server/modules/commands/commands.routes.ts:81-112]() [server/modules/commands/commands.routes.ts:184-205]()

The supplied excerpt does not include the remainder of the routes file, so this page does not infer the complete listing endpoint behavior or the full set of built-in commands. The tests do establish that custom execution is exposed at `POST /api/commands/execute` and that its request includes `commandName`, `commandPath`, `context`, and argument data. [server/modules/commands/tests/customCommandArguments.test.ts:23-54]()

### Custom-command argument substitution

`substituteCommandArguments` replaces `$ARGUMENTS` with the raw argument string and positional placeholders such as `$1` and `$2` with corresponding tokens. It uses one regular-expression replacement pass; inserted user text is literal and is not rescanned as replacement syntax or as another placeholder. A positional placeholder without a corresponding token is left unchanged. [server/modules/commands/commands.routes.ts:22-37]()

The regression tests document argument handling at the endpoint boundary: multiline text and spacing are preserved in `$ARGUMENTS`; clients that omit `rawArgs` can fall back to joined tokens; and clients that send only `rawArgs` can supply positional tokens derived from the text. [server/modules/commands/tests/customCommandArguments.test.ts:60-111]()

### Frontend command completion and execution

`useSlashCommands` receives the selected project, provider, composer input, textarea ref, and an `onExecuteCommand` callback. It loads project commands through `useProjectSlashCommands`, tracks menu state and the active slash position, and sorts the shared command list by per-project usage history stored through `safeLocalStorage`. [src/modules/chat/hooks/useSlashCommands.ts:1-21]() [src/modules/chat/hooks/useSlashCommands.ts:78-123]()

Filtering prioritizes command-name prefixes. If the query contains a namespace separator (`:`), only prefix matches are retained; otherwise, when there is no name-prefix match, the hook falls back to name-substring matches and then description matches. The hook also derives a list of up to five previously used commands. [src/modules/chat/hooks/useSlashCommands.ts:44-76]() [src/modules/chat/hooks/useSlashCommands.ts:131-150]()

Selecting a suggestion inserts its command name into the composer, preserves relevant surrounding text, closes the menu, and moves focus and the caret after the inserted command. Usage tracking increments the command’s project-specific counter. [src/modules/chat/hooks/useSlashCommands.ts:152-189]()

The completion tests specify the keyboard contract: Tab completes the highlighted command name and trailing space without executing it, while Enter executes the highlighted command. [src/modules/chat/tests/slashCommandTabCompletion.test.ts:9-13]() [src/modules/chat/tests/slashCommandTabCompletion.test.ts:124-164]()

### Composer-to-backend command flow

The composer regression tests show that a submitted custom command is sent to `/api/commands/execute` with `rawArgs` preserving multiline input and `args` containing whitespace-separated tokens. The expanded command content returned by the endpoint is treated as a message, rather than resubmitted as a slash command. [src/modules/chat/tests/slashCommandArguments.test.ts:10-17]() [src/modules/chat/tests/slashCommandArguments.test.ts:78-89]() [src/modules/chat/tests/slashCommandArguments.test.ts:118-142]()

**Slash-command concepts mapped to frontend and backend entities**

```mermaid
flowchart LR
    User["Type slash command"]
    Hook["useSlashCommands"]
    ProjectHook["useProjectSlashCommands"]
    List["/api/commands/list"]
    Router["createCommandsRouter"]
    Scan["scanCommandsDirectory"]
    Execute["/api/commands/execute"]
    Substitute["substituteCommandArguments"]
    Composer["useChatComposerState"]
    Result["Expanded command content"]

    User --> Hook
    Hook --> ProjectHook
    ProjectHook --> List
    List --> Router
    Router --> Scan
    User --> Composer
    Composer --> Execute
    Execute --> Router
    Router --> Substitute
    Substitute --> Result
```

Sources: [src/modules/chat/hooks/useSlashCommands.ts:78-123](), [src/modules/chat/tests/slashCommandArguments.test.ts:46-89](), [server/modules/commands/commands.routes.ts:22-40](), [server/modules/commands/commands.routes.ts:114-182](), [server/modules/commands/tests/customCommandArguments.test.ts:23-54]()

---

# Page: Chat Experience

# Chat Experience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/modules/providers/services/provider-capabilities.service.ts](server/modules/providers/services/provider-capabilities.service.ts)
- [server/modules/providers/services/provider-runtime.service.ts](server/modules/providers/services/provider-runtime.service.ts)
- [src/modules/chat/ChatInterface.tsx](src/modules/chat/ChatInterface.tsx)
- [src/modules/chat/composer/BackgroundSendDialog.tsx](src/modules/chat/composer/BackgroundSendDialog.tsx)
- [src/modules/chat/composer/ChatComposer.tsx](src/modules/chat/composer/ChatComposer.tsx)
- [src/modules/chat/hooks/useChatComposerState.ts](src/modules/chat/hooks/useChatComposerState.ts)
- [src/modules/chat/tests/backgroundSendDialog.test.tsx](src/modules/chat/tests/backgroundSendDialog.test.tsx)
- [src/modules/chat/tests/composerSendCleanupScope.test.ts](src/modules/chat/tests/composerSendCleanupScope.test.ts)
- [src/modules/chat/tests/composerSendOverBackgroundWork.test.ts](src/modules/chat/tests/composerSendOverBackgroundWork.test.ts)
- [src/modules/chat/tests/composerSoftKeyboardEnter.test.tsx](src/modules/chat/tests/composerSoftKeyboardEnter.test.tsx)
- [src/modules/i18n/locales/de/chat.json](src/modules/i18n/locales/de/chat.json)
- [src/modules/i18n/locales/en/chat.json](src/modules/i18n/locales/en/chat.json)
- [src/modules/i18n/locales/es/chat.json](src/modules/i18n/locales/es/chat.json)
- [src/modules/i18n/locales/fr/chat.json](src/modules/i18n/locales/fr/chat.json)
- [src/modules/i18n/locales/it/chat.json](src/modules/i18n/locales/it/chat.json)
- [src/modules/i18n/locales/ja/chat.json](src/modules/i18n/locales/ja/chat.json)
- [src/modules/i18n/locales/ko/chat.json](src/modules/i18n/locales/ko/chat.json)
- [src/modules/i18n/locales/ru/chat.json](src/modules/i18n/locales/ru/chat.json)
- [src/modules/i18n/locales/tr/chat.json](src/modules/i18n/locales/tr/chat.json)
- [src/modules/i18n/locales/zh-CN/chat.json](src/modules/i18n/locales/zh-CN/chat.json)
- [src/modules/i18n/locales/zh-TW/chat.json](src/modules/i18n/locales/zh-TW/chat.json)

</details>



The chat experience module located under `src/modules/chat` (~200 files) provides the primary conversational interface for interacting with AI coding-agent CLIs (`Claude`, `Cursor`, `Codex`, `OpenCode`) [src/modules/chat/ChatInterface.tsx:57-73](). It unifies message composition, transcript rendering, tool output visualization, realtime websocket synchronization, and background message queues into a cohesive workspace shell.

```mermaid
graph TD
    UI["ChatInterface\n(src/modules/chat/ChatInterface.tsx)"]
    Comp["useChatComposerState\n(src/modules/chat/hooks/useChatComposerState.ts)"]
    Pane["ChatMessagesPane\n(src/modules/chat/transcript/ChatMessagesPane.tsx)"]
    Real["useChatRealtimeHandlers\n(src/modules/chat/hooks/useChatRealtimeHandlers.ts)"]
    Store["useSessionStore\n(src/modules/chat/hooks/useSessionStore.ts)"]

    UI --> Comp
    UI --> Pane
    UI --> Real
    Real --> Store
    Pane --> Store
```
*Diagram: Chat Subsystem Architecture and State Flow*

Sources: [src/modules/chat/ChatInterface.tsx:57-73]()

---

## 4.1 Composer and Message Submission

The input subsystem managed by `useChatComposerState` and rendered via `ChatComposer` handles user input, draft persistence, file mentions (`@`), slash commands (`/`), image attachments, and soft-keyboard behavior [src/modules/chat/hooks/useChatComposerState.ts:1-77](), [src/modules/chat/composer/ChatComposer.tsx:138-143](). It supports advanced submission modes including queueing messages for subsequent turns, steering running turns, and spawning side-question forks [src/modules/chat/hooks/useChatComposerState.ts:97-117]().

For details, see [Composer and Message Submission](#4.1).

```mermaid
graph LR
    Input["ChatComposer\n(ChatComposer.tsx)"]
    Hook["useChatComposerState\n(useChatComposerState.ts)"]
    Drafts["chatDrafts\n(src/shared/chatDrafts.ts)"]
    Send["sendMessage\n(WebSocket)"]

    Input -->|"user input"| Hook
    Hook -->|"hydrate/write"| Drafts
    Hook -->|"submit / steer / queue"| Send
```
*Diagram: Composer Input and Submission Lifecycle*

Sources: [src/modules/chat/hooks/useChatComposerState.ts:1-77](), [src/modules/chat/composer/ChatComposer.tsx:138-143]()

---

## 4.2 Transcript Rendering and Message Store

Transcripts are rendered through `ChatMessagesPane` using lazy message rows, a robust message store, and pagination mechanics [src/modules/chat/ChatInterface.tsx:135-165](). It handles smooth scrolling behavior, auto-scroll locking when scrolled up, and full rendering support for Markdown, LaTeX, image attachments, model labels, and compaction summary rows.

For details, see [Transcript Rendering and Message Store](#4.2).

```mermaid
graph TD
    Pane["ChatMessagesPane\n(ChatMessagesPane.tsx)"]
    Store["useSessionStore\n(useSessionStore.ts)"]
    Pagination["loadEarlierMessages\n(useChatSessionState.ts)"]
    
    Pane -->|"reads visible messages"| Store
    Pane -->|"triggers scroll/pagination"| Pagination
```
*Diagram: Transcript Rendering Pipeline*

Sources: [src/modules/chat/ChatInterface.tsx:135-165]()

---

## 4.3 Tool Views and Interactive Panels

Tool outputs and agent actions are visualized via `ToolRenderer`, which groups related tool calls and presents specialized views for bash commands, file edit diffs, task workflows, and question-answer interactions [src/modules/chat/ChatInterface.tsx:47-50](). It also incorporates permission request banners, MCP elicitation panels, and collapsible token usage summaries [src/modules/chat/composer/ChatComposer.tsx:33-36]().

For details, see [Tool Views and Interactive Panels](#4.3).

```mermaid
graph LR
    Renderer["ToolRenderer\n(ToolRenderer.tsx)"]
    Bash["Bash Diff View"]
    Edit["Edit Diff View"]
    MCP["MCP Elicitation Panel"]

    Renderer --> Bash
    Renderer --> Edit
    Renderer --> MCP
```
*Diagram: Tool Rendering Dispatch*

Sources: [src/modules/chat/ChatInterface.tsx:47-50](), [src/modules/chat/composer/ChatComposer.tsx:33-36]()

---

## 4.4 Realtime Handlers and Session Handoff

Realtime event synchronization is driven by `useChatRealtimeHandlers` and WebSocket connection contexts, processing event kinds such as stream deltas, stream ends, and status changes [src/modules/chat/ChatInterface.tsx:75-83](). It manages reconnect catch-up logic, provider selection empty states, and seamless conversation handoffs across provider sessions.

For details, see [Realtime Handlers and Session Handoff](#4.4).

```mermaid
graph TD
    WS["WebSocketContext\n(WebSocketContext.tsx)"]
    Handlers["useChatRealtimeHandlers\n(useChatRealtimeHandlers.ts)"]
    Store["useSessionStore\n(useSessionStore.ts)"]

    WS -->|"event deltas & status"| Handlers
    Handlers -->|"update state"| Store
```
*Diagram: Realtime WebSocket Synchronization*

Sources: [src/modules/chat/ChatInterface.tsx:75-83]()

---

## 4.5 Scheduled and Queued Messages

The scheduled messages subsystem uses repository claimDue semantics and dispatcher polling to manage queued composer messages [src/modules/chat/composer/useScheduledMessages.ts:1-30](). It dispatches `scheduled_messages_changed` events over WebSockets and exposes state via the `useScheduledMessages` hook [src/modules/chat/ChatInterface.tsx:20]().

For details, see [Scheduled and Queued Messages](#4.5).

```mermaid
graph LR
    Hook["useScheduledMessages\n(useScheduledMessages.ts)"]
    Repo["scheduled-messages repository"]
    Dispatcher["Background Dispatcher"]

    Hook --> Repo
    Dispatcher -->|"claimDue semantics"| Repo
```
*Diagram: Scheduled Message Dispatch Flow*

Sources: [src/modules/chat/ChatInterface.tsx:20](), [src/modules/chat/composer/useScheduledMessages.ts:1-30]()

---

# Page: Composer and Message Submission

# Composer and Message Submission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/modules/providers/services/provider-capabilities.service.ts](server/modules/providers/services/provider-capabilities.service.ts)
- [server/modules/providers/services/provider-runtime.service.ts](server/modules/providers/services/provider-runtime.service.ts)
- [src/modules/chat/ChatInterface.tsx](src/modules/chat/ChatInterface.tsx)
- [src/modules/chat/composer/BackgroundSendDialog.tsx](src/modules/chat/composer/BackgroundSendDialog.tsx)
- [src/modules/chat/composer/ChatComposer.tsx](src/modules/chat/composer/ChatComposer.tsx)
- [src/modules/chat/composer/ComposerSendMenu.tsx](src/modules/chat/composer/ComposerSendMenu.tsx)
- [src/modules/chat/hooks/useChatComposerState.ts](src/modules/chat/hooks/useChatComposerState.ts)
- [src/modules/chat/hooks/useFileMentions.tsx](src/modules/chat/hooks/useFileMentions.tsx)
- [src/modules/chat/hooks/useInputHistory.ts](src/modules/chat/hooks/useInputHistory.ts)
- [src/modules/chat/tests/backgroundSendDialog.test.tsx](src/modules/chat/tests/backgroundSendDialog.test.tsx)
- [src/modules/chat/tests/composerSendCleanupScope.test.ts](src/modules/chat/tests/composerSendCleanupScope.test.ts)
- [src/modules/chat/tests/composerSendOverBackgroundWork.test.ts](src/modules/chat/tests/composerSendOverBackgroundWork.test.ts)
- [src/modules/chat/tests/composerSoftKeyboardEnter.test.tsx](src/modules/chat/tests/composerSoftKeyboardEnter.test.tsx)
- [src/modules/chat/tests/fileMentionsRefresh.test.tsx](src/modules/chat/tests/fileMentionsRefresh.test.tsx)
- [src/modules/chat/tests/useInputHistory.test.ts](src/modules/chat/tests/useInputHistory.test.ts)

</details>



This page documents the technical implementation of the chat composer subsystem in CloudCLI (Claude Code UI), located primarily under `src/modules/chat/composer/` and `src/modules/chat/hooks/useChatComposerState.ts`. The composer acts as the central user input nexus for session interaction, handling rich text entry, file mentions, slash command execution, draft synchronization, media/file attachments, soft-keyboard adaptations, and advanced submission routing (including message queueing, turns steering, side-question forks, and background task overrides).

---

## 1. Composer State Architecture and `useChatComposerState`

The `useChatComposerState` hook manages the complete lifecycle of user input, validation, session initialization for brand-new conversations, and submission mechanics. It synchronizes text values with persistent draft repositories and orchestrates commands and message structures before dispatching them over the WebSocket transport or REST API.

```mermaid
graph TD
    A["User Input / Textarea"] --> B["useChatComposerState.ts"]
    B --> C{{"Command / Slash Interception"}}
    C -->|Slash Command| D["Command Execution Modal"]
    C -->|Normal Message| E{{"Active Session Check"}}
    E -->|New Session| F["POST /api/providers/sessions"]
    E -->|Existing Session| G["Upload Attachments API"]
    F --> H["WebSocket send (chat.send)"]
    G --> H
    
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      A
    end
    
    subgraph CodeEntitySpace ["Code Entity Space"]
      B
      C
      E
      F
      G
      H
    end
```

`useChatComposerState` processes submit configurations via the `SubmitOptions` type, supporting command interception bypasses (`skipCommandInterception`), preset background choices (`presetBackgroundChoice`), and turn steering (`steerIntoTurn`). When sending a message to a brand-new conversation, the hook initiates session allocation via `POST /api/providers/sessions` prior to executing the WebSocket payload delivery, ensuring a stable session identifier for the lifespan of the conversation [src/modules/chat/hooks/useChatComposerState.ts:60-68].

Sources:
- `src/modules/chat/hooks/useChatComposerState.ts:1-120`
- `src/modules/chat/ChatInterface.tsx:185-190`

---

## 2. Message Drafts, Attachments, and Asynchronous Uploads

The composer persists typing drafts per session or project using the chat drafts utility layer. Draft restoration and debounced autosaving prevent data loss when switching between project sessions.

Attachment handling validates constraints prior to submission:
- **Maximum Count**: Restricted to 10 files per message submission (`MAX_ATTACHMENT_COUNT`).
- **Maximum Size**: Capped at 10 MB per file (`MAX_ATTACHMENT_SIZE`).
- **Upload Pipeline**: Files are posted via `api.assets.uploadFiles()` using `FormData` payloads before the message packet is compiled and transmitted [src/modules/chat/hooks/useChatComposerState.ts:147-166].

```mermaid
sequenceDiagram
    participant U as "User"
    participant C as "useChatComposerState.ts"
    participant A as "api.assets.uploadFiles"
    participant S as "WebSocket Gateway"

    U->>C: "Submit message with files"
    C->>C: "Validate size and count limits"
    C->>A: "POST /api/assets/files (FormData)"
    A-->>C: "Return stored asset metadata/IDs"
    C->>S: "Dispatch chat.send payload with attachments"
    C->>C: "Clear draft and reset attachedFiles"
```

To prevent race conditions where a user switches sessions while an upload is pending, cleanup operations scope draft and attachment wiping to the specific session that initiated the send request, avoiding accidental erasure of newly opened chat tabs [src/modules/chat/tests/composerSendCleanupScope.test.ts:116-139].

Sources:
- `src/modules/chat/hooks/useChatComposerState.ts:147-166`
- `src/modules/chat/tests/composerSendCleanupScope.test.ts:1-139`

---

## 3. Soft-Keyboard Adaptation and Keydown Interception

On mobile and tablet form factors with coarse pointers (`(pointer: coarse)`), the on-screen keyboard's return key maps to a newline input. Standard Enter-to-send configurations would prematurely submit incomplete text.

The composer hook inspects media queries and modifier states to conditionally prevent default keydown actions:

```mermaid
graph TD
    A["KeyboardEvent: Enter"] --> B{{"matchMedia: (pointer: coarse)"}}
    B -->|Coarse Pointer / Soft Keyboard| C{{"Modifier Check: Shift / Ctrl / Meta"}}
    B -->|Fine Pointer / Desktop| D["Submit or Newline based on settings"]
    C -->|None pressed| E["Allow Default (Insert Newline) / Skip Submit"]
    C -->|Ctrl / Shift / Meta pressed| F["Trigger Message Submission"]

    subgraph NaturalLanguageSpace ["Natural Language Space"]
      A
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      B
      C
      D
      E
      F
    end
```

Tests verify that physical keyboards connected to tablets retain chord shortcuts like `Ctrl+Enter`, while pure soft-keyboard taps insert newlines without firing submissions [src/modules/chat/tests/composerSoftKeyboardEnter.test.tsx:134-178].

Sources:
- `src/modules/chat/hooks/useChatComposerState.ts:1-120`
- `src/modules/chat/tests/composerSoftKeyboardEnter.test.tsx:1-178`

---

## 4. Send Menu, Steering, and Background Work Dialogs

When a session is actively responding or processing background jobs, the primary submit button transforms or accompanies a dropdown managed by `ComposerSendMenu`. Depending on provider capabilities defined in `providerCapabilitiesService`, options are conditionally rendered:

- **Queue**: Holds messages until the current turn or background task completes.
- **Steer**: Sends a message directly into a running turn (`chat.steer`), read by the model at its next tool-call boundary without interrupting execution.
- **Side Question**: Forks a side-conversation using capability matrices (`supportsSideQuestions`).
- **Stop / Send Anyway**: Aborts execution or overrides background workers.

```mermaid
graph TD
    A["ComposerSendMenu.tsx"] --> B{{"Session State"}}
    B -->|Responding| C["Queue / Steer / Side Question / Stop"]
    B -->|Background Work| D["Queue / Side Question / Send Anyway"]
    C --> E["Execute chat.steer or chat.abort"]
    D --> F["Trigger BackgroundSendDialog.tsx"]
    
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      A
    end
    
    subgraph CodeEntitySpace ["Code Entity Space"]
      B
      C
      D
      E
      F
    end
```

When sending a message to a session with active background tasks, `BackgroundSendDialog` is mounted [src/modules/chat/composer/BackgroundSendDialog.tsx:15-25]. It lists active background threads and prompts the user to **Cancel**, **Queue**, open a **Side Question**, or **Send Anyway** (which terminates background jobs).

Sources:
- `src/modules/chat/composer/ComposerSendMenu.tsx:23-141`
- `src/modules/chat/composer/BackgroundSendDialog.tsx:15-78`
- `server/modules/providers/services/provider-capabilities.service.ts:11-57`

---

## 5. File Mentions (`useFileMentions`) and Input History (`useInputHistory`)

### File Mentions (`@` Autocomplete)
Typing the `@` symbol triggers `useFileMentions`, flattening project directory trees into searchable mentionable files [src/modules/chat/hooks/useFileMentions.tsx:28-48]:
- **Abort Controllers**: Active file search requests utilize `AbortController` instances to cancel stale network lookups during rapid typing or project switching [src/modules/chat/hooks/useFileMentions.tsx:68-102].
- **Dynamic Refresh**: The file list refreshes automatically upon opening the dropdown to capture files created by agent tool use, terminal executions, or external edits since the initial load [src/modules/chat/hooks/useFileMentions.tsx:126-136].

### Input History
Managed by `useInputHistory`, pressing Up and Down arrow keys when the cursor is at the text boundary cycles through previously submitted prompt strings stored locally for the session context.

Sources:
- `src/modules/chat/hooks/useFileMentions.tsx:1-195`
- `src/modules/chat/tests/fileMentionsRefresh.test.tsx:63-148`

---

# Page: Transcript Rendering and Message Store

# Transcript Rendering and Message Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/04-message-store-and-lazy-loading.md](docs/architecture/04-message-store-and-lazy-loading.md)
- [docs/architecture/05-scrolling.md](docs/architecture/05-scrolling.md)
- [server/modules/providers/tests/claude-compaction.test.ts](server/modules/providers/tests/claude-compaction.test.ts)
- [server/modules/providers/tests/claude-message-model.test.ts](server/modules/providers/tests/claude-message-model.test.ts)
- [src/modules/chat/context/MarkdownWorkspaceContext.ts](src/modules/chat/context/MarkdownWorkspaceContext.ts)
- [src/modules/chat/hooks/useChatMessages.ts](src/modules/chat/hooks/useChatMessages.ts)
- [src/modules/chat/tests/compactionRows.test.ts](src/modules/chat/tests/compactionRows.test.ts)
- [src/modules/chat/tests/latexDelimiters.test.tsx](src/modules/chat/tests/latexDelimiters.test.tsx)
- [src/modules/chat/tests/lazyMessageRow.test.tsx](src/modules/chat/tests/lazyMessageRow.test.tsx)
- [src/modules/chat/tests/markdownFileLinks.test.tsx](src/modules/chat/tests/markdownFileLinks.test.tsx)
- [src/modules/chat/tests/markdownImage.test.tsx](src/modules/chat/tests/markdownImage.test.tsx)
- [src/modules/chat/tests/messageModelLabel.test.tsx](src/modules/chat/tests/messageModelLabel.test.tsx)
- [src/modules/chat/tests/toolGrouping.test.ts](src/modules/chat/tests/toolGrouping.test.ts)
- [src/modules/chat/tests/transcriptStreamingRerenders.test.tsx](src/modules/chat/tests/transcriptStreamingRerenders.test.tsx)
- [src/modules/chat/transcript/ChatMessagesPane.tsx](src/modules/chat/transcript/ChatMessagesPane.tsx)
- [src/modules/chat/transcript/LazyMessageRow.tsx](src/modules/chat/transcript/LazyMessageRow.tsx)
- [src/modules/chat/transcript/Markdown.tsx](src/modules/chat/transcript/Markdown.tsx)
- [src/modules/chat/transcript/MarkdownImage.tsx](src/modules/chat/transcript/MarkdownImage.tsx)
- [src/modules/chat/transcript/MessageComponent.tsx](src/modules/chat/transcript/MessageComponent.tsx)
- [src/modules/chat/transcript/MessageModelLabel.tsx](src/modules/chat/transcript/MessageModelLabel.tsx)
- [src/modules/chat/transcript/ToolGroupContainer.tsx](src/modules/chat/transcript/ToolGroupContainer.tsx)
- [src/modules/chat/utils/latexDelimiters.ts](src/modules/chat/utils/latexDelimiters.ts)
- [src/modules/chat/utils/modelLabel.ts](src/modules/chat/utils/modelLabel.ts)
- [src/modules/chat/utils/streamingMarkdown.ts](src/modules/chat/utils/streamingMarkdown.ts)
- [src/modules/chat/utils/toolGrouping.ts](src/modules/chat/utils/toolGrouping.ts)

</details>



This page documents the technical implementation of section 4.2 of CloudCLI (`claudecodeui`), covering the message store, tail pagination, lazy row mounting, scroll management, high-performance Markdown/LaTeX/image rendering, and structural annotations such as compaction rows and model labels.

---

## 1. Message Store Architecture & Pagination

Every transcript session opened in the chat interface lives inside a single `Map<sessionId, SessionSlot>` instance managed by `useSessionStore` [docs/architecture/04-message-store-and-lazy-loading.md:5-7](). 

### SessionSlot Data Structure
A `SessionSlot` coordinates two distinct streams of conversation data:
- `serverMessages`: Array of persisted messages retrieved via REST (`GET /api/providers/sessions/:sessionId/messages`) [docs/architecture/04-message-store-and-lazy-loading.md:8,69]().
- `realtimeMessages`: Array of frames delivered via the active WebSocket connection since the last session sync [docs/architecture/04-message-store-and-lazy-loading.md:8]().
- `merged`: A cached, derived combination of both lists that feeds the active render pipeline [docs/architecture/04-message-store-and-lazy-loading.md:8]().

### Pagination Strategy
Pagination counts **backwards from the newest row** (offset `0` is the tail page) [docs/architecture/04-message-store-and-lazy-loading.md:9-11](). 
- Opening a session fetches the last 20 rows (`SESSION_MESSAGES_PAGE_SIZE = 20`) [docs/architecture/04-message-store-and-lazy-loading.md:10,82]().
- Scrolling upward triggers fetches for older pages using the current slot offset [docs/architecture/04-message-store-and-lazy-loading.md:10,34]().
- On the server, pages are sliced out of a full-transcript LRU cache keyed by the underlying JSONL file's `stat`, avoiding full multi-megabyte parsing passes on every page turn [docs/architecture/04-message-store-and-lazy-loading.md:10,70-71]().

```mermaid
graph TD
    Client["ChatInterface"] -->|Fetch Tail Offset 0| Store["useSessionStore"]
    Store -->|GET /api/providers/sessions/:sessionId/messages| Route["server/modules/providers/provider.routes.ts"]
    Route --> Service["sessions.service.ts"]
    Service --> Cache["session-history-cache.service.ts"]
    Cache -->|LRU Cache keyed by File Stat| Disk["JSONL Transcript File"]
```

Sources: `docs/architecture/04-message-store-and-lazy-loading.md:1-86`, `src/modules/chat/hooks/useSessionStore.ts`

---

## 2. Lazy Message Rows & Viewport Performance

To prevent DOM bloat on long conversations (e.g., 30k rows consuming gigabytes of memory), rendering uses `LazyMessageRow` [docs/architecture/04-message-store-and-lazy-loading.md:12-15]().

### Implementation of `LazyMessageRow`
- Every row maintains a persistent wrapper element in the DOM holding its `data-message-timestamp` attribute, ensuring search jumps and scroll anchors can always target unmounted nodes [src/modules/chat/transcript/LazyMessageRow.tsx:13-16]().
- The expensive Markdown, LaTeX, and tool subtrees are mounted only when the row enters an intersection band near the viewport [src/modules/chat/transcript/LazyMessageRow.tsx:12-16].
- When unmounted, the row swaps its children for a fixed-height placeholder matching its last measured height (`estimatedHeight` defaults to `100px` for unmeasured rows) [src/modules/chat/transcript/LazyMessageRow.tsx:25,85]().

```mermaid
graph TD
    Node["ChatMessagesPane"] --> Lazy["LazyMessageRow"]
    Lazy --> Check{"Is Near Viewport?"}
    Check -->|Yes| Mount["Render Expensive Markdown/Tool Subtree"]
    Check -->|No| Place["Render Fixed-Height Placeholder Box"]
    Place --> Measure["Preserve Last measuredHeight"]
```

Sources: `src/modules/chat/transcript/LazyMessageRow.tsx:1-90`, `docs/architecture/04-message-store-and-lazy-loading.md:64-66`

---

## 3. Scrolling Behavior and Coordinate Ownership

Transcript scrolling is centralized around a single scrolling container (`div.chat-messages-pane`) managed via coordinate-coordination refs rather than monolithic state machines [docs/architecture/05-scrolling.md:9-21]().

### Scroll Intent & Writers
The shared truth determining whether automatic follow-scrolling occurs is `isUserScrolledUp` [docs/architecture/05-scrolling.md:11-13]().
- **Formula**: `scrollHeight - scrollTop - clientHeight < 50` [docs/architecture/05-scrolling.md:38-39]()
- **Writers**: `scrollTop` is modified exclusively across five locations in `useChatSessionState.ts`:
  1. `scrollToBottom` follow effect [docs/architecture/05-scrolling.md:84]()
  2. Prepend restore in `useLayoutEffect` [docs/architecture/05-scrolling.md:85]()
  3. Tab reactivation restore [docs/architecture/05-scrolling.md:86]()
  4. Initial settle rAF loop [docs/architecture/05-scrolling.md:87]()
  5. Search jump `scrollIntoView` [docs/architecture/05-scrolling.md:88]()

```mermaid
flowchart TD
    User["User Wheel / Touch"] --> Pane["div.chat-messages-pane"]
    W1["scrollToBottom"] --> Pane
    W2["Prepend Position Restore"] --> Pane
    W3["Tab Reactivation Restore"] --> Pane
    W4["Initial Settle Loop"] --> Pane
    W5["Search Jump scrollIntoView"] --> Pane
    Pane -->|"scroll, wheel, touchmove"| Handler["handleScroll"]
    Handler --> Flag["isUserScrolledUp and isUserScrolledUpRef"]
    Flag --> W1
    Flag --> W3
```

Sources: `docs/architecture/05-scrolling.md:1-104`, `src/modules/chat/transcript/ChatMessagesPane.tsx:30-100`

---

## 4. Markdown, LaTeX, and Image Rendering

Chat message contents pass through a robust normalization and rendering pipeline before reaching the DOM.

### Pipeline Steps
1. **Inline Code Fence Normalization**: `normalizeInlineCodeFences` prepares code spans.
2. **LaTeX Delimiter Correction**: `normalizeLatexDelimiters` converts `\(…\)` and `[…\]` notation into `$$…$$` syntax recognized by `remark-math` and `rehype-katex`, bypassing fenced blocks and inline code spans [src/modules/chat/utils/latexDelimiters.ts:2-20]().
3. **Streaming Markdown Optimization**: `splitStreamingMarkdown` separates a streaming assistant reply into a memoized `settled` prefix block and a dynamically updating `pending` tail block, preventing full-document re-parsing on every 100ms stream tick [src/modules/chat/utils/streamingMarkdown.ts:1-18]().
4. **Workspace Link Resolution**: Markdown link renderers intercept hrefs. External links open in a new tab, while local paths or filename references invoke workspace editor navigation (`openFileInEditor` or `openDirectory`) [src/modules/chat/transcript/Markdown.tsx:29-71]().

```mermaid
graph LR
    Raw["Raw Assistant Stream"] --> Norm["normalizeLatexDelimiters"]
    Norm --> Split["splitStreamingMarkdown"]
    Split --> Settled["Memoized settled prefix"]
    Split --> Pending["Re-parsed pending tail"]
    Settled --> MarkdownCore["ReactMarkdown + remarkGfm + rehypeKatex"]
    Pending --> MarkdownCore
    MarkdownCore --> DOM["DOM Output"]
```

Sources: `src/modules/chat/transcript/Markdown.tsx:1-164`, `src/modules/chat/utils/latexDelimiters.ts:1-85`, `src/modules/chat/utils/streamingMarkdown.ts:1-65`

---

## 5. Compaction Rows and Model Labels

### Compaction Rows
The transcript processing engine handles CLI compaction notices (`Compacted.`) and partial summary events by folding them into cohesive display records via `appendCompactionRow` [src/modules/chat/hooks/useChatMessages.ts:83-156](). 
- Summaries arriving ahead of boundary markers are safely reconciled and merged into a single compaction status row.
- Redundant CLI text acknowledgements are filtered out when a structural compaction row is present [src/modules/chat/hooks/useChatMessages.ts:113-119]().

### Model Labels
Assistant messages include metadata reflecting the generation model and reasoning parameters. Components such as `MessageModelLabel` display provider badges and parameter stats dynamically based on the active session context [src/modules/chat/transcript/MessageModelLabel.tsx:1-40]().

Sources: `src/modules/chat/hooks/useChatMessages.ts:83-171`, `src/modules/chat/transcript/MessageModelLabel.tsx:1-45`

---

# Page: Tool Views and Interactive Panels

# Tool Views and Interactive Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/api-docs.html](public/api-docs.html)
- [server/modules/agent/agent.routes.ts](server/modules/agent/agent.routes.ts)
- [server/modules/agent/tests/agent.routes.test.ts](server/modules/agent/tests/agent.routes.test.ts)
- [server/modules/git/git.routes.ts](server/modules/git/git.routes.ts)
- [server/modules/providers/list/claude/claude-runtime.provider.ts](server/modules/providers/list/claude/claude-runtime.provider.ts)
- [server/modules/providers/tests/claude-elicitation.test.ts](server/modules/providers/tests/claude-elicitation.test.ts)
- [src/modules/chat/composer/PermissionRequestsBanner.tsx](src/modules/chat/composer/PermissionRequestsBanner.tsx)
- [src/modules/chat/composer/TokenUsageSummary.tsx](src/modules/chat/composer/TokenUsageSummary.tsx)
- [src/modules/chat/tests/QuestionAnswerContent.test.tsx](src/modules/chat/tests/QuestionAnswerContent.test.tsx)
- [src/modules/chat/tests/bashEditDiff.test.tsx](src/modules/chat/tests/bashEditDiff.test.tsx)
- [src/modules/chat/tests/mcpElicitationPanel.test.tsx](src/modules/chat/tests/mcpElicitationPanel.test.tsx)
- [src/modules/chat/tests/tokenUsageSummaryFormat.test.tsx](src/modules/chat/tests/tokenUsageSummaryFormat.test.tsx)
- [src/modules/chat/tools/BashEditDiff.tsx](src/modules/chat/tools/BashEditDiff.tsx)
- [src/modules/chat/tools/CollapsibleDisplay.tsx](src/modules/chat/tools/CollapsibleDisplay.tsx)
- [src/modules/chat/tools/CollapsibleSection.tsx](src/modules/chat/tools/CollapsibleSection.tsx)
- [src/modules/chat/tools/ContentRenderers/QuestionAnswerContent.tsx](src/modules/chat/tools/ContentRenderers/QuestionAnswerContent.tsx)
- [src/modules/chat/tools/DiffStatsBadge.tsx](src/modules/chat/tools/DiffStatsBadge.tsx)
- [src/modules/chat/tools/InteractiveRenderers/McpElicitationPanel.tsx](src/modules/chat/tools/InteractiveRenderers/McpElicitationPanel.tsx)
- [src/modules/chat/tools/ToolRenderer.tsx](src/modules/chat/tools/ToolRenderer.tsx)
- [src/modules/chat/tools/WorkflowPanel.tsx](src/modules/chat/tools/WorkflowPanel.tsx)

</details>



## Purpose and scope

This page describes how chat tool output and interactive requests are presented: tool rendering and grouping, Bash/edit diffs, workflow activity, question-and-answer content, permission requests, MCP elicitation, and token usage. The supplied excerpts expose implementation details for workflow rendering, permission requests, MCP elicitation, and token summaries. The other named tool-view files are identified where relevant, but their contents were not included, so their internal behavior cannot be documented here without guessing.

Sources: [src/modules/chat/composer/PermissionRequestsBanner.tsx:1-32](), [src/modules/chat/tools/WorkflowPanel.tsx:1-42](), [src/modules/chat/composer/TokenUsageSummary.tsx:1-40]()

## Tool rendering and content families

`ToolRenderer.tsx` is the named tool-rendering entry point in this cluster. The related files identify a set of specialized views and helpers: `WorkflowPanel.tsx`, `BashEditDiff.tsx`, `QuestionAnswerContent.tsx`, `CollapsibleSection.tsx`, `CollapsibleDisplay.tsx`, and `DiffStatsBadge.tsx`. The available material does not include their implementations, so it does not establish the renderer’s dispatch rules, grouping algorithm, or the exact conditions under which each view is selected. [src/modules/chat/tools/ToolRenderer.tsx:1-1]()

The provided `WorkflowPanel` excerpt shows one concrete specialization. It accepts raw tool input, an optional tool result, persisted workflow information, live task status, an optional file-open callback, a diff builder, and project context. It also imports Markdown rendering, subagent timelines, and tool-error display components. [src/modules/chat/tools/WorkflowPanel.tsx:16-42]()

### Natural-language concepts mapped to code entities

**Diagram: Chat tool-view concepts and named implementation entities**

Sources: [src/modules/chat/tools/ToolRenderer.tsx:1-1](), [src/modules/chat/tools/WorkflowPanel.tsx:16-42](), [src/modules/chat/tools/BashEditDiff.tsx:1-1](), [src/modules/chat/tools/ContentRenderers/QuestionAnswerContent.tsx:1-1](), [src/modules/chat/tools/CollapsibleSection.tsx:1-1](), [src/modules/chat/tools/DiffStatsBadge.tsx:1-1]()

```mermaid
flowchart LR
  ChatToolOutput["Chat tool output"] --> ToolRenderer["ToolRenderer.tsx"]
  ToolRenderer --> WorkflowPanel["WorkflowPanel.tsx"]
  ToolRenderer --> BashEditDiff["BashEditDiff.tsx"]
  ToolRenderer --> QuestionAnswerContent["QuestionAnswerContent.tsx"]
  ToolRenderer --> CollapsibleSection["CollapsibleSection.tsx"]
  ToolRenderer --> DiffStatsBadge["DiffStatsBadge.tsx"]
  WorkflowPanel --> SubagentTimeline["SubagentTimeline"]
  WorkflowPanel --> MarkdownContent["MarkdownContent"]
  WorkflowPanel --> ToolErrorDisplay["ToolErrorDisplay"]
```

### Tool grouping and common view details

The named `CollapsibleSection` and `CollapsibleDisplay` files indicate collapsible presentation components in the tool-view cluster, while `DiffStatsBadge` is a named diff-related component. The available excerpts do not show how `ToolRenderer` groups tools, whether grouping depends on tool name or message adjacency, or how those components are composed. [src/modules/chat/tools/CollapsibleSection.tsx:1-1](), [src/modules/chat/tools/CollapsibleDisplay.tsx:1-1](), [src/modules/chat/tools/DiffStatsBadge.tsx:1-1](), [src/modules/chat/tools/ToolRenderer.tsx:1-1]()

Sources: [src/modules/chat/tools/CollapsibleSection.tsx:1-1](), [src/modules/chat/tools/CollapsibleDisplay.tsx:1-1](), [src/modules/chat/tools/DiffStatsBadge.tsx:1-1](), [src/modules/chat/tools/ToolRenderer.tsx:1-1]()

## Bash and edit diffs

`BashEditDiff.tsx` and `DiffStatsBadge.tsx` are the named files for the Bash/edit-diff view and its associated diff-stat display. Their contents were not supplied, so details such as diff input shape, patch parsing, line rendering, collapse behavior, and file-open interactions cannot be verified from the available source. [src/modules/chat/tools/BashEditDiff.tsx:1-1](), [src/modules/chat/tools/DiffStatsBadge.tsx:1-1]()

Sources: [src/modules/chat/tools/BashEditDiff.tsx:1-1](), [src/modules/chat/tools/DiffStatsBadge.tsx:1-1]()

## Workflow panel and background-agent activity

`WorkflowPanel` combines persisted workflow data and live task information. Its props distinguish the raw `Workflow` tool input and result from `WorkflowInfo` loaded with history and `LiveTaskStatus` received while the workflow is active. The component also accepts `onFileOpen`, `createDiff`, and selected-project context. [src/modules/chat/tools/WorkflowPanel.tsx:31-42]()

The panel represents agents as `WorkflowAgentRow` entries. A row can be keyed by an agent ID or by a queued slot; queued slots have no agent ID until started. The component polls an open, running agent’s timeline every three seconds. [src/modules/chat/tools/WorkflowPanel.tsx:52-65]()

The merge logic gives settled journal status precedence because it reflects a history load after the fact. For an unsettled journal entry, newer live state can update the row. If the workflow has stopped, remaining running work is represented as stopped, and queued entries that never started are omitted. [src/modules/chat/tools/WorkflowPanel.tsx:125-145](), [src/modules/chat/tools/WorkflowPanel.tsx:148-184]()

**Diagram: Workflow panel data sources and agent-row reconciliation**

Sources: [src/modules/chat/tools/WorkflowPanel.tsx:31-49](), [src/modules/chat/tools/WorkflowPanel.tsx:52-65](), [src/modules/chat/tools/WorkflowPanel.tsx:125-184]()

```mermaid
flowchart TD
  WorkflowToolInput["Workflow tool input"] --> WorkflowPanel["WorkflowPanel"]
  ToolResult["ToolResult"] --> WorkflowPanel
  WorkflowInfo["WorkflowInfo from history"] --> MergeWorkflowAgents["mergeWorkflowAgents"]
  LiveTaskStatus["LiveTaskStatus"] --> MergeWorkflowAgents
  LiveAgentProgress["WorkflowAgentProgress"] --> MergeWorkflowAgents
  MergeWorkflowAgents --> WorkflowAgentRow["WorkflowAgentRow list"]
  WorkflowAgentRow --> SubagentTimeline["SubagentTimeline"]
  WorkflowPanel --> MarkdownContent["MarkdownContent"]
  WorkflowPanel --> ToolErrorDisplay["ToolErrorDisplay"]
```

The panel contains input parsing that accepts an object directly or attempts to parse a JSON string, returning an empty object when parsing fails. Its result formatter pretty-prints JSON-looking text as a Markdown JSON block when parsing succeeds; otherwise it leaves the text unchanged. [src/modules/chat/tools/WorkflowPanel.tsx:70-79](), [src/modules/chat/tools/WorkflowPanel.tsx:89-100]()

Sources: [src/modules/chat/tools/WorkflowPanel.tsx:70-100](), [src/modules/chat/tools/WorkflowPanel.tsx:125-184]()

## Question-and-answer content

`QuestionAnswerContent.tsx` is the named content renderer for question-and-answer content in this tool-view cluster. The corresponding test file is also identified, but neither file’s contents were supplied. As a result, the available source does not establish the content schema, rendering behavior, or how answers are associated with questions. [src/modules/chat/tools/ContentRenderers/QuestionAnswerContent.tsx:1-1](), [src/modules/chat/tests/QuestionAnswerContent.test.tsx:1-1]()

Sources: [src/modules/chat/tools/ContentRenderers/QuestionAnswerContent.tsx:1-1](), [src/modules/chat/tests/QuestionAnswerContent.test.tsx:1-1]()

## Permission request banner and interactive panels

`PermissionRequestsBanner` is rendered above the chat input to surface pending tool-permission requests and allow, deny, or remember actions. Its props include the pending requests, an optional provider label, a permission-decision callback, and a tool-permission grant callback. [src/modules/chat/composer/PermissionRequestsBanner.tsx:23-32](), [src/modules/chat/composer/PermissionRequestsBanner.tsx:48-63]()

The banner registers custom panels for `AskUserQuestion` and `McpElicitation`. It filters out `ExitPlanMode` and `exit_plan_mode` requests because those are handled inline by `PlanDisplay`. Other requests use the registered custom panel when available; otherwise the banner formats the tool input and presents a generic confirmation view. [src/modules/chat/composer/PermissionRequestsBanner.tsx:6-21](), [src/modules/chat/composer/PermissionRequestsBanner.tsx:64-92]()

For generic requests, the banner derives an allow-rule entry unless the request carries provider-managed `always` patterns. It checks Claude settings for an existing rule and finds pending requests with the same generated permission entry so a decision can apply to matching requests. Provider-managed patterns are displayed as request context rather than converted into a locally stored Claude rule. [src/modules/chat/composer/PermissionRequestsBanner.tsx:89-103]()

**Diagram: Pending permission request selection and rendering**

Sources: [src/modules/chat/composer/PermissionRequestsBanner.tsx:5-21](), [src/modules/chat/composer/PermissionRequestsBanner.tsx:48-92]()

```mermaid
flowchart TD
  PendingPermissionRequests["pendingPermissionRequests"] --> FilterRequests["Filter plan-mode requests"]
  FilterRequests --> CustomPanelLookup["getPermissionPanel"]
  CustomPanelLookup -->|Registered panel| AskUserQuestionPanel["AskUserQuestionPanel"]
  CustomPanelLookup -->|Registered panel| McpElicitationPanel["McpElicitationPanel"]
  CustomPanelLookup -->|No custom panel| GenericConfirmation["Confirmation"]
  GenericConfirmation --> PermissionDecision["handlePermissionDecision"]
  AskUserQuestionPanel --> PermissionDecision
  McpElicitationPanel --> PermissionDecision
```

Sources: [src/modules/chat/composer/PermissionRequestsBanner.tsx:5-21](), [src/modules/chat/composer/PermissionRequestsBanner.tsx:64-92]()

## MCP elicitation panel and backend round trip

The frontend registers `McpElicitationPanel` under `MCP_ELICITATION_TOOL_NAME`. The panel receives a permission request and returns its decision through the banner’s `handlePermissionDecision` callback. [src/modules/chat/composer/PermissionRequestsBanner.tsx:6-21](), [src/modules/chat/composer/PermissionRequestsBanner.tsx:23-32]()

`McpElicitationPanel` reads the forwarded request’s server name, message, mode, URL, and requested schema. For form requests, it maps the schema’s properties into fields, preserving property order and recognizing choice alternatives from `enum`, `oneOf`, or `anyOf`. Field kinds include text, number, integer, boolean, single choice, and multi-choice. [src/modules/chat/tools/InteractiveRenderers/McpElicitationPanel.tsx:32-44](), [src/modules/chat/tools/InteractiveRenderers/McpElicitationPanel.tsx:58-125]()

The backend Claude runtime supplies an SDK `onElicitation` callback. The provider test demonstrates the transport contract: the callback produces a `permission_request` with `toolName: 'McpElicitation'`, the request form is carried in its input, and pending requests can be listed for a session. Resolving the request sends a corresponding `permission_resolved` event; aborting it yields cancellation and a `permission_cancelled` event. [server/modules/providers/tests/claude-elicitation.test.ts:18-25](), [server/modules/providers/tests/claude-elicitation.test.ts:87-106](), [server/modules/providers/tests/claude-elicitation.test.ts:109-125](), [server/modules/providers/tests/claude-elicitation.test.ts:147-154]()

For a form answer, the provider test verifies that accepted content is returned as a flat object and that nested values are not retained. Declining maps to an MCP `decline` result. The frontend tests verify that invalid form submissions are not sent, required fields and numeric constraints are enforced, and accepted content is typed. [server/modules/providers/tests/claude-elicitation.test.ts:128-145](), [src/modules/chat/tests/mcpElicitationPanel.test.tsx:55-108]()

URL-mode requests expose a link only for HTTP or HTTPS URLs; opening a valid link accepts the request, while an unsafe scheme is not offered as an openable link. [src/modules/chat/tests/mcpElicitationPanel.test.tsx:117-141]()

**Diagram: MCP elicitation from Claude SDK callback to frontend decision**

Sources: [server/modules/providers/tests/claude-elicitation.test.ts:87-125](), [server/modules/providers/tests/claude-elicitation.test.ts:128-154](), [src/modules/chat/composer/PermissionRequestsBanner.tsx:6-21](), [src/modules/chat/tests/mcpElicitationPanel.test.tsx:55-141]()

```mermaid
sequenceDiagram
  participant SDK as "Claude Agent SDK onElicitation"
  participant Runtime as "queryClaudeSDK"
  participant Writer as "ProviderRuntimeWriter"
  participant Banner as "PermissionRequestsBanner"
  participant Panel as "McpElicitationPanel"
  participant Resolver as "resolveToolApproval"

  SDK->>Runtime: "ElicitationRequest"
  Runtime->>Writer: "permission_request toolName McpElicitation"
  Writer->>Banner: "PendingPermissionRequest"
  Banner->>Panel: "request and onDecision"
  Panel->>Banner: "allow / decline / updatedInput"
  Banner->>Resolver: "permission decision"
  Resolver-->>SDK: "accept / decline / cancel"
  Runtime->>Writer: "permission_resolved or permission_cancelled"
```

Sources: [server/modules/providers/tests/claude-elicitation.test.ts:87-125](), [server/modules/providers/tests/claude-elicitation.test.ts:128-154](), [src/modules/chat/composer/PermissionRequestsBanner.tsx:6-21]()

## Token usage summary

`TokenUsageSummary` is a memoized composer control for session context-window usage. It accepts a usage object and optional click callback. It reads input and output counts from top-level fields or the `breakdown` object; used tokens come from `usage.used` when nonzero, otherwise from the input-plus-output total. [src/modules/chat/composer/TokenUsageSummary.tsx:5-8](), [src/modules/chat/composer/TokenUsageSummary.tsx:36-49]()

The component renders the formatted used-token count as a button. Its click handler is supplied by the caller, and its accessible label and title use translation keys. Formatting avoids rounding thresholds that would carry into a larger unit: counts are displayed as localized numbers below 1,000, as K values from 1,000, and as M values from 999,500, with additional rounding behavior for large values. [src/modules/chat/composer/TokenUsageSummary.tsx:10-29](), [src/modules/chat/composer/TokenUsageSummary.tsx:50-70]()

The summary itself does not provide a detailed breakdown view; its comment describes clicking as opening the detailed breakdown, so that behavior depends on the callback supplied by its caller. The provided excerpt does not identify that caller. [src/modules/chat/composer/TokenUsageSummary.tsx:36-40](), [src/modules/chat/composer/TokenUsageSummary.tsx:50-55]()

Sources: [src/modules/chat/composer/TokenUsageSummary.tsx:5-70](), [src/modules/chat/tests/tokenUsageSummaryFormat.test.tsx:12-27]()

---

# Page: Realtime Handlers and Session Handoff

# Realtime Handlers and Session Handoff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/01-websocket-transport.md](docs/architecture/01-websocket-transport.md)
- [server/modules/providers/tests/claude-runtime-hold.test.ts](server/modules/providers/tests/claude-runtime-hold.test.ts)
- [server/modules/providers/tests/provider-runtime-side-question.test.ts](server/modules/providers/tests/provider-runtime-side-question.test.ts)
- [server/modules/websocket/services/chat-websocket.service.ts](server/modules/websocket/services/chat-websocket.service.ts)
- [server/modules/websocket/tests/chat-stop-task.test.ts](server/modules/websocket/tests/chat-stop-task.test.ts)
- [server/shared/interfaces.ts](server/shared/interfaces.ts)
- [src/modules/chat/composer/ModelGroupList.tsx](src/modules/chat/composer/ModelGroupList.tsx)
- [src/modules/chat/hooks/useChatRealtimeHandlers.ts](src/modules/chat/hooks/useChatRealtimeHandlers.ts)
- [src/modules/chat/tests/backgroundTasksStrip.test.tsx](src/modules/chat/tests/backgroundTasksStrip.test.tsx)
- [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx](src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx)
- [src/modules/chat/tests/composerNewChatSingleSession.test.ts](src/modules/chat/tests/composerNewChatSingleSession.test.ts)
- [src/modules/chat/transcript/BackgroundTasksStrip.tsx](src/modules/chat/transcript/BackgroundTasksStrip.tsx)
- [src/modules/chat/transcript/ProviderSelectionEmptyState.tsx](src/modules/chat/transcript/ProviderSelectionEmptyState.tsx)

</details>



This page covers the client-side realtime layer for the chat module: `useChatRealtimeHandlers`, the `kind`-keyed event switch it runs, the `seq`-based reconnect catch-up, the provider selection empty state shown before a session has messages, and how a conversation moves between provider sessions through the fork facet. Server-side transport and run lifecycle are documented in the websocket pages (2.1, 2.1.1). The hook is a thin reducer. Provider branching, navigation, and sidebar updates happen elsewhere.

Sources: `src/modules/chat/hooks/useChatRealtimeHandlers.ts:56-68`, `docs/architecture/01-websocket-transport.md:1-23`

## Realtime handler hook

`useChatRealtimeHandlers` is a React hook that takes a `subscribe` function, several refs, and callbacks, then registers one websocket listener. The arguments type defines the full contract: the active flag, the provider, the selected and current session, token-budget and permission setters, stream refs, sequence bookkeeping, activity callbacks, and the session store.

| Argument | Role |
|---|---|
| `subscribe` | Registers a listener on the shared websocket and returns an unsubscribe function |
| `lastSeqRef` | `Map<sessionId, number>` of the highest live `seq` seen per session; read when `chat.subscribe` is sent |
| `statusCheckSentAtRef` | When each session's `chat.subscribe` was last sent; guards stale idle acks |
| `onSessionProcessing` / `onSessionIdle` / `onSessionBackground` | Report activity state for a session to the parent |
| `getSessionActivity` | Reads the current activity record so the hook can tell whether a session is background-only |
| `onWebSocketReconnect` | Fired on `websocket_reconnected` |
| `requestLatestMessages` | Refetches history for a session |
| `sessionStore` | Append, truncate, and streaming-update API over transcript messages |
| `onSteerOutcome` | Settles a steered composer card with acceptance, refusal, or `delivered` |

Sources: `src/modules/chat/hooks/useChatRealtimeHandlers.ts:20-54`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:69-90`

### Stale-closure protection

The hook keeps the visible session id and `isActive` in refs, written on every render. A `chat_subscribed` ack can arrive before the effect has rebound the listener after a session switch, so the handler reads the current view from the ref instead of a closed-over value.

Pending permission requests are mirrored in a ref updated by an effect. This lets back-to-back permission events dedupe and re-arm the notification sound before React re-renders.

Sources: `src/modules/chat/hooks/useChatRealtimeHandlers.ts:91-107`

### Session id resolution

Each frame's session is `msg.sessionId` when it is a non-empty string, otherwise the active view session. The app session id is the key for everything here. The provider-native id never reaches this hook.

Sources: `src/modules/chat/hooks/useChatRealtimeHandlers.ts:118-124`, `docs/architecture/01-websocket-transport.md:39-41`

## Event kinds and dispatch

Every server-to-client chat frame carries a `kind`. The hook runs a single `switch (msg.kind)` after recording sequence progress. Frames with no `kind` are ignored.

Sequence recording runs before the switch. For any sequenced frame, the per-session high-water mark is advanced only when `seq` is greater than the stored value.

Sources: `src/modules/chat/hooks/useChatRealtimeHandlers.ts:118-134`

```mermaid
flowchart TD
  L["subscribe listener in useChatRealtimeHandlers"] --> K{"msg.kind present"}
  K -->|"no"| DROP["ignored"]
  K -->|"yes"| SEQ["advance lastSeqRef for sid when msg.seq is higher"]
  SEQ --> SW{"switch msg.kind"}
  SW -->|"websocket_reconnected"| RC["onWebSocketReconnect"]
  SW -->|"history_truncated"| TR["sessionStore.truncateAt sid anchorId"]
  SW -->|"chat_subscribed"| ACK["authoritative processing state, statusCheckSentAtRef guard"]
  SW -->|"text, tool_use, tool_result, task_status"| ST["sessionStore.appendRealtime and streaming updates"]
  SW -->|"complete"| CP["onSessionIdle or onSessionBackground via reportRemainingBackgroundWork"]
  SW -->|"protocol_error"| PE["surface request error, not a model error"]
```

The `complete` branch consults `collectRunningBackgroundTasks` over the store's messages, so a finished turn with tasks still running is reported as background work instead of idle. The diagram shows node names taken from the hook; `protocol_error` handling is described from the server's frame shape and is not part of the cut-off client switch shown here.

Sources: `src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:134-150`, `server/modules/websocket/services/chat-websocket.service.ts:136-151`

### Event kinds used by the hook

| Kind | Direction | Handling |
|---|---|---|
| `websocket_reconnected` | down | Calls `onWebSocketReconnect` |
| `history_truncated` | down | Drops superseded turns from `sessionStore` at `anchorId` so a second tab does not show a question twice |
| `chat_subscribed` | down | Ack for `chat.subscribe`; carries authoritative processing state |
| `task_status`, `tool_use`, `tool_result`, `text`, `complete` | down | Transcript and activity updates |
| `protocol_error` | down | Distinct from provider `error`; signals an invalid client request |

Protocol errors use their own `kind` so the frontend can separate "your request was invalid" from "the model run failed" without parsing text.

Sources: `src/modules/chat/hooks/useChatRealtimeHandlers.ts:135-147`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:149-150`, `server/modules/websocket/services/chat-websocket.service.ts:129-135`, `src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:88-136`

### Background work at turn end

A `complete` event does not always mean idle. The turn's launched tasks decide the outcome:

- A turn that ends with a task still running is reported as `onSessionBackground` with that task list.
- A later `task_status` with `event: 'notification'` removes the task. When the set is empty, the session goes idle and the viewed session resyncs its history.
- A turn with nothing running, or an aborted turn, goes idle directly.

Sources: `src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx:88-136`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:109-116`

## Reconnect catch-up

Catch-up is one move: the client sends `chat.subscribe` with the highest `seq` it has seen. The server replays only frames after that point, then sends an authoritative `chat_subscribed` ack.

`lastSeqRef` is documented as the value sent as `lastSeq` on every `chat.subscribe`, written on every sequenced frame. `statusCheckSentAtRef` records when each subscribe went out, so an ack from an older subscribe cannot overwrite newer state.

Server rules that this depends on:

- Every live frame has a per-run `seq` and is buffered.
- Completed runs are never replayed. Their transcript comes from REST history.
- A frame sent while the socket is closed is dropped. The client retries on a flat 3-second interval.

Sources: `src/modules/chat/hooks/useChatRealtimeHandlers.ts:31-39`, `docs/architecture/01-websocket-transport.md:45-53`

```mermaid
sequenceDiagram
  participant UI as "ChatInterface / useChatSessionState"
  participant WS as "WebSocketContext socket"
  participant H as "useChatRealtimeHandlers"
  participant SRV as "chat-websocket.service handleChatConnection"
  participant REG as "chatRunRegistry"
  UI->>WS: "chat.subscribe sessionId lastSeq"
  Note over H: "lastSeqRef.get(sid) supplies lastSeq"
  WS->>SRV: "chat.subscribe frame"
  SRV->>REG: "replay buffered frames with seq greater than lastSeq"
  REG-->>WS: "sequenced live frames"
  WS-->>H: "frames with seq"
  H->>H: "advance lastSeqRef per sid"
  SRV-->>WS: "chat_subscribed authoritative ack"
  WS-->>H: "chat_subscribed"
  H->>H: "compare with statusCheckSentAtRef, apply processing state"
  Note over WS: "socket drop: retry flat every 3 seconds"
  WS-->>UI: "websocket_reconnected then chat.subscribe again"
```

The frame shapes in this diagram are drawn from the hook's comments and the server doc. The exact server replay code sits outside the provided excerpts.

Sources: `src/modules/chat/hooks/useChatRealtimeHandlers.ts:31-39`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:38-39`, `docs/architecture/01-websocket-transport.md:45-53`, `docs/architecture/01-websocket-transport.md:60-82`, `server/modules/websocket/services/chat-websocket.service.ts:123-127`

### Where `chat.subscribe` is sent

Two places send it, per the transport doc's piece table: `ChatInterface.tsx` and `useChatSessionState.ts`. The fan-out to listeners is in `WebSocketContext.tsx`, which owns the socket and its reconnect.

Sources: `docs/architecture/01-websocket-transport.md:79-81`

### Steer outcomes

`onSteerOutcome` settles a composer card after a message is sent into a running turn. The contract covers two cases: the server's acceptance or refusal, and `delivered` with the message id for every live user message, steered or not. On the server, `steer` returns false when no turn can take the message, and the caller then sends it as an ordinary `chat.send`.

Sources: `src/modules/chat/hooks/useChatRealtimeHandlers.ts:48-53`, `server/shared/interfaces.ts:72-81`, `server/modules/websocket/services/chat-websocket.service.ts:77-93`

## Server-side frame handling that the client relies on

The `/ws` protocol is defined in `chat-websocket.service.ts`. The client sends the session id and prompt. The server resolves provider, project path, and native session id from the `sessions` row.

- `sendJson` writes only when the socket is open.
- `sendProtocolError` emits `kind: 'protocol_error'` with `code`, `error`, `sessionId`, and a timestamp.
- `readRequiredSessionId` trims the id and returns null if it is empty.
- `handleChatSend` delegates to `resolveSendTarget`, then `dispatchRun`.

Sources: `server/modules/websocket/services/chat-websocket.service.ts:123-127`, `server/modules/websocket/services/chat-websocket.service.ts:136-156`, `server/modules/websocket/services/chat-websocket.service.ts:163-175`, `server/modules/websocket/services/chat-websocket.service.ts:187-200`

Stop-task frames show the rule in tests: the provider always comes from the session row, and a missing task id or unknown session is refused with `TASK_ID_REQUIRED` or `SESSION_NOT_FOUND`. A task the runtime does not track yields `NO_SUCH_TASK`. A stop that fails yields `TASK_STOP_FAILED`.

Sources: `server/modules/websocket/tests/chat-stop-task.test.ts:87-143`

Attachment paths are checked before any runtime reads them. Only direct children of the global upload store are kept. Other paths are dropped with a warning.

Sources: `server/modules/websocket/services/chat-websocket.service.ts:34-66`

## Provider selection empty state

`ProviderSelectionEmptyState` renders in `ChatMessagesPane` when a session has no messages. It appears only when there is neither a `selectedSession` nor a `currentSessionId`. That condition is the new-chat state, before any app session id exists.

Sources: `src/modules/chat/transcript/ProviderSelectionEmptyState.tsx:84-88`, `src/modules/chat/transcript/ProviderSelectionEmptyState.tsx:185-186`

### Provider list and model groups

- `PROVIDER_META` lists `claude`, `codex`, `cursor`, and `opencode` with display vendors.
- `visibleProviderGroups` produces one `ModelGroup` per provider, using each provider's `OPTIONS` from `providerModelCatalog`.
- `customOnlyGroupNames` names the branches whose built-in models are hidden because `CUSTOM_MODELS_ONLY` is set and a custom model exists. The subtitle uses these names instead of promising built-in models.

Sources: `src/modules/chat/transcript/ProviderSelectionEmptyState.tsx:29-34`, `src/modules/chat/transcript/ProviderSelectionEmptyState.tsx:125-148`

### Picker behavior

- `modelSearchFilter` requires every whitespace-separated token to be a literal substring. This replaces cmdk's fuzzy default, which matched unrelated models.
- `setPickerOpen` clears the search on close. A leftover query would reopen with every branch expanded.
- `handleModelSelect` calls `setProvider`, writes the selected provider with `writeSelectedProvider`, calls `setProviderModel`, closes the picker, and refocuses the textarea after 100 ms.
- The Model Library opens from the picker and returns to it on close.

Sources: `src/modules/chat/transcript/ProviderSelectionEmptyState.tsx:44-48`, `src/modules/chat/transcript/ProviderSelectionEmptyState.tsx:110-122`, `src/modules/chat/transcript/ProviderSelectionEmptyState.tsx:164-183`

### Props

| Prop | Role |
|---|---|
| `provider`, `setProvider` | Current provider and its setter |
| `providerModels` | Per-provider current model map |
| `setProviderModel` | Records the pick as the provider's default and persists it |
| `providerModelCatalog`, `providerModelActions`, `providerModelsLoading` | Catalog data and actions from the providers module |
| `tasksEnabled`, `isTaskMasterInstalled`, `onShowAllTasks` | Renders `NextTaskBanner` from the task-master module |
| `setInput` | Fills the composer, for example with the next-task prompt |

Sources: `src/modules/chat/transcript/ProviderSelectionEmptyState.tsx:50-66`, `src/modules/chat/transcript/ProviderSelectionEmptyState.tsx:150-152`

### New-chat session allocation

A new chat's first message allocates a session id with `POST /api/providers/sessions`, then sends. The composer test pins two properties: repeated submits while the create is pending must allocate one session and send once, and a failed create must leave the text in place for retry.

Sources: `src/modules/chat/tests/composerNewChatSingleSession.test.ts:10-18`, `src/modules/chat/tests/composerNewChatSingleSession.test.ts:108-151`

## Conversation handoff between provider sessions

Handoff means copying a conversation prefix into a new, independently resumable provider session. The mechanism is the optional `fork` facet on `IProvider`. Its absence makes "fork session" unavailable for that provider.

`IProviderFork.forkSession` takes the native session id, the JSONL artifact path, the project path, an optional `upToAnchorId` (whole conversation when omitted), and an optional title. It returns the new native id and artifact path.

The caller inserts the database row before the filesystem watcher sees the new file. Otherwise the watcher would index it as an unrelated session.

Sources: `server/shared/interfaces.ts:99-104`, `server/shared/interfaces.ts:109-129`

```mermaid
flowchart LR
  A["IProvider.fork optional facet"] --> B["IProviderFork.forkSession"]
  B --> C["input providerSessionId jsonlPath projectPath upToAnchorId"]
  C --> D["new providerSessionId and jsonlPath"]
  D --> E["sessionsDb row inserted before watcher indexes file"]
  E --> F["new app session id in sessions table"]
  F --> G["chat.send targets new app session id"]
```

The `upToAnchorId` parameter is the transcript anchor the user chose. Its `history_truncated` counterpart on the client drops the superseded turns after an edit-and-resend, which is the in-place variant of the same prefix logic.

Sources: `server/shared/interfaces.ts:112-128`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:139-147`, `docs/architecture/01-websocket-transport.md:60-82`

The server-side `forkSession` implementations and the full handoff flow are documented in the conversation handoff page, which is not among the excerpts provided here, so the chain above is limited to the interface contract.

Sources: `server/shared/interfaces.ts:112-128`, `docs/architecture/01-websocket-transport.md:6-7`

## Provider-side background work seen by the handler

Runtimes that keep a process open past a turn expose `listBackgroundWork`, `stopBackgroundTask`, and `steer`. The chat socket gateway uses `hasBackgroundWork` after a turn ends. The Claude runtime test shows the hold: stdin stays open until the last outstanding task reports, then the process is released.

Sources: `server/shared/interfaces.ts:45-58`, `server/modules/websocket/services/chat-websocket.service.ts:88-90`, `server/modules/providers/tests/claude-runtime-hold.test.ts:84-109`, `server/modules/providers/tests/claude-runtime-hold.test.ts:140-151`

The strip above the transcript draws its chips from these records. Each running task shows a kind label, name, and progress, and its ✕ sends `chat.stop-task`. Clicking a chip calls `onReveal`, which the pane's session state uses to widen the visible window.

Sources: `src/modules/chat/transcript/BackgroundTasksStrip.tsx:18-40`, `src/modules/chat/transcript/BackgroundTasksStrip.tsx:60-98`, `src/modules/chat/transcript/BackgroundTasksStrip.tsx:106-120`, `src/modules/chat/tests/backgroundTasksStrip.test.tsx:161-176`

## Side questions

A side question runs against the session without changing its turn. Only a provider's own `askSideQuestion` answers it, so each provider answers with its own model. A provider without one gets an error outcome rather than an answer generated from Claude history.

Sources: `server/modules/providers/tests/provider-runtime-side-question.test.ts:26-32`, `server/shared/interfaces.ts:59-71`

## Sources

- `src/modules/chat/hooks/useChatRealtimeHandlers.ts`
- `src/modules/chat/transcript/ProviderSelectionEmptyState.tsx`
- `src/modules/chat/transcript/BackgroundTasksStrip.tsx`
- `src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx`
- `src/modules/chat/tests/backgroundTasksStrip.test.tsx`
- `src/modules/chat/tests/composerNewChatSingleSession.test.ts`
- `server/modules/websocket/services/chat-websocket.service.ts`
- `server/modules/websocket/tests/chat-stop-task.test.ts`
- `server/modules/providers/tests/claude-runtime-hold.test.ts`
- `server/modules/providers/tests/provider-runtime-side-question.test.ts`
- `server/shared/interfaces.ts`
- `docs/architecture/01-websocket-transport.md`

---

# Page: Scheduled and Queued Messages

# Scheduled and Queued Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/README.md](docs/architecture/README.md)
- [server/modules/database/repositories/scheduled-messages.db.ts](server/modules/database/repositories/scheduled-messages.db.ts)
- [server/modules/database/repositories/session-drafts.db.ts](server/modules/database/repositories/session-drafts.db.ts)
- [server/modules/database/tests/user-preferences.db.integration.test.ts](server/modules/database/tests/user-preferences.db.integration.test.ts)
- [server/modules/scheduled-messages/services/scheduled-message-dispatcher.service.ts](server/modules/scheduled-messages/services/scheduled-message-dispatcher.service.ts)
- [server/modules/scheduled-messages/services/scheduled-messages.service.ts](server/modules/scheduled-messages/services/scheduled-messages.service.ts)
- [server/modules/scheduled-messages/tests/scheduled-messages.test.ts](server/modules/scheduled-messages/tests/scheduled-messages.test.ts)
- [server/modules/user/tests/user.routes.test.ts](server/modules/user/tests/user.routes.test.ts)
- [server/modules/user/tests/user.service.test.ts](server/modules/user/tests/user.service.test.ts)
- [server/modules/user/user.module.ts](server/modules/user/user.module.ts)
- [server/modules/user/user.routes.ts](server/modules/user/user.routes.ts)
- [server/modules/user/user.service.ts](server/modules/user/user.service.ts)
- [server/shared/tests/read-queued-chat-message.test.ts](server/shared/tests/read-queued-chat-message.test.ts)
- [src/modules/chat/composer/useScheduledMessages.ts](src/modules/chat/composer/useScheduledMessages.ts)
- [src/modules/chat/tests/useScheduledMessagesSessionSwitch.test.tsx](src/modules/chat/tests/useScheduledMessagesSessionSwitch.test.tsx)

</details>



This page documents the implementation of the scheduled and queued messages subsystem (`server/modules/scheduled-messages` and `src/modules/chat/composer/useScheduledMessages.ts`). This architecture handles deferred time-based message execution (scheduled messages) and concurrency management for messages sent while a chat session is processing a turn or background work (queued messages).

---

## 1. Repository Semantics and Claim Architecture

The backend utilizes two core database repositories to manage un-sent messages: `scheduledMessagesDb` for absolute-time future messaging, and `sessionDraftsDb` for messages queued behind active chat turns.

### `scheduledMessagesDb` (`claimDue` and Transactional Atomicity)
The `scheduledMessagesDb` repository stores messages targeted for a future ISO timestamp (`scheduled_for`). To prevent race conditions between background timers and server restarts, claiming due messages requires strict transactional isolation.

Key methods in `server/modules/database/repositories/scheduled-messages.db.ts`:
- `scheduledMessagesDb.create(...)`: Inserts a record with status `'pending'` and returns the normalized `ScheduledMessageRow` [server/modules/database/repositories/scheduled-messages.db.ts:24-47]().
- `scheduledMessagesDb.claimDue(now, skipSessionIds)`: Executes a SQLite transaction selecting all pending rows where `scheduled_for <= nowIso`. It filters out sessions present in `skipSessionIds` (sessions currently processing a send) and marks the claimed rows as `'sent'` within the same atomic transaction block [server/modules/database/repositories/scheduled-messages.db.ts:81-108]().
- `scheduledMessagesDb.claimNextDue(sessionId, now)`: Retrieves and claims the single earliest pending message for a specific session after a previous send completes [server/modules/database/repositories/scheduled-messages.db.ts:111-128]().

### `sessionDraftsDb` (Queued Turn Records)
Messages submitted while a session's CLI runtime is busy are stored within `session_drafts.queued_message`. 

Key methods in `server/modules/database/repositories/session-drafts.db.ts`:
- `sessionDraftsDb.listQueuedMessages(sessionId)`: Fetches pending queued turns joined against active chat sessions [server/modules/database/repositories/session-drafts.db.ts:133-149]().
- `sessionDraftsDb.claimQueuedMessage(candidate)`: Atomically updates `session_drafts` to clear `queued_message = NULL` only if the `claimToken` matches, ensuring no concurrent dispatcher double-sends a queued payload [server/modules/database/repositories/session-drafts.db.ts:152-161]().
- `sessionDraftsDb.restoreQueuedMessage(candidate)`: Restores a claim lost during a race condition, automatically merging newly appended user inputs via `mergeQueuedMessages` [server/modules/database/repositories/session-drafts.db.ts:170-187]().

```mermaid
title "Repository Claim Architecture (Natural Language to Code Entity Space)"
flowchart TD
  subgraph NaturalLanguage["Concept Space"]
    Timer["Background Timer"] -->|Trigger Poll| ClaimDue["Claim Due Messages"]
    SessionEnd["Turn Settled Event"] -->|Trigger Dispatch| ClaimQueued["Claim Queued Message"]
  end

  subgraph CodeSpace["Code Entity Space"]
    ClaimDue --> SDB["scheduledMessagesDb.claimDue(now, skipSessionIds)"]
    ClaimQueued --> DDB["sessionDraftsDb.claimQueuedMessage(candidate)"]
    SDB --> Transact["SQLite Transaction Block"]
    DDB --> UpdateDraft["UPDATE session_drafts SET queued_message = NULL"]
  end
```

**Sources:**
- `server/modules/database/repositories/scheduled-messages.db.ts`
- `server/modules/database/repositories/session-drafts.db.ts`

---

## 2. Dispatcher Polling and Execution Flow

The dispatcher service (`server/modules/scheduled-messages/services/scheduled-message-dispatcher.service.ts`) runs periodic poll checks and event-driven triggers to process pending scheduled and queued messages.

### Polling Mechanics and Concurrency Guards
- `POLL_INTERVAL_MS`: Evaluated every `30_000` ms (30 seconds) as a safety net for server restarts or missed ticks [server/modules/scheduled-messages/services/scheduled-message-dispatcher.service.ts:21]().
- `sessionsSending`: A runtime `Set<string>` tracking sessions whose scheduled sends are actively transmitting. This prevents overlapping cron/timer ticks from interleaving messages on the same session [server/modules/scheduled-messages/services/scheduled-message-dispatcher.service.ts:30]().
- `isSessionBusy(sessionId, runtime)`: Determines if a session can receive a queued message by checking `chatRunRegistry.isProcessing(sessionId)`, `runtime.hasBackgroundWork(sessionId)`, or if `sessionsSending` contains the session ID [server/modules/scheduled-messages/services/scheduled-message-dispatcher.service.ts:81-85]().

```mermaid
title "Dispatcher Execution Flow (Code Entity Mapping)"
flowchart TD
  Timer["setInterval POLL_INTERVAL_MS"] --> RunPass["runDispatchPass()"]
  RunPass --> DispatchDue["dispatchDueScheduledMessages()"]
  RunPass --> DispatchQueued["dispatchQueuedMessages()"]
  
  DispatchDue --> ClaimDb["scheduledMessagesDb.claimDue()"]
  ClaimDb --> Announce["announceScheduledMessagesChanged()"]
  ClaimDb --> RunDetached["runDetachedChatTurn()"]

  DispatchQueued --> ListQ["sessionDraftsDb.listQueuedMessages()"]
  ListQ --> CheckBusy["isSessionBusy()"]
  CheckBusy -->|Idle| ClaimQ["sessionDraftsDb.claimQueuedMessage()"]
  ClaimQ --> RunDetachedQ["runDetachedChatTurn()"]
```

**Sources:**
- `server/modules/scheduled-messages/services/scheduled-message-dispatcher.service.ts`

---

## 3. Realtime Notification and Event Architecture

When scheduled messages transition states (created, claimed, sent, failed, or cancelled), the server broadcasts a lightweight notification frame to all connected clients.

### The `scheduled_messages_changed` Event
Defined in `server/modules/scheduled-messages/services/scheduled-messages.service.ts`, the `announceScheduledMessagesChanged(sessionId)` function iterates over `connectedClients` and transmits a minimal WebSocket frame [server/modules/scheduled-messages/services/scheduled-messages.service.ts:50-68]():

```json
{
  "kind": "scheduled_messages_changed",
  "sessionId": "session-uuid",
  "timestamp": "2026-03-29T12:00:00.000Z"
}
```

Design considerations for this architecture:
- **No Payload Leakage:** The broadcast frame explicitly contains only the `sessionId`. Client-side hooks refetch the full schedule list via authenticated REST endpoints (`api.scheduledMessages.list(sessionId)`), preserving per-user authorization boundaries [src/modules/chat/composer/useScheduledMessages.ts:42-47]().
- **Error resilience:** If a background send fails, `scheduledMessagesDb.markFailed` records the error reason (truncated to 500 characters) and triggers an immediate announcement banner update [server/modules/database/repositories/scheduled-messages.db.ts:130-138](), [server/modules/scheduled-messages/services/scheduled-message-dispatcher.service.ts:115-118]().

**Sources:**
- `server/modules/scheduled-messages/services/scheduled-messages.service.ts`
- `docs/architecture/README.md`

---

## 4. Frontend State Management and Hook (`useScheduledMessages`)

Frontend access to scheduled message data is centralized in the custom React hook `useScheduledMessages` (`src/modules/chat/composer/useScheduledMessages.ts`).

### Hook API and Race Condition Mitigations
The hook manages local state, asynchronous fetch queuing, and WebSocket subscriptions:
- **Session Switching Reset:** When `sessionId` changes, `renderedSessionId` validation immediately clears `scheduledMessages` arrays on render to prevent previous session banners from lingering on new workspaces [src/modules/chat/composer/useScheduledMessages.ts:56-60]().
- **Request Sequencing (`latestRequestRef`):** Every fetch increments `latestRequestRef`. If a slow network response resolves after the user has switched sessions or initiated a newer query, the stale payload is discarded [src/modules/chat/composer/useScheduledMessages.ts:40-47]().
- **WebSocket Event Binding:** Listens to `websocket_reconnected` and `scheduled_messages_changed` events matching the active `sessionId`, triggering automatic refetches [src/modules/chat/composer/useScheduledMessages.ts:74-82]().

| Hook Return Property | Type | Description |
| :--- | :--- | :--- |
| `scheduledMessages` | `ScheduledMessage[]` | Array of pending, sent, or failed scheduled messages for the active session. |
| `schedule` | `(input) => Promise<boolean>` | Submits a new scheduled message via `api.scheduledMessages.create`. |
| `cancel` | `(id) => Promise<void>` | Cancels or dismisses a scheduled/failed message via `api.scheduledMessages.cancel`. |
| `refresh` | `() => Promise<void>` | Force-refreshes the scheduled message list from the REST API. |

**Sources:**
- `src/modules/chat/composer/useScheduledMessages.ts`

---

# Page: Workspace User Interface

# Workspace User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.html](index.html)
- [public/manifest.json](public/manifest.json)
- [src/index.css](src/index.css)
- [src/modules/project-workspace/ProjectMainRegion.tsx](src/modules/project-workspace/ProjectMainRegion.tsx)
- [src/modules/project-workspace/WorkspaceMain.tsx](src/modules/project-workspace/WorkspaceMain.tsx)
- [src/modules/project-workspace/context/ProjectsStateContext.tsx](src/modules/project-workspace/context/ProjectsStateContext.tsx)
- [src/modules/project-workspace/hooks/useSessionTitleRename.ts](src/modules/project-workspace/hooks/useSessionTitleRename.ts)
- [src/modules/project-workspace/tests/projectsStateRenameSession.test.ts](src/modules/project-workspace/tests/projectsStateRenameSession.test.ts)
- [src/modules/project-workspace/tests/workspaceTitleRename.test.tsx](src/modules/project-workspace/tests/workspaceTitleRename.test.tsx)

</details>



## Purpose and Scope

This page introduces the non-chat parts of the workspace and how they fit together: project and session state, the workspace’s feature panels, and the global styling and PWA shell. It is a high-level map; implementation details are covered in the child pages linked below.

`ProjectsStateProvider` wraps project and session state for workspace consumers, while `ProjectMainRegion` passes that state into `WorkspaceMain`. The workspace composes the chat interface with file, editor, shell, source-control, task, browser, and plugin features. [src/modules/project-workspace/context/ProjectsStateContext.tsx:61-76](), [src/modules/project-workspace/ProjectMainRegion.tsx:7-28](), [src/modules/project-workspace/WorkspaceMain.tsx:3-17]()

Sources: [src/modules/project-workspace/context/ProjectsStateContext.tsx:61-76](), [src/modules/project-workspace/ProjectMainRegion.tsx:7-28](), [src/modules/project-workspace/WorkspaceMain.tsx:3-17]()

## Workspace at a Glance

The workspace brings together project/session navigation and the selected project’s main working area. `WorkspaceMain` receives the selected project, selected session, active tab, and navigation callbacks; it renders a header and feature content when a project is selected, or a loading/empty state otherwise. [src/modules/project-workspace/WorkspaceMain.tsx:19-40](), [src/modules/project-workspace/WorkspaceMain.tsx:136-168]()

### From Workspace Concepts to Code Entities

This diagram maps user-facing workspace concepts to the components and state interfaces that represent them in code.

```mermaid
flowchart LR
    User["Project and session selection"] --> Provider["ProjectsStateProvider"]
    Provider --> Hook["useProjectsState"]
    Hook --> MainContext["ProjectMainContext"]
    MainContext --> MainRegion["ProjectMainRegion"]
    MainRegion --> Workspace["WorkspaceMain"]
    Workspace --> Header["WorkspaceHeader"]
    Workspace --> Tabs["activeTab and setActiveTab"]
```

Sources: [src/modules/project-workspace/context/ProjectsStateContext.tsx:5-6](), [src/modules/project-workspace/context/ProjectsStateContext.tsx:61-76](), [src/modules/project-workspace/context/ProjectsStateContext.tsx:87-117](), [src/modules/project-workspace/ProjectMainRegion.tsx:7-28](), [src/modules/project-workspace/ProjectMainRegion.tsx:52-71](), [src/modules/project-workspace/WorkspaceMain.tsx:11-17](), [src/modules/project-workspace/WorkspaceMain.tsx:144-156]()

### From Workspace Tasks to Feature Panels

The selected project and `activeTab` determine which working surface is in use. The workspace imports the feature modules directly, including `FileTree`, `StandaloneShell`, `GitPanel`, `BrowserUsePanel`, and `EditorSidebar`; task and browser tab visibility also depends on their respective feature settings. [src/modules/project-workspace/WorkspaceMain.tsx:3-17](), [src/modules/project-workspace/WorkspaceMain.tsx:65-74]()

```mermaid
flowchart TD
    Workspace["WorkspaceMain"] --> TabState["activeTab"]
    TabState --> Chat["ChatInterface"]
    TabState --> Files["FileTree"]
    Files --> Editor["EditorSidebar"]
    TabState --> Shell["StandaloneShell"]
    TabState --> Git["GitPanel"]
    TabState --> Tasks["TaskMasterPanel"]
    TabState --> Browser["BrowserUsePanel"]
    TabState --> Plugin["PluginTabContent"]
    TaskSetting["tasksEnabled and isTaskMasterInstalled"] --> Tasks
    BrowserSetting["useBrowserUseEnabled"] --> Browser
```

Sources: [src/modules/project-workspace/WorkspaceMain.tsx:3-17](), [src/modules/project-workspace/WorkspaceMain.tsx:65-74](), [src/modules/project-workspace/WorkspaceMain.tsx:144-168]()

## Project and Session Navigation

Project and session state is exposed to workspace regions through separate contexts for sidebar, main, commands, effects, and active-session data. The main context includes the selected project and session, tab controls, project selection, refresh, and session rename operations. For navigation controls and project/session interactions, see [Project and Session Navigation](#5.1). [src/modules/project-workspace/context/ProjectsStateContext.tsx:10-59](), [src/modules/project-workspace/context/ProjectsStateContext.tsx:87-117]()

Sources: [src/modules/project-workspace/context/ProjectsStateContext.tsx:10-59](), [src/modules/project-workspace/context/ProjectsStateContext.tsx:87-117]()

## Project Workspace State

`ProjectsStateProvider` invokes `useProjectsState` and distributes selected pieces of its result through memoized contexts. `ProjectMainRegion` reads the main-state context and binds it to `WorkspaceMain`, keeping state orchestration separate from the feature-panel composition. For tabs, session resolution, event updates, and header state, see [Project Workspace State](#5.2). [src/modules/project-workspace/context/ProjectsStateContext.tsx:61-76](), [src/modules/project-workspace/context/ProjectsStateContext.tsx:78-117](), [src/modules/project-workspace/ProjectMainRegion.tsx:14-28]()

Sources: [src/modules/project-workspace/context/ProjectsStateContext.tsx:61-76](), [src/modules/project-workspace/context/ProjectsStateContext.tsx:78-117](), [src/modules/project-workspace/ProjectMainRegion.tsx:14-28]()

## File Tree and Code Editor

The file tree and editor are integrated into the project workspace: `WorkspaceMain` imports `FileTree` and `EditorSidebar`, and its file-opening callbacks can switch to the files tab or open an editor panel while preserving the current tab. For the file-tree service, editor behavior, diffs, and related tools, see [File Tree and Code Editor](#5.3). [src/modules/project-workspace/WorkspaceMain.tsx:3-4](), [src/modules/project-workspace/WorkspaceMain.tsx:13-14](), [src/modules/project-workspace/WorkspaceMain.tsx:115-130]()

Sources: [src/modules/project-workspace/WorkspaceMain.tsx:3-4](), [src/modules/project-workspace/WorkspaceMain.tsx:13-14](), [src/modules/project-workspace/WorkspaceMain.tsx:115-130]()

## Source Control: Git Panel and Worktrees

`GitPanel` is one of the feature modules available to the project workspace. The workspace also passes project-selection and project-refresh callbacks, which allow integrated features to coordinate with project state. For Git command handling, panel behavior, and worktrees, see [Source Control: Git Panel and Worktrees](#5.4). [src/modules/project-workspace/WorkspaceMain.tsx:6](), [src/modules/project-workspace/WorkspaceMain.tsx:34-36](), [src/modules/project-workspace/WorkspaceMain.tsx:52-60]()

Sources: [src/modules/project-workspace/WorkspaceMain.tsx:6](), [src/modules/project-workspace/WorkspaceMain.tsx:34-36](), [src/modules/project-workspace/WorkspaceMain.tsx:52-60]()

## Terminal and Shell Integration

The workspace imports `StandaloneShell` as a project feature alongside the file, Git, and chat panels. This page identifies its place in the workspace; PTY lifecycle and shell behavior are covered in [Terminal and Shell Integration](#5.5). [src/modules/project-workspace/WorkspaceMain.tsx:3-6]()

Sources: [src/modules/project-workspace/WorkspaceMain.tsx:3-6]()

## Browser Use Panel

The browser panel is integrated through `BrowserUsePanel` and `useBrowserUseEnabled`. `WorkspaceMain` derives whether the browser tab should be shown from that feature flag and returns to the chat tab if browser use becomes unavailable while that tab is active. For service routes and browser interactions, see [Browser Use Panel](#5.6). [src/modules/project-workspace/WorkspaceMain.tsx:8](), [src/modules/project-workspace/WorkspaceMain.tsx:65-66](), [src/modules/project-workspace/WorkspaceMain.tsx:73-74](), [src/modules/project-workspace/WorkspaceMain.tsx:102-106]()

Sources: [src/modules/project-workspace/WorkspaceMain.tsx:8](), [src/modules/project-workspace/WorkspaceMain.tsx:65-66](), [src/modules/project-workspace/WorkspaceMain.tsx:73-74](), [src/modules/project-workspace/WorkspaceMain.tsx:102-106]()

## Styling, Theming and PWA

Global styles are defined in `src/index.css`, which declares base design tokens and dark-mode overrides, plus safe-area and mobile-navigation variables. The HTML entry point references the PWA manifest and registers `/sw.js`; the manifest configures standalone display and lists application icons. For styling tokens, theming, and PWA assets, see [Styling, Theming and PWA](#5.7). [src/index.css:24-75](), [src/index.css:87-119](), [index.html:18-24](), [index.html:41-54](), [public/manifest.json:1-10](), [public/manifest.json:11-59]()

Sources: [src/index.css:24-75](), [src/index.css:87-119](), [index.html:18-24](), [index.html:41-54](), [public/manifest.json:1-10](), [public/manifest.json:11-59]()

---

# Page: Project and Session Navigation

# Project and Session Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/settings/tabs/AppearanceSettingsTab.tsx](src/modules/settings/tabs/AppearanceSettingsTab.tsx)
- [src/modules/sidebar/SessionOptions.tsx](src/modules/sidebar/SessionOptions.tsx)
- [src/modules/sidebar/Sidebar.tsx](src/modules/sidebar/Sidebar.tsx)
- [src/modules/sidebar/SidebarContent.tsx](src/modules/sidebar/SidebarContent.tsx)
- [src/modules/sidebar/SidebarProjectItem.tsx](src/modules/sidebar/SidebarProjectItem.tsx)
- [src/modules/sidebar/SidebarProjectList.tsx](src/modules/sidebar/SidebarProjectList.tsx)
- [src/modules/sidebar/SidebarRecentConversations.tsx](src/modules/sidebar/SidebarRecentConversations.tsx)
- [src/modules/sidebar/SidebarSessionItem.tsx](src/modules/sidebar/SidebarSessionItem.tsx)
- [src/modules/sidebar/hooks/useProviderSessionIdCopy.ts](src/modules/sidebar/hooks/useProviderSessionIdCopy.ts)
- [src/modules/sidebar/hooks/useSidebarController.ts](src/modules/sidebar/hooks/useSidebarController.ts)
- [src/modules/sidebar/tests/loadMoreProjectSessions.test.ts](src/modules/sidebar/tests/loadMoreProjectSessions.test.ts)
- [src/modules/sidebar/tests/mobileSessionFork.test.tsx](src/modules/sidebar/tests/mobileSessionFork.test.tsx)
- [src/modules/sidebar/tests/recentConversationRowActions.test.tsx](src/modules/sidebar/tests/recentConversationRowActions.test.tsx)
- [src/modules/sidebar/tests/recentConversationTitleSync.test.ts](src/modules/sidebar/tests/recentConversationTitleSync.test.ts)
- [src/modules/sidebar/tests/sessionBulkSelection.test.ts](src/modules/sidebar/tests/sessionBulkSelection.test.ts)
- [src/modules/sidebar/tests/sessionDoubleClickRename.test.tsx](src/modules/sidebar/tests/sessionDoubleClickRename.test.tsx)
- [src/modules/sidebar/tests/sessionRowBackgroundWork.test.tsx](src/modules/sidebar/tests/sessionRowBackgroundWork.test.tsx)
- [src/modules/sidebar/tests/sidebarRowProps.test.tsx](src/modules/sidebar/tests/sidebarRowProps.test.tsx)
- [src/modules/sidebar/utils/sidebarProjectFormatting.ts](src/modules/sidebar/utils/sidebarProjectFormatting.ts)
- [src/shared/tests/uiPreferences.test.ts](src/shared/tests/uiPreferences.test.ts)
- [src/shared/uiPreferences.ts](src/shared/uiPreferences.ts)

</details>



This page describes the Sidebar navigation surface: how `Sidebar` connects workspace state to the sidebar controller, how project and session rows present navigation and actions, and how search, recent conversations, bulk selection, renaming, and forking fit into that flow. The Sidebar receives selected project and session state and delegates navigation actions through callbacks; its controller coordinates sidebar-specific UI state and actions. [src/modules/sidebar/Sidebar.tsx:16-37]()[src/modules/sidebar/Sidebar.tsx:44-64]()[src/modules/sidebar/hooks/useSidebarController.ts:57-100]()

---

## Component Architecture

The navigation UI is split between the `Sidebar` container, `useSidebarController`, a project-list renderer, and project/session row components. `Sidebar` obtains activity membership from session-protection context, passes it to the controller, and assembles the resulting controller state and callbacks for the list. [src/modules/sidebar/Sidebar.tsx:4-14]()[src/modules/sidebar/Sidebar.tsx:71-80]()[src/modules/sidebar/Sidebar.tsx:82-169]()

### Component Hierarchy

| Component or hook | Responsibility |
|---|---|
| `Sidebar` | Receives projects and selection state, connects preferences and session-activity sets, invokes `useSidebarController`, and prepares list props. [src/modules/sidebar/Sidebar.tsx:16-37]()[src/modules/sidebar/Sidebar.tsx:71-80]()[src/modules/sidebar/Sidebar.tsx:82-169]() |
| `useSidebarController` | Coordinates expansion, rename, selection, search, recent-conversation state, and navigation actions for `Sidebar`. [src/modules/sidebar/hooks/useSidebarController.ts:57-100]()[src/modules/sidebar/Sidebar.tsx:82-169]() |
| `SidebarProjectList` | Computes the page title, renders loading/empty state or filtered projects, and resolves per-project rename and selection props. [src/modules/sidebar/SidebarProjectList.tsx:9-10]()[src/modules/sidebar/SidebarProjectList.tsx:55-70]()[src/modules/sidebar/SidebarProjectList.tsx:76-96]() |
| `SidebarProjectItem` | Renders one project row and delegates its session list to `SidebarProjectSessions`. [src/modules/sidebar/SidebarProjectItem.tsx:7-12]()[src/modules/sidebar/SidebarProjectItem.tsx:66-67]() |
| `SidebarSessionItem` | Renders one provider-tagged session row, its activity status, and its row-level actions. [src/modules/sidebar/SidebarSessionItem.tsx:8-13]()[src/modules/sidebar/SidebarSessionItem.tsx:48-73]() |

**Sources:** [src/modules/sidebar/Sidebar.tsx:4-14]()[src/modules/sidebar/Sidebar.tsx:71-169]()[src/modules/sidebar/SidebarProjectList.tsx:9-10]()[src/modules/sidebar/SidebarProjectItem.tsx:7-12]()[src/modules/sidebar/SidebarSessionItem.tsx:8-13]()

### Data Flow and State Management

`Sidebar` passes project/session selection, activity sets, loading state, and navigation callbacks into `useSidebarController`. The controller returns presentation state and operations; `Sidebar` forwards those values to its project-list props. The controller’s state includes expansion, search mode/results, recent conversations, pending deletion, and bulk session selection. [src/modules/sidebar/Sidebar.tsx:82-169]()

Project expansion is represented as a `Set<string>`. When the user preference `keepProjectsExpanded` is enabled, the controller reads and writes the `cloudcli-expanded-projects` browser-local storage key; when the preference transitions off, it may reduce the expanded set to one project. [src/modules/sidebar/hooks/useSidebarController.ts:20-32]()[src/modules/sidebar/hooks/useSidebarController.ts:102-136]() The preference is supplied by `useUiPreferences` in `Sidebar`. [src/modules/sidebar/Sidebar.tsx:6-7]()[src/modules/sidebar/Sidebar.tsx:71-73]()[src/modules/sidebar/Sidebar.tsx:150-169]()

**Diagram: Sidebar controller data flow**

```mermaid
flowchart TD
    Parent["Workspace parent"]
    Sidebar["Sidebar"]
    Busy["useBusySessionIdSet"]
    Background["useBackgroundSessionIdSet"]
    Controller["useSidebarController"]
    List["SidebarProjectList"]
    ProjectRow["SidebarProjectItem"]
    SessionList["SidebarProjectSessions"]
    SessionRow["SidebarSessionItem"]
    Preferences["useUiPreferences"]
    Storage["localStorage: cloudcli-expanded-projects"]

    Parent -->|"projects and selected state"| Sidebar
    Busy -->|"activeSessions"| Sidebar
    Background -->|"backgroundSessionIds"| Sidebar
    Preferences -->|"keepProjectsExpanded"| Sidebar
    Sidebar -->|"controller arguments"| Controller
    Controller -->|"state and action callbacks"| Sidebar
    Sidebar -->|"SidebarProjectListProps"| List
    List -->|"projectId-keyed rows"| ProjectRow
    ProjectRow -->|"expanded session list"| SessionList
    SessionList -->|"session row props"| SessionRow
    Controller <-->|"expansion persistence"| Storage
```

Sources: [src/modules/sidebar/Sidebar.tsx:16-37]()[src/modules/sidebar/Sidebar.tsx:71-80]()[src/modules/sidebar/Sidebar.tsx:82-169]()[src/modules/sidebar/hooks/useSidebarController.ts:20-32]()[src/modules/sidebar/hooks/useSidebarController.ts:102-136]()[src/modules/sidebar/SidebarProjectList.tsx:76-108]()[src/modules/sidebar/SidebarProjectItem.tsx:7-12]()

**Diagram: User navigation concepts mapped to code entities**

```mermaid
flowchart LR
    User["User selects a project or session"]
    ProjectSelection["onProjectSelect"]
    SessionSelection["onSessionSelect"]
    Controller["handleSessionClick"]
    Sidebar["Sidebar"]
    ProjectRow["SidebarProjectItem"]
    SessionRow["SidebarSessionItem"]
    ProjectList["SidebarProjectList"]

    User --> ProjectRow
    User --> SessionRow
    ProjectRow -->|"projectId"| ProjectSelection
    SessionRow -->|"session and project name"| SessionSelection
    ProjectSelection --> Sidebar
    SessionSelection --> Controller
    Controller -->|"selected session callback"| Sidebar
    Sidebar --> ProjectList
```

Sources: [src/modules/sidebar/Sidebar.tsx:16-28]()[src/modules/sidebar/Sidebar.tsx:82-169]()[src/modules/sidebar/Sidebar.tsx:111-116]()[src/modules/sidebar/SidebarProjectItem.tsx:33-40]()[src/modules/sidebar/SidebarSessionItem.tsx:30-33]()[src/modules/sidebar/SidebarSessionItem.tsx:102-107]()

### Row Identity and Rendering

Project rows use the database-assigned `projectId` for their React key and for resolving project-specific state. The list resolves active rename and bulk-selection state before rendering each row, so unrelated project rows receive `null` for those project-scoped values. [src/modules/sidebar/SidebarProjectList.tsx:76-105]()

`SidebarProjectItem` is memoized and receives project state and action callbacks; `SidebarSessionItem` is likewise memoized. Session rows derive a view model using `createSessionViewModel`, determine selection by session ID, and format a compact age for display. [src/modules/sidebar/SidebarProjectItem.tsx:1-12]()[src/modules/sidebar/SidebarSessionItem.tsx:1-13]()[src/modules/sidebar/SidebarSessionItem.tsx:74-77]() The row-props tests specifically check that a rename changes props on the owning row without changing the other project row’s props. [src/modules/sidebar/tests/sidebarRowProps.test.tsx:148-165]()[src/modules/sidebar/tests/sidebarRowProps.test.tsx:167-183]()

**Sources:** [src/modules/sidebar/SidebarProjectList.tsx:76-105]()[src/modules/sidebar/SidebarProjectItem.tsx:1-12]()[src/modules/sidebar/SidebarSessionItem.tsx:1-13]()[src/modules/sidebar/SidebarSessionItem.tsx:74-77]()[src/modules/sidebar/tests/sidebarRowProps.test.tsx:148-183]()

---

## Project and Session Discovery

### Project Rows and Session Lists

`SidebarProjectList` renders a loading/empty state when projects cannot be shown; otherwise, it maps `filteredProjects` into `SidebarProjectItem` rows. The key and project-scoped state lookups use `project.projectId`. [src/modules/sidebar/SidebarProjectList.tsx:55-70]()[src/modules/sidebar/SidebarProjectList.tsx:76-108]()

A project row receives session data and pagination-related props, including `initialSessionsLoaded`, `isLoadingMoreSessions`, and `onLoadMoreSessions`. It also receives provider/session activity sets and action handlers for selection, rename, archive, delete, and fork. [src/modules/sidebar/SidebarProjectItem.tsx:13-59]()

The session-row API accepts a `SessionWithProvider`, and the row uses `session.__provider` to derive a provider label and to pass the provider to rename handling. The provided code establishes that the sidebar renders provider-tagged sessions; it does not specify the backend discovery mechanism for each provider. [src/modules/sidebar/SidebarSessionItem.tsx:8-13]()[src/modules/sidebar/SidebarSessionItem.tsx:89-95]()[src/modules/sidebar/SidebarSessionItem.tsx:109-111]()

**Sources:** [src/modules/sidebar/SidebarProjectList.tsx:55-70]()[src/modules/sidebar/SidebarProjectList.tsx:76-108]()[src/modules/sidebar/SidebarProjectItem.tsx:13-59]()[src/modules/sidebar/SidebarSessionItem.tsx:8-13]()[src/modules/sidebar/SidebarSessionItem.tsx:89-95]()

### Sorting and Project Expansion

The controller initializes project sort order as `name` and imports `filterProjects` and `sortProjects` from `sidebarProjectFormatting`. It also imports helpers for reading the project sort order and legacy starred-project IDs. [src/modules/sidebar/hooks/useSidebarController.ts:8-17]()[src/modules/sidebar/hooks/useSidebarController.ts:143-147]() The settings UI exposes `name` and `date` as the project-sorting options and provides the `keepProjectsExpanded` toggle. [src/modules/settings/tabs/AppearanceSettingsTab.tsx:65-80]()[src/modules/settings/tabs/AppearanceSettingsTab.tsx:83-95]()

Expansion is browser-local and keyed by `cloudcli-expanded-projects`; it is restored only when `keepProjectsExpanded` is enabled. [src/modules/sidebar/hooks/useSidebarController.ts:20-32]()[src/modules/sidebar/hooks/useSidebarController.ts:102-136]() Project identity remains `projectId` based in the project row and project-list keying, including after project renames. [src/modules/sidebar/SidebarProjectItem.tsx:111-115]()[src/modules/sidebar/SidebarProjectList.tsx:94-105]()

**Sources:** [src/modules/sidebar/hooks/useSidebarController.ts:8-17]()[src/modules/sidebar/hooks/useSidebarController.ts:143-147]()[src/modules/settings/tabs/AppearanceSettingsTab.tsx:65-95]()[src/modules/sidebar/SidebarProjectItem.tsx:111-115]()[src/modules/sidebar/SidebarProjectList.tsx:94-105]()

---

## Search Implementation

`Sidebar` exposes controller state and operations for search mode, search filter, conversation results, progress, and recent conversations to the rest of the sidebar UI. [src/modules/sidebar/Sidebar.tsx:82-150]() The controller defines payload shapes for archived sessions, archived projects, and recent conversations; recent-conversation payloads include conversation rows, totals, and a `hasMore` flag. [src/modules/sidebar/hooks/useSidebarController.ts:34-55]()

The available code supports the following distinctions without assuming undocumented search transport details:

### 1. Project Filtering

`SidebarProjectList` receives both `projects` and `filteredProjects`, and renders the latter. `filterProjects` and `sortProjects` are imported by the controller from `sidebarProjectFormatting`. [src/modules/sidebar/SidebarProjectList.tsx:10-17]()[src/modules/sidebar/SidebarProjectList.tsx:70-77]()[src/modules/sidebar/hooks/useSidebarController.ts:8-12]()

### 2. Conversation Search and Recent Conversations

The controller exposes `searchMode`, `conversationResults`, `isSearching`, `searchProgress`, and `clearConversationResults` through `Sidebar`. It also exposes recent-conversation rows, totals, pagination state, loading/error state, reload, and load-more operations. [src/modules/sidebar/Sidebar.tsx:90-113]()[src/modules/sidebar/Sidebar.tsx:137-150]()

The recent-conversation API payload shape is declared with `conversations`, `total`, and `hasMore`. [src/modules/sidebar/hooks/useSidebarController.ts:48-55]() A test verifies that opening the Conversations mode loads rows and that a session title updated in `projects` is folded into the matching recent-conversation row without another fetch. [src/modules/sidebar/tests/recentConversationTitleSync.test.ts:69-77]()[src/modules/sidebar/tests/recentConversationTitleSync.test.ts:95-106]()

### 3. Archived Projects and Sessions

The controller exposes archived project/session state and archived-session loading state to `Sidebar`; it also exposes operations to open or restore archived items. [src/modules/sidebar/Sidebar.tsx:101-105]()[src/modules/sidebar/Sidebar.tsx:137-140]() The API payload types declare the archived list fields as `projects` and `sessions`. [src/modules/sidebar/hooks/useSidebarController.ts:34-46]()

**Diagram: Search and conversation state mapped to code entities**

```mermaid
flowchart TD
    User["User changes sidebar search or conversation mode"]
    Sidebar["Sidebar"]
    Controller["useSidebarController"]
    SearchMode["searchMode"]
    SearchFilter["searchFilter"]
    ConversationResults["conversationResults"]
    SearchProgress["searchProgress"]
    RecentRows["recentConversations"]
    RecentApi["api.recentConversations"]
    Projects["projects"]
    Filtered["filteredProjects"]
    ProjectList["SidebarProjectList"]

    User --> Sidebar
    Sidebar --> Controller
    Controller --> SearchMode
    Controller --> SearchFilter
    Controller --> ConversationResults
    Controller --> SearchProgress
    Controller --> RecentRows
    RecentApi -->|"conversation payload"| RecentRows
    Projects --> Controller
    Controller --> Filtered
    Filtered --> ProjectList
```

Sources: [src/modules/sidebar/Sidebar.tsx:82-150]()[src/modules/sidebar/hooks/useSidebarController.ts:48-55]()[src/modules/sidebar/SidebarProjectList.tsx:10-17]()[src/modules/sidebar/SidebarProjectList.tsx:70-77]()[src/modules/sidebar/tests/recentConversationTitleSync.test.ts:18-26]()

---

## Project Creation Wizard

The Sidebar controller tracks `showNewProject`, and `Sidebar` exposes the corresponding state setter to its content layer. When project creation completes, `Sidebar` calls `paletteOps.refreshProjects()` to refresh the project list. [src/modules/sidebar/hooks/useSidebarController.ts:139-143]()[src/modules/sidebar/Sidebar.tsx:82-150]()[src/modules/sidebar/Sidebar.tsx:180-182]()

The provided files do not include the wizard component or its backend route implementation, so this page does not infer its form fields, validation rules, or server-side path-safety behavior.

**Diagram: Project-creation state and refresh path**

```mermaid
flowchart LR
    CreateAction["Sidebar create-project action"]
    Sidebar["Sidebar"]
    Controller["useSidebarController"]
    ShowNewProject["showNewProject"]
    Wizard["Project creation UI"]
    Created["Project created"]
    Refresh["paletteOps.refreshProjects"]
    ProjectData["projects"]

    CreateAction --> Sidebar
    Sidebar --> Controller
    Controller --> ShowNewProject
    ShowNewProject --> Wizard
    Wizard --> Created
    Created --> Refresh
    Refresh --> ProjectData
```

Sources: [src/modules/sidebar/hooks/useSidebarController.ts:139-143]()[src/modules/sidebar/Sidebar.tsx:82-150]()[src/modules/sidebar/Sidebar.tsx:180-182]()

---

## Bulk Selection, Rename, Fork, and Row Actions

### Bulk Session Selection

Bulk-selection state is held by the controller as one `SidebarSessionSelection` value, containing the project scope and selected session IDs. The controller’s comments explain that this keeps a bulk delete from spanning projects. [src/modules/sidebar/hooks/useSidebarController.ts:153-157]() The project list passes a selection set only to the project whose `projectId` matches the selection’s `projectId`; other project rows receive `null`. [src/modules/sidebar/SidebarProjectList.tsx:88-93]()

In `SidebarSessionItem`, selection mode turns the row into a checkbox-style action and hides the usual options path. A row is selectable only when it is not processing; Space and Enter toggle selection for selectable rows. [src/modules/sidebar/SidebarSessionItem.tsx:117-142]()[src/modules/sidebar/SidebarSessionItem.tsx:123-131]() The bulk-selection tests cover the list’s Select action and the rule that running sessions cannot be selected. [src/modules/sidebar/tests/sessionBulkSelection.test.ts:159-173]()[src/modules/sidebar/tests/sessionBulkSelection.test.ts:9-15]()

### Rename

The controller stores a single active rename, represented as `ActiveSidebarRename | null`, so a project and a session are not simultaneously being renamed. [src/modules/sidebar/hooks/useSidebarController.ts:139-142]() `SidebarProjectList` resolves the rename target per project, distinguishing `target: 'project'` from `target: 'session'`. [src/modules/sidebar/SidebarProjectList.tsx:76-87]()

Project rename callbacks use the project’s `projectId`. Session rename callbacks receive the project identifier, session ID, draft summary, and provider. [src/modules/sidebar/SidebarProjectItem.tsx:33-40]()[src/modules/sidebar/SidebarSessionItem.tsx:28-31]()[src/modules/sidebar/SidebarSessionItem.tsx:109-111]() The Sidebar bridges these row callbacks to controller operations through stable callback wrappers. [src/modules/sidebar/Sidebar.tsx:184-195]()

### Fork

Fork controls are conditional: `SidebarSessionItem` requires both a supplied `onForkSession` handler and provider support from `useSessionForkingProviders`, and it disallows forking a processing session. [src/modules/sidebar/SidebarSessionItem.tsx:97-100]() The provider capability is checked using the row’s `session.__provider`; the mobile fork tests verify that supported providers can fork while unsupported, absent, or processing providers cannot. [src/modules/sidebar/SidebarSessionItem.tsx:97-100]()[src/modules/sidebar/tests/mobileSessionFork.test.tsx:89-97]()[src/modules/sidebar/tests/mobileSessionFork.test.tsx:142-167]()

### Activity and Destructive Actions

A session row prioritizes its status indicator as attention required, background work, or recent activity. Background work replaces the recent-activity indicator, while a processing session uses a spinner instead of the dot. [src/modules/sidebar/SidebarSessionItem.tsx:79-88]() The row’s selectable state and destructive-action behavior are tied to `isProcessing`; the tests distinguish background work from a response in flight. [src/modules/sidebar/SidebarSessionItem.tsx:117-120]()[src/modules/sidebar/tests/sessionRowBackgroundWork.test.tsx:70-92]()

**Sources:** [src/modules/sidebar/hooks/useSidebarController.ts:139-157]()[src/modules/sidebar/SidebarProjectList.tsx:76-93]()[src/modules/sidebar/SidebarProjectItem.tsx:33-40]()[src/modules/sidebar/SidebarSessionItem.tsx:28-31]()[src/modules/sidebar/SidebarSessionItem.tsx:79-100]()[src/modules/sidebar/SidebarSessionItem.tsx:109-142]()[src/modules/sidebar/Sidebar.tsx:184-195]()[src/modules/sidebar/tests/sessionBulkSelection.test.ts:9-15]()[src/modules/sidebar/tests/sessionBulkSelection.test.ts:159-173]()[src/modules/sidebar/tests/mobileSessionFork.test.tsx:89-97]()[src/modules/sidebar/tests/mobileSessionFork.test.tsx:142-167]()[src/modules/sidebar/tests/sessionRowBackgroundWork.test.tsx:70-92]()

---

## Responsive Behavior and Mobile Optimization

The sidebar uses `useCompactSidebar` in both project and session rows to select compact-layout behavior. Session rows also maintain mobile options-sheet state and synchronize it with the options component; mobile rename is started with the owning project ID and session ID. [src/modules/sidebar/SidebarProjectItem.tsx:11-12]()[src/modules/sidebar/SidebarProjectItem.tsx:142-142]()[src/modules/sidebar/SidebarSessionItem.tsx:11-13]()[src/modules/sidebar/SidebarSessionItem.tsx:74-78]()[src/modules/sidebar/SidebarSessionItem.tsx:144-154]()

| Concern | Implementation |
|---|---|
| Compact layout | `useCompactSidebar` is used by `SidebarProjectItem` and `SidebarSessionItem`. [src/modules/sidebar/SidebarProjectItem.tsx:11-12]()[src/modules/sidebar/SidebarSessionItem.tsx:11-13]() |
| Mobile session options | `SidebarSessionItem` keeps `isMobileOptionsOpen` state and updates the options-open state when the sheet opens or closes. [src/modules/sidebar/SidebarSessionItem.tsx:74-78]()[src/modules/sidebar/SidebarSessionItem.tsx:144-149]() |
| Mobile session selection | Selecting a mobile session first invokes project selection, then session selection with the project ID. [src/modules/sidebar/SidebarSessionItem.tsx:102-107]() |
| Rename input visibility | The project row scrolls its mobile rename input into view and listens for visual viewport resize while editing. [src/modules/sidebar/SidebarProjectItem.tsx:118-140]() |
| Session activity | Attention, background work, recent activity, and processing are represented distinctly in the session row. [src/modules/sidebar/SidebarSessionItem.tsx:79-88]() |

**Sources:** [src/modules/sidebar/SidebarProjectItem.tsx:11-12]()[src/modules/sidebar/SidebarProjectItem.tsx:118-142]()[src/modules/sidebar/SidebarSessionItem.tsx:11-13]()[src/modules/sidebar/SidebarSessionItem.tsx:74-88]()[src/modules/sidebar/SidebarSessionItem.tsx:102-107]()[src/modules/sidebar/SidebarSessionItem.tsx:144-154]()

---

## Localization (i18n)

`Sidebar` obtains translations from the `sidebar` and `common` namespaces using `useTranslation`. It passes the translation function into `useSidebarController` and into the project-list props, allowing row and controller messages to use the shared translation interface. [src/modules/sidebar/Sidebar.tsx:1-2]()[src/modules/sidebar/Sidebar.tsx:65-66]()[src/modules/sidebar/Sidebar.tsx:150-169]()

`SidebarSessionItem` uses `t` for attention, background-work, and active-session indicator labels, and uses `createSessionViewModel` and `formatCompactAge` for session presentation. [src/modules/sidebar/SidebarSessionItem.tsx:74-88]()

**Sources:** [src/modules/sidebar/Sidebar.tsx:1-2]()[src/modules/sidebar/Sidebar.tsx:65-66]()[src/modules/sidebar/Sidebar.tsx:150-169]()[src/modules/sidebar/SidebarSessionItem.tsx:74-88]()

---

# Page: Project Workspace State

# Project Workspace State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/shared/types.ts](server/shared/types.ts)
- [src/modules/i18n/locales/cs/common.json](src/modules/i18n/locales/cs/common.json)
- [src/modules/i18n/locales/en/common.json](src/modules/i18n/locales/en/common.json)
- [src/modules/i18n/locales/es/common.json](src/modules/i18n/locales/es/common.json)
- [src/modules/project-workspace/ProjectMainRegion.tsx](src/modules/project-workspace/ProjectMainRegion.tsx)
- [src/modules/project-workspace/WorkspaceHeader.tsx](src/modules/project-workspace/WorkspaceHeader.tsx)
- [src/modules/project-workspace/WorkspaceMain.tsx](src/modules/project-workspace/WorkspaceMain.tsx)
- [src/modules/project-workspace/WorkspaceTitle.tsx](src/modules/project-workspace/WorkspaceTitle.tsx)
- [src/modules/project-workspace/context/ProjectsStateContext.tsx](src/modules/project-workspace/context/ProjectsStateContext.tsx)
- [src/modules/project-workspace/hooks/useProjectsState.ts](src/modules/project-workspace/hooks/useProjectsState.ts)
- [src/modules/project-workspace/hooks/useSessionTitleRename.ts](src/modules/project-workspace/hooks/useSessionTitleRename.ts)
- [src/modules/project-workspace/tests/projectsStateRenameSession.test.ts](src/modules/project-workspace/tests/projectsStateRenameSession.test.ts)
- [src/modules/project-workspace/tests/workspaceTitleRename.test.tsx](src/modules/project-workspace/tests/workspaceTitleRename.test.tsx)
- [src/shared/types.ts](src/shared/types.ts)

</details>



## Purpose and Scope
This document details the architecture and implementation of the Project Workspace State management subsystem in CloudCLI (`claudecodeui`). It covers project and session orchestration via the `useProjectsState` hook [src/modules/project-workspace/hooks/useProjectsState.ts:1](), real-time updates through `session_upserted` socket deltas [src/modules/project-workspace/hooks/useProjectsState.ts:32](), workspace tab navigation (`AppTab`) [src/shared/types.ts:72](), deep-linked session resolution for direct URLs, and inline workspace title renaming via `useSessionTitleRename` [src/modules/project-workspace/hooks/useSessionTitleRename.ts:41]().

---

## 1. Orchestration via `useProjectsState` and Context Providers

The core state engine for the workspace is driven by `useProjectsState` [src/modules/project-workspace/hooks/useProjectsState.ts:1]() and exposed across component trees using fine-grained React context providers in `ProjectsStateContext.tsx` [src/modules/project-workspace/context/ProjectsStateContext.tsx:62](). 

### Architecture and State Flow

```mermaid
graph TD
    A["ProjectWorkspaceRoute"] -->|"(sessionId, navigate, subscribe)"| B["ProjectsStateProvider"]
    B -->|"(calls)"| C["useProjectsState"]
    C -->|"(fetches)"| D["REST API /api/projects"]
    C -->|"(subscribes)"| E["WebSocket Event Stream"]
    C -->|"(provides contexts)"| F["ProjectSidebarContext"]
    C -->|"(provides contexts)"| G["ProjectMainContext"]
    C -->|"(provides contexts)"| H["ProjectCommandContext"]
    C -->|"(provides contexts)"| I["ProjectEffectsContext"]
    C -->|"(provides contexts)"| J["ProjectActiveSessionContext"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
    style J fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [src/modules/project-workspace/hooks/useProjectsState.ts:1](), [src/modules/project-workspace/context/ProjectsStateContext.tsx:62]() *

The `ProjectsStateProvider` wraps `useProjectsState` and splits its return value into memoized contexts to prevent unnecessary re-renders across isolated UI subtrees:
- `ProjectSidebarState`: Manages sidebar open state and sharing props [src/modules/project-workspace/context/ProjectsStateContext.tsx:10]()
- `ProjectMainState`: Exposes `selectedProject`, `selectedSession`, active tabs, and session manipulation actions [src/modules/project-workspace/context/ProjectsStateContext.tsx:15]()
- `ProjectCommandState`: Supplies project selection and command handlers [src/modules/project-workspace/context/ProjectsStateContext.tsx:32]()
- `ProjectEffectsState`: Houses side-effect triggers like refresh and settings navigation [src/modules/project-workspace/context/ProjectsStateContext.tsx:37]()
- `ProjectActiveSessionState`: Tracks the active session ID [src/modules/project-workspace/context/ProjectsStateContext.tsx:42]()

---

## 2. Real-time Updates and `session_upserted` Deltas

Rather than pushing full project-list snapshots over WebSocket connections when project state changes, the backend broadcasts granular deltas with the event kind `session_upserted` [src/modules/project-workspace/hooks/useProjectsState.ts:32]().

### Delta Processing Flow

```mermaid
graph TD
    A["WebSocket Server"] -->|"ServerEvent (kind: session_upserted)"| B["useProjectsState subscription listener"]
    B --> C["Extract SessionUpsertedEvent"]
    C --> D{"Match existing project?"}
    D -->|Yes| E["Upsert session in place & update metadata"]
    D -->|No| F["Fetch or insert project entity into list"]
    E --> G["Update React state (setProjects)"]
    F --> G

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [src/modules/project-workspace/hooks/useProjectsState.ts:32]*

The `SessionUpsertedEvent` payload schema is defined as:
```typescript
type SessionUpsertedEvent = ServerEvent & {
  sessionId: string;
  providerSessionId?: string | null;
  provider: LLMProvider;
  session: ProjectSession;
  project: {
    projectId: string;
    path: string;
    fullPath: string;
    displayName: string;
    isStarred: boolean;
  } | null;
};
```
*Sources: [src/modules/project-workspace/hooks/useProjectsState.ts:32-44]() *

---

## 3. Tabs and Workspace Navigation (`AppTab`)

The workspace navigation model defines explicit pane view states via the `AppTab` type [src/shared/types.ts:72]().

| Tab Identifier | Description | Rendering Component |
| -------------- | ----------- | ------------------- |
| `chat` | Active LLM chat session and conversation transcript | `ChatInterface` [src/modules/chat/index.ts]() |
| `files` | Project file tree explorer and code editor sidebar | `FileTree` [src/modules/file-tree/index.ts]() |
| `shell` | Standalone interactive PTY terminal | `StandaloneShell` [src/modules/standalone-shell/index.ts]() |
| `git` | Source control management, diffs, and worktrees | `GitPanel` [src/modules/git-panel/index.ts]() |
| `tasks` | TaskMaster workflow dashboard | `TaskMasterPanel` [src/modules/task-master/index.ts]() |
| `browser` | Browser automation panel | `BrowserUsePanel` [src/modules/browser-use/index.ts]() |
| `plugin:${string}` | Dynamically loaded extension panels | `PluginTabContent` [src/modules/plugins/index.ts]() |

*Sources: [src/shared/types.ts:72](), [src/modules/project-workspace/WorkspaceMain.tsx:43-168]()*

`WorkspaceHeader.tsx` manages overflow scrolling for tabs using `ResizeObserver` and wheel event normalization, exposing scroll buttons (`ChevronLeft`, `ChevronRight`) when tab contents exceed available width [src/modules/project-workspace/WorkspaceHeader.tsx:43-156]().

---

## 4. Deep-Linked Session Resolution

When users load a deep link pointing directly to a specific session (e.g. `/session/<id>`), `useProjectsState` checks whether the target session is already present within the loaded projects list. If missing, it queries the backend resolver endpoint:

```typescript
type SessionDetailsApiPayload = {
  data?: {
    sessionId?: string;
    provider?: string;
    summary?: string;
    createdAt?: string | null;
    lastActivity?: string | null;
    project?: {
      projectId?: string;
      path?: string;
      fullPath?: string;
      displayName?: string;
      isStarred?: boolean;
    } | null;
  };
};
```
*Sources: [src/modules/project-workspace/hooks/useProjectsState.ts:58-77]() *

Once fetched from `GET /api/providers/sessions/:sessionId`, the owning project and session are injected into client state, enabling direct deep-linking without requiring a full initial scan of all filesystem workspaces.

---

## 5. Workspace Header and Title Rename

The workspace title area (`WorkspaceTitle.tsx`) displays the active session name or tab header alongside provider icons [src/modules/project-workspace/WorkspaceTitle.tsx:47-134](). 

### Inline Session Title Renaming Flow

Users can double-click session titles in the header to rename them in place, mirroring functionality found in the sidebar. This flow is orchestrated by `useSessionTitleRename.ts`:

```mermaid
graph TD
    A["User Double-Clicks Title"] -->|"(startEditing)"| B["Input Element Rendered"]
    B --> C["User types new title & presses Enter"]
    C -->|"(handleInputKeyDown)"| D["saveDraft() executed"]
    D --> E["Call onRenameSession(sessionId, trimmed)"]
    E -->|Success| F["State updated / Input closed"]
    E -->|Failure/Refusal| G["Alert error message"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: [src/modules/project-workspace/WorkspaceTitle.tsx:108-112](), [src/modules/project-workspace/hooks/useSessionTitleRename.ts:41-137]() *

- **Activation**: Triggered via `onDoubleClick` on the title header element [src/modules/project-workspace/WorkspaceTitle.tsx:110]().
- **Keyboard Navigation**: Pressing `Enter` commits the change (provided IME composition is inactive), while `Escape` or clicking away (`onBlur`) cancels the draft without mutating state [src/modules/project-workspace/hooks/useSessionTitleRename.ts:80-125]().

---

## Sources
- [src/shared/types.ts]()
- [server/shared/types.ts]()
- [src/modules/project-workspace/hooks/useProjectsState.ts]()
- [src/modules/project-workspace/WorkspaceTitle.tsx]()
- [src/modules/project-workspace/WorkspaceHeader.tsx]()
- [src/modules/project-workspace/WorkspaceMain.tsx]()
- [src/modules/project-workspace/context/ProjectsStateContext.tsx]()
- [src/modules/project-workspace/hooks/useSessionTitleRename.ts]()
- [src/modules/project-workspace/ProjectMainRegion.tsx]()

---

# Page: File Tree and Code Editor

# File Tree and Code Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/viewHost.js](electron/viewHost.js)
- [server/modules/file-tree/file-tree.service.ts](server/modules/file-tree/file-tree.service.ts)
- [server/modules/file-tree/tests/file-tree.service.test.ts](server/modules/file-tree/tests/file-tree.service.test.ts)
- [src/modules/chat/tests/fileReferenceLinks.test.tsx](src/modules/chat/tests/fileReferenceLinks.test.tsx)
- [src/modules/code-editor/CodeEditor.tsx](src/modules/code-editor/CodeEditor.tsx)
- [src/modules/code-editor/CodeEditorBinaryFile.tsx](src/modules/code-editor/CodeEditorBinaryFile.tsx)
- [src/modules/code-editor/CodeEditorHeader.tsx](src/modules/code-editor/CodeEditorHeader.tsx)
- [src/modules/code-editor/CodeEditorSurface.tsx](src/modules/code-editor/CodeEditorSurface.tsx)
- [src/modules/code-editor/EditorSidebar.tsx](src/modules/code-editor/EditorSidebar.tsx)
- [src/modules/code-editor/hooks/useCodeEditorDocument.ts](src/modules/code-editor/hooks/useCodeEditorDocument.ts)
- [src/modules/code-editor/hooks/useEditorKeyboardShortcuts.ts](src/modules/code-editor/hooks/useEditorKeyboardShortcuts.ts)
- [src/modules/code-editor/hooks/useEditorSidebar.ts](src/modules/code-editor/hooks/useEditorSidebar.ts)
- [src/modules/code-editor/tests/binaryFileDownload.test.tsx](src/modules/code-editor/tests/binaryFileDownload.test.tsx)
- [src/modules/code-editor/tests/editorLayoutSwitch.test.tsx](src/modules/code-editor/tests/editorLayoutSwitch.test.tsx)
- [src/modules/code-editor/tests/editorLineNavigation.test.tsx](src/modules/code-editor/tests/editorLineNavigation.test.tsx)
- [src/modules/code-editor/tests/unsavedChangesGuard.test.tsx](src/modules/code-editor/tests/unsavedChangesGuard.test.tsx)
- [src/modules/command-palette/context/PaletteOpsContext.tsx](src/modules/command-palette/context/PaletteOpsContext.tsx)
- [src/modules/file-tree/FileTree.tsx](src/modules/file-tree/FileTree.tsx)
- [src/modules/file-tree/hooks/useFileTreeOperations.ts](src/modules/file-tree/hooks/useFileTreeOperations.ts)
- [src/modules/file-tree/tests/copyPathToast.test.ts](src/modules/file-tree/tests/copyPathToast.test.ts)
- [src/modules/i18n/locales/de/codeEditor.json](src/modules/i18n/locales/de/codeEditor.json)
- [src/modules/i18n/locales/en/codeEditor.json](src/modules/i18n/locales/en/codeEditor.json)
- [src/shared/utils.ts](src/shared/utils.ts)

</details>



## Purpose and Scope
This page documents the file management and code editing subsystems of CloudCLI. It covers the backend `file-tree` service (`server/modules/file-tree/file-tree.service.ts`), frontend file tree operations (`src/modules/file-tree/hooks/useFileTreeOperations.ts`), the `CodeEditor` component powered by CodeMirror, document state synchronization (`useCodeEditorDocument.ts`), editor sidebar state (`useEditorSidebar.ts`), binary file handling, and clipboard integrations.

---

## Backend File Tree Service
The file tree backend service is initialized via `createFileTreeService` in `server/modules/file-tree/file-tree.service.ts`. It provides secure filesystem traversal restricted to project roots, applies hard exclusions, and respects `.gitignore` rules.

### Exclusions and Gitignore Integration
The service defines strict traversal boundaries using two levels of exclusions:
1. `HARD_EXCLUDED_DIRECTORY_NAMES`: Always skipped to prevent deep traversal into version control or dependency directories (`node_modules`, `.git`, `.svn`, `.hg`) [server/modules/file-tree/file-tree.service.ts:19-21]().
2. `IGNORED_DIRECTORY_NAMES`: Broader build artifacts and caches (`dist`, `build`, `.next`, `venv`, etc.) that can be filtered out [server/modules/file-tree/file-tree.service.ts:23-29]().

Gitignore evaluation uses the `ignore` library [server/modules/file-tree/file-tree.service.ts:3-3]() via `createGitignoreEntryFilter`, which parses `.gitignore` rules against relative entry paths [server/modules/file-tree/file-tree.service.ts:160-173](). To prevent unbounded heap consumption on large directories (e.g., opening a home directory accidentally), traversal enforces `MAXIMUM_FILE_TREE_ENTRIES = 10_000` [server/modules/file-tree/file-tree.service.ts:41-44]().

### Concurrency and Security
FileSystem access is serialized through `createConcurrencyLimiter`, which restricts active asynchronous filesystem calls to the configured `fileSystemConcurrency` limit [server/modules/file-tree/file-tree.service.ts:119-145](). Path resolution uses `resolvePathInsideProject` to guarantee that traversal and file operations cannot escape the project root [server/modules/file-tree/file-tree.service.ts:96-107]().

```mermaid
graph TD
    Client["HTTP Request /api/file-tree/projects/:projectId/..."] --> Service["createFileTreeService()"]
    Service --> Validate["resolvePathInsideProject()"]
    Validate --> Limiter["createConcurrencyLimiter()"]
    Limiter --> FS["fileSystem.openDirectory() / stat()"]
    FS --> Filter["createGitignoreEntryFilter() & includeEntryByHardExclusions()"]
    Filter --> Result["FileTreeDirectoryEntry[]"]
```
**Sources:** [server/modules/file-tree/file-tree.service.ts:1-186]()

---

## Frontend File Tree Operations
Frontend file management operations are orchestrated by `useFileTreeOperations` in `src/modules/file-tree/hooks/useFileTreeOperations.ts`. It manages creation, renaming, deletion, and path copying states.

### Validation and Clipboard Handling
Filenames are validated against reserved names and illegal path characters (`INVALID_FILENAME_CHARS` and `RESERVED_NAMES`) before dispatching API mutations [src/modules/file-tree/hooks/useFileTreeOperations.ts:10-11, 85-99]().

Path copying (`handleCopyPath`) leverages robust clipboard fallbacks via `copyTextToClipboard` in `src/shared/utils.ts`. If the modern `navigator.clipboard.writeText` API fails or is blocked on insecure contexts, it creates a temporary off-screen textarea and executes `document.execCommand('copy')` [src/shared/utils.ts:34-87]().

```mermaid
graph TD
    Op["useFileTreeOperations.handleCopyPath()"] --> CheckAPI["navigator.clipboard?.writeText()"]
    CheckAPI -- Success --> Toast["Show Success Toast"]
    CheckAPI -- Rejected / Unavailable --> Fallback["fallbackCopyToClipboard() (textarea + execCommand)"]
    Fallback -- Success --> Toast
    Fallback -- Failure --> ErrorToast["Show Error Toast"]
```
**Sources:** [src/modules/file-tree/hooks/useFileTreeOperations.ts:55-56](), [src/shared/utils.ts:34-87](), [src/modules/file-tree/tests/copyPathToast.test.ts:66-73]()

---

## Code Editor and Document Management
The `CodeEditor` component (`src/modules/code-editor/CodeEditor.tsx`) embeds a CodeMirror view with extensions for minimaps, line numbers, diff views (`@codemirror/merge`), and markdown/HTML preview modes [src/modules/code-editor/CodeEditor.tsx:1-22]().

### Document Lifecycle and Stale Load Protection
Document loading and saving is managed by `useCodeEditorDocument` (`src/modules/code-editor/hooks/useCodeEditorDocument.ts`). 
- **Line Ending Normalization**: CodeMirror standardizes documents to LF line endings, preventing false "unsaved changes" diff flags on CRLF files [src/modules/code-editor/hooks/useCodeEditorDocument.ts:22-26]().
- **Load Generations**: `loadGenerationRef` tracks active load/save async operations. If a user rapidly switches files while a read or write is in flight, stale responses are discarded, ensuring the buffer and baseline match the active file [src/modules/code-editor/hooks/useCodeEditorDocument.ts:49-52, 107-109, 164-166]().

```mermaid
graph TD
    User["User Selects File"] --> Hook["useCodeEditorDocument()"]
    Hook --> Gen["Increment loadGenerationRef"]
    Hook --> CheckBin{"isBinaryFile() or getPreviewKind()?"}
    CheckBin -- Yes --> SetBin["Set Binary / Media Mode"]
    CheckBin -- No --> Fetch["api.readFile(projectId, filePath)"]
    Fetch --> StaleCheck{"loadGenerationRef matches?"}
    StaleCheck -- No --> Discard["Discard Stale Response"]
    StaleCheck -- Yes --> Apply["applyLoadedContent(text)"]
```
**Sources:** [src/modules/code-editor/hooks/useCodeEditorDocument.ts:1-126]()

---

## Editor Sidebar and Layout State
The sidebar container layout and resizing logic are managed by `useEditorSidebar` (`src/modules/code-editor/hooks/useEditorSidebar.ts`).

### Frame-Throttled Resizing
Dragging the sidebar resize handle triggers `handleMouseMove` [src/modules/code-editor/hooks/useEditorSidebar.ts:92-104](). To prevent high-frequency mousemove events from overloading the React render tree (which includes the chat transcript), width mutations are coalesced using `requestAnimationFrame` [src/modules/code-editor/hooks/useEditorSidebar.ts:113-147]().

Unsaved changes are guarded by `hasUnsavedChangesRef` [src/modules/code-editor/hooks/useEditorSidebar.ts:29-40]() and `CodeEditor`'s `requestClose` callback, which prompts the user via `window.confirm` before discarding edits or switching files [src/modules/code-editor/CodeEditor.tsx:84-92]().

**Sources:** [src/modules/code-editor/hooks/useEditorSidebar.ts:1-184]()

---

## Binary Files and Download Handling
When an opened file is detected as binary (`isBinaryFile` check), `CodeEditor` renders `CodeEditorBinaryFile` (`src/modules/code-editor/CodeEditorBinaryFile.tsx`) instead of the text editor surface [src/modules/code-editor/CodeEditor.tsx:20]().

Because binary files cannot be edited or viewed as text, the component provides a direct download mechanism that fetches raw bytes via `api.readFileBlob` and triggers a browser blob download [src/modules/code-editor/CodeEditorBinaryFile.tsx:46-58](), preserving non-ASCII names and binary byte structures.

**Sources:** [src/modules/code-editor/CodeEditorBinaryFile.tsx:1-189](), [src/modules/code-editor/tests/binaryFileDownload.test.tsx:1-114]()

---

# Page: Source Control: Git Panel and Worktrees

# Source Control: Git Panel and Worktrees

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/api-docs.html](public/api-docs.html)
- [server/modules/agent/agent.routes.ts](server/modules/agent/agent.routes.ts)
- [server/modules/agent/tests/agent.routes.test.ts](server/modules/agent/tests/agent.routes.test.ts)
- [server/modules/git/git.routes.ts](server/modules/git/git.routes.ts)
- [server/modules/providers/list/claude/claude-runtime.provider.ts](server/modules/providers/list/claude/claude-runtime.provider.ts)
- [server/modules/providers/tests/claude-elicitation.test.ts](server/modules/providers/tests/claude-elicitation.test.ts)
- [src/modules/chat/composer/PermissionRequestsBanner.tsx](src/modules/chat/composer/PermissionRequestsBanner.tsx)
- [src/modules/chat/hooks/useSlashCommands.ts](src/modules/chat/hooks/useSlashCommands.ts)
- [src/modules/chat/tests/mcpElicitationPanel.test.tsx](src/modules/chat/tests/mcpElicitationPanel.test.tsx)
- [src/modules/chat/tests/slashCommandTabCompletion.test.ts](src/modules/chat/tests/slashCommandTabCompletion.test.ts)
- [src/modules/chat/tools/InteractiveRenderers/McpElicitationPanel.tsx](src/modules/chat/tools/InteractiveRenderers/McpElicitationPanel.tsx)
- [src/modules/git-panel/hooks/useGitPanelController.ts](src/modules/git-panel/hooks/useGitPanelController.ts)
- [src/modules/i18n/locales/zh-CN/git.json](src/modules/i18n/locales/zh-CN/git.json)
- [src/modules/i18n/locales/zh-TW/git.json](src/modules/i18n/locales/zh-TW/git.json)
- [src/modules/i18n/tests/translationCoverage.test.ts](src/modules/i18n/tests/translationCoverage.test.ts)

</details>



## Purpose and Scope

This document covers the **Git source control integration** and **worktrees module** in CloudCLI, including the `GitPanel` component, `useGitPanelController` hook, and the backend command routing and safety mechanisms in `server/modules/git/git.routes.ts` [server/modules/git/git.routes.ts:1-201](). This system provides a visual interface for Git operations including status viewing, staging, committing, branching, remote synchronization, and parallel checkout worktree management.

Sources: [server/modules/git/git.routes.ts:1-201]()

---

## System Architecture Overview

**Diagram: Git Integration System Components**

```mermaid
graph TB
    subgraph "Frontend - GitPanel Subsystem"
        GitPanel["GitPanel"]
        Controller["useGitPanelController"]
        
        subgraph "Views"
            ChangesView["ChangesView"]
            HistoryView["HistoryView"]
            BranchesView["BranchesView"]
            WorktreesView["WorktreesView"]
        end
    end
    
    subgraph "Backend - Git Subsystem"
        GitRouter["createGitRouter()"]
        
        subgraph "Validation & Security"
            ValRepo["validateGitRepository()"]
            ValPath["validateProjectPath()"]
            ValRef["validateCommitRef()"]
        end
        
        subgraph "Execution"
            SpawnAsync["spawnAsync()"]
            StripHeaders["stripDiffHeaders()"]
        end
    end
    
    subgraph "External Entities"
        GitCLI["git CLI (subprocess)"]
        AIProvider["Claude / Cursor SDK"]
    end
    
    GitPanel --> Controller
    Controller --> ChangesView
    Controller --> HistoryView
    Controller --> BranchesView
    Controller --> WorktreesView
    
    Controller -->|"authenticatedFetch"| GitRouter
    
    GitRouter --> ValRepo
    GitRouter --> ValPath
    GitRouter --> ValRef
    
    ValRepo --> SpawnAsync
    SpawnAsync --> GitCLI
    GitRouter --> StripHeaders
    GitRouter --> AIProvider
```

Sources: [server/modules/git/git.routes.ts:23-140]()

---

## Git.routes Command Execution and Safety

The backend Git router (`createGitRouter`) handles all source control REST API requests. It implements strict input validation and defense-in-depth security checks before invoking subprocesses via `spawnAsync`.

### Input Validation Helpers
To prevent command injection and path traversal attacks, user-supplied parameters are validated through dedicated functions:
- `validateCommitRef`: Ensures commit references only contain safe characters (hex hashes, `HEAD`, tags, branch names) [server/modules/git/git.routes.ts:70-76]().
- `validateBranchName`: Restricts branch names to valid git nomenclature [server/modules/git/git.routes.ts:78-83]().
- `validateFilePath`: Verifies file paths do not contain null bytes and are strictly bounded within the project root using `path.resolve` [server/modules/git/git.routes.ts:85-99]().
- `validateRemoteName`: Validates remote repository names [server/modules/git/git.routes.ts:101-106]().
- `validateProjectPath`: Resolves absolute paths, blocks root directory access, and ensures project existence [server/modules/git/git.routes.ts:108-122]().

### Repository Validation
Before running repository-mutating or inspecting commands, `validateGitRepository` verifies that the target directory exists and is part of a valid Git work tree (`git rev-parse --is-inside-work-tree`) [server/modules/git/git.routes.ts:171-190]().

Sources: [server/modules/git/git.routes.ts:23-201]()

---

## GitPanel Controller and Views

The `GitPanel` orchestrates state through the `useGitPanelController` hook and divides functionality into five primary tabs: **Changes**, **Compare**, **History**, **Branches**, and **Worktrees** [src/modules/i18n/locales/zh-CN/git.json:5-12]().

| Tab / View | Component | Purpose |
|------------|-----------|---------|
| `changes` | `ChangesView` | Manage staged/unstaged changes, file diffs, and commit composition [src/modules/i18n/locales/zh-CN/git.json:6]() |
| `compare` | `CompareView` | Compare branch differences and merge bases [src/modules/i18n/locales/zh-CN/git.json:7]() |
| `history` | `HistoryView` | Inspect recent commit logs, authors, dates, and changed files [src/modules/i18n/locales/zh-CN/git.json:8]() |
| `branches` | `BranchesView` | Switch, create, and delete local/remote branches [src/modules/i18n/locales/zh-CN/git.json:9]() |
| `worktrees` | `WorktreesView` | Manage parallel worktree checkouts and workspace cleanups [src/modules/i18n/locales/zh-CN/git.json:10]() |

Sources: [src/modules/i18n/locales/zh-CN/git.json:5-12]()

---

## AI Commit Messages and Diffs

CloudCLI leverages connected AI providers (such as Claude or Cursor) to automatically summarize staged changes into conventional commit messages.

- **Diff Processing**: Large diffs are clipped to `COMMIT_DIFF_CHARACTER_LIMIT` (500,000 characters) and stripped of redundant metadata headers via `stripDiffHeaders` [server/modules/git/git.routes.ts:30](), [server/modules/git/git.routes.ts:142-168]().
- **Generation Flow**: The frontend submits selected file lists and diff snippets to the backend generation endpoint, which queries the active LLM runtime and sanitizes the output string.

Sources: [server/modules/git/git.routes.ts:30](), [server/modules/git/git.routes.ts:142-168]()

---

## Worktrees Module for Parallel Checkouts

The worktrees module enables developers and AI agents to check out multiple branches in parallel independent directories without disrupting the main working tree.

### Worktree Operations
- **Creation**: The `newWorktree` subsystem allows users to spin up a worktree in a separate directory from an existing or new branch [src/modules/i18n/locales/zh-CN/git.json:204-214]().
- **Merging & Squashing**: The `merge` modal provides options to squash commits, specify merge messages, and clean up worktrees and branches post-merge [src/modules/i18n/locales/zh-CN/git.json:188-203]().
- **Removal**: Worktrees with uncommitted changes trigger safety warnings before forced or safe removals [src/modules/i18n/locales/zh-CN/git.json:215-218]().

Sources: [src/modules/i18n/locales/zh-CN/git.json:188-218]()

---

# Page: Terminal and Shell Integration

# Terminal and Shell Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/modules/providers/list/claude/claude-session-synchronizer.provider.ts](server/modules/providers/list/claude/claude-session-synchronizer.provider.ts)
- [server/modules/providers/list/claude/claude-sessions.provider.ts](server/modules/providers/list/claude/claude-sessions.provider.ts)
- [server/modules/providers/list/cursor/cursor-runtime.provider.js](server/modules/providers/list/cursor/cursor-runtime.provider.js)
- [server/modules/providers/services/session-conversations-search.service.ts](server/modules/providers/services/session-conversations-search.service.ts)
- [server/modules/providers/tests/claude-api-request-log.test.ts](server/modules/providers/tests/claude-api-request-log.test.ts)
- [server/modules/providers/tests/claude-pasted-content.test.ts](server/modules/providers/tests/claude-pasted-content.test.ts)
- [server/modules/providers/tests/claude-sessions.test.ts](server/modules/providers/tests/claude-sessions.test.ts)
- [server/modules/websocket/services/shell-websocket.service.ts](server/modules/websocket/services/shell-websocket.service.ts)
- [server/shared/claude-cli-path.ts](server/shared/claude-cli-path.ts)
- [server/shared/tests/strip-ansi-sequences.test.ts](server/shared/tests/strip-ansi-sequences.test.ts)

</details>



## Purpose and Scope

This document describes the PTY-based terminal subsystem that enables interactive shell sessions and agentic CLIs within CloudCLI. The system leverages `node-pty` for pseudo-terminal emulation, a WebSocket-backed shell service for bidirectional communication, PTY session keys with a 30-minute reattachment grace period, theme launch settings synchronization, `xterm.js` frontend integration, and a standalone shell mode used for CLI authentication and onboarding.

---

## Architecture Overview

The terminal system splits responsibilities between a React frontend rendering `xterm.js` inside the workspace shell and a backend WebSocket service that spawns and manages `node-pty` processes.

### Terminal System Architecture

```mermaid
graph TB
    subgraph "Client Space"
        Shell["Shell.tsx<br/>src/components/shell/view/Shell.tsx"]
        XTerm["xterm.js<br/>Terminal UI"]
        Runtime["useShellRuntime.ts<br/>hooks/useShellRuntime.ts"]
    end
    
    subgraph "Server Space"
        WSS["WebSocketServer<br/>/shell endpoint"]
        Service["shell-websocket.service.ts<br/>handleShellConnection()"]
        
        subgraph "Session Registry"
            SessionMap["ptySessionsMap<br/>Map&lt;string, PtySessionEntry&gt;"]
        end
        
        subgraph "PTY Layer"
            NodePTY["node-pty<br/>pty.spawn()"]
            ShellProc["Shell / CLI Process<br/>bash/zsh/powershell/claude"]
        end
    end
    
    Shell --> Runtime
    Runtime -->|"WebSocket (init/input/resize)"| WSS
    WSS --> Service
    Service --> SessionMap
    Service --> NodePTY
    NodePTY --> ShellProc
    
    ShellProc -->|"onData()"| Service
    Service -->|"output / claude_theme"| Runtime
    Runtime --> XTerm
```

**Sources:** [server/modules/websocket/services/shell-websocket.service.ts:41-41](), [server/modules/websocket/services/shell-websocket.service.ts:100-104]()

---

## PTY Session Management and Reattachment Grace Period

Terminal sessions are tracked on the server in a global map (`ptySessionsMap`) keyed by a composite session identifier combining project path, session ID, and launch parameters [server/modules/websocket/services/shell-websocket.service.ts:41-41](). 

### Reattachment and Timeout Lifecycle
When a client disconnects or navigates away, the underlying `node-pty` process remains active. A grace period timer (`PTY_SESSION_TIMEOUT`) set to `30 * 60 * 1000` ms (30 minutes) governs cleanup [server/modules/websocket/services/shell-websocket.service.ts:42-42](). If a client reattaches within this window, the service flushes buffered output and rebinds the WebSocket to the existing PTY instance without terminating the running process or agent turn.

**Sources:** [server/modules/websocket/services/shell-websocket.service.ts:28-42]()

---

## Theme Launch Settings and Color Scheme Sync

When a Claude CLI or agent process is spawned inside a PTY, it captures the application's active color scheme (`claudeColorScheme`) at launch time (`'light'` or `'dark'`) [server/modules/websocket/services/shell-websocket.service.ts:35-38](). 

Because running CLIs maintain their startup palette, subsequent theme toggles in the UI do not dynamically repaint the native CLI output. Instead, the backend emits a `claude_theme` frame over the WebSocket to inform the client whether the running PTY matches the current app theme, prompting the UI to suggest a restart when a mismatch occurs [server/modules/websocket/services/shell-websocket.service.ts:100-104]().

**Sources:** [server/modules/websocket/services/shell-websocket.service.ts:26-39](), [server/modules/websocket/services/shell-websocket.service.ts:100-104]()

---

## Interactive CLI Prompt Detection and xterm Frontend

The frontend wraps `xterm.js` with terminal view components and runtime hooks. A key feature is prompt parsing, which scans the terminal buffer for interactive selection options (such as numbered menu choices from the Claude CLI).

### Prompt Detection Flow

```mermaid
sequenceDiagram
    participant PTY as Shell / CLI Process
    participant Term as xterm.js Buffer
    participant ShellComp as Shell.tsx
    participant UI as React State (cliPromptOptions)

    PTY->>Term: Write ANSI data / escape sequences
    Term->>ShellComp: onOutput event
    Note over ShellComp: Debounced scan (500ms)
    ShellComp->>Term: checkBufferForPrompt()
    Term-->>ShellComp: Scan lines (Regex: /^\s*[❯›>]?\s*(\d+)\.\s+(.+)/)
    ShellComp->>UI: setCliPromptOptions(validOptions)
    UI->>ShellComp: Render Interactive Prompt Overlay
```

The buffer scanner inspects recent terminal lines for structured option patterns, presenting quick-action click targets in the UI overlay.

**Sources:** [server/modules/websocket/services/shell-websocket.service.ts:8-9]()

---

## Standalone Shell Mode and Provider Login Integration

CloudCLI supports a **Standalone Shell** mode for executing operational tasks outside standard AI conversational loops, most notably for provider authentication and onboarding flows [server/modules/websocket/services/shell-websocket.service.ts:20-20]().

When operating in plain shell mode (`isPlainShell: true`), the backend constructs native command line invocations rather than agent-wrapped execution, allowing operators to complete interactive login routines for Claude, Cursor, Codex, OpenCode, and Gemini [server/modules/websocket/services/shell-websocket.service.ts:20-20]().

**Sources:** [server/modules/websocket/services/shell-websocket.service.ts:10-24]()

---

## Mobile and Shortcut Support

To accommodate mobile devices and compact form factors lacking physical modifier keys, the terminal interface includes virtual shortcut controls.

- **Modifier Toggling**: `CTRL` and `ALT` states transform subsequent keypresses into corresponding control code sequences [server/modules/websocket/services/shell-websocket.service.ts:8-9]().
- **Navigation Sequences**: Directional buttons inject standard ANSI escape sequences (e.g., `\x1b[A` for Up arrow) [server/modules/websocket/services/shell-websocket.service.ts:8-9]().
- **Clipboard Integration**: Paste operations read from `navigator.clipboard.readText()` to stream data directly into the PTY input stream [server/modules/websocket/services/shell-websocket.service.ts:8-9]().

**Sources:** [server/modules/websocket/services/shell-websocket.service.ts:8-9]()

---

## WebSocket Message Data Flow

Communication between the client runtime and `shell-websocket.service.ts` uses JSON frames over the WebSocket channel.

### Message Protocol Summary
- **Client → Server**:
  - `init`: Passes project path, session ID, provider, and `isPlainShell` flags [server/modules/websocket/services/shell-websocket.service.ts:10-24]().
  - `input`: Relays raw user keystrokes or shortcut strings [server/modules/websocket/services/shell-websocket.service.ts:10-24]().
  - `resize`: Updates pseudo-terminal dimensions (`cols`, `rows`) [server/modules/websocket/services/shell-websocket.service.ts:10-24]().
- **Server → Client**:
  - `output`: Streams raw or ANSI-stripped terminal output chunks [server/modules/websocket/services/shell-websocket.service.ts:1-9]().
  - `claude_theme`: Synchronizes launch-time color schemes for active CLI instances [server/modules/websocket/services/shell-websocket.service.ts:100-104]().

**Sources:** [server/modules/websocket/services/shell-websocket.service.ts:10-24](), [server/modules/websocket/services/shell-websocket.service.ts:100-104]()

---

# Page: Browser Use Panel

# Browser Use Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/modules/browser-use/browser-use-mcp.routes.ts](server/modules/browser-use/browser-use-mcp.routes.ts)
- [server/modules/browser-use/browser-use-mcp.ts](server/modules/browser-use/browser-use-mcp.ts)
- [server/modules/browser-use/browser-use.routes.ts](server/modules/browser-use/browser-use.routes.ts)
- [server/modules/browser-use/browser-use.service.ts](server/modules/browser-use/browser-use.service.ts)
- [server/modules/browser-use/tests/browser-use.service.test.ts](server/modules/browser-use/tests/browser-use.service.test.ts)
- [server/modules/browser-use/tests/browser-use.upload.test.ts](server/modules/browser-use/tests/browser-use.upload.test.ts)
- [src/modules/browser-use/BrowserUsePanel.tsx](src/modules/browser-use/BrowserUsePanel.tsx)
- [src/shared/api.ts](src/shared/api.ts)
- [src/shared/authToken.ts](src/shared/authToken.ts)
- [src/shared/tests/authenticatedFetch.test.ts](src/shared/tests/authenticatedFetch.test.ts)

</details>



This page covers the Browser Use subsystem: the server-side `browser-use` module that owns Playwright-backed browser sessions, the REST routes the UI calls, the MCP routes and stdio bridge that let agents drive those sessions, and the `BrowserUsePanel` React component that shows live previews and forwards clicks, text, and keys. It documents the code paths visible in the provided sources. Parts of `browser-use.service.ts` (the runtime install, session creation, and the `agent*` action methods) were only partially shown, so those sections describe their contracts from the routes and tests rather than their internals.

## Module Layout and Responsibilities

The subsystem has four layers:

| Layer | File | Role |
|---|---|---|
| Session owner and runtime | `server/modules/browser-use/browser-use.service.ts` | Singleton `browserUseService`; holds session maps, locks, settings, runtime probe, MCP token |
| UI REST API | `server/modules/browser-use/browser-use.routes.ts` | Settings, runtime install, session list/stop/input/delete for the panel |
| Agent HTTP API | `server/modules/browser-use/browser-use-mcp.routes.ts` | Bearer-protected `POST /tools/:toolName` dispatch for agent tools |
| Agent stdio bridge | `server/modules/browser-use/browser-use-mcp.ts` | MCP executable that exposes tool definitions and forwards calls to the agent HTTP API |
| Frontend panel | `src/modules/browser-use/BrowserUsePanel.tsx` | Session list, live screenshot preview, cursor overlay, click/type/key input |

Sources: `server/modules/browser-use/browser-use.service.ts:1-24`, `server/modules/browser-use/browser-use.routes.ts:1-6`, `server/modules/browser-use/browser-use-mcp.routes.ts:1-5`, `server/modules/browser-use/browser-use-mcp.ts:1-4`, `src/modules/browser-use/BrowserUsePanel.tsx:1-22`

## Service State and Configuration

`browser-use.service.ts` keeps all runtime state in module-level collections:

- `sessions`: `Map<string, BrowserUseSession>` holding the public-facing session record (`id`, `ownerId`, `status`, `url`, `title`, `screenshotDataUrl`, `viewport`, `cursor`, `lastAction`, `profileName`) [`server/modules/browser-use/browser-use.service.ts:26-49`, `:74`].
- `handles`: `Map<string, RuntimeHandle>` keyed by session id, holding the live Playwright `browser`, `context`, and `page` objects, kept separate so the session record stays serializable [`:53-57`, `:75`].
- `sessionLocks`: per-session promise chain, described below [`:77`].
- `installPromise` and `lastInstallMessage` guard the Playwright/Chromium installer [`:94-95`].
- `runtimeProbeCache` caches readiness for `RUNTIME_READINESS_CACHE_TTL_MS` (30 s) [`:96`, `:105`].

Configuration is read from environment variables with defaults:

| Variable | Default | Meaning |
|---|---|---|
| `CLOUDCLI_BROWSER_USE_MAX_SESSIONS_PER_OWNER` | `3` | Per-owner session cap [`browser-use.service.ts:18`] |
| `CLOUDCLI_BROWSER_USE_SESSION_TTL_MS` | `30 * 60 * 1000` | Session time-to-live [`:19`] |
| `CLOUDCLI_BROWSER_USE_API_URL` (MCP bridge) | `http://127.0.0.1:3001/api/browser-use-mcp` | Agent HTTP endpoint [`browser-use-mcp.ts:38`] |
| `CLOUDCLI_BROWSER_USE_MCP_TOKEN` (MCP bridge) | empty | Bearer token; missing token throws [`browser-use-mcp.ts:39`, `:43-45`] |
| `CLOUDCLI_BROWSER_USE_API_TIMEOUT_MS` (MCP bridge) | `60000` | Fetch abort timeout [`browser-use-mcp.ts:40`, `:54`] |

Persistent values live in `appConfigDb` under two keys: `browser_use_settings` (`{ enabled }`) and `browser_use_mcp_token` [`browser-use.service.ts:20-21`]. `readSettings` falls back to `DEFAULT_SETTINGS` (`enabled: false`) on missing or malformed JSON and logs a warning [`:98-122`]. `writeSettings` coerces `enabled` to a strict boolean before saving [`:124-131`]. The MCP token is generated once as 32 random bytes hex-encoded and then reused [`:133-141`].

Profiles that persist cookies and storage live under `~/.cloudcli/browser-use/profiles`. `normalizeProfileName` trims and truncates to 80 characters, and `getProfilePath` lowercases, replaces unsafe characters with `-`, and falls back to `default` [`:102`, `:195-211`].

The MCP server registered with providers is named `cloudcli-browser`; `cloudcli-browser-use` is listed as a legacy name for cleanup [`:103-104`]. Cleanup goes through `providerMcpService.removeMcpServerFromAllProviders` at `user` scope [`:187-193`].

Sources: `server/modules/browser-use/browser-use.service.ts:18-24`, `:26-57`, `:74-77`, `:94-105`, `:98-141`, `:187-211`

## Per-Session Action Lock

Agent tool calls and panel input act on the same Playwright page. `withSessionLock` serializes them per session so that, for example, an agent `Tab` cannot move focus while the user is typing, and an older screenshot cannot overwrite a newer one [`browser-use.service.ts:79-93`].

Mechanics:

1. Read the previous tail promise for `sessionId`, defaulting to a resolved promise [`:85`].
2. Chain `action` onto it with `previous.then(action, action)`, so a failed predecessor does not block the queue [`:86`].
3. Store a `catch`-swallowed tail as the new lock [`:87-88`].
4. Remove the map entry once the tail settles and nothing else has replaced it [`:89-91`].

```mermaid
flowchart LR
  A["withSessionLock(sessionId, action)"] --> B["previous = sessionLocks.get(sessionId)"]
  B --> C["run = previous.then(action, action)"]
  C --> D["tail = run.catch(noop)"]
  D --> E["sessionLocks.set(sessionId, tail)"]
  E --> F["return run to caller"]
  D --> G["on tail settle: delete entry if unchanged"]
```

The frontend mirrors this with a separate `sessionOperationLockRef`, which makes a refresh and an input action mutually exclusive on the client as well [`src/modules/browser-use/BrowserUsePanel.tsx:153-154`, `:181-184`].

Sources: `server/modules/browser-use/browser-use.service.ts:77-93`, `src/modules/browser-use/BrowserUsePanel.tsx:153-154`, `:181-184`

## UI REST API (`browser-use.routes.ts`)

The router is mounted for the panel and settings UI. Every response uses `{ success, data }` on success. Errors use the structured envelope `{ success: false, error: { code, message, details } }` produced by `sendError` [`browser-use.routes.ts:27-42`].

Error codes are exported as `BROWSER_USE_ERROR_CODES` [`:16-25`]. The frontend maps these codes to localized strings (see the panel section).

| Method and path | Handler lines | Service call | Failure status |
|---|---|---|---|
| `GET /status` | `:48-60` | `getStatus()` | 500 `STATUS_LOAD_FAILED` |
| `GET /settings` | `:62-74` | `getSettings()` | 500 `SETTINGS_LOAD_FAILED` |
| `PUT /settings` | `:76-89` | `updateSettings(req.body)` | 400 `SETTINGS_SAVE_FAILED` |
| `POST /runtime/install` | `:91-114` | `installRuntime()` | 500 `RUNTIME_INSTALL_FAILED` |
| `GET /sessions` | `:116-128` | `listSessions()` | 401 `SESSIONS_LOAD_FAILED` |
| `POST /sessions/:sessionId/stop` | `:130-143` | `stopSession(id)` | 400 `SESSION_STOP_FAILED` |
| `POST /sessions/:sessionId/input` | `:145-170` | `userInput(id, input)` | 400 `SESSION_INPUT_FAILED` |
| `DELETE /sessions/:sessionId` | `:172-185` | `deleteSession(id)` | 400 `SESSION_DELETE_FAILED` |

Notes for implementers:

- The sessions list returns status 401 on failure (`:122`), which is inconsistent with the other handlers and with the frontend, which treats it as a load error through the error-key map. Clients should not infer auth state from this status.
- `readParam` normalizes array-valued route params to the first element [`:44-46`].

### Input validation

`POST /sessions/:sessionId/input` accepts three discriminated shapes and rejects everything else with 400 before reaching the service [`:147-158`]:

```ts
// shapes accepted at browser-use.routes.ts:149-154
{ type: 'click', x: number, y: number }   // both must be finite
{ type: 'text',  text: string }           // 1..2000 chars
{ type: 'key',   key: string }            // 1..32 chars
```

`userInput` is typed via `Parameters<typeof browserUseService.userInput>[1]` [`:148`], so the route and service share one input contract. The service's `userInput` body is not in the provided source.

Sources: `server/modules/browser-use/browser-use.routes.ts:16-46`, `:48-185`

## Agent HTTP API (`browser-use-mcp.routes.ts`)

This router backs the agent-facing tool surface. It is separate from the UI router so that it can use a different auth scheme.

### Authentication

A middleware applies to every request on the router [`browser-use-mcp.routes.ts:15-23`]:

- Reads a bearer token via `readBearerToken`, which matches `^Bearer\s+(\S.*)$` case-insensitively [`:7-13`].
- Falls back to the `x-browser-use-mcp-token` header [`:17`].
- Compares to `browserUseService.getMcpToken()` [`:16`]; mismatch or absence returns 401 with `{ success: false, error: 'Invalid Browser MCP token.' }` [`:18-20`].

The comparison is a plain `!==`. The `getMcpToken` wrapper is not in the provided source; it is expected to return the value persisted by `getOrCreateMcpToken` [`browser-use.service.ts:133-141`].

### Tool dispatch

`POST /tools/:toolName` reads the JSON body as `input`, extracts `sessionId` as a string (empty if absent), and switches on `toolName` [`:25-32`]. Each case type-narrows fields from `input` before calling a service method.

| Tool name | Service method | Input fields used | Lines |
|---|---|---|---|
| `browser_create_session` | `createAgentSession` | `profileName` | `:33-37` |
| `browser_list_sessions` | `listAgentSessions` | none | `:38-40` |
| `browser_snapshot`, `browser_take_screenshot` | `agentSnapshot` | `sessionId` | `:41-44` |
| `browser_navigate` | `agentNavigate` | `url` | `:45-47` |
| `browser_click` | `agentClick` | `selector`, `text`, `x`, `y` | `:48-55` |
| `browser_type` | `agentType` | `selector`, `text`, `submit` | `:56-62` |
| `browser_fill_form` | `agentFillForm` | `fields[]` of `{selector, value}` | `:63-76` |
| `browser_press_key` | `agentPressKey` | `key` | `:77-79` |
| `browser_select_option` | `agentSelectOption` | `selector`, `values[]` | `:80-86` |
| `browser_upload_file` | `agentUploadFiles` | `selector`, `paths[]` | `:87-92` |
| `browser_wait_for` | `agentWaitFor` | `text`, `url`, `timeoutMs` | `:93-99` |
| `browser_tabs` | `agentTabs` | `action` (`new`/`select`/`close`/`list`), `index`, `url` | `:100-108` |
| `browser_close_session` | `agentStopSession` | `sessionId` | `:109-111` |

Unknown names return 404 [`:112-114`]. Service exceptions return 400 with a plain-string `error` [`:118-123`].

Note the envelope mismatch: this router returns `error` as a string (`:19`, `:113`, `:121`), while `browser-use.routes.ts` returns the structured `{ code, message, details }` envelope. The stdio bridge only reads a string `error` [`browser-use-mcp.ts:56-58`].

Sources: `server/modules/browser-use/browser-use-mcp.routes.ts:7-23`, `:25-124`, `server/modules/browser-use/browser-use.routes.ts:27-42`, `server/modules/browser-use/browser-use.service.ts:133-141`

## Stdio MCP Bridge (`browser-use-mcp.ts`)

The bridge is an executable that speaks JSON-RPC over stdio for MCP clients. It first loads the root environment bootstrap [`browser-use-mcp.ts:2-4`].

### Tool definitions

`tools: ToolDefinition[]` declares each tool's `name`, `description`, and JSON-Schema `inputSchema` [`:13-17`, `:71`]. Schemas are shared where possible; `sessionIdSchema` is reused by snapshot and screenshot tools [`:63-69`, `:88-95`]. The descriptions are what the agent sees, so they carry behavioural constraints. Examples:

- `browser_click` accepts a selector, visible text, or x/y coordinates [`:110-111`].
- `browser_type` sets `submit` to press Enter after typing [`:126`].
- `browser_upload_file` requires absolute paths on the CloudCLI host, up to 10 files of 25 MB each [`:187`].

### Forwarding

`callBrowserUseApi(toolName, input)` is the only outbound path [`:42-61`]:

1. Fails fast if `apiToken` is empty [`:43-45`].
2. POSTs to `${apiUrl}/tools/${encodeURIComponent(toolName)}` with `Authorization: Bearer` and JSON body [`:47-53`].
3. Applies `AbortSignal.timeout(API_TIMEOUT_MS)` [`:54`].
4. Treats `!response.ok` or `success === false` as an error and throws the server's `error` string [`:56-59`].
5. Returns `data.data` [`:60`].

Sources: `server/modules/browser-use/browser-use-mcp.ts:1-4`, `:13-17`, `:38-61`, `:63-95`, `:109-111`, `:126`, `:187`

## Upload Tool

`browser_upload_file` maps to `agentUploadFiles(sessionId, { selector?, paths })` [`browser-use-mcp.routes.ts:87-92`]. The selector defaults to `input[type="file"]` according to the tool schema [`browser-use-mcp.ts:192`].

The test file documents the validation order, which runs before the session lookup so it needs no browser runtime [`tests/browser-use.upload.test.ts:9-10`]:

| Check | Expected error (regex) | Test lines |
|---|---|---|
| empty `paths` | `at least one file` | `:12-14` |
| relative path | `must be absolute` | `:16-18` |
| missing file | `file not found` | `:20-23` |
| directory passed as file | `not a regular file` | `:24` |
| more than 10 files | `at most 10` | `:30-33` |
| valid file | `disabled` or `session not found` | `:36-45` |

The last case accepts either message because agent tools may be disabled by settings. A passing validation is therefore proven by reaching one of the two downstream errors.

Sources: `server/modules/browser-use/browser-use-mcp.routes.ts:87-92`, `server/modules/browser-use/browser-use-mcp.ts:185-197`, `server/modules/browser-use/tests/browser-use.upload.test.ts:9-45`

## Agent Tool Call Flow

```mermaid
sequenceDiagram
  participant Agent as "Agent MCP client"
  participant Bridge as "browser-use-mcp.ts callBrowserUseApi"
  participant MW as "browser-use-mcp.routes.ts router.use token check"
  participant Route as "browser-use-mcp.routes.ts POST /tools/:toolName"
  participant Svc as "browserUseService agent methods"
  participant Lock as "withSessionLock"
  participant PW as "handles Playwright page"

  Agent->>Bridge: "tools/call browser_click"
  Bridge->>MW: "POST /api/browser-use-mcp/tools/browser_click Bearer token"
  MW-->>Bridge: "401 Invalid Browser MCP token when mismatch"
  MW->>Route: "next() when token matches getMcpToken"
  Route->>Svc: "agentClick(sessionId, selector or text or x y)"
  Svc->>Lock: "withSessionLock(sessionId, action)"
  Lock->>PW: "page actions serialized per session"
  PW-->>Svc: "result"
  Svc-->>Route: "session data"
  Route-->>Bridge: "success data"
  Bridge-->>Agent: "JSON text content"
```

The diagram follows the handoff points named in the sources: the bridge at `browser-use-mcp.ts:42-61`, the middleware at `browser-use-mcp.routes.ts:15-23`, the dispatch at `:25-124`, and the lock at `browser-use.service.ts:84-93`. The Playwright-side body of the `agent*` methods was not in the provided source.

Sources: `server/modules/browser-use/browser-use-mcp.ts:42-61`, `server/modules/browser-use/browser-use-mcp.routes.ts:15-124`, `server/modules/browser-use/browser-use.service.ts:84-93`

## Frontend: `BrowserUsePanel`

`BrowserUsePanel` is the default export of `src/modules/browser-use/BrowserUsePanel.tsx` [`:146`]. Its comment says the project workspace renders it as the Browser tab with session list and live preview [`:145`]. It accepts `isVisible` and an optional `onShowSettings(tab?)` callback used to deep-link into settings [`:57-60`, `:146`]. Strings come from the `settings` i18n namespace [`:147`].

### Types

The panel defines local mirror types for the server shapes: `BrowserUseStatus` (`enabled`, `available`, `playwrightInstalled`, `chromiumInstalled`, `installInProgress`, `sessionCount`, `message`) [`:24-32`] and `BrowserUseSession` [`:34-55`]. These are not imported from `src/shared`, so they must be kept in sync manually with `browser-use.service.ts:26-49`.

### Error localization

The panel does not display server messages directly. `BROWSER_USE_PANEL_ERROR_KEYS` maps server codes to i18n keys [`:64-71`], and `localizeApiError` resolves them only when the error is an `ApiRequestError` with a known `code` [`:73-78`]. Otherwise it falls back to a caller-supplied key.

| Server code | i18n key |
|---|---|
| `BROWSER_USE_STATUS_LOAD_FAILED`, `BROWSER_USE_SESSIONS_LOAD_FAILED` | `browserUse.loadFailed` |
| `BROWSER_USE_SESSION_STOP_FAILED`, `..._DELETE_FAILED`, `..._INPUT_FAILED` | `browserUse.actionFailed` |
| `BROWSER_USE_RUNTIME_INSTALL_FAILED` | `browserUse.installFailed` |

`ApiRequestError` and `readApiJson` come from `src/shared/api.ts`. `readApiJson` extracts `code` from the structured envelope and throws `ApiRequestError` with it [`src/shared/api.ts:110-123`, `:90-102`]. The code is only populated for structured envelopes, which is why `GET /sessions` failures lose their code mapping if they use another shape; the server returns the structured envelope for that route, so mapping applies.

### Derived state

- `selectedSession` picks the explicitly selected session, else the first session [`:159-162`].
- `activeSessions` filters to `status === 'ready'` [`:164`].
- `needsBrowserBinaries` is true when enabled but Playwright or Chromium is missing [`:165`].
- `runtimeLabel` resolves to one of disabled / ready / installing / setup-required [`:166-172`].
- `cursorStyle` converts the agent cursor's pixel coordinates into percentages of the viewport, so the overlay scales with the preview [`:174-179`].

`formatRelativeTime` renders `lastAction` and `updatedAt` as just now, seconds, minutes, hours, or days using `browserUse.*` keys [`:81-95`]. `formatAction` converts snake_case action names into spaced text with `:` separators [`:107-110`].

### Visual state tones

`getStatusTone`, `getRuntimeTone`, and `getStatusDot` map session and runtime state to Tailwind classes using `primary`, `muted`, and `border` tokens [`:112-127`, `:137-141`]. Session status labels are chosen by `getStatusLabel` [`:129-135`].

Sources: `src/modules/browser-use/BrowserUsePanel.tsx:24-78`, `:81-141`, `:143-184`, `src/shared/api.ts:90-123`

## Click and Input Interactions

The panel's interaction surface is the preview, plus text and key inputs. Each user action is sent to `POST /api/browser-use/sessions/:id/input` (the UI router mount) with one of the three shapes validated by `browser-use.routes.ts:149-154`. The panel holds `sessionOperationLockRef` during the call so refresh cannot race input [`BrowserUsePanel.tsx:153-154`]. The server then serializes input with agent actions through `withSessionLock` [`browser-use.service.ts:84-93`].

```mermaid
flowchart TD
  A["BrowserUsePanel preview click or key"] --> B{"sessionOperationLockRef held?"}
  B -->|"yes"| C["ignored until current operation ends"]
  B -->|"no"| D["POST sessions/:sessionId/input"]
  D --> E{"body.type"}
  E -->|"click"| F["check Number.isFinite x and y"]
  E -->|"text"| G["check length 1..2000"]
  E -->|"key"| H["check length 1..32"]
  E -->|"other"| I["400 BROWSER_USE_SESSION_INPUT_FAILED Invalid browser input"]
  F --> J["browserUseService.userInput"]
  G --> J
  H --> J
  J --> K["withSessionLock serializes with agent tools"]
  K --> L["200 data.session updated record"]
  L --> M["panel updates screenshot and cursor"]
```

The cursor overlay follows the agent's last action via `session.cursor`, with `actor: 'agent'` [`browser-use.service.ts:44-48`]. The panel renders the overlay using `cursorStyle` [`BrowserUsePanel.tsx:174-179`].

Sources: `server/modules/browser-use/browser-use.routes.ts:145-170`, `server/modules/browser-use/browser-use.service.ts:44-48`, `:84-93`, `src/modules/browser-use/BrowserUsePanel.tsx:153-154`, `:174-184`

## Session Lifecycle

Visible states come from `BrowserUseSessionStatus` (`'ready' | 'stopped' | 'unavailable'`) [`browser-use.service.ts:24`]. The stop, delete, and TTL behaviour is partly outside the shown source, so the diagram shows only the transitions named in the routes and config.

```mermaid
stateDiagram-v2
  [*] --> ready : "browserUseService createAgentSession or browser_create_session"
  ready --> stopped : "POST sessions/:sessionId/stop or browser_close_session"
  ready --> unavailable : "runtime lost or handle missing"
  stopped --> [*] : "DELETE sessions/:sessionId"
  unavailable --> [*] : "DELETE sessions/:sessionId"
```

Constraints that bound the lifecycle come from configuration: at most `MAX_SESSIONS_PER_OWNER` sessions per owner [`browser-use.service.ts:18`] and a TTL of `SESSION_TTL_MS` [`:19`]. Whether the `unavailable` transition is triggered by the TTL or by runtime loss is not visible in the provided source.

Sources: `server/modules/browser-use/browser-use.service.ts:18-19`, `:24`, `server/modules/browser-use/browser-use.routes.ts:130-185`, `server/modules/browser-use/browser-use-mcp.routes.ts:109-111`

## Settings and Runtime Readiness

Enabling the feature and installing binaries are separate steps. `getSetupMessage` picks the first applicable message in this order: disabled, Playwright missing, Chromium missing, then the cached install message or a generic not-ready message [`browser-use.service.ts:143-157`]. The panel shows the same intent through `needsBrowserBinaries` and `runtimeLabel` [`BrowserUsePanel.tsx:165-172`]. Both `GET /settings` and `PUT /settings` are exposed through `browser-use.routes.ts:62-89`.

`getPlaywright` loads the optional `playwright` package with `require` and returns `null` on failure, which is how `playwrightInstalled` is determined [`browser-use.service.ts:159-165`].

Sources: `server/modules/browser-use/browser-use.service.ts:143-165`, `src/modules/browser-use/BrowserUsePanel.tsx:165-172`, `server/modules/browser-use/browser-use.routes.ts:62-114`

## Testing

| Test file | Coverage | Lines |
|---|---|---|
| `server/modules/browser-use/tests/browser-use.upload.test.ts` | Upload validation order and limits, runs without a browser | `:9-45` |
| `server/modules/browser-use/tests/browser-use.service.test.ts` | Empty session list at startup with no agent sessions | `:6-10` |

The upload tests exercise `agentUploadFiles` without a runtime because validation happens before the session lookup [`browser-use.upload.test.ts:9-10`]. There is no visible test for the panel component or for the click/type/key input route in the provided sources.

Sources: `server/modules/browser-use/tests/browser-use.upload.test.ts:9-45`, `server/modules/browser-use/tests/browser-use.service.test.ts:6-10`

## Authentication Context for Panel Requests

Panel calls go through `authenticatedFetch`, which attaches `Authorization: Bearer` unless the build is a platform build, where the session is a cookie [`src/shared/api.ts:25-31`]. A response carrying `X-Auth-Error` with 401 expires the session [`src/shared/api.ts:54-56`]. Agent calls use a different credential, the MCP bearer token, validated by `browser-use-mcp.routes.ts:15-23`, so agent traffic is not affected by user session expiry.

Sources: `src/shared/api.ts:16-59`, `server/modules/browser-use/browser-use-mcp.routes.ts:15-23`

Sources: `server/modules/browser-use/browser-use.service.ts`, `server/modules/browser-use/browser-use.routes.ts`, `server/modules/browser-use/browser-use-mcp.routes.ts`, `server/modules/browser-use/browser-use-mcp.ts`, `server/modules/browser-use/tests/browser-use.upload.test.ts`, `server/modules/browser-use/tests/browser-use.service.test.ts`, `src/modules/browser-use/BrowserUsePanel.tsx`, `src/shared/api.ts`, `src/shared/authToken.ts`, `src/shared/tests/authenticatedFetch.test.ts`

---

# Page: Styling, Theming and PWA

# Styling, Theming and PWA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.html](index.html)
- [public/logo-128.png](public/logo-128.png)
- [public/logo-256.png](public/logo-256.png)
- [public/logo-32.png](public/logo-32.png)
- [public/logo-512.png](public/logo-512.png)
- [public/logo-64.png](public/logo-64.png)
- [public/logo.svg](public/logo.svg)
- [public/manifest.json](public/manifest.json)
- [public/sw.js](public/sw.js)
- [src/index.css](src/index.css)
- [tailwind.config.js](tailwind.config.js)

</details>



## Purpose and Scope

This page describes the styling and PWA implementation visible in the provided files: Tailwind configuration, CSS design tokens, class-based dark-mode styling, mobile safe-area handling, app manifest, service-worker behavior, and icon references. [tailwind.config.js:1-92]()[src/index.css:1-222]()[index.html:1-56]()[public/manifest.json:1-61]()[public/sw.js:1-124]()

Sources: `tailwind.config.js`, `src/index.css`, `index.html`, `public/manifest.json`, `public/sw.js`

## Tailwind CSS Integration

Tailwind is configured in `tailwind.config.js` with class-based dark mode, content scanning for `index.html` and JavaScript/TypeScript files under `src`, and theme extensions for design tokens, spacing, animations, and typography. [tailwind.config.js:1-92]() The global stylesheet starts with the base, components, and utilities directives, then defines base-layer variables and global styles. [src/index.css:1-3]()[src/index.css:24-222]()

### Layer Structure

The provided stylesheet excerpt shows two `@layer base` blocks: the first establishes tokens and dark-mode overrides, and the second applies global element styles. [src/index.css:24-120]()[src/index.css:122-222]() The configuration adds Tailwind utilities for theme colors, safe-area spacing, and animation names. [tailwind.config.js:21-88]()

**Diagram: Tailwind configuration and global style flow**

```mermaid
graph TB
    "index.html" --> "tailwind.config.js content scan"
    "src/**/*.{js,ts,jsx,tsx}" --> "tailwind.config.js content scan"
    "tailwind.config.js content scan" --> "Tailwind generated styles"
    "src/index.css @tailwind directives" --> "Tailwind generated styles"
    "src/index.css @layer base" --> "CSS variables and global styles"
    "tailwind.config.js theme.extend" --> "Theme utilities and animations"
```

Sources: [index.html:1-56]()[tailwind.config.js:1-92]()[src/index.css:1-3]()[src/index.css:24-222]()

### Global Tailwind Directives

| Directive | Role in the stylesheet |
|---|---|
| `@tailwind base` | Includes Tailwind base styles. [src/index.css:1]() |
| `@tailwind components` | Includes Tailwind component styles. [src/index.css:2]() |
| `@tailwind utilities` | Includes Tailwind utility styles. [src/index.css:3]() |

Sources: `src/index.css`

### Theme and Layout Extensions

The Tailwind theme maps color utilities such as `background`, `foreground`, `primary`, `muted`, `border`, and `card` to HSL values derived from CSS custom properties. [tailwind.config.js:21-55]() It also derives `lg`, `md`, and `sm` border radii from `--radius`, and exposes spacing keys for the safe-area bottom inset and the computed mobile navigation total. [tailwind.config.js:56-64]()

The configured container is centered, uses `2rem` horizontal padding, and defines a `2xl` breakpoint width of `1400px`. [tailwind.config.js:9-15]() The font families map Tailwind’s `sans` stack to Encode Sans with system fallbacks, and `serif` to Merriweather with serif fallbacks. [tailwind.config.js:16-20]()

The configuration defines `shimmer`, dialog overlay/content, and bottom-sheet animations, and enables `@tailwindcss/typography`. [tailwind.config.js:65-91]()

Sources: `tailwind.config.js`

## CSS Variable System

The design-token system is defined in `src/index.css` under `:root`, with corresponding Tailwind color names mapped in `tailwind.config.js`. [src/index.css:24-75]()[tailwind.config.js:21-55]() The token values are HSL components, allowing Tailwind color definitions to wrap them in `hsl(...)`. [tailwind.config.js:21-55]()

### Theme Variable Architecture

The light-mode root tokens include background and foreground colors; card and popover surfaces; primary, secondary, muted, accent, and destructive colors; border, input, and ring colors; and the shared `--radius` value. [src/index.css:24-45]() The same root scope defines navigation-specific tokens, safe-area variables, mobile navigation dimensions, and header padding calculations. [src/index.css:47-74]()

The `.dark` selector overrides the primary color tokens and navigation tokens, while preserving the same variable names used by Tailwind mappings. [src/index.css:87-119]()

**Diagram: Design tokens from CSS declarations to Tailwind utilities**

```mermaid
graph LR
    "src/index.css :root" --> "CSS custom properties"
    "CSS custom properties" --> "tailwind.config.js hsl(var(--token))"
    "tailwind.config.js color names" --> "Tailwind color utilities"
    "src/index.css .dark" --> "Dark token overrides"
    "Dark token overrides" --> "Tailwind color utilities"
```

Sources: [src/index.css:24-119]()[tailwind.config.js:21-55]()

### Navigation Design Tokens

Navigation tokens cover translucent backgrounds, blur and saturation, tab glow and ring effects, floating-element shadows and rings, divider color, and input background and focus ring. [src/index.css:47-57]() The `.dark` block supplies alternate values for these navigation tokens. [src/index.css:108-119]()

| Token group | Examples | Role |
|---|---|---|
| Glass effect | `--nav-glass-bg`, `--nav-glass-blur`, `--nav-glass-saturate` | Navigation surface opacity and blur/saturation settings. [src/index.css:47-50]() |
| Tab emphasis | `--nav-tab-glow`, `--nav-tab-ring` | Tab glow and ring values. [src/index.css:51-52]() |
| Floating surface | `--nav-float-shadow`, `--nav-float-ring` | Shadow and ring values for floating navigation elements. [src/index.css:53-54]() |
| Navigation details | `--nav-divider-color`, `--nav-input-bg`, `--nav-input-focus-ring` | Divider and navigation-input appearance. [src/index.css:55-57]() |

Sources: `src/index.css`

## Safe Area Insets and PWA Optimization

`src/index.css` defines custom properties for the top, right, bottom, and left safe-area insets using `env(safe-area-inset-*)`. [src/index.css:59-63]() For older iOS implementations that support the legacy `constant(...)` syntax, an `@supports` block replaces those custom-property values. [src/index.css:77-85]()

The stylesheet defines `--mobile-nav-height`, `--mobile-nav-padding`, and `--mobile-nav-total`; the total combines the bar height, padding, and bottom safe-area inset. [src/index.css:65-70]() Header spacing is similarly expressed using `--header-safe-area-top`, `--header-base-padding`, and `--header-total-padding`. [src/index.css:71-74]()

### Standalone and PWA Layout Rules

The viewport meta tag includes `viewport-fit=cover`, enabling layout to account for the full device viewport. [index.html:4-7]() In standalone display mode, the `#root` element receives top and horizontal safe-area padding where the browser supports `env(...)`. [src/index.css:159-168]() The stylesheet also defines a `body.pwa-mode` rule that applies horizontal safe-area padding to `#root`, sets its height, and hides overflow. [src/index.css:170-176]()

When `body` has the `pwa-mode` class, fixed full-inset elements receive a top offset based on `--header-total-padding` and horizontal offsets based on the safe-area variables. [src/index.css:178-184]()

**Diagram: Mobile viewport configuration and safe-area styling**

```mermaid
flowchart TD
    "index.html viewport-fit=cover" --> "Browser exposes safe-area insets"
    "src/index.css env(safe-area-inset-*)" --> "Safe-area CSS variables"
    "Legacy iOS constant() support" --> "Safe-area CSS variables"
    "Safe-area CSS variables" --> "--mobile-nav-total"
    "Safe-area CSS variables" --> "--header-total-padding"
    "display-mode: standalone" --> "#root safe-area padding"
    "body.pwa-mode" --> "#root and fixed inset adjustments"
```

Sources: [index.html:4-7]()[src/index.css:59-85]()[src/index.css:65-74]()[src/index.css:159-184]()

Sources: `index.html`, `src/index.css`

## Dark Mode Implementation

Tailwind’s dark-mode strategy is configured as `["class"]`, so dark styles are activated through a `.dark` class rather than a media-query strategy. [tailwind.config.js:1-4]() In `src/index.css`, `.dark` overrides the color and navigation custom properties defined for `:root`. [src/index.css:24-57]()[src/index.css:87-119]()

The global stylesheet applies `bg-background` and `text-foreground` to `body`, and applies `border-border` to all elements. [src/index.css:122-137]() Because those Tailwind colors resolve through custom properties, the `.dark` overrides change the values used by those utilities. [tailwind.config.js:21-55]()[src/index.css:87-106]()

**Diagram: Class-based dark-mode token flow**

```mermaid
flowchart LR
    "tailwind.config.js darkMode class" --> ".dark class selector"
    ":root token values" --> "Tailwind hsl(var(--token)) mappings"
    ".dark token overrides" --> "Tailwind hsl(var(--token)) mappings"
    "Tailwind hsl(var(--token)) mappings" --> "body bg-background text-foreground"
    "Tailwind hsl(var(--token)) mappings" --> "Global border-border"
```

Sources: [tailwind.config.js:1-4]()[tailwind.config.js:21-55]()[src/index.css:24-45]()[src/index.css:87-106]()[src/index.css:122-137]()

Sources: `tailwind.config.js`, `src/index.css`

## Service Worker and Notifications

`index.html` links to `/manifest.json` and registers `/sw.js` after the page load event when the browser exposes `navigator.serviceWorker`. [index.html:18-20]()[index.html:41-54]() The worker’s cache name is `claude-ui-v2`; its install event adds `/manifest.json` to that cache and calls `skipWaiting()`. [public/sw.js:1-16]()

### Service Worker Caching Strategy

The worker does not intercept URLs containing `/api/` or `/ws`. [public/sw.js:18-25]() Navigation requests use the network first; if the fetch fails, the worker returns an offline HTML response. [public/sw.js:27-37]() Requests under `/assets/` use a cache-first strategy, populating the cache with a cloned network response when no cached response is found. [public/sw.js:39-52]() Other requests use network-first behavior with a cache lookup as the fallback. [public/sw.js:54-58]()

On activation, the worker deletes caches whose names do not match `CACHE_NAME`, then claims clients. [public/sw.js:60-72]()

**Diagram: Service-worker registration and request handling**

```mermaid
flowchart TD
    "index.html window load" --> "navigator.serviceWorker.register('/sw.js')"
    "public/sw.js install" --> "Cache /manifest.json"
    "Fetch /api/ or /ws" --> "Do not intercept"
    "Navigation request" --> "Network first"
    "Navigation network failure" --> "Offline HTML response"
    "Request under /assets/" --> "Cache first"
    "Other request" --> "Network first, cache fallback"
    "public/sw.js activate" --> "Delete older caches and claim clients"
```

Sources: [index.html:41-54]()[public/sw.js:1-72]()

### Push Notifications and Click Navigation

For push events with data, the worker attempts to parse a JSON payload; if parsing fails, it uses the text payload as the notification body. [public/sw.js:74-83]() Notification options include `/logo-256.png` as the icon and `/logo-128.png` as the badge, alongside payload data and a tag. [public/sw.js:85-92]()

On notification click, the worker closes the notification and derives a destination from `sessionId`, defaulting to `/`. [public/sw.js:99-106]() It focuses an existing same-origin window and posts a `notification:navigate` message containing the session, provider, and destination; if no matching window exists, it opens the destination in a new window. [public/sw.js:107-124]()

Sources: `public/sw.js`

## Manifest and Icons

The manifest identifies the application as “CloudCLI UI,” sets `/` as both the start URL and scope, and requests standalone display with portrait-primary orientation. [public/manifest.json:1-10]() It lists PNG app icons from 72×72 through 512×512, each marked with the `maskable any` purpose. [public/manifest.json:11-60]()

`index.html` links to `/favicon.svg` and `/favicon.png`, references `/manifest.json`, and declares iOS touch icons at 152×152 and 192×192. [index.html:5-6]()[index.html:18-28]() The provided `public/logo.svg` is a 32×32 mark with a rounded blue square and a white outlined chat shape. [public/logo.svg:1-17]() The worker uses `/logo-256.png` and `/logo-128.png` for push-notification icon and badge assets. [public/sw.js:85-89]()

Sources: [public/manifest.json:1-61]()[index.html:5-6]()[index.html:18-28]()[public/logo.svg:1-17]()[public/sw.js:85-89]()

## Transition and Animation System

The base stylesheet first sets `transition: none` on all elements. [src/index.css:122-127]() It then defines 150ms transitions for interactive elements and `.transition-all`, and 200ms color, background, and border transitions for a listed set of common elements. [src/index.css:186-206]() Separate utility classes specify transform, opacity, and scale transitions. [src/index.css:208-222]()

Tailwind configuration separately defines `shimmer`, dialog overlay/content, and bottom-sheet animations. [tailwind.config.js:65-88]() The global stylesheet also defines the `spin` keyframes and a WebKit-prefixed version near the beginning of the file. [src/index.css:5-22]()

| Transition or animation | Definition |
|---|---|
| Interactive transitions | 150ms cubic-bezier transition for buttons, links, inputs, textareas, selects, `[role="button"]`, and `.transition-all`. [src/index.css:186-195]() |
| Color transitions | 200ms `ease-in-out` transitions for background color, border color, and text color on the listed elements. [src/index.css:197-206]() |
| Transform, opacity, scale | `.transition-transform`, `.transition-opacity`, and `.transition-scale` define their respective transition properties. [src/index.css:208-222]() |
| Tailwind animations | `shimmer`, dialog overlay/content, and bottom-sheet animations are mapped to animation utilities. [tailwind.config.js:65-88]() |
| Spinner keyframes | `spin` and `-webkit-keyframes spin` rotate from 0 to 360 degrees. [src/index.css:5-22]() |

Sources: `src/index.css`, `tailwind.config.js`

---

# Page: Configuration, Settings and Extensibility

# Configuration, Settings and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/i18n/locales/de/settings.json](src/modules/i18n/locales/de/settings.json)
- [src/modules/i18n/locales/en/settings.json](src/modules/i18n/locales/en/settings.json)
- [src/modules/i18n/locales/es/settings.json](src/modules/i18n/locales/es/settings.json)
- [src/modules/i18n/locales/fr/settings.json](src/modules/i18n/locales/fr/settings.json)
- [src/modules/i18n/locales/id/settings.json](src/modules/i18n/locales/id/settings.json)
- [src/modules/i18n/locales/it/settings.json](src/modules/i18n/locales/it/settings.json)
- [src/modules/i18n/locales/ja/settings.json](src/modules/i18n/locales/ja/settings.json)
- [src/modules/i18n/locales/ko/settings.json](src/modules/i18n/locales/ko/settings.json)
- [src/modules/i18n/locales/ru/settings.json](src/modules/i18n/locales/ru/settings.json)
- [src/modules/i18n/locales/tr/settings.json](src/modules/i18n/locales/tr/settings.json)
- [src/modules/i18n/locales/zh-CN/settings.json](src/modules/i18n/locales/zh-CN/settings.json)
- [src/modules/i18n/locales/zh-TW/settings.json](src/modules/i18n/locales/zh-TW/settings.json)
- [src/modules/mcp/McpServerFormModal.tsx](src/modules/mcp/McpServerFormModal.tsx)
- [src/modules/plugins/PluginSettingsTab.tsx](src/modules/plugins/PluginSettingsTab.tsx)
- [src/modules/provider-auth/ProviderLoginModal.tsx](src/modules/provider-auth/ProviderLoginModal.tsx)
- [src/modules/settings/Settings.tsx](src/modules/settings/Settings.tsx)
- [src/shared/ui/ActionMenu.tsx](src/shared/ui/ActionMenu.tsx)

</details>



## Purpose and scope

This page maps the user-facing configuration areas and extensibility entry points in CloudCLI. It is an overview: settings and preferences shape the interface, authentication and credentials connect users to providers, and plugins extend the workspace. The settings translations expose areas including agents, appearance, API and tokens, tasks, notifications, plugins, and about; detailed implementation is covered by the child pages below. [src/modules/i18n/locales/en/settings.json:125-137]()

Sources: [src/modules/i18n/locales/en/settings.json:125-137]()

## Settings and configuration at a glance

The Settings interface groups configuration into named tabs, while Quick Settings offers a smaller set of frequently adjusted controls. The available labels cover appearance, tool display, and input behavior; other settings labels include account, permissions, MCP servers, skills, voice, notifications, and tasks. These labels describe the UI surface, not the implementation or persistence mechanism for each setting. [src/modules/i18n/locales/en/settings.json:3-9]()[src/modules/i18n/locales/en/settings.json:68-80]()[src/modules/i18n/locales/en/settings.json:125-140]()

**Diagram: Settings concepts mapped to translation keys**

```mermaid
flowchart LR
    UserSettings["User settings"]
    SettingsTabs["Settings tabs"]
    QuickSettings["Quick Settings"]
    Account["Account"]
    Permissions["Permissions"]
    MCP["MCP Servers"]
    Skills["Skills"]
    Appearance["Appearance"]
    Voice["Voice"]
    Notifications["Notifications"]
    Tasks["Tasks"]
    Plugins["Plugins"]
    ToolDisplay["Tool Display"]
    InputSettings["Input Settings"]

    UserSettings --> SettingsTabs
    UserSettings --> QuickSettings
    SettingsTabs --> Account
    SettingsTabs --> Permissions
    SettingsTabs --> MCP
    SettingsTabs --> Skills
    SettingsTabs --> Appearance
    SettingsTabs --> Voice
    SettingsTabs --> Notifications
    SettingsTabs --> Tasks
    SettingsTabs --> Plugins
    QuickSettings --> Appearance
    QuickSettings --> ToolDisplay
    QuickSettings --> InputSettings
```

Sources: [src/modules/i18n/locales/en/settings.json:3-9]()[src/modules/i18n/locales/en/settings.json:68-80]()[src/modules/i18n/locales/en/settings.json:125-140]()

For details, see [Settings Module and Tabs](#6.1) and [User Preferences and Quick Settings](#6.2).

## Authentication, credentials and provider access

The settings labels include an API & Tokens area, and the repository includes a provider login modal. Together, these point to a configuration surface for credentials and provider access; the available content here does not establish the underlying authentication flow or storage behavior. For those implementation details, see [Authentication, API Keys and Provider Login](#6.3). [src/modules/i18n/locales/en/settings.json:125-137]()[src/modules/provider-auth/ProviderLoginModal.tsx]()

Sources: [src/modules/i18n/locales/en/settings.json:125-137]()[src/modules/provider-auth/ProviderLoginModal.tsx]()

**Diagram: Credential and provider-login concepts mapped to code entities**

```mermaid
flowchart LR
    User["User"]
    SettingsTabs["Settings tabs"]
    APITokens["API & Tokens"]
    ProviderLogin["ProviderLoginModal.tsx"]
    ProviderAccess["Provider access"]

    User --> SettingsTabs
    SettingsTabs --> APITokens
    User --> ProviderLogin
    APITokens --> ProviderAccess
    ProviderLogin --> ProviderAccess
```

Sources: [src/modules/i18n/locales/en/settings.json:125-137]()[src/modules/provider-auth/ProviderLoginModal.tsx]()

## Extensibility and related configuration

The settings labels include Plugins and Tasks, while `PluginSettingsTab.tsx` defines recommended plugin entries, including official starter and terminal recommendations. The available source establishes the plugin settings UI and recommendations, but not the full plugin lifecycle or TaskMaster implementation. See [Plugin System](#6.4) for plugin details; consult the relevant task configuration documentation for TaskMaster specifics. [src/modules/i18n/locales/en/settings.json:125-137]()[src/modules/plugins/PluginSettingsTab.tsx:27-66]()

Sources: [src/modules/i18n/locales/en/settings.json:125-137]()[src/modules/plugins/PluginSettingsTab.tsx:27-66]()

Notifications are another settings area: the translated UI includes browser and desktop notification controls, event types, and webhook configuration labels. The webhook UI also exposes a signing-secret concept. Delivery behavior and failure handling are covered in [Notifications and Webhooks](#6.5). [src/modules/i18n/locales/en/settings.json:138-190]()

Sources: [src/modules/i18n/locales/en/settings.json:138-190]()

## Child pages

- [Settings Module and Tabs](#6.1) — Settings shell, tabs, and save status.
- [User Preferences and Quick Settings](#6.2) — Preference controls and persistence.
- [Authentication, API Keys and Provider Login](#6.3) — Authentication, credentials, and provider login.
- [Plugin System](#6.4) — Plugin manifests, installation, backends, and settings UI.
- [Notifications and Webhooks](#6.5) — Notification channels and webhook delivery.

Sources: [src/modules/i18n/locales/en/settings.json:68-80]()[src/modules/i18n/locales/en/settings.json:125-190]()[src/modules/plugins/PluginSettingsTab.tsx:27-66]()

---

# Page: Settings Module and Tabs

# Settings Module and Tabs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/i18n/locales/de/settings.json](src/modules/i18n/locales/de/settings.json)
- [src/modules/i18n/locales/en/settings.json](src/modules/i18n/locales/en/settings.json)
- [src/modules/i18n/locales/es/settings.json](src/modules/i18n/locales/es/settings.json)
- [src/modules/i18n/locales/fr/settings.json](src/modules/i18n/locales/fr/settings.json)
- [src/modules/i18n/locales/id/settings.json](src/modules/i18n/locales/id/settings.json)
- [src/modules/i18n/locales/it/settings.json](src/modules/i18n/locales/it/settings.json)
- [src/modules/i18n/locales/ja/settings.json](src/modules/i18n/locales/ja/settings.json)
- [src/modules/i18n/locales/ko/settings.json](src/modules/i18n/locales/ko/settings.json)
- [src/modules/i18n/locales/ru/settings.json](src/modules/i18n/locales/ru/settings.json)
- [src/modules/i18n/locales/tr/settings.json](src/modules/i18n/locales/tr/settings.json)
- [src/modules/i18n/locales/zh-CN/settings.json](src/modules/i18n/locales/zh-CN/settings.json)
- [src/modules/i18n/locales/zh-TW/settings.json](src/modules/i18n/locales/zh-TW/settings.json)
- [src/modules/mcp/McpServerFormModal.tsx](src/modules/mcp/McpServerFormModal.tsx)
- [src/modules/plugins/PluginSettingsTab.tsx](src/modules/plugins/PluginSettingsTab.tsx)
- [src/modules/provider-auth/ProviderLoginModal.tsx](src/modules/provider-auth/ProviderLoginModal.tsx)
- [src/modules/settings/Settings.tsx](src/modules/settings/Settings.tsx)
- [src/modules/settings/tabs/AppearanceSettingsTab.tsx](src/modules/settings/tabs/AppearanceSettingsTab.tsx)
- [src/modules/sidebar/SidebarSessionItem.tsx](src/modules/sidebar/SidebarSessionItem.tsx)
- [src/modules/sidebar/tests/mobileSessionFork.test.tsx](src/modules/sidebar/tests/mobileSessionFork.test.tsx)
- [src/modules/sidebar/tests/sessionBulkSelection.test.ts](src/modules/sidebar/tests/sessionBulkSelection.test.ts)
- [src/modules/sidebar/tests/sessionDoubleClickRename.test.tsx](src/modules/sidebar/tests/sessionDoubleClickRename.test.tsx)
- [src/modules/sidebar/tests/sessionRowBackgroundWork.test.tsx](src/modules/sidebar/tests/sessionRowBackgroundWork.test.tsx)
- [src/shared/tests/uiPreferences.test.ts](src/shared/tests/uiPreferences.test.ts)
- [src/shared/ui/ActionMenu.tsx](src/shared/ui/ActionMenu.tsx)
- [src/shared/uiPreferences.ts](src/shared/uiPreferences.ts)

</details>



The Settings module provides a comprehensive configuration interface organized into a tab-based shell. It allows users to manage agent integrations, account details, tool permissions, MCP servers, skills, appearance, notifications, voice synthesis options, and system metadata.

For related configuration areas, see:
- [6.2 User Preferences and Quick Settings]()
- [6.3 Authentication, API Keys and Provider Login]()
- [6.4 Plugin System]()

## Purpose and Scope

The Settings module is implemented as a modal overlay controlled by `useSettingsController.ts`, which orchestrates state synchronization across multiple provider configurations, user preferences, and persistence layers.

```mermaid
graph TB
    subgraph "UI Layer"
        Settings["Settings.tsx"]
        Sidebar["SettingsSidebar.tsx"]
        TabContent["Tab Content Area"]
    end

    subgraph "Controller & State"
        Controller["useSettingsController.ts"]
        AuthHook["useProviderAuthStatus.ts"]
    end

    subgraph "Configuration Tabs"
        Agents["AgentsSettingsTab.tsx"]
        Appearance["AppearanceSettingsTab.tsx"]
        Notifications["NotificationsSettingsTab.tsx"]
        MCP["McpSettingsTab.tsx"]
    end

    subgraph "Persistence"
        LS["localStorage"]
        Backend["Backend API<br/>/api/settings/*<br/>/api/user/*"]
    end

    Settings --> Controller
    Settings --> Sidebar
    Settings --> TabContent
    
    Controller --> AuthHook
    Sidebar -- "activeTab state" --> TabContent
    
    TabContent --> Agents
    TabContent --> Appearance
    TabContent --> Notifications
    TabContent --> MCP

    Agents --> AuthHook
    Appearance --> LS
    Notifications --> Backend
```

**Diagram: Settings Component Architecture**

Sources: [src/modules/i18n/locales/en/settings.json:1-137](), [src/modules/plugins/PluginSettingsTab.tsx:1-40]()

## Settings Shell and Navigation

The settings interface is wrapped in a main shell component that renders the `SettingsSidebar` alongside a dynamic content pane. Navigation state determines which individual tab component is mounted.

```mermaid
graph LR
    subgraph "Code Entity Space"
        Shell["Settings.tsx"] --> SB["SettingsSidebar.tsx"]
        SB --> Ctrl["useSettingsController.ts"]
        Ctrl --> Tabs["Tab Components (agents, account, permissions, mcp, skills, appearance, notifications, voice, about)"]
        Tabs --> Store["localStorage & /api/settings/*"]
    end
    
    subgraph "Natural Language Space"
        UserClick["User clicks settings tab"] --> Navigation["Active Tab Switches"]
        Navigation --> ComponentMount["Render Specific Tab"]
        ComponentMount --> PersistChange["Save Status Updates"]
    end

    UserClick -.-> Shell
    Navigation -.-> SB
    ComponentMount -.-> Tabs
    PersistChange -.-> Store
```

**Diagram: Navigation and Persistence Flow**

Sources: [src/modules/i18n/locales/en/settings.json:3-9](), [src/modules/i18n/locales/en/settings.json:125-137]()

## Tab Components Overview

The settings module organizes its configuration options into distinct tabs defined by localization keys and component renderers:

1. **Agents**: Manages provider-specific agent settings, run flags, and CLI connection statuses [src/modules/i18n/locales/en/settings.json:127]().
2. **Account**: Handles user profile attributes, display language choices (`languageLabel`), username, and email fields [src/modules/i18n/locales/en/settings.json:10-19]().
3. **Permissions**: Manages tool execution permissions, automatic approval rules, and sandbox isolation boundaries.
4. **MCP Servers**: Configures Model Context Protocol servers, supporting user and project scopes, custom JSON configuration, and connection testing (`mcp.testConnection`) [src/modules/i18n/locales/en/settings.json:20-36]().
5. **Skills**: Configures custom slash commands and agent skill packages.
6. **Appearance**: Controls dark mode, editor themes, word wrap, minimap visibility, line numbers, and font size [src/modules/i18n/locales/en/settings.json:38-47]().
7. **Notifications**: Configures Web Push notifications, desktop alerts, sound tones, event types (action required, run stopped, run failed), and webhook dispatching with signing secrets [src/modules/i18n/locales/en/settings.json:138-190]().
8. **Voice**: Configures speech-to-text (STT) and text-to-speech (TTS) via OpenAI-compatible audio backends (base URL, API keys, models, and audio format) [src/modules/i18n/locales/en/settings.json:53-66]().
9. **About**: Displays version information, build details, update checks, and links to documentation [src/modules/i18n/locales/en/settings.json:136]().

Sources: [src/modules/i18n/locales/en/settings.json:10-67](), [src/modules/i18n/locales/en/settings.json:125-190]()

## Save Status and Persistence

Changes made across settings tabs trigger state updates managed by `useSettingsController`. Persistence operates through dual channels:
- **Client-Side Storage**: Visual preferences and editor configurations (e.g., word wrap, font size, theme) are stored directly in `localStorage`.
- **Backend API**: Account metadata, webhook endpoints, and server-scoped configurations are submitted via REST endpoints (`/api/settings/*` and `/api/user/*`). Visual save indicators (`saveChanges`, `saving`, `saved`) provide feedback during asynchronous write operations [src/modules/i18n/locales/en/settings.json:48-52](), [src/modules/i18n/locales/en/settings.json:176-178]().

Sources: [src/modules/i18n/locales/en/settings.json:48-52](), [src/modules/i18n/locales/en/settings.json:176-178]()

---

# Page: User Preferences and Quick Settings

# User Preferences and Quick Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/modules/database/repositories/session-drafts.db.ts](server/modules/database/repositories/session-drafts.db.ts)
- [server/modules/database/tests/user-preferences.db.integration.test.ts](server/modules/database/tests/user-preferences.db.integration.test.ts)
- [server/modules/user/tests/user.routes.test.ts](server/modules/user/tests/user.routes.test.ts)
- [server/modules/user/tests/user.service.test.ts](server/modules/user/tests/user.service.test.ts)
- [server/modules/user/user.module.ts](server/modules/user/user.module.ts)
- [server/modules/user/user.routes.ts](server/modules/user/user.routes.ts)
- [server/modules/user/user.service.ts](server/modules/user/user.service.ts)
- [server/shared/tests/read-queued-chat-message.test.ts](server/shared/tests/read-queued-chat-message.test.ts)
- [src/modules/settings/tabs/AppearanceSettingsTab.tsx](src/modules/settings/tabs/AppearanceSettingsTab.tsx)
- [src/modules/sidebar/SidebarSessionItem.tsx](src/modules/sidebar/SidebarSessionItem.tsx)
- [src/modules/sidebar/tests/mobileSessionFork.test.tsx](src/modules/sidebar/tests/mobileSessionFork.test.tsx)
- [src/modules/sidebar/tests/sessionBulkSelection.test.ts](src/modules/sidebar/tests/sessionBulkSelection.test.ts)
- [src/modules/sidebar/tests/sessionDoubleClickRename.test.tsx](src/modules/sidebar/tests/sessionDoubleClickRename.test.tsx)
- [src/modules/sidebar/tests/sessionRowBackgroundWork.test.tsx](src/modules/sidebar/tests/sessionRowBackgroundWork.test.tsx)
- [src/shared/tests/uiPreferences.test.ts](src/shared/tests/uiPreferences.test.ts)
- [src/shared/uiPreferences.ts](src/shared/uiPreferences.ts)

</details>



This page covers how user-facing preferences are modeled, stored, and served: the boolean UI preference set in `src/shared/uiPreferences.ts`, the Appearance settings tab, the server-side user module that owns preference and draft persistence, and the `session_drafts` storage behind composer drafts and queued messages. It also covers the Quick Settings surface.

The previous revision described browser `localStorage` persistence and `src/components/*.jsx` paths. Those paths no longer match the codebase. Preferences are now served from the server-backed preference store, and the frontend lives under `src/modules` and `src/shared`. `QuickSettingsPanel`'s current source was not among the files reviewed for this revision, so its details are not restated here beyond what the other modules confirm.

## Preference Model and Defaults

The boolean UI preferences are defined in one type and one defaults object. Every other layer (reducer, storage read, settings UI) derives its keys from these.

| Key | Default | Purpose (from usage) |
|---|---|---|
| `showRawParameters` | `false` | Show raw tool parameters |
| `showThinking` | `true` | Show model reasoning blocks |
| `sendByCtrlEnter` | `false` | Composer sends on Ctrl+Enter rather than Enter |
| `sidebarVisible` | `true` | Sidebar visibility |
| `keepProjectsExpanded` | `false` | Keep multiple projects expanded in the sidebar |
| `voiceEnabled` | `false` | Voice input |

`UiPreferences` and `UiPreferenceKey` are exported from `src/shared/uiPreferences.ts` [src/shared/uiPreferences.ts:12-21]. `DEFAULTS` holds the values above [src/shared/uiPreferences.ts:27-34]. `PREFERENCE_KEYS` and `VALID_KEYS` are derived from `DEFAULTS`, so unknown keys cannot be written into the stored blob [src/shared/uiPreferences.ts:36-38].

`parseBoolean` accepts real booleans and the strings `'true'`/`'false'`, because older versions wrote strings. Any other value falls back to the caller's default [src/shared/uiPreferences.ts:40-52].

Sources: `src/shared/uiPreferences.ts:12-52`

## Storage Read Path

`readStoredUiPreferences` reads the single `uiPreferences` blob through `readUserPreference` from `@/shared/userSettings` [src/shared/uiPreferences.ts:1], [src/shared/uiPreferences.ts:59-60]. It then reduces over `PREFERENCE_KEYS`, coercing each stored value and filling defaults for anything never set [src/shared/uiPreferences.ts:62-65].

The function is synchronous by design. The file header states that sidebar visibility and the composer send-key are needed on the first render [src/shared/uiPreferences.ts:54-58]. The header also says the values live in `auth.db` through the preference store, so a toggle made on one device applies on the next [src/shared/uiPreferences.ts:7-8].

Sources: `src/shared/uiPreferences.ts:1-8`, `src/shared/uiPreferences.ts:54-66`

## Reducer Semantics

`uiPreferencesReducer` handles two action types [src/shared/uiPreferences.ts:68-103]:

- **`set`** validates the key, coerces the value with `parseBoolean` using the current state as fallback, and returns the same object when the value is unchanged [src/shared/uiPreferences.ts:73-82]. The same-object return prevents consumer re-renders on no-op writes [src/shared/uiPreferences.ts:80].
- **`set_many`** applies every changed key in one pass and returns the original state if nothing changed [src/shared/uiPreferences.ts:83-99]. This is the path used when another tab's update arrives.

The test suite pins these behaviors: a fresh install returns the documented defaults, string values are coerced, wrong-typed stored values fall back without throwing, and no-op writes keep identity [src/shared/tests/uiPreferences.test.ts:33-42], [src/shared/tests/uiPreferences.test.ts:53-65], [src/shared/tests/uiPreferences.test.ts:75-80].

The test header records the history: four independent `useReducer` instances reconciled through a `CustomEvent`, then one `localStorage` blob, then the server-backed store. Consolidation must keep the stored shape and the string/boolean coercion, or users lose settings on upgrade [src/shared/tests/uiPreferences.test.ts:12-18].

Sources: `src/shared/uiPreferences.ts:68-103`, `src/shared/tests/uiPreferences.test.ts:12-80`

## Preference Data Flow

```mermaid
sequenceDiagram
    participant Tab as "AppearanceSettingsTab"
    participant Ctx as "useSetUiPreference (UiPreferencesContext)"
    participant Red as "uiPreferencesReducer"
    participant Store as "userSettings writeUserPreference"
    participant API as "user.routes (/api/user)"
    participant Svc as "createUserService"
    participant DB as "userPreferencesDb.savePreferences"
    Tab->>Ctx: "setPreference('keepProjectsExpanded', value)"
    Ctx->>Red: "action type set, key keepProjectsExpanded"
    Red-->>Ctx: "next UiPreferences or same object"
    Ctx->>Store: "writeUserPreference('uiPreferences', next)"
    Store->>API: "persist preference blob"
    API->>Svc: "preferences.savePreferences(userId, updates)"
    Svc->>DB: "savePreferences(userId, updates)"
```

The diagram names are the identifiers used in the code. The client-side hop from `writeUserPreference` to the HTTP call is inferred from the module boundary, since `userSettings` was not among the reviewed files. The server side is confirmed by the dependency wiring below.

Sources: `src/modules/settings/tabs/AppearanceSettingsTab.tsx:34-35`, `src/shared/uiPreferences.ts:1`, `src/shared/uiPreferences.ts:59-60`, `server/modules/user/user.module.ts:48-51`

## Appearance Settings Tab

`AppearanceSettingsTab` is the default export rendered by the settings shell for the appearance tab [src/modules/settings/tabs/AppearanceSettingsTab.tsx:22-23]. It reads preferences through two hooks: `useUiPreferences` for values and `useSetUiPreference` for writes [src/modules/settings/tabs/AppearanceSettingsTab.tsx:3], [src/modules/settings/tabs/AppearanceSettingsTab.tsx:34-35].

Sections rendered, in order:

| Section | Control | Source of value |
|---|---|---|
| Theme | `<select>` with light, dark, system | `useTheme().themeMode` and `setThemeMode` [src/modules/settings/tabs/AppearanceSettingsTab.tsx:33], [src/modules/settings/tabs/AppearanceSettingsTab.tsx:39-57] |
| Language | `LanguageSelector` | `@/modules/i18n` [src/modules/settings/tabs/AppearanceSettingsTab.tsx:61] |
| Project sorting | `<select>` alphabetical or recent activity | `projectSortOrder` prop [src/modules/settings/tabs/AppearanceSettingsTab.tsx:65-81] |
| Sidebar | `SettingsToggle` for `keepProjectsExpanded` | `useUiPreferences` [src/modules/settings/tabs/AppearanceSettingsTab.tsx:83-96] |
| Code editor | Toggles for word wrap, minimap, line numbers; `<select>` for font size | `codeEditorSettings` prop [src/modules/settings/tabs/AppearanceSettingsTab.tsx:98-150] |

The theme and code-editor controls are not part of `UiPreferences`. Theme goes through `ThemeContext`, and code-editor settings come in as props from the parent. Only `keepProjectsExpanded` is written through `setPreference` [src/modules/settings/tabs/AppearanceSettingsTab.tsx:91].

Sources: `src/modules/settings/tabs/AppearanceSettingsTab.tsx:1-150`

## Quick Settings Surface

The Quick Settings panel exposes the same boolean preferences as the Appearance tab for in-chat access. The categories in the earlier revision were Appearance (dark mode), Tool Display (auto-expand tools, raw parameters, thinking), View Options (auto-scroll), and Input (send by Ctrl+Enter). Those controls map onto the `UiPreferences` keys above. The panel's current implementation was not reviewed, so treat the category layout as unverified until its source is checked.

Sources: `src/shared/uiPreferences.ts:12-19` (keys exposed to Quick Settings and the Settings dialog, per the type comment at line 11)

## Server User Module

`server/modules/user/user.module.ts` is the composition root for user routes. It builds one `userService` with `createUserService` and mounts `userRoutes` [server/modules/user/user.module.ts:37], [server/modules/user/user.module.ts:70].

Dependencies are injected as grouped objects:

| Group | Methods wired | Lines |
|---|---|---|
| `users` | `getGitConfig`, `updateGitConfig`, `completeOnboarding`, `hasCompletedOnboarding` | [server/modules/user/user.module.ts:38-47] |
| `preferences` | `getPreferences`, `savePreferences` on `userPreferencesDb` | [server/modules/user/user.module.ts:48-51] |
| `drafts` | `getDrafts`, `saveDraft`, `saveDraftText`, `appendQueuedMessage`, `clearQueuedMessage`, `deleteDraft` on `sessionDraftsDb` | [server/modules/user/user.module.ts:52-59] |
| Git globals | `readSystemGitConfig`, `applyGlobalGitConfig` | [server/modules/user/user.module.ts:60-64] |

`runGit` spawns `git` with `shell: false` and resolves stdout on exit code 0 [server/modules/user/user.module.ts:10-24]. `readSystemGitConfig` reads `user.name` and `user.email` globally, returning `null` for empty or failed reads [server/modules/user/user.module.ts:26-35].

The user router is tested by mounting `createUserRouter(service)` under `/api/user` on an Express app with a stub user middleware. Unexpected dependency calls throw, which makes the tests verify that each route touches only its intended dependency [server/modules/user/tests/user.routes.test.ts:17-70].

Sources: `server/modules/user/user.module.ts:1-71`, `server/modules/user/tests/user.routes.test.ts:17-70`

## Draft and Queued Message Routes

Composer drafts and queued messages are stored per `draft_scope`, which is a chat session scope. The routes and their behavior, as pinned by tests:

| Method and path | Behavior | Test lines |
|---|---|---|
| `POST /api/user/drafts/queued-message` | Appends a message for the signed-in user; returns `success`, `queuedMessage`, `appended` | [server/modules/user/tests/user.routes.test.ts:78-95] |
| same | 400 `INVALID_QUEUED_MESSAGE` when there is nothing to send | [server/modules/user/tests/user.routes.test.ts:97-108] |
| same | 409 `QUEUED_MESSAGE_NOT_COMBINABLE` when the waiting message cannot take the new one | [server/modules/user/tests/user.routes.test.ts:110-120] |
| `DELETE /api/user/drafts/queued-message` | Clears only the queued message, not draft text | [server/modules/user/tests/user.routes.test.ts:122-129] |
| `PUT /api/user/drafts` | Without a queued message, writes only text via `saveDraftText` | [server/modules/user/tests/user.routes.test.ts:131-138] |

The 409 case comes from the append dependency returning `null` for a scope whose waiting message contains a slash command [server/modules/user/tests/user.routes.test.ts:37].

```mermaid
sequenceDiagram
    participant Client as "composer queue action"
    participant Route as "POST /drafts/queued-message"
    participant Svc as "userService.appendQueuedMessage"
    participant Repo as "sessionDraftsDb.appendQueuedMessage"
    participant Row as "session_drafts row"
    Client->>Route: "scope, queuedMessage"
    Route->>Route: "readQueuedChatMessage check"
    alt "empty content and no attachments"
        Route-->>Client: "400 INVALID_QUEUED_MESSAGE"
    else "valid message"
        Route->>Svc: "appendQueuedMessage(userId, scope, message)"
        Svc->>Repo: "append"
        Repo->>Row: "merge with waiting message"
        alt "scope holds a slash command"
            Repo-->>Route: "null"
            Route-->>Client: "409 QUEUED_MESSAGE_NOT_COMBINABLE"
        else "combined"
            Repo-->>Route: "queuedMessage, appended"
            Route-->>Client: "200 success"
        end
    end
```

The branch on the empty check is inferred from the 400 test. The service-level calls are confirmed by the test stubs.

Sources: `server/modules/user/tests/user.routes.test.ts:17-138`, `server/modules/user/user.module.ts:52-59`

## Queued Message Storage

`sessionDraftsDb` in `server/modules/database/repositories/session-drafts.db.ts` stores a `draft_text` and an optional `queued_message` per `(user_id, draft_scope)`.

- `SessionDraftRecord` holds `scope`, `text`, `queuedMessage`, and `updatedAt` [server/modules/database/repositories/session-drafts.db.ts:10-15].
- `parseQueuedMessage` treats unparseable JSON as absent, not fatal [server/modules/database/repositories/session-drafts.db.ts:39-49].
- `mergeQueuedMessages` joins text with a blank line, concatenates attachments in order, and lets the later message's `options` win [server/modules/database/repositories/session-drafts.db.ts:57-64].
- `isSlashCommand` marks messages starting with `/`. A command cannot share a turn with other follow-ups, because text after it becomes its arguments [server/modules/database/repositories/session-drafts.db.ts:66-75].
- `getDrafts` returns all of a user's drafts, newest first, so switching sessions restores drafts written on another device without a round trip [server/modules/database/repositories/session-drafts.db.ts:107-127].
- `listQueuedMessages` joins against `sessions` so only real chat scopes are returned [server/modules/database/repositories/session-drafts.db.ts:133-149].
- `claimQueuedMessage` removes a queued turn only if its stored value is unchanged since listing, using the raw string as the claim token [server/modules/database/repositories/session-drafts.db.ts:152-161].
- `restoreQueuedMessage` runs in a transaction. If the user queued something after the claim, the restored message is merged in front of it rather than overwritten [server/modules/database/repositories/session-drafts.db.ts:170-187].

`readQueuedChatMessage` normalizes stored values. It accepts legacy `images` as `attachments`, drops non-object `options`, and returns `null` for an empty message [server/shared/tests/read-queued-chat-message.test.ts:6-28].

Sources: `server/modules/database/repositories/session-drafts.db.ts:10-187`, `server/shared/tests/read-queued-chat-message.test.ts:6-28`

## Known Gaps

- `userSettings` (`readUserPreference`, `writeUserPreference`, `resetUserPreferences`) and the client-side `UiPreferencesContext` were not in the reviewed set. Their internals are described only from their call sites.
- `userPreferencesDb` and `user.service.ts` method bodies were not reviewed. Persistence details beyond the wiring above are unverified.
- The `user-preferences.db.integration.test.ts` suite was listed but not read.

Sources: `src/shared/uiPreferences.ts:1`, `src/modules/settings/tabs/AppearanceSettingsTab.tsx:3`, `server/modules/user/user.module.ts:3`

---

# Page: Authentication, API Keys and Provider Login

# Authentication, API Keys and Provider Login

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/modules/browser-use/browser-use.routes.ts](server/modules/browser-use/browser-use.routes.ts)
- [server/modules/providers/list/claude/claude-auth.provider.ts](server/modules/providers/list/claude/claude-auth.provider.ts)
- [server/modules/providers/tests/claude-auth.test.ts](server/modules/providers/tests/claude-auth.test.ts)
- [src/modules/auth/context/AuthContext.tsx](src/modules/auth/context/AuthContext.tsx)
- [src/modules/auth/tests/authErrorMessages.test.tsx](src/modules/auth/tests/authErrorMessages.test.tsx)
- [src/modules/auth/tests/authTokenRefreshRemount.test.tsx](src/modules/auth/tests/authTokenRefreshRemount.test.tsx)
- [src/modules/browser-use/BrowserUsePanel.tsx](src/modules/browser-use/BrowserUsePanel.tsx)
- [src/modules/onboarding/Onboarding.tsx](src/modules/onboarding/Onboarding.tsx)
- [src/modules/onboarding/tests/onboardingErrorMessages.test.tsx](src/modules/onboarding/tests/onboardingErrorMessages.test.tsx)
- [src/modules/provider-auth/hooks/useProviderAuthStatus.ts](src/modules/provider-auth/hooks/useProviderAuthStatus.ts)
- [src/modules/provider-auth/tests/useProviderAuthStatusSubscriptionOverride.test.ts](src/modules/provider-auth/tests/useProviderAuthStatusSubscriptionOverride.test.ts)
- [src/modules/settings/tabs/agents-settings/sections/content/AccountContent.tsx](src/modules/settings/tabs/agents-settings/sections/content/AccountContent.tsx)
- [src/modules/settings/tests/accountContentSubscriptionOverride.test.tsx](src/modules/settings/tests/accountContentSubscriptionOverride.test.tsx)
- [src/shared/api.ts](src/shared/api.ts)
- [src/shared/authToken.ts](src/shared/authToken.ts)
- [src/shared/tests/authenticatedFetch.test.ts](src/shared/tests/authenticatedFetch.test.ts)
- [src/shared/tests/readApiErrorMessage.test.ts](src/shared/tests/readApiErrorMessage.test.ts)

</details>



## Purpose and Scope

This page documents the authentication and credential management architecture in CloudCLI. It covers two distinct security domains:
1. **System-Level Authentication**: User session state, JWT tokens, `AuthContext` state management, automatic token rotation, and the `authenticatedFetch` utility.
2. **AI Provider Credentials**: Detection, precedence rules, and status checks for external LLM CLI tools and API keys (focusing on Anthropic Claude, Cursor, Codex, and OpenCode), including credential priority overrides and account management UI components.

---

## 1. System-Level Authentication and JWT Flow

System access is secured via JSON Web Tokens (JWT). The frontend maintains session state through `AuthContext`, while network requests rely on `authenticatedFetch` to inject bearer tokens and handle automatic token rotation [src/shared/api.ts:16-59](), [src/modules/auth/context/AuthContext.tsx:93-110]().

### Token Lifecycle and Storage
Tokens are stored locally using `localStorage` through helpers defined in `src/shared/authToken.ts`. The client validates token expiration locally using claim parsing with a skew allowance (`TOKEN_EXPIRY_SKEW_MS`) to prevent clock-skew issues [src/shared/authToken.ts:25-62]().

```mermaid
graph TB
    subgraph "Client Storage & Transport"
        LocalStorage["localStorage (auth-token)"]
        AuthToken["authToken.ts (isAuthTokenExpired)"]
        Fetch["authenticatedFetch (api.ts)"]
    end
    
    subgraph "Backend Session"
        Middleware["authenticateToken middleware"]
        RefreshHeader["X-Refreshed-Token header"]
    end
    
    Fetch -->|"reads token"| AuthToken
    AuthToken -->|"validates claims"| LocalStorage
    Fetch -->|"Authorization: Bearer <token>"| Middleware
    Middleware -->|"issues X-Refreshed-Token"| RefreshHeader
    RefreshHeader -->|"storeAuthToken()"| LocalStorage
```

**Sources:** [src/shared/api.ts:16-59](), [src/shared/authToken.ts:25-108]()

### Automatic Token Refresh and Expiry
When an authenticated request is executed via `authenticatedFetch`, the response is scanned for an `X-Refreshed-Token` header. If present and validated via `isValidRefreshedToken`, the client automatically updates the stored token without resetting React context states [src/shared/api.ts:46-49](), [src/shared/authToken.ts:16-18](). If a `401 Unauthorized` status is returned along with an `X-Auth-Error` header (and not replayed from a stale cache), `expireAuthSession` triggers an immediate session teardown [src/shared/api.ts:54-56](), [src/shared/authToken.ts:74-79]().

**Sources:** [src/shared/api.ts:16-59](), [src/shared/authToken.ts:10-108]()

---

## 2. AI Provider Authentication and Credential Priority

AI provider credentials are managed via provider-specific modules under `server/modules/providers/list`. For Claude, `ClaudeProviderAuth` implements a strict precedence hierarchy matching the official Claude Code CLI behavior [server/modules/providers/list/claude/claude-auth.provider.ts:31-152]().

### Claude Credential Priority Order
The backend evaluates environment variables, settings files, and credential storage in a deterministic sequence to determine authentication status and method:

| Priority | Method | Source | Code Reference |
| :--- | :--- | :--- | :--- |
| **1a** | `api_key` | `process.env.ANTHROPIC_AUTH_TOKEN` | [server/modules/providers/list/claude/claude-auth.provider.ts:97-99]() |
| **1b** | `api_key` | `process.env.ANTHROPIC_API_KEY` | [server/modules/providers/list/claude/claude-auth.provider.ts:101-103]() |
| **1c** | `api_key` | `~/.claude/settings.json` (`env` block) | [server/modules/providers/list/claude/claude-auth.provider.ts:105-111]() |
| **2a** | `environment` | `process.env.CLAUDE_CODE_OAUTH_TOKEN` | [server/modules/providers/list/claude/claude-auth.provider.ts:143-145]() |
| **2b** | `credentials_file` | `~/.claude/.credentials.json` (OAuth) | [server/modules/providers/list/claude/claude-auth.provider.ts:159-189]() |

```mermaid
graph TB
    subgraph "Claude Provider Auth Workflow"
        Start["ClaudeProviderAuth.getStatus()"]
        CheckEnv["checkCredentials()"]
        FindKey["findApiKeyCredential()"]
        CheckFile["readCredentialsFile()"]
        SubOverride["SubscriptionOverride Detection"]
    end
    
    Start --> CheckEnv
    CheckEnv --> FindKey
    FindKey -->|"API Key Found"| SubOverride
    FindKey -->|"No API Key"| CheckFile
    SubOverride -->|"Checks ~/.claude/.credentials.json"| CheckFile
```

**Sources:** [server/modules/providers/list/claude/claude-auth.provider.ts:49-152]()

### Subscription Override Detection
To prevent unexpected billing issues where an API key silently overrides an active `claude /login` subscription (Issue #568), `ClaudeProviderAuth` checks whether an API key credential is active while a valid OAuth credential file also exists. If both are present, a `subscriptionOverride` object is attached to the `ProviderAuthStatus` payload [server/modules/providers/list/claude/claude-auth.provider.ts:131-138]().

**Sources:** [server/modules/providers/list/claude/claude-auth.provider.ts:119-152]()

---

## 3. Credential UI and Account Settings

The frontend provides account status visibility and management through the settings subsystem (`AccountContent` and `useProviderAuthStatus`) [src/modules/settings/tabs/agents-settings/sections/content/AccountContent.tsx:99-166]().

### Account Status and Warning Banners
The `AccountContent` component inspects the `ProviderAuthStatus` object returned by the server. When a subscription override is detected, it renders a warning alert (`SubscriptionOverrideNotice`) instructing the user on how to unset the colliding environment variable or settings entry [src/modules/settings/tabs/agents-settings/sections/content/AccountContent.tsx:69-96](), [src/modules/settings/tabs/agents-settings/sections/content/AccountContent.tsx:153-155]().

```mermaid
graph TB
    subgraph "Frontend UI Components"
        AccountUI["AccountContent.tsx"]
        Notice["SubscriptionOverrideNotice.tsx"]
        Hook["useProviderAuthStatus.ts"]
    end
    
    subgraph "Backend Routes & Providers"
        API["api.providers.authStatus()"]
        Provider["ClaudeProviderAuth.getStatus()"]
    end
    
    AccountUI -->|"invokes"| Hook
    Hook -->|"GET /api/providers/:agent/auth-status"| API
    API -->|"delegates to"| Provider
    Provider -->|"returns ProviderAuthStatus"| API
    API -->|"JSON payload"| Hook
    Hook -->|"renders status"| AccountUI
    AccountUI -->|"if subscriptionOverride present"| Notice
```

**Sources:** [src/modules/settings/tabs/agents-settings/sections/content/AccountContent.tsx:69-166](), [src/modules/provider-auth/hooks/useProviderAuthStatus.ts:1-100]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/modules/plugins/plugin-git.service.ts](server/modules/plugins/plugin-git.service.ts)
- [server/modules/plugins/plugin-registry.service.ts](server/modules/plugins/plugin-registry.service.ts)
- [server/modules/plugins/plugins.service.ts](server/modules/plugins/plugins.service.ts)
- [server/modules/plugins/tests/plugin-git-failures.test.ts](server/modules/plugins/tests/plugin-git-failures.test.ts)
- [server/modules/plugins/tests/plugins.service.test.ts](server/modules/plugins/tests/plugins.service.test.ts)
- [src/modules/i18n/locales/de/settings.json](src/modules/i18n/locales/de/settings.json)
- [src/modules/i18n/locales/en/settings.json](src/modules/i18n/locales/en/settings.json)
- [src/modules/i18n/locales/es/settings.json](src/modules/i18n/locales/es/settings.json)
- [src/modules/i18n/locales/fr/settings.json](src/modules/i18n/locales/fr/settings.json)
- [src/modules/i18n/locales/id/settings.json](src/modules/i18n/locales/id/settings.json)
- [src/modules/i18n/locales/it/settings.json](src/modules/i18n/locales/it/settings.json)
- [src/modules/i18n/locales/ja/settings.json](src/modules/i18n/locales/ja/settings.json)
- [src/modules/i18n/locales/ko/settings.json](src/modules/i18n/locales/ko/settings.json)
- [src/modules/i18n/locales/ru/settings.json](src/modules/i18n/locales/ru/settings.json)
- [src/modules/i18n/locales/tr/settings.json](src/modules/i18n/locales/tr/settings.json)
- [src/modules/i18n/locales/zh-CN/settings.json](src/modules/i18n/locales/zh-CN/settings.json)
- [src/modules/i18n/locales/zh-TW/settings.json](src/modules/i18n/locales/zh-TW/settings.json)
- [src/modules/plugins/PluginSettingsTab.tsx](src/modules/plugins/PluginSettingsTab.tsx)
- [src/modules/plugins/context/PluginsContext.tsx](src/modules/plugins/context/PluginsContext.tsx)
- [src/modules/plugins/tests/pluginGitErrors.test.tsx](src/modules/plugins/tests/pluginGitErrors.test.tsx)

</details>



The plugin system extends CloudCLI with frontend tabs and optional backend services. This page covers the plugin manifest and registry, Git-based installation and updates, backend process and WebSocket proxy, frontend context and settings UI, recommendations, and the starter plugin. The available source excerpts establish the settings UI and recommendation list; details of backend implementation below retain the prior page’s code references.

Sources: [src/modules/plugins/PluginSettingsTab.tsx:23-47](), [src/modules/plugins/PluginSettingsTab.tsx:49-66]()

## Plugin Architecture

Plugins have frontend and backend components. The frontend settings UI uses `usePlugins` from `PluginsContext` and works with the shared `Plugin` type. On the backend, the plugin routes, registry, Git service, and process manager provide the management and runtime paths described below.

Sources: [src/modules/plugins/PluginSettingsTab.tsx:23-25](), [server/modules/plugins/plugins.service.ts](), [server/modules/plugins/plugin-registry.service.ts](), [server/modules/plugins/plugin-git.service.ts]()

### Data Flow and Lifecycle

The lifecycle runs from discovery through installation and activation to frontend use:

1. **Discovery:** The plugin registry scans installed plugin directories and validates their manifests. [server/modules/plugins/plugin-registry.service.ts]()
2. **Installation:** The Git service installs a plugin from a repository and can build it when its package configuration provides a build script. [server/modules/plugins/plugin-git.service.ts]()
3. **Activation:** The plugin service and routes manage plugin state and start or stop any declared backend service. [server/modules/plugins/plugins.service.ts]()
4. **Frontend use:** `PluginsContext` exposes plugin data and operations to the UI; `PluginSettingsTab` consumes it through `usePlugins`. [src/modules/plugins/context/PluginsContext.tsx](), [src/modules/plugins/PluginSettingsTab.tsx:23-25]()

#### Plugin Lifecycle: Natural Language to Code Entities

Title: Plugin Lifecycle Components
```mermaid
flowchart LR
    User["User manages plugins"]
    UI["PluginSettingsTab"]
    Context["PluginsContext"]
    API["Plugin management routes"]
    Service["plugins.service.ts"]
    Registry["plugin-registry.service.ts"]
    Git["plugin-git.service.ts"]
    Manifest["manifest.json"]
    Runtime["Plugin backend process"]

    User --> UI
    UI --> Context
    Context --> API
    API --> Service
    Service --> Registry
    Service --> Git
    Registry --> Manifest
    Service --> Runtime
```
Sources: [src/modules/plugins/PluginSettingsTab.tsx:23-25](), [src/modules/plugins/context/PluginsContext.tsx](), [server/modules/plugins/plugins.service.ts](), [server/modules/plugins/plugin-registry.service.ts](), [server/modules/plugins/plugin-git.service.ts]()

## Plugin Manifest Format

Each plugin provides a `manifest.json` describing its identity and optional frontend and backend entry points. The registry validates manifests during discovery. The prior page documents the fields and validation constraints as follows. [server/modules/plugins/plugin-registry.service.ts]()

| Field | Type | Required | Description |
|---|---|---:|---|
| `name` | string | Yes | Plugin identifier. |
| `displayName` | string | Yes | Human-readable name shown in the interface. |
| `entry` | string | Yes | Frontend entry bundle path relative to the plugin root. |
| `type` | string | No | Frontend loading type, such as `react` or `module`. |
| `slot` | string | No | UI injection point; the documented slot is `tab`. |
| `server` | string | No | Backend Node.js entry point. |
| `permissions` | string[] | No | Requested permission strings. |

Sources: [server/modules/plugins/plugin-registry.service.ts]()

## Git-Based Installation and Updates

Installation and update operations are handled by the plugin Git service and exposed through plugin-management operations. Installation clones a repository; updating fetches the latest repository state. The prior page also describes running a plugin build when a build script is present. [server/modules/plugins/plugin-git.service.ts]()

| Operation | Role |
|---|---|
| Install | Retrieve a plugin from a Git repository and register it as installed. [server/modules/plugins/plugin-git.service.ts]() |
| Update | Refresh an installed plugin from its repository. [server/modules/plugins/plugin-git.service.ts]() |
| Registry refresh | Make installed or updated manifests available to the plugin system. [server/modules/plugins/plugin-registry.service.ts]() |

Sources: [server/modules/plugins/plugin-git.service.ts](), [server/modules/plugins/plugin-registry.service.ts]()

## Backend Plugin Servers and WebSocket Proxy

A plugin can provide a backend service in addition to its frontend entry. The host manages the plugin service lifecycle; a WebSocket proxy bridges browser connections to a plugin backend. [server/modules/plugins/plugins.service.ts](), [server/modules/websocket/services/plugin-websocket-proxy.service.ts]()

### Process Management

The prior page describes plugin backends as Node.js subprocesses. A backend signals readiness by writing a JSON line containing `ready` and its listening `port`; enabled plugin servers are started during host startup. [server/modules/plugins/plugins.service.ts]()

### WebSocket and HTTP Proxy

The host proxies frontend communication to the plugin backend. The prior page documents HTTP RPC forwarding and a WebSocket connection to the plugin’s `/ws` endpoint. [server/modules/plugins/plugins.service.ts](), [server/modules/websocket/services/plugin-websocket-proxy.service.ts]()

Title: Plugin Communication Flow
```mermaid
sequenceDiagram
    participant Browser as "Plugin frontend"
    participant Host as "CloudCLI backend"
    participant Routes as "plugins.service.ts"
    participant Proxy as "plugin-websocket-proxy.service.ts"
    participant Backend as "Plugin backend"

    Browser->>Host: "HTTP RPC request"
    Host->>Routes: "Resolve plugin and backend"
    Routes->>Backend: "Forward HTTP request"
    Backend-->>Browser: "HTTP response via host"

    Browser->>Host: "WebSocket upgrade"
    Host->>Proxy: "Proxy plugin WebSocket"
    Proxy->>Backend: "Connect to plugin /ws"
    Backend-->>Browser: "WebSocket frames via proxy"
```
Sources: [server/modules/plugins/plugins.service.ts](), [server/modules/websocket/services/plugin-websocket-proxy.service.ts]()

## Frontend Context and Settings UI

`PluginSettingsTab` imports `usePlugins` from `PluginsContext`, the shared `Plugin` type, and `PluginIcon`. It defines recommended plugin entries, compares recommendations against installed plugins by name or normalized repository URL, and presents plugin settings. [src/modules/plugins/PluginSettingsTab.tsx:23-25](), [src/modules/plugins/PluginSettingsTab.tsx:27-47](), [src/modules/plugins/PluginSettingsTab.tsx:151-164]()

The `PluginsContext` is the frontend integration point consumed by the settings tab. Its implementation is listed in this source cluster, but the supplied excerpt does not show its exported state or operations. [src/modules/plugins/context/PluginsContext.tsx](), [src/modules/plugins/PluginSettingsTab.tsx:23-25]()

Sources: [src/modules/plugins/PluginSettingsTab.tsx:23-25](), [src/modules/plugins/PluginSettingsTab.tsx:151-164](), [src/modules/plugins/context/PluginsContext.tsx]()

## Recommended Plugins and Starter

`PluginSettingsTab` groups recommendations into official and unofficial lists. Each recommendation includes an ID, translation key, repository URL, installed-name match list, icon, and source classification. The UI considers a recommendation installed when either its configured plugin name matches or the normalized repository URL matches. [src/modules/plugins/PluginSettingsTab.tsx:40-47](), [src/modules/plugins/PluginSettingsTab.tsx:49-149](), [src/modules/plugins/PluginSettingsTab.tsx:151-164]()

| Category | Recommendation IDs |
|---|---|
| Official | `project-stats`, `web-terminal` [src/modules/plugins/PluginSettingsTab.tsx:49-66]() |
| Unofficial | `workspace-scheduled-prompts`, `prism`, `session-manager`, `token-cost-calculator`, `task-queue`, `claude-github-issue`, `claude-usage`, `codex-usage`, `glm-usage`, `agent-monitor` [src/modules/plugins/PluginSettingsTab.tsx:68-149]() |

The starter recommendation points to the CloudCLI plugin starter repository. The prior page identifies `plugins/starter` as the local starter-plugin directory and describes it as a Git submodule. [src/modules/plugins/PluginSettingsTab.tsx:27-29](), [.gitmodules:1-3]()

Sources: [src/modules/plugins/PluginSettingsTab.tsx:27-47](), [src/modules/plugins/PluginSettingsTab.tsx:49-149](), [.gitmodules:1-3]()

## Plugin Management API

The plugin management surface provides operations to list installed plugins, install from Git, enable or disable plugins, update them, and retrieve a plugin manifest. The prior page documents these routes and their purposes. [server/modules/plugins/plugins.service.ts]()

| Endpoint | Method | Purpose |
|---|---|---|
| `/` | GET | List installed plugins and backend status. |
| `/install` | POST | Install a plugin from a Git URL. |
| `/:name/enable` | PUT | Enable or disable a plugin and manage its backend. |
| `/:name/update` | POST | Update an installed plugin. |
| `/:name/manifest` | GET | Return the plugin manifest. |

Sources: [server/modules/plugins/plugins.service.ts]()

---

# Page: Notifications and Webhooks

# Notifications and Webhooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/modules/notifications/notifications.routes.ts](server/modules/notifications/notifications.routes.ts)
- [server/modules/notifications/services/notification-orchestrator.service.js](server/modules/notifications/services/notification-orchestrator.service.js)
- [server/modules/notifications/services/webhook-notifications.service.ts](server/modules/notifications/services/webhook-notifications.service.ts)
- [server/modules/notifications/tests/webhook-notifications.routes.test.ts](server/modules/notifications/tests/webhook-notifications.routes.test.ts)
- [server/modules/notifications/tests/webhook-notifications.service.test.ts](server/modules/notifications/tests/webhook-notifications.service.test.ts)
- [server/modules/providers/tests/provider-abort-notifications.test.ts](server/modules/providers/tests/provider-abort-notifications.test.ts)
- [src/modules/i18n/locales/de/settings.json](src/modules/i18n/locales/de/settings.json)
- [src/modules/i18n/locales/en/settings.json](src/modules/i18n/locales/en/settings.json)
- [src/modules/i18n/locales/es/settings.json](src/modules/i18n/locales/es/settings.json)
- [src/modules/i18n/locales/fr/settings.json](src/modules/i18n/locales/fr/settings.json)
- [src/modules/i18n/locales/id/settings.json](src/modules/i18n/locales/id/settings.json)
- [src/modules/i18n/locales/it/settings.json](src/modules/i18n/locales/it/settings.json)
- [src/modules/i18n/locales/ja/settings.json](src/modules/i18n/locales/ja/settings.json)
- [src/modules/i18n/locales/ko/settings.json](src/modules/i18n/locales/ko/settings.json)
- [src/modules/i18n/locales/ru/settings.json](src/modules/i18n/locales/ru/settings.json)
- [src/modules/i18n/locales/tr/settings.json](src/modules/i18n/locales/tr/settings.json)
- [src/modules/i18n/locales/zh-CN/settings.json](src/modules/i18n/locales/zh-CN/settings.json)
- [src/modules/i18n/locales/zh-TW/settings.json](src/modules/i18n/locales/zh-TW/settings.json)
- [src/modules/plugins/PluginSettingsTab.tsx](src/modules/plugins/PluginSettingsTab.tsx)

</details>



## Purpose and scope

Notifications provide user-configurable signals for chat-run events through browser push, desktop notifications, sound, and an optional HTTP webhook. This page documents the behavior evidenced by the provided settings strings: event choices, webhook payload and signing-secret controls, and the delivery outcomes exposed in the UI. The supplied material does not include the implementation files’ contents, so backend function names, routes, persistence details, and retry algorithms cannot be verified here. [src/modules/i18n/locales/en/settings.json:138-190]()

Sources: `src/modules/i18n/locales/en/settings.json`

## User-facing notification options

The settings interface identifies a Notifications tab and groups controls into browser push, desktop notifications, sound, event types, and webhook configuration. Browser push and desktop notifications have enable/disable states and explicit unsupported or permission-blocked messages. Sound has an enable state and a test action; its description mentions run completion and tool approval. [src/modules/i18n/locales/en/settings.json:125-168]()

| Channel or control | Behavior described in settings |
|---|---|
| Web push | Enable or disable notifications for the current browser. The UI distinguishes unsupported browsers from browser permission denial. [src/modules/i18n/locales/en/settings.json:138-149]() |
| Desktop | Enable or disable notifications for the desktop app; the UI also has an unsupported-system state. [src/modules/i18n/locales/en/settings.json:150-156]() |
| Sound | Enable sound and test it. The English description says a short tone plays when a chat run finishes or needs tool approval. [src/modules/i18n/locales/en/settings.json:157-162]() |
| Event types | The listed choices are “Action required,” “Run stopped,” and “Run failed.” [src/modules/i18n/locales/en/settings.json:163-168]() |

Sources: `src/modules/i18n/locales/en/settings.json`

## Event-to-notification relationship

The settings text explicitly connects webhook delivery to the “Run stopped” and “Run failed” event choices. It does not say that “Action required” is sent to webhooks; therefore that behavior should not be inferred from the UI copy. The sound description separately mentions tool approval, but the provided text does not establish which other channels receive that event. [src/modules/i18n/locales/en/settings.json:157-168]()

**Diagram: Settings event choices mapped to documented channel descriptions**

```mermaid
flowchart LR
    Events["Event Types"]
    Action["Action required"]
    Stopped["Run stopped"]
    Failed["Run failed"]
    Sound["Sound setting"]
    Push["Web push setting"]
    Desktop["Desktop setting"]
    Webhook["Webhook setting"]

    Events --> Action
    Events --> Stopped
    Events --> Failed
    Sound -->|"Run finishes or needs tool approval"| Channel["Notification channels"]
    Push --> Channel
    Desktop --> Channel
    Stopped -->|"Webhook follows this choice"| Webhook
    Failed -->|"Webhook follows this choice"| Webhook
```

Sources: `src/modules/i18n/locales/en/settings.json:138-182`

## Webhook configuration and payload

The webhook settings describe a destination URL, an option to allow unencrypted HTTP, an enabled control, save/remove actions, and a test-event action. The interface warns that removing a webhook deletes its URL and signing secret. It also states that webhook payloads contain only the event type, provider, session ID, and outcome; prompts, messages, and output are not sent. [src/modules/i18n/locales/en/settings.json:169-182]()

| Setting or operation | Documented meaning |
|---|---|
| Destination URL | HTTP endpoint to receive run events. [src/modules/i18n/locales/en/settings.json:169-174]() |
| Allow plain HTTP | Allows unencrypted HTTP, described as intended only for the machine or local network. [src/modules/i18n/locales/en/settings.json:173-175]() |
| Enabled | Webhook has an enabled control. The supplied strings do not specify how disabled configuration is stored or whether it affects test delivery. [src/modules/i18n/locales/en/settings.json:174-178]() |
| Save | Saves the webhook configuration; the UI exposes saving and saved states. [src/modules/i18n/locales/en/settings.json:175-179]() |
| Remove | Removes the webhook; confirmation text says its URL and signing secret will be deleted. [src/modules/i18n/locales/en/settings.json:178-181]() |
| Test event | The interface offers an action to send a test event. [src/modules/i18n/locales/en/settings.json:183-190]() |
| Payload | Type, provider, session ID, and outcome only; prompts, messages, and output are explicitly excluded. [src/modules/i18n/locales/en/settings.json:181-182]() |

**Diagram: User configuration and the documented webhook payload**

```mermaid
flowchart LR
    Settings["Notifications settings"]
    URL["Destination URL"]
    HTTP["Allow plain HTTP"]
    Enabled["Enabled"]
    Save["Save"]
    Test["Send test event"]
    Event["Run event"]
    Payload["type + provider + session ID + outcome"]
    Receiver["User HTTP endpoint"]

    Settings --> URL
    Settings --> HTTP
    Settings --> Enabled
    URL --> Save
    HTTP --> Save
    Enabled --> Save
    Save --> Receiver
    Test --> Receiver
    Event --> Payload
    Payload --> Receiver
```

Sources: `src/modules/i18n/locales/en/settings.json:169-190`

## Signing secret and request verification

The settings identify a webhook “Signing secret” and describe its purpose as allowing the receiver to verify each request using a Standard Webhooks signature. The UI supports generating, rotating, and removing the secret. It warns that a newly shown secret should be copied immediately because it will not be displayed again. [src/modules/i18n/locales/en/settings.json:183-190]()

The supplied content does not reveal the signature header names, canonical signing input, cryptographic algorithm, secret encoding, or server-side secret-storage mechanism. Those implementation details should be confirmed from the webhook service before writing receiver-verification instructions.

**Diagram: Natural-language secret controls mapped to settings identifiers**

```mermaid
flowchart LR
    User["Webhook administrator"]
    Tab["mainTabs.notifications"]
    Group["notifications.webhook"]
    Secret["notifications.webhook.secret"]
    Generate["secret.generate"]
    Rotate["secret.rotate"]
    Remove["secret.remove"]
    Copy["secret.copy"]
    Receiver["Webhook receiver"]
    Verify["Standard Webhooks request verification"]

    User --> Tab
    Tab --> Group
    Group --> Secret
    Secret --> Generate
    Secret --> Rotate
    Secret --> Remove
    Secret --> Copy
    Copy --> Receiver
    Receiver --> Verify
```

Sources: `src/modules/i18n/locales/en/settings.json:125-140`, `src/modules/i18n/locales/en/settings.json:169-190`

## Delivery status and failure modes

The settings expose a “last delivery” status with success information (event type, time, and HTTP status) and failure information (event type, time, attempt count, and reason). The reason labels cover invalid or insecure URLs, blocked destination addresses, timeout, redirects, non-success HTTP responses, network errors, TLS rejection, and delivery being skipped when too many deliveries are already in progress. The strings name a five-second timeout and say redirects are not followed. [src/modules/i18n/locales/en/settings.json:183-190]()

These are UI-described failure categories, not a complete description of implementation behavior. In particular, the provided content does not establish retry policy, the meaning of the displayed attempt count, concurrency limits, queueing behavior, or which failures are retried.

| UI failure category | Meaning conveyed by the settings text |
|---|---|
| `invalidUrl` | The saved destination URL is invalid. [src/modules/i18n/locales/en/settings.json:183-190]() |
| `insecureUrl` | Unencrypted HTTP is not allowed for that URL/configuration. [src/modules/i18n/locales/en/settings.json:183-190]() |
| `blockedAddress` | The destination address is not allowed. [src/modules/i18n/locales/en/settings.json:183-190]() |
| `timeout` | No response within five seconds. [src/modules/i18n/locales/en/settings.json:183-190]() |
| `redirect` | The receiver returned a redirect; the redirect is not followed. [src/modules/i18n/locales/en/settings.json:183-190]() |
| `httpStatus` | The receiver returned an HTTP status reported as an error. [src/modules/i18n/locales/en/settings.json:183-190]() |
| `network` | The receiver could not be reached. [src/modules/i18n/locales/en/settings.json:183-190]() |
| `tls` | The receiver’s TLS certificate was rejected. [src/modules/i18n/locales/en/settings.json:183-190]() |
| `dropped` | Delivery was skipped because too many deliveries were already in progress. [src/modules/i18n/locales/en/settings.json:183-190]() |

**Diagram: Delivery outcomes represented in notification settings**

```mermaid
flowchart TD
    Attempt["Webhook delivery attempt"]
    Validate["Validate URL and destination"]
    Request["Send request"]
    Response["Receiver response"]
    Success["Last delivery successful"]
    Failure["Last delivery failed"]
    Invalid["invalidUrl / insecureUrl / blockedAddress"]
    Timeout["timeout"]
    Redirect["redirect"]
    Status["httpStatus"]
    Network["network / tls"]
    Dropped["dropped"]

    Attempt --> Validate
    Validate -->|"Rejected"| Invalid
    Validate -->|"Accepted"| Request
    Request -->|"Concurrency limit reached"| Dropped
    Request -->|"No response in 5 seconds"| Timeout
    Request -->|"Connection or TLS error"| Network
    Request --> Response
    Response -->|"Redirect; not followed"| Redirect
    Response -->|"HTTP error"| Status
    Response -->|"Successful HTTP response"| Success
    Invalid --> Failure
    Timeout --> Failure
    Redirect --> Failure
    Status --> Failure
    Network --> Failure
    Dropped --> Failure
```

Sources: `src/modules/i18n/locales/en/settings.json:183-190`

## Implementation pointers and evidence boundary

The supplied file list names a notification orchestrator service, notification routes, a webhook service, and tests. Their contents and line numbers were not included, so this page cannot accurately identify their exports, route paths, call relationships, storage schema, cryptographic implementation, or test assertions. The English settings strings provide the available evidence for the user-visible contract described above. [src/modules/i18n/locales/en/settings.json:138-190]()

Sources: `src/modules/i18n/locales/en/settings.json:138-190`

---

# Page: HTTP API Surface

# HTTP API Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/modules/browser-use/browser-use.routes.ts](server/modules/browser-use/browser-use.routes.ts)
- [server/modules/providers/provider.routes.ts](server/modules/providers/provider.routes.ts)
- [server/modules/providers/services/claude-cli-liveness.service.ts](server/modules/providers/services/claude-cli-liveness.service.ts)
- [server/modules/providers/services/sessions.service.ts](server/modules/providers/services/sessions.service.ts)
- [server/modules/providers/tests/sessions.service.test.ts](server/modules/providers/tests/sessions.service.test.ts)
- [src/modules/browser-use/BrowserUsePanel.tsx](src/modules/browser-use/BrowserUsePanel.tsx)
- [src/shared/api.ts](src/shared/api.ts)
- [src/shared/authToken.ts](src/shared/authToken.ts)
- [src/shared/tests/authenticatedFetch.test.ts](src/shared/tests/authenticatedFetch.test.ts)

</details>



## Purpose and scope

This page maps the HTTP API at a high level: backend route modules expose REST operations, while `src/shared/api.ts` provides shared request and response helpers for frontend callers. It also links to the child pages that cover endpoint families and the external API contract in detail. [src/shared/api.ts:15-19]()

Sources: [src/shared/api.ts:15-19]()

## API surface at a glance

The API surface spans project and session operations, provider configuration and session search, and specialized route families such as Browser Use. The provider router imports services for authentication, models, MCP, skills, sessions, and conversation search; the sessions service connects provider-backed session operations with the provider registry and session storage. [server/modules/providers/provider.routes.ts:3-13]()[server/modules/providers/services/sessions.service.ts:5-18]()

**Diagram: REST areas mapped to route and service entities**

```mermaid
flowchart LR
  Client["Frontend caller"]
  Client --> Api["src/shared/api.ts"]

  Api --> ProjectRoutes["projects.routes"]
  Api --> ProviderRoutes["provider.routes.ts"]
  Api --> BrowserRoutes["browser-use.routes.ts"]

  ProviderRoutes --> SessionsService["sessionsService"]
  SessionsService --> ProviderRegistry["providerRegistry"]
  SessionsService --> SessionsDb["sessionsDb"]

  BrowserRoutes --> BrowserService["browserUseService"]
```

Sources: [src/shared/api.ts:15-19]()[server/modules/providers/provider.routes.ts:3-13]()[server/modules/providers/services/sessions.service.ts:5-18]()[server/modules/browser-use/browser-use.routes.ts:1-6]()

The endpoint families are documented in child pages rather than enumerated here. Use [Projects, Sessions and Provider Routes](#7.1) for the main application routes, [External Agent API](#7.2) for `POST /api/agent` and its public contract, and [Frontend API Client](#7.3) for the typed client and request conventions.

Sources: [server/modules/providers/provider.routes.ts:26-26]()[src/shared/api.ts:15-19]()

## Route modules and service boundaries

Route handlers form the HTTP-facing layer; domain services supply operations behind those routes. For example, `provider.routes.ts` imports provider and session services, while `browser-use.routes.ts` delegates status, settings, installation, and session operations to `browserUseService`. [server/modules/providers/provider.routes.ts:3-13]()[server/modules/providers/provider.routes.ts:26-26]()[server/modules/browser-use/browser-use.routes.ts:4-6]()

**Diagram: Route handlers connected to service entities**

```mermaid
flowchart TB
  ProviderRoutes["provider.routes.ts"]
  ProviderServices["providerAuthService"]
  ModelsService["providerModelsService"]
  McpService["providerMcpService"]
  SkillsService["providerSkillsService"]
  SearchService["sessionConversationsSearchService"]
  SessionsService["sessionsService"]

  ProviderRoutes --> ProviderServices
  ProviderRoutes --> ModelsService
  ProviderRoutes --> McpService
  ProviderRoutes --> SkillsService
  ProviderRoutes --> SearchService
  ProviderRoutes --> SessionsService

  BrowserRoutes["browser-use.routes.ts"] --> BrowserService["browserUseService"]
```

Sources: [server/modules/providers/provider.routes.ts:3-13]()[server/modules/providers/provider.routes.ts:26-26]()[server/modules/browser-use/browser-use.routes.ts:1-6]()

For route-level details—including projects, sessions, provider operations, search, uploads, commands, TaskMaster, and voice—see [Projects, Sessions and Provider Routes](#7.1).

Sources: [server/modules/providers/provider.routes.ts:3-13]()

## Request and response conventions

The frontend’s `authenticatedFetch` centralizes request setup, including JSON content type handling, bearer-token attachment where applicable, cache behavior, and processing refreshed-token or authentication-error headers. `readApiJson` handles failed responses by raising `ApiRequestError`; `readApiErrorMessage` extracts a readable message without throwing. [src/shared/api.ts:15-59]()[src/shared/api.ts:81-102]()[src/shared/api.ts:104-153]()

The shared helpers do not force every caller to unwrap responses the same way: callers can inspect a bare `Response`, or use the JSON and error helpers according to their needs. See [Frontend API Client](#7.3) for the client’s URL builders, typed endpoint map, and calling patterns. [src/shared/api.ts:81-89]()

Sources: [src/shared/api.ts:15-59]()[src/shared/api.ts:81-102]()[src/shared/api.ts:104-153]()

## Child pages

- [Projects, Sessions and Provider Routes](#7.1) — Project and session operations, provider routes, and related endpoint groups.
- [External Agent API](#7.2) — `POST /api/agent`, authentication and execution modes, and the `api-docs.html` contract.
- [Frontend API Client](#7.3) — `src/shared/api.ts`, authentication-token handling, error extraction, and request conventions.

Sources: [server/modules/providers/provider.routes.ts:3-13]()[server/modules/providers/services/sessions.service.ts:5-18]()[src/shared/api.ts:15-19]()

---

# Page: Projects, Sessions and Provider Routes

# Projects, Sessions and Provider Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/modules/commands/commands.routes.ts](server/modules/commands/commands.routes.ts)
- [server/modules/commands/tests/commands.test.ts](server/modules/commands/tests/commands.test.ts)
- [server/modules/commands/tests/customCommandArguments.test.ts](server/modules/commands/tests/customCommandArguments.test.ts)
- [server/modules/projects/projects.routes.ts](server/modules/projects/projects.routes.ts)
- [server/modules/projects/services/projects-with-sessions-fetch.service.ts](server/modules/projects/services/projects-with-sessions-fetch.service.ts)
- [server/modules/projects/tests/project-session-forks.test.ts](server/modules/projects/tests/project-session-forks.test.ts)
- [server/modules/providers/provider.routes.ts](server/modules/providers/provider.routes.ts)
- [server/modules/providers/services/claude-cli-liveness.service.ts](server/modules/providers/services/claude-cli-liveness.service.ts)
- [server/modules/providers/services/sessions.service.ts](server/modules/providers/services/sessions.service.ts)
- [server/modules/providers/tests/sessions.service.test.ts](server/modules/providers/tests/sessions.service.test.ts)
- [server/modules/websocket/services/session-upsert-broadcast.service.ts](server/modules/websocket/services/session-upsert-broadcast.service.ts)
- [server/modules/websocket/tests/session-upsert-broadcast.test.ts](server/modules/websocket/tests/session-upsert-broadcast.test.ts)
- [src/modules/chat/tests/slashCommandArguments.test.ts](src/modules/chat/tests/slashCommandArguments.test.ts)

</details>



## Purpose and Scope

This page documents the HTTP API surface and backend orchestration for projects, conversation sessions, AI provider routes, custom commands, and task management extensions. The implementation is split across Express route handlers and backing services under `server/modules/projects`, `server/modules/providers`, and `server/modules/commands`.

---

## Projects API and Fetch Services

Projects aggregate repository paths, display names, and associated chat sessions. The `projects.routes` module exposes endpoints for listing, creating, renaming, starring, archiving, and fetching project sessions [server/modules/projects/projects.routes.ts:61-189]().

### Project Fetching and Pagination

The primary project discovery and listing logic resides in `projects-with-sessions-fetch.service.ts`, which synchronizes session artifacts and queries the SQLite database [server/modules/projects/services/projects-with-sessions-fetch.service.ts:185-220]().

*   `getProjectsWithSessions`: Optionally triggers `sessionSynchronizerService.synchronizeSessions()`, fetches all project paths from `projectsDb`, generates or reads display names, and paginates session summaries per project [server/modules/projects/services/projects-with-sessions-fetch.service.ts:185-220]().
*   `generateDisplayName`: Attempts to read a `name` field from `package.json` in the target project path, falling back to the last segment of the absolute path [server/modules/projects/services/projects-with-sessions-fetch.service.ts:85-111]().
*   `getProjectSessionsPage`: Reads a paginated slice of sessions for a specific project path using `sessionsDb.getSessionsByProjectPathPage` [server/modules/projects/services/projects-with-sessions-fetch.service.ts:148-165]().

### Diagram: Natural Language Space to Code Entity Space — Project Discovery and Session Fetching

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Fetch["Fetch Active Projects and Sessions"]
        NL_Sync["Synchronize Sessions from Disk"]
        NL_Name["Generate Project Display Name"]
    end

    subgraph "CodeEntitySpace"
        ProjectRoute["server/modules/projects/projects.routes.ts<br/>router.get('/')"]
        FetchService["server/modules/projects/services/projects-with-sessions-fetch.service.ts<br/>getProjectsWithSessions()"]
        SyncService["server/modules/providers/services/session-synchronizer.service.ts<br/>synchronizeSessions()"]
        NameFunc["server/modules/projects/services/projects-with-sessions-fetch.service.ts<br/>generateDisplayName()"]
        ProjectsDb["server/modules/database/repositories/projects.db.ts<br/>getProjectPaths()"]
        SessionsDb["server/modules/database/repositories/sessions.db.ts<br/>getSessionsByProjectPathPage()"]
    end

    NL_Fetch --> ProjectRoute
    ProjectRoute --> FetchService
    NL_Sync --> SyncService
    FetchService --> SyncService
    FetchService --> ProjectsDb
    FetchService --> NameFunc
    FetchService --> SessionsDb
```
Sources: [server/modules/projects/projects.routes.ts:61-76](), [server/modules/projects/services/projects-with-sessions-fetch.service.ts:85-220]()

---

## Sessions Service (`sessions.service.ts`)

The `sessionsService` manages session lifecycle operations, activity polling, recent conversation lists, and history caching [server/modules/providers/services/sessions.service.ts:148-198]().

*   `listRunningSessions`: Combines active runs from `chatRunRegistry.listRunningRuns()`, background tasks from provider runtimes, and active CLI sessions discovered via `listBusyClaudeCliSessions()` [server/modules/providers/services/sessions.service.ts:163-186]().
*   `buildCloudCliSessionName`: Derives a four-word display title from an initial message or assigns `'Untitled Session'` [server/modules/providers/services/sessions.service.ts:98-101]().
*   Transcript History & Caching: Leverages `sessionHistoryCache` and database transcript references to slice and paginate normalized conversation messages [server/modules/providers/tests/sessions.service.test.ts:150-178]().

Sources: [server/modules/providers/services/sessions.service.ts:148-198](), [server/modules/providers/tests/sessions.service.test.ts:150-178]()

---

## Provider Routes (`provider.routes.ts`)

Provider-specific capabilities, models, authentication, Model Context Protocol (MCP) servers, skills, and side questions are exposed via `server/modules/providers/provider.routes.ts` [server/modules/providers/provider.routes.ts:1-206]().

### Request Validation Helpers
*   `readPathParam`: Extracts string path parameters from Express requests, throwing an `INVALID_PATH_PARAMETER` error on malformed values [server/modules/providers/provider.routes.ts:28-41]().
*   `parseSessionId`: Validates session identifiers against `SESSION_ID_PATTERN` (`/^[a-zA-Z0-9._-]{1,120}$/`) [server/modules/providers/provider.routes.ts:46-58]().
*   `parseMcpUpsertPayload`: Validates request payloads for registering MCP servers, ensuring required names, supported transports (`stdio`, `http`, `sse`), and valid environment map structures [server/modules/providers/provider.routes.ts:172-206]().

Sources: [server/modules/providers/provider.routes.ts:1-206]()

---

## Commands, TaskMaster and Additional Routes

### Custom Commands (`commands.routes.ts`)
The commands router handles builtin commands (`/help`, `/models`, `/cost`) and scans custom markdown command files (`.md`) from user and project namespaces using frontmatter parsing [server/modules/commands/commands.routes.ts:40-182]().

*   `substituteCommandArguments`: Replaces `$ARGUMENTS` and positional variables (`$1`, `$2`, ...) within custom command templates without treating user input as regex replacement patterns [server/modules/commands/commands.routes.ts:29-37]().
*   `scanCommandsDirectory`: Recursively scans directories for `.md` command files, extracts frontmatter descriptions, and generates canonical route names [server/modules/commands/commands.routes.ts:121-182]().

### TaskMaster and Voice Routes
*   `getProjectTaskMaster`: Evaluates project structures for TaskMaster integration via `projects-has-taskmaster.service.ts` [server/modules/projects/projects.routes.ts:156-163]().
*   Asset upload, search, and voice routes aggregate supplementary media and transcription endpoints under the main API gateway.

### Diagram: Natural Language Space to Code Entity Space — Provider and Command Subsystem

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_Commands["Execute Custom or Builtin Command"]
        NL_Mcp["Upsert MCP Server Configuration"]
        NL_Models["Fetch Provider Model Catalog"]
    end

    subgraph "CodeEntitySpace"
        CommandRoute["server/modules/commands/commands.routes.ts<br/>createCommandsRouter()"]
        SubstFunc["server/modules/commands/commands.routes.ts<br/>substituteCommandArguments()"]
        ScanFunc["server/modules/commands/commands.routes.ts<br/>scanCommandsDirectory()"]
        ProviderRoute["server/modules/providers/provider.routes.ts<br/>router.post('/mcp')"]
        McpService["server/modules/providers/services/mcp.service.ts<br/>providerMcpService"]
        ModelsService["server/modules/providers/services/provider-models.service.ts<br/>providerModelsService"]
    end

    NL_Commands --> CommandRoute
    CommandRoute --> SubstFunc
    CommandRoute --> ScanFunc
    NL_Mcp --> ProviderRoute
    ProviderRoute --> McpService
    NL_Models --> ProviderRoute
    ProviderRoute --> ModelsService
```
Sources: [server/modules/commands/commands.routes.ts:29-182](), [server/modules/providers/provider.routes.ts:1-206]()

---

# Page: External Agent API

# External Agent API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/api-docs.html](public/api-docs.html)
- [server/modules/agent/agent.routes.ts](server/modules/agent/agent.routes.ts)
- [server/modules/agent/tests/agent.routes.test.ts](server/modules/agent/tests/agent.routes.test.ts)
- [server/modules/browser-use/browser-use.routes.ts](server/modules/browser-use/browser-use.routes.ts)
- [server/modules/git/git.routes.ts](server/modules/git/git.routes.ts)
- [server/modules/providers/list/claude/claude-runtime.provider.ts](server/modules/providers/list/claude/claude-runtime.provider.ts)
- [server/modules/providers/tests/claude-elicitation.test.ts](server/modules/providers/tests/claude-elicitation.test.ts)
- [src/modules/browser-use/BrowserUsePanel.tsx](src/modules/browser-use/BrowserUsePanel.tsx)
- [src/modules/chat/composer/PermissionRequestsBanner.tsx](src/modules/chat/composer/PermissionRequestsBanner.tsx)
- [src/modules/chat/tests/mcpElicitationPanel.test.tsx](src/modules/chat/tests/mcpElicitationPanel.test.tsx)
- [src/modules/chat/tools/InteractiveRenderers/McpElicitationPanel.tsx](src/modules/chat/tools/InteractiveRenderers/McpElicitationPanel.tsx)
- [src/shared/api.ts](src/shared/api.ts)
- [src/shared/authToken.ts](src/shared/authToken.ts)
- [src/shared/tests/authenticatedFetch.test.ts](src/shared/tests/authenticatedFetch.test.ts)

</details>



This page documents the external-facing programmatic capabilities of CloudCLI, specifically focusing on the `POST /api/agent` route. It covers API key authentication, GitHub repository cloning and reuse, Server-Sent Events (SSE) streaming versus collected responses, branch and Pull Request automation, unattended runs, and the API contract defined in `public/api-docs.html`.

Sources: [server/modules/agent/agent.routes.ts:1-1378](), [public/api-docs.html:1-907]()

---

## 1. Authentication Modes and API Key Validation

The Agent API supports two distinct authentication paths determined by deployment configurations:

* **Platform Mode (`IS_PLATFORM=true`)**: Designed for managed or proxied environments where authentication is managed upstream. Requests are trusted, and the system resolves the default user via `userDb.getFirstUser()` [server/modules/agent/agent.routes.ts:82-97]().
* **Self-Hosted Mode (Default)**: Requires a valid API key passed either via the `x-api-key` header or the `apiKey` query parameter. Keys are validated against the database using `apiKeysDb.validateApiKey(apiKey)` [server/modules/agent/agent.routes.ts:99-114]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        Req["POST /api/agent"]
        Val["validateExternalApiKey()"]
        UserDb["userDb.getFirstUser()"]
        KeyDb["apiKeysDb.validateApiKey()"]
    end

    subgraph "Natural Language Space"
        Platform["Managed Proxy / Platform Mode"]
        Self["Self-Hosted API Key Mode"]
    end

    Req --> Val
    Val -->|IS_PLATFORM=true| Platform
    Platform --> UserDb
    Val -->|Default| Self
    Self --> KeyDb
```
Sources: [server/modules/agent/agent.routes.ts:82-114](), [server/modules/agent/tests/agent.routes.test.ts:90-110]()

---

## 2. Repository Management: Cloning, Reuse, and Cleanup

When an external request includes a `githubUrl` or `projectPath`, the agent route manages the target workspace through automated git operations:

1. **URL Validation & Security**: Parses GitHub URLs using `parseGitHubUrl` and blocks lookalike hosts or path traversal attempts [server/modules/agent/agent.routes.ts:153-177]().
2. **Directory Allocation & Cloning**: Creates an isolated workspace in the OS temporary directory via `crypto.randomBytes`, executing `git clone` with depth `1` without leaking tokens in process arguments [server/modules/agent/agent.routes.ts:121-150](), [server/modules/agent/tests/agent.routes.test.ts:130-174]().
3. **Repository Reuse**: Detects existing clones or local project mappings to reuse cached working trees.
4. **Cleanup**: Ensures temporary assets and subprocess descriptors are safely reclaimed on run completion or failure.

Sources: [server/modules/agent/agent.routes.ts:121-177](), [server/modules/agent/tests/agent.routes.test.ts:130-174]()

---

## 3. SSE Streaming vs. Collected Response

The `POST /api/agent` endpoint supports two response modalities based on the request payload's `stream` flag:

* **SSE Streaming (`stream: true` / default)**: Sets `Content-Type: text/event-stream` and streams normalized provider events (`text_delta`, `tool_use`, `complete`) directly to the client as chunks arrive from the runtime.
* **Collected Response (`stream: false`)**: Buffers events across the provider execution lifecycle and returns a single JSON envelope containing the aggregated response text, exit status, and metadata upon completion.

```mermaid
sequenceDiagram
    participant Client as "External Client"
    participant Router as "createAgentRouter"
    participant Registry as "chatRunRegistry"
    participant Runtime as "queryClaudeSDK / spawnCursor"

    Client->>Router: POST /api/agent (stream: true/false)
    Router->>Registry: startRun()
    Registry->>Runtime: Execute Agent Query
    
    alt stream: true
        Runtime-->>Router: Chunk / Delta
        Router-->>Client: SSE Event (text/event-stream)
    else stream: false
        Runtime-->>Router: Completed Transcript / Text
        Router-->>Client: JSON Collected Response
    end
```
Sources: [server/modules/agent/agent.routes.ts:38-45](), [server/modules/agent/agent.routes.ts:64-68]()

---

## 4. Branch and PR Automation

For tasks requiring code modifications, the Agent API automates the Git branch creation and Pull Request lifecycle:

* **Branch Autogeneration**: If no target branch is specified, `autogenerateBranchName` derives a branch string from the user prompt, appending a timestamp suffix and restricting length [server/modules/agent/agent.routes.ts:139-181]().
* **PR Creation via Octokit**: Integrates with GitHub's REST API (`Octokit`) using active tokens retrieved from `githubTokensDb` to automatically stage, commit, push, and open pull requests [server/modules/agent/agent.routes.ts:28-45]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        Router["createAgentRouter()"]
        GitSpawn["spawnProcess (git)"]
        Octokit["Octokit.pulls.create()"]
        TokenDb["githubTokens.getActiveGithubToken()"]
    end

    subgraph "Natural Language Space"
        Branch["Auto-Branch Generation"]
        Commit["Staging & Committing"]
        PR["GitHub Pull Request"]
    end

    Router --> Branch
    Branch --> GitSpawn
    GitSpawn --> Commit
    Commit --> TokenDb
    TokenDb --> Octokit
    Octokit --> PR
```
Sources: [server/modules/agent/agent.routes.ts:28-45](), [server/modules/agent/tests/agent.routes.test.ts:130-174]()

---

## 5. Unattended Runs and Session Gateway Integration

External agent runs integrate with CloudCLI's internal session gateway so that automated background tasks appear seamlessly in the UI alongside interactive user chats:

* **Session Registration**: Invokes `sessionGateway.createAppSession()` to generate an application session row [server/modules/agent/agent.routes.ts:33-37]().
* **Run Registry Tracking**: Registers the execution within `chatRunRegistry` (`startRun`, `completeRunIfCurrent`), ensuring background progress and completion notifications are properly broadcast [server/modules/agent/agent.routes.ts:38-45]().

Sources: [server/modules/agent/agent.routes.ts:33-45]()

---

## 6. API Contract and Documentation (`api-docs.html`)

The interactive API documentation contract is hosted at `public/api-docs.html`. It provides structured reference material for endpoints, request/response schemas, error codes, and code examples for integration clients.

Sources: [public/api-docs.html:1-907]()

---

# Page: Frontend API Client

# Frontend API Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/modules/browser-use/browser-use.routes.ts](server/modules/browser-use/browser-use.routes.ts)
- [src/modules/auth/context/AuthContext.tsx](src/modules/auth/context/AuthContext.tsx)
- [src/modules/auth/tests/authErrorMessages.test.tsx](src/modules/auth/tests/authErrorMessages.test.tsx)
- [src/modules/auth/tests/authTokenRefreshRemount.test.tsx](src/modules/auth/tests/authTokenRefreshRemount.test.tsx)
- [src/modules/browser-use/BrowserUsePanel.tsx](src/modules/browser-use/BrowserUsePanel.tsx)
- [src/modules/onboarding/Onboarding.tsx](src/modules/onboarding/Onboarding.tsx)
- [src/modules/onboarding/tests/onboardingErrorMessages.test.tsx](src/modules/onboarding/tests/onboardingErrorMessages.test.tsx)
- [src/shared/api.ts](src/shared/api.ts)
- [src/shared/authToken.ts](src/shared/authToken.ts)
- [src/shared/tests/authenticatedFetch.test.ts](src/shared/tests/authenticatedFetch.test.ts)
- [src/shared/tests/readApiErrorMessage.test.ts](src/shared/tests/readApiErrorMessage.test.ts)

</details>



## Purpose and scope

`src/shared/api.ts` provides shared HTTP request primitives used by frontend features. This page covers the available implementation of `authenticatedFetch`, request construction helpers, query serialization, and API error parsing. The supplied file excerpt ends at line 175, so endpoint-specific URL builders and the remainder of the `api` endpoint map are outside this page’s scope. [src/shared/api.ts:1-175]()

Sources: [src/shared/api.ts:1-175]()

## Request flow and code entities

The client’s shared request path starts with `authenticatedFetch`: it reads the stored token, sets defaults, calls `fetch` with `cache: 'no-store'`, and processes authentication-related response headers. The `get` and `withBody` helpers route requests through that function; `post`, `put`, `patch`, and `del` are method-specific instances of `withBody`. [src/shared/api.ts:15-19]()[src/shared/api.ts:20-59]()[src/shared/api.ts:155-169]()

The flow below maps the request lifecycle to the implementation symbols. [src/shared/api.ts:15-59]()[src/shared/api.ts:155-169]()

**Diagram: Request lifecycle from caller to response handling**

```mermaid
flowchart LR
  Caller["Frontend caller"] --> VerbHelper["get / post / put / patch / del"]
  VerbHelper --> AuthFetch["authenticatedFetch"]
  AuthFetch --> TokenRead["getStoredAuthToken"]
  AuthFetch --> Defaults["defaultHeaders"]
  Defaults --> Fetch["fetch with cache: no-store"]
  Fetch --> Response["Response"]
  Response --> RefreshedHeader["X-Refreshed-Token"]
  RefreshedHeader --> StoreToken["storeAuthToken"]
  Response --> AuthErrorHeader["401 and X-Auth-Error"]
  AuthErrorHeader --> ExpireSession["expireAuthSession"]
  Response --> Caller
```

Sources: [src/shared/api.ts:15-59]()[src/shared/api.ts:155-169]()

## Request options and conventions

`ApiRequestOptions` is based on `RequestInit` but replaces its `headers` property with `Record<string, string>`. This lets `authenticatedFetch` merge caller-supplied headers with its defaults using object spread. Caller headers are spread last, so they override matching defaults. [src/shared/api.ts:9-13]()[src/shared/api.ts:41-44]()

| Convention | Behavior |
|---|---|
| JSON content type | `authenticatedFetch` sets `Content-Type: application/json` unless the body is a `FormData` instance. [src/shared/api.ts:22-27]() |
| Bearer authorization | When `IS_PLATFORM` is false and a stored token is available, it adds `Authorization: Bearer <token>`. [src/shared/api.ts:20-21]()[src/shared/api.ts:29-31]() |
| Caller headers | `options.headers` are merged after defaults and therefore take precedence for duplicate keys. [src/shared/api.ts:41-44]() |
| Cache behavior | Requests set `cache: 'no-store'` to avoid reusing response headers that may describe a different authentication state. [src/shared/api.ts:33-44]() |
| Request body encoding | `withBody` JSON-stringifies a defined body; when the body is `undefined`, it omits the `body` property. [src/shared/api.ts:157-164]() |
| Response handling | `authenticatedFetch` returns a `Promise<Response>`; it does not itself parse the response body. [src/shared/api.ts:15-19]()[src/shared/api.ts:45-58]() |

Sources: [src/shared/api.ts:9-13]()[src/shared/api.ts:15-59]()[src/shared/api.ts:157-169]()

## Authentication token handling

`authenticatedFetch` reads the token through `getStoredAuthToken` for each request. It adds a bearer header only for non-platform builds with a token; platform builds do not receive that header from this helper. [src/shared/api.ts:20-21]()[src/shared/api.ts:29-31]()

When the response includes `X-Refreshed-Token`, the helper passes its value to `storeAuthToken`. When the response status is `401` and it also includes `X-Auth-Error`, it calls `expireAuthSession`. The status check matters: the implementation does not expire the session merely because the header is present on a response with another status. [src/shared/api.ts:45-57]()

The token utilities validate the expected three-segment JWT shape, reject expired tokens when storing them, and dispatch events when a token is stored or the session expires. `getStoredAuthToken` also expires a locally stored token if its expiry check says it is no longer valid. [src/shared/authToken.ts:10-18]()[src/shared/authToken.ts:74-108]()

**Diagram: Token handling from storage through response**

```mermaid
flowchart TD
  Request["authenticatedFetch request"] --> ReadToken["getStoredAuthToken"]
  ReadToken --> TokenAvailable{"Token available?"}
  TokenAvailable -->|Yes and not platform| Bearer["Authorization: Bearer token"]
  TokenAvailable -->|No or platform| NoBearer["No bearer header"]
  Bearer --> Fetch["fetch with cache: no-store"]
  NoBearer --> Fetch
  Fetch --> Refreshed{"X-Refreshed-Token present?"}
  Refreshed -->|Yes| Store["storeAuthToken"]
  Refreshed -->|No| AuthFailure{"status is 401 and X-Auth-Error present?"}
  Store --> AuthFailure
  AuthFailure -->|Yes| Expire["expireAuthSession"]
  AuthFailure -->|No| Return["Return Response"]
  Expire --> Return
```

Sources: [src/shared/api.ts:20-57]()[src/shared/authToken.ts:74-108]()

`AuthProvider` listens for the token-refreshed and session-expired events. A refreshed token updates its in-memory token state; an expired session clears the session and sets the localized expiry message. [src/modules/auth/context/AuthContext.tsx:102-110]()[src/modules/auth/context/AuthContext.tsx:167-185]()

The request-helper tests exercise bearer-token behavior, platform-mode omission, expired-token removal, response token rotation, and the distinction between an actual `401` and a cached-style `200` carrying `X-Auth-Error`. [src/shared/tests/authenticatedFetch.test.ts:67-112]()[src/shared/tests/authenticatedFetch.test.ts:144-195]()

Sources: [src/shared/api.ts:20-57]()[src/shared/authToken.ts:74-108]()[src/modules/auth/context/AuthContext.tsx:102-110]()[src/modules/auth/context/AuthContext.tsx:167-185]()[src/shared/tests/authenticatedFetch.test.ts:67-112]()[src/shared/tests/authenticatedFetch.test.ts:144-195]()

## Query serialization and verb helpers

The private `query` helper accepts values of type `string | number | boolean | null | undefined`. It skips `null`, `undefined`, empty strings, and `false`; remaining values are converted to strings and added to `URLSearchParams`. It returns either a `?`-prefixed query string or an empty string when no parameters remain. [src/shared/api.ts:65-79]()

The request helpers centralize HTTP method and body conventions: `get` forwards options directly, while `withBody` supplies a method and optionally serializes the body. `post`, `put`, `patch`, and `del` are created from `withBody` with their corresponding HTTP methods. [src/shared/api.ts:155-169]()

| Helper | Method/body behavior |
|---|---|
| `get` | Calls `authenticatedFetch` with the URL and options. [src/shared/api.ts:155-155]() |
| `withBody(method)` | Builds a request with the supplied method and JSON-encodes a defined body. [src/shared/api.ts:157-164]() |
| `post` | `withBody('POST')`. [src/shared/api.ts:166-166]() |
| `put` | `withBody('PUT')`. [src/shared/api.ts:167-167]() |
| `patch` | `withBody('PATCH')`. [src/shared/api.ts:168-168]() |
| `del` | `withBody('DELETE')`. [src/shared/api.ts:169-169]() |

Sources: [src/shared/api.ts:65-79]()[src/shared/api.ts:155-169]()

## Error parsing and response handling

The client exposes two complementary error-reading functions. `readApiJson<T>` parses a response body as JSON and returns the parsed value as `T` when the response is successful and `data.success` is not `false`. Otherwise, it throws `ApiRequestError`. [src/shared/api.ts:104-123]()

`ApiRequestError` carries a `message`, an optional machine-readable `code`, optional `details`, and the HTTP `status`. For failed responses, `readApiJson` accepts legacy string errors and structured error objects, selects a message from the error payload or `data.details`, and falls back to `Request failed (<status>)` when no message is available. [src/shared/api.ts:90-102]()[src/shared/api.ts:110-120]()

`readApiErrorMessage` is the non-throwing alternative: it checks a legacy string `error`, a structured `error.message`, and a top-level `message`, returning the first non-blank string or `null`. It ignores non-string candidates so unchecked JSON objects are not returned as display text. [src/shared/api.ts:125-153]()

**Diagram: Error envelope to caller result**

```mermaid
flowchart TD
  Response["Response"] --> ReadJson["readApiJson"]
  ReadJson --> Parse["response.json"]
  Parse --> Success{"response.ok and success is not false?"}
  Success -->|Yes| TypedData["Return data as T"]
  Success -->|No| ErrorFields["Read error, message, details, status"]
  ErrorFields --> ApiError["Throw ApiRequestError"]
  Body["Unknown error body"] --> ReadMessage["readApiErrorMessage"]
  ReadMessage --> Candidate["Structured error.message, string error, or top-level message"]
  Candidate --> Valid{"Non-blank string found?"}
  Valid -->|Yes| Text["Return readable message"]
  Valid -->|No| Null["Return null"]
```

Sources: [src/shared/api.ts:90-102]()[src/shared/api.ts:104-153]()

The distinction is used by consumers: `BrowserUsePanel` imports `ApiRequestError` and `readApiJson`, while authentication and onboarding components use `readApiErrorMessage` when they need to display a server message or provide their own fallback. [src/modules/browser-use/BrowserUsePanel.tsx:19-22]()[src/modules/auth/context/AuthContext.tsx:5-7]()[src/modules/onboarding/Onboarding.tsx:5-19]()

Sources: [src/shared/api.ts:90-153]()[src/modules/browser-use/BrowserUsePanel.tsx:19-22]()[src/modules/auth/context/AuthContext.tsx:5-7]()[src/modules/onboarding/Onboarding.tsx:5-19]()

## URL builder boundary

The visible portion of `src/shared/api.ts` begins a URL-builder section at line 171 and states that exported builders support consumers that need a bare URL, including `EventSource` and `XMLHttpRequest`. Their implementations are beyond the supplied excerpt and are not described here. [src/shared/api.ts:171-175]()

Sources: [src/shared/api.ts:171-175]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/i18n/config.ts](src/modules/i18n/config.ts)
- [src/modules/i18n/languages.ts](src/modules/i18n/languages.ts)
- [src/modules/i18n/locales/pt-BR/auth.json](src/modules/i18n/locales/pt-BR/auth.json)
- [src/modules/i18n/locales/pt-BR/codeEditor.json](src/modules/i18n/locales/pt-BR/codeEditor.json)
- [src/modules/i18n/locales/pt-BR/git.json](src/modules/i18n/locales/pt-BR/git.json)
- [src/modules/i18n/locales/pt-BR/sidebar.json](src/modules/i18n/locales/pt-BR/sidebar.json)
- [src/modules/i18n/locales/pt-BR/tasks.json](src/modules/i18n/locales/pt-BR/tasks.json)
- [src/modules/i18n/locales/tr/auth.json](src/modules/i18n/locales/tr/auth.json)
- [src/modules/i18n/locales/tr/codeEditor.json](src/modules/i18n/locales/tr/codeEditor.json)
- [src/modules/i18n/locales/tr/common.json](src/modules/i18n/locales/tr/common.json)
- [src/modules/i18n/locales/tr/git.json](src/modules/i18n/locales/tr/git.json)
- [src/modules/i18n/locales/tr/tasks.json](src/modules/i18n/locales/tr/tasks.json)

</details>



The CloudCLI internationalization (i18n) system provides multi-language support for the entire user interface. It is built on `i18next` and `react-i18next`, utilizing a namespace-based architecture to manage translation resources efficiently [src/modules/i18n/config.ts:1-13](). The system supports dynamic language switching, persistent user preferences, and specialized handling for various character sets across its supported locales.

## System Overview

The i18n system is initialized in `src/modules/i18n/config.ts` [src/modules/i18n/config.ts:1-13](), where it configures the `i18next` instance with React integration [src/modules/i18n/config.ts:12-13](). It identifies user preferences, primarily relying on `localStorage` to persist selected locales.

### Core Components and Logic Flow

The following diagram illustrates how the i18n configuration bridges the natural language requirements to the code entities that manage them.

**i18n Initialization and Resource Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        EN["English (en)"]
        ZH["SimplifiedChinese (zh-CN)"]
        JA["Japanese (ja)"]
        KO["Korean (ko)"]
        TR["Turkish (tr)"]
        PT["PortugueseBrazil (pt-BR)"]
    end

    subgraph "Code Entity Space"
        I18N_INIT["i18nInit() in config.ts"]
        LANG_REG["languagesRegistry in languages.ts"]
        GET_SAVED["getLanguage()"]
        STORE["localStorageUserLanguage"]
        
        subgraph "Namespaces (ns)"
            NS_COMMON["common.json"]
            NS_CHAT["chat.json"]
            NS_SETTINGS["settings.json"]
            NS_TASKS["tasks.json"]
            NS_GIT["git.json"]
        end
    end

    EN --> LANG_REG
    ZH --> LANG_REG
    JA --> LANG_REG
    TR --> LANG_REG
    PT --> LANG_REG
    
    LANG_REG --> I18N_INIT
    STORE --> GET_SAVED
    GET_SAVED --> I18N_INIT
    I18N_INIT --> NS_COMMON
    I18N_INIT --> NS_CHAT
    I18N_INIT --> NS_SETTINGS
    I18N_INIT --> NS_TASKS
    I18N_INIT --> NS_GIT
```
Sources: [src/modules/i18n/config.ts:1-137](), [src/modules/i18n/languages.ts:11-93]()

## Supported Languages

The application currently supports fifteen locales. These are registered in a central registry `src/modules/i18n/languages.ts` [src/modules/i18n/languages.ts:17-93]() that provides metadata for UI selectors, such as native names for display.

| Language | Code | Native Name | File Reference |
| :--- | :--- | :--- | :--- |
| English | `en` | English | [src/modules/i18n/languages.ts:18-22]() |
| French | `fr` | Français | [src/modules/i18n/languages.ts:23-27]() |
| Spanish | `es` | Español | [src/modules/i18n/languages.ts:28-32]() |
| Korean | `ko` | 한국어 | [src/modules/i18n/languages.ts:33-37]() |
| Simplified Chinese | `zh-CN` | 简体中文 | [src/modules/i18n/languages.ts:38-42]() |
| Traditional Chinese | `zh-TW` | 繁體中文 | [src/modules/i18n/languages.ts:43-47]() |
| Japanese | `ja` | 日本語 | [src/modules/i18n/languages.ts:48-52]() |
| Russian | `ru` | Русский | [src/modules/i18n/languages.ts:53-57]() |
| German | `de` | Deutsch | [src/modules/i18n/languages.ts:58-62]() |
| Turkish | `tr` | Türkçe | [src/modules/i18n/languages.ts:63-67]() |
| Italian | `it` | Italiano | [src/modules/i18n/languages.ts:68-72]() |
| Indonesian | `id` | Bahasa Indonesia | [src/modules/i18n/languages.ts:73-77]() |
| Czech | `cs` | Čeština | [src/modules/i18n/languages.ts:78-82]() |
| Hebrew | `he` | עברית | [src/modules/i18n/languages.ts:83-87]() |
| Portuguese (Brazil) | `pt-BR` | Português (Brasil) | [src/modules/i18n/languages.ts:88-92]() |

For details on adding new locales, configuration initialization, and translation coverage testing, see [i18n Configuration and Language Support](#8.1).

Sources: [src/modules/i18n/languages.ts:11-98]()

## Locale File Structure

Translations are organized into **Namespaces**. This prevents a single monolithic JSON file and allows for better maintainability. Each locale directory (e.g., `src/modules/i18n/locales/tr/`) contains separate JSON files for different functional areas of the app [src/modules/i18n/locales/tr/common.json:1-19]().

**Translation Key Resolution**
```mermaid
graph LR
    subgraph "UI Component"
        COMP["useTranslation()"]
    end

    subgraph "Key Taxonomy"
        KEY["common:buttons.save"]
    end

    subgraph "Resource Bundle"
        FILE["en/common.json"]
        VAL["Save"]
        VAL_TR["Kaydet"]
    end

    COMP -->|requests| KEY
    KEY -->|mapped to| FILE
    FILE -->|returns| VAL
    FILE -.->|tr| VAL_TR
```
Sources: [src/modules/i18n/locales/tr/common.json:2-3](), [src/modules/i18n/locales/tr/codeEditor.json:1-11](), [src/modules/i18n/locales/tr/auth.json:1-10]()

### Primary Namespaces
*   `common`: Shared UI elements like buttons (`save`, `cancel`), status indicators, and general navigation [src/modules/i18n/locales/tr/common.json:2-59]().
*   `chat`: Messaging interface, tool outputs, and provider-specific prompts [src/modules/i18n/config.ts:20-114]().
*   `settings`: Configuration panels, MCP server management, and appearance options [src/modules/i18n/config.ts:17-111]().
*   `sidebar`: Project and session navigation, search, and activity history [src/modules/i18n/locales/pt-BR/sidebar.json:1-69]().
*   `codeEditor`: Editor toolbars, diff viewing controls, and file operations [src/modules/i18n/locales/tr/codeEditor.json:1-11]().
*   `git`: Version control, branch management, and commit composers [src/modules/i18n/locales/tr/git.json:1-12]().
*   `tasks`: TaskMaster-specific terminology and implementation plan labels [src/modules/i18n/locales/tr/tasks.json:1-25]().
*   `auth`: Login, registration, and onboarding flows [src/modules/i18n/locales/tr/auth.json:1-75]().

For a full breakdown of the key taxonomy, namespace structures, and interpolation patterns (e.g., `{{count}}`), see [Locale Namespaces and Translation Keys](#8.2).

Sources: [src/modules/i18n/locales/tr/common.json:1-186](), [src/modules/i18n/locales/tr/git.json:1-166]()

## Implementation Details

The i18n system is designed with several robust behaviors:
1.  **Fallback to English**: If a specific translation key is missing in the selected language, the system defaults to the `en` locale resource bundle.
2.  **Persistent Selection**: Utility functions like `getLanguage` and registry checks ensure user preferences remain consistent across sessions [src/modules/i18n/languages.ts:95-108]().
3.  **React Integration**: Uses `initReactI18next` for seamless hook bindings (`useTranslation`) across all frontend modules [src/modules/i18n/config.ts:12-13]().

### Sub-pages
- [i18n Configuration and Language Support](#8.1) — Technical setup of `i18next`, the language registry [src/modules/i18n/languages.ts:11-93](), supported locales, RTL handling, and translation coverage tests.
- [Locale Namespaces and Translation Keys](#8.2) — Detailed guide to the translation files, namespace taxonomy, key naming conventions, and interpolation placeholders.

Sources: [src/modules/i18n/config.ts:1-137](), [src/modules/i18n/languages.ts:1-108]()

---

# Page: i18n Configuration and Language Support

# i18n Configuration and Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/i18n/config.ts](src/modules/i18n/config.ts)
- [src/modules/i18n/languages.ts](src/modules/i18n/languages.ts)
- [src/modules/i18n/locales/pt-BR/auth.json](src/modules/i18n/locales/pt-BR/auth.json)
- [src/modules/i18n/locales/pt-BR/codeEditor.json](src/modules/i18n/locales/pt-BR/codeEditor.json)
- [src/modules/i18n/locales/pt-BR/git.json](src/modules/i18n/locales/pt-BR/git.json)
- [src/modules/i18n/locales/pt-BR/sidebar.json](src/modules/i18n/locales/pt-BR/sidebar.json)
- [src/modules/i18n/locales/pt-BR/tasks.json](src/modules/i18n/locales/pt-BR/tasks.json)
- [src/modules/i18n/locales/tr/auth.json](src/modules/i18n/locales/tr/auth.json)
- [src/modules/i18n/locales/tr/codeEditor.json](src/modules/i18n/locales/tr/codeEditor.json)
- [src/modules/i18n/locales/tr/common.json](src/modules/i18n/locales/tr/common.json)
- [src/modules/i18n/locales/tr/git.json](src/modules/i18n/locales/tr/git.json)
- [src/modules/i18n/locales/tr/tasks.json](src/modules/i18n/locales/tr/tasks.json)
- [src/modules/i18n/locales/zh-CN/git.json](src/modules/i18n/locales/zh-CN/git.json)
- [src/modules/i18n/locales/zh-TW/git.json](src/modules/i18n/locales/zh-TW/git.json)
- [src/modules/i18n/tests/translationCoverage.test.ts](src/modules/i18n/tests/translationCoverage.test.ts)

</details>



This page documents the frontend internationalization system in `src/modules/i18n`. Its scope is the i18next configuration, the supported-language registry, locale resources, and the translation-coverage checks shown here. The available configuration excerpt shows resource imports but does not include the initialization options or a language-direction setting; consequently, fallback, detection, lazy-loading, persistence, and RTL behavior cannot be established from the provided code. [src/modules/i18n/config.ts:1-137]()

## Core Configuration

`src/modules/i18n/config.ts` imports `i18next` and `initReactI18next`, then imports locale JSON resources for use by the configuration module. The shown imports cover the `common`, `settings`, `auth`, `sidebar`, `chat`, `codeEditor`, `tasks`, and `git` namespaces for some locales. The excerpt does not show the `i18n.init()` call or its options, so initialization behavior beyond these imports is not specified here. [src/modules/i18n/config.ts:12-137]()

### Resource Imports

The English imports shown include all eight namespaces listed above. The displayed imports for other locales vary: for example, French imports through `tasks`, while Spanish imports `git` as well; Simplified Chinese imports all eight shown namespaces. This excerpt does not show the complete resource map or all locale imports. [src/modules/i18n/config.ts:15-64]()

| Locale represented in shown imports | Namespaces visible in the excerpt |
|---|---|
| `en` | `common`, `settings`, `auth`, `sidebar`, `chat`, `codeEditor`, `tasks`, `git` |
| `fr` | `common`, `settings`, `auth`, `sidebar`, `chat`, `codeEditor`, `tasks` |
| `es` | `common`, `settings`, `auth`, `sidebar`, `chat`, `codeEditor`, `tasks`, `git` |
| `ko` | `common`, `settings`, `auth`, `sidebar`, `chat`, `codeEditor`, `tasks` |
| `zh-CN` | `common`, `settings`, `auth`, `sidebar`, `chat`, `codeEditor`, `tasks`, `git` |

Sources: [src/modules/i18n/config.ts:15-64]()

### Resource and Component Relationship

This diagram maps locale resource files to the configuration module’s import identifiers. It illustrates the resource-to-code connection visible in the supplied excerpt; it does not assert an unshown component call path or initialization behavior. [src/modules/i18n/config.ts:12-64]()

**Locale resources mapped to configuration imports**

```mermaid
graph LR
    subgraph "Natural Language Space"
        ENCommon["locales/en/common.json"]
        ENGit["locales/en/git.json"]
        ZHCommon["locales/zh-CN/common.json"]
        ZHGit["locales/zh-CN/git.json"]
    end
    subgraph "Code Entity Space"
        ENCommonImport["enCommon"]
        ENGitImport["enGit"]
        ZHCommonImport["zhCommon"]
        ZHGitImport["zhGit"]
        Config["src/modules/i18n/config.ts"]
    end
    ENCommon -->|"import"| ENCommonImport
    ENGit -->|"import"| ENGitImport
    ZHCommon -->|"import"| ZHCommonImport
    ZHGit -->|"import"| ZHGitImport
    ENCommonImport --> Config
    ENGitImport --> Config
    ZHCommonImport --> Config
    ZHGitImport --> Config
```

Sources: [src/modules/i18n/config.ts:15-25](), [src/modules/i18n/config.ts:56-64]()

## Language Registry

`src/modules/i18n/languages.ts` defines the `Language` type and exports a `languages` array. Each entry includes a locale `value`, an English `label`, and a `nativeName`. The registry also exports helpers to look up a language, return all codes, or check whether a code is supported. [src/modules/i18n/languages.ts:11-15](), [src/modules/i18n/languages.ts:17-93](), [src/modules/i18n/languages.ts:95-108]()

### Supported Locales

The registry contains these 15 locale codes: `en`, `es`, `fr`, `de`, `it`, `ru`, `tr`, `ko`, `ja`, `zh-CN`, `zh-TW`, `cs`, `pt-BR`, `he`, and `id`. The language metadata, including display and native names, is defined in the registry. [src/modules/i18n/languages.ts:17-93]()

| Code | Label | Native name |
|---|---|---|
| `en` | English | English |
| `es` | Spanish | Español |
| `fr` | French | Français |
| `de` | German | Deutsch |
| `it` | Italian | Italiano |
| `ru` | Russian | Русский |
| `tr` | Turkish | Türkçe |
| `ko` | Korean | 한국어 |
| `ja` | Japanese | 日本語 |
| `zh-CN` | Simplified Chinese | 简体中文 |
| `zh-TW` | Traditional Chinese | 繁體中文 |
| `cs` | Czech | Čeština |
| `pt-BR` | Portuguese (Brazil) | Português (Brasil) |
| `he` | Hebrew | עברית |
| `id` | Indonesian | Bahasa Indonesia |

Sources: [src/modules/i18n/languages.ts:17-93]()

### Registry Utility Functions

- `getLanguage(value)` searches `languages` by exact `value` and returns the matching `Language`, or `undefined` when there is no match. [src/modules/i18n/languages.ts:95-98]()
- `getLanguageValues()` maps the registry to its locale-code strings. [src/modules/i18n/languages.ts:100-103]()
- `isLanguageSupported(value)` checks for an exact code match and returns a boolean. [src/modules/i18n/languages.ts:105-108]()

**Registry lookup from application code**

```mermaid
flowchart LR
    Input["locale code"] --> GetLanguage["getLanguage(value)"]
    Input --> Supported["isLanguageSupported(value)"]
    Languages["languages: Language[]"] --> GetLanguage
    Languages --> Supported
    Languages --> Values["getLanguageValues()"]
    GetLanguage --> Result["Language or undefined"]
    Supported --> Bool["boolean"]
    Values --> Codes["string[]"]
```

Sources: [src/modules/i18n/languages.ts:11-15](), [src/modules/i18n/languages.ts:17-17](), [src/modules/i18n/languages.ts:95-108]()

## Namespace Structure

The shown resource imports use namespace JSON files under `src/modules/i18n/locales/<locale>/`. The namespace names visible in `config.ts` are `common`, `settings`, `auth`, `sidebar`, `chat`, `codeEditor`, `tasks`, and `git`. Presence of an import in the excerpt does not establish that every locale contains every namespace. [src/modules/i18n/config.ts:15-64]()

The Turkish `common.json` and `codeEditor.json` examples show nested translation keys and interpolation placeholders such as `{{count}}` and `{{fileName}}`. The Turkish and Chinese Git resources show parallel `git` key structures, including labels for tabs, confirmations, changes, and Git operations. [src/modules/i18n/locales/tr/common.json:1-80](), [src/modules/i18n/locales/tr/codeEditor.json:1-50](), [src/modules/i18n/locales/tr/git.json:1-78](), [src/modules/i18n/locales/zh-CN/git.json:1-78](), [src/modules/i18n/locales/zh-TW/git.json:1-78]()

### Locale Files to Namespaces

The translation coverage test imports both Chinese Git resources and checks them against the English `git` resource bundle registered with `i18n`. This identifies `git` as a namespace exercised by the test; the test excerpt does not establish the full namespace configuration. [src/modules/i18n/tests/translationCoverage.test.ts:7-9](), [src/modules/i18n/tests/translationCoverage.test.ts:61-79]()

**Chinese Git resources and coverage-test entities**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        EnGit["locales/en/git.json"]
        ZhCNGit["locales/zh-CN/git.json"]
        ZhTWGit["locales/zh-TW/git.json"]
    end
    subgraph "Code Entity Space"
        I18n["i18n"]
        Test["translationCoverage.test.ts"]
        Flatten["flatten()"]
        Bundle["i18n.getResourceBundle(locale, git)"]
    end
    EnGit -->|"baseline resource"| Bundle
    ZhCNGit -->|"zhCNGit import"| Test
    ZhTWGit -->|"zhTWGit import"| Test
    I18n --> Bundle
    Bundle --> Flatten
    Test --> Flatten
```

Sources: [src/modules/i18n/tests/translationCoverage.test.ts:7-9](), [src/modules/i18n/tests/translationCoverage.test.ts:31-47](), [src/modules/i18n/tests/translationCoverage.test.ts:56-79]()

## RTL and Language Direction

The supplied language registry includes Hebrew (`he`), but the shown files do not define a direction field on `Language` or show code that sets document direction, configures i18next RTL behavior, or applies RTL-specific layout. The presence of a Hebrew locale alone does not establish RTL handling. [src/modules/i18n/languages.ts:11-15](), [src/modules/i18n/languages.ts:17-93](), [src/modules/i18n/config.ts:1-137]()

Sources: [src/modules/i18n/languages.ts:11-15](), [src/modules/i18n/languages.ts:17-93](), [src/modules/i18n/config.ts:1-137]()

## Adding New Languages

The registry and configuration imports are separate implementation points: `languages.ts` provides the supported-code metadata, while `config.ts` contains explicit imports for locale JSON resources. Adding a locale therefore requires updating the registry and ensuring its resources are represented in the configuration. The available excerpt does not show the complete configuration resource map, so follow the existing full-file pattern for the precise resource-registration changes. [src/modules/i18n/languages.ts:11-17](), [src/modules/i18n/languages.ts:17-93](), [src/modules/i18n/config.ts:15-137]()

A practical checklist:

1. Add a `Language` entry to `languages` with the locale code, English label, and native name. [src/modules/i18n/languages.ts:11-15](), [src/modules/i18n/languages.ts:17-93]()
2. Add the locale’s translation JSON files under `src/modules/i18n/locales/<locale>/`, following the existing namespace-file organization visible in the imports and examples. [src/modules/i18n/config.ts:15-64](), [src/modules/i18n/locales/tr/common.json:1-4]()
3. Add imports and resource registration for the new locale in `config.ts`, following the project’s existing configuration pattern. The supplied excerpt shows imports but not the registration object. [src/modules/i18n/config.ts:15-137]()
4. Use the translation coverage test as a model for checks that locale resources are registered and have the expected key coverage. The shown assertions specifically target Chinese `git` bundles. [src/modules/i18n/tests/translationCoverage.test.ts:61-113]()

Sources: [src/modules/i18n/languages.ts:11-17](), [src/modules/i18n/languages.ts:17-93](), [src/modules/i18n/config.ts:15-137](), [src/modules/i18n/tests/translationCoverage.test.ts:61-113]()

## Translation Coverage Test

`src/modules/i18n/tests/translationCoverage.test.ts` contains focused checks for the Chinese `git` namespace. It imports `zh-CN` and `zh-TW` Git resources and uses `flatten()` to convert nested objects into dot-separated leaf keys. [src/modules/i18n/tests/translationCoverage.test.ts:1-9](), [src/modules/i18n/tests/translationCoverage.test.ts:31-47](), [src/modules/i18n/tests/translationCoverage.test.ts:56-59]()

The visible tests verify that the English Git baseline has more than 150 flattened entries, that each Chinese locale registers a `git` bundle, that every English Git key exists in each localized bundle, and that localized values are not blank. They also compare interpolation placeholders and `<ref>` tag counts with the English strings. [src/modules/i18n/tests/translationCoverage.test.ts:61-112]()

A further test switches the active i18n language and checks selected Git-panel strings to ensure they render Chinese text rather than silently matching the English fallback. It restores the previous language in a `finally` block. [src/modules/i18n/tests/translationCoverage.test.ts:121-167]()

Sources: [src/modules/i18n/tests/translationCoverage.test.ts:31-54](), [src/modules/i18n/tests/translationCoverage.test.ts:61-112](), [src/modules/i18n/tests/translationCoverage.test.ts:121-167]()

---

# Page: Locale Namespaces and Translation Keys

# Locale Namespaces and Translation Keys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/i18n/locales/cs/common.json](src/modules/i18n/locales/cs/common.json)
- [src/modules/i18n/locales/de/chat.json](src/modules/i18n/locales/de/chat.json)
- [src/modules/i18n/locales/de/settings.json](src/modules/i18n/locales/de/settings.json)
- [src/modules/i18n/locales/de/sidebar.json](src/modules/i18n/locales/de/sidebar.json)
- [src/modules/i18n/locales/en/chat.json](src/modules/i18n/locales/en/chat.json)
- [src/modules/i18n/locales/en/common.json](src/modules/i18n/locales/en/common.json)
- [src/modules/i18n/locales/en/settings.json](src/modules/i18n/locales/en/settings.json)
- [src/modules/i18n/locales/en/sidebar.json](src/modules/i18n/locales/en/sidebar.json)
- [src/modules/i18n/locales/es/chat.json](src/modules/i18n/locales/es/chat.json)
- [src/modules/i18n/locales/es/common.json](src/modules/i18n/locales/es/common.json)
- [src/modules/i18n/locales/es/settings.json](src/modules/i18n/locales/es/settings.json)
- [src/modules/i18n/locales/es/sidebar.json](src/modules/i18n/locales/es/sidebar.json)
- [src/modules/i18n/locales/fr/chat.json](src/modules/i18n/locales/fr/chat.json)
- [src/modules/i18n/locales/fr/settings.json](src/modules/i18n/locales/fr/settings.json)
- [src/modules/i18n/locales/fr/sidebar.json](src/modules/i18n/locales/fr/sidebar.json)
- [src/modules/i18n/locales/id/settings.json](src/modules/i18n/locales/id/settings.json)
- [src/modules/i18n/locales/it/chat.json](src/modules/i18n/locales/it/chat.json)
- [src/modules/i18n/locales/it/settings.json](src/modules/i18n/locales/it/settings.json)
- [src/modules/i18n/locales/it/sidebar.json](src/modules/i18n/locales/it/sidebar.json)
- [src/modules/i18n/locales/ja/chat.json](src/modules/i18n/locales/ja/chat.json)
- [src/modules/i18n/locales/ja/settings.json](src/modules/i18n/locales/ja/settings.json)
- [src/modules/i18n/locales/ja/sidebar.json](src/modules/i18n/locales/ja/sidebar.json)
- [src/modules/i18n/locales/ko/chat.json](src/modules/i18n/locales/ko/chat.json)
- [src/modules/i18n/locales/ko/settings.json](src/modules/i18n/locales/ko/settings.json)
- [src/modules/i18n/locales/ko/sidebar.json](src/modules/i18n/locales/ko/sidebar.json)
- [src/modules/i18n/locales/ru/chat.json](src/modules/i18n/locales/ru/chat.json)
- [src/modules/i18n/locales/ru/settings.json](src/modules/i18n/locales/ru/settings.json)
- [src/modules/i18n/locales/ru/sidebar.json](src/modules/i18n/locales/ru/sidebar.json)
- [src/modules/i18n/locales/tr/chat.json](src/modules/i18n/locales/tr/chat.json)
- [src/modules/i18n/locales/tr/settings.json](src/modules/i18n/locales/tr/settings.json)
- [src/modules/i18n/locales/tr/sidebar.json](src/modules/i18n/locales/tr/sidebar.json)
- [src/modules/i18n/locales/zh-CN/chat.json](src/modules/i18n/locales/zh-CN/chat.json)
- [src/modules/i18n/locales/zh-CN/settings.json](src/modules/i18n/locales/zh-CN/settings.json)
- [src/modules/i18n/locales/zh-CN/sidebar.json](src/modules/i18n/locales/zh-CN/sidebar.json)
- [src/modules/i18n/locales/zh-TW/chat.json](src/modules/i18n/locales/zh-TW/chat.json)
- [src/modules/i18n/locales/zh-TW/settings.json](src/modules/i18n/locales/zh-TW/settings.json)
- [src/modules/plugins/PluginSettingsTab.tsx](src/modules/plugins/PluginSettingsTab.tsx)
- [src/modules/project-workspace/WorkspaceHeader.tsx](src/modules/project-workspace/WorkspaceHeader.tsx)
- [src/modules/project-workspace/WorkspaceTitle.tsx](src/modules/project-workspace/WorkspaceTitle.tsx)
- [src/modules/sidebar/SidebarProjectSessions.tsx](src/modules/sidebar/SidebarProjectSessions.tsx)

</details>



This page documents the internationalization (i18n) schema for CloudCLI. The system uses a namespace-based organization to separate translation keys by functional UI areas. This structure ensures that the frontend can load only the necessary translations for specific contexts and provides a clear taxonomy for developers adding new features.

Sources: `[src/modules/i18n/locales/en/settings.json:1-10]()`, `[src/modules/i18n/locales/en/chat.json:1-15]()`

---

## Namespace Organization

CloudCLI organizes its translation strings into primary namespaces, stored as separate JSON files within the locale directories under `src/modules/i18n/locales/`.

| Namespace | Purpose | Key Content |
| :--- | :--- | :--- |
| `common` | Global UI elements | Generic buttons, status indicators, and shared layout elements. |
| `chat` | Core AI interaction | Message types, tool execution results, thinking indicators, and provider options. |
| `settings` | User configuration | Account parameters, MCP server management, appearance toggles, and notifications. |
| `sidebar` | Navigation & Discovery | Project lists, session history, search filters, and relative time stamps. |
| `codeEditor` | Editor interface | Diff view labels, file operations, and code editor preferences. |
| `tasks` | TaskMaster integration | Task lists, status updates, and PRD editor labels. |
| `auth` | Authentication | Login tokens, credential checks, and session security. |

Sources: `[src/modules/i18n/locales/en/settings.json:1-137]()`, `[src/modules/i18n/locales/en/chat.json:1-178]()`

---

## Translation Key Taxonomy

### 1. Chat Namespace (`chat.json`)
The `chat` namespace manages messaging primitives, tool feedback, and provider-specific configurations.
* **Provider Metadata:** Identifies backends via keys like `claude`, `cursor`, `codex`, and `opencode` `[src/modules/i18n/locales/en/chat.json:14-22]()`.
* **Tool Execution:** Status keys for file modifications (`creatingFile`, `updatingTodo`) and search outputs `[src/modules/i18n/locales/en/chat.json:23-37]()`.
* **Thinking & Input States:** Status labels for reasoning display (`thinking.title`) and prompt instructions (`input.placeholder`) `[src/modules/i18n/locales/en/chat.json:84-87](), [src/modules/i18n/locales/en/chat.json:165-167]()`.
* **Permission Modes:** Execution control keys for Codex modes (`bypassPermissions`, `acceptEdits`) `[src/modules/i18n/locales/en/chat.json:141-146]()`.

Sources: `[src/modules/i18n/locales/en/chat.json:1-178]()`

### 2. Settings Namespace (`settings.json`)
This namespace structures parameters for user preferences, MCP servers, and notifications.
* **MCP Management:** Model Context Protocol configuration keys for server status, transport types, and scoping (`mcp.scope.user`, `mcp.scope.project`) `[src/modules/i18n/locales/en/settings.json:20-37]()`.
* **Appearance & Quick Settings:** Display options including `darkMode`, `showThinking`, and editor themes `[src/modules/i18n/locales/en/settings.json:38-47](), [src/modules/i18n/locales/en/settings.json:68-79]()`.
* **Notifications & Webhooks:** Delivery endpoints, event selectors, and signing secret management `[src/modules/i18n/locales/en/settings.json:138-190]()`.
* **Plugins:** Integration settings and ecosystem references `[src/modules/plugins/PluginSettingsTab.tsx:40-149]()`.

Sources: `[src/modules/i18n/locales/en/settings.json:1-190](), [src/modules/plugins/PluginSettingsTab.tsx:40-149]()`

### 3. Sidebar Namespace (`sidebar.json`)
Controls navigation trees, session searches, and project management states.
* **Time Formats:** Relative intervals such as `justNow`, `minutesAgo`, and `hoursAgo` `[src/modules/i18n/locales/tr/sidebar.json:95-103]()`.
* **Action Confirmations:** Destructive action prompts including `deleteSessionConfirm` and `deleteProjectConfirm` `[src/modules/i18n/locales/tr/sidebar.json:109-110]()`.

Sources: `[src/modules/i18n/locales/tr/sidebar.json:1-183]()`

---

## Interpolation Placeholders and Data Flow

CloudCLI uses `react-i18next` for translation interpolation using double-curly-brace syntax (`{{variable}}`).

| Pattern | Namespace | Example Usage |
| :--- | :--- | :--- |
| `{{count}}` | `chat` / `sidebar` | "Found {{count}} files" `[src/modules/i18n/locales/en/chat.json:39]()` |
| `{{provider}}` | `chat` | "ask {{provider}} anything..." `[src/modules/i18n/locales/en/chat.json:166]()` |
| `{{time}}` | `chat` | "reset at **{{time}} {{timezone}}**" `[src/modules/i18n/locales/en/chat.json:137]()` |
| `{{tool}}` | `chat` | "Grant permission for {{tool}}" `[src/modules/i18n/locales/en/chat.json:121]()` |

### Localization Data Flow

Title: Localization Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        EN["src/modules/i18n/locales/en/sidebar.json"]
        TR["src/modules/i18n/locales/tr/sidebar.json"]
        KO["src/modules/i18n/locales/ko/sidebar.json"]
    end

    subgraph "Code Entity Space"
        I18N_CONFIG["i18n/config.ts"]
        USE_TRANSLATION["useTranslation()"]
        SIDEBAR_ITEM["SidebarProjectSessions.tsx"]
        VM_UTIL["PluginSettingsTab.tsx"]
    end

    EN --> I18N_CONFIG
    TR --> I18N_CONFIG
    KO --> I18N_CONFIG
    I18N_CONFIG --> USE_TRANSLATION
    USE_TRANSLATION -- "t" --> SIDEBAR_ITEM
    SIDEBAR_ITEM -- "t passed to" --> VM_UTIL
    SIDEBAR_ITEM -- "t('tooltips.activeSessionIndicator')" --> UI["UI Tooltip: Recently active"]
```

Sources: `[src/modules/plugins/PluginSettingsTab.tsx:1-25](), [src/modules/i18n/locales/tr/sidebar.json:45-63]()`

---

## Component-to-Namespace Mapping

The following diagram associates UI modules with their corresponding i18n translation namespaces and consumer components.

Title: UI Component to i18n Mapping
```mermaid
graph LR
    subgraph "UI Area"
        SIDEBAR["Sidebar Navigation"]
        CHAT_INTERFACE["Chat Interface"]
        SET_MODAL["Settings Modal"]
        PLUGIN_TAB["PluginSettingsTab.tsx"]
    end

    subgraph "i18n Namespace"
        NS_SIDEBAR["sidebar.json"]
        NS_CHAT["chat.json"]
        NS_SETTINGS["settings.json"]
    end

    subgraph "React Components"
        COMP_SIDE["SidebarProjectSessions.tsx"]
        COMP_CHAT["chat.json"]
        COMP_PLUG["PluginSettingsTab.tsx"]
    end

    SIDEBAR --> NS_SIDEBAR
    NS_SIDEBAR --> COMP_SIDE

    CHAT_INTERFACE --> NS_CHAT
    NS_CHAT --> COMP_CHAT

    SET_MODAL --> NS_SETTINGS
    NS_SETTINGS --> COMP_PLUG

    PLUGIN_TAB --> NS_SETTINGS
    NS_SETTINGS --> COMP_PLUG
```

Sources: `[src/modules/plugins/PluginSettingsTab.tsx:1-25](), [src/modules/i18n/locales/en/chat.json:1-20]()`

---

# Page: Build, Packaging and Deployment

# Build, Packaging and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.release-it.json](.release-it.json)
- [CHANGELOG.md](CHANGELOG.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/promote-dist-server.mjs](scripts/promote-dist-server.mjs)
- [server/tsconfig.json](server/tsconfig.json)

</details>



This page provides an overview of the build scripts, release automation, and distribution channels for CloudCLI. CloudCLI supports multiple deployment targets including self-hosted npm packages, Electron desktop applications, and containerized Docker sandboxes.

For detailed information, refer to the child pages:
- [Build System and TypeScript Configuration](#9.1)
- [Environment Configuration](#9.2)
- [Release Automation](#9.3)
- [Desktop Application (Electron)](#9.4)
- [Docker and Sandbox Deployment](#9.5)

---

## Build and Compilation Overview

The build pipeline compiles the React frontend using Vite and the Node.js backend using TypeScript (`tsc`) with path aliases (`tsc-alias`). A dedicated promotion script ensures atomic updates to live server deployments.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        "ClientBuild"["Vite Client Build"]
        "ServerBuild"["TypeScript Server Build"]
        "PromotionScript"["Atomic Server Promotion"]
    end

    subgraph "CodeEntitySpace"
        "vite_config"["vite.config"]
        "package_json"["package.json:47-51"]
        "server_tsconfig"["server/tsconfig.json:1-40"]
        "promote_script"["scripts/promote-dist-server.mjs:1-51"]
    end

    "ClientBuild" --> "package_json"
    "ServerBuild" --> "server_tsconfig"
    "ServerBuild" --> "promote_script"
    "PromotionScript" --> "promote_script"

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Sources:** [package.json:47-51](), [server/tsconfig.json:1-40](), [scripts/promote-dist-server.mjs:1-50]()

The build process is coordinated via scripts defined in `package.json`. The client is built into `dist/` [package.json:17](), while the server is compiled to `dist-server.next/` before being safely atomically moved to `dist-server/` via `scripts/promote-dist-server.mjs` [server/tsconfig.json:30](), [scripts/promote-dist-server.mjs:32-50]().

---

## Release Automation and Distribution Channels

Releases are managed via `release-it` and GitHub Actions workflows, publishing updates to npm, GitHub Releases, and packaging desktop binaries.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        "ReleaseWorkflow"["GitHub Actions Release Workflow"]
        "ReleaseIt"["Release-it Automation Tool"]
        "ElectronBuilder"["Electron Builder Packaging"]
    end

    subgraph "CodeEntitySpace"
        "workflow_yaml" [.github/workflows/release.yml:1-80]
        "release_json" [.release-it.json:1-42]
        "package_build" [package.json:67-152]
    end

    "ReleaseWorkflow" --> "workflow_yaml"
    "ReleaseIt" --> "release_json"
    "ElectronBuilder" --> "package_build"

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Sources:** [.github/workflows/release.yml:1-79](), [.release-it.json:1-42](), [package.json:67-152]()

The distribution pipeline handles multiple channels:
- **npm Package**: Published via `release-it` using trusted publishing OIDC credentials [package.json:2-3](), [.github/workflows/release.yml:45-64]().
- **Electron Desktop**: Packaged via `electron-builder` with targets for macOS (`dmg`), Windows (`nsis`), and Linux (`deb`) [package.json:41-43](), [package.json:67-152]().
- **Docker and Sandbox**: Containerized deployment configurations.

---

## Child Pages

- **[Build System and TypeScript Configuration](#9.1)** — package.json scripts, client (Vite) and server (`tsc` + `tsc-alias` + `promote-dist-server`) builds, `tsconfig` layout, oxlint, husky hooks, tests.
- **[Environment Configuration](#9.2)** — `.env.example` variables, vite.config proxying, ports, subpath hosting via nginx template, CLI service options.
- **[Release Automation](#9.3)** — `release-it` configuration and changelog sections, GitHub Actions release/docker/desktop workflows, server bundle, issue templates, contributing guide.
- **[Desktop Application (Electron)](#9.4)** — `electron/main.js`, `desktopWindow`, viewHost and tabs, launcher, local server installer, cloud mode, desktop notifications, icon generation scripts, packaging targets and `cloudcli://` protocol.
- **[Docker and Sandbox Deployment](#9.5)** — `docker/claude-code` and `docker/codex` images, shared install/start scripts, docker GitHub workflow, `sbx` sandbox mode, `redirect-package`.

---

# Page: Build System and TypeScript Configuration

# Build System and TypeScript Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.release-it.json](.release-it.json)
- [CHANGELOG.md](CHANGELOG.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/promote-dist-server.mjs](scripts/promote-dist-server.mjs)
- [server/tsconfig.json](server/tsconfig.json)
- [src/vite-env.d.ts](src/vite-env.d.ts)
- [tsconfig.json](tsconfig.json)

</details>



This page documents the build system configuration, package scripts, TypeScript compilation pipeline for both client and server, code quality tooling, testing harnesses, and release/deployment scripts for CloudCLI.

---

## 1. Package Metadata and CLI Binaries

The application is distributed as an npm package under the name `@cloudcli-ai/cloudcli` [package.json:1-3](). It uses native ES modules (`type: "module"`) [package.json:7]() and exposes a command-line interface entry point via the `bin` field [package.json:9-11]().

```mermaid
graph LR
    subgraph "Package Manifest"
        PKG["package.json"]
        NAME["name: @cloudcli-ai/cloudcli"]
        TYPE["type: module"]
        MAIN["main: dist-server/server/index.js"]
        BIN["bin: cloudcli -> dist-server/server/modules/cli/cli.js"]
    end
    
    PKG --> NAME
    PKG --> TYPE
    PKG --> MAIN
    PKG --> BIN
```

The `files` array in `package.json` controls which artifacts are included when publishing to npm or packaging for deployment, including compiled server files (`dist-server/`), client assets (`dist/`), runtime directories (`server/`, `shared/`, `electron/`), and documentation scripts [package.json:12-21]().

Sources: [package.json:1-21]()

---

## 2. NPM Scripts Architecture

CloudCLI utilizes a dual-build and concurrent execution strategy managed via scripts in `package.json` [package.json:30-66](). 

```mermaid
graph TB
    subgraph "NPM Scripts"
        DEV["npm run dev"]
        BUILD["npm run build"]
        TEST["npm test / test:client"]
        LINT["npm run lint"]
    end
    
    subgraph "Execution Engines"
        CONCURRENT["concurrently"]
        TSX["tsx (Server JIT)"]
        VITE["Vite (Client Dev)"]
        TSC["tsc & tsc-alias"]
        OXLINT["oxlint"]
        VITEST["vitest / node:test"]
    end
    
    DEV --> CONCURRENT
    CONCURRENT --> TSX
    CONCURRENT --> VITE
    
    BUILD --> VITE
    BUILD --> TSC
    
    TEST --> TSX
    TEST --> VITEST
    
    LINT --> OXLINT
```

### Key Script Definitions

| Script Name | Command | Purpose |
|-------------|---------|---------|
| `dev` | `concurrently --kill-others "npm run server:dev" "npm run client"` | Runs Vite dev server and backend JIT-compiled via `tsx` simultaneously [package.json:31]() |
| `server:dev` | `tsx --tsconfig server/tsconfig.json server/index.ts` | Executes backend source files directly with hot reloading/JIT compilation [package.json:34]() |
| `build` | `npm run build:client && npm run build:server` | Executes production builds for both client and server components [package.json:47-50]() |
| `build:server` | `tsc -p server/tsconfig.json && tsc-alias -p server/tsconfig.json` | Compiles backend TypeScript and rewrites module path aliases [package.json:50]() |
| `postbuild:server` | `node scripts/promote-dist-server.mjs` | Promotes the staged server build safely into `dist-server/` [package.json:51]() |
| `typecheck` | `tsc --noEmit -p tsconfig.json && tsc --noEmit -p server/tsconfig.json` | Validates type correctness across both client and server projects [package.json:53]() |
| `test` | `tsx --tsconfig server/tsconfig.json --test "server/**/*.test.ts" "server/**/*.test.js"` | Runs backend test suites using Node.js built-in test runner [package.json:54]() |
| `test:client` | `vitest run` | Executes frontend tests via Vitest [package.json:55]() |
| `lint` | `oxlint src/ server/` | Lints frontend and backend source code using Oxlint [package.json:56]() |

Sources: [package.json:30-66]()

---

## 3. Client Build System (Vite) and Frontend TypeScript Layout

The frontend application is built with Vite and React. Its compilation settings are defined in root `tsconfig.json` [tsconfig.json:1-28]().

### Frontend Configuration (`tsconfig.json`)
* **Target & Lib**: Targets `ES2020` with support for DOM and DOM iterables [tsconfig.json:3-5]().
* **Module Resolution**: Configured with `moduleResolution: "Bundler"` and `jsx: "react-jsx"` [tsconfig.json:15, 19]().
* **Path Aliases**: Maps `@/*` to `src/*` to streamline imports across React components [tsconfig.json:8-12]().
* **Environment Globals**: References `vite/client` types and handles `__APP_VERSION__` injection at build time [src/vite-env.d.ts:1-8]().

Sources: [tsconfig.json:1-28](), [src/vite-env.d.ts:1-8]()

---

## 4. Server Build Pipeline: Compilation, Aliases, and Zero-Downtime Promotion

The backend operates under a distinct configuration located in `server/tsconfig.json` [server/tsconfig.json:1-40]().

### Backend Configuration (`server/tsconfig.json`)
* **Target & Module**: Targets `ES2022` using `NodeNext` module resolution rules to support native Node.js ESM [server/tsconfig.json:3-5]().
* **Root & Output Directories**: Sets `rootDir: ".."` and `outDir: "../dist-server.next"` to stage builds without disrupting active runtime executions [server/tsconfig.json:25-30]().
* **Path Mapping**: Maps `@/*` to `server/*` relative to the project root [server/tsconfig.json:11-14](). `tsc-alias` is subsequently executed post-compilation to rewrite these path aliases in the emitted JavaScript files [package.json:50]().

### Zero-Downtime Promotion (`scripts/promote-dist-server.mjs`)
To prevent corruption or crash loops caused by interrupted builds, the postbuild script (`postbuild:server`) stages outputs into `dist-server.next` before swapping directories [scripts/promote-dist-server.mjs:1-50]().

```mermaid
graph TD
    START["postbuild:server triggered [package.json:51]"]
    CHECK["Verify dist-server.next/server/index.js exists [scripts/promote-dist-server.mjs:32]"]
    BACKUP["Move existing dist-server to dist-server.old [scripts/promote-dist-server.mjs:38]"]
    PROMOTE["Rename dist-server.next to dist-server [scripts/promote-dist-server.mjs:42]"]
    RECOVER["Recovery mode: restore old build on boot if missing entrypoint [scripts/promote-dist-server.mjs:16]"]
    END["Server Ready"]

    START --> CHECK
    CHECK --> BACKUP
    BACKUP --> PROMOTE
    PROMOTE --> END
    RECOVER -.- END
```

Sources: [server/tsconfig.json:1-40](), [scripts/promote-dist-server.mjs:1-50](), [package.json:50-51]()

---

## 5. Code Quality: Oxlint and Husky Hooks

### Oxlint Integration
CloudCLI employs `oxlint` for performant static analysis across both frontend (`src/`) and backend (`server/`) directories [package.json:56-59]() alongside standard type checking via `tsc`.

### Git Hooks (Husky)
The repository uses Husky (`"prepare": "husky"`) to manage Git hooks, ensuring code quality checks and validation rules are enforced prior to commits and pushes [package.json:64]().

Sources: [package.json:56-64]()

---

## 6. Testing Frameworks: Server (`node:test`) and Client (`Vitest`)

The codebase maintains separate testing pipelines for server-side business logic and client-side UI behaviors:

* **Backend Tests (`node:test`)**: Executed via `tsx` targeting files matching `server/**/*.test.ts` or `server/**/*.test.js`, leveraging Node.js's native test runner capabilities [package.json:54]().
* **Frontend Tests (`Vitest`)**: Executed via `vitest run` to validate React components and module hooks [package.json:55]().

Sources: [package.json:54-55]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [docs/nginx-subpath-template.conf](docs/nginx-subpath-template.conf)
- [server/modules/cli/cli.service.ts](server/modules/cli/cli.service.ts)
- [server/modules/providers/services/provider-token-usage.service.ts](server/modules/providers/services/provider-token-usage.service.ts)
- [server/modules/providers/tests/claude-context-window.test.ts](server/modules/providers/tests/claude-context-window.test.ts)
- [src/modules/chat/modals/CommandResultModal.tsx](src/modules/chat/modals/CommandResultModal.tsx)
- [vite.config.js](vite.config.js)

</details>



## Purpose and Scope

This page documents the environment variables shown in `.env.example`, Vite’s development-server settings and proxies, the provided Nginx subpath deployment template, and the CLI options for starting CloudCLI and checking its configuration. [.env.example:1-44]()[vite.config.js:12-54]()[docs/nginx-subpath-template.conf:1-31]()[server/modules/cli/cli.service.ts:28-68]()

**Sources:** [.env.example:1-44](), [vite.config.js:12-54](), [docs/nginx-subpath-template.conf:1-31](), [server/modules/cli/cli.service.ts:28-68]()

---

## Configuration System Overview

The supplied `.env.example` describes server and frontend ports, a host binding, a Claude CLI path, database-path configuration, and context-window settings. [.env.example:14-44]() Vite independently loads environment values for its current mode and working directory, then uses them to configure its development server and backend proxy targets. [vite.config.js:12-25]()

The CLI exposes `start` as its default command and accepts port and database-path options; its `status` output reports selected runtime configuration and the expected `.env` location. [server/modules/cli/cli.service.ts:28-68]()[server/modules/cli/cli.service.ts:80-125]()

| Component | Responsibility |
|---|---|
| `.env.example` | Example settings for server/frontend ports, host binding, Claude CLI path, database path, and context windows. [.env.example:14-44]() |
| `vite.config.js` | Loads mode-specific environment values and configures the Vite host, port, and HTTP/WebSocket proxies. [vite.config.js:12-54]() |
| `docs/nginx-subpath-template.conf` | Demonstrates publishing the root-hosted CloudCLI server under `/ai/` through Nginx. [docs/nginx-subpath-template.conf:1-31]() |
| `parseCliArguments` | Parses CLI commands and the `--port`/`--database-path` options. [server/modules/cli/cli.service.ts:28-68]() |
| `showStatus` | Prints effective server-port, database-path, Claude CLI path, context-window, and `.env` location information. [server/modules/cli/cli.service.ts:80-125]() |

**Sources:** [.env.example:14-44](), [vite.config.js:12-54](), [docs/nginx-subpath-template.conf:1-31](), [server/modules/cli/cli.service.ts:28-125]()

---

## Environment Variables Reference

### Data Flow and Entity Mapping

The diagram connects documented configuration names to the code entities that read, report, or use them. Vite reads its values with `loadEnv`; the CLI receives an `environment` dependency and uses it for status output and the default database-path selection. [vite.config.js:12-25]()[server/modules/cli/cli.service.ts:13-26]()[server/modules/cli/cli.service.ts:80-108]()

**Diagram: Environment variables mapped to configuration entities**

```mermaid
flowchart LR
    EnvFile[".env or process environment"]
    Example[".env.example"]
    LoadEnv["loadEnv(mode, process.cwd(), '')"]
    ViteConfig["vite.config.js defineConfig"]
    ViteServer["server.host and server.port"]
    Proxy["server.proxy"]
    CliEnv["CliServiceDependencies.environment"]
    Status["showStatus"]
    Parse["parseCliArguments"]
    Start["startServer dependency"]

    EnvFile --> LoadEnv
    Example -.-> EnvFile
    LoadEnv --> ViteConfig
    ViteConfig --> ViteServer
    ViteConfig --> Proxy
    CliEnv --> Status
    Parse --> Start
```

**Sources:** [.env.example:1-44](), [vite.config.js:12-54](), [server/modules/cli/cli.service.ts:13-26](), [server/modules/cli/cli.service.ts:37-68](), [server/modules/cli/cli.service.ts:80-108]()

### Core Environment Variables

| Variable | Example or default shown | Behavior and qualification |
|---|---|---|
| `SERVER_PORT` | `3001` in `.env.example`; Vite falls back to `3001`. | Vite uses it as the backend proxy port. Its proxy selection also accepts legacy `PORT` before falling back to `3001`. [.env.example:18-22]()[vite.config.js:24-25]() |
| `PORT` | Not set in the example. | Legacy backend-port fallback in Vite; the CLI status output also reports `SERVER_PORT || PORT || '3001'`. [vite.config.js:24-25]()[server/modules/cli/cli.service.ts:104-105]() |
| `VITE_PORT` | `5173` in `.env.example`; Vite falls back to `5173`. | Sets the Vite development-server port; Vite parses the configured value as an integer. [.env.example:18-22]()[vite.config.js:37-40]() |
| `HOST` | `0.0.0.0` in `.env.example`; Vite falls back to `0.0.0.0`. | Determines the configured Vite host. Vite passes it through `normalizeLoopbackHost` for the bind host and uses `getConnectableHost` to derive the proxy host. [.env.example:24-26]()[vite.config.js:16-23]() |
| `CLAUDE_CLI_PATH` | Commented example: `claude`; CLI status displays `claude (default)` when unset. | The example documents this as an override for a non-default Claude CLI path. The provided CLI code reports the value but does not show how the server consumes it. [.env.example:28-29]()[server/modules/cli/cli.service.ts:104-108]() |
| `DATABASE_PATH` | Commented example path; no active assignment in `.env.example`. | The example describes it as the authentication database file location. CLI status selects `environment.DATABASE_PATH` or its injected `defaultDatabasePath`; the CLI also accepts `--database-path`. [.env.example:35-39]()[server/modules/cli/cli.service.ts:80-85]()[server/modules/cli/cli.service.ts:46-53]() |
| `CONTEXT_WINDOW` | `160000` in `.env.example`; CLI status reports `160000 (default)` if unset. | A fallback context-window setting. The test documentation states that a Claude session uses the SDK-reported model window once a turn completes, with `CONTEXT_WINDOW` retained as fallback. [.env.example:41-44]()[server/modules/cli/cli.service.ts:104-108]()[server/modules/providers/tests/claude-context-window.test.ts:13-19]() |
| `VITE_CONTEXT_WINDOW` | `160000` in `.env.example`. | Listed as the frontend-prefixed counterpart to `CONTEXT_WINDOW`; the supplied Vite configuration does not explicitly reference it. [.env.example:41-44]()[vite.config.js:12-54]() |

**Sources:** [.env.example:18-44](), [vite.config.js:12-25](), [vite.config.js:37-54](), [server/modules/cli/cli.service.ts:46-53](), [server/modules/cli/cli.service.ts:80-108](), [server/modules/providers/tests/claude-context-window.test.ts:13-19]()

---

## Vite Configuration and Proxy Rules

`defineConfig` receives the current Vite `mode`; the configuration calls `loadEnv(mode, process.cwd(), '')`, so it loads values without restricting them to a prefix. [vite.config.js:12-15]() It defaults `HOST` to `0.0.0.0`, derives separate bind and proxy host values, and selects the backend port from `SERVER_PORT`, then legacy `PORT`, then `3001`. [vite.config.js:16-25]()

### Network Host Utilities

Vite imports `normalizeLoopbackHost` and `getConnectableHost` from `shared/networkHosts.js`. [vite.config.js:1-5]() It applies the former to the configured Vite host and the latter to the original configured host when constructing proxy targets. [vite.config.js:16-25]() The implementations of those utilities are not included in the supplied file contents.

### Proxy Configuration

| Request path | Target | Behavior |
|---|---|---|
| `/api` | `http://${proxyHost}:${serverPort}` | Proxies HTTP API requests to the backend. [vite.config.js:37-42]() |
| `/ws` | `ws://${proxyHost}:${serverPort}` | Enables WebSocket proxying with `ws: true`. [vite.config.js:42-45]() |
| `/shell` | `ws://${proxyHost}:${serverPort}` | Enables WebSocket proxying with `ws: true`. [vite.config.js:46-49]() |
| `/plugin-ws` | `ws://${proxyHost}:${serverPort}` | Enables WebSocket proxying with `ws: true`. [vite.config.js:50-53]() |

**Diagram: Vite development requests and backend proxy targets**

```mermaid
flowchart LR
    Browser["Browser"]
    Vite["vite.config.js server"]
    Api["/api"]
    Ws["/ws"]
    Shell["/shell"]
    PluginWs["/plugin-ws"]
    BackendHttp["http://proxyHost:serverPort"]
    BackendWs["ws://proxyHost:serverPort"]

    Browser --> Vite
    Vite --> Api
    Vite --> Ws
    Vite --> Shell
    Vite --> PluginWs
    Api --> BackendHttp
    Ws --> BackendWs
    Shell --> BackendWs
    PluginWs --> BackendWs
```

**Sources:** [vite.config.js:16-25](), [vite.config.js:37-54]()

### Build Chunking Strategy

The Vite build outputs to `dist`, sets the chunk-size warning limit to `1000`, and defines manual chunks for React, CodeMirror, and xterm dependencies. [vite.config.js:56-77]() The `vendor-react` chunk includes React and routing packages; `vendor-codemirror` groups the editor integration and language/theme packages; `vendor-xterm` groups xterm and its listed addons. [vite.config.js:59-74]()

**Sources:** [vite.config.js:56-77]()

---

## Runtime Environment Integration

The supplied files show two separate configuration paths: Vite loads environment values for its development server and proxy, while the CLI uses an injected `CliEnvironment` object for status reporting and database-path selection. [vite.config.js:12-25]()[server/modules/cli/cli.service.ts:13-26]()[server/modules/cli/cli.service.ts:80-108]() The provided code does not establish a general frontend runtime injection mechanism for arbitrary environment variables.

**Diagram: Environment configuration paths in code**

```mermaid
sequenceDiagram
    participant Mode as "Vite mode"
    participant Load as "loadEnv"
    participant Config as "vite.config.js"
    participant Env as "CliEnvironment"
    participant Status as "showStatus"
    participant Args as "parseCliArguments"
    participant Service as "startServer dependency"

    Mode->>Load: "mode and process.cwd()"
    Load->>Config: "env values"
    Config->>Config: "server.host, server.port, server.proxy"
    Env->>Status: "SERVER_PORT, PORT, DATABASE_PATH, CLAUDE_CLI_PATH, CONTEXT_WINDOW"
    Args->>Args: "--port and --database-path options"
    Args->>Service: "parsed command and options"
```

**Sources:** [vite.config.js:12-54](), [server/modules/cli/cli.service.ts:13-26](), [server/modules/cli/cli.service.ts:37-68](), [server/modules/cli/cli.service.ts:80-108]()

---

## Subpath Hosting with Nginx

The template publishes CloudCLI under `/ai/` while the CloudCLI server continues to receive root-relative paths on its own HTTP server, illustrated with `http://127.0.0.1:3001/`. [docs/nginx-subpath-template.conf:1-15]() Nginx redirects `/ai` to `/ai/`, then strips the `/ai` prefix from requests under `/ai/` before proxying them upstream. [docs/nginx-subpath-template.conf:68-93]()

The template notes that Nginx variables cannot be used in `location` matchers or rewrite regexes. Changing the configured subpath therefore also requires changing the literal `/ai` matchers and rewrite expression. [docs/nginx-subpath-template.conf:17-26]()[docs/nginx-subpath-template.conf:60-90]()

It also proxies root-relative `/api/` requests because the current frontend calls API routes with root-relative URLs. [docs/nginx-subpath-template.conf:152-158]() The supplied template configures the prefixed UI route for WebSocket upgrade headers, long read/send timeouts, and response-body substitutions that adjust browser-visible paths such as assets, service-worker registration, and PWA metadata. [docs/nginx-subpath-template.conf:95-149]()

**Diagram: Nginx subpath request routing**

```mermaid
flowchart LR
    Client["Browser"]
    Nginx["docs/nginx-subpath-template.conf"]
    Redirect["/ai redirects to /ai/"]
    Prefixed["/ai/* location"]
    Rewrite["rewrite strips /ai prefix"]
    Upstream["http://127.0.0.1:3001"]
    Api["/api/* location"]
    RootApi["root-relative API proxy"]

    Client --> Nginx
    Nginx --> Redirect
    Nginx --> Prefixed
    Prefixed --> Rewrite
    Rewrite --> Upstream
    Nginx --> Api
    Api --> RootApi
    RootApi --> Upstream
```

**Sources:** [docs/nginx-subpath-template.conf:1-15](), [docs/nginx-subpath-template.conf:68-93](), [docs/nginx-subpath-template.conf:95-149](), [docs/nginx-subpath-template.conf:152-158]()

---

## CLI Service Options

`parseCliArguments` defaults the command to `start`; it accepts `--port`/`-p` and `--port=<value>`, plus `--database-path` and `--database-path=<value>`. [server/modules/cli/cli.service.ts:28-68]() It also recognizes help and version flags. When the parsed command is `sandbox`, it captures the remaining arguments and stops parsing them as ordinary CLI options. [server/modules/cli/cli.service.ts:44-64]()

`showStatus` chooses the displayed database location from `DATABASE_PATH` or the injected default path, reports whether that path exists, and prints configuration values including the effective server port, Claude CLI path, and context-window fallback. [server/modules/cli/cli.service.ts:80-108]() It reports the expected `.env` path as `<applicationRoot>/.env` and indicates whether that file exists. [server/modules/cli/cli.service.ts:80-85]()[server/modules/cli/cli.service.ts:114-118]()

The help output lists `start`, `sandbox`, `browser-use-mcp`, `status`, `update`, `help`, and `version`, along with the port and database-path options. [server/modules/cli/cli.service.ts:127-148]()

| CLI option or command | Effect |
|---|---|
| `cloudcli start` | Selects the server-start command; `start` is also the default command. [server/modules/cli/cli.service.ts:37-43]()[server/modules/cli/cli.service.ts:137-145]() |
| `cloudcli --port <port>` or `cloudcli -p <port>` | Parses a server-port option. [server/modules/cli/cli.service.ts:44-49]() |
| `cloudcli --database-path <path>` | Parses a custom database-path option. [server/modules/cli/cli.service.ts:50-53]() |
| `cloudcli status` | Displays configuration and data-location information. [server/modules/cli/cli.service.ts:80-125]() |
| `cloudcli help` | Displays the supported commands and options. [server/modules/cli/cli.service.ts:127-148]() |
| `cloudcli sandbox ...` | Passes remaining arguments through as sandbox arguments. [server/modules/cli/cli.service.ts:58-63]() |

**Sources:** [server/modules/cli/cli.service.ts:28-68](), [server/modules/cli/cli.service.ts:80-125](), [server/modules/cli/cli.service.ts:127-148]()

---

# Page: Release Automation

# Release Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/desktop-linux-branch-build.yml](.github/workflows/desktop-linux-branch-build.yml)
- [.github/workflows/desktop-release.yml](.github/workflows/desktop-release.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.release-it.json](.release-it.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [electron/assets/icons/128x128.png](electron/assets/icons/128x128.png)
- [electron/assets/icons/16x16.png](electron/assets/icons/16x16.png)
- [electron/assets/icons/256x256.png](electron/assets/icons/256x256.png)
- [electron/assets/icons/32x32.png](electron/assets/icons/32x32.png)
- [electron/assets/icons/48x48.png](electron/assets/icons/48x48.png)
- [electron/assets/icons/512x512.png](electron/assets/icons/512x512.png)
- [electron/assets/icons/64x64.png](electron/assets/icons/64x64.png)
- [electron/scripts/generate-linux-icons.js](electron/scripts/generate-linux-icons.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page documents the release automation architecture for CloudCLI, covering `release-it` configuration, conventional changelog categorization, GitHub Actions release pipelines (`release.yml` and `desktop-release.yml`), server bundle packaging, and script orchestration defined in `package.json`.

---

## 1. Release-It Configuration and Conventional Changelog

Release versioning and changelog generation are automated via `release-it` configured in `.release-it.json` [.release-it.json:1-42](). The configuration enforces branch safety, clean working directories, automated build hooks, and conventional commit parsing.

### Configuration Structure

The release configuration controls Git tagging, npm publishing, GitHub release creation, and commit message parsing:

| Configuration Block | Key Settings | Purpose |
| :--- | :--- | :--- |
| `git` | `commitMessage: "chore(release): v${version}"`, `requireBranch: "main"`, `requireCleanWorkingDir: true` [.release-it.json:2-7]() | Ensures releases originate from the `main` branch with a clean working tree and standardized commit messages. |
| `npm` | `publish: true`, `skipChecks: true`, `publishArgs: ["--access public", "--loglevel warn"]` [.release-it.json:8-12]() | Automates public npm registry publishing. |
| `github` | `release: true`, `releaseName: "CloudCLI UI v${version}"` [.release-it.json:13-16]() | Creates formal GitHub Releases with structured titles. |
| `hooks` | `before:init: ["npm run build"]` [.release-it.json:17-19]() | Executes production client and server builds prior to initiating the release sequence [.release-it.json:18](). |
| `plugins` | `@release-it/conventional-changelog` [.release-it.json:20-41]() | Parses conventional commits to update `CHANGELOG.md` with customized section headings [.release-it.json:21-40](). |

### Conventional Commit Mappings

The conventional changelog plugin maps commit prefixes to designated sections in `CHANGELOG.md` [.release-it.json:24-40]():

```mermaid
graph TD
    Commit["Git Commits"] --> Parser["release-it / conventional-commits"]
    Parser -->|feat / feature| NewFeatures["New Features"]
    Parser -->|fix| BugFixes["Bug Fixes"]
    Parser -->|perf| Performance["Performance"]
    Parser -->|refactor| Refactoring["Refactoring"]
    Parser -->|docs| Documentation["Documentation"]
    Parser -->|style| Styling["Styling"]
    Parser -->|chore| Maintenance["Maintenance"]
    Parser -->|ci| CICD["CI/CD"]
    Parser -->|test| Tests["Tests"]
    Parser -->|build| Build["Build"]
    
    NewFeatures --> Changelog["CHANGELOG.md"]
    BugFixes --> Changelog
    Performance --> Changelog
    Refactoring --> Changelog
    Documentation --> Changelog
    Styling --> Changelog
    Maintenance --> Changelog
    CICD --> Changelog
    Tests --> Changelog
    Build --> Changelog
```

**Diagram: Commit Categorization to Changelog Sections**

Sources: [.release-it.json:20-41](), [CHANGELOG.md:1-40]()

Sources: [.release-it.json:1-42](), [CHANGELOG.md:1-60]()

---

## 2. GitHub Actions Release Workflow (`release.yml`)

The primary npm release workflow is defined in `.github/workflows/release.yml` [.github/workflows/release.yml:1-79](). It is triggered manually via `workflow_dispatch` [ .github/workflows/release.yml:4-10]() and handles automated publishing using OIDC trusted publishing and token authentication.

### Workflow Execution Sequence

```mermaid
sequenceDiagram
    participant User as "Developer/Maintainer"
    participant GH as "GitHub Actions Workflow<br/>.github/workflows/release.yml"
    participant Node as "Node.js Environment<br/>actions/setup-node"
    participant ReleaseIt as "release-it CLI"
    participant NPM as "npmjs.com Registry"
    
    User->>GH: workflow_dispatch (increment: patch/minor/major)
    GH->>Node: Setup Node.js 22 & npm@^11.5.1
    Node->>GH: npm ci (install dependencies)
    GH->>ReleaseIt: npx release-it --ci --verbose --increment=$RELEASE_INCREMENT
    ReleaseIt->>ReleaseIt: Run pre-init hook (npm run build)
    ReleaseIt->>NPM: Publish package with public access
    ReleaseIt->>GH: Create Git Tag and GitHub Release
```

**Diagram: Release Workflow Execution Flow**

Sources: [.github/workflows/release.yml:1-64]()

### Key Implementation Details

- **Trusted Publishing & Node Version**: The workflow uses Node.js 22 and upgrades the global npm client to `npm@^11.5.1` [.github/workflows/release.yml:34-46]() to support OIDC trusted publishing.
- **Diagnostics Capture**: If the release step fails, the workflow inspects npm debug logs located in `NPM_CONFIG_LOGS_DIR` and extracts error signatures for immediate feedback [.github/workflows/release.yml:65-79]().

Sources: [.github/workflows/release.yml:1-79]()

---

## 3. Desktop and Server Bundle Release Workflow (`desktop-release.yml`)

Multi-platform desktop packaging and local server bundle creation are managed by `.github/workflows/desktop-release.yml` [.github/workflows/desktop-release.yml:1-193]().

### Cross-Platform Desktop Build Matrix

The workflow resolves release metadata tags and dispatches parallel builds for macOS and Windows [ .github/workflows/desktop-release.yml:12-193]():

```mermaid
graph TB
    subgraph "ResolveRelease[.github/workflows/desktop-release.yml]"
        Resolve["Resolve release metadata<br/>tag & server_bundle_tag"]
    end
    
    subgraph "BuildMatrix"
        MacBuild["build-macos<br/>macos-latest"]
        WinBuild["build-windows<br/>windows-latest"]
    end
    
    Resolve --> MacBuild
    Resolve --> WinBuild
    
    MacBuild --> MacArtifacts["Signed DMG Artifacts<br/>desktop-release-macos"]
    MacBuild --> MacServer["Local Server Tarball<br/>server-release-macos"]
    
    WinBuild --> WinArtifacts["Signed/Unsigned NSIS Installers<br/>desktop-release-windows"]
    WinBuild --> WinServer["Local Server Bundle<br/>server-release-windows"]
```

**Diagram: Desktop Release Build Matrix**

Sources: [.github/workflows/desktop-release.yml:12-193]()

- **macOS Pipeline (`build-macos`)**: Typechecks the codebase [ .github/workflows/desktop-release.yml:69-70](), configures the release server bundle tag in `electron/server-bundle-config.json` [.github/workflows/desktop-release.yml:72-75](), verifies Apple signing secrets (`CSC_LINK`, `APPLE_ID`, etc.) [ .github/workflows/desktop-release.yml:77-89](), builds signed/notarized artifacts via `npm run desktop:dist:mac` [ .github/workflows/desktop-release.yml:91-99](), and generates local server tarballs [ .github/workflows/desktop-release.yml:101-103]().
- **Windows Pipeline (`build-windows`)**: Validates Windows certificate secrets [ .github/workflows/desktop-release.yml:162-174](), builds signed or unsigned NSIS artifacts (`npm run desktop:dist:win`) [ .github/workflows/desktop-release.yml:175-189](), and bundles the local server [ .github/workflows/desktop-release.yml:190-192]().

Sources: [.github/workflows/desktop-release.yml:1-193]()

---

## 4. Build and Release Script Orchestration

Package scripts defined in `package.json` coordinate compilation, bundling, and distribution channels [package.json:30-66]().

### Script Reference Table

| Script Name | Command | Role in Release Automation |
| :--- | :--- | :--- |
| `build` | `npm run build:client && npm run build:server` [package.json:47]() | Executes Vite client build and TypeScript server compilation. |
| `build:server` | `tsc -p server/tsconfig.json && tsc-alias -p server/tsconfig.json` [package.json:50]() | Compiles server TypeScript files and resolves path aliases. |
| `postbuild:server` | `node scripts/promote-dist-server.mjs` [package.json:51]() | Promotes compiled server output to `dist-server/`. |
| `server:bundle` | `npm run build && node scripts/release/build-server-bundle.js` [package.json:44]() | Packages the compiled server and dependencies into a local server release tarball. |
| `desktop:stage` | `node scripts/release/prepare-desktop-app.js` [package.json:39]() | Stages files into `.desktop-build/desktop-app` for Electron packaging. |
| `desktop:dist:mac` | `npm run build && npm run desktop:stage && electron-builder ...` [package.json:41]() | Builds macOS DMG distribution targets. |
| `desktop:dist:win` | `npm run build && npm run desktop:stage && electron-builder ...` [package.json:42]() | Builds Windows NSIS installer targets. |
| `release` | `./release.sh` [package.json:61]() | Executes interactive or automated `release-it` release cycles. |

Sources: [package.json:30-66]()

Sources: [package.json:1-290](), [.release-it.json:1-42]()

---

# Page: Desktop Application (Electron)

# Desktop Application (Electron)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/desktopWindow.js](electron/desktopWindow.js)
- [electron/launcher/launcher.js](electron/launcher/launcher.js)
- [electron/main.js](electron/main.js)
- [electron/preload.cjs](electron/preload.cjs)
- [electron/scripts/generate-macos-icon.js](electron/scripts/generate-macos-icon.js)
- [electron/scripts/logo-svg.js](electron/scripts/logo-svg.js)
- [electron/viewHost.js](electron/viewHost.js)
- [scripts/release/prepare-desktop-app.js](scripts/release/prepare-desktop-app.js)
- [src/modules/code-editor/CodeEditorHeader.tsx](src/modules/code-editor/CodeEditorHeader.tsx)
- [src/modules/code-editor/EditorSidebar.tsx](src/modules/code-editor/EditorSidebar.tsx)
- [src/modules/code-editor/hooks/useEditorKeyboardShortcuts.ts](src/modules/code-editor/hooks/useEditorKeyboardShortcuts.ts)
- [src/modules/code-editor/tests/editorLayoutSwitch.test.tsx](src/modules/code-editor/tests/editorLayoutSwitch.test.tsx)
- [src/modules/code-editor/tests/unsavedChangesGuard.test.tsx](src/modules/code-editor/tests/unsavedChangesGuard.test.tsx)
- [src/modules/i18n/locales/de/codeEditor.json](src/modules/i18n/locales/de/codeEditor.json)

</details>



## Purpose and Scope
This page documents the desktop application architecture of CloudCLI, implemented via Electron under the `electron/` directory and build scripts under `scripts/release/`. It covers the main process entry point (`electron/main.js`), window and view management (`electron/desktopWindow.js`, `electron/viewHost.js`), tab orchestration (`TabsController`), local server and cloud mode installers, desktop notifications, native icon generation pipelines (`electron/scripts/`), packaging targets (`prepare-desktop-app.js`), and the custom `cloudcli://` deep-linking protocol.

Sources: [electron/main.js:1-944](), [electron/desktopWindow.js:1-772](), [electron/viewHost.js:1-354](), [scripts/release/prepare-desktop-app.js:1-160]()

---

## 1. Electron Main Process and Lifecycle (`electron/main.js`)

The Electron main process coordinates application startup, single-instance enforcement, lifecycle hooks, deep-link protocol registration, and IPC event handlers. It instantiates primary controllers including `TabsController`, `LocalServerController`, `CloudController`, and `DesktopNotificationsController`.

```mermaid
graph TD
    subgraph "MainProcess"
      A["app.whenReady"] --> B["TabsController"]
      A --> C["LocalServerController"]
      A --> D["CloudController"]
      A --> E["DesktopNotificationsController"]
      A --> F["DesktopWindowManager"]
    end
    subgraph "Controllers"
      B -->|"manages tabs"| F
      C -->|"local web server"| F
      D -->|"cloud environments"| F
    end
    F -->|"renders ViewHost"| G["BrowserView Tabs"]

    classDef default font-family:sans-serif;
```
*Figure 1: Main process initialization flow linking core controllers to the `DesktopWindowManager`.*

Sources: [electron/main.js:1-40]()

---

## 2. Window Management and UI Shell (`electron/desktopWindow.js`)

The `DesktopWindowManager` class manages the application's primary `BrowserWindow`, floating settings modal sheets, tray icons, menus, and bounds synchronization. It delegates actual content rendering within tabs to `ViewHost`.

```mermaid
graph TD
    subgraph "DesktopWindowManager"
      A["constructor"] --> B["ViewHost"]
      C["ensureSettingsWindow"] --> D["BrowserWindow Settings Sheet"]
      E["showTarget"] --> F["mainWindow.setTitle & tabs.upsertTarget"]
      G["emitDesktopState"] --> H["IPC cloudcli-desktop:state-updated"]
    end

    classDef default font-family:sans-serif;
```
*Figure 2: Structure and responsibilities of `DesktopWindowManager`.*

Sources: [electron/desktopWindow.js:30-70](), [electron/desktopWindow.js:140-180]()

---

## 3. Tab and BrowserView Management (`electron/viewHost.js`)

The `ViewHost` class manages multiplexed `BrowserView` instances corresponding to tabs in the desktop shell. It handles attachment, detachment, loading timeouts (`loadUrlWithTimeout`), security boundaries for child `webContents`, and fallback placeholder HTML generation (`buildPlaceholderHtml`).

```mermaid
graph TD
    subgraph "ViewHost"
      A["ViewHost.constructor"] --> B["tabViews Map"]
      B --> C["BrowserView instances"]
      D["configureChildWebContents"] --> E["setWindowOpenHandler"]
      D --> F["will-prevent-unload Dialog"]
      G["readLocalStorageValueForOrigin"] --> H["executeJavaScript"]
    end

    classDef default font-family:sans-serif;
```
*Figure 3: Tab and BrowserView management architecture.*

Sources: [electron/viewHost.js:71-110](), [electron/viewHost.js:178-190]()

---

## 4. Local Server and Cloud Mode Integration

The desktop app operates in dual modes: running a local Express server embedded or spawned via `LocalServerController`, or connecting to remote cloud environments managed via `CloudController`. State changes are broadcasted via `syncDesktopState()`.

```mermaid
graph TD
    subgraph "Main Orchestration"
      A["syncDesktopState"] --> B["DesktopWindowManager.buildAppMenu"]
      A --> C["DesktopWindowManager.emitDesktopState"]
      D["LocalServerController"] --> E["Local Server Running / Startup Logs"]
      F["CloudController"] --> G["Remote Environments & Auth State"]
    end

    classDef default font-family:sans-serif;
```
*Figure 4: State synchronization loop between local/cloud controllers and the desktop UI.*

Sources: [electron/main.js:160-171]()

---

## 5. Desktop Notifications and Protocol Handling (`cloudcli://`)

Desktop notifications are handled via `DesktopNotificationsController` which tracks connected windows and targets. Custom protocol deep-linking (`cloudcli://auth/callback`) is intercepted in `openExternalUrl` and routed to `handleDeepLink` to finalize authentication flows.

Sources: [electron/main.js:135-142](), [electron/main.js:131]()

---

## 6. Packaging, Build Scripts and Asset Generation

The desktop packaging pipeline relies on staging scripts like `scripts/release/prepare-desktop-app.js`, which copies application code, runtime dependencies (`ws`), optional dependencies, and prepares package configurations for `electron-builder`. Asset generation scripts (`electron/scripts/generate-macos-icon.js` and `electron/scripts/logo-svg.js`) use `sharp` to render vector artwork into `.icns` and multi-resolution PNG sets.

```mermaid
graph TD
    subgraph "Packaging Pipeline"
      A["prepare-desktop-app.js"] --> B[".desktop-build/desktop-app Stage"]
      B --> C["Copy electron/, dist/, public/"]
      B --> D["Copy node_modules (ws, nut-tree, etc.)"]
      B --> E["Build Desktop package.json"]
      E --> F["electron-builder (macOS, Windows NSIS, Linux deb)"]
    end
    subgraph "Asset Generation"
      G["logo-svg.js"] --> H["sharp renderPng"]
      H --> I["generate-macos-icon.js (icns / png)"]
    end

    classDef default font-family:sans-serif;
```
*Figure 5: Build staging and asset generation flow for desktop releases.*

Sources: [scripts/release/prepare-desktop-app.js:1-115](), [scripts/release/prepare-desktop-app.js:117-155](), [electron/scripts/generate-macos-icon.js:1-40](), [electron/scripts/logo-svg.js:1-25]()

---

# Page: Docker and Sandbox Deployment

# Docker and Sandbox Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [README.md](README.md)
- [docker/README.md](docker/README.md)
- [docker/claude-code/Dockerfile](docker/claude-code/Dockerfile)
- [docker/codex/Dockerfile](docker/codex/Dockerfile)
- [docker/shared/start-cloudcli.sh](docker/shared/start-cloudcli.sh)
- [docs/README.de.md](docs/README.de.md)
- [docs/README.id.md](docs/README.id.md)
- [docs/README.ja.md](docs/README.ja.md)
- [docs/README.ko.md](docs/README.ko.md)
- [docs/README.ru.md](docs/README.ru.md)
- [docs/README.tr.md](docs/README.tr.md)
- [docs/README.zh-CN.md](docs/README.zh-CN.md)
- [docs/README.zh-TW.md](docs/README.zh-TW.md)

</details>



## Purpose and scope

This page describes the repository’s Docker sandbox images for Claude Code and Codex, how their Dockerfiles incorporate shared installation and startup scripts, how the Docker GitHub Actions workflow builds and publishes images, and how the `sbx` sandbox mode is presented to users. It also documents the legacy-package redirect at the level supported by the available package documentation. [README.md:98-106](), [docker/claude-code/Dockerfile:1-20](), [docker/codex/Dockerfile:1-20](), [.github/workflows/docker.yml:1-55](), [redirect-package/README.md:1-10]()

Sources: [README.md:98-106](), [docker/claude-code/Dockerfile:1-20](), [docker/codex/Dockerfile:1-20](), [.github/workflows/docker.yml:1-55](), [redirect-package/README.md:1-10]()

## Sandbox Architecture

The repository defines separate Docker images for Claude Code and Codex. Each image starts from the corresponding Docker sandbox template, incorporates shared CloudCLI installation and startup scripts, and installs the `@cloudcli-ai/cloudcli` npm package globally for the `agent` user. [docker/claude-code/Dockerfile:1-20](), [docker/codex/Dockerfile:1-20]()

The project describes Docker sandboxes as experimental and requiring the `sbx` CLI. The documented user-facing sandbox command is `npx @cloudcli-ai/cloudcli@latest sandbox ~/my-project`; Claude Code is the default agent, and Codex is also supported. [README.md:98-106]()

### Component Interaction

| Layer | Component | Role |
|---|---|---|
| User entry point | `npx @cloudcli-ai/cloudcli@latest sandbox` | Starts the documented sandbox workflow for a project directory. [README.md:98-106]() |
| Sandbox runtime | Docker sandbox template | Provides the base image selected by each agent-specific Dockerfile. [docker/claude-code/Dockerfile:1](), [docker/codex/Dockerfile:1]() |
| CloudCLI package | `@cloudcli-ai/cloudcli` | Installed globally in each image as the `agent` user. [docker/claude-code/Dockerfile:7-17](), [docker/codex/Dockerfile:7-17]() |
| Shared scripts | `shared/install-cloudcli.sh`, `shared/start-cloudcli.sh` | The Dockerfiles copy and use the install script during image construction, and install the startup script into the agent’s home directory. [docker/claude-code/Dockerfile:3-5](), [docker/claude-code/Dockerfile:19-20]() |
| CI image publishing | `.github/workflows/docker.yml` | Builds the `claude-code` and `codex` templates and pushes their images to Docker Hub. [.github/workflows/docker.yml:11-17](), [.github/workflows/docker.yml:31-55]() |

Sources: [README.md:98-106](), [docker/claude-code/Dockerfile:1-20](), [docker/codex/Dockerfile:1-20](), [.github/workflows/docker.yml:11-55]()

### Data Flow: Sandbox Initialization

The Dockerfiles express a build-time setup and a shell-startup hook. At build time, the image copies and executes the shared install script as `root`, then switches to `agent` to install CloudCLI and copy the shared start script. The Dockerfile appends a source command for that start script to the agent’s `.bashrc`. The available Dockerfile contents establish this hook, but do not specify the startup script’s internal process-management behavior. [docker/claude-code/Dockerfile:3-20](), [docker/codex/Dockerfile:3-20]()

**Docker Image Build and Shell Startup**

```mermaid
sequenceDiagram
    participant "Dockerfile" as Dockerfile
    participant "install-cloudcli.sh" as InstallScript
    participant "npm" as Npm
    participant "start-cloudcli.sh" as StartScript
    participant ".bashrc" as Bashrc
    participant "agent shell" as AgentShell

    "Dockerfile"->>"InstallScript": "Copy and execute as root"
    "Dockerfile"->>"Npm": "Install @cloudcli-ai/cloudcli globally as agent"
    "Dockerfile"->>"StartScript": "Copy to /home/agent/.cloudcli-start.sh"
    "Dockerfile"->>"Bashrc": "Append source of .cloudcli-start.sh"
    "AgentShell"->>"Bashrc": "Load shell startup configuration"
    "Bashrc"->>"StartScript": "Source shared startup script"
```

Sources: [docker/claude-code/Dockerfile:3-20](), [docker/codex/Dockerfile:3-20]()

## Dockerfile Structure

The agent-specific Dockerfiles share the same installation pattern, differing in the upstream sandbox template selected. `docker/claude-code/Dockerfile` uses `docker/sandbox-templates:claude-code`; `docker/codex/Dockerfile` uses `docker/sandbox-templates:codex`. [docker/claude-code/Dockerfile:1](), [docker/codex/Dockerfile:1]()

### Shared Installation Script

Both Dockerfiles copy `shared/install-cloudcli.sh` to `/tmp/install-cloudcli.sh`, make it executable, and run it while the current user is `root`. The script’s internal package and system-dependency operations are not shown in the provided file contents, so this page does not enumerate them. [docker/claude-code/Dockerfile:3-5](), [docker/codex/Dockerfile:3-5]()

### Template Implementation

Each Dockerfile follows this sequence:

1. **Select the base template.** The Claude image inherits from `docker/sandbox-templates:claude-code`; the Codex image inherits from `docker/sandbox-templates:codex`. [docker/claude-code/Dockerfile:1](), [docker/codex/Dockerfile:1]()
2. **Run shared setup as root.** The Dockerfile copies the shared installer, makes it executable, and invokes it. [docker/claude-code/Dockerfile:3-5](), [docker/codex/Dockerfile:3-5]()
3. **Install the CloudCLI package as `agent`.** Both images run `npm install -g @cloudcli-ai/cloudcli` with an npm cache mount, retry and timeout settings, and audit/funding checks disabled; the build then runs `cloudcli --version`. [docker/claude-code/Dockerfile:7-17](), [docker/codex/Dockerfile:7-17]()
4. **Register the shell startup script.** Each Dockerfile copies `shared/start-cloudcli.sh` to `/home/agent/.cloudcli-start.sh`, assigns ownership to `agent:agent`, and appends a command to source it from `/home/agent/.bashrc`. [docker/claude-code/Dockerfile:19-20](), [docker/codex/Dockerfile:19-20]()

Sources: [docker/claude-code/Dockerfile:1-20](), [docker/codex/Dockerfile:1-20]()

### Agent Image Mapping

This mapping connects the user-facing supported agents to the Dockerfile and template entities used to build their images. The repository’s README names Claude Code and Codex as the sandbox-supported agents; the Dockerfiles select matching template names. [README.md:98-106](), [docker/claude-code/Dockerfile:1](), [docker/codex/Dockerfile:1]()

**Agent Names to Dockerfile and Template Entities**

```mermaid
graph LR
    "Claude Code" --> "docker/claude-code/Dockerfile"
    "docker/claude-code/Dockerfile" --> "docker/sandbox-templates:claude-code"
    "Codex" --> "docker/codex/Dockerfile"
    "docker/codex/Dockerfile" --> "docker/sandbox-templates:codex"
    "docker/claude-code/Dockerfile" --> "shared/install-cloudcli.sh"
    "docker/codex/Dockerfile" --> "shared/install-cloudcli.sh"
    "docker/claude-code/Dockerfile" --> "shared/start-cloudcli.sh"
    "docker/codex/Dockerfile" --> "shared/start-cloudcli.sh"
```

Sources: [README.md:98-106](), [docker/claude-code/Dockerfile:1-20](), [docker/codex/Dockerfile:1-20]()

## Runtime Management

### Auto-Start Mechanism

The Dockerfiles arrange for the agent user’s shell to source `/home/agent/.cloudcli-start.sh` by appending a source command to `.bashrc`. This connects shell initialization to the shared `start-cloudcli.sh` script. The available file contents do not show the script’s implementation, so details such as process detection, backgrounding, logging, server binding, or port selection cannot be established here. [docker/claude-code/Dockerfile:19-20](), [docker/codex/Dockerfile:19-20]()

Sources: [docker/claude-code/Dockerfile:19-20](), [docker/codex/Dockerfile:19-20]()

### Environment Variables

The supplied Dockerfiles and README excerpt do not document sandbox environment-variable defaults or configuration names. In particular, this page does not assert defaults for server ports, bind addresses, database paths, or CLI executable paths. Consult the Docker documentation and startup script for those implementation details. [README.md:98-106](), [docker/claude-code/Dockerfile:1-20](), [docker/codex/Dockerfile:1-20]()

Sources: [README.md:98-106](), [docker/claude-code/Dockerfile:1-20](), [docker/codex/Dockerfile:1-20]()

## Package Compatibility (Redirect System)

The repository includes a `redirect-package/README.md` for compatibility with the legacy package name. The available package README excerpt describes the redirect package as part of the transition from `@siteboon/claude-code-ui` to `@cloudcli-ai/cloudcli`; the main image Dockerfiles install the new package name. [redirect-package/README.md:3-10](), [docker/claude-code/Dockerfile:7-17](), [docker/codex/Dockerfile:7-17]()

### Redirect Logic

The legacy-package documentation describes a redirect package for users of the former package name, while the Dockerfiles install `@cloudcli-ai/cloudcli` directly. The provided content does not include the redirect package’s manifest, executable implementation, or the main CLI’s sandbox command implementation; therefore, this page does not specify its exact forwarding behavior or claim that a particular CLI function handles sandbox management. [redirect-package/README.md:3-10](), [docker/claude-code/Dockerfile:7-17](), [docker/codex/Dockerfile:7-17]()

**Legacy Package to Current Package**

```mermaid
graph LR
    "Legacy package @siteboon/claude-code-ui" --> "redirect-package/README.md"
    "redirect-package/README.md" --> "Current package @cloudcli-ai/cloudcli"
    "docker/claude-code/Dockerfile" --> "Current package @cloudcli-ai/cloudcli"
    "docker/codex/Dockerfile" --> "Current package @cloudcli-ai/cloudcli"
```

Sources: [redirect-package/README.md:1-10](), [docker/claude-code/Dockerfile:7-17](), [docker/codex/Dockerfile:7-17]()

## Sandbox Management

The documented sandbox entry point is `npx @cloudcli-ai/cloudcli@latest sandbox ~/my-project`. The README describes this as an experimental Docker sandbox workflow requiring the `sbx` CLI. Claude Code is started by default, and Codex is also supported. [README.md:98-106]()

The available CLI implementation is not included in the provided file contents, so this page does not document CLI subcommands, sandbox naming, status reporting, or log retrieval behavior. [README.md:98-106]()

Sources: [README.md:98-106]()

### Docker GitHub Actions Workflow

The `.github/workflows/docker.yml` workflow is manually triggered with `workflow_dispatch`; its optional `extra_tag` input adds a second tag alongside the template tag. A matrix runs the build for `claude-code` and `codex`. [.github/workflows/docker.yml:3-17]()

For each matrix entry, the workflow checks out the repository, configures QEMU for ARM64 and Docker Buildx, logs in to Docker Hub using repository secrets, and computes image tags under `docker.io/cloudcliai/sandbox`. The build uses `./docker` as its context and the matrix-selected Dockerfile, targets `linux/amd64` and `linux/arm64`, pushes the result, and uses a per-template GitHub Actions cache scope. [.github/workflows/docker.yml:19-55]()

| Workflow setting | Behavior |
|---|---|
| Trigger | Manual `workflow_dispatch`; optional `extra_tag`. [.github/workflows/docker.yml:3-9]() |
| Matrix | One build each for `claude-code` and `codex`. [.github/workflows/docker.yml:11-17]() |
| Image tag | `docker.io/cloudcliai/sandbox:<template>`, optionally accompanied by `docker.io/cloudcliai/sandbox:<template>-<extra_tag>`. [.github/workflows/docker.yml:37-45]() |
| Build context and Dockerfile | Context `./docker`; Dockerfile `./docker/${{ matrix.template }}/Dockerfile`. [.github/workflows/docker.yml:46-51]() |
| Platforms | `linux/amd64` and `linux/arm64`. [.github/workflows/docker.yml:49-52]() |
| Push and caching | Push enabled; cache scopes are separated by template. [.github/workflows/docker.yml:51-55]() |

**Workflow Entity Mapping**

```mermaid
flowchart LR
    "workflow_dispatch" --> "build"
    "build" --> "matrix.template"
    "matrix.template" --> "docker/claude-code/Dockerfile"
    "matrix.template" --> "docker/codex/Dockerfile"
    "docker/claude-code/Dockerfile" --> "docker.io/cloudcliai/sandbox:claude-code"
    "docker/codex/Dockerfile" --> "docker.io/cloudcliai/sandbox:codex"
    "build" --> "linux/amd64"
    "build" --> "linux/arm64"
    "build" --> "docker/build-push-action@v7"
```

Sources: [.github/workflows/docker.yml:3-17](), [.github/workflows/docker.yml:37-55](), [docker/claude-code/Dockerfile:1](), [docker/codex/Dockerfile:1]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/01-websocket-transport.md](docs/architecture/01-websocket-transport.md)
- [server/modules/providers/list/claude/claude-session-synchronizer.provider.ts](server/modules/providers/list/claude/claude-session-synchronizer.provider.ts)
- [server/modules/providers/list/claude/claude-sessions.provider.ts](server/modules/providers/list/claude/claude-sessions.provider.ts)
- [server/modules/providers/list/cursor/cursor-runtime.provider.js](server/modules/providers/list/cursor/cursor-runtime.provider.js)
- [server/modules/providers/services/session-conversations-search.service.ts](server/modules/providers/services/session-conversations-search.service.ts)
- [server/modules/providers/tests/claude-api-request-log.test.ts](server/modules/providers/tests/claude-api-request-log.test.ts)
- [server/modules/providers/tests/claude-pasted-content.test.ts](server/modules/providers/tests/claude-pasted-content.test.ts)
- [server/modules/providers/tests/claude-runtime-hold.test.ts](server/modules/providers/tests/claude-runtime-hold.test.ts)
- [server/modules/providers/tests/claude-sessions.test.ts](server/modules/providers/tests/claude-sessions.test.ts)
- [server/modules/providers/tests/provider-runtime-side-question.test.ts](server/modules/providers/tests/provider-runtime-side-question.test.ts)
- [server/modules/websocket/services/chat-websocket.service.ts](server/modules/websocket/services/chat-websocket.service.ts)
- [server/modules/websocket/services/shell-websocket.service.ts](server/modules/websocket/services/shell-websocket.service.ts)
- [server/modules/websocket/tests/chat-stop-task.test.ts](server/modules/websocket/tests/chat-stop-task.test.ts)
- [server/shared/interfaces.ts](server/shared/interfaces.ts)
- [server/shared/tests/strip-ansi-sequences.test.ts](server/shared/tests/strip-ansi-sequences.test.ts)
- [server/shared/types.ts](server/shared/types.ts)
- [src/modules/chat/hooks/useChatRealtimeHandlers.ts](src/modules/chat/hooks/useChatRealtimeHandlers.ts)
- [src/modules/chat/tests/backgroundTasksStrip.test.tsx](src/modules/chat/tests/backgroundTasksStrip.test.tsx)
- [src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx](src/modules/chat/tests/backgroundWorkAfterComplete.test.tsx)
- [src/modules/chat/transcript/BackgroundTasksStrip.tsx](src/modules/chat/transcript/BackgroundTasksStrip.tsx)
- [src/modules/i18n/locales/de/chat.json](src/modules/i18n/locales/de/chat.json)
- [src/modules/i18n/locales/en/chat.json](src/modules/i18n/locales/en/chat.json)
- [src/modules/i18n/locales/es/chat.json](src/modules/i18n/locales/es/chat.json)
- [src/modules/i18n/locales/fr/chat.json](src/modules/i18n/locales/fr/chat.json)
- [src/modules/i18n/locales/it/chat.json](src/modules/i18n/locales/it/chat.json)
- [src/modules/i18n/locales/ja/chat.json](src/modules/i18n/locales/ja/chat.json)
- [src/modules/i18n/locales/ko/chat.json](src/modules/i18n/locales/ko/chat.json)
- [src/modules/i18n/locales/ru/chat.json](src/modules/i18n/locales/ru/chat.json)
- [src/modules/i18n/locales/tr/chat.json](src/modules/i18n/locales/tr/chat.json)
- [src/modules/i18n/locales/zh-CN/chat.json](src/modules/i18n/locales/zh-CN/chat.json)
- [src/modules/i18n/locales/zh-TW/chat.json](src/modules/i18n/locales/zh-TW/chat.json)
- [src/modules/project-workspace/hooks/useProjectsState.ts](src/modules/project-workspace/hooks/useProjectsState.ts)
- [src/shared/types.ts](src/shared/types.ts)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout CloudCLI (formerly Claude Code UI). It serves as a comprehensive technical reference for onboarding engineers to understand how system concepts map to underlying files, classes, services, and protocol frames.

## Core Architectural Concepts & Identifiers

### App Session ID vs Provider-Native Session ID
- **App Session ID**: The primary canonical identifier assigned by CloudCLI's SQLite database (`sessionsDb`) for a conversation session. Used across frontend routers, websocket communication frames (`chat.send`, `chat.subscribe`), and UI state stores.
- **Provider-Native Session ID**: The identifier generated or expected by the underlying coding-agent CLI/SDK (e.g., Claude's session UUID or JSONL filename, Codex/Cursor/OpenCode session references). 
- **Code Pointer**: Managed in database repositories and session resolution services.
Sources: `server/shared/types.ts:1-1802()`, `src/shared/types.ts:1-2006()`

### Run Registry (`chatRunRegistry`)
- **Definition**: The backend service tracking active run executions per session, managing run admission, event sequencing, buffering, completion scoping, and ensuring background work outlives individual turn executions.
- **Code Pointer**: `server/modules/websocket/services/chat-websocket.service.ts:1-976()`
Sources: `server/modules/websocket/services/chat-websocket.service.ts:1-976()`

### Synchronizer
- **Definition**: Background watcher/synchronizer modules that parse provider filesystem stores (e.g., Claude JSONL files, session metadata sidecars) and sync them into CloudCLI's SQLite database (`sessionsDb`).
- **Code Pointer**: `server/modules/providers/list/claude/claude-session-synchronizer.provider.ts`
Sources: `server/modules/providers/tests/claude-sessions.test.ts:1-2289()`

### Provider Facet
- **Definition**: The modular subsystem architecture under `server/modules/providers/` dividing provider capabilities into discrete concerns: runtime, sessions, models, auth, skills, mcp, side-question, and synchronizer.
- **Code Pointer**: `server/modules/providers/`
Sources: `server/shared/types.ts:1-1802()`

Sources: `server/shared/types.ts:1-1802()`, `server/modules/websocket/services/chat-websocket.service.ts:1-976()`, `server/modules/providers/tests/claude-sessions.test.ts:1-2289()`

---

## Chat and Interaction Mechanisms

### Steering
- **Definition**: The capability to inject a user message into an actively running turn so the provider reads it during its next tool call or reasoning step without waiting for the entire turn to conclude.
- **Code Pointer**: `server/modules/websocket/services/chat-websocket.service.ts:1-976()`, `src/modules/i18n/locales/en/chat.json:1-178()`
Sources: `server/modules/websocket/services/chat-websocket.service.ts:1-976()`, `src/modules/i18n/locales/en/chat.json:1-178()`

### Side Question
- **Definition**: A lightweight forked sub-conversation or sidechain query launched within a session to answer ancillary questions without disrupting the main prompt/response transcript flow.
- **Code Pointer**: `server/modules/websocket/services/chat-websocket.service.ts:1-976()`
Sources: `server/modules/websocket/services/chat-websocket.service.ts:1-976()`

### Background Work & Background Task Summary
- **Definition**: Spawned agents (`local_agent`), workflows (`local_workflow`), or shell commands (`local_bash`) that continue executing in a session after the primary response turn has settled. Tracked via `BackgroundTaskSummary`.
- **Code Pointer**: `src/shared/types.ts:170-189()`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:1-497()`
Sources: `src/shared/types.ts:170-189()`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:1-497()`

### Queued vs Scheduled Message
- **Queued Message**: A message held in the client composer's local queue to be sent automatically immediately after the current turn completes.
- **Scheduled Message**: A persisted message (`ScheduledMessage`) with an ISO timestamp (`scheduledFor`) managed by the scheduled-messages module, allowing messages to fire at a future time.
- **Code Pointer**: `src/shared/types.ts:74-86()`, `src/modules/i18n/locales/en/chat.json:1-178()`
Sources: `src/shared/types.ts:74-86()`, `src/modules/i18n/locales/en/chat.json:1-178()`

### Compaction
- **Definition**: Transcript summarization or compression rows (`CompactionInfo`) used when conversation history exceeds token budget thresholds, condensing older turns while preserving context.
- **Code Pointer**: `server/modules/providers/list/claude/claude-sessions.provider.ts:1-1880()`
Sources: `server/modules/providers/list/claude/claude-sessions.provider.ts:1-1880()`

### Transcript Anchor & History Truncation
- **Definition**: Reference identifiers (`anchorId`) used in `history_truncated` events to replace or supersede previously sent message subtrees during session handoffs or edits.
- **Code Pointer**: `src/modules/chat/hooks/useChatRealtimeHandlers.ts:1-497()`
Sources: `src/modules/chat/hooks/useChatRealtimeHandlers.ts:1-497()`

Sources: `server/modules/websocket/services/chat-websocket.service.ts:1-976()`, `src/modules/i18n/locales/en/chat.json:1-178()`, `src/shared/types.ts:74-189()`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:1-497()`, `server/modules/providers/list/claude/claude-sessions.provider.ts:1-1880()`

---

## Agents, Workflows, and Extensibility

### Subagent Transcript
- **Definition**: Detailed sidechain execution logs and metadata sidecars (`.meta.json`) generated by autonomous subagents spawned during Claude SDK runs, parsed and flattened into the unified message timeline.
- **Code Pointer**: `server/modules/providers/list/claude/claude-sessions.provider.ts:107-197()`, `server/modules/providers/tests/claude-sessions.test.ts:75-184()`
Sources: `server/modules/providers/list/claude/claude-sessions.provider.ts:107-197()`, `server/modules/providers/tests/claude-sessions.test.ts:75-184()`

### Task Notification
- **Definition**: XML-tagged status blocks (`<task-notification>`, `<task-id>`, `<status>completed</status>`) embedded in provider message streams to report asynchronous subagent completion and summaries.
- **Code Pointer**: `server/modules/providers/tests/claude-sessions.test.ts:131-140()`
Sources: `server/modules/providers/tests/claude-sessions.test.ts:131-140()`

### MCP Elicitation
- **Definition**: Model Context Protocol interactive prompting flow where MCP servers request structured input, credentials, or parameters from the user via specialized UI panels.
- **Code Pointer**: `src/modules/i18n/locales/en/chat.json:97-119()`
Sources: `src/modules/i18n/locales/en/chat.json:97-119()`

### Permission Modes
- **Definition**: Security policies regulating agent autonomy (e.g., `default`, `auto`, `acceptEdits`, `bypassPermissions`, `plan`), determining whether tool calls require manual user approval or run autonomously.
- **Code Pointer**: `src/modules/i18n/locales/en/chat.json:139-156()`
Sources: `src/modules/i18n/locales/en/chat.json:139-156()`

### Skills
- **Definition**: Reusable agent capabilities and custom slash commands registered via `.agents` standards and provider configuration formats, available in composer autocomplete and backend execution.
- **Code Pointer**: `src/modules/i18n/locales/en/chat.json:166-175()`
Sources: `src/modules/i18n/locales/en/chat.json:166-175()`

### TaskMaster
- **Definition**: Advanced project management subsystem integrating AI task planning, PRD parsing, and workflow automation.
- **Code Pointer**: `src/shared/types.ts:119-124()`
Sources: `src/shared/types.ts:119-124()`

Sources: `server/modules/providers/list/claude/claude-sessions.provider.ts:107-197()`, `server/modules/providers/tests/claude-sessions.test.ts:75-184()`, `src/modules/i18n/locales/en/chat.json:97-175()`, `src/shared/types.ts:119-124()`

---

## Workspace, State, and Infrastructure

### Worktree Descriptor
- **Definition**: Configuration and path representation for parallel Git worktrees enabling simultaneous checkouts and independent branch operations.
- **Code Pointer**: `src/shared/types.ts:1-2006()`
Sources: `src/shared/types.ts:1-2006()`

### Draft Scope
- **Definition**: Persistent state representing unsubmitted draft text, attachments, and composer metadata stored per session or project.
- **Code Pointer**: `src/shared/types.ts:1-2006()`
Sources: `src/shared/types.ts:1-2006()`

### `session_upserted`
- **Definition**: Realtime server event emitted whenever a session is created, updated, or modified, driving sidebar synchronization and project state updates via `useProjectsState`.
- **Code Pointer**: `src/modules/project-workspace/hooks/useProjectsState.ts`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:65-68()`
Sources: `src/modules/project-workspace/hooks/useProjectsState.ts`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:65-68()`

### PTY Session Key & Reattachment Grace Period
- **Definition**: Unique session identifiers (`PTY session key`) used by the `node-pty` shell websocket service to manage pseudo-terminal instances and allow seamless client reattachment during the grace period.
- **Code Pointer**: `server/modules/websocket/services/shell-websocket.service.ts`
Sources: `server/modules/websocket/services/shell-websocket.service.ts`

### sbx Sandbox
- **Definition**: Containerized execution environment (Docker sandbox mode) securing CLI agent tool runs and shell commands.
- **Code Pointer**: `src/shared/types.ts:1-2006()`
Sources: `src/shared/types.ts:1-2006()`

Sources: `src/shared/types.ts:1-2006()`, `src/modules/project-workspace/hooks/useProjectsState.ts`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:65-68()`, `server/modules/websocket/services/shell-websocket.service.ts`

---

## Natural Language to Code Entity Mapping

### Diagram 1: Realtime Event Flow and Session Synchronization
```mermaid
graph TD
    Client["Frontend UI (useChatRealtimeHandlers.ts)"] -->|"chat.send / chat.subscribe"| WS["WebSocket Gateway (chat-websocket.service.ts)"]
    WS --> Registry["Run Registry (chat-run-registry.service.ts)"]
    Registry --> Runtime["Provider Runtime Gateway (claude-runtime.provider.ts)"]
    Runtime --> Synchronizer["Session Synchronizer (claude-session-synchronizer.provider.ts)"]
    Synchronizer --> DB["SQLite Sessions Database (sessionsDb)"]
    DB -->|"session_upserted"| State["Projects State (useProjectsState.ts)"]
    State --> Client
```
Sources: `server/modules/websocket/services/chat-websocket.service.ts:1-976()`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:1-497()`, `src/modules/project-workspace/hooks/useProjectsState.ts`

### Diagram 2: Subagent Transcript and Task Notification Pipeline
```mermaid
graph LR
    Subagent["Claude SDK Subagent"] -->|"Writes JSONL & .meta.json"| Transcripts["Subagent Transcripts (~/subagents/)"]
    Transcripts --> SessionsProv["Claude Sessions Provider (claude-sessions.provider.ts)"]
    SessionsProv -->|"readClaudeSubagentTranscript"| Unifier["Message Unification & Normalization"]
    Unifier --> UI["Transcript Rendering (ChatMessagesPane)"]
    Parent["Parent Session Stream"] -->|"<task-notification>"| Notif["Task Notification Parser"]
    Notif --> Background["Background Task Tracker"]
    Background --> UI
```
Sources: `server/modules/providers/list/claude/claude-sessions.provider.ts:107-197()`, `server/modules/providers/tests/claude-sessions.test.ts:75-184()`, `src/modules/chat/hooks/useChatRealtimeHandlers.ts:1-497()`