# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- README.md
- README.zh-CN.md
- docs/README.md
- docs/maintaining.md
- docs/runtime.md
- src/daemon/app.ts
- src/daemon/projects.ts
- src/renderer/api.ts
- src/renderer/composer.tsx
- src/renderer/playtest.tsx
- src/renderer/project-shell.tsx
- src/renderer/prompt-box.tsx
- src/renderer/styles.css
- src/renderer/template-text-legacy.ts
- src/renderer/template-text.ts
- src/shared/contracts.ts
- test/app.test.ts
- test/project-shell-checkpoints.test.tsx
- test/projects.test.ts
- test/renderer-api.test.ts

</details>



OhMyGame is a local-first desktop AI agent studio designed for creating, playtesting, and publishing games [README.md:5-16]. It combines an intelligent agent (built on Pi) with a multi-media canvas, asset generation pipelines, code workspaces, and deployment tooling into a unified local application [README.md:51-84, docs/runtime.md:8-11]. Everything except final static publishing runs locally on the user's machine [docs/runtime.md:18].

## High-Level Architecture

The system is structured around three primary runtime components communicating over local loopback interfaces, supported by a set of shared TypeScript contracts [docs/runtime.md:3-16]:

1. **Electron Main Process**: Manages desktop window lifecycles, native menus, secure IPC bridges, and spawns/supervises the local daemon [docs/runtime.md:28-35, docs/runtime.md:64].
2. **Fastify Daemon**: A standalone HTTP and Server-Sent Events (SSE) server running locally on `127.0.0.1`. It hosts the Pi coding agent, project workspace management, asset generation, canvas data models, and local preview servers [docs/runtime.md:8-11, test/app.test.ts:43-44].
3. **React Renderer**: The user interface shell running inside the Electron window (or during development in Vite), interacting with the daemon via REST endpoints and SSE streams [docs/runtime.md:24-26, docs/runtime.md:67].
4. **Shared Contracts**: Common TypeScript types, protocol schemas, and validation logic shared between the daemon and renderer [src/shared/contracts.ts:1-20].

### Architecture Component Mapping

```mermaid
graph TD
  subgraph "Desktop Space"
    ElectronMain["Electron Main Process"] -->|Spawns & Supervises| Daemon["Fastify Daemon (src/daemon/app.ts)"]
    Renderer["React Renderer (src/renderer/project-shell.tsx)"] -->|Loads via Preload & IPC| ElectronMain
  end

  subgraph "Daemon Domain"
    Daemon --> ProjectManager["ProjectManager (src/daemon/projects.ts)"]
    Daemon --> AgentManager["AgentManager (src/daemon/agent.js)"]
    Daemon --> PreviewManager["PreviewManager (src/daemon/preview.js)"]
  end

  subgraph "Shared Contracts Space"
    SharedContracts["Shared Types & Schemas (src/shared/contracts.ts)"] -.-> Daemon
    SharedContracts -.-> Renderer
  end

  Renderer -->|HTTP REST / SSE (/api)| Daemon
```
*Sources: [docs/runtime.md:3-16](), [src/daemon/app.ts:32-52](), [src/renderer/project-shell.tsx:168-175](), [src/shared/contracts.ts:1-20]() *

---

## Request and Event Flow

When interacting with projects, conversations, or generative tools in the UI, the React renderer calls client wrapper methods that issue HTTP requests through Vite's proxy or the secure desktop runtime to the Fastify daemon instance (`createApp`). Real-time updates are streamed back to the renderer via Server-Sent Events [docs/runtime.md:24-26, docs/runtime.md:67].

### Daemon Request Execution Flow

```mermaid
graph LR
  UI["Renderer Client (src/renderer/api.ts)"] -->|HTTP /api/projects/:id| ViteProxy["Vite Dev Proxy / Desktop IPC"]
  ViteProxy --> FastifyApp["Fastify createApp (src/daemon/app.ts)"]
  FastifyApp --> RouteHandlers["Route Handlers (src/daemon/projects.ts)"]
  RouteHandlers --> FileSystem["Local Workspace Storage (.ohmygame/)"]
  FastifyApp --> SSE["SSE Event Stream (/events)"]
  SSE -.-> UI
```
*Sources: [src/renderer/api.ts:107-111](), [src/daemon/app.ts:32-44](), [src/daemon/projects.ts:106-126](), [docs/runtime.md:24-26]() *

---

## Child Pages & Core Sub-Topics

For deeper technical details on specific system boundaries, refer to the following child pages:

- **[Getting Started & Contributing](#1.1)** — Environment setup with `bun`, development scripts, environment variables (`.env.example`), documentation structure, and CI workflows [docs/runtime.md:44-61].
- **[Process Architecture: Desktop, Daemon, Renderer](#1.2)** — How the Electron main process spawns and supervises the daemon, secure preload bridges, window lifecycle management, custom window frames, and renderer bootstrapping [docs/runtime.md:28-54].
- **[Shared Contracts & Daemon HTTP API](#1.3)** — Core contracts in `src/shared`, REST and SSE endpoints exposed by `createApp`, the renderer `api.ts` client wrapper, access tokens, and conversation routing [src/daemon/app.ts:32-50, src/renderer/api.ts:107-115].

---

# Page: Getting Started & Contributing

# Getting Started & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .github/PULL_REQUEST_TEMPLATE.md
- .github/actions/setup-platform/action.yml
- .github/actions/setup-platform/windows-modules.ps1
- .github/workflows/ci.yml
- .gitignore
- AGENTS.md
- CONTRIBUTING.md
- LICENSE
- README.md
- README.zh-CN.md
- docs/contributing.zh-CN.md
- docs/maintaining.md
- scripts/plugin-ui-regression-browser.cjs
- src/daemon/process-lifecycle.ts
- src/renderer/template-text-legacy.ts
- src/renderer/template-text.ts
- test/provider-environment.ts
- test/provider-model-settings.test.ts
- test/readme-translations.test.ts
- tsconfig.json
- vite.config.ts
- vitest.windows.config.ts

</details>



## Purpose and Scope
This page details the development environment setup, local execution scripts, environment configuration (`.env.example`), documentation layouts, contribution and agent conventions (`AGENTS.md`), and the GitHub Actions continuous integration (CI) pipeline for OhMyGame. 

---

## 1. Prerequisites & Environment Setup
Local development and code verification require specific runtimes pinned by the repository configuration and CI workflow. 

- **Git**: For version control and submodule management.
- **Bun**: Version `1.4.2` or newer [CONTRIBUTING.md:57-58](). CI and local setups pin Bun to `1.4.2` via `oven-sh/setup-bun` [.github/workflows/ci.yml:25-27]().
- **Node.js**: Version `22.19.0` or newer [CONTRIBUTING.md:57-58](). Node.js `22.19.0` is used by the desktop daemon environment and standalone plugin preparation tools [.github/workflows/ci.yml:22-24]().

To initialize the repository dependencies with a locked dependency tree, run:
```bash
bun install --frozen-lockfile
```
[CONTRIBUTING.md:62]().

Sources: [CONTRIBUTING.md:55-62](), [.github/workflows/ci.yml:18-28]()

---

## 2. Development Scripts & Local Execution
OhMyGame supports both browser-based web rendering and full desktop Electron packaging. The development entry points are configured via `package.json` scripts and `vite.config.ts`.

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["vite.config.ts"] -->|"Proxy /api"| B["src/daemon/app.js"]
        C["package.json"] -->|"bun run dev"| D["Vite Dev Server (127.0.0.1:43120)"]
        C -->|"bun run dev:desktop"| E["Electron Main Process"]
        E -->|"Spawns daemon"| B
    end

    classDef default stroke:#000,fill:none;
```
*Figure 1: Local development architecture mapping startup commands to the Vite proxy and daemon.*

Sources: [CONTRIBUTING.md:63-70](), [vite.config.ts:64-74]()

### Local Startup Commands
- **Web Renderer + Local Daemon**: 
  ```bash
  bun run dev
  ```
  Starts the Vite development server at `http://127.0.0.1:43120`. Vite proxies all `/api` requests to the local Fastify daemon running at `127.0.0.1:43110` [vite.config.ts:67-73]().
- **Electron App + Local Daemon**:
  ```bash
  bun run dev:desktop
  ```
  Launches the desktop shell where the Electron main process supervises the daemon and opens application windows [CONTRIBUTING.md:65]().

### First-Start Preparation and Storage Directories
- **First Startup**: Development scripts automatically provision pinned plugins and example projects under the `.runtime/` directory [.gitignore:8](), requiring internet connectivity on the first run [CONTRIBUTING.md:94-96](). If preparation fails, retry with `bun run prepare:preinstalled-plugins` or `bun run prepare:examples` [CONTRIBUTING.md:97-101]().
- **Data Isolation**: Browser development stores local project data inside `.data/` [.gitignore:4](). Desktop development leverages the standard user-data path [CONTRIBUTING.md:107-108](). Temporary isolation can be enforced by setting `OHMYGAME_DATA_DIR` and `PI_CODING_AGENT_DIR` environment variables [CONTRIBUTING.md:108-110]().

Sources: [CONTRIBUTING.md:63-110](), [vite.config.ts:64-74](), [.gitignore:1-18]()

---

## 3. Environment Variables & Configuration
No external authentication or production `.env` setup is required to build, run interface tests, or execute public checks [CONTRIBUTING.md:71-72](). When Supabase integration variables are absent, the application enables a local debug account and local snapshot publishing fallback [CONTRIBUTING.md:73-75]().

The complete set of configurable options is documented in `.env.example`:

| Variable Name | Scope | Description |
| :--- | :--- | :--- |
| `VITE_SUPABASE_URL` | Public Browser | Supabase product authentication URL [.env.example:5]() |
| `VITE_SUPABASE_PUBLISHABLE_KEY` | Public Browser | Supabase publishable key [.env.example:6]() |
| `VITE_POSTHOG_KEY` | Public Browser | PostHog product analytics key [.env.example:9]() |
| `VITE_POSTHOG_HOST` | Public Browser | PostHog ingest host (defaults to `https://us.i.posthog.com`) [.env.example:10]() |
| `SENTRY_DSN` | Public Client | Sentry error monitoring Data Source Name [.env.example:13]() |
| `CLOUD_API_URL` | Local/Preview | Cloud API endpoint for publishing integration (defaults to `http://127.0.0.1:43130`) [.env.example:17]() |
| `OHMYGAME_FFMPEG_PATH` | Local System | Executable path for FFmpeg compression of interactive story MP4 exports [.env.example:21]() |
| `DESKTOP_UPDATE_URL` | Desktop Client | Read-only update feed URL for electron-builder [.env.example:24]() |

Sources: [.env.example:1-24](), [CONTRIBUTING.md:71-76]()

---

## 4. Contribution Conventions & AGENTS Rules
Contributions to OhMyGame follow strict branching, commit formatting, and internationalization standards.

### Branching Model
- **`dev`**: The long-lived integration branch for all ordinary feature PRs and bug fixes [CONTRIBUTING.md:31-32]().
- **`main`**: The production release branch [CONTRIBUTING.md:32]() updated solely through maintainer release PRs originating from `dev` [docs/maintaining.md:9-12]().
- **Feature Branches**: Must use descriptive prefixes: `feat/<short-name>`, `fix/<short-name>`, `docs/<short-name>`, `chore/<short-name>`, or `refactor/<short-name>` [CONTRIBUTING.md:46-47]().

### Commit & PR Requirements
- **Conventional Commits**: PR titles must follow conventional commit specifications (e.g., `feat(editor): add marquee selection`, `fix(runtime): handle missing tween state`) [AGENTS.md:19-21]().
- **PR Description**: Every pull request must explicitly state what changed, why it changed, and how it was locally verified [AGENTS.md:22]().
- **Localization & Translation Sync**: 
  - `README.md` serves as the source of truth for `README.zh-CN.md`. Both files must be updated together in the same PR [AGENTS.md:31-33]().
  - New user-facing UI strings must be added simultaneously to both `src/renderer/locales/en.ts` and `zh-CN.ts` [AGENTS.md:34-35]().

Sources: [CONTRIBUTING.md:31-54](), [AGENTS.md:7-41](), [docs/maintaining.md:7-16]()

---

## 5. CI Workflow & Verification Pipeline
The GitHub Actions pipeline (`.github/workflows/ci.yml`) executes automated validation checks across Linux, macOS, and Windows environments [.github/workflows/ci.yml:1-108]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["github/workflows/ci.yml"] --> B["ubuntu-build Job"]
        A --> C["platform-tests Job"]
        A --> D["platform-build Job"]
        
        B -->|"bun run typecheck"| E["tsconfig.json"]
        B -->|"bun run plugin-ui:contract"| F["scripts/plugin-ui-contract.ts"]
        B -->|"bun run test:node-runtime"| G["src/daemon/"]
        
        C -->|"bun run test -- --shard"| H["vitest config"]
        D -->|"node scripts/test-game-recording.mjs"| I["Desktop Smoke Tests"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 2: CI validation pipeline mapping GitHub Actions jobs to underlying test and build commands.*

### Core CI Jobs
1. **`ubuntu-build`**:
   - Sets up Node.js `22.19.0` and Bun `1.4.2` [.github/workflows/ci.yml:22-27]().
   - Runs `bun install --frozen-lockfile` [.github/workflows/ci.yml:28]().
   - Validates changelog formatting via `bun run changelog:check` [.github/workflows/ci.yml:29]().
   - Prepares preinstalled plugins (`bun run prepare:preinstalled-plugins`) [.github/workflows/ci.yml:30]().
   - Executes type-checking (`bun run typecheck`) and linting (`bun run lint`) [.github/workflows/ci.yml:31-32]().
   - Enforces page component contracts via `bun run plugin-ui:contract` [.github/workflows/ci.yml:35-44]().
   - Builds the web renderer (`bun run build:renderer`) and runs node runtime tests (`bun run test:node-runtime`) [.github/workflows/ci.yml:46-47]().
2. **`platform-tests`**:
   - Runs across `ubuntu-latest`, `macos-15`, and `windows-latest` using sharded Vitest test suites [.github/workflows/ci.yml:49-61]().
3. **`platform-build`**:
   - Builds native renderer outputs, runs game recording assertions, and loads plugin panels inside Electron to check for regressions (`bun run plugin-ui:regression`) [.github/workflows/ci.yml:62-98]().

Sources: [.github/workflows/ci.yml:1-108](), [vite.config.ts:50-59]()

---

# Page: Process Architecture: Desktop, Daemon, Renderer

# Process Architecture: Desktop, Daemon, Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/assets/community-profile.webp
- docs/assets/community-publish-update.webp
- docs/ui-languages.md
- index.html
- src/daemon/plugin-market.ts
- src/daemon/server.ts
- src/desktop/daemon-process.ts
- src/desktop/main.ts
- src/desktop/preload.cts
- src/desktop/window.ts
- src/renderer/analytics-url.ts
- src/renderer/analytics.ts
- src/renderer/appearance.ts
- src/renderer/auth.tsx
- src/renderer/desktop-window-frame.tsx
- src/renderer/main.tsx
- test/appearance.test.ts
- test/command-menu.test.tsx
- test/daemon-process.test.ts
- test/desktop-preload.test.ts
- test/desktop-window-frame.test.tsx
- test/renderer-analytics-url.test.ts
- test/window.test.ts

</details>



This document details the multi-process architecture of OhMyGame, explaining how the Electron main process spawns and supervises the Fastify daemon, the secure preload and IPC bridge implementation, window lifecycles with custom frames, and renderer application bootstrapping.

---

## 1. Process Supervision & The Daemon Lifecycle

The OhMyGame desktop application operates across multiple distinct operating system processes to isolate core system operations, security contexts, and game generation workloads from the user interface. 

The primary coordinator is the Electron main process (`src/desktop/main.ts`), which initiates a managed subprocess running the backend daemon (`src/daemon/server.ts`). The daemon is spawned via `startDaemon` defined in `src/desktop/daemon-process.ts`, utilizing `node:child_process` with an IPC channel and a piped standard input stream [src/desktop/daemon-process.ts:51-90]().

To prevent tokens from appearing in process list command-line arguments (which are readable by other processes belonging to the same user), the secure daemon authentication token is transmitted securely via `child.stdin` right after spawn [src/desktop/daemon-process.ts:101-104](). The daemon reads this token using `takeAccessToken` [src/daemon/server.ts:20]() before initializing the Fastify framework instance via `createApp` [src/daemon/server.ts:61]().

```mermaid
graph TD
    sub0["ElectronMainProcess"]:::noColor
    sub1["DaemonSupervisor"]:::noColor
    sub2["FastifyDaemon"]:::noColor
    
    sub0 -->|"Calls startDaemon()"| sub1
    sub1 -->|"spawning child process"| sub2
    sub2 -->|"Sends token over stdin"| sub2
    sub2 -->|"Listens on loopback port"| sub2
    
    classDef noColor fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: Daemon Startup and Supervision Flow.*

**Sources:**
- `src/desktop/daemon-process.ts:51-114`
- `src/desktop/main.ts:12-19`
- `src/daemon/server.ts:20-65`

---

## 2. Secure Preload & IPC Bridge

Communication between the renderer process (React UI) and the Electron main process is strictly mediated through an isolated context bridge defined in `src/desktop/preload.cts` [src/desktop/preload.cts:21-33](). 

`contextBridge.exposeInMainWorld()` exposes a frozen object named `ohMyGameDesktop` containing platform flags, runtime configurations, and wrapped `ipcRenderer` invocation methods [src/desktop/preload.cts:22-35](). Renderer code cannot access raw Node.js APIs due to `nodeIntegration: false` and `sandbox: true` configurations enforced in window preferences [src/desktop/window.ts:97-103]().

```mermaid
sequenceDiagram
    participant Renderer as "RendererProcess"
    participant Preload as "preload.cts"
    participant Main as "main.ts"
    
    Renderer->>Preload: "window.ohMyGameDesktop.runtimeService.state()"
    Preload->>Main: "ipcRenderer.invoke('ohmygame:runtime-state')"
    Main-->>Preload: "Returns DesktopRuntimeState"
    Preload-->>Renderer: "Resolves Promise"
```
*Figure 2: IPC Invocation Flow through Preload Bridge.*

The runtime token and daemon base URL are fetched by the preload script synchronously during initial frame creation by listening to the `ohmygame:desktop-runtime` IPC event [src/desktop/window.ts:111-116](). This ensures credentials remain hidden from standard environment inspection vectors.

**Sources:**
- `src/desktop/preload.cts:1-35`
- `src/desktop/window.ts:97-116`

---

## 3. Window Lifecycle & Custom Window Frame

Browser windows are constructed via `createDesktopWindow` in `src/desktop/window.ts` [src/desktop/window.ts:63-141](). This function handles platform-specific title bar configurations (such as macOS `hiddenInset` with traffic light spacing or Windows integrated custom controls) [src/desktop/window.ts:72-85]() and enforces robust security boundaries:
- Enforces `contextIsolation: true` and `sandbox: true` [src/desktop/window.ts:99-101]().
- Intercepts external links via `setWindowOpenHandler` and directs them to `shell.openExternal` [src/desktop/window.ts:118-121]().
- Prevents main-frame navigation away from authorized renderer endpoints via `will-navigate` listeners [src/desktop/window.ts:122-124]().

```mermaid
graph TD
    sub0["createDesktopWindow"]:::noColor
    sub1["BrowserWindow Instantiation"]:::noColor
    sub2["Security Enforcements"]:::noColor
    sub3["URL Load & Display"]:::noColor
    
    sub0 --> sub1
    sub1 --> sub2
    sub2 -->|"Set webPreferences & Handlers"| sub3
    
    classDef noColor fill:none,stroke:#333,stroke-width:2px;
```
*Figure 3: Window Lifecycle Initialization.*

**Sources:**
- `src/desktop/window.ts:12-141`
- `test/window.test.ts:68-154`

---

## 4. Renderer Bootstrapping & Theme Application

The renderer entry point (`src/renderer/main.tsx`) mounts the primary React component tree into the DOM root element [src/renderer/main.tsx:22-23](). Bootstrapping follows a sequential setup pipeline:
1. Parses app hash routing configuration via `parseAppRoute` [src/renderer/main.tsx:27]().
2. Initializes Sentry error reporting if running under the desktop container environment [src/renderer/main.tsx:28]().
3. Synchronizes themes, palettes, and typography tokens by invoking `applyAppearance`, `applyPalette`, and `applyChatFont` from `src/renderer/appearance.ts` [src/renderer/main.tsx:33-36]().
4. Establishes the background connection loop to the daemon via `initializeRuntimeConnection` [src/renderer/main.tsx:42]().
5. Wraps the core UI layout within `DesktopWindowFrame`, `RuntimeNotice`, and `ErrorBoundary` providers [src/renderer/main.tsx:65-70]().

```mermaid
graph TD
    sub0["src/renderer/main.tsx"]:::noColor
    sub1["parseAppRoute"]:::noColor
    sub2["applyAppearance"]:::noColor
    sub3["initializeRuntimeConnection"]:::noColor
    sub4["React DOM Mounting"]:::noColor
    
    sub0 --> sub1
    sub1 --> sub2
    sub2 --> sub3
    sub3 --> sub4
    
    classDef noColor fill:none,stroke:#333,stroke-width:2px;
```
*Figure 4: Renderer Bootstrapping Sequence.*

**Sources:**
- `src/renderer/main.tsx:1-72`
- `src/renderer/appearance.ts:11-44`

---

# Page: Shared Contracts & Daemon HTTP API

# Shared Contracts & Daemon HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/daemon/access-token.ts
- src/daemon/app.ts
- src/daemon/conversations.ts
- src/daemon/package-manager.ts
- src/daemon/preview-launch.ts
- src/daemon/project-dependencies.ts
- src/daemon/project-process.ts
- src/renderer/api.ts
- src/renderer/composer.tsx
- src/renderer/project-shell.tsx
- src/renderer/prompt-box.tsx
- src/renderer/styles.css
- src/shared/contracts.ts
- test/access.test.ts
- test/app.test.ts
- test/conversations.test.ts
- test/fixtures/plugin-mcp-server.mjs
- test/package-manager.test.ts
- test/project-dependencies.test.ts
- test/project-shell-checkpoints.test.tsx
- test/renderer-api.test.ts

</details>



The shared contracts and daemon HTTP API layer provides the communication bridge between the React frontend renderer and the local Fastify daemon backend. This page details the shared TypeScript contracts in `src/shared/contracts.ts` [], the Fastify instance lifecycle and request pipeline exposed by `src/daemon/app.ts` [], the renderer client wrapper (`src/renderer/api.ts`) [], and authentication tokens (`src/daemon/access.ts`) [] alongside conversation management (`src/daemon/conversations.ts`) [].

---

## 1. Shared Data Contracts (`src/shared/contracts.ts`)

The codebase maintains type definitions shared across the Electron main process, Fastify daemon, and React renderer inside `src/shared/contracts.ts` []. These interfaces describe project states, model references, context usage, and reasoning configuration.

* **Project Types & Open Modes**: Projects are categorized by `PROJECT_TYPE_IDS` (`general`, `web-game`, `interactive-story`, `asset-canvas`, `godot-game`, and the hidden `plugin` workspace type) [src/shared/contracts.ts:11-14](). File opening behaviors are governed by `PROJECT_FILE_OPEN_MODES` (`default`, `reveal`, `vscode`, `zed`, `text-editor`) [src/shared/contracts.ts:32-33]().
* **Agent Context & Usage**: Token consumption and window limits are structured via `AgentContextUsage`, incorporating `AgentUsageLimit` and `LimitResume` thresholds [src/shared/contracts.ts:36-68]().
* **Model References**: Models are identified via `ModelRef` / `AgentModelRef` (`provider` and `id`), expanding into `AgentModel` with support for reasoning levels (`AGENT_REASONING_LEVELS`) [src/shared/contracts.ts:70-100]().

```mermaid
graph TD
  ContractsFile["src/shared/contracts.ts"] --> ProjectStruct["Project Types & Metadata"]
  ContractsFile --> AgentStruct["Agent Context & Models"]
  ContractsFile --> PreviewStruct["Preview Status & Viewports"]
  ProjectStruct --> Renderer["Renderer UI (src/renderer/api.ts)"]
  AgentStruct --> DaemonApp["Daemon Engine (src/daemon/app.ts)"]
```
*Sources: [src/shared/contracts.ts:1-169](), [src/renderer/api.ts:1-107]()*

---

## 2. Daemon HTTP API & Fastify Lifecycle (`src/daemon/app.ts`)

The local daemon runs as a Fastify instance initialized by `createApp()` inside `src/daemon/app.ts` [test/app.test.ts:7](). It exposes REST endpoints and Server-Sent Events (SSE) streams for project management, chat conversations, code execution, and plugin administration.

### Authentication & Security
Requests made to the daemon require a Bearer token evaluated by `matchesBearerToken()` [src/daemon/app.ts:48](). For local development and test injection, `LOCAL_DEBUG_ACCESS_TOKEN` provides a deterministic debugging key [src/shared/local-debug.js]().

### Request Flow and Routing Architecture
```mermaid
graph TD
  IncomingRequest["Incoming HTTP Request"] --> BearerCheck["matchesBearerToken (src/daemon/access.ts)"]
  BearerCheck -->|Valid Token| FastifyInstance["Fastify Instance (src/daemon/app.ts)"]
  FastifyInstance --> RouteHandlers["Route Handlers"]
  RouteHandlers --> ProjectRoutes["ProjectManager (src/daemon/projects.ts)"]
  RouteHandlers --> ConversationRoutes["ConversationManager (src/daemon/conversations.ts)"]
  RouteHandlers --> SSEStream["SSE Event Bus (src/shared/events.js)"]
```
*Sources: [src/daemon/app.ts:32-48](), [src/shared/local-debug.js]()*

---

## 3. Renderer API Client Wrapper (`src/renderer/api.ts`)

The React renderer interacts with the daemon through a suite of helper functions defined in `src/renderer/api.ts` []. These functions wrap standard `fetch` requests, automatically appending authorization tokens obtained from the desktop runtime injection (`window.ohMyGameDesktop.runtime`) [src/renderer/api.ts:133-142]().

* **Request Helper**: All HTTP operations utilize a centralized `request()` routine that handles JSON serialization, error extraction (`ApiError`), and workspace version validation headers (`x-workspace-version`) [src/renderer/api.ts:1-10]().
* **Workspace Synchronization**: Operations mutating project assets coordinate with `observeWorkspaceVersion()` and `assertWorkspaceVersion()` in `src/renderer/workspace-version.ts` to prevent stale overwrites [src/renderer/api.ts:9]().

```mermaid
graph TD
  RendererUI["React Components (src/renderer/project-shell.tsx)"] --> ApiWrapper["Client Wrapper (src/renderer/api.ts: request())"]
  ApiWrapper --> DesktopBridge["Desktop Runtime Window Object (window.ohMyGameDesktop)"]
  DesktopBridge -->|HTTP /api/...| DaemonServer["Fastify Daemon (src/daemon/app.ts)"]
```
*Sources: [src/renderer/api.ts:1-154](), [src/renderer/project-shell.tsx:31-121]()*

---

## 4. Conversation Management & Real-Time Event Streams

Conversations are managed via `ConversationManager` in `src/daemon/conversations.ts` [], which interfaces with Pi-coding-agent sessions (`SessionManager`) [src/daemon/conversations.ts:5](). 

* **Branching Sessions**: `ConversationManager.branch()` allows users to fork a conversation at a specific completed assistant response without mutating the parent session [src/daemon/conversations.ts:76-90]().
* **Event Streaming**: Background activity and runtime telemetry are broadcasted to connected clients via Server-Sent Events (SSE) endpoints such as `/projects/activity/events` [test/app.test.ts:44](). The event loop relies on `RuntimeEventBus` to push asynchronous updates down the socket [src/shared/events.js]().

```mermaid
graph TD
  AgentRuntime["Agent Runtime Engine (src/daemon/agent.ts)"] -->|Emits Events| RuntimeBus["RuntimeEventBus (src/shared/events.js)"]
  RuntimeBus --> SSEEndpoint["SSE Stream (/projects/activity/events)"]
  SSEEndpoint -->|Text/Event-Stream chunks| TestStream["Async Iterator (test/app.test.ts:42-62)"]
```
*Sources: [src/daemon/conversations.ts:22-131](), [test/app.test.ts:24-111](), [src/shared/events.js]()*

---

# Page: Projects & Workspaces

# Projects & Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/README.md
- docs/runtime.md
- src/daemon/asset-metadata.ts
- src/daemon/plugin-values.ts
- src/daemon/projects.ts
- src/daemon/workspace.ts
- src/renderer/playtest.tsx
- test/project-plugins.test.ts
- test/projects.test.ts
- test/workspace.test.ts

</details>



## Purpose and Scope

This page provides a high-level overview of the project lifecycle, metadata storage, workspace path resolutions, file browsing capabilities, and archive management within OhMyGame. Projects serve as the core containers for coding agents, asset canvases, playable web stories, and local game runtimes. 

As a parent page, this document outlines the overarching architecture of project management and workspace organization. For detailed technical specifications, implementation internals, and API routes, refer to the child pages:
- [ProjectManager & Workspace Storage](#2.1) — ProjectManager persistence, `.ohmygame` layout, settings sources, workspace file APIs, asset metadata, and git integration.
- [Project Creation, Types & Templates](#2.2) — Create dialog, prompt creator, project types, bundled examples, archive import/export, and covers.
- [Checkpoints, Undo & Turn Changes](#2.3) — Checkpoint store, object storage, routes, restore flows, and turn-change diff UI.

---

## Big Picture: Project Lifecycles & Workspace Layouts

OhMyGame stores projects locally within the daemon's data directory or user-selected custom locations [src/daemon/projects.ts:106-126](). Each project instance contains an isolated filesystem workspace augmented by internal configuration files and metadata stores.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["UserProjectCreation"] --> B["WorkspaceFolderSelection"]
    B --> C["AssetGenerationAndStorage"]
  end
  subgraph "CodeEntitySpace"
    D["ProjectManager"] --> E["projects.ts"]
    E --> F["WorkspaceStorage"]
    F --> G["workspace.ts"]
    F --> H["asset-metadata.ts"]
  end
  A --> D
  B --> F
  C --> H
```
*Sources: [src/daemon/projects.ts:106-126](), [src/daemon/workspace.ts:16-38](), [src/daemon/asset-metadata.ts:19-21]()*

---

## Sub-Topics Overview

### 1. ProjectManager & Workspace Storage
The `ProjectManager` class orchestrates project persistence, state tracking, and workspace operations [src/daemon/projects.ts:106-126](). Workspaces maintain structured directories containing project manifests (`ohmygame.json`), local assets, and an `.ohmygame` hidden directory for internal state, asset previews, and prompt records [src/daemon/asset-metadata.ts:19-21](). Workspace file APIs safely list, read, and inspect project directories while filtering out excluded system folders like `.git` and `node_modules` [src/daemon/workspace.ts:16-38]().

For deep technical details on persistence queues, layout migration, and file API mechanics, see [ProjectManager & Workspace Storage](#2.1).

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    I["ProjectFilesystemInspection"] --> J["AssetMetadataSync"]
  end
  subgraph "CodeEntitySpace"
    K["listWorkspaceFiles"] --> L["workspace.ts"]
    M["readAssetMetadata"] --> N["asset-metadata.ts"]
    O["ProjectManager"] --> P["projects.ts"]
  end
  I --> K
  J --> M
  K --> O
```
*Sources: [src/daemon/workspace.ts:16-38](), [src/daemon/asset-metadata.ts:19-21](), [src/daemon/projects.ts:106-126]()*

### 2. Project Creation, Types & Templates
Projects support multiple structural archetypes ranging from general-purpose game directories to specialized engine integrations (e.g., Godot, Web Stories, Asset Canvases). The creation flow manages automatic title generation, custom template instantiation, and bundled example cloning [src/daemon/projects.ts:106-126](). Project files define engine types and pinned plugin constraints [src/daemon/project-plugins.ts:140-178]().

For comprehensive documentation on project dialogs, import/export archives, and template structures, see [Project Creation, Types & Templates](#2.2).

*Sources: [src/daemon/projects.ts:106-126](), [src/daemon/project-plugins.ts:140-178]()*

### 3. Checkpoints, Undo & Turn Changes
To support iterative game design and agentic coding workflows, OhMyGame incorporates versioned checkpointing within workspaces. This allows users to review turn-by-turn modifications, revert unwanted changes, inspect object storage differentials, and manage state rollback flows cleanly.

For information on checkpoint stores, object storage routes, and the turn-change diff UI, see [Checkpoints, Undo & Turn Changes](#2.3).

---

# Page: ProjectManager & Workspace Storage

# ProjectManager & Workspace Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/README.md
- docs/assets/workspace-code-highlight.png
- docs/runtime.md
- docs/workspace-git.md
- src/daemon/asset-metadata.ts
- src/daemon/plugin-values.ts
- src/daemon/projects.ts
- src/daemon/workspace-git.ts
- src/daemon/workspace.ts
- src/renderer/coding-workspace.tsx
- src/renderer/file-diff.tsx
- src/renderer/playtest.tsx
- test/coding-workspace.test.ts
- test/project-plugins.test.ts
- test/projects.test.ts
- test/workspace-git-renderer.test.tsx
- test/workspace-git.test.ts
- test/workspace.test.ts

</details>



This page documents the persistence architecture of the OhMyGame daemon, detailing how `ProjectManager` coordinates project lifecycles, how the `.ohmygame` directory layout is structured, how workspace files are safely queried and read, how asset metadata is tracked, and how read-only Git integration operates.

---

## 1. ProjectManager Persistence & Metadata Lifecycle

The `ProjectManager` class (`[src/daemon/projects.ts:106-126]()`) serves as the central orchestrator for project storage, lifecycle events, and metadata persistence. It maintains an in-memory map of active projects (`#projects`), serialized queues for metadata and workspace mutations (`#metadataWrites`, `#workspaceWrites`), and tracks external or custom project storage paths via a location configuration file (`project-location.json`) [[src/daemon/projects.ts:107-117]()].

```mermaid
graph TD
    PM["ProjectManager (src/daemon/projects.ts)"] -->|Loads / Stores| LD["project-location.json"]
    PM -->|Manages Map| PS["Map<string, ProjectState>"]
    PM -->|Serializes Writes| MW["#metadataWrites / #workspaceWrites"]
    PM -->|Reads / Writes| PJ["projects/:id/project.json"]
    PM -->|Delegates Covers| PC["ProjectCovers (src/daemon/project-covers.ts)"]

    classDef default stroke:#000,fill:none;
```
*Diagram 1: ProjectManager architecture bridging runtime state to disk persistence.*

Sources: `[src/daemon/projects.ts:106-126]()`, `[test/projects.test.ts:9-32]()`

When projects are initialized or duplicated, `ProjectManager` serializes `ProjectMetadata` (`[src/daemon/projects.ts:34-58]`) into individual `project.json` descriptors residing inside each project's workspace directory under `.ohmygame/` or project roots. Mutating operations (such as renaming via `nameAutomatically` or duplicating records) acquire locks through asynchronous metadata write queues to prevent race conditions [[test/projects.test.ts:59-74]()].

---

## 2. The `.ohmygame` Layout & Settings Sources

Every project workspace contains an internal state directory structure managed by the daemon. 

```
project-root/
├── .ohmygame/
│   ├── project.json         # Project metadata & configuration
│   ├── assets.json          # Asset metadata, prompts, & source mapping
│   ├── asset-previews/      # Generated thumbnail and preview caches
│   └── graph.json           # Playable node graph (for story projects)
├── ohmygame.json            # Public project configuration / plugin bindings
└── src/                     # Source files and game code
```

Project settings can be sourced from various levels, ranging from default templates to explicit plugin configurations [[test/project-plugins.test.ts:160-178]()]. The project manifest schema enforces exact version mappings for plugins and dependencies [[test/project-plugins.test.ts:138-158]()].

Sources: `[src/daemon/projects.ts:27-29]()`, `[test/workspace.test.ts:64-81]()`, `[test/project-plugins.test.ts:160-178]()`

---

## 3. Workspace File APIs & Bounded Inspection

The workspace file module (`[src/daemon/workspace.ts]`) implements safe directory traversal, file tree enumeration, and bounded file reads. 

```mermaid
graph TD
    Client["Renderer / API Route"] -->|Requests listing| LWF["listWorkspaceFiles (src/daemon/workspace.ts:16)"]
    Client -->|Requests file content| RWF["readWorkspaceFile (src/daemon/workspace.ts:40)"]
    LWF -->|Validates & traverses| RWE["resolveWorkspaceEntry (src/daemon/workspace.ts:133)"]
    RWF -->|Validates & traverses| RWE
    RWE -->|Blocks path traversal| SEC["WorkspaceError (Security Check)"]
    LWF -->|Injects metadata| AMD["readAssetMetadata (src/daemon/asset-metadata.ts)"]
    RWF -->|Reads bounded stream| FS["Node fs/promises (Max 256KB)"]

    classDef default stroke:#000,fill:none;
```
*Diagram 2: Workspace file query data flow and security validation boundaries.*

### Key Functions and Guards
* `listWorkspaceFiles(workspacePath, directory)`: Scans immediate directory contents or builds a complete recursive index if directory parameters are omitted. Excludes system directories like `.git`, `.ohmygame`, `node_modules`, `dist`, and `out` (`[src/daemon/workspace.ts:8-38]()`).
* `resolveWorkspaceEntry(workspacePath, requestedPath)`: Normalizes and validates requested paths against directory traversal attacks, checking drive letters, absolute prefixes, and symbolic links (`[src/daemon/workspace.ts:133-166]()`, `[test/workspace.test.ts:53-62]()`).
* `readWorkspaceFile(workspacePath, requestedPath)`: Reads files up to `MAX_FILE_BYTES` (256 KiB) (`[src/daemon/workspace.ts:9]()`). It inspects binary presence via null byte detection and safely decodes UTF-8 text streams with boundary handling (`[src/daemon/workspace.ts:40-72]()`, `[test/workspace.test.ts:104-113]()`).

Sources: `[src/daemon/workspace.ts:1-166]()`, `[test/workspace.test.ts:1-120]()`

---

## 4. Asset Metadata Management

Asset metadata (such as generation prompts, preview image mappings, library IDs, and asset origins) is isolated from raw user code inside `.ohmygame/assets.json`.

| Field / Attribute | Target Type | Description |
|-------------------|-------------|-------------|
| `prompts`         | `Record<string, string>` | The text prompt used to generate a specific workspace asset. |
| `previews`        | `Record<string, string>` | Relative path to downscaled preview thumbnails. |
| `libraryAssets`   | `Record<string, string>` | Global Asset Library identifier bindings. |
| `origins`         | `Record<string, "generated" \| "imported">` | Origin tracking for asset provenance. |
| `purposes`        | `Record<string, "asset" \| "reference">` | Distinguishes primary game assets from reference images. |

When file operations occur (e.g., renaming or deleting files), the asset metadata helper functions (`readAssetMetadata`, `writeAssetMetadata`, `renameAssetMetadata`, `deleteAssetMetadata` in `[src/daemon/asset-metadata.ts]`) ensure that metadata keys are atomically updated without corrupting malformed JSON files [[test/workspace.test.ts:83-102]()].

Sources: `[src/daemon/asset-metadata.ts]`, `[src/daemon/workspace.ts:25-36]`, `[test/workspace.test.ts:64-102]()`

---

## 5. Git Integration & Diff Engine

When a project workspace is initialized inside a Git repository, the daemon exposes read-only Git status and diff endpoints (`[src/daemon/workspace-git.ts]`).

### Core Capabilities
* **Workspace Changes against HEAD**: Evaluates staged edits, unstaged edits, and untracked files while honoring `.gitignore` rules (`[docs/workspace-git.md:15-24]()`).
* **Diff Limits & Safeguards**: Text diffs are bounded to 500 lines with truncation notices, and individual file reads are capped at 256 KiB per side. Binary files omit line counts and text hunks (`[docs/workspace-git.md:60-65]()`).
* **Daemon API Routes**:
  * `GET /projects/:projectId/git/changes`: Returns a `WorkspaceGitChanges` summary object detailing file modification types and added/removed line statistics.
  * `GET /projects/:projectId/git/file?path=...`: Retrieves before/after file view contents for a specific changed path within the repository (`[docs/workspace-git.md:73-76]()`).

Sources: `[src/daemon/workspace-git.ts]`, `[docs/workspace-git.md:1-85]`, `[test/workspace-git.test.ts]`

---

# Page: Project Creation, Types & Templates

# Project Creation, Types & Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config/examples.json
- docs/project-archives.md
- scripts/prepare-examples.ts
- src/daemon/examples.ts
- src/daemon/project-archive.ts
- src/daemon/project-covers.ts
- src/renderer/composer-drafts.ts
- src/renderer/home.css
- src/renderer/plugins.css
- src/renderer/project-create-dialog.tsx
- src/renderer/project-prompt-creator.tsx
- src/renderer/project-type-choices.tsx
- src/renderer/project-types.tsx
- src/shared/examples.ts
- src/shared/project-archive.ts
- src/shared/project-layout.ts
- test/composer-drafts.test.ts
- test/examples.test.ts
- test/project-archive-assets.test.ts
- test/project-archive.test.ts
- test/project-covers.test.ts
- test/project-create-dialog.test.tsx
- test/project-loading.test.ts
- test/project-prompt-creator.test.tsx
- test/project-types.test.ts

</details>



## Purpose and Scope
This document details the architecture and implementation of project initialization, workspace templating, archive serialization, and visual cover management in OhMyGame. It covers how the user expresses an intent in natural language via the Home prompt box, how project types and plugin-contributed project kinds are resolved, how starter examples are instantiated, how projects are packed/unpacked into ZIP archives, and how project covers and logos are managed.

---

## 1. Prompt Creator & Creation Dialog Flow

The project lifecycle often begins on the Home screen via `ProjectPromptCreator` [src/renderer/project-prompt-creator.tsx:48](), which manages unsent composer drafts [src/renderer/project-prompt-creator.tsx:58](), model selection, and plugin mentions. When submitted, it hands over a `FirstMessage` object to `ProjectCreateDialog` [src/renderer/project-create-dialog.tsx:24](), which handles workspace configuration, plugin consent checks, and API project creation [src/renderer/project-create-dialog.tsx:64]().

```mermaid
graph TD
    User["User Input"] --> PPC["ProjectPromptCreator\n[src/renderer/project-prompt-creator.tsx:48]"]
    PPC --> Draft["composerDrafts\n[src/renderer/composer-drafts.ts]"]
    PPC -->|onSubmit FirstMessage| PCD["ProjectCreateDialog\n[src/renderer/project-create-dialog.tsx:64]"]
    PCD --> Check["consentToPlugin\n[src/renderer/project-create-dialog.tsx:2]"]
    PCD --> Api["createProject / createConversation\n[src/renderer/project-create-dialog.tsx:2]"]
    Api --> ProjMgr["ProjectManager\n[src/daemon/projects.js]"]

    subgraph "Natural Language Space"
        User
    end
    subgraph "Code Entity Space"
        PPC
        PCD
        ProjMgr
    end
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for project creation.*

Sources: `src/renderer/project-prompt-creator.tsx:48-57`, `src/renderer/project-create-dialog.tsx:24-85`, `src/renderer/composer-drafts.ts:58-60`

---

## 2. Project Types & Runtime Selection

OhMyGame supports core application project types alongside dynamic plugin-contributed project types. Core types are defined in `PROJECT_TYPE_IDS` [src/renderer/project-types.tsx:2]() and validated via `isAppProjectType` [src/renderer/project-types.tsx:42]().

```mermaid
graph TD
    Types["PROJECT_TYPES\n[src/renderer/project-types.tsx:12]"] --> Core["Core Types\n[web-game, interactive-story, asset-canvas, godot-game, general]"]
    Types --> PluginTypes["usePluginProjectTypes\n[src/renderer/project-type-choices.tsx]"]
    PluginTypes --> Suits["appWidePluginSuits\n[src/shared/project-runtime.js]"]
    Suits --> Validated["Resolved Project Type / Kind\n[src/renderer/project-create-dialog.tsx:111]"]

    subgraph "Type Resolution"
        Types
        PluginTypes
        Suits
    end
```
*Diagram 2: Project Type Resolution Flow from Core and Plugins.*

The system checks whether referenced plugins are compatible with the target project kind via `appWidePluginSuits` [src/renderer/project-create-dialog.tsx:97](). If a plugin adds a custom project type, it is resolved as a general project utilizing that plugin identifier [src/renderer/project-create-dialog.tsx:116]().

Sources: `src/renderer/project-types.tsx:12-44`, `src/renderer/project-create-dialog.tsx:96-118`, `src/renderer/project-type-choices.tsx:1-10`

---

## 3. Bundled Examples and Example Store

Pre-packaged example projects are managed by `ExampleStore` [src/daemon/examples.ts:24](). The catalog is loaded from `config/examples.json` [config/examples.json:1-5]() and parsed against `isPreparedExampleCatalog` [src/daemon/examples.ts:44]().

```mermaid
graph TD
    Catalog["catalog.json\n[config/examples.json]"] --> Store["ExampleStore.load()\n[src/daemon/examples.ts:34]"]
    Store --> List["ExampleStore.list()\n[src/daemon/examples.ts:49]"]
    ClientRequest["POST /projects (exampleId)"] --> CreateEx["ExampleStore.createProject()\n[src/daemon/examples.ts:83]"]
    CreateEx --> Valid["isEmptyDirectory()\n[src/daemon/examples.ts:140]"]
    Valid --> Copy["fs.cp / readdir workspace copy\n[src/daemon/examples.ts:102]"]
    Copy --> Jobs["Canvas jobs.json binding\n[src/daemon/examples.ts:115]"]
    Jobs --> Ready["refreshPreviewReadiness()\n[src/daemon/examples.ts:128]"]

    subgraph "Storage & Daemon"
        Store
        CreateEx
        Jobs
    end
```
*Diagram 3: Example Project Instantiation Flow.*

When an example project is instantiated via `ExampleStore.createProject()` [src/daemon/examples.ts:83](), the target directory must be empty [src/daemon/examples.ts:95](). Files are copied recursively, canvas job contexts are rewritten with the new `projectId` [src/daemon/examples.ts:119](), and cover files are registered [src/daemon/examples.ts:126]().

Sources: `config/examples.json:1-5`, `src/daemon/examples.ts:24-138`, `src/shared/examples.ts:1-10`

---

## 4. Archive Import and Export

Projects can be serialized into ZIP archives via `exportProjectArchive` [src/daemon/project-archive.ts:165]() and restored via `importProjectArchive`.

```mermaid
graph TD
    Proj["ProjectState\n[src/daemon/project-archive.ts:166]"] --> Files["archiveFiles()\n[src/daemon/project-archive.ts:175]"]
    Files --> Exclude["excludedFromProjectArchive()\n[src/daemon/project-archive.ts:121]"]
    Exclude --> Pack["packStoryGraph()\n[src/daemon/project-archive.ts:176]"]
    Pack --> Settings["projectSettingsFileText()\n[src/daemon/project-archive.ts:185]"]
    Settings --> Stream["Readable Stream (ZIP)\n[src/daemon/project-archive.ts:171]"]

    subgraph "Exclusion Rules"
        Exclude --> NodeMods["node_modules (Excluded)"]
        Exclude --> Git[".git (Excluded)"]
        Exclude --> Local[".ohmygame/local (Excluded)"]
        Exclude --> Build["dist / build / out (Excluded)"]
    end
```
*Diagram 4: Project Archive Export Pipeline and Exclusions.*

### Exclusions & Limits
- **Excluded Anywhere**: `node_modules`, `.git` [src/daemon/project-archive.ts:61]().
- **Excluded at Root**: `dist`, `build`, `out`, `.godot`, `.ohmygame/local`, `.ohmygame/build` [src/daemon/project-archive.ts:62-68]().
- **Size and Entries**: Bounded by `PROJECT_ARCHIVE_MAX_BYTES` and `PROJECT_ARCHIVE_MAX_ENTRIES` [src/daemon/project-archive.ts:105-108]().

Sources: `src/daemon/project-archive.ts:1-190`, `test/project-archive.test.ts:51-132`, `src/shared/project-archive.js:1-30`

---

## 5. Cover Management & Project Identity

Project covers and logos are managed by the `ProjectCovers` class [src/daemon/project-covers.ts:26](), which serializes disk operations using an internal promise queue (`#operations`) to prevent race conditions [src/daemon/project-covers.ts:99-108]().

```mermaid
graph TD
    Req["Cover Request\n[ProjectCovers.set / setMode]"] --> Serial["#serial() queue\n[src/daemon/project-covers.ts:99]"]
    Serial --> ModeCheck["coverMode()\n[src/daemon/project-covers.ts:111]"]
    ModeCheck -->|auto| AutoFile[".ohmygame/local/cover-auto.webp"]
    ModeCheck -->|custom| CustomFile[".ohmygame/cover.webp"]
    CustomFile --> State[".ohmygame/cover-state.json\n[src/daemon/project-covers.ts:45]"]

    subgraph "ProjectCovers Engine"
        Serial
        ModeCheck
        State
    end
```
*Diagram 5: ProjectCovers Serialization and Mode Management.*

### Cover Modes
- `auto`: Captured automatically on the local machine and stored under `PROJECT_LOCAL_DIRECTORY` [src/shared/project-layout.ts:8]() (`.ohmygame/local/cover-auto.webp`), making it machine-local and omitted from archives/git.
- `custom`: Uploaded or set explicitly by the user, stored at `.ohmygame/cover.webp` and preserved across archives and repository syncs.

Sources: `src/daemon/project-covers.ts:1-109`, `src/shared/project-layout.ts:1-42`, `test/project-covers.test.ts:1-50`

---

# Page: Checkpoints, Undo & Turn Changes

# Checkpoints, Undo & Turn Changes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/checkpoints.md
- patches/prismjs@1.30.0.patch
- src/daemon/checkpoint-extension.ts
- src/daemon/checkpoint-objects.ts
- src/daemon/checkpoint-routes.ts
- src/daemon/checkpoints.ts
- src/renderer/code-highlight.worker.ts
- src/renderer/highlighted-code.tsx
- src/renderer/turn-changes.tsx
- test/agent-checkpoints.test.ts
- test/checkpoint-safety.test.ts
- test/checkpoint-turns.test.ts
- test/checkpoints.test.ts
- test/highlighted-code.test.ts
- test/line-diff.test.ts
- test/turn-changes.test.tsx
- test/turn-checkpoints.test.ts

</details>



This page covers the technical implementation of OhMyGame's local-first checkpoint storage system, Git-compatible object persistence, session-bound turn ranges, daemon REST routes, workspace safety hooks, and the renderer turn-change diff and undo/reapply user interface.

---

## Checkpoint Store & Object Storage Architecture

The daemon provides checkpoint capabilities via `CheckpointStore` [src/daemon/checkpoints.ts:41-41] and a stripped-down Git-compatible object store implemented in `checkpoint-objects.ts` [src/daemon/checkpoint-objects.ts:28-34]. Rather than depending on a system-wide Git installation, the store maintains loose objects (`blob`, `tree`, `commit`) inside the project's storage directory under `checkpoints/` [docs/checkpoints.md:107-109]. 

Files are written atomically using temporary names and renames to prevent partial corruption [src/daemon/checkpoint-objects.ts:31-32]. Workspace snapshotting ignores `.git`, branches, indexes, and `.gitignore` files unless explicitly restored [docs/checkpoints.md:109-112].

```mermaid
title "Checkpoint Object Storage Architecture"
graph TD
  subgraph "Code Entity Space"
    CS["CheckpointStore"] --> CO["checkpoint-objects.ts"]
    CO --> OV["ObjectVerifier"]
    CO --> WO["writeObject"]
    CO --> WT["writeTree"]
    CO --> WC["writeCommit"]
    CO --> WH["writeHead"]
  end
  subgraph "Disk Storage"
    WH --> HEAD["refs/heads/checkpoints"]
    WO --> LO["objects/xx/yy..."]
  end
  CS -.->|"snapshots workspace"| CO
```
*Sources: [src/daemon/checkpoints.ts:41-41](), [src/daemon/checkpoint-objects.ts:28-90](), [docs/checkpoints.md:107-112]()*

`ObjectVerifier` caches verified object types and file statistics to optimize repeated checkpoint validation [src/daemon/checkpoint-objects.ts:87-116]. Large files exceeding `BUFFERED_BYTES` (4 MB) are streamed instead of being loaded fully into memory [src/daemon/checkpoint-objects.ts:74-75].

---

## Session Integration & Turn Ranges

Agent conversation sessions record workspace boundaries via custom session entries defined in `checkpoint-extension.ts` [src/daemon/checkpoint-extension.ts:11-22]:
- `ohmygame-checkpoint`: Records the workspace snapshot taken before a user message or consumed turn [src/daemon/checkpoint-extension.ts:11-12].
- `ohmygame-turn-end`: Written when a turn completes, storing the final tree commit and summary file counts [src/daemon/checkpoint-extension.ts:17-19, StoredTurnEnd].
- `ohmygame-checkpoint-undone`: Records pre-undo snapshots and reapply mappings [src/daemon/checkpoint-extension.ts:20-21, StoredCheckpointUndone].

The `turnRange()` function resolves the `before` and `after` commit OIDs for a specific checkpoint entry ID by scanning session branch entries [src/daemon/checkpoint-extension.ts:121-141].

```mermaid
title "Session Entry to Checkpoint Range Resolution"
graph TD
  subgraph "Code Entity Space"
  SE["SessionManager"] --> TR["turnRange(entries, checkpointId)"]
  TR --> PC["parseStoredCheckpoint"]
  TR --> PTE["parseStoredTurnEnd"]
  end
  subgraph "Session File (JSONL)"
  E1["ohmygame-checkpoint (commit: A)"] --> E2["Assistant Turn Execution"]
  E2 --> E3["ohmygame-turn-end (commit: B, checkpoint: id)"]
  end
  TR -.->|"inspects branch entries"| E1
  TR -.->|"matches turn end"| E3
```
*Sources: [src/daemon/checkpoint-extension.ts:11-141]()*, [test/turn-checkpoints.test.ts:191-198]()*

---

## Daemon Routes & Workspace Safety

The daemon registers checkpoint and workspace concurrency control hooks in `registerCheckpointRoutes` [src/daemon/checkpoint-routes.ts:32-47]. Every project request tracks its workspace version using the `x-workspace-version` header [src/daemon/checkpoint-routes.ts:68-129].

```mermaid
title "Daemon Workspace Request and Version Validation Flow"
graph TD
  subgraph "Code Entity Space"
  REQ["FastifyRequest"] --> HK["preHandler Hook"]
  HK --> EX["exemptRequest(request)"]
  HK --> UN["store.unfinished(project)"]
  HK --> WR["writes.enter(id, read, version)"]
  WR --> OK["Proceed to Route Handler"]
  UN --> ERR["409 workspace_recovery"]
  end
```
*Sources: [src/daemon/checkpoint-routes.ts:62-134](), [docs/checkpoints.md:88-91]()*

- **Workspace Recovery (`workspace_recovery`)**: If an interrupted file restore left unfinished state files (`ohmygame-unfinished.json`), requests return a `409` conflict error until recovery completes [src/daemon/checkpoint-routes.ts:90-96].
- **Workspace Busy (`workspace_busy`)**: Requests waiting longer than two minutes for an active write or snapshot lock receive a `409` status with `code: "workspace_busy"` [docs/checkpoints.md:89-91].
- **Workspace Versioning**: Mutating operations enforce version matching against `writes.version(id)`, preventing stale updates [src/daemon/checkpoint-routes.ts:108-112].

---

## Restore, Undo & Reapply Flows

Undo and Reapply operations managed by `CheckpointStore` execute transactional workspace restoration [src/daemon/checkpoints.ts:41-41]:
1. **Undo**: Preserves conversation history while reverting workspace paths associated with a selected turn range [docs/checkpoints.md:37-40]. If files have subsequent edits, `CheckpointConflictError` is thrown unless an explicit overwrite strategy (`conflicts: "keep"` or `{ overwrite: [...] }`) is supplied [src/daemon/checkpoints.ts:91-116].
2. **Reapply**: Re-restores files that were undone back to their exact post-turn snapshots, supporting partial undos and persistent pre-undo targets [docs/checkpoints.md:43-50].
3. **Safety Exceptions**: `CheckpointChangedError` is triggered if a file changes concurrently on disk mid-operation [src/daemon/checkpoints.ts:123-129]. `CheckpointIncompleteError` captures partial failure states [src/daemon/checkpoints.ts:137-145].

*Sources: [src/daemon/checkpoints.ts:58-145](), [docs/checkpoints.md:37-64]()*, [test/checkpoints.test.ts:38-43]()

---

## Turn Changes UI & Diff Components

The React renderer displays turn modifications via `TurnChangesFooter` and `TurnChangesViews` in `src/renderer/turn-changes.tsx` [src/renderer/turn-changes.tsx:111-175].

- **Folded Summaries**: Turns present a collapsed summary showing file counts and `+N -0` line addition/removal metrics [docs/checkpoints.md:3-8].
- **Expanded File Lists & Diffs**: Expanding the summary invokes `TurnChangesControls.load` to retrieve `CheckpointChangeItem[]` objects, and clicking individual files fetches `CheckpointFileView` data for line-by-line diff rendering [src/renderer/turn-changes.tsx:38-50, 180-190].
- **Revision Tracking**: `TurnChangesViews` listens to `workspaceRevision` changes, invalidating stale file state views while preserving immutable checkpoint diff summaries [src/renderer/turn-changes.tsx:111-136].

*Sources: [src/renderer/turn-changes.tsx:38-175](), [docs/checkpoints.md:3-36]()*

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/agent-runtimes.md
- docs/coding-agents.md
- scripts/test-agent-runtime-live.ts
- src/daemon/agent-runtimes/acp.ts
- src/daemon/agent-runtimes/claude-code.ts
- src/daemon/agent-runtimes/codex.ts
- src/daemon/agent-runtimes/driver-context.ts
- src/daemon/agent-runtimes/environment.ts
- src/daemon/agent-runtimes/handoff.ts
- src/daemon/agent-runtimes/native-session.ts
- src/daemon/agent-runtimes/opencode.ts
- src/daemon/agent.ts
- src/renderer/agent-timeline.tsx
- src/renderer/state.ts
- src/renderer/turn-display.ts
- test/agent-runtime-drivers.test.ts
- test/agent-runtime-session.test.ts
- test/agent-runtime-units.test.ts
- test/agent-timeline.test.tsx
- test/agent.test.ts
- test/renderer-state.test.ts
- test/turn-display.test.ts

</details>



## Purpose and Scope

This page provides a high-level overview of the OhMyGame coding agent system, which orchestrates conversational loops, manages multi-turn context, dispatches native and direct runtimes, coordinates tool execution, and projects state changes to the desktop UI. 

As a PARENT page, this document outlines the core architecture and cross-cutting subsystems. For deep technical implementation details, consult the child pages:
- [AgentManager, Sessions & Event Bus](#3.1)
- [External Agent Runtimes](#3.2)
- [Agent Tools & Media Tools](#3.3)
- [Agent UI: Timeline, Composer & State](#3.4)

Sources: `src/daemon/agent.ts:1-78`, `docs/agent-runtimes.md:1-50` [()]

---

## Architectural Overview

The agent system bridges natural language prompts with local code execution, canvas updates, asset generation, and external coding CLI drivers. At its core, the daemon hosts an `AgentManager` orchestrating sessions (`CodingSession`) that process prompts, emit structured events via a `RuntimeEventBus`, and execute tools via a bridge.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language & UI Space"]
        User["User Prompt & Composer"]
        Timeline["Agent Timeline UI"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        RendererReducer["rendererReducer src/renderer/state.ts"]
        AgentManager["AgentManager src/daemon/agent.ts"]
        EventBus["RuntimeEventBus src/shared/events.ts"]
        CodingSession["CodingSession src/daemon/agent.ts"]
        NativeDrivers["NativeDrivers src/daemon/agent-runtimes/"]
    end

    User -->|Prompt| AgentManager
    AgentManager -->|Spawns / Drives| CodingSession
    CodingSession -->|Delegates to| NativeDrivers
    CodingSession -->|Emits Events| EventBus
    EventBus -->|Dispatches RuntimeEvent| RendererReducer
    RendererReducer -->|Updates State| Timeline
```
Sources: `src/daemon/agent.ts:52-78`, `src/renderer/state.ts:44-73`, `docs/agent-runtimes.md:28-41` [()]

---

## Sub-Topics and Child Pages

### 3.1 AgentManager, Sessions & Event Bus
The daemon manages conversation persistence, prompt lifecycles, execution queues, and plan modes via session abstractions. The `CodingSession` interface standardizes operations like `prompt()`, `steer()`, `compact()`, and event subscription [src/daemon/agent.ts:52-71](). 

For full details on prompt serialization, queue management, steering prompts, context compaction, and conversation caching, see [AgentManager, Sessions & Event Bus](#3.1).

Sources: `src/daemon/agent.ts:52-78`, `test/agent.test.ts:1-120` [()]

### 3.2 External Agent Runtimes
OhMyGame supports optional native coding agent CLIs alongside its default Pi runtime, including Claude Code, Codex, OpenCode, and ACP drivers [docs/coding-agents.md:3-8](), [docs/agent-runtimes.md:13-18](). These drivers encapsulate process lifecycles, sandbox permission models, and native session resumption while integrating with OhMyGame's tool bridge.

For complete coverage of native driver protocols, tool bridges, auto-discovery logic, settings services, and error recovery, see [External Agent Runtimes](#3.2).

Sources: `docs/coding-agents.md:1-112`, `docs/agent-runtimes.md:1-110`, `src/daemon/agent-runtimes/claude-code.ts:70-96`, `src/daemon/agent-runtimes/codex.ts:71-94` [()]

### 3.3 Agent Tools & Media Tools
Agents interact with the project workspace and external services through a unified tool architecture. This includes built-in file manipulation, terminal execution, workspace diagnostics, specialized media generation pipelines (image, audio, 3D), playtest controls, and Model Context Protocol (MCP) tool exposure.

For details on tool schemas, execution sandboxes, artifact handling, and MCP integration, see [Agent Tools & Media Tools](#3.3).

Sources: `src/daemon/agent.ts:1-50`, `src/daemon/agent-runtimes/tool-bridge.ts:1-50` [()]

### 3.4 Agent UI: Timeline, Composer & State
The React frontend renders conversational turns, tool outputs, diff cards, and error states via the `AgentTimeline` component [src/renderer/agent-timeline.tsx:87-89]() and the `rendererReducer` state machine [src/renderer/state.ts:44-73](). It handles optimistic prompt submission, inline file change indicators, and account quota displays.

For a thorough walkthrough of renderer actions, projection mapping, timeline rendering, and user input widgets, see [Agent UI: Timeline, Composer & State](#3.4).

Sources: `src/renderer/agent-timeline.tsx:52-93`, `src/renderer/state.ts:1-73`, `test/renderer-state.test.ts:1-70` [()]

---

## Turn Lifecycle and Event Propagation

The following diagram details how runtime events flow from the backend agent engine to the renderer UI state projection during an agent turn.

```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        Session["CodingSession.prompt src/daemon/agent.ts"]
        Bus["RuntimeEventBus src/shared/events.ts"]
        Reducer["rendererReducer src/renderer/state.ts"]
        Timeline["AgentTimeline src/renderer/agent-timeline.tsx"]
    end

    Session -->|Emits AgentSessionEvent| Bus
    Bus -->|SSE / RuntimeEvent| Reducer
    Reducer -->|Updates turns and items| Timeline
```
Sources: `src/daemon/agent.ts:71`, `src/renderer/state.ts:21-31`, `src/renderer/agent-timeline.tsx:87-93` [()]

---

# Page: AgentManager, Sessions & Event Bus

# AgentManager, Sessions & Event Bus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/daemon/agent-prompts.ts
- src/daemon/agent.ts
- src/daemon/conversation-cache.ts
- src/daemon/pi-agent.ts
- src/daemon/plugin-authoring.ts
- src/daemon/plugin-mcp-host.ts
- src/daemon/session-shutdown.ts
- src/daemon/tool-output.ts
- src/renderer/agent-timeline.tsx
- src/renderer/plugin-builder-overview.tsx
- src/renderer/state.ts
- src/renderer/turn-display.ts
- src/shared/plugin-template.ts
- test/agent-prompts.test.ts
- test/agent-timeline.test.tsx
- test/agent.test.ts
- test/conversation-cache.test.ts
- test/pi-agent.test.ts
- test/plugin-mcp-host.test.ts
- test/renderer-state.test.ts
- test/turn-display.test.ts

</details>



## Purpose and Scope
This page details the implementation of the OhMyGame agent system core, focusing on prompt lifecycles, session execution (`CodingSession`), message/event queues, plan mode, steering, context compaction, the runtime event bus, and conversation caching. It bridges the backend daemon execution layers with the renderer state management shell.

---

## 1. Prompt Lifecycle & Coding Sessions
The core execution interface for the coding agent session is defined by the `CodingSession` interface [src/daemon/agent.ts:52-78](). It wraps underlying model execution, tool invocation, and state branching.

```
+-----------------------------------------------------------------+
|                        Natural Language                         |
|                 "Prompt Lifecycle & Session API"                |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                     Code Entity Identifiers                     |
|  - CodingSession [src/daemon/agent.ts:52-78]()                  |
|  - SessionManager [src/daemon/agent.ts:60-60]()                 |
|  - conversationItems [src/daemon/agent.ts:124-139]()            |
|  - projectTurnDisplay [src/renderer/turn-display.ts:46-99]()    |
+-----------------------------------------------------------------+
```

### Key Interfaces & Methods
* `CodingSession`: Manages the lifecycle of messages, models, runtime prompts, follow-ups, steering, and compaction [src/daemon/agent.ts:52-78]().
* `prompt(prompt, options)`: Submits a new user prompt with optional image attachments (`PiPromptImage`) [src/daemon/agent.ts:61]().
* `steer(prompt, images)`: Injects steering prompts into a running execution stream [src/daemon/agent.ts:63]().
* `compact(customInstructions)`: Triggers context compaction to summarize history [src/daemon/agent.ts:64]().

Sources: [src/daemon/agent.ts:52-78](), [src/renderer/turn-display.ts:46-99]()

---

## 2. Queues, Plan Mode, Steering & Compaction
Agent execution handles parallel or sequential user inputs via explicit queues and runtime modes.

### Plan Mode & Structured Steps
The agent manages multi-step execution using structured plans (`update_plan`), restricting execution to at most one step in-progress at any time [src/daemon/agent-prompts.ts:10](). Plans are embedded in agent prompts and rendered dynamically via turn projections [src/renderer/turn-display.ts:46-99]().

### Context Compaction
When context windows grow large, `conversationItems` and `mergeCompletedCompactionTurns` fold completed compaction entries into preceding work history blocks without discarding runtime turn IDs [src/daemon/agent.ts:124-139](), [src/renderer/turn-display.ts:20-44]().

```mermaid
graph TD
    A["UserPrompt"] --> B["CodingSession.prompt"]
    B --> C{{"Execution Mode"}}
    C -->|Normal| D["Active Turn Execution"]
    C -->|Steering| E["Steering Queue Injection"]
    C -->|Plan Mode| F["update_plan step progression"]
    D --> G["Context Window Evaluation"]
    E --> G
    F --> G
    G -->|Threshold Exceeded| H["compact() Call"]
    H --> I["mergeCompletedCompactionTurns"]
```
*Figure 1: Queue, Steering, and Compaction Flow.*

Sources: [src/daemon/agent.ts:124-139](), [src/daemon/agent-prompts.ts:7-15](), [src/renderer/turn-display.ts:20-44]()

---

## 3. Runtime Events & Event Bus
The daemon communicates asynchronous agent progress and workspace mutations to clients using a `RuntimeEventBus` [src/daemon/agent.ts:24]().

### Event Processing Pipeline
Events are emitted during agent execution (`agent.started`, `item.started`, `item.agentMessage.delta`, `item.completed`, `checkpoint.created`, `workspace.undone`) and processed in the renderer through `rendererReducer` and `reduceRuntimeEvent` [src/renderer/state.ts:44-128]().

```mermaid
graph TD
    subgraph "Daemon Execution"
        A["AgentRuntime"] -->|Emits Events| B["RuntimeEventBus"]
    end
    subgraph "Renderer State Shell"
        B -->|SSE Stream| C["rendererReducer"]
        C --> D["reduceRuntimeEvent"]
        D -->|Update Turns & Agent State| E["RendererState"]
    end
```
*Figure 2: Runtime Event Bus Architecture.*

### State Reduction Logic
`reduceRuntimeEvent` handles conversation-scoped events, updates active turns, appends streaming message deltas, and tracks checkpoints [src/renderer/state.ts:75-128](). Unrelated turns and item references are preserved to optimize React re-renders [src/renderer/state.ts:75-80]().

Sources: [src/daemon/agent.ts:24](), [src/renderer/state.ts:44-128]()

---

## 4. Conversation Caching & Persistence
Conversations are persisted via `SessionManager` and cached to ensure fast restoration across project switches and restarts [src/daemon/agent.ts:8-14](). 

* Conversation history entries include custom entries, model changes, thinking level updates, and checkpoint markers [src/daemon/agent.ts:60]().
* Cached sessions avoid redundant disk reads by keeping active branch states in memory [src/daemon/agent.ts:52-78]().

Sources: [src/daemon/agent.ts:8-14](), [src/daemon/agent.ts:52-78]()

---

# Page: External Agent Runtimes

# External Agent Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/agent-runtimes.md
- docs/coding-agents.md
- scripts/test-agent-runtime-live.ts
- src/daemon/agent-runtime-routes.ts
- src/daemon/agent-runtimes/acp.ts
- src/daemon/agent-runtimes/claude-code.ts
- src/daemon/agent-runtimes/codex-app-server.ts
- src/daemon/agent-runtimes/codex.ts
- src/daemon/agent-runtimes/compatibility.ts
- src/daemon/agent-runtimes/definitions.ts
- src/daemon/agent-runtimes/discovery.ts
- src/daemon/agent-runtimes/driver-context.ts
- src/daemon/agent-runtimes/environment.ts
- src/daemon/agent-runtimes/handoff.ts
- src/daemon/agent-runtimes/native-session.ts
- src/daemon/agent-runtimes/opencode.ts
- src/daemon/agent-runtimes/process-recovery.ts
- src/daemon/agent-runtimes/service.ts
- src/daemon/agent-runtimes/settings.ts
- src/daemon/plugin-agents.ts
- src/renderer/coding-agents-settings.tsx
- src/shared/agent-runtimes.ts
- test/agent-runtime-compatibility.test.ts
- test/agent-runtime-drivers.test.ts
- test/agent-runtime-recovery.test.ts
- test/agent-runtime-routes.test.ts
- test/agent-runtime-session.test.ts
- test/agent-runtime-units.test.ts
- test/agents-settings-ui.test.tsx

</details>



## Purpose and Scope

OhMyGame supports optional, opt-in native coding agent runtimes (Claude Code, Codex, OpenCode, and Agent Client Protocol [ACP] agents) that run agent loops using their own sign-in mechanisms and models [docs/coding-agents.md:3-7](), `[docs/agent-runtimes.md:3-15]()`. 

While OhMyGame's default Direct Runtime (`Pi`) handles standard API-driven conversations, external runtimes delegate execution to local CLI subprocesses or protocol daemons. The `AgentRuntimeService` manages discovery, health checks, settings persistence, tool bridging, and session routing without replacing core conversation persistence, checkpoints, or project state management `[docs/agent-runtimes.md:16-24]()`, `[src/daemon/agent-runtimes/service.ts:149-185]()`.

---

## 1. Native Drivers and Protocol Implementations

Native runtimes are encapsulated behind the `NativeDriver` interface, translating OhMyGame's turn lifecycle and tool requests into target-specific wire protocols `[src/daemon/agent-runtimes/native-session.ts:1-50]()`, `[docs/agent-runtimes.md:32-41]()`:

*   **Claude Code Driver (`ClaudeCodeDriver`)**: Communicates over a long-lived subprocess using a `stream-json` wire format on `stdin`/`stdout`. It utilizes in-process Model Context Protocol (MCP) servers hosted over the same pipe for tool execution and handles interactive control requests `[src/daemon/agent-runtimes/claude-code.ts:65-95]()`.
*   **Codex Driver (`CodexDriver`)**: Manages conversations through a shared `CodexAppServer` JSON-RPC connection pool. Each conversation maps to a distinct Codex thread, executing turns via `turn/start` requests while exposing OhMyGame tools dynamically `[src/daemon/agent-runtimes/codex.ts:65-94]()`, `[src/daemon/agent-runtimes/codex-app-server.ts:1-60]()`.
*   **OpenCode Driver (`OpenCodeDriver`)**: Interacts with local OpenCode daemon instances via local HTTP and Server-Sent Events (SSE) transports `[docs/agent-runtimes.md:37-37]()`, `[src/daemon/agent-runtimes/opencode.ts:1-50]()`.
*   **ACP Driver (`AcpDriver`)**: Implements the Agent Client Protocol for community and plugin-contributed agents `[test/agent-route-routes.test.ts:133-140]`, `[src/daemon/agent-runtimes/acp.ts:1-40]()`.

```mermaid
graph TD
    subcode ["Code Entity Space"]
        Service["AgentRuntimeService (service.ts)"] --> Claude["ClaudeCodeDriver (claude-code.ts)"]
        Service --> Codex["CodexDriver (codex.ts)"]
        Service --> Open["OpenCodeDriver (opencode.ts)"]
        Service --> Acp["AcpDriver (acp.ts)"]
        
        Claude --> Proc["AgentProcess (process.ts)"]
        Codex --> Server["CodexAppServer (codex-app-server.ts)"]
        
        Claude --> Bridge["ToolBridge (tool-bridge.js)"]
        Codex --> Bridge
        Open --> Bridge
    end
```
*Sources: `[src/daemon/agent-runtimes/service.ts:50-65]()`, `[src/daemon/agent-runtimes/claude-code.ts:65-95]()`, `[src/daemon/agent-runtimes/codex.ts:65-94]()`, `[src/daemon/agent-runtimes/tool-bridge.js]()`*

---

## 2. Tool Bridge and Driver Context

External agent CLIs require access to OhMyGame's project workspace, assets, media generators, canvas state, and plugin services. The `ToolBridge` class transforms native tool invocations from external protocols into OhMyGame's internal tool execution definitions `[src/daemon/agent-runtimes/tool-bridge.js:1-50]`, `[docs/agent-runtimes.md:39-41]()`.

The `DriverContext` carries execution parameters—such as `binaryPath`, `workspacePath`, `permissionMode`, `model`, and tool definitions—into the active driver session `[test/agent-runtime-drivers.test.ts:151-185]()`.

```mermaid
graph LR
    subcode ["Code Entity Space"]
        CLI["External CLI Process"] -->|"JSON-RPC / MCP"| Bridge["ToolBridge (tool-bridge.js)"]
        Bridge --> Context["DriverContext (driver-context.ts)"]
        Context --> PiTools["Pi & Daemon Tools (agent.ts)"]
        PiTools --> Canvas["Canvas & Media Services"]
    end
```
*Sources: `[test/agent-runtime-drivers.test.ts:151-185]()`, `[src/daemon/agent-runtimes/tool-bridge.js]()`*

---

## 3. Discovery and Compatibility Probing

The discovery subsystem scans the host system for installed agent binaries, inspecting PATH, login shell PATHs, common application installation directories, and environment overrides `[docs/coding-agents.md:31-43]`, `[src/daemon/agent-runtimes/discovery.ts:1-60]()`.

Version compliance and capability checks are coordinated by compatibility validators before model catalogs or sessions are initialized `[src/daemon/agent-runtimes/compatibility.ts:1-50]()`.

| Function / Module | File Path | Role |
| :--- | :--- | :--- |
| `resolveBinary` | `[src/daemon/agent-runtimes/discovery.ts]()` | Resolves absolute executable paths across platforms (macOS/Windows). |
| `probeVersion` | `[src/daemon/agent-runtimes/discovery.ts]()` | Queries CLI version strings for SemVer validation. |
| `checkRuntimeVersionRequirement` | `[src/daemon/agent-runtimes/compatibility.ts]()` | Enforces minimum supported version constraints per runtime. |
| `probeAuth` / `probeModels` | `[src/daemon/agent-runtimes/discovery.ts]()` | Validates authentication state and fetches available model catalogs. |

*Sources: `[src/daemon/agent-runtimes/discovery.ts:1-60]()`, `[src/daemon/agent-runtimes/compatibility.ts:1-50]()`*

---

## 4. Settings Service and Account Profiles

Persistence for external runtimes is handled by `AgentRuntimeSettingsStore`, reading and writing state to `agent-runtimes.json` within the daemon's data directory `[src/daemon/agent-runtimes/settings.ts:1-60]`, `[docs/agent-runtimes.md:79-88]()`.

The settings store manages per-runtime enablement flags, absolute binary overrides, default models, permission mode configurations, and isolated account profile directories without storing sensitive auth credentials `[test/agent-runtime-recovery.test.ts:53-102]`, `[src/shared/agent-runtimes.ts:143-165]()`.

```mermaid
graph TD
    subcode ["Code Entity Space"]
        UI["CodingAgentsGroup (coding-agents-settings.tsx)"] --> API["REST API (/agent-runtimes)"]
        API --> Service["AgentRuntimeService (service.ts)"]
        Service --> Store["AgentRuntimeSettingsStore (settings.ts)"]
        Store --> Disk["agent-runtimes.json"]
    end
```
*Sources: `[src/daemon/agent-runtimes/settings.ts:1-60]`, `[src/renderer/coding-agents-settings.tsx:95-162]()`, `[src/daemon/agent-runtimes/service.ts:149-185]()`*

---

## 5. Process Supervision and Recovery

The runtime daemon supervises native subprocess lifecycles to prevent orphaned processes and manage ungraceful exits.

*   `AgentProcess` (`[src/daemon/agent-runtimes/process.ts]()`): Wraps spawned CLI subprocesses, managing standard I/O pipes, cancellation signals, and process group supervision.
*   `recoverAgentProcesses` & `recoverAgentDirectories` (`[src/daemon/agent-runtimes/process-recovery.ts]()`): Inspects running process journals during daemon startup to clean up leaked background processes and reclaim temporary runtime folders `[src/daemon/agent-runtimes/service.ts:51-55]()`.

*Sources: `[src/daemon/agent-runtimes/process.ts]()`, `[src/daemon/agent-runtimes/process-recovery.ts]()`, `[src/daemon/agent-runtimes/service.ts:51-55]()`*

---

# Page: Agent Tools & Media Tools

# Agent Tools & Media Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/media-tools.md
- plugins/web-game-studio/skills/game-playtest/SKILL.md
- src/daemon/agent-tools.ts
- src/daemon/media-tools.ts
- src/daemon/playtest-driver.ts
- src/daemon/playtest-tools.ts
- src/daemon/tools.ts
- src/desktop/playtest-driver.ts
- src/shared/media-tools.ts
- src/shared/playtest.ts
- test/agent-tools.test.ts
- test/desktop-playtest-driver.test.ts
- test/media-tools.test.ts
- test/playtest-driver.test.ts
- test/playtest-tools.test.ts
- test/tools.test.ts

</details>



### Purpose and Scope
This page details the implementation, data flow, and architecture of the agent tool ecosystem within OhMyGame. It covers the built-in coding agent tools (powered by `@earendil-works/pi-coding-agent`), workspace utilities, media generation and processing pipelines (Image, 3D, Video, and Audio via Sharp and FFmpeg), playtest verification mechanisms via `game_use`, and Model Context Protocol (MCP) tool exposure.

---

## 1. Built-in Agent & Workspace Tools

The coding agent leverages a core set of built-in tools supplemented by project-specific capabilities and extensions. The daemon transforms these into model-compatible tool definitions inside `src/daemon/agent-tools.ts` [src/daemon/agent-tools.ts:1-124]().

### Tool Mapping and Planning Modes
Depending on the agent's current mode (`planning` vs `normal`), different sets of tools are exposed to the LLM via `activePiToolNames()` and `planningPiToolNames()` [src/daemon/agent-tools.ts:41-60]().

- **Planning Mode**: Restricts modifications to read-only analysis and roadmap updates (`read`, `grep`, `find`, `ls`, `web_search`, `questionnaire`, `update_plan`) [src/daemon/agent-tools.ts:47-49]().
- **Active Mode**: Unlocks workspace modification, execution, and plugin installations (`read`, `write`, `edit`, `bash`, `web_search`, `update_plan`, `install_plugin`), alongside enabled media and product tools [src/daemon/agent-tools.ts:41-45]().

```mermaid
graph TD
  A["AgentSession"] --> B{{"Mode Check"}}
  B -- "planning" --> C["planningPiToolNames"]
  B -- "normal" --> D["activePiToolNames"]
  C --> E["read, grep, find, ls, web_search, questionnaire, update_plan"]
  D --> F["read, write, edit, bash, web_search, update_plan, install_plugin, EnabledToolIds"]
```
*Sources: `src/daemon/agent-tools.ts:41-60`*

### Key Functions & Classes
- `activePiToolNames(enabledTools, registeredToolNames, webSearchEnabled)`: Filters and merges base file tools, product-specific media tools, and external extension or MCP tools [src/daemon/agent-tools.ts:41-45]().
- `planningPiToolNames(webSearchEnabled)`: Returns safe, non-mutating introspection tools [src/daemon/agent-tools.ts:47-49]().
- `createAgentTools(...)`: Constructs `PiToolDefinition` instances for the agent loop, incorporating questionnaire prompts, web search runners, plugin installers, and playtest adapters [src/daemon/agent-tools.ts:107-121]().

Sources: `src/daemon/agent-tools.ts:29-121`, `test/agent-tools.test.ts:22-63`

---

## 2. Media Processing & Generation Tools

The daemon coordinates media generation tasks through `ToolRunner` [src/daemon/tools.ts:80-97]() and file-level processing via `src/daemon/media-tools.ts` [src/daemon/media-tools.ts:1-41](). Generation pipelines span across images, 3D models (`image-to-3d`, `animate-3d`), videos, and audio (speech, sound effects, music).

### Data Flow and Concurrency Limits
Media transformation tasks (cropping, grid splitting, GIF/video composition) are guarded by concurrency throttlers (`withMediaTask`) and pixel safety budgets (`MAX_MEDIA_TOTAL_PIXELS` = 64 megapixels, 128 MiB output payload limits) to prevent memory exhaustion in libvips and FFmpeg [src/daemon/media-tools.ts:29-46]().

```mermaid
graph TD
  A["Agent Tool Call (e.g., crop_image)"] --> B["ToolRunner.run()"]
  B --> C["src/daemon/media-tools.ts withMediaTask()"]
  C --> D{{"Check Pixel Budget & Concurrency"}}
  D -- "Pass" --> E["Sharp / FFmpeg execFileAsync()"]
  E --> F["Write to tools/runs/ or AssetLibrary"]
  F --> G["Return MediaOutput Asset Metadata"]
```
*Sources: `src/daemon/tools.ts:80-181`, `src/daemon/media-tools.ts:29-57`*

### Key Classes & Modules
- `ToolRunner` (`src/daemon/tools.ts`): Manages background tool jobs (`ToolJobRecord`), cancellation controllers, retry lifecycles, and asynchronous persistence [src/daemon/tools.ts:56-97]().
- `media-tools.ts` (`src/daemon/media-tools.ts`): Implements `cropImage()`, `extractGifFrames()`, `composeImageLayers()`, and FFmpeg wrapper routines using static binaries (`ffmpeg-static`) with unpacked ASAR support [src/daemon/media-tools.ts:58-68]().

Sources: `src/daemon/tools.ts:80-181`, `src/daemon/media-tools.ts:25-116`, `test/tools.test.ts:18-130`

---

## 3. Playtest Tools & `game_use`

The `game_use` tool bridges the coding agent directly to running game instances, supporting web apps, interactive stories, and native game engines via runtime adapters [src/daemon/playtest-tools.ts:1-17]().

### Capabilities and Operations
The `game_use` tool exposes safe operations defined in `GAME_USE_OPERATIONS`: `open`, `inspect`, `act`, `capture`, `captureFrame`, `recordStart`, `recordStop`, and `close` [src/shared/playtest.ts:16-21]().

```mermaid
graph TD
  A["Agent Execution Loop"] --> B["createGameUseTool()"]
  B --> C{{"Validate Operation & Capabilities"}}
  C --> D["ElectronPlaytestDriver.request()"]
  D --> E["BrowserWindow (Isolated Partition)"]
  E --> F["DOM Inspection, Click/Type Actions, Screenshot Capture"]
  F --> G["Return PlaytestSnapshot or PlaytestCapture"]
```
*Sources: `src/daemon/playtest-tools.ts:1-129`, `src/desktop/playtest-driver.ts:56-104`*

### Key Functions & Classes
- `createGameUseTool(driver, resolveOpenTarget, options)`: Dynamically generates the Zod/TypeBox tool schema based on the adapter's reported `GameUseCapabilities` [src/daemon/playtest-tools.ts:97-128]().
- `ElectronPlaytestDriver` (`src/desktop/playtest-driver.ts`): Manages isolated `BrowserWindow` instances inside Electron with strict web preferences (`sandbox: true`, context isolation, and custom partition scope) [src/desktop/playtest-driver.ts:56-140]().

Sources: `src/daemon/playtest-tools.ts:1-129`, `src/desktop/playtest-driver.ts:56-170`, `src/shared/playtest.ts:37-68`

---

## 4. MCP Tool Exposure & Extension Integration

OhMyGame supports exposing Model Context Protocol (MCP) servers and third-party plugin tools alongside built-in capabilities. 

### Tool Registration Pipeline
Extension-registered tools and MCP tools are dynamically discovered and merged into the active prompt session via `activePiToolNames` [src/daemon/agent-tools.ts:41-45]().

```mermaid
graph TD
  A["Plugin Manifest / MCP Server"] --> B["PluginServices / Extension Host"]
  B --> C["Registered Tool Names Array"]
  C --> D["activePiToolNames() Filter"]
  D --> E["Exclusion of Reserved Names (read, write, edit, bash...)"]
  E --> F["Combined Pi Tool Set for LLM Execution"]
```
*Sources: `src/daemon/agent-tools.ts:41-45`*

- **Filtering Logic**: Tools provided by plugins that do not collide with built-in overrides are automatically prepended to the agent tool whitelist [src/daemon/agent-tools.ts:41-45]().

Sources: `src/daemon/agent-tools.ts:29-60`, `test/agent-tools.test.ts:22-47`

---

# Page: Agent UI: Timeline, Composer & State

# Agent UI: Timeline, Composer & State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/agent-errors.md
- src/daemon/agent-errors.ts
- src/daemon/agent.ts
- src/renderer/agent-account-menu.tsx
- src/renderer/agent-error-presentation.ts
- src/renderer/agent-timeline.tsx
- src/renderer/agent-usage.tsx
- src/renderer/canvas-chip-select.tsx
- src/renderer/composer-context-menu.tsx
- src/renderer/composer-mentions.ts
- src/renderer/markdown-content.tsx
- src/renderer/state.ts
- src/renderer/turn-display.ts
- src/renderer/work-items.ts
- test/agent-errors.test.ts
- test/agent-timeline.test.tsx
- test/agent-usage.test.tsx
- test/agent.test.ts
- test/composer-context-menu-layout.test.tsx
- test/composer-context-menu.test.ts
- test/composer-mentions.test.ts
- test/markdown-content.test.ts
- test/renderer-state.test.ts
- test/turn-display.test.ts

</details>



## Purpose and Scope
This page details the rendering and state management architecture of the OhMyGame agent user interface. It covers the React renderer state reducer (`src/renderer/state.ts`), turn display projection and context compaction merging (`src/renderer/turn-display.ts`), the virtualized `AgentTimeline` component (`src/renderer/agent-timeline.tsx`), the rich composer with plugin and skill mentions (`src/renderer/composer-context-menu.tsx`), agent usage quotas and account switching (`src/renderer/agent-usage.tsx`, `src/renderer/agent-account-menu.tsx`), and structured error presentation (`src/renderer/agent-error-presentation.ts`).

---

## 1. Renderer State Management & Reducer Architecture

The renderer application maintains its real-time UI state using a centralized reducer pattern located in `src/renderer/state.ts`. The state interface `RendererState` tracks the connection status, active project metadata, active conversation summary, conversation agent status, settings, plan mode state, turns, pending prompts, scheduled messages, and the event cursor ID (`src/renderer/state.ts:6-19`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["IncomingRuntimeEvent"] --> B["RendererActionDispatch"]
    end
    subgraph "CodeEntitySpace"
      B --> C["rendererReducer(state, action)"]
      C --> D{"action.type Check"}
      D -->|"conversation-loaded / initialized"| E["hydrateDetail()"]
      D -->|"runtime-event"| F["reduceRuntimeEvent(state, event)"]
      F --> G["UpdatedRendererState"]
    end
    style C fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Sources: `[src/renderer/state.ts:1-73]()`*

The entrypoint function `rendererReducer` handles initialization, project updates, publications, and raw runtime events dispatched from the daemon Server-Sent Events (SSE) stream (`src/renderer/state.ts:44-73`). Events with IDs lower than or equal to `lastEventId` are dropped to ensure idempotency. Conversation-scoped events verify that the incoming `event.conversationId` matches the active conversation summary before mutating turns or agent states (`src/renderer/state.ts:75-81`).

Sources: `[src/renderer/state.ts:1-142]()`

---

## 2. Turn Display Projection & Compaction Merging

Raw daemon conversation turns contain granular event sequences (reasoning blocks, tool calls, status updates, tool outputs). The renderer transforms these raw turns into clean presentation models via `src/renderer/turn-display.ts`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["RawConversationTurns"] --> B["mergeCompletedCompactionTurns()"]
    end
    subgraph "CodeEntitySpace"
      B --> C["FoldContextCompactionIntoPrecedingTurn"]
      C --> D["projectTurnDisplay(turn)"]
      D --> E["Extract WorkDisplayItem[] & TurnDisplay"]
    end
    style B fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```
*Sources: `[src/renderer/turn-display.ts:20-99]()`*

### Key Projection Functions
* `mergeCompletedCompactionTurns(turns)`: Folds independent completed context compaction turns into preceding conversation history turns while preserving runtime identity (`src/renderer/turn-display.ts:20-44`).
* `projectTurnDisplay(turn, now, waitingForInput)`: Inspects turn items to separate user messages, active work items (`WorkDisplayItem[]`), tool artifacts, and final assistant answers (`src/renderer/turn-display.ts:46-99`).

Sources: `[src/renderer/turn-display.ts:1-173](), [test/turn-display.test.ts:1-71]()`

---

## 3. AgentTimeline Component & Conversation History

The `AgentTimeline` component (`src/renderer/agent-timeline.tsx`) renders structured conversation turns with virtualized history windows (`HISTORY_PAGE = 40`), supporting infinite scrolling to load earlier messages (`src/renderer/agent-timeline.tsx:91-134`).

| Subcomponent / Helper | Role | Source File |
| :--- | :--- | :--- |
| `AgentTimeline` | Memoized container component wrapping `ConversationTimeline` | `src/renderer/agent-timeline.tsx:87-89` |
| `projectWorkItems` | Group consecutive tool executions and thinking phases into collapsible blocks | `src/renderer/work-items.ts:14-43` |
| `toolGroupSummary` | Formats human-readable summaries for grouped tool calls (e.g., edited files, ran commands) | `src/renderer/work-items.ts:45-60` |

Sources: `[src/renderer/agent-timeline.tsx:52-138](), [src/renderer/work-items.ts:1-125]()`

---

## 4. Composer, Mentions & Slash Commands

The prompt composer supports context injection through `/` (commands/skills), `@` (plugins), and `$` (skills). These features are coordinated by `src/renderer/composer-context-menu.tsx` and `src/renderer/composer-mentions.ts`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["UserTypingPrompt"] --> B["MentionQueryDetection"]
    end
    subgraph "CodeEntitySpace"
      B --> C["mentionQuery() / slashCommandQuery()"]
      C --> D["composerContextItems()"]
      D --> E["Filter Matching Commands, Plugins & Skills"]
      E --> F["Render Popover Context Menu"]
    end
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```
*Sources: `[src/renderer/composer-context-menu.tsx:41-76](), [src/renderer/composer-mentions.ts:1-85]()`*

The hook `useComposerContextMenu` tracks cursor position, active queries, keyboard navigation, and selection indexes to display contextual dropdown items (such as plan mode toggles, context compaction requests, and published archive controls) (`src/renderer/composer-context-menu.tsx:78-117`).

Sources: `[src/renderer/composer-context-menu.tsx:1-346](), [src/renderer/composer-mentions.ts:1-111]()`

---

## 5. Quota Meters & Agent Account Menus

When connected to external coding agent runtimes (Claude Code or Codex), the UI displays account usage quotas and profile selection dropdowns via `src/renderer/agent-usage.tsx` and `src/renderer/agent-account-menu.tsx`.

* `Meter`: Renders a progress bar indicating percentage usage with color-coded warning (`is-warning` at $\ge 80\%$) and danger (`is-danger` at $\ge 95\%$) thresholds (`src/renderer/agent-usage.tsx:53-68`).
* `AgentAccountMenu`: Provides a popover dialog showing account profiles, usage rings for quota windows, and estimated reset timers (`src/renderer/agent-account-menu.tsx:56-112`).

Sources: `[src/renderer/agent-usage.tsx:1-145](), [src/renderer/agent-account-menu.tsx:1-149]()`

---

## 6. Error Cards, Diagnostics & Recovery

When agent turns or tool executions fail, error cards present normalized diagnostics.

* `agentErrorPresentation`: Formats raw model failure codes and error messages into user-friendly descriptions.
* `LimitResume`: Provides continuation controls for usage-limited sessions, allowing users to resume execution once quotas reset or limits are overridden.

Sources: `[src/renderer/agent-error-presentation.ts:1-41](), [src/daemon/agent-errors.ts:1-60]()`

---

# Page: Models & Providers

# Models & Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/assets/pi-model-catalog-refresh.png
- docs/custom-models.md
- src/daemon/model-auth.ts
- src/daemon/model-catalog-refresh.ts
- src/renderer/model-selector.css
- src/renderer/model-selector.tsx
- src/renderer/models-settings.tsx
- src/renderer/provider-models.tsx
- src/renderer/responses-transport-settings.tsx
- test/canvas-text-composer.test.tsx
- test/i18n-ui.test.tsx
- test/model-auth.test.ts
- test/model-selector.test.tsx
- test/provider-detail-ui.test.tsx
- test/responses-transport-settings-ui.test.tsx

</details>



This page provides a high-level overview of the model catalog, provider integration, authentication flows, and generation configuration subsystem in OhMyGame. The models and providers architecture bridges external AI services (language, image, video, 3D, and audio) with the internal agent runtime, canvases, and composers.

Sources: `[src/renderer/models-settings.tsx:1-87](), [docs/custom-models.md:1-25]()`

---

## Model Catalog & Provider Architecture

The model subsystem aggregates built-in model providers managed by the underlying Pi coding agent runtime alongside user-configured custom endpoints. Providers expose specific capabilities such as language generation, image synthesis, video pipelines, 3D asset generation, and text-to-speech audio.

The settings UI is managed by `ModelsSettings` [src/renderer/models-settings.tsx:82-86]() and `ProviderList` [src/renderer/models-settings.tsx:88-137](), which coordinate capability filters, provider toggles, and catalog refreshes. Model lists and visibility states are synchronized via `ProviderModels` [src/renderer/provider-models.tsx:17-40](), allowing granular control over which models appear in active selectors.

### Diagram: Model Catalog and Selection Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserChoice["User Model Selection"] --> PickerUI["Model Selector Component"]
    end
    subgraph "Code Entity Space"
        PickerUI --> ModelSelector["ModelSelector (src/renderer/model-selector.tsx)"]
        ModelSelector --> ListModels["listModels (src/renderer/api.ts)"]
        ListModels --> Catalog["ModelCatalogRefresh (src/daemon/model-catalog-refresh.ts)"]
        Catalog --> PiAgent["ModelRuntime (@earendil-works/pi-coding-agent)"]
    end
```
Sources: `[src/renderer/model-selector.tsx:29-56](), [src/renderer/api.ts:1-37]()`

---

## Authentication & Credential Management

Authentication for model providers is coordinated on the daemon side by `ModelAuthManager` [src/daemon/model-auth.ts:37-73](). It wraps provider authentication capabilities from the runtime, managing OAuth login sessions, interactive prompt sequences, and API key validations.

The manager exposes asynchronous operations to start authentication flows (`start`) [src/daemon/model-auth.ts:75-112](), handle interactive user prompts (`respond`) [src/daemon/model-auth.ts:125-134](), and clear stored credentials (`logout`) [src/daemon/model-auth.ts:144-149]().

### Diagram: Provider Authentication Lifecycle

```mermaid
graph TD
    subgraph "Natural Language Space"
        TriggerAuth["Click Sign-In or API Key"] --> AuthDialog["Authentication Dialog UI"]
    end
    subgraph "Code Entity Space"
        AuthDialog --> AuthManager["ModelAuthManager (src/daemon/model-auth.ts)"]
        AuthManager --> RuntimeLogin["ModelRuntime.login (pi-coding-agent)"]
        AuthManager --> AuthOp["AuthOperation (src/daemon/model-auth.ts)"]
    end
```
Sources: `[src/daemon/model-auth.ts:37-112](), [test/model-auth.test.ts:5-20]()`

---

## Model Selection & Reasoning Controls

Model selection across chat composers, canvases, and playtest tools is unified through the `ModelSelector` component [src/renderer/model-selector.tsx:29-56](). It renders grouping by provider, model search filters, and provider-specific logo marks [src/renderer/model-selector.css:5-23]().

For models supporting reasoning or thinking depth (such as Gemini 4 or reasoning-enabled language models), `ModelSelector` provides sub-menus to clamp and select effective reasoning levels (`AGENT_REASONING_LEVELS`) [src/renderer/model-selector.tsx:46-52](). Transport mechanisms can also be configured per provider using `ProviderResponsesTransport` [src/renderer/responses-transport-settings.tsx:7-76](), supporting `auto`, `sse`, and `websocket` modes.

Sources: `[src/renderer/model-selector.tsx:29-81](), [src/renderer/responses-transport-settings.tsx:7-76]()`

---

## Child Pages

For more detailed technical documentation on specific sub-topics, refer to the following child pages:

- **[Model Settings & Custom Providers](#4.1)** — Models settings UI, model selector, custom provider dialogs, provider model discovery, cloud/free models, and responses transport.
- **[Image, Audio & 3D Generation Providers](#4.2)** — Provider image pipelines, OpenAI image models, Meshy/Tripo/Hyper3D 3D providers, audio providers, and generation config.

Sources: `[src/renderer/models-settings.tsx:41-47]()`

---

# Page: Model Settings & Custom Providers

# Model Settings & Custom Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/custom-models.md
- docs/free-cloud-models.md
- docs/model-image-history.md
- docs/responses-transport.md
- src/daemon/cloud-models.ts
- src/daemon/image-format.ts
- src/daemon/openai-session-files.ts
- src/daemon/openai-session-transport.ts
- src/daemon/provider-model-discovery.ts
- src/daemon/provider-model-settings.ts
- src/daemon/session-image-requests.ts
- src/daemon/session-images.ts
- src/renderer/cloud-quota.tsx
- src/renderer/custom-provider-dialog.tsx
- src/renderer/model-selector.css
- src/renderer/model-selector.tsx
- src/renderer/models-settings.tsx
- src/renderer/provider-models.tsx
- src/renderer/responses-transport-settings.tsx
- src/renderer/settings.css
- src/shared/cloud-models.ts
- test/canvas-text-composer.test.tsx
- test/cloud-models.test.ts
- test/custom-providers.test.ts
- test/fixtures/network/proxy.mjs
- test/i18n-ui.test.tsx
- test/model-selector.test.tsx
- test/openai-session-files.test.ts
- test/openai-session-transport.test.ts
- test/provider-detail-ui.test.tsx
- test/provider-error-diagnostics.test.ts
- test/provider-model-discovery.test.ts
- test/responses-transport-settings-ui.test.tsx
- test/responses-transport-settings.test.ts
- test/session-image-requests.test.ts

</details>



## Purpose & Scope

This page details the implementation of model settings, provider management, custom provider dialogs, model discovery workflows, capability filtering, response transport modes, and cloud/free model integrations in OhMyGame. It covers both the renderer UI components (`src/renderer/models-settings.tsx`, `src/renderer/model-selector.tsx`, `src/renderer/custom-provider-dialog.tsx`) and the daemon persistence layer (`src/daemon/provider-model-settings.ts`).

---

## 1. Models Settings UI & Provider Catalog

The model settings interface allows users to manage built-in and custom model providers, toggle capabilities (language, image, video, 3D, audio), and inspect connection statuses.

```
+-----------------------------------------------------------------+
|                    ModelsSettings Component                     |
|                   [src/renderer/models-settings.tsx]            |
+-----------------------------------------------------------------+
                                |
        +-----------------------+-----------------------+
        | view.page === "providers"                     | view.page === "provider"
        v                                               v
+-------------------------------+             +-------------------------------+
|         ProviderList          |             |       ProviderAuthView        |
|  [src/renderer/models-settings.tsx:88-137]    |                               |
+-------------------------------+             +-------------------------------+
        | polls every 30s & follows events              | manages credentials
        v                                               v
+-------------------------------+             +-------------------------------+
|         listProviders()       |             |   ProviderModels / Auth UI    |
|   [src/renderer/api.ts]       |             |  [src/renderer/provider-models.tsx]
+-------------------------------+             +-------------------------------+
```

* `ModelsSettings`: Acts as a router view container switching between the global `ProviderList` and an individual `ProviderAuthView` [src/renderer/models-settings.tsx:62-86]().
* `ProviderList`: Fetches available providers via `listProviders()` [src/renderer/models-settings.tsx:103](), tracks pending toggles, filters by capabilities (language, image, video, 3d, audio) [src/renderer/models-settings.tsx:66-80](), and synchronizes every 30 seconds or upon window focus [docs/custom-models.md:10-13]().
* `ProviderModels`: Renders individual model lists for a given provider, handling model visibility toggles, defaults, and catalog refreshing [src/renderer/provider-models.tsx:17-82]().

Sources: [src/renderer/models-settings.tsx:1-137](), [src/renderer/provider-models.tsx:1-82](), [docs/custom-models.md:1-31]()

---

## 2. Model Selector & Capability Filtering

The `ModelSelector` component provides a drop-down interface for switching agent models across chat and canvas workflows while handling reasoning levels and categorization.

```
+-----------------------------------------------------------------+
|                        ModelSelector                            |
|               [src/renderer/model-selector.tsx:29-56]           |
+-----------------------------------------------------------------+
        |                                       |
        v                                       v
+-------------------------------+   +-------------------------------+
|         filterModels()        |   |    groupModelsByProvider()    |
|  [src/renderer/model-selector.tsx:44]|  [src/renderer/model-selector.tsx:45]
+-------------------------------+   +-------------------------------+
        |                                       |
        v                                       v
+-------------------------------+   +-------------------------------+
| Matches query against name,   |   | Groups models by provider     |
| provider metadata, and ID     |   | with provider logos           |
+-------------------------------+   +-------------------------------+
```

* `ModelSelector`: Manages open/close states, keyboard accessibility, popover positioning [src/renderer/model-selector.tsx:29-56](), and reason-level clamping (`clampReasoningLevel`) [src/renderer/model-selector.tsx:46]().
* `filterModels`: Searches model names, IDs, and provider titles case-insensitively without disrupting natural ordering [test/model-selector.test.tsx:19-26]().
* `groupModelsByProvider`: Aggregates flat model lists into distinct provider sections for UI rendering [test/model-selector.test.tsx:52-67]().

Sources: [src/renderer/model-selector.tsx:15-56](), [test/model-selector.test.tsx:10-68]()

---

## 3. Custom Provider Dialogs & Model Discovery

Users can integrate external APIs via the custom provider dialog, specifying endpoints, protocols, and discovery options.

```
+-----------------------------------------------------------------+
|                      CustomProviderDialog                       |
|               [src/renderer/custom-provider-dialog.tsx:39-41]   |
+-----------------------------------------------------------------+
                                |
                                v
+-----------------------------------------------------------------+
|                      CustomProviderForm                         |
|               [src/renderer/custom-provider-dialog.tsx:43-74]   |
+-----------------------------------------------------------------+
        |                                               |
        v (Fetch clicked)                               v (Manual addition)
+-------------------------------+             +-------------------------------+
|  discoverCustomProviderModels |             |  emptyModel() / Model Row     |
|  [src/renderer/custom-provider-dialog.tsx:118]|  [src/renderer/custom-provider-dialog.tsx:23]
+-------------------------------+             +-------------------------------+
```

* `CustomProviderDialog` / `CustomProviderForm`: Renders form fields for name, base URL, API protocol (`CUSTOM_MODEL_APIS`), and authentication type [src/renderer/custom-provider-dialog.tsx:16-56]().
* `discoverCustomProviderModels`: Sends a network request with an `AbortSignal` to query endpoint models (`{base}/models`) [src/renderer/custom-provider-dialog.tsx:112-118]() and merges them into selectable rows via `mergeDiscoveredProviderModels` [src/renderer/custom-provider-dialog.tsx:120]().
* Manual Additions: Allows adding model IDs manually when endpoints omit them or require specialized presets (e.g., Meshy, Tripo, Hyper3D) [docs/custom-models.md:15-17]().

Sources: [src/renderer/custom-provider-dialog.tsx:1-293](), [docs/custom-models.md:1-31]()

---

## 4. Daemon Storage & Settings Persistence

Provider configurations, visibility rules, and custom provider registries are persisted by the daemon using structured JSON files.

```
+-----------------------------------------------------------------+
|                  ProviderModelSettingsStore                     |
|              [src/daemon/provider-model-settings.ts:18-34]      |
+-----------------------------------------------------------------+
        |                                               |
        v                                               v
+-------------------------------+             +-------------------------------+
|     model-visibility.json     |             |         models.json           |
| (Disabled, hidden models,     |             | (Pi agent runtime catalog &   |
|  transports, custom registry) |             |  custom model definitions)    |
+-------------------------------+             +-------------------------------+
```

* `ProviderModelSettingsStore`: Manages state loading, validation, and atomic writes for model visibility and custom providers [src/daemon/provider-model-settings.ts:18-71]().
* Data Files:
  * `model-visibility.json`: Stores hidden model lists, disabled provider IDs, responses transports, custom provider definitions, and default media models [src/daemon/provider-model-settings.ts:36-71]().
  * `models.json`: Maintained under the Pi agent directory for coding agent model definitions [src/daemon/provider-model-settings.ts:33]().

Sources: [src/daemon/provider-model-settings.ts:1-102](), [docs/custom-models.md:66-72]()

---

## 5. Responses Transport & Network Handling

The responses transport system controls how requests are routed through compatible gateways.

* `ResponsesTransportMode`: Supports modes such as `auto`, specifying the payload and streaming strategy [src/daemon/provider-model-settings.ts:23]().
* `ProviderResponsesTransport`: Renderer component enabling users to configure the transport mode per provider [src/renderer/responses-transport-settings.tsx]() (tested in [test/responses-transport-settings-ui.test.tsx]()).

Sources: [src/daemon/provider-model-settings.ts:76-89](), [test/i18n-ui.test.tsx:14-16]()

---

## 6. Cloud & Free Models Integration

Cloud-backed models (such as Hyper3D or cloud-managed quotas) integrate alongside API-key connections.

```
+-----------------------------------------------------------------+
|                     Cloud Models & Quotas                       |
|                 [test/cloud-models.test.ts:56-89]               |
+-----------------------------------------------------------------+
        |                                       |
        v                                       v
+-------------------------------+   +-------------------------------+
|      Account Authentication   |   |       API-Key Connection      |
|      (e.g., cloud-token)      |   |       (e.g., hyper3d)         |
+-------------------------------+   +-------------------------------+
        \                                       /
         +-------------------------------------+
                            |
                            v
+-----------------------------------------------------------------+
|                Unified Model Catalog Exposure                   |
|           (/model3d-models/catalog or cloud proxy)              |
+-----------------------------------------------------------------+
```

* Dual-Source Support: Manages both user-account cloud access and direct API keys under persistent capability switches [test/cloud-models.test.ts:56-89]().
* Quota Management: Fetches quota snapshots via `/v1/me/quotas` and validates affordability before executing generation jobs [test/cloud-models.test.ts:33-76]().

Sources: [test/cloud-models.test.ts:1-370](), [src/daemon/cloud-models.ts]()

---

Sources: 
- [src/renderer/models-settings.tsx:1-137]()
- [src/renderer/model-selector.tsx:15-56]()
- [src/renderer/custom-provider-dialog.tsx:30-125]()
- [src/daemon/provider-model-settings.ts:18-71]()
- [src/renderer/provider-models.tsx:17-82]()
- [docs/custom-models.md:1-118]()
- [test/model-selector.test.tsx:10-68]()
- [test/cloud-models.test.ts:56-89]()

---

# Page: Image, Audio & 3D Generation Providers

# Image, Audio & 3D Generation Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/audio-providers.md
- src/daemon/agent-runtimes/codex-image-provider.ts
- src/daemon/hyper3d-provider.ts
- src/daemon/image-models.ts
- src/daemon/meshy-provider.ts
- src/daemon/model3d.ts
- src/daemon/openai-image-routes.ts
- src/daemon/openai-image-settings.ts
- src/daemon/openai-image.ts
- src/daemon/provider-images.ts
- src/daemon/provider-models3d.ts
- src/daemon/tripo-provider.ts
- src/renderer/openai-image-models.tsx
- src/shared/audio.ts
- src/shared/custom-models.ts
- src/shared/generation-config.ts
- src/shared/model3d-operations.ts
- test/asset-canvas-remembered-settings.test.ts
- test/codex-image-canvas.test.ts
- test/codex-image-discovery.test.ts
- test/codex-image-provider-ui.test.tsx
- test/codex-image-provider.test.ts
- test/generation-config.test.ts
- test/meshy-provider.test.ts
- test/model3d-workflows.test.ts
- test/openai-image-models.test.tsx
- test/openai-image.test.ts
- test/provider-images.test.ts

</details>



## Purpose and Scope
This page documents the provider integration layer responsible for media asset generation in OhMyGame. This includes image generation pipelines (OpenAI, OpenRouter, Volcengine Ark Seedream, Codex CLI), 3D model generation and rigging workflows (Meshy, Tripo, Hyper3D), audio synthesis contracts, and generation configuration normalization.

Sources: `src/daemon/provider-images.ts:22-44` [src/daemon/provider-images.ts:22-44](), `src/shared/generation-config.ts:1-14` [src/shared/generation-config.ts:1-14]()

---

## 1. Image Generation Pipeline & Providers

The image generation architecture aggregates multiple remote and local backend providers through a unified `ImageGenerator` interface and `ProviderImages` catalog router.

### Key Classes and Data Flow
- `ProviderImages`: Implements catalog discovery and dispatches generation requests to the active provider implementation based on model refs. Defined in `src/daemon/provider-images.ts:35-67` [src/daemon/provider-images.ts:35-67]().
- `OpenAIImageGenerator`: Drives OpenAI endpoints (`/images/generations` and `/images/edits`) supporting transparent background extraction and alpha verification via `sharp`. Defined in `src/daemon/openai-image.ts:35-121` [src/daemon/openai-image.ts:35-121]().
- `CodexImageProvider`: Integrates local CLI credentials and thread execution servers to produce images via local agent runtimes. Defined in `src/daemon/agent-runtimes/codex-image-provider.ts:51-76` [src/daemon/agent-runtimes/codex-image-provider.ts:51-76]().

```mermaid
graph TD
  UserReq["User Generation Request"] -->|calls| PI["ProviderImages.generate()"]
  PI -->|routes by provider| Router{Provider Type}
  Router -->|openai| OAI["OpenAIImageGenerator"]
  Router -->|codex-cli| CIP["CodexImageProvider"]
  Router -->|volcengine-ark| SDP["Seedream Model API"]
  Router -->|openrouter| ORP["OpenRouter Media Source"]
  
  OAI -->|POST /v1/images/generations| OAPI["OpenAI API"]
  OAI -->|assertTransparentImage()| Sharp["Sharp Alpha Validator"]
  
  subcodes["Code Entity Space"]
  class PI,OAI,CIP ProviderImages;
```
*Figure 1: Image Generation Routing and Pipeline Flow.*
Sources: `src/daemon/provider-images.ts:35-67` [src/daemon/provider-images.ts:35-67](), `src/daemon/openai-image.ts:35-121` [src/daemon/openai-image.ts:35-121](), `src/daemon/agent-runtimes/codex-image-provider.ts:51-76` [src/daemon/agent-runtimes/codex-image-provider.ts:51-76]()

### Transparency Assertion
When `transparentBackground` is requested, `assertTransparentImage` validates that the returned buffer contains genuine alpha channels rather than a rendered opaque backdrop:
```typescript
export async function assertTransparentImage(bytes: Buffer): Promise<void> {
  const metadata = await sharp(bytes).metadata().catch(() => undefined);
  if (!metadata?.hasAlpha) throw new ImageGenerationError("The image model did not return a transparent image", 502);
  const { data } = await sharp(bytes).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
  for (let index = 3; index < data.length; index += 4)
    if (data[index] !== 255) return;
  throw new ImageGenerationError("The image model returned an opaque background instead of transparency", 502);
}
```
Sources: `src/daemon/openai-image.ts:124-131` [src/daemon/openai-image.ts:124-131]()

---

## 2. 3D Generation Providers & Operations

The 3D generation layer handles text-to-3D, image-to-3D, multi-image-to-3D, rigging, and skeleton animation batching.

### Supported Providers
- **MeshyProvider**: Integrates Meshy OpenAPI v1/v2 endpoints for smart-topology 3D generation, text refinement stages, character rigging, and chunked animation baking (`animate()`). Defined in `src/daemon/meshy-provider.ts:18-64` [src/daemon/meshy-provider.ts:18-64]().
- **TripoProvider**: Manages Tripo 3D pipelines, file token uploads, and task polling (`src/daemon/tripo-provider.ts` [src/daemon/tripo-provider.ts:1-1]() via `test/model3d-workflows.test.ts:11` [test/model3d-workflows.test.ts:11]()).
- **Hyper3DProvider**: Drives Rodin/Hyper3D subscription tasks and polling (`src/daemon/hyper3d-provider.ts` [src/daemon/hyper3d-provider.ts:1-1]() via `test/model3d-workflows.test.ts:12` [test/model3d-workflows.test.ts:12]()).

```mermaid
graph TD
  Input["Model3DGenerationInput"] --> MP["MeshyProvider.generate()"]
  MP --> Submit["Submit Task POST /image-to-3d"]
  Submit --> Poll["Poll Task Status Interval"]
  Poll -->|SUCCEEDED| Download["Download GLB Model"]
  Download --> Output["Generated3DModel"]
  
  AnimateInput["Model3DAnimationInput"] --> Rig["MeshyProvider.#rig()"]
  Rig --> Batch["Chunks Animation Actions (Max 10/req)"]
  Batch --> Merge["mergeAnimationClips()"]
  Merge --> FinalAnim["Animated GLB Result"]
  
  class MP MeshyProvider;
```
*Figure 2: Meshy 3D Generation & Animation Pipeline.*
Sources: `src/daemon/meshy-provider.ts:18-64` [src/daemon/meshy-provider.ts:18-64](), `src/daemon/meshy-provider.ts:66-88` [src/daemon/meshy-provider.ts:66-88]()

### Generation Configuration Normalization
The helper `normalizeModel3DConfig` resolves target polycount bounds, texture enablement, and PBR properties against model-specific capabilities:
```typescript
export function normalizeModel3DConfig(value: Partial<Model3DGenerationConfig> | undefined, model?: Model3DModel, operation: Model3DOperation = "image"): Model3DGenerationConfig {
  const texture = model?.supportsTexture === false ? false : value?.texture ?? model?.defaults?.texture ?? DEFAULT_MODEL_3D_CONFIG.texture;
  const selected = model ?? resolveModel3D(value?.model);
  const protocol = selected?.protocol ?? (value?.model?.id === MODEL3D_CONNECTION_ID && isNative3DProvider(value.model.provider) ? value.model.provider : undefined);
  const polycount = operation === "remesh" ? remeshPolycount(protocol) : selected?.polycount ?? (value?.model
    ? { min: 100, max: MODEL_3D_MAX_POLYCOUNT, default: DEFAULT_MODEL_3D.polycount.default } : DEFAULT_MODEL_3D.polycount);
  const targetPolycount = value?.targetPolycount;
  return {
    ...(value?.model ? { model: value.model } : {}),
    targetPolycount: Number.isInteger(targetPolycount) && targetPolycount! >= polycount.min && targetPolycount! <= polycount.max ? targetPolycount! : polycount.default,
    texture,
    pbr: texture && model?.supportsPbr !== false ? value?.pbr ?? model?.defaults?.pbr ?? DEFAULT_MODEL_3D_CONFIG.pbr : false,
  };
}
```
Sources: `src/shared/generation-config.ts:53-66` [src/shared/generation-config.ts:53-66]()

---

## 3. Audio Generation Providers & Contracts

Audio generation contracts define operations for speech synthesis, multi-speaker dialogue, sound effects, music generation, and audio scenes.

### Request Types & Audio Models
Audio requests are typed unions handled by backend speech and audio models:
- `SpeechAudioRequest`: Synthesizes single-stream text input with voice settings (`src/shared/audio.ts:66-70` [src/shared/audio.ts:66-70]()).
- `DialogueAudioRequest`: Manages multi-turn speaker lists (`src/shared/audio.ts:72-82` [src/shared/audio.ts:72-82]()).
- `SoundEffectAudioRequest` / `MusicAudioRequest`: Handles prompt-based audio asset generation (`src/shared/audio.ts:84-103` [src/shared/audio.ts:84-103]()).

| Audio Operation | Interface Target | Capabilities |
| :--- | :--- | :--- |
| `speech` | `SpeechAudioRequest` | Voice IDs, speed, pitch, SSML, pronunciation |
| `dialogue` | `DialogueAudioRequest` | Multiple speakers, voice mapping per turn |
| `sound-effect` | `SoundEffectAudioRequest` | Duration, looping, negative prompts |
| `music` | `MusicAudioRequest` | Instrumental toggle, lyrics, duration |
| `audio-scene` | `SceneAudioRequest` | Environmental soundscapes |

Sources: `src/shared/audio.ts:4-10` [src/shared/audio.ts:4-10](), `src/shared/audio.ts:66-117` [src/shared/audio.ts:66-117]()

---

# Page: Canvas Workspaces

# Canvas Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/canvas-agent.md
- src/daemon/canvas-workspace.ts
- src/renderer/asset-canvas-clipboard.ts
- src/renderer/asset-canvas-workspace.tsx
- src/shared/asset-canvas-schema.ts
- src/shared/asset-canvas.ts
- src/shared/canvas-chains.ts
- test/asset-canvas-clipboard.test.ts
- test/asset-canvas-serialize.test.ts
- test/canvas-alt-drag-duplicate.test.tsx
- test/canvas-node-references.test.ts
- test/game-design.test.ts
- test/plugin-canvas.test.ts

</details>



This page provides a high-level architectural overview of the Canvas Workspaces subsystem in OhMyGame (`ohmygame`). Canvas workspaces comprise Design and Asset Canvases, interactive React Flow node graphs, schema validation engines, media pipelines, and synchronization between the Electron renderer and the Fastify daemon. 

For deep technical details, refer to the child pages linked throughout this document.

Sources: `src/daemon/canvas-workspace.ts:40-58` [src/daemon/canvas-workspace.ts:40-58](), `src/renderer/asset-canvas-workspace.tsx:1-129` [src/renderer/asset-canvas-workspace.tsx:1-129]()

---

## Architecture & System Overview

The canvas subsystem coordinates local file persistence under `canvas/`, atomic daemon locking via `withCanvasLock`, rigorous JSON schema validation, and stateful React Flow UI rendering.

Diagram: Canvas Data & Daemon Persistence Architecture
```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
        A["Workspace Board Storage"]
        B["Asset Manifest & References"]
        C["Schema Validation"]
        D["Daemon Canvas Store"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        E["CanvasStore (src/daemon/canvas-workspace.ts)"]
        F["withCanvasLock (src/daemon/canvas-workspace.ts:32-37)"]
        G["validateAssetCanvasDocument (src/shared/asset-canvas.ts:77-137)"]
        H["CanvasBoardStorage (src/renderer/asset-canvas-workspace.tsx)"]
    end

    A --> E
    B --> E
    C --> G
    D --> F
    E --> F
    G --> E
```
Sources: `src/daemon/canvas-workspace.ts:30-37` [src/daemon/canvas-workspace.ts:30-37](), `src/shared/asset-canvas.ts:77-137` [src/shared/asset-canvas.ts:77-137]()

---

## 5.1 Canvas Data Model & Daemon Store

The `canvas/` directory structure organizes boards, markdown documents, tabular data, asset manifests (`assets.json`), and editor viewports. The Fastify daemon manages concurrent modifications through asynchronous locking in `withCanvasLock`, monitors staleness via upstream references in `staleCanvasNodes`, and validates structural integrity using `validateAssetCanvasDocument`.

For comprehensive details on directory layouts, locking, and routes, see [Canvas Data Model & Daemon Store](#5.1).

Sources: `src/daemon/canvas-workspace.ts:40-58` [src/daemon/canvas-workspace.ts:40-58](), `src/shared/canvas-chains.ts:113-124` [src/shared/canvas-chains.ts:113-124]()

---

## 5.2 Canvas Editor UI & Node Types

The interactive canvas editor is built upon React Flow and supports a diverse set of specialized node types including text, documents, images, videos, 3D models, audio, and custom plugin nodes. It incorporates advanced editor features such as clipboard management, multi-node grouping, programmatic resizing via `CanvasNodeResizer`, and spatial alignment.

For comprehensive details on editor components, viewport controls, and node types, see [Canvas Editor UI & Node Types](#5.2).

Sources: `src/renderer/asset-canvas-workspace.tsx:1-129` [src/renderer/asset-canvas-workspace.tsx:1-129](), `src/shared/asset-canvas-schema.ts:19-37` [src/shared/asset-canvas-schema.ts:19-37]()

---

## 5.3 Canvas Templates & Pixel Workflows

Pixel art workflows and templates empower users to quickly bootstrap character sprites, creatures, environments, and animations. Templates apply specific pixel density presets (`coarse`, `classic`, `detailed`), structured prompt guidelines, and material style settings to maintain consistency across generation runs.

For detailed template guides and pixel workflow documentation, see [Canvas Templates & Pixel Workflows](#5.3).

Sources: `docs/canvas-agent.md:14-86` [docs/canvas-agent.md:14-86](), `src/shared/asset-canvas.ts:16-16` [src/shared/asset-canvas.ts:16-16]()

---

## 5.4 Asset Library & Media Editing

The asset library browser provides centralized asset management, workspace-relative URL resolution, model previews, and filtering tools. It also integrates media editing tools such as video trimming (`VideoTrimmer`) to refine generated assets before incorporating them into game projects.

For full details on asset browsers and media editing workflows, see [Asset Library & Media Editing](#5.4).

Sources: `src/renderer/asset-canvas-workspace.tsx:96-121` [src/renderer/asset-canvas-workspace.tsx:96-121]()

---

## Graph Execution & Staleness Pipelines

Canvas nodes interact through data dependencies and reference pointers. The daemon evaluates execution chains and determines which nodes are stale whenever upstream outputs change.

Diagram: Canvas Chain Execution & Staleness Pipeline
```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space"]
        W["Node Source Dependencies"]
        X["Chain Execution Count"]
        Y["Staleness Detection"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        Z["canvasNodeSourceIds (src/shared/canvas-chains.ts:7-17)"]
        AA["canvasChainRuns (src/shared/canvas-chains.ts:79-82)"]
        AB["staleCanvasNodes (src/shared/canvas-chains.ts:113-124)"]
        AC["canvasUpstreamKeys (src/shared/canvas-chains.ts:47-53)"]
    end

    W --> Z
    X --> AA
    Y --> AB
    AB --> AC
```
Sources: `src/shared/canvas-chains.ts:7-124` [src/shared/canvas-chains.ts:7-124]()

---

# Page: Canvas Data Model & Daemon Store

# Canvas Data Model & Daemon Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/canvas-agent.md
- src/daemon/canvas-routes.ts
- src/daemon/canvas-workspace.ts
- src/renderer/asset-canvas-clipboard.ts
- src/renderer/asset-canvas-workspace.tsx
- src/renderer/canvas-alignment.ts
- src/renderer/canvas-api.ts
- src/renderer/canvas-board-storage.ts
- src/renderer/canvas-document-node.tsx
- src/renderer/canvas-table-node.tsx
- src/renderer/game-design.css
- src/renderer/node-workbench.tsx
- src/shared/asset-canvas-schema.ts
- src/shared/asset-canvas.ts
- src/shared/canvas-chains.ts
- src/shared/canvas-workspace.ts
- test/asset-canvas-clipboard.test.ts
- test/asset-canvas-serialize.test.ts
- test/canvas-alignment.test.ts
- test/canvas-alt-drag-duplicate.test.tsx
- test/canvas-board-storage.test.ts
- test/canvas-node-references.test.ts
- test/canvas-node-type-merge.test.ts
- test/canvas-panel-selection.test.tsx
- test/canvas-table-node.test.tsx
- test/editor-canvas.test.ts
- test/game-design.test.ts
- test/plugin-canvas.test.ts

</details>



## Purpose and Scope
This page details the implementation of the canvas subsystem within OhMyGame, focusing on the file system layout under `canvas/`, the data models for boards, documents, and tables, schema validation rules, execution chain dependency tracking, staleness detection, concurrency control via `CanvasStore` locking, and the underlying daemon routes.

---

## 1. Canvas Directory Layout (`canvas/`)

Design and Asset Canvas instances share a file-system workspace layout anchored at the project's `canvas/` directory [docs/canvas-agent.md:3-4](). The daemon treats these files as the source of truth for all design boards, asset pipelines, markdown documentation, and relational tables.

```text
canvas/
  AGENTS.md
  README.md
  index.json
  boards/<board-id>.json
  documents/<document-id>.md
  tables/<table-id>.json
  assets.json
  editor/<board-id>.json
  schemas/{index,board,layout,assets,table}.schema.json
  jobs.json
```
- `index.json`: Registers all workspace boards, markdown documents, optional tables, and the main project document [docs/canvas-agent.md:45]().
- `boards/<board-id>.json`: Contains nodes, types, node contents, titles, descriptions, and structural references [docs/canvas-agent.md:46]().
- `documents/<document-id>.md`: Stores the markdown source bodies for document nodes [docs/canvas-agent.md:46]().
- `tables/<table-id>.json`: Stores relational table data rows and columns [docs/canvas-agent.md:46]().
- `editor/<board-id>.json`: Tracks viewport positions, zoom factors, and node/group dimensions (`width` and `height`) separately from content semantics [docs/canvas-agent.md:49]().
- `assets.json`: Maps asset identifiers to workspace-relative paths, metadata, and generation prompts [docs/canvas-agent.md:51]().

Sources: `docs/canvas-agent.md:94-107()`, `src/shared/canvas-workspace.ts:15-30()`

---

## 2. Data Model & Schema Validation

Canvas documents are structured objects representing graph-based nodes and edges. The core board schema is validated using TypeBox and AJV validators embedded in the daemon and shared contract packages.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Board[""Canvas Board Document""]
        NL_Schema[""Schema Validation Rules""]
    end
    subgraph "CodeEntitySpace"
        CE_Doc[""AssetCanvasDocument (src/shared/asset-canvas.ts)""]
        CE_Val[""validateAssetCanvasDocument (src/shared/asset-canvas.ts)""]
        CE_Schema[""CANVAS_BOARD_SCHEMA (src/shared/canvas-workspace.ts)""]
    end
    NL_Board --> CE_Doc
    NL_Schema --> CE_Val
    CE_Doc --> CE_Val
    CE_Val --> CE_Schema
```

Sources: `src/shared/asset-canvas.ts:77-110()`, `src/shared/asset-canvas-schema.ts:19-37()`, `src/shared/canvas-workspace.ts:32-38()`

### Validation Rules and Constraints
- **Node ID Uniqueness:** Board nodes must maintain strictly unique IDs across the entire document [src/shared/asset-canvas.ts:78-82]().
- **Layout Synchronization:** Every node present in `document.nodes` must have a corresponding entry in `document.editorLayout.nodes` [src/shared/asset-canvas.ts:83-86]().
- **Size Restrictions:** Content nodes (text, document, table, group) permit explicit sizing (`width`, `height`), whereas media and generation nodes size dynamically to their content [src/shared/asset-canvas-schema.ts:29-30]().
- **Group Hierarchy:** Group nodes require `parentId` pointers that cannot form circular references. Group frames must explicitly declare width and height values [src/shared/asset-canvas.ts:101-110(), docs/canvas-agent.md:116-118]().

Sources: `src/shared/asset-canvas.ts:77-143()`, `src/shared/asset-canvas-schema.ts:19-122()`

---

## 3. Execution Chains, Dependencies & Staleness

Canvas node relations are established implicitly via reference properties (`promptSource`, `images`, `references`, `source`, and plugin inputs) rather than explicit geometric edge lists [docs/canvas-agent.md:53]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Dep[""Node Upstream Dependencies""]
        NL_Stale[""Staleness and Invalidation""]
    end
    subgraph "CodeEntitySpace"
        CE_Sources[""canvasNodeSourceIds (src/shared/canvas-chains.ts)""]
        CE_Upstream[""canvasUpstreamKeys (src/shared/canvas-chains.ts)""]
        CE_Stale[""staleCanvasNodes (src/shared/canvas-chains.ts)""]
        CE_Down[""canvasDownstream (src/shared/canvas-chains.ts)""]
    end
    NL_Dep --> CE_Sources
    CE_Sources --> CE_Upstream
    NL_Stale --> CE_Stale
    CE_Stale --> CE_Down
```

Sources: `src/shared/canvas-chains.ts:7-124()`, `test/plugin-canvas.test.ts:13-14()`

### Key Functions
- `canvasNodeSourceIds(node)`: Extracts all unique upstream source node IDs referenced by a given node [src/shared/canvas-chains.ts:7-17]().
- `canvasOutputKey(node, markdown)`: Computes a content-hashed string key representing a node's current output (asset ID or text hash) [src/shared/canvas-chains.ts:36-44]().
- `canvasUpstreamKeys(nodes, node, markdown)`: Maps all dependency source IDs to their respective output keys at execution time [src/shared/canvas-chains.ts:47-53]().
- `staleCanvasNodes(nodes, upstream, markdown)`: Identifies nodes whose upstream dependencies have mutated, been removed, or been added since the node's last successful execution, recursively marking downstream consumer nodes as stale [src/shared/canvas-chains.ts:113-124]().

Sources: `src/shared/canvas-chains.ts:7-124()`

---

## 4. CanvasStore & Concurrency Locking

To prevent race conditions during concurrent modifications by the agent daemon and renderer UI, the backend uses workspace-level asynchronous mutex locks via `withCanvasLock`.

```typescript
const locks = new Map<string, Promise<unknown>>();
export function withCanvasLock<T>(workspace: string, operation: () => Promise<T>): Promise<T> {
  const result = (locks.get(workspace) ?? Promise.resolve()).catch(() => {}).then(operation);
  locks.set(workspace, result);
  void result.finally(() => { if (locks.get(workspace) === result) locks.delete(workspace); }).catch(() => {});
  return result;
}
```

- **Atomic Writes:** File persistence writes to temporary paths before atomically renaming them into place (`writeAtomic`, `writeJson`) [src/daemon/canvas-workspace.ts:25]().
- **Revision Tracking:** Board and workspace requests accept an optional `knownRevision` parameter. If disk contents match, the daemon responds with HTTP `204 No Content` to optimize network overhead [docs/canvas-agent.md:5-7]().

Sources: `src/daemon/canvas-workspace.ts:30-37()`, `test/game-design.test.ts:48-69()`

---

## 5. Canvas REST & SSE Routes

The Fastify daemon exposes REST endpoints and Server-Sent Events (SSE) subscriptions for workspace synchronization under `/projects/:projectId/canvas`.

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/projects/:projectId/canvas/workspace` | `GET` | Fetches workspace index, documents, tables, and asset catalogs. |
| `/projects/:projectId/canvas/boards/:boardId` | `GET` | Retrieves board nodes, edges, layout, and revision hash. |
| `/projects/:projectId/canvas/boards/:boardId` | `PUT` | Atomically updates board state with revision verification. |
| `/projects/:projectId/canvas/jobs` | `GET` | Inspects background generation job statuses. |

- **SSE Live Sync:** The daemon tracks file-system modifications via `createCanvasWatches`, notifying active renderer clients of workspace, board, or job mutations in real-time [test/game-design.test.ts:48-69(), src/shared/canvas-workspace.ts:12()].

Sources: `src/daemon/canvas-routes.ts()`, `src/daemon/canvas-workspace.ts:25-26()`, `test/game-design.test.ts:48-69()`

---

# Page: Canvas Editor UI & Node Types

# Canvas Editor UI & Node Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/3d-providers.md
- src/renderer/asset-browser.tsx
- src/renderer/asset-canvas-flow.tsx
- src/renderer/asset-canvas-nodes.tsx
- src/renderer/canvas-groups.ts
- src/renderer/canvas-plugin-node.tsx
- src/renderer/editor-canvas.tsx
- src/renderer/library.tsx
- src/renderer/model-preview.tsx
- src/renderer/use-canvas-documents.ts
- src/renderer/use-seen-on-screen.ts
- src/renderer/use-workspace-asset-url.ts
- test/canvas-groups.test.ts
- test/canvas-media-tools.test.tsx
- test/editor-canvas-viewport.test.tsx
- test/editor-conflicts.test.tsx
- test/model-preview.test.tsx

</details>



This page details the implementation of the React Flow canvas editor, node components, viewport management, alignment guides, plugin nodes, and 3D preview throttling within the renderer package.

---

## 1. Editor Canvas Viewport & Interaction Model

The shared canvas UI is encapsulated by `EditorCanvas`, which wraps `@xyflow/react` to provide pan/zoom mechanics, grid snapping, alignment guide calculations during dragging, and view-state synchronization [src/renderer/editor-canvas.tsx:70-74]().

### Interaction Modes & Viewport Readiness
`EditorCanvas` supports two distinct interaction modes controlled by `mode`: `"pointer"` (node selection and dragging enabled) and `"pan"` (viewport navigation enabled) [src/renderer/editor-canvas.tsx:35](). Spacebar-driven panning is handled via `useSpacePan` [src/renderer/editor-canvas.tsx:105]().

To prevent flash-of-unstyled-content (FOUC) and abrupt layout shifts before saved viewports or initial fits are applied, the canvas defaults to `opacity: 0` and `pointerEvents: none` until `viewportReady` becomes true [src/renderer/editor-canvas.tsx:99-102]().

```mermaid
graph TD
    "User Action" -->|"Drag Node"| A["EditorCanvas onNodeDragStart" [src/renderer/editor-canvas.tsx:155-159]]
    A --> B["measureAlignmentFrames" [src/renderer/editor-canvas.tsx:104]]
    B --> C["EditorCanvas onNodeDrag" [src/renderer/editor-canvas.tsx:160-172]]
    C --> D["findCanvasAlignmentGuides" [src/renderer/editor-canvas.tsx:171]]
    D --> E["Set Alignment Guides State" [src/renderer/editor-canvas.tsx:157]]
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Sources: [src/renderer/editor-canvas.tsx:75-178](), [src/renderer/editor-canvas.tsx:21-26]()*

---

## 2. Core Node Components & Data Contracts

Nodes inside the canvas are typed via `AssetCanvasFlowNode`, mapping to specific `AssetCanvasNodeType` definitions with underlying `AssetCanvasFlowData` payloads [src/renderer/asset-canvas-flow.tsx:113]().

### Data Types & Runtimes
The data shape governs node settings, media states, and runtime interaction handles:

```mermaid
graph TD
    subgraph "Data Contracts Space"
        N["AssetCanvasFlowNode" [src/renderer/asset-canvas-flow.tsx:113]] --> D["AssetCanvasFlowData" [src/renderer/asset-canvas-flow.tsx:29-112]]
        D --> RT["ImageNodeRuntime / TextNodeRuntime / PluginNodeRuntime" [src/renderer/asset-canvas-flow.tsx:101-111]]
    end
    subgraph "Component Implementation Space"
        D --> TN["TextNode" [src/renderer/asset-canvas-nodes.tsx:46]]
        D --> PN["PluginNode" [src/renderer/canvas-plugin-node.tsx:16]]
    end
    
    style N fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style RT fill:none,stroke:#000,stroke-width:1px
    style TN fill:none,stroke:#000,stroke-width:1px
    style PN fill:none,stroke:#000,stroke-width:1px
```
*Sources: [src/renderer/asset-canvas-flow.tsx:29-113](), [src/renderer/asset-canvas-nodes.tsx:46-78](), [src/renderer/canvas-plugin-node.tsx:16-32]()*

### History Serialization
Board states are serialized and hashed for history checkpoints and conflict tracking via `canvasHistoryKey`, which standardizes viewport state, nodes, and edges while sorting object keys recursively [src/renderer/asset-canvas-nodes.tsx:41-44]().

---

## 3. Plugin Nodes & Dynamic Extension IO

`PluginNode` components allow custom plugins to inject executable nodes into the canvas pipeline [src/renderer/canvas-plugin-node.tsx:16-18]. 

### Execution and Parameters
Each plugin node renders a dynamic set of inputs mapped to target handles (`CanvasPort`) and a single source output (`OUTPUT_HANDLE`) [src/renderer/canvas-plugin-node.tsx:34-60]. Parameters are configured via a property schema validated through `canvasNodeParamValue` [src/renderer/canvas-plugin-node.tsx:10]().

| Parameter Type | Component Rendered | Validation / Constraints |
| --- | --- | --- |
| `boolean` | HTML Checkbox (`type="checkbox"`) | Evaluates `value === true` [src/renderer/canvas-plugin-node.tsx:68]() |
| `select` | HTML Select (`<select>`) | Mapped via `param.options` [src/renderer/canvas-plugin-node.tsx:69-71]() |
| `number` | HTML Number Input (`type="number"`) | Bounded by `param.minimum` and `param.maximum` [src/renderer/canvas-plugin-node.tsx:72]() |
| `text` | HTML Text Input (`type="text"`) | Capped at `maxLength={4000}` [src/renderer/canvas-plugin-node.tsx:73]() |

*Sources: [src/renderer/canvas-plugin-node.tsx:61-75]()*

---

## 4. 3D Model Previews & GPU Load Throttling

Because 3D models parse and initialize contexts on the main thread via `@google/model-viewer`, rendering many models simultaneously can stall the renderer window [src/renderer/model-preview.tsx:27-30]().

### Concurrency Queue (`takeModelLoadTurn`)
To protect performance, `ModelPreview` enforces an active load quota (`MODEL_LOADS_AT_ONCE = 2`), queueing incoming model renderers until active instances drop below the threshold [src/renderer/model-preview.tsx:30-45]().

```mermaid
graph TD
    A["Model enters viewport / mounts" [src/renderer/model-preview.tsx:86]] --> B{"modelLoads < MODEL_LOADS_AT_ONCE" [src/renderer/model-preview.tsx:38]}
    B -->|Yes| C["Begin Loading Immediately" [src/renderer/model-preview.tsx:37]]
    B -->|No| D["Push to waitingModels Queue" [src/renderer/model-preview.tsx:39]]
    C --> E["Load GLB & Bind GPU Context" [src/renderer/model-preview.tsx:94]]
    E --> F["Trigger endTurn callback on load/error" [src/renderer/model-preview.tsx:99]]
    F --> G["Shift next waiting model from queue" [src/renderer/model-preview.tsx:42]]
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Sources: [src/renderer/model-preview.tsx:30-45](), [src/renderer/model-preview.tsx:85-90]()*

---

# Page: Canvas Templates & Pixel Workflows

# Canvas Templates & Pixel Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/renderer/asset-canvas-effect-examples.ts
- src/renderer/asset-canvas-effect-presets.ts
- src/renderer/asset-canvas-pixel-examples.ts
- src/renderer/asset-canvas-pixel-preset-dialog.tsx
- src/renderer/asset-canvas-pixel-workflows.ts
- src/renderer/asset-canvas-template-guide.tsx
- src/renderer/asset-canvas-templates.ts
- src/renderer/pixel-template-density-dialog.tsx
- src/shared/canvas-image-presets.ts
- src/shared/canvas-pixel-prompts.ts
- src/shared/canvas-pixel-style.ts
- test/asset-canvas-template-guide.test.tsx
- test/asset-canvas-template-project.test.ts
- test/asset-canvas-templates.test.ts
- test/canvas-media-routes.test.ts
- test/home-explore.test.tsx

</details>



## Purpose and Scope
This page details the implementation of pixel art templates, density presets, prompt generation systems, effect animations, and template workflow guides within the asset canvas architecture. It documents how natural language requests and asset classifications bridge to code entities like `PixelArtLevel` [src/shared/canvas-pixel-style.ts:19-20] and `PixelAssetPresetId` [src/renderer/asset-canvas-pixel-workflows.ts:25-26], driving node graph generation on canvas boards.

---

## 1. Pixel Art Density Architecture
The pixel art style system defines discrete rendering tiers via `PixelArtLevel` (`coarse`, `classic`, `detailed`) [src/shared/canvas-pixel-style.ts:19-20]. These tiers dictate logical resolutions, color depth constraints, and structural simplification rules applied during prompt generation.

```mermaid
graph TD
    A["UserSelection"] --> B["PixelTemplateDensityDialog"]
    B --> C["PixelArtLevel: coarse"]
    B --> D["PixelArtLevel: classic"]
    B --> E["PixelArtLevel: detailed"]
    C --> F["PIXEL_ART_LEVEL_SETTINGS.coarse"]
    D --> G["PIXEL_ART_LEVEL_SETTINGS.classic"]
    E --> H["PIXEL_ART_LEVEL_SETTINGS.detailed"]
    F --> I["Sprite:32x32 Colors:8"]
    G --> J["Sprite:64x64 Colors:16"]
    H --> K["Sprite:192x192 Colors:48"]

    sub: "Natural Language Space to Code Entity Space"
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `src/shared/canvas-pixel-style.ts:19-64`, `src/renderer/pixel-template-density-dialog.tsx:27-98`*

Each level configures specific structural requirements via `PIXEL_ART_LEVEL_SETTINGS`:
- **Coarse**: Uses 32×32 logical sprite constraints, oversized pixels, and strict color budgets (8 colors) [src/shared/canvas-pixel-style.ts:37-44].
- **Classic**: Targets a 64×64 16-bit grid with 16 colors and compact clusters [src/shared/canvas-pixel-style.ts:45-52].
- **Detailed**: Targets 192×192 logical resolution with 48 colors, preserving nuanced lighting, material volume, and secondary motion detail [src/shared/canvas-pixel-style.ts:53-60].

Sources: `src/shared/canvas-pixel-style.ts:1-64`, `src/renderer/pixel-template-density-dialog.tsx:1-98`

---

## 2. Preset Categories & Workflows
Pixel asset templates are organized into functional categories via `pixelAssetPresetCatalog()` [src/renderer/asset-canvas-pixel-workflows.ts:94-115]. The catalog groups presets into characters, animation, terrain, objects, creatures, scenes, and skins [src/renderer/asset-canvas-pixel-workflows.ts:61-92].

```mermaid
graph TD
    A["pixelAssetPresetCatalog"] --> B["PRESET_CATEGORIES"]
    B --> C["characters: character-sheet, rpg-character, multi-angle, portrait"]
    B --> D["animation: action:idle, action:walk, continuous-sequence"]
    B --> E["terrain: terrain, tileset, building"]
    B --> F["skins: quick-reskin"]
    C --> G["pixelAssetPreset()"]
    D --> G
    E --> G
    F --> G

    sub: "Workflow Graph Generation"
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `src/renderer/asset-canvas-pixel-workflows.ts:61-115`, `src/renderer/asset-canvas-pixel-workflows.ts:156-171`*

When a user initializes a template project via `createPixelAssetTemplateProject()`, the system builds a container group node and links reference images to generative nodes [test/asset-canvas-template-project.test.ts:43-70]. For example, the `quick-reskin` workflow instantiates a three-node graph connecting a person image reference and a clothing reference to a final image generation node [test/asset-canvas-templates.test.ts:84-105].

Sources: `src/renderer/asset-canvas-pixel-workflows.ts:1-217`, `test/asset-canvas-template-project.test.ts:1-110`

---

## 3. Prompt Engineering & Material Styles
The prompt generation pipeline translates user descriptions and image presets into structured instructions enriched with global pixel requirements (`GLOBAL_PIXEL_ART_STYLE_REQUIREMENTS`) [src/shared/canvas-pixel-style.ts:1-17].

```mermaid
graph TD
    A["canvasImagePresetPrompt"] --> B{"Preset Check"}
    B -->|free| C["Return Raw Subject"]
    B -->|character-sheet| D["characterAssetPrompt()"]
    B -->|quick-reskin| E["QUICK_RESKIN_DEFAULT_PROMPT"]
    B -->|PIXEL_MATERIAL_PROMPTS| F["pixelPromptWithRequest()"]
    D --> G["withCharacterPixelArtLevel()"]
    E --> H["withPixelArtLevel()"]
    F --> H

    sub: "Prompt Construction Pipeline"
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `src/shared/canvas-image-presets.ts:71-111`, `src/shared/canvas-pixel-prompts.ts:1-11`*

The function `canvasImagePresetPrompt()` handles branching logic for preset-driven prompt assembly [src/shared/canvas-image-presets.ts:71-111]. If the preset matches a pixel material style (such as `monster`, `tileset`, or `prop`), it merges `PIXEL_MATERIAL_PROMPTS` with grid dimensions and style guidelines [src/shared/canvas-image-presets.ts:89-106].

Sources: `src/shared/canvas-image-presets.ts:1-111`, `src/shared/canvas-pixel-prompts.ts:1-139`

---

## 4. Effect Animation & Sprite Sheets
The Effect Library manages sprite sheet generation for animations like fire impacts, ice bursts, and electric orbs [src/renderer/asset-canvas-templates.ts:21-131]. Unlike frame-by-frame GIFs, the library generates complete multi-column/multi-row sprite sheets [src/renderer/asset-canvas-templates.ts:21-26].

- **EffectSpriteSheetInput**: Defines the schema for name, prompt, and frame plan (`framePlan`) [src/renderer/asset-canvas-templates.ts:22-26].
- **Aspect Ratios**: Presets validate against strict aspect ratios such as `4:3`, `3:4`, or `21:9` depending on the sprite sheet layout [test/asset-canvas-templates.test.ts:32-38].

Sources: `src/renderer/asset-canvas-templates.ts:1-131`, `test/asset-canvas-templates.test.ts:1-47`

---

## 5. Template Projects & UI Dialogs
UI components manage the selection of pixel template categories and density settings prior to board instantiation [src/renderer/pixel-template-density-dialog.tsx:27-98].

- **`PixelTemplateDensityDialog`**: Renders radio groups for `coarse`, `classic`, and `detailed` tiers, persisting the user's choice to `localStorage` under `ohmygame.pixelTemplateLevel` [src/renderer/pixel-template-density-dialog.tsx:9-14, 78-90].
- **`AssetCanvasPixelPresetDialog`**: Provides a searchable browser interface allowing developers to inspect categories, preset descriptions, and preview thumbnails across different pixel densities [src/renderer/asset-canvas-pixel-preset-dialog.tsx:18-115].

Sources: `src/renderer/pixel-template-density-dialog.tsx:1-98`, `src/renderer/asset-canvas-pixel-preset-dialog.tsx:1-145`

---

# Page: Asset Library & Media Editing

# Asset Library & Media Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/video-trimming.md
- src/daemon/agent-runtimes/codex-images.ts
- src/daemon/asset-library.ts
- src/daemon/canvas-assets.ts
- src/daemon/media-dimensions.ts
- src/renderer/library-assets.ts
- src/renderer/library-filters.tsx
- src/renderer/library.css
- src/renderer/ui/chip.css
- src/renderer/ui/chip.tsx
- src/renderer/video-trim-editor.tsx
- src/renderer/video-trimmer.tsx
- test/codex-images.test.ts
- test/library.test.ts
- test/media-dimensions.test.ts
- test/node-workbench.test.tsx
- test/video-trim-editor.test.tsx

</details>



## Purpose and Scope
This page details the implementation of the Asset Library, media dimension extraction, workspace integration, filtering systems, and browser-based video trimming within OhMyGame. The system coordinates durable storage of generated and imported media assets (images, audio, 3D models, and videos) across the daemon backend and the renderer UI.

---

## 1. Daemon Asset Library & Storage Architecture

The asset library is managed by the `AssetLibrary` class located in `[src/daemon/asset-library.ts:34-44]()`. It handles persistence of media metadata inside `library/assets.json` and stores binary content flat under `library/files/`.

### Key Class Methods
- `load()`: Initializes the files directory and reads/validates metadata, backfilling missing media dimensions sequentially to avoid exhausting file handles [src/daemon/asset-library.ts:46-61]().
- `add()` / `addFile()`: Writes raw byte buffers or copies source files into staging temporary files (`*.tmp`), computes validation criteria via `workspaceMediaInfo()`, and renames them atomically to target UUID paths [src/daemon/asset-library.ts:71-121]().
- `content()`: Retrieves a library asset along with its absolute disk path [src/daemon/asset-library.ts:123-134]().
- `rename()` / `save()` / `delete()`: Modifies asset states, managing metadata writes and reference pruning [src/daemon/asset-library.ts:136-171]().

```mermaid
graph TD
  Client["Renderer Client / Agent Runtime"] -->|"addFile() / add()"| AssetLibrary["AssetLibrary (src/daemon/asset-library.ts)"]
  AssetLibrary -->|"workspaceMediaInfo()"| MediaCheck["Validate Media Type"]
  MediaCheck -->|"Write .tmp"| FilesDir["library/files/"]
  FilesDir -->|"Atomic rename"| Storage["Persistent File Storage"]
  AssetLibrary -->|"Update metadata"| Meta["library/assets.json (StoredLibrary)"]
  
  classDef default font-family:monospace;
```
*Sources: [src/daemon/asset-library.ts:34-171]()*

---

## 2. Media Dimension Extraction & Header Parsing

To avoid heavy decoding passes in the daemon, OhMyGame implements binary signature and header parsing in `[src/daemon/media-dimensions.ts:11-23]`. It extracts `width` and `height` directly from file streams or raw buffers.

### Supported Formats & Parsing Strategies
- **PNG**: Validates the 8-byte signature, looks for the `IHDR` chunk for base dimensions, and scans for `eXIf` chunks to factor in orientation [src/daemon/media-dimensions.ts:27-47]().
- **JPEG**: Scans marker segments (`SOF0`-`SOF15`) and parses `EXIF` segments for orientation metadata using `exifOrientation()` [src/daemon/media-dimensions.ts:57-102]().
- **WEBP**: Inspects chunk headers (`VP8 `, `VP8L`, `VP8X`) to calculate pixel dimensions [src/daemon/media-dimensions.ts:49-55]().
- **MP4 / MOV**: Locates the `moov` and `trak` boxes, reading the `tkhd` transform matrix to handle portrait rotations correctly [src/daemon/media-dimensions.ts:109-127]().

```mermaid
graph TD
  File["Media File (PNG/JPEG/WEBP/MP4)"] -->|"readMediaDimensions()"| Parser["media-dimensions.ts"]
  Parser -->|"Sniff Signature"| FormatSelector{Format}
  FormatSelector -->|"PNG"| PngParser["png() -> IHDR & eXIf"]
  FormatSelector -->|"JPEG"| JpegParser["jpeg() -> SOF0 & EXIF"]
  FormatSelector -->|"WEBP"| WebpParser["webp() -> VP8 chunks"]
  FormatSelector -->|"MP4"| Mp4Parser["mp4() -> moov/trak/tkhd"]
  PngParser & JpegParser & WebpParser & Mp4Parser -->|"oriented()"| Dimensions["MediaDimensions {width, height}"]
  
  classDef default font-family:monospace;
```
*Sources: [src/daemon/media-dimensions.ts:11-127]()*

---

## 3. Renderer Library Browser, Filters & Collections

The renderer interface manages asset browsing via helper filtering utilities defined in `[src/renderer/library-assets.ts:13-23]()` and `[src/renderer/library-filters.tsx:11-46]()`.

### Filtering Logic
The function `filterLibraryAssets()` filters collections based on criteria:
- **Media Type**: Matches `image`, `audio`, `model`, `video`, or `all` [src/renderer/library-assets.ts:17]().
- **References**: Hides reference-only assets unless `includeReferences` is true [src/renderer/library-assets.ts:18]().
- **Origin / Source**: Filters by saved status, generated origin, uploaded items, or workspace links [src/renderer/library-assets.ts:19]().
- **Project Assignment**: Restricts results to specific project UUIDs or unassigned states [src/renderer/library-assets.ts:20]().
- **Text Search**: Case-insensitive substring matching across paths, prompts, and project names [src/renderer/library-assets.ts:21]().

```mermaid
graph TD
  RawAssets["readonly LibraryAsset[]"] -->|"filterLibraryAssets()"| MediaFilter["Media Type Match"]
  MediaFilter -->|"Reference Check"| RefFilter["includeReferences Flag"]
  RefFilter -->|"Origin Check"| OriginFilter["Saved / Generated / Uploaded"]
  OriginFilter -->|"Project Check"| ProjectFilter["Project ID / Unassigned"]
  ProjectFilter -->|"Query Match"| Result["Filtered Library Asset List"]
  
  classDef default font-family:monospace;
```
*Sources: [src/renderer/library-assets.ts:13-23](), [src/renderer/library-filters.tsx:11-46]()*

---

## 4. Canvas Assets & Project Workspace Integration

Canvases maintain their own asset manifests (`canvas/assets.json`) that map local canvas references to global shared library records.

### Key Functions (`[src/daemon/canvas-assets.ts:13-46]()`)
- `readCanvasAssets(workspace)`: Parses the project's canvas asset manifest [src/daemon/canvas-assets.ts:13-17]().
- `ensureCanvasAssets(...)`: Ensures requested asset IDs exist in the manifest, materializing library assets into the project workspace if missing [src/daemon/canvas-assets.ts:19-36]().
- `canvasAssetCatalog(...)`: Resolves absolute file paths, content types, sizes, and media dimensions for catalog rendering [src/daemon/canvas-assets.ts:38-46]().

*Sources: [src/daemon/canvas-assets.ts:13-46]()*

---

## 5. Video Trimming & Media Processing Studio

Videos in the Library or Asset Canvas can be trimmed directly in the browser using WebCodecs and [Mediabunny](https://mediabunny.dev) without external CLI media tooling [docs/video-trimming.md:3-49]().

### Trimming Architecture
- `VideoTrimmer`: UI component orchestrating `VideoTrimEditor` and save hooks [src/renderer/video-trimmer.tsx:16-88]().
- `useVideoTrimSave`: Hook managing the lifecycle of file loading, progress tracking via `AbortController`, encoding via `trimVideo()`, and upload execution [src/renderer/video-trimmer.tsx:95-155]().
- `saveTrimmedVideo(...)`: Uploads the resulting video blob back to `POST /library/assets/upload`, populating the `derivedFrom` metadata property linking back to the parent asset ID and trim timestamps [src/renderer/video-trimmer.tsx:192-209]().

```mermaid
graph TD
  User["User / UI Interaction"] -->|"Edit Trim Handles"| Editor["VideoTrimEditor"]
  Editor -->|"Trigger Save"| Hook["useVideoTrimSave()"]
  Hook -->|"AbortController Signal"| TrimEngine["trimVideo() (Mediabunny + WebCodecs)"]
  TrimEngine -->|"Encoded Blob"| Upload["saveTrimmedVideo()"]
  Upload -->|"POST /library/assets/upload"| Library["AssetLibrary Record (derivedFrom metadata)"]
  
  classDef default font-family:monospace;
```
*Sources: [src/renderer/video-trimmer.tsx:16-209](), [docs/video-trimming.md:3-74]()*

---

## 6. External Agent Media Ingestion

Agent runtimes (such as Codex CLI) generate media files during tool execution. These are intercepted and registered into the project and shared library via specialized parsers.

### Codex Image Import (`[src/daemon/agent-runtimes/codex-images.ts:84-115]()`)
- `readCodexImage()`: Safely reads base64 data payloads or validates file-only results inside the thread's `generated_images/` directory [src/daemon/agent-runtimes/codex-images.ts:14-82]().
- `importCodexImage()`: Materializes the image bytes through `context.saveGeneratedImage()`, computing a SHA-256 integrity hash and recording provenance prompts for downstream plugins and the Asset Library [src/daemon/agent-runtimes/codex-images.ts:84-115]().

*Sources: [src/daemon/agent-runtimes/codex-images.ts:14-115](), [test/codex-images.test.ts:41-84]()*

---

# Page: Playable Nodes (Web Stories)

# Playable Nodes (Web Stories)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/playable-nodes/README.md
- docs/playable-nodes/agent.md
- docs/playable-nodes/authoring.md
- docs/playable-nodes/runtime.md
- docs/playable-nodes/vision.md
- src/renderer/playable-editor-workspace.tsx
- src/renderer/playable-node-workbench.tsx
- src/shared/playable-editor.ts
- test/playable-editor.test.ts

</details>



## Purpose and Scope

This page serves as the parent overview for the Playable Nodes (Web Stories) system in OhMyGame. Playable Nodes provide a local-first authoring framework and runtime engine designed for interactive stories, branching narratives, and rich web-based games [docs/playable-nodes/README.md:1-5](). 

Rather than enforcing rigid, predefined node types (such as static choice forms or hardcoded menus), every node represents a free, programmable screen combining project media with modular web code [docs/playable-nodes/README.md:11-18](). The system separates concerns cleanly: individual nodes own their presentation and input, while the lightweight runtime owns global state, navigation history, asset resolution, and persistence [docs/playable-nodes/runtime.md:7-19]().

As a parent page, this document provides a high-level architectural summary. For detailed technical specifications, refer to the following child pages:
- **6.1 Playable Editor & Node Workbench** — Editor workspace, flow canvas editing, undo/redo state management, debounced saves, preview workbench tools, and project settings.
- **6.2 Playable Graph, Codebase & Presets** — `graph.json` schema validation, navigation states, daemon codebase rebasers, and preset integration.
- **6.3 Playable Runtime, Player & Story Web** — Node runtime protocol (`mount`), player execution loops, story-web bundling, asset management, and chat context bridge.

Sources: [docs/playable-nodes/README.md:1-18](), [docs/playable-nodes/runtime.md:7-19]()

---

## System Architecture & Vocabulary

The playable system bridges high-level authoring concepts ("Natural Language Space") with concrete underlying data structures and code entities ("Code Entity Space"). Authors interact with scenes, exits, and variables, which translate directly into graph nodes, signals, edges, and state keys in the codebase [docs/playable-nodes/README.md:46-75]().

```mermaid
graph TD
  sub5 ["Natural Language Space"]
  sub6 ["Code Entity Space"]

  sub5 --> N1["Scene"]
  sub5 --> N2["Exit"]
  sub5 --> N3["Allow Back"]
  sub5 --> N4["Start"]
  sub5 --> N5["Variables"]

  sub6 --> C1["PlayableNode / nodes/<id>/"]
  sub6 --> C2["Signal & Edge / graph.json"]
  sub6 --> C3["Edge Mode: push / runtime.md"]
  sub6 --> C4["entryNodeId / graph.json"]
  sub6 --> C5["Project State initialState"]

  N1 --> C1
  N2 --> C2
  N3 --> C3
  N4 --> C4
  N5 --> C5

  style sub5 fill:none,stroke:#000,stroke-width:1px
  style sub6 fill:none,stroke:#000,stroke-width:1px
  style N1 fill:none,stroke:#000,stroke-width:1px
  style N2 fill:none,stroke:#000,stroke-width:1px
  style N3 fill:none,stroke:#000,stroke-width:1px
  style N4 fill:none,stroke:#000,stroke-width:1px
  style N5 fill:none,stroke:#000,stroke-width:1px
  style C1 fill:none,stroke:#000,stroke-width:1px
  style C2 fill:none,stroke:#000,stroke-width:1px
  style C3 fill:none,stroke:#000,stroke-width:1px
  style C4 fill:none,stroke:#000,stroke-width:1px
  style C5 fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Mapping authoring concepts to underlying codebase entities.*

Sources: [docs/playable-nodes/README.md:46-75]()

---

## 6.1 Playable Editor & Node Workbench

The authoring interface is housed within `PlayableEditorWorkspace`, providing a canvas-driven node graph editor and a specialized single-node inspection workbench (`PlayableNodeWorkbench`) [src/renderer/playable-editor-workspace.tsx:122-1359](), [src/renderer/playable-node-workbench.tsx:95-155](). Authors can manipulate visual node positions, establish signal connections, perform undo/redo history tracking across 50 history entries [src/renderer/playable-editor-workspace.tsx:98-109](), and inspect live previews equipped with interaction tools like element picking, text editing, and movement inspection [src/renderer/playable-node-workbench.tsx:73-74]().

For detailed coverage of layout management, debounced saves, rebase logic, and workbench toolbars, see [Playable Editor & Node Workbench](#6.1).

Sources: [src/renderer/playable-editor-workspace.tsx:98-1359](), [src/renderer/playable-node-workbench.tsx:73-155]()

---

## 6.2 Playable Graph, Codebase & Presets

Project runtime state and relationships are structured via explicit schemas defined in `graph.json` [docs/playable-nodes/runtime.md:61-138](). The daemon codebase utilities (`rebasePlayableCodebase`, `renamePlayableSignal`, `addPlayableNodeAsset`) maintain consistency between disk files and graph mutations when the AI agent or the user updates assets and signals [src/shared/playable-codebase.ts:31-31](), [src/shared/playable-editor.ts:43-138](). Edges support different navigation modes such as `replace` for standard transitions and `push` for history-stack traversal allowing back navigation [docs/playable-nodes/runtime.md:112-137]().

```mermaid
graph TD
  sub7 ["Graph & Codebase Entities"]

  sub7 --> G1["NodeGraph / graph.json"]
  sub7 --> G2["NodeCodebase / playable-codebase.ts"]
  sub7 --> G3["PlayablePresetSummary / playable-editor.ts"]
  sub7 --> G4["addPlayableNodeAsset / playable-editor.ts"]

  G1 -->|Validated by| R1["NodeGraphValidationIssue"]
  G2 -->|Rebased via| R2["rebasePlayableCodebase"]
  G3 -->|Instantiates| R4["nodes/<id>/index.html"]
  G4 -->|Updates| R5["graph.assets Map"]

  style sub7 fill:none,stroke:#000,stroke-width:1px
  style G1 fill:none,stroke:#000,stroke-width:1px
  style G2 fill:none,stroke:#000,stroke-width:1px
  style G3 fill:none,stroke:#000,stroke-width:1px
  style G4 fill:none,stroke:#000,stroke-width:1px
  style R1 fill:none,stroke:#000,stroke-width:1px
  style R2 fill:none,stroke:#000,stroke-width:1px
  style R4 fill:none,stroke:#000,stroke-width:1px
  style R5 fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Structure of graph files, asset allocation, and codebase rebasing.*

For full details on graph validation, preset ingestion flows, and backdrop asset utilities, see [Playable Graph, Codebase & Presets](#6.2).

Sources: [src/shared/playable-codebase.ts:31-31](), [src/shared/playable-editor.ts:43-138](), [docs/playable-nodes/runtime.md:61-138]()

---

## 6.3 Playable Runtime, Player & Story Web

The published output and local preview rely on a web-story architecture [docs/playable-nodes/runtime.md:21-28](). The project root exposes `index.html` which loads the runtime modules from `story/`, interpreting `graph.json` and mounting individual node modules dynamically [docs/playable-nodes/runtime.md:33-40](). Each node exports a standard lifecycle contract (`mount(context)`), returning optional cleanup functions while interacting with persistent project state through `context.state` and emitting navigation signals via `context.navigation.emit(...)` [docs/playable-nodes/runtime.md:161-173]().

For a complete breakdown of the runtime contract, player protocols, thumbnail generation, and chat context injection, see [Playable Runtime, Player & Story Web](#6.3).

Sources: [docs/playable-nodes/runtime.md:21-40](), [docs/playable-nodes/runtime.md:161-173]()

---

# Page: Playable Editor & Node Workbench

# Playable Editor & Node Workbench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/playable-nodes/README.md
- docs/playable-nodes/agent.md
- docs/playable-nodes/authoring.md
- docs/playable-nodes/runtime.md
- docs/playable-nodes/vision.md
- src/renderer/playable-canvas-menus.tsx
- src/renderer/playable-editor-workspace.tsx
- src/renderer/playable-flow.ts
- src/renderer/playable-node-card.tsx
- src/renderer/playable-node-workbench.tsx
- src/renderer/playable-project-settings-dialog.tsx
- src/renderer/workspace-tabs.tsx
- src/shared/playable-editor.ts
- test/desktop-close.test.ts
- test/playable-close-save.test.tsx
- test/playable-editor-canvas.test.ts
- test/playable-editor.test.ts

</details>



## Purpose and Scope

This page details the implementation of the Playable Editor workspace and Node Workbench within OhMyGame (`ohmygame`), covering the interactive story authoring UI, React Flow graph editing, undo/redo history stacks, debounced saves and codebase rebasing, live preview tools inside the node workbench, node cards/menus, and project settings dialogs.

---

## Editor Workspace & Story Views

The core editor interface for interactive stories is orchestrated by `PlayableEditorWorkspace` [src/renderer/playable-editor-workspace.tsx:117](). It manages multiple workspace views through the `StoryView` type: `story`, `design`, `canvas`, `code`, and `assets` [src/renderer/playable-editor-workspace.tsx:87](). 

The layout utilizes a panel layout system (`StoryPanels`) allowing views to be split, docked, or rendered via independent workspace panels (`WorkspaceCodeView`, `WorkspaceAssetsView`, `DesignDocumentPanel`) [src/renderer/playable-editor-workspace.tsx:64-96]().

```mermaid
graph TD
  A["PlayableEditorWorkspace"] --> B["StoryView: story"]
  A --> C["StoryView: design"]
  A --> D["StoryView: canvas"]
  A --> E["StoryView: code"]
  A --> F["StoryView: assets"]
  B --> G["EditorCanvas / PlayableNodeWorkbench"]
  C --> H["DesignDocumentPanel"]
  E --> I["WorkspaceCodeView"]
  F --> J["WorkspaceAssetsView"]

  subgraph "Code Entity Space"
    A
    B
    C
    D
    E
    F
    G
    H
    I
    J
  end
  subgraph "Natural Language Space"
    K["Story Flow Canvas"]
    L["Design Documents"]
    M["Source Code Files"]
    N["Media Asset Library"]
  end

  K -.-> B
  L -.-> C
  M -.-> E
  N -.-> F
```
*Figure 1: Mapping natural language story components and design views to `PlayableEditorWorkspace` components.*

Sources: `[src/renderer/playable-editor-workspace.tsx:86-136]`, `[src/renderer/playable-node-workbench.tsx:1-165]()`

---

## Graph Editing & React Flow Integration

The story graph editor renders nodes and edges using `@xyflow/react` [src/renderer/playable-editor-workspace.tsx:19-27](). Each scene card is represented by `PlayableNodeCard` under custom node type definitions (`PLAYABLE_NODE_TYPES`) [src/renderer/playable-node-card.tsx:32-34]().

### Node Cards and Data Binding
Each `PlayableNodeCard` renders:
- An input target handle (`Position.Left`) [src/renderer/playable-node-card.tsx:38]()
- Scene title editing via `InlinePlayableTitle` [src/renderer/playable-node-card.tsx:40]()
- Start badge flags (`entryNodeId`) [src/renderer/playable-node-card.tsx:42]()
- Live media thumbnails or asset preview pictures (`PlayableNodePicture`) [src/renderer/playable-node-card.tsx:46-76]()
- Output signal ports (`PlayableSignalOutputs`) with edge connections, labels, `when` conditions, and navigation roles [src/renderer/playable-node-card.tsx:62,132-146]()

When project files update or the agent modifies `graph.json` concurrently with local editor drag operations, codebase rebasing resolves conflicts via `rebasePlayableCodebase` [src/shared/playable-codebase.js]() (tested extensively in `test/playable-editor.test.ts`) [test/playable-editor.test.ts:122-152]().

```mermaid
graph TD
  A["DaemonDiskState"] -->|getNodeCodebase| B["rebasePlayableCodebase"]
  C["LocalEditorMoveState"] -->|editorLayout| B
  D["RemoteAgentChanges"] -->|graph.json| B
  B --> E["MergedNodeCodebase"]
  E --> F["EditorCanvas ReactFlowInstance"]

  subgraph "Code Entity Space"
    A
    B
    C
    D
    E
    F
  end
```
*Figure 2: Data flow for concurrent edits and codebase rebasing via `rebasePlayableCodebase`.*

Sources: `[src/renderer/playable-node-card.tsx:34-64]`, `[src/shared/playable-codebase.js]()`, `[test/playable-editor.test.ts:122-152]()`

---

## Undo/Redo, Debounced Saves & Desktop Close Guards

The editor maintains an undo/redo history stack up to `HISTORY_LIMIT` (50 entries) containing snapshots of `NodeCodebase` and associated source files (`HistoryEntry`) [src/renderer/playable-editor-workspace.tsx:98-109]().

### Persistence and Close Guard (`desktopSave`)
Saves are debounced and coordinated with desktop lifecycle hooks (`desktopSave.prepare`) [test/playable-close-save.test.tsx:82]().
- When the application window attempts to close or save, pending layout modifications (such as viewport positioning, zoom adjustments, and node canvas coordinates) are flushed via `useCanvasDocuments` and written to the daemon via `updateNodeCodebase` [test/playable-close-save.test.tsx:76-86]().
- If a write fails due to network or disk unavailability, the close guard intercepts the rejection, allowing retries without data corruption [test/playable-close-save.test.tsx:92-101]().

Sources: `[src/renderer/playable-editor-workspace.tsx:98-115]`, `[test/playable-close-save.test.tsx:76-110]()`

---

## Node Workbench Preview Tools

Opening a scene switches the workspace to `PlayableNodeWorkbench` [src/renderer/playable-node-workbench.tsx:95](). It embeds a live player instance (`NodePlayer`) running inside a controlled runtime preview (`usePlayablePreviewRuntime`) [src/renderer/playable-node-workbench.tsx:38,156]().

### Preview Tools (`PreviewTool`)
The toolbar supports five distinct interaction modes:
1. `play`: Interactive playtesting of the current scene.
2. `select`: DOM element picking (`PlayablePickResult`) for attaching context to AI agent prompts [src/renderer/playable-node-workbench.tsx:74,161]().
3. `text`: In-place text editing (`PlayableTextEdit`) translated back into HTML source updates (`onWriteText`) [src/renderer/playable-node-workbench.tsx:74,129]().
4. `move`: DOM element translation (`PlayableMove`) mapped to source code modifications (`onWriteMove`) [src/renderer/playable-node-workbench.tsx:74,130]().
5. `draw`: Drawing strokes (`PlayableStroke`) and capturing video frames or timeline markers (`VideoTimeline`) [src/renderer/playable-node-workbench.tsx:43,162]().

When requests cannot be handled instantly in place, items are marshaled into prompt contexts (`PromptContext`) and sent to the agent via `onSendToAgent` or `onAskAgent` [src/renderer/playable-node-workbench.tsx:127,154]().

Sources: `[src/renderer/playable-node-workbench.tsx:70-165]`, `[docs/playable-nodes/authoring.md:96-105]()`

---

## Node Cards, Menus & Settings Dialog

Graph modifications are aided by contextual menus and dialog components:

- **Canvas Context Menus (`PlayableCanvasContextMenu` / `PlayableAddControl`)**: Provide quick actions for adding new scenes from presets (`PlayablePresetSummary`), deleting signals (`deletePlayableSignal`), and managing edge connections [src/renderer/playable-editor-workspace.tsx:74]().
- **Playable Project Settings Dialog (`PlayableProjectSettingsDialog`)**: Manages project metadata, appearance settings, and viewport configurations [src/renderer/playable-project-settings-dialog.tsx:18-28](). It exposes format presets (`canvasFormatPreset`, `canvasFormatForViewport`) to modify canvas resolution dimensions while warning authors of necessary scene reviews [src/renderer/playable-project-settings-dialog.tsx:29-82]().

Sources: `[src/renderer/playable-project-settings-dialog.tsx:18-105]`, `[src/renderer/playable-canvas-menus.tsx]()`, `[src/shared/playable-editor.ts:26-86]()`

---

# Page: Playable Graph, Codebase & Presets

# Playable Graph, Codebase & Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/daemon/playable-add-node.ts
- src/daemon/playable-codebase.ts
- src/daemon/playable-presets.ts
- src/shared/playable-backdrop.ts
- src/shared/playable-codebase.ts
- src/shared/playable-graph-schema.ts
- src/shared/playable-graph-validation.ts
- src/shared/playable-graph.ts
- src/shared/playable-navigation.ts
- src/shared/playable-source-locations.ts
- src/shared/playable-state.ts
- test/playable-backdrop.test.ts
- test/playable-codebase.test.ts
- test/playable-fixture.ts
- test/playable-graph.test.ts
- test/playable-navigation.test.ts
- test/playable-picking.test.ts
- test/playable-presets.test.ts
- test/playable-state.test.ts
- test/playable-visual-novel.test.ts

</details>



## Purpose and Scope

This page details the underlying architecture of OhMyGame's playable node authoring system. It covers the `graph.json` schema definition and validation engine, workspace state representations (`NodeCodebase` and `NodeEditorLayout`), daemon codebase persistence writers and conflict resolution logic, template presets with the add-node flow, and HTML backdrop/picking manipulation utilities.

---

## 1. Playable Graph Schema and Validation

The structure of a playable project is governed by a strict JSON Schema (`PLAYABLE_GRAPH_SCHEMA`) and a validation engine (`validateNodeGraph`). These enforce constraints on identifiers, node structures, assets, and navigation edges before drafts are saved or published.

### Schema Structure

`graph.json` enforces root properties including `version`, `title`, `viewport`, `entryNodeId`, `initialState`, `assets`, `nodes`, and `edges`. Identifiers must match a strict alphanumeric pattern (`^[A-Za-z0-9][A-Za-z0-9._-]*$`).

- Defined in: `[src/shared/playable-graph-schema.ts:52-173]()`

### Validation Engine

`validateNodeGraph` checks structural integrity and semantic consistency across modes (`draft` vs `publish`). It evaluates unique indices for nodes and edges, checks variable declarations against `initialState`, and ensures all signal emitters point to valid targets.

- Defined in: `[src/shared/playable-graph-validation.ts:38-209]()`
- Validation issues & codes: `[src/shared/playable-graph-validation.ts:9-23]()`

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        DraftValidation["Draft Validation Rule"]
        PublishValidation["Publish Validation Rule"]
        SchemaCheck["JSON Schema Check"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Schema["PLAYABLE_GRAPH_SCHEMA"]
        Validator["validateNodeGraph()"]
        Result["NodeGraphValidationResult"]
        Errors["Errors() from TypeBox"]
    end

    DraftValidation --> Validator
    PublishValidation --> Validator
    SchemaCheck --> Schema
    Schema --> Errors
    Errors --> Validator
    Validator --> Result

    style Schema fill:none,stroke:#000,stroke-width:2px
    style Validator fill:none,stroke:#000,stroke-width:2px
    style Result fill:none,stroke:#000,stroke-width:2px
```

*Sources:* `[src/shared/playable-graph-schema.ts:52-173]()`, `[src/shared/playable-graph-validation.ts:38-209]()`

---

## 2. Codebase Structure, State and Rebasing

The workspace representation bridges file storage and in-memory editor states via `NodeCodebase` and `NodeEditorLayout`. Concurrent updates are handled through robust layout fitting and rebasing functions.

### Core Data Interfaces

- `NodeEditorLayout`: Tracks layout version, canvas node positions (`Record<string, {x, y}>`), viewport dimensions/zoom, and active view (`canvas` or `code`). Defined in `[src/shared/playable-codebase.ts:5-11]()`.
- `NodeCodebase`: Combines `NodeGraph` and `NodeEditorLayout`. Defined in `[src/shared/playable-codebase.ts:13-16]()`.
- `NodeCodebaseDetail`: Extends `NodeCodebase` with a file revision hash. Defined in `[src/shared/playable-codebase.ts:18-22]()`.
- `NodeCodebaseUpdate`: Specifies source patches, precondition hashes, and deletions. Defined in `[src/shared/playable-codebase.ts:24-31]()`.

### Layout Fitting and Rebasing

- `fitPlayableLayout`: Reconciles graph changes with editor layout, assigning free grid positions to newly added nodes while dropping removed ones. Defined in `[src/shared/playable-codebase.ts:96-110]`.
- `rebasePlayableCodebase`: Merges concurrent local editor modifications with remote disk changes, ensuring graph consistency. Defined in `[src/shared/playable-codebase.ts:135-161]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        WorkspaceFiles["Workspace File System"]
        LocalEdits["Unsaved Local Editor State"]
        RemoteDisk["Remote Disk Changes"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Codebase["NodeCodebase"]
        Layout["NodeEditorLayout"]
        Rebase["rebasePlayableCodebase()"]
        Fit["fitPlayableLayout()"]
    end

    WorkspaceFiles --> Codebase
    LocalEdits --> Layout
    RemoteDisk --> Codebase
    Codebase --> Rebase
    Layout --> Rebase
    Rebase --> Fit

    style Codebase fill:none,stroke:#000,stroke-width:2px
    style Rebase fill:none,stroke:#000,stroke-width:2px
    style Fit fill:none,stroke:#000,stroke-width:2px
```

*Sources:* `[src/shared/playable-codebase.ts:5-161]()`

---

## 3. Daemon Codebase Writers and Storage Operations

The daemon handles physical storage operations for project files, enforcing revision checks to prevent race conditions between user edits and automated agent writes.

### Key Storage Functions

- `createNodeCodebase`: Initializes a new playable project directory structure with initial `graph.json`, schemas, and templates.
- `readNodeCodebaseDetail`: Reads graph and layout files, computing a revision hash for conflict detection.
- `writeNodeCodebase`: Commits source updates and graph modifications, throwing a `NodeCodebaseConflictError` if preconditions fail.
- `NodeCodebaseConflictError`: Specialized error class thrown when underlying files have changed since the revision was read. Defined in `[src/daemon/playable-codebase.ts:35-37]()`.

### Agent Instructions

The daemon exposes rigorous LLM instructions via `AGENT_INSTRUCTIONS` to guide agents through file conventions, state variables, component styling, and background handling.

- Defined in: `[src/daemon/playable-codebase.ts:64-85]()`

*Sources:* `[src/daemon/playable-codebase.ts:1-85]()`

---

## 4. Presets and Add-Node Flows

Presets act as starting points for new scenes rather than static node types. They supply starter HTML, CSS, JavaScript, and initial signals.

### Preset Definitions

- `PlayablePreset`: Interface describing preset ID, label, summary, brief instructions, default signals, and source generators. Defined in `[src/daemon/playable-presets.ts:26-41]()`.
- `PLAYABLE_PRESET_IDS`: Enumerates available template presets (`blank`, `main-menu`, `choice`, `qte`, `hotspot`, `ending`, `story-map`, `visual-novel`). Defined in `[src/daemon/playable-presets.ts:13-22]()`.

### Add-Node Flow

`addPlayableNode` orchestrates the creation of a new scene by validating the preset and requested node ID, generating starter files, updating `graph.json`, computing non-overlapping canvas positions via `freePlayablePosition`, and writing everything atomically through `changeNodeCodebase`.

- Defined in: `[src/daemon/playable-add-node.ts:37-120]()`

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserAddRequest["Author Adds Scene via UI"]
        PresetLookup["Select Preset Template"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        AddNode["addPlayableNode()"]
        PresetFn["playablePreset()"]
        CodebaseWriter["changeNodeCodebase()"]
        PositionEngine["freePlayablePosition()"]
    end

    UserAddRequest --> AddNode
    AddNode --> PresetFn
    PresetFn --> PresetLookup
    AddNode --> PositionEngine
    PositionEngine --> CodebaseWriter
    CodebaseWriter --> AddNode

    style AddNode fill:none,stroke:#000,stroke-width:2px
    style CodebaseWriter fill:none,stroke:#000,stroke-width:2px
    style PositionEngine fill:none,stroke:#000,stroke-width:2px
```

*Sources:* `[src/daemon/playable-presets.ts:13-45]()`, `[src/daemon/playable-add-node.ts:37-120]()`

---

## 5. Picking, Backdrop and Source Location Utilities

Utilities for inspecting HTML DOM trees, tracking source locations, and manipulating scene backgrounds directly impact the editor's live-inspection and canvas capabilities.

### Backdrop Utilities

- `playableBackdrop`: Determines if a node's HTML contains a valid backdrop container (`missing` or `set`). Defined in `[src/shared/playable-backdrop.ts:98-102]`.
- `setPlayableBackdrop`: Points a node's backdrop element at a specific asset ID and media type. Defined in `[src/shared/playable-backdrop.ts:109-120]`.
- `clearPlayableBackdrop`: Removes asset attributes from the background tag while preserving container markup. Defined in `[src/shared/playable-backdrop.ts:127-131]`.

### Picking and Source Locations

- `annotatePlayableSourceLocations`: Injects 1-based line and column attributes (`data-ohmygame-source`) into HTML start tags for editor inspection. Defined in `[test/playable-picking.test.ts:8-10]()`.
- `describePlayablePick`: Resolves DOM element hierarchies to identify target node IDs, source code locations, CSS selectors, signals, and media slots. Defined in `[test/playable-picking.test.ts:68-88]()`.

*Sources:* `[src/shared/playable-backdrop.ts:98-131]()`, `[test/playable-picking.test.ts:8-88]()`

---

# Page: Playable Runtime, Player & Story Web

# Playable Runtime, Player & Story Web

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/daemon/prompt-context.ts
- src/daemon/story-web-bundle.ts
- src/daemon/story-web-project.ts
- src/daemon/story-web-routes.ts
- src/renderer/chat-reference.ts
- src/renderer/node-thumbnail-page.tsx
- src/renderer/playable-chat.ts
- src/renderer/playable-player.tsx
- src/shared/playable-chat-context.ts
- src/shared/playable-media-report.ts
- src/shared/playable-nodes.ts
- src/shared/playable-player-protocol.ts
- src/shared/playable-runtime.ts
- src/shared/story-web.ts
- src/story-web/runtime.ts
- test/node-thumbnail-page.test.tsx
- test/playable-publish.test.ts
- test/playable-runtime.test.ts
- test/playable-thumbnail-capture.test.tsx
- test/story-web-project.test.ts

</details>



## Purpose and Scope
This document specifies the technical architecture of the OhMyGame playable node system. It covers the core execution contract managed by `NodeRuntime`, the cross-window communication protocol (`NodePlayer` and iframe postMessage messaging), the story-web project scaffolding and bundle generation (`installStoryRuntime`, `registerStoryWebRoutes`), the thumbnail rendering automation pipeline, and chat context integration.

Sources: `src/shared/playable-runtime.ts` [src/shared/playable-runtime.ts:1-224](), `src/shared/playable-player-protocol.ts` [src/shared/playable-player-protocol.ts:1-198](), `src/daemon/story-web-project.ts` [src/daemon/story-web-project.ts:1-155]()

---

## 1. Node Runtime Contract & State Engine

The `NodeRuntime` class (`src/shared/playable-runtime.ts`) orchestrates the execution of node graphs (`NodeGraph` in `src/shared/playable-nodes.ts`), managing scene transitions, the back-stack, persistent save slots, preferences, and state synchronization.

### Runtime Architecture and Storage Stores
`NodeRuntime` relies on abstract storage contracts to isolate persistence mechanisms across environments (desktop daemon, browser local storage, or unit test stubs):
- `PlayableSaveStore`: Persists the active game state, current node ID, back-stack, variable states, and active music (`PlayableSave` interface) [src/shared/playable-runtime.ts:37-56]().
- `PlayableSlotStore`: Manages numbered save slots (`PlayableSlotSummary` and slot records) [src/shared/playable-runtime.ts:59-72]().
- `PlayablePreferencesStore`: Stores user preferences like volumes (`PLAYABLE_DEFAULT_PREFERENCES`) [src/shared/playable-runtime.ts:74-92]().
- `PlayableSeenStore`: Tracks visited nodes and edge transitions (`PlayableSeen`) [src/shared/playable-runtime.ts:94-98]().
- `PlayableSurfaceHost`: Mounts and unmounts node DOM fragments via `mountNode`, returning a `PlayableMountedSurface` handle [src/shared/playable-runtime.ts:100-122]().

### Navigation Policies
The runtime operates under two distinct policies (`NodeRuntimePolicy`) [src/shared/playable-runtime.ts:128-129]():
1. `"follow"`: Standard gameplay mode. Emitting signals evaluates edges, alters the current node, mutates save states, and updates history.
2. `"report"`: Authoring/preview mode. Validates navigation requests, records reports without altering navigation state or mutating persistent saves, enabling live preview inside the workbench (`NodeRuntimeNavigationReport`) [src/shared/playable-runtime.ts:171-182]().

```mermaid
graph TD
  sub0["Natural Language Space"] --- sub1["Code Entity Space"]
  
  subgraph Natural["Natural Language Space"]
    N1["Active Game Save"] --> N2["Signal Emission"]
    N2 --> N3["Surface Mounting"]
  end

  subgraph Code["Code Entity Space"]
    C1["PlayableSaveStore / PlayableSlotStore"] --> C2["NodeRuntime.emit()"]
    C2 --> C3["PlayableSurfaceHost.mountNode()"]
    C3 --> C4["PlayableMountedSurface"]
  end

  N1 -.-> C1
  N2 -.-> C2
  N3 -.-> C3

  classDef default stroke:#000,fill:#fff;
```

Title: Natural Language Space to Code Entity Space: Runtime & Storage

Sources: `src/shared/playable-runtime.ts` [src/shared/playable-runtime.ts:1-224](), `src/shared/playable-nodes.ts` [src/shared/playable-nodes.ts:1-184]()

---

## 2. Player Protocol & Iframe Bridge

The `NodePlayer` component (`src/renderer/playable-player.tsx`) renders playable stories inside an isolated `<iframe>`, bridging host editor actions with runtime frame messages using `window.postMessage` [src/renderer/playable-player.tsx:74-146]().

### Protocol Definitions
Messages are defined in `src/shared/playable-player-protocol.ts` and validated via guard functions (`isPlayableHostMessage`, `isPlayableFrameMessage`):
- `PlayableHostMessage`: Sent from the editor host to the iframe (e.g., `ohmygame:playable:pick-start` with tools `"select"`, `"text"`, or `"move"`, `ohmygame:playable:pick-cancel`, and `ohmygame:playable:media-control`) [src/shared/playable-player-protocol.ts:103-106]().
- `PlayableFrameMessage`: Sent from the story iframe to the editor (e.g., `ohmygame:playable:snapshot`, `ohmygame:playable:picked`, `ohmygame:playable:text-edited`, `ohmygame:playable:moved`, `ohmygame:playable:media`) [src/shared/playable-player-protocol.ts:109-148]().

```mermaid
sequenceDiagram
  participant Host as "NodePlayer (Host)"
  participant Frame as "Story Runtime (Iframe)"

  Host->>Frame: "PostMessage: ohmygame:playable:pick-start (tool: select)"
  Frame-->>Host: "PostMessage: ohmygame:playable:snapshot (status: running)"
  User->>Frame: "Interacts with Element"
  Frame-->>Host: "PostMessage: ohmygame:playable:picked (pick result)"
  Host->>Frame: "PostMessage: ohmygame:playable:media-control (action: play)"
  Frame-->>Host: "PostMessage: ohmygame:playable:media (media state)"
```

Title: Iframe Communication Sequence

Sources: `src/shared/playable-player-protocol.ts` [src/shared/playable-player-protocol.ts:1-198](), `src/renderer/playable-player.tsx` [src/renderer/playable-player.tsx:1-177]()

---

## 3. Story-Web Bundling, Project Files & Fastify Routes

Web stories are interactive story projects structured to run as standalone web pages. The daemon manages their runtime assets, schema migrations, and publishing via `src/daemon/story-web-project.ts` and `src/daemon/story-web-routes.ts`.

### Project Scaffolding and Runtime Installation
- `isWebStory(workspacePath)`: Checks for the presence of the runtime entry point [src/daemon/story-web-project.ts:39-41]().
- `installStoryRuntime(workspacePath)`: Synchronizes shipped runtime modules (`storyWebRuntimeModules`), upgrading unmodified files while preserving author modifications for Agent merging under `STORY_WEB_UPDATES` (`.ohmygame/local/story-runtime/`) [src/daemon/story-web-project.ts:49-92]().
- `storyWebIndexHtml(title, storyId)`: Generates the root HTML document containing the `ohmygame-story` meta tag and the `story/story-web/runtime.js` module script [src/daemon/story-web-project.ts:124-138]().
- `publishableWebStoryFiles(workspacePath)`: Filters project files to compile a self-contained publish archive [src/daemon/story-web-project.ts:154-155]().

### Fastify API Routes
Registered via `registerStoryWebRoutes` (`src/daemon/story-web-routes.ts`), endpoints include:
- `GET /projects/:projectId/interactive-story/upgrade`: Inspects upgrade status and missing library assets [src/daemon/story-web-routes.ts:72-78]().
- `POST /projects/:projectId/interactive-story/upgrade`: Executes an exclusive workspace write upgrade, recording diff checkpoints and announcing workspace version changes [src/daemon/story-web-routes.ts:80-96]().
- `POST /projects/:projectId/interactive-story/library-media`: Copies unlinked library assets into the workspace [src/daemon/story-web-routes.ts:99-111]().

```mermaid
graph TD
  sub0["Natural Language Space"] --- sub1["Code Entity Space"]

  subgraph Natural["Natural Language Space"]
    N1["Legacy Project Upgrade"] --> N2["Runtime Module Sync"]
    N2 --> N3["Publishable Archive Generation"]
  end

  subgraph Code["Code Entity Space"]
    C1["upgradeToWebStory() / registerStoryWebRoutes"] --> C2["installStoryRuntime()"]
    C2 --> C3["publishableWebStoryFiles()"]
  end

  N1 -.-> C1
  N2 -.-> C2
  N3 -.-> C3

  classDef default stroke:#000,fill:#fff;
```

Title: Natural Language Space to Code Entity Space: Story Scaffolding & Publishing

Sources: `src/daemon/story-web-project.ts` [src/daemon/story-web-project.ts:1-155](), `src/daemon/story-web-routes.ts` [src/daemon/story-web-routes.ts:1-113](), `src/story-web/runtime.ts` [src/story-web/runtime.ts:1-160]()

---

## 4. Thumbnail Capture Pipeline

The `NodeThumbnailPage` component (`src/renderer/node-thumbnail-page.tsx`) automatically generates high-resolution preview thumbnails for each node card on the canvas.

### Execution Flow
1. **Initialization**: Resolves the node runtime definition and workspace version via `getNodeRuntime` and `ensureProjectPreview` [src/renderer/node-thumbnail-page.tsx:47-65]().
2. **Mounting**: Renders `NodePlayer` with a report policy (`silent: true`, `policy: "report"`, `startNodeId: nodeId`) [src/renderer/node-thumbnail-page.tsx:103-112]().
3. **Capture Delay**: Waits for `NODE_THUMBNAIL_DELAY_MS` (1,000ms) to allow entrance animations and media to settle [src/renderer/node-thumbnail-page.tsx:10-12, 67-70]().
4. **Rasterization**: Captures the iframe stage using `captureElementImage` at `NODE_THUMBNAIL_WIDTH` (1,280px) and uploads the resulting blob via `setPlayableThumbnail` [src/renderer/node-thumbnail-page.tsx:13, 71-84]().

Sources: `src/renderer/node-thumbnail-page.tsx` [src/renderer/node-thumbnail-page.tsx:1-130](), `test/node-thumbnail-page.test.tsx` [test/node-thumbnail-page.test.tsx:1-121]()

---

## 5. Chat Context & Agent References

Playable nodes, variable states, and assets integrate directly into the coding agent's session context (`src/shared/playable-chat-context.ts`). When authors mention scenes or variables in the chat composer, references are resolved into structured markdown blocks providing the agent with graph topology, active variable schemas, and node source code snippets.

Sources: `src/shared/playable-chat-context.ts` [src/shared/playable-chat-context.ts:1-1]()

---

# Page: Preview, Playtest & Publishing

# Preview, Playtest & Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config/preinstalled-plugins.json
- docs/plugin-logos.md
- docs/preview-runtime.md
- scripts/prepare-preinstalled-plugins.ts
- src/daemon/plugin-conversion.ts
- src/daemon/preview.ts
- src/daemon/publish/archive.ts
- src/daemon/publish/client.ts
- src/shared/preview-settings.ts
- src/shared/publish-v1.ts
- test/archive.test.ts
- test/preinstalled-plugins.test.ts
- test/preview-lifecycle.test.ts
- test/preview.test.ts
- test/publish.test.ts

</details>



This page provides a high-level overview of the local execution, agent-driven playtesting, and community publishing pipeline within OhMyGame. The system coordinates local development servers, asset packaging, and remote synchronization so that AI agents and human creators can iterate on games seamlessly.

For detailed technical breakdowns, see the following child pages:
- [Preview Runtime & Proxy](#7.1) — PreviewManager lifecycle, readiness detection, static preview serving, preview proxy, dependency handling, and player windows.
- [Playtest & game_use](#7.2) — Desktop playtest drivers, viewport fitting, automated playtest tools, and player controls.
- [Publishing & Community](#7.3) — Publish archive formats, remote publish clients, community routes, cover management, and profile browsing.

---

## 7.1. Preview Runtime & Proxy

The preview subsystem manages local development servers, static file hosting, and process supervision for web games and interactive stories [src/daemon/preview.ts:102-127](). When a workspace file changes or a user requests execution, `PreviewManager` inspects the project configuration, installs dependencies if necessary [src/daemon/preview.ts:164](), and launches the appropriate preview runtime [src/daemon/preview.ts:102]().

Static files and server-backed apps are exposed through `PreviewProxy`, which handles request forwarding, live-reload injection, and runtime tuning communication [src/daemon/preview.ts:34](). Projects can operate via automatic framework scripts (such as Vite or Next.js), static directory serving, or custom commands [docs/preview-runtime.md:24-30]().

```mermaid
graph TD
  PM["PreviewManager"] -->|acquires lease| S["PreviewSession"]
  S -->|watches files| W["FSWatcher"]
  W -->|triggers rebuild| HB["ArtifactBuilder / preview()"]
  PM -->|spawns child process| CP["ChildProcess"]
  CP -->|listens on port| PX["PreviewProxy"]
  PX -->|serves URL| UI["Web Game Player Window"]

  style PM fill:none,stroke:#000,stroke-width:2px
  style PX fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Preview management and proxy architecture mapping natural concepts to `PreviewManager` and `PreviewProxy`.*

For deep dives into process lifecycles, readiness probes, timeout configurations, and package manager integration, see [Preview Runtime & Proxy](#7.1).

**Sources:** `src/daemon/preview.ts:102-185`, `docs/preview-runtime.md:1-110`

---

## 7.2. Playtest & `game_use`

Playtesting bridges human-in-the-loop verification and automated agent evaluations. Desktop playtest drivers render game viewports with specific scaling constraints (such as mobile landscape frames or custom aspect ratios) [docs/preview-runtime.md:106-110]() while exposing specialized telemetry and inspection tools to the AI agent.

The agent interacts with running games through designated tools (`game_use`), capturing screenshots, simulating input events, and validating state transitions against expected game rules.

For details on viewport fitting, desktop driver mechanics, and agent playtest tools, see [Playtest & game_use](#7.2).

**Sources:** `docs/preview-runtime.md:106-110`

---

## 7.3. Publishing & Community

Publishing packages a project's workspace into a compressed, standardized ZIP archive suitable for community distribution. `ArtifactBuilder` validates the project type, ensures build scripts have executed successfully, and strips internal metadata like `.env` secrets or `.ohmygame` configuration files [src/daemon/publish/archive.ts:36-70](), [test/publish.test.ts:62-91]().

Once compiled, `RemotePublisher` transmits the binary artifact along with metadata (such as titles, descriptions, and WebP game covers located at `__ohmygame/cover.webp`) to the OhMyGame cloud API via multipart uploads [src/daemon/publish/client.ts:56-62](), [src/shared/publish-v1.ts:1-4]().

```mermaid
graph TD
  AB["ArtifactBuilder"] -->|builds folder/zip| Z["Buffer Archive"]
  Z -->|signed request| RP["RemotePublisher"]
  RP -->|POST /v1/games/:id/deployments| API["Community REST API"]
  API -->|stores artifacts| DA["Publish Data Directory"]
  API -->|exposes listing| COM["Community Routes"]

  style AB fill:none,stroke:#000,stroke-width:2px
  style RP fill:none,stroke:#000,stroke-width:2px
  style API fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Publishing pipeline mapping archive generation to `ArtifactBuilder` and transport to `RemotePublisher`.*

For details on publish archive specifications, idempotency keys, upload timeouts, and community browsing endpoints, see [Publishing & Community](#7.3).

**Sources:** `src/daemon/publish/archive.ts:36-105`, `src/daemon/publish/client.ts:40-150`, `src/shared/publish-v1.ts:1-60`, `test/publish.test.ts:62-91`

---

# Page: Preview Runtime & Proxy

# Preview Runtime & Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/preview-runtime.md
- packages/plugin-ui/index.d.ts
- packages/plugin-ui/index.js
- scripts/test-web-game-runtime.mjs
- src/daemon/access-token.ts
- src/daemon/package-manager.ts
- src/daemon/preview-launch.ts
- src/daemon/preview-proxy.ts
- src/daemon/preview-static.ts
- src/daemon/preview.ts
- src/daemon/project-dependencies.ts
- src/daemon/project-process.ts
- src/desktop/web-game-player.ts
- src/renderer/desktop-game-preview.tsx
- src/renderer/page-capture.ts
- src/renderer/plugin-frame.tsx
- src/shared/plugin-ui-protocol.ts
- src/shared/preview-settings.ts
- src/shared/web-game-player.ts
- test/access.test.ts
- test/desktop-game-preview.test.tsx
- test/fixtures/plugin-mcp-server.mjs
- test/game-tuning-bridge.test.ts
- test/package-manager.test.ts
- test/plugin-files-api.test.ts
- test/preview-lifecycle.test.ts
- test/preview-proxy.test.ts
- test/preview-static.test.ts
- test/preview.test.ts
- test/project-dependencies.test.ts
- test/web-game-player.test.ts

</details>



## Purpose and Scope

This document details the architecture and implementation of the preview system within OhMyGame. It covers the `PreviewManager` lifecycle and state machine, dependency resolution and package management, static file serving with media stream handling, the loopback `PreviewProxy` for diagnostics and live-reload injection, and the native `WebGamePlayerWindows` integration in the Electron desktop host.

Sources: `docs/preview-runtime.md:1-110`, `src/daemon/preview.ts:1-185`, `src/desktop/web-game-player.ts:1-152`

---

## 1. PreviewManager Lifecycle & Automatic Policy

The daemon manages local game runtimes via `PreviewManager` (`[src/daemon/preview.ts:102]`). Projects specify a startup mode (`Auto`, `Package script`, `Static files`, or `Custom command`) dictating how the process boots (`[docs/preview-runtime.md:24-30]`).

```mermaid
graph TD
    sub5[""PreviewManager State Flow""]
    A["acquire(project, id, automatic)"] --> B{"Session Exists?"}
    B -- "No" --> C["Create PreviewSession"]
    B -- "Yes" --> D["Renew Lease Timestamps"]
    C --> E["Start FSWatcher & Check Policy"]
    D --> E
    E --> F{"Automatic Policy?"}
    F -- "Yes" --> G["automatic(project)"]
    F -- "No" --> H["Wait for Manual Start"]
    G --> I["Ensure Dependencies & Launch"]
```
Sources: `docs/preview-runtime.md:74-105`, `src/daemon/preview.ts:102-177`

### Leases and Idle Collection
Editors and active viewports hold timed leases on a preview session via `acquire()` (`[src/daemon/preview.ts:145]`). When all leases are released, an `idleSince` timestamp is recorded (`[src/daemon/preview.ts:172]`). A background interval runs every 10 seconds (`[src/daemon/preview.ts:123]`) executing `collectIdle()` to terminate expired servers and reclaim system resources, keeping at most `MAX_UNUSED_PREVIEWS` (`[src/daemon/preview.ts:44]`) in standby.

Sources: `src/daemon/preview.ts:43-177`, `test/preview-lifecycle.test.ts:102-115`

---

## 2. Package Manager & Dependency Handling

Before launching script-based workflows or `Auto` modes executing package scripts, the daemon evaluates workspace requirements and installs missing modules.

* **Manager Selection**: Uses explicit configuration, `package.json.packageManager`, lockfile detection, or falls back to `npm` (`[docs/preview-runtime.md:48-50]`).
* **Fingerprinting**: Dependency manifests, workspace definitions, and lockfiles form a cache fingerprint. Changes to dependencies trigger a reinstall; edits restricted to scripts preserve `node_modules` (`[docs/preview-runtime.md:59-61]`).
* **Timeouts & Failures**: Installations are constrained by a 2-minute limit; spawned servers must respond within 30 seconds (`[docs/preview-runtime.md:68-70]`). Failed installations leave a pending marker for a clean retry (`[docs/preview-runtime.md:67]`).

Sources: `docs/preview-runtime.md:48-73`, `src/daemon/preview.ts:19-24`

---

## 3. Static Preview Serving & Routing

For `Static files` mode or bundled web plugin outputs, `startStaticPreview()` provisions an HTTP server (`[src/daemon/preview-static.ts:31]`) backed by Node's built-in `http` module (`[src/daemon/preview-static.ts:1]`).

```mermaid
graph TD
    sub6[""Static Preview Pipeline""]
    Incoming["Incoming HTTP Request"] --> MethodCheck{"GET or HEAD?"}
    MethodCheck -- "No" --> Reject405["405 Method Not Allowed"]
    MethodCheck -- "Yes" --> PathSanitize["Decode & Resolve Path"]
    PathSanitize --> SecurityCheck{"Contains node_modules or .?"}
    SecurityCheck -- "Yes" --> Reject403["403 Forbidden"]
    SecurityCheck -- "No" --> StatCheck{"Is Directory?"}
    StatCheck -- "Yes" --> RedirectSlash["Redirect with Trailing Slash (301)"]
    StatCheck -- "No" --> StreamFile["Serve File with MIME Type & Byte Range"]
```
Sources: `src/daemon/preview-static.ts:31-127`, `test/preview-static.test.ts:30-157`

### Security and Protocol Features
* **Path Traversal Protection**: Paths matching `.private`, `node_modules` segments, or resolving outside the root directory return `403 Forbidden` (`[src/daemon/preview-static.ts:46-50]`, `[src/daemon/preview-static.ts:68-72]`).
* **Media Seeking (Byte Ranges)**: `byteRange()` parses incoming `Range` headers to serve partial content (`206 Partial Content`), enabling video and audio seeking (`[src/daemon/preview-static.ts:82-99]`, `[src/daemon/preview-static.ts:130-137]`).
* **Case-Insensitive MIME Matching**: Extension lookups normalize filenames via `.toLowerCase()` to support uppercase/mixed-case bundles like `.JS`, `.CsS`, or `.WASM` (`[src/daemon/preview-static.ts:35-37]`, `[src/daemon/preview-static.ts:94]`).

Sources: `docs/preview-runtime.md:31-39`, `src/daemon/preview-static.ts:7-138`, `test/preview-static.test.ts:159-178`

---

## 4. Preview Proxy & Diagnostics Bridge

To monitor runtime errors, inject live-reload streams, and capture click-to-inspect positions without modifying project source code, `createPreviewProxy()` interposes a local loopback proxy (`[src/daemon/preview-proxy.ts:43-68]`).

```mermaid
graph TD
    sub7[""Preview Proxy & Diagnostic Flow""]
    BrowserClient["Renderer / Browser Client"] --> ProxyServer["createPreviewProxy() Server"]
    ProxyServer --> RouteCheck{"Is Bridge or Asset Request?"}
    RouteCheck -- "Yes" --> HandleBridge["Serve Script / SSE / DevTools Bridge"]
    RouteCheck -- "No" --> RewriteHeaders["Rewrite Origin & Referer Headers"]
    RewriteHeaders --> Upstream["Forward to Upstream Target Server"]
    Upstream --> ResponseFilter["Capture HTTP Response / Error Diagnostics"]
    ResponseFilter --> Publish["publish() -> RuntimeEventBus"]
```
Sources: `src/daemon/preview-proxy.ts:30-181`, `test/preview-proxy.test.ts:1-50`

### Diagnostic and Telemetry Tracking
* **Client and Source Mapping**: The proxy keeps track of active documents, routing client states, and associating error stacks with specific source files and line positions (`[src/daemon/preview-proxy.ts:77-86]`).
* **Diagnostic Thresholds**: Up to 32 failures are tracked simultaneously (`[src/daemon/preview-proxy.ts:160]`), periodically broadcasting updates to the runtime event bus.

Sources: `src/daemon/preview-proxy.ts:70-163`, `test/preview-proxy.test.ts:1-80`

---

## 5. Web Game Player Window & Renderer Shell

The desktop shell integrates game runtimes inside Electron containers using `WebGamePlayerWindows` (`[src/desktop/web-game-player.ts:45]`). 

### View Migration and Persistence
* **View Reuse**: A running game instance maintains its internal state and `WebContentsView` (`[src/desktop/web-game-player.ts:12]`) when transitioning between an inline panel inside the React editor shell and an independent floating Play window.
* **Aspect Ratio Preservation**: Windows evaluate display dimensions using `screen.getDisplayMatching()` or cursor positioning, sizing frames to match constraints (such as mobile landscape layouts like `667:375`) without terminating the underlying game process (`[src/desktop/web-game-player.ts:78-95]`, `[docs/preview-runtime.md:106-110]`).
* **Recording and Color Filters**: Active video recording modes temporarily bypass active color correction filters and modify window title states (`[src/desktop/web-game-player.ts:128-149]`).

Sources: `src/desktop/web-game-player.ts:45-152`, `test/web-game-player.test.ts:77-126`

---

# Page: Playtest & game_use

# Playtest & game_use

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/README.md
- docs/runtime.md
- plugins/web-game-studio/skills/game-playtest/SKILL.md
- src/daemon/playtest-driver.ts
- src/daemon/playtest-tools.ts
- src/daemon/projects.ts
- src/desktop/playtest-driver.ts
- src/renderer/playable-playtest.tsx
- src/renderer/playtest.tsx
- src/shared/playtest.ts
- test/desktop-playtest-driver.test.ts
- test/playable-editor-playtest.test.tsx
- test/playable-playtest-controls.test.tsx
- test/playtest-driver.test.ts
- test/playtest-tools.test.ts
- test/projects.test.ts

</details>



This page covers the technical implementation of OhMyGame's local playtesting system, including the `PlaytestPage` React component, the desktop-side `ElectronPlaytestDriver`, viewport fitting policies, agent-facing `game_use` tools, and interactive playtest controls bridging editor actions to running game windows.

---

## 1. Playtest Renderer Page & Lifecycle

The playtest renderer (`src/renderer/playtest.tsx`) bootstraps the game runtime inside an isolated view or separate window. It verifies whether a project supports web runtimes via `getNodeRuntime(projectId)` and ensures a live preview server is running via `ensureProjectPreview(projectId)` [src/renderer/playtest.tsx:37-51]().

### State Management & Runtime Loading

`PlaytestPage` manages several states:
- `playable`: Tracks whether the runtime is `loading`, `ready` (with a `NodePlayerDefinition` and preview `page` URL), or in an `error` state (e.g., `no-scenes`, `needs-upgrade`, or `unavailable`) [src/renderer/playtest.tsx:26-30]().
- `snapshot`: Holds the latest `NodeRuntimeSnapshot` reported by the running node [src/renderer/playtest.tsx:13]().
- `history`: Maintains a `PlayableStateHistory` reference to record state transitions over time [src/renderer/playtest.tsx:19]() [src/renderer/playable-playtest.tsx:5]().

```mermaid
graph TD
  A["PlaytestPage"] --> B["getNodeRuntime"]
  B --> C{"Is Web Runtime?"}
  C -- Yes --> D["ensureProjectPreview"]
  C -- No --> E["ErrorState (needs-upgrade)"]
  D --> F["NodePlayer (Ready)"]
  
  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
```
Sources: `src/renderer/playtest.tsx:32-54`

---

## 2. Desktop Playtest Driver (`ElectronPlaytestDriver`)

The desktop driver (`src/desktop/playtest-driver.ts`) implements the `GameRuntimeAdapter` interface, allowing the AI agent to drive game previews via Electron `BrowserWindow` instances [src/desktop/playtest-driver.ts:56-58]().

### Window Isolation and Security
Each playtest session spawns a dedicated `BrowserWindow` with strict security constraints:
- Sandboxed and isolated context (`sandbox: true`, `contextIsolation: true`, `nodeIntegration: false`) [src/desktop/playtest-driver.ts:132-135]().
- Partition isolation (`partition: ohmygame-playtest-${id}`) to segregate game storage and cookies [src/desktop/playtest-driver.ts:137]().
- Cross-origin navigation blocking (locks navigation to the session origin) [src/desktop/playtest-driver.ts:155-157]().
- Console message capture forwarded to session logs [src/desktop/playtest-driver.ts:161-169]().

```mermaid
graph TD
  A["ElectronPlaytestDriver.request"] --> B{"Operation Type"}
  B -- open --> C["BrowserWindowCreation"]
  C --> D["PartitionIsolation"]
  C --> E["ConsoleInterceptor"]
  B -- act --> F["ExecuteJavaScript / CDP"]
  B -- capture --> G["CapturePage JPEG"]
  
  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
  style G fill:none,stroke:#000,stroke-width:2px
```
Sources: `src/desktop/playtest-driver.ts:87-140`

---

## 3. Agent Playtest Tools (`game_use`)

The agent interacts with games via the `game_use` tool defined in `src/daemon/playtest-tools.ts` and specified by `src/shared/playtest.ts` [src/daemon/playtest-tools.ts:77-111]() [src/shared/playtest.ts:20-21]().

### Supported Operations
The tool supports a strict set of operations governed by capability checks (`supportsGameUseOperation`):
- `open`: Initializes a session with a target URL or path and a specified `viewport` [src/shared/playtest.ts:20]() [src/shared/playtest.ts:70-74]().
- `inspect`: Retrieves the current DOM elements, canvases, console logs, and network errors [src/shared/playtest.ts:20]() [src/shared/playtest.ts:136-146]().
- `act`: Executes a sequence of input actions (`click`, `type`, `press`, `touch`, `wait`, `resize`) [src/shared/playtest.ts:20]() [src/shared/playtest.ts:83-91]().
- `capture`: Takes a compressed JPEG screenshot and runs bitmap analysis (`opaqueRatio`, `luminanceMean`, `likelyBlank`) [src/shared/playtest.ts:20]() [src/shared/playtest.ts:148-173]().
- `captureFrame`: Reruns the game from the start to frame `N` (plugin runtimes) [src/shared/playtest.ts:16-19]().
- `recordStart` / `recordStop`: Records short video clips of gameplay (up to 60 seconds) and saves them to the asset library [plugins/web-game-studio/skills/game-playtest/SKILL.md:31]().
- `close`: Terminates the session [src/shared/playtest.ts:20]().

Sources: `src/daemon/playtest-tools.ts:77-111`, `src/shared/playtest.ts:20-59`

---

## 4. Playtest Controls & Cross-Window State Sharing

The `PlaytestControls` component (`src/renderer/playable-playtest.tsx`) provides UI actions such as reloading, replaying, or clearing state memory (`replay`, `forget-seen`) [src/renderer/playable-playtest.tsx:63-138]().

### Cross-Window Request Bridge
Since the editor and playtest runner may operate in different windows or browser contexts, commands are synchronized using `localStorage` event listeners:
- `requestPlaytest(projectId, request)`: Serializes commands (`start`, `replay`, `forget-seen`, `open`) into local storage [src/renderer/playable-playtest.tsx:25-27]().
- `usePlaytestRequests(projectId, onRequest)`: Listens to `storage` events and executes pending control signals [src/renderer/playable-playtest.tsx:48-60]().
- `requestAskAgent(projectId, text)`: Passes failure diagnostics or contextual questions from the playtest overlay directly to the agent chat timeline [src/renderer/playable-playtest.tsx:143-145]().

Sources: `src/renderer/playable-playtest.tsx:25-60`, `src/renderer/playable-playtest.tsx:63-138`, `src/renderer/playable-playtest.tsx:143-145`

---

# Page: Publishing & Community

# Publishing & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config/preinstalled-plugins.json
- docs/plugin-logos.md
- scripts/prepare-preinstalled-plugins.ts
- src/daemon/plugin-conversion.ts
- src/daemon/publish/archive.ts
- src/daemon/publish/client.ts
- src/daemon/publish/community-routes.ts
- src/daemon/publish/local.ts
- src/renderer/community-filters.tsx
- src/renderer/community-game-card.tsx
- src/renderer/community-profile.tsx
- src/renderer/games.tsx
- src/renderer/publish-dialog.tsx
- src/shared/publish-v1.ts
- test/archive.test.ts
- test/community-game-card.test.tsx
- test/community-profile.test.tsx
- test/preinstalled-plugins.test.ts
- test/project-cover-api.test.ts
- test/publish-cover-controls.test.tsx
- test/publish-dialog.test.tsx
- test/publish.test.ts

</details>



This wiki page covers the publishing and community subsystem of OhMyGame, detailing how local projects are bundled into standardized publish artifacts, uploaded via the remote publishing client, hosted and tracked through community backend routes, managed via the `PublishDialog` with cover rendering, and browsed through the community games UI and user profiles.

---

## 1. Publish Archive & Artifact Builder

Projects are prepared for distribution using the `ArtifactBuilder` class [src/daemon/publish/archive.ts:36-100](). Depending on project type (e.g. `web-game`, `general`, `interactive-story`), the builder checks buildability [src/daemon/publish/archive.ts:102-105](), resolves startup directories [src/daemon/publish/archive.ts:107-113](), packages interactive stories via web story builders [src/daemon/publish/archive.ts:119-143](), and compiles dependency packs.

Artifacts enforce a maximum size limit (`PUBLISH_ARTIFACT_MAX_BYTES` is 100MB) [src/shared/publish-v1.js:2](). Covers are embedded or stored alongside the deployment at `__ohmygame/cover.webp` (`PUBLISH_GAME_COVER_PATH`) [src/shared/publish-v1.js:3](). Project configuration files like `.env` and `ohmygame.json` are systematically stripped from published outputs to prevent credential leaks [test/publish.test.ts:84-84], [test/archive.test.ts:98-110]().

```mermaid
graph TD
    Project["ProjectState (src/shared/contracts.ts)"] -->|Checked by| Assert["assertBuildable() (src/daemon/publish/archive.ts)"]
    Assert -->|Resolves Source| Source["Workspace or Startup Directory"]
    Source -->|Optimizes Media & Zips| Builder["ArtifactBuilder.create() (src/daemon/publish/archive.ts)"]
    Builder -->|Injects Cover| CoverPath["PUBLISH_GAME_COVER_PATH (src/shared/publish-v1.js)"]
    CoverPath -->|Produces Buffer| Artifact["ZIP Artifact Buffer"]
```

**Sources:**
- `src/daemon/publish/archive.ts:36-143`
- `src/shared/publish-v1.js:1-4`
- `test/archive.test.ts:98-110`

---

## 2. Remote Publisher Client & Daemon Integration

The `RemotePublisher` class handles communication with the remote OhMyGame cloud infrastructure [src/daemon/publish/client.ts:40-155](). It handles authentication tokens, idempotency keys, and multipart form uploads.

Because artifact uploads can be large and slow over consumer connections, `RemotePublisher` configures a custom `uploadDispatcher` using `undici` to extend `headersTimeout` and `bodyTimeout` to 10 minutes (`UPLOAD_TIMEOUT_MS = 10 * 60_000`) [src/daemon/publish/client.ts:16-26](). Deployments are tracked via SHA-256 hashes of the artifact buffer (`artifactSha256`) [src/daemon/publish/client.ts:57-59]().

```mermaid
graph TD
    PublishCall["RemotePublisher.publish() (src/daemon/publish/client.ts)"] -->|Computes Hash| Sha["artifactSha256 Hash"]
    Sha -->|Creates or Fetches Game| GameReq["#game() (src/daemon/publish/client.ts)"]
    GameReq -->|Uploads Multipart Form| DeployReq["#createDeployment() (src/daemon/publish/client.ts)"]
    DeployReq -->|Uses uploadDispatcher| Undici["Undici Dispatcher (10m Timeout)"]
    Undici -->|Returns Result| PublishRes["PublishResult (src/shared/contracts.ts)"]
```

**Sources:**
- `src/daemon/publish/client.ts:1-163`

---

## 3. Community Backend Routes & Contracts

Community data contracts are shared across the desktop daemon and cloud backend (`src/shared/publish-v1.js`) [src/shared/publish-v1.js:1-123](). 

Key data models include:
- `PublishGame`: Metadata representing a published game entry (`id`, `publisherId`, `title`, `description`, `playUrl`) [src/shared/publish-v1.js:13-22]().
- `PublishDeployment`: Specific immutable builds linked to a game (`id`, `gameId`, `artifactSha256`, `versionUrl`, `coverUrl`) [src/shared/publish-v1.js:24-31]().
- `CommunityGameStats`: Real-time engagement counters (`viewCount`, `likeCount`, `liked`) [src/shared/publish-v1.js:62-67]().
- `CommunityProfile`: Author metadata and their managed game listings (`author`, `games`, `totalLikes`) [src/shared/publish-v1.js:74-78]().

Games can be toggled between `listed` and `unlisted` status using `PublishCommunityListing` statuses [src/shared/publish-v1.js:38-41]().

**Sources:**
- `src/shared/publish-v1.js:1-123`

---

## 4. Publish Dialog & Cover Pipeline

The `PublishDialog` component (`src/renderer/publish-dialog.tsx`) provides the user interface for publishing and updating projects [src/renderer/publish-dialog.tsx:16-26](). 

Key capabilities:
- **Metadata Editing**: Modifying project title and description [src/renderer/publish-dialog.tsx:31-32]().
- **Cover Management**: Projects support automatic cover extraction or custom WebP cover uploads [src/renderer/publish-dialog.tsx:33-36](). Selected images are processed via `imageToWebP` [src/renderer/publish-dialog.tsx:4-4, 111-111]().
- **Cover Modes**: Toggling between automatic generation and custom user-provided covers through `setProjectCoverMode` [src/renderer/publish-dialog.tsx:146-146]().

```mermaid
graph TD
    UserAction["User Interacts with PublishDialog (src/renderer/publish-dialog.tsx)"] -->|Selects Image File| ImageProc["imageToWebP() (src/renderer/image.js)"]
    ImageProc -->|Produces Blob| PendingCover["Pending Cover State"]
    PendingCover -->|User Clicks Apply| ApplyCover["setProjectCover() (src/renderer/publish-dialog.tsx)"]
    ApplyCover -->|Saves to Daemon| DaemonStore["Project Cover Storage"]
```

**Sources:**
- `src/renderer/publish-dialog.tsx:1-166`
- `test/publish-dialog.test.tsx`

---

## 5. Games Browsing UI & Profiles

The renderer shell includes comprehensive UI for exploring community-published games and profiles (`src/renderer/games.tsx` [src/renderer/games.tsx:20-122](), `src/renderer/community-game-card.tsx` [src/renderer/community-game-card.tsx:15-93](), and `src/renderer/community-profile.tsx`).

- **`GamesPage`**: Lists explore games with filter toolbars and query parameters (`CommunitySearch`, `CommunityToolbar`) [src/renderer/games.tsx:29-30](). Implements automatic background refresh staling checks (`COMMUNITY_REFRESH_AFTER_MS = 60_000`) [src/renderer/games.tsx:18-18, 69-83]().
- **`GameGrid` & `GameTile`**: Renders responsive card grids where each tile lazy-loads its cover image upon entering the viewport using `useNearViewport` [src/renderer/community-game-card.tsx:15-56]().
- **`GameStats`**: Manages view counts, like toggling, rate-limit handling, and optimistic UI updates for game engagement [src/renderer/community-game-card.tsx:120-194]().

```mermaid
graph TD
    GamesPage["GamesPage (src/renderer/games.tsx)"] -->|Passes List| GameGrid["GameGrid (src/renderer/community-game-card.tsx)"]
    GameGrid -->|Renders Tile| GameTile["GameTile (src/renderer/community-game-card.tsx)"]
    GameTile -->|Intersection Check| NearViewport["useNearViewport() (src/renderer/asset-gallery.js)"]
    NearViewport -->|Triggers Fetch| CoverFetch["useGameCover() (src/renderer/community-game-card.tsx)"]
    CoverFetch -->|Displays Blob/URL| RenderImg["<img> Community Cover"]
```

**Sources:**
- `src/renderer/games.tsx:20-142`
- `src/renderer/community-game-card.tsx:15-93`
- `src/renderer/community-profile.tsx`

---

# Page: Plugin Platform

# Plugin Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/plugins.md
- src/daemon/plugin-services.ts
- src/renderer/locales/en.ts
- src/renderer/locales/zh-CN.ts
- src/renderer/plugin-store.tsx
- src/renderer/plugins.tsx
- src/shared/plugins.ts
- test/plugin-catalog-api.test.ts
- test/plugin-catalog-view.test.tsx
- test/plugin-library-ui.test.tsx

</details>



The OhMyGame plugin platform provides an extensible architecture that allows developers and AI agents to expand the capabilities of the desktop application. Plugins can introduce new project types, agent skills, model providers, MCP servers, custom UI panels, and tools [docs/plugins.md:3-4](). Every plugin operates under a explicit permission model (grants) and can be enabled globally across matching projects or overridden per project [docs/plugins.md:5-9](). 

The architecture coordinates package resolution, isolation via node child processes, marketplace synchronization, and bundled engine integrations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Plugin Store UI"] --> B["Browse & Install Plugins"]
        C["Plugin Builder AI"] --> D["Create & Package Plugins"]
    end

    subgraph "Code Entity Space"
        E["PluginServices" / "src/daemon/plugin-services.ts"] --> F["ExtensionHosts" / "src/daemon/extension-hosts.ts"]
        E --> G["PluginIndex" / "src/daemon/plugin-index.ts"]
        E --> H["NativePlugins" / "src/daemon/native-plugins.ts"]
    end

    A --> E
    D --> E

    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
Sources: [docs/plugins.md:3-12](), [src/daemon/plugin-services.ts:48-56]()

---

## 8.1. PluginServices & Manifests

The core plugin lifecycle and metadata indexing are managed within the daemon process [docs/plugins.md:53-56](). Each plugin package defines its structure, permissions, and contributions via a manifest located at `.ohmygame-plugin/plugin.json` [docs/plugins.md:3-4](). `PluginServices` and associated modules handle manifest validation, dependency resolution, capability grants, and project configuration bindings [src/daemon/plugin-services.ts:48-55]().

For details, view [PluginServices & Manifests](#8.1).

Sources: [docs/plugins.md:53-70](), [src/daemon/plugin-services.ts:48-56]()

---

## 8.2. Extension Hosts & Native Plugins

To ensure application stability and security, native plugin code and extension execution are isolated from the main daemon process [docs/plugins.md:94-96](). Each project spawns dedicated child process extension hosts that manage native activation contexts, project-specific write locks, file system hooks, and Model Context Protocol (MCP) server integration [docs/plugins.md:96-107]().

For details, view [Extension Hosts & Native Plugins](#8.2).

Sources: [docs/plugins.md:91-105]()

---

## 8.3. Plugin Store, Sources & Market

The platform provides a decentralized distribution model through local directories, GitHub repositories, npm registries, and a signed central plugin marketplace index [docs/plugins.md:10-12](). The renderer workspace offers tabs for installed plugins, discovery feeds, and personal authoring collections, backed by daemon inspection and installation endpoints [docs/plugins.md:16-36]().

For details, view [Plugin Store, Sources & Market](#8.3).

Sources: [docs/plugins.md:14-37](), [test/plugin-catalog-api.test.ts:16-24]()

---

## 8.4. Plugin Authoring: Builder, CLI & UI Kit

Plugin authors can bootstrap and package new extensions using the interactive AI Plugin Builder UI, command-line interface packages (`@ohmygame/plugin-cli`), and web component UI kits (`@ohmygame/plugin-ui`) [docs/plugins.md:10-11](). These authoring utilities streamline schema creation, asset packing, icon generation, and frame protocol communication.

For details, view [Plugin Authoring: Builder, CLI & UI Kit](#8.4).

Sources: [docs/plugins.md:10-11](), [src/renderer/plugins.tsx:2-7]()

---

## 8.5. Bundled Engine Plugins & Skills

The codebase ships with a robust collection of built-in engine integrations, templates, and domain-specific skills housed in the `plugins/` directory [docs/plugins.md:85-89](). These cover major game engines and creative suites (such as Godot, Unity, Unreal, Cocos, Blender, Aseprite, Tiled, and Three.js) along with localized skill markdown conventions [docs/plugins.md:85-89]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        I["Game Engine Integration"] --> J["Web Game Studio"]
        I --> K["External Engines (Unity, Unreal, Godot)"]
    end

    subgraph "Code Entity Space"
        L["bundledOff / BUNDLED_PLUGINS_OFF" / "src/daemon/plugin-services.ts"] --> M["PluginServices.ready()" / "src/daemon/plugin-services.ts"]
        M --> N["PluginIndex" / "src/daemon/plugin-index.ts"]
    end

    J --> L
    K --> L

    style L fill:none,stroke:#000,stroke-width:2px
    style M fill:none,stroke:#000,stroke-width:2px
    style N fill:none,stroke:#000,stroke-width:2px
```
Sources: [docs/plugins.md:85-90](), [src/daemon/plugin-services.ts:119-144]()

For details, view [Bundled Engine Plugins & Skills](#8.5).

Sources: [docs/plugins.md:85-90](), [src/daemon/plugin-services.ts:119-144]()

---

# Page: PluginServices & Manifests

# PluginServices & Manifests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/plugins.md
- schemas/plugin-2.json
- src/daemon/canvas-plugin-runner.ts
- src/daemon/extension-host-process.ts
- src/daemon/extension-hosts.ts
- src/daemon/native-plugins.ts
- src/daemon/plugin-index.ts
- src/daemon/plugin-logs.ts
- src/daemon/plugin-model-providers.ts
- src/daemon/plugin-runtime.ts
- src/daemon/plugin-services.ts
- src/renderer/locales/en.ts
- src/renderer/locales/zh-CN.ts
- src/renderer/plugin-store.tsx
- src/renderer/plugins.tsx
- src/renderer/project-plugin-contributions.tsx
- src/shared/extension-host-protocol.ts
- src/shared/plugin-manifest.ts
- src/shared/plugins.ts
- test/bundled-plugins.test.ts
- test/extension-hosts.test.ts
- test/plugin-catalog-api.test.ts
- test/plugin-catalog-view.test.tsx
- test/plugin-library-ui.test.tsx
- test/plugin-logs.test.ts
- test/plugin-manifest.test.ts
- test/plugin-runtime.test.ts

</details>



## Overview & Core Architecture of Plugin Services

The OhMyGame plugin platform is coordinated by the `PluginServices` class defined in `[src/daemon/plugin-services.ts]()`. This daemon-side service orchestrates installed packages, permission grants, user configuration, extension host routing, and logging. 

`PluginServices` acts as the central facade, lazy-loading its sub-services upon first access so that the application can boot successfully even when running in minimal or uninitialized environments.

The core sub-components managed by `PluginServices` include:
- `PluginIndex`: Manages the index of installed packages, reading from disk and indexing metadata (`[src/daemon/plugin-index.ts]()`).
- `PluginGrants`: Enforces security boundaries, tracking capability permissions, global enablement status (`enabled`), and per-project scope overrides (`everyProject`) (`[src/daemon/project-plugins.ts]()`).
- `PluginValues`: Persists encrypted or plain user configuration values (`[src/daemon/plugin-values.ts]()`).
- `PluginLogs`: Captures, redacts, and streams runtime diagnostic logs emitted by plugins (`[src/daemon/plugin-logs.ts]()`).
- `ExtensionHosts`: Spawns and supervises per-project Node.js child processes executing native plugin code (`[src/daemon/extension-hosts.ts]()`).

```mermaid
graph TD
  PS["PluginServices (src/daemon/plugin-services.ts)"] --> PI["PluginIndex (src/daemon/plugin-index.ts)"]
  PS --> PG["PluginGrants (src/daemon/project-plugins.ts)"]
  PS --> PV["PluginValues (src/daemon/plugin-values.ts)"]
  PS --> PL["PluginLogs (src/daemon/plugin-logs.ts)"]
  PS --> EH["ExtensionHosts (src/daemon/extension-hosts.ts)"]
```

Sources: `[src/daemon/plugin-services.ts]()`, `[src/daemon/plugin-index.ts]()`, `[src/daemon/project-plugins.ts]()`, `[src/daemon/plugin-logs.ts]`, `[src/daemon/extension-hosts.ts]()`

---

## Manifest Schema & Validation (`plugin.json`)

Every plugin package must contain a manifest located at `.ohmygame-plugin/plugin.json` (`[src/shared/plugins.ts:103-103]()`). The schema is defined using TypeBox in `[src/shared/plugin-manifest.ts]()` and compiled into `schemas/plugin-2.json`.

### Key Manifest Fields and Rules
- **Identifier**: Formats IDs strictly as `publisher/name`. Reserved publishers (`PERSONAL_PUBLISHER`) are validated (`[src/shared/plugin-manifest.ts:12-12]()`).
- **API Version Compatibility**: Plugins declare required engine APIs using `engines["ohmygame-api"]`. This is evaluated against `PLUGIN_HOST_API_VERSION` (`[src/shared/plugin-manifest.ts:20-20]`). When minor versions increment, backward-compatible additions are recognized; incompatible versions prompt the user to update.
- **Capabilities**: Explicitly declare permissions required by the plugin, such as `native`, `project.selection`, `project.files` (`read`/`write`), `composer`, `project.history`, `project.usage`, `agent`, `game`, `network`, `secrets`, and `processes` (`[src/shared/plugin-manifest.ts:126-161]()`).
- **Contributions (`contributes`)**: Declarative extensions provided by the plugin, including tools, Model Context Protocol (MCP) servers, UI panels, commands, project types, canvas nodes, and custom model providers.

Sources: `[src/shared/plugins.ts]`, `[src/shared/plugin-manifest.ts]()`

---

## Project Resolution & Feature Toggles

Plugins operate within specific project scopes. The daemon resolves which plugins are active for a given project directory by combining the global plugin grants with the project's local manifest file, `ohmygame.json` (`[src/shared/project-file.ts]()`).

### Resolution Logic (`resolveProjectPlugins`)
- **`ohmygame.json`**: Each project root contains `ohmygame.json`, which defines the project type and explicitly pins or overrides plugin versions (`[src/shared/project-file.ts]()`, `[src/daemon/project-plugins.ts]()`). A value of `true` indicates the newest version (for plugins requiring no special grants), `false` disables the plugin locally, and an explicit version string pins a specific release.
- **`everyProject` Switch**: Users can toggle a plugin to run across all matching projects (`[src/daemon/project-plugins.ts:36-36]()`).
- **Safe Mode & Bundled Defaults**: When running in safe mode (`safeMode`), plugins are suppressed. Additionally, bundled plugins marked as experimental or in beta are included in `BUNDLED_PLUGINS_OFF` (`[src/daemon/plugin-services.ts:119-128]()`), keeping them disabled by default until explicitly enabled by the user.

```mermaid
graph TD
  REQ["Client Request"] --> RP["resolveProjectPlugins (src/daemon/project-plugins.ts)"]
  RP --> PF["ProjectFile ohmygame.json (src/shared/project-file.ts)"]
  RP --> PG["PluginGrants grants.json"]
  RP --> BK["BUNDLED_PLUGINS_OFF (src/daemon/plugin-services.ts)"]
  RP --> RES["Resolved Project Plugins State"]
```

Sources: `[src/daemon/project-services.ts]`, `[src/daemon/project-plugins.ts]()`, `[src/shared/project-file.ts]()`

---

## Logs, Runtime & Model Providers

### Logging & Diagnostics
Plugin logs are captured and managed by `PluginLogs` (`[src/daemon/plugin-logs.ts]()`). To prevent accidental leakage of sensitive environment variables or authorization headers, `redactCredentials()` sanitizes log streams before they are exposed to the UI or stored on disk (`[src/daemon/plugin-logs.ts:32-32]()`). Logs can be inspected via daemon routes or viewed in real-time through renderer dialogs.

### Model Providers Integration
Plugins can contribute custom AI model providers (`modelProviders`) through their manifests. These are indexed and handled by `[src/daemon/plugin-model-providers.ts]()`, allowing extension hosts or native drivers to expose specialized cloud or local models to the OhMyGame agent runtime.

Sources: `[src/daemon/plugin-logs.ts]`, `[src/daemon/plugin-model-providers.ts]()`

---

# Page: Extension Hosts & Native Plugins

# Extension Hosts & Native Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- schemas/plugin-2.json
- src/daemon/canvas-plugin-runner.ts
- src/daemon/conversation-cache.ts
- src/daemon/extension-host-process.ts
- src/daemon/extension-hosts.ts
- src/daemon/native-plugins.ts
- src/daemon/plugin-index.ts
- src/daemon/plugin-mcp-host.ts
- src/daemon/session-shutdown.ts
- src/daemon/tool-output.ts
- src/renderer/project-plugin-contributions.tsx
- src/shared/extension-host-protocol.ts
- src/shared/plugin-manifest.ts
- test/conversation-cache.test.ts
- test/extension-hosts.test.ts
- test/plugin-manifest.test.ts
- test/plugin-mcp-host.test.ts

</details>



This page details the implementation of per-project extension host child processes, IPC communication protocols, native plugin activation, the canvas plugin runner, and the Model Context Protocol (MCP) integration host within the OhMyGame daemon.

## 1. Extension Host Process Architecture & Supervision

The OhMyGame daemon isolates native plugin code execution from the main daemon process by spawning independent child processes via `node:child_process.fork()` [src/daemon/extension-hosts.ts:1](). Each scope (either `"app"` or a specific project key) maintains its own extension host lifecycle managed by the `ExtensionHosts` class [src/daemon/extension-hosts.ts:74, 915]. 

The daemon enforces resource and stability boundaries through several supervisory mechanisms:
- **Idle Timeouts**: Hosts with no calls in flight are terminated after `idleMs` (default 5 minutes) [src/daemon/extension-hosts.ts:53, 175].
- **Heap Limits**: V8 heap limits are enforced per host using `--max-old-space-size` flags derived from `maxHeapMb` configuration [src/daemon/extension-hosts.ts:65, 193-200]. Exceeding this triggers a host crash.
- **Quarantine Logic**: Repeated crashes or hangs within a `crashWindowMs` window exceeding `crashLimit` result in the offending plugin being quarantined [src/daemon/extension-hosts.ts:62-64].
- **Child Script Execution**: The runtime forks `extension-host-process.ts`, which listens for IPC messages, initializes asynchronous context logging (`AsyncLocalStorage`), and manages plugin exports such as `activate()` [src/daemon/extension-host-process.ts:1, 23-39, 131].

```mermaid
graph TD
    Daemon["DaemonProcess (src/daemon/app.js)"] -->|"fork()"| ExtensionHosts["ExtensionHosts (src/daemon/extension-hosts.ts)"]
    ExtensionHosts -->|"IPC Channel"| HostProc["ExtensionHostProcess (src/daemon/extension-host-process.ts)"]
    HostProc -->|"AsyncLocalStorage"| PluginLog["PluginConsoleLogger"]
    ExtensionHosts -->|"Supervision / Quota"| Quarantined["QuarantineManager"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Natural Language to Code Entity Space mapping the daemon supervisory architecture.*

Sources: `src/daemon/extension-hosts.ts`, `src/daemon/extension-host-process.ts`

---

## 2. IPC Protocol & Request/Response Flow

Communication between the daemon and extension host child processes utilizes Node.js IPC channels governed by message types defined in `src/shared/extension-host-protocol.ts`. Requests such as `activate`, `invoke`, `deactivate`, and `stats` follow a request-response cycle mapped via unique integer IDs [src/daemon/extension-hosts.ts:147-156].

Data transferred across the channel is guarded against memory exhaustion and message size bounds:
- **Message Size Limits**: `HOST_MESSAGE_MAX_CHARS` truncates oversized log outputs [src/daemon/extension-host-process.ts:8, 123-126].
- **Cancellation & Grace Periods**: Pending operations can be aborted via `AbortSignal`. If a cancelled call or stopping host fails to settle within `cancelGraceMs`, the underlying child process is forcibly terminated [src/daemon/extension-hosts.ts:58-61].

```mermaid
graph TD
    Invoker["NativePlugins.callTool()"] -->|"invoke()"| SendReq["ExtensionHosts.invoke()"]
    SendReq -->|"HostRequest (IPC)"| Child["extension-host-process.ts"]
    Child -->|"Execute Tool Handler"| Tool["ToolHandler"]
    Tool -->|"HostMessage (result/error)"| SendReq
    SendReq -->|"Promise Resolution"| Invoker

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: IPC request/response message passing flow between daemon components and extension host processes.*

Sources: `src/daemon/extension-hosts.ts`, `src/daemon/extension-host-process.ts`, `src/shared/extension-host-protocol.ts`

---

## 3. Native Plugin Activation & Execution

The `NativePlugins` class coordinates invocation of tools, native commands, and project-type hooks [src/daemon/native-plugins.ts:91]. Before executing any code, `NativePlugins` validates plugin versions against the project state, inspects manifest capabilities, and checks security grants [src/daemon/native-plugins.ts:120-155].

Plugin packages expose an `activate(context)` entry point [src/test/extension-hosts.test.ts:50]. The runtime passes a `PluginContext` object containing:
- Project folder path references (`context.project`) [src/test/extension-hosts.test.ts:86].
- Tool registration methods (`context.registerTool()`) [src/test/extension-hosts.test.ts:52].
- Command registrations (`context.registerCommand()`) [src/test/extension-hosts.test.ts:106].
- Disposal callbacks (`context.onDispose()`) [src/test/extension-hosts.test.ts:107].
- Game session controllers (`context.game`) [src/test/extension-hosts.test.ts:155].

Sources: `src/daemon/native-plugins.ts`, `test/extension-hosts.test.ts`

---

## 4. Canvas Plugin Runner & Media Ingestion

Canvas nodes contributed by plugins are executed via the `canvasPluginRunner` factory [src/daemon/canvas-plugin-runner.ts:23]. 

The execution pipeline handles data isolation and asset persistence:
1. **Directory Preparation**: Creates a temporary working directory via `mkdtemp` for the node's file inputs and outputs [src/daemon/canvas-plugin-runner.ts:25-26].
2. **Parameter Preparation**: Validates and serializes node parameters and file paths using `canvasNodeParams` and `canvasNodeInputs` [src/daemon/canvas-plugin-runner.ts:34].
3. **Execution**: Invokes the underlying native plugin command through `NativePlugins.runCanvasNode()` [src/daemon/canvas-plugin-runner.ts:28].
4. **Validation**: Enforces size caps (`CANVAS_NODE_OUTPUT_MAX_BYTES` = 512MB) and character limits (`CANVAS_NODE_TEXT_MAX_LENGTH` = 100,000) [src/daemon/canvas-plugin-runner.ts:14, 16, 43, 54].
5. **Asset Ingestion**: Validates output file types against media metadata specifications (`mediaFileInfo`) and imports valid files into the `AssetLibrary` with a generated source key [src/daemon/canvas-plugin-runner.ts:55-58].

Sources: `src/daemon/canvas-plugin-runner.ts`

---

## 5. Plugin MCP Host Integration

The plugin Model Context Protocol (MCP) host (`src/daemon/plugin-mcp-host.ts`) bridges native plugin tools into external MCP-compatible agent clients. It translates plugin tool definitions and schemas into standard MCP tool descriptions, allowing AI agents to discover and execute native plugin capabilities securely within the project context.

Sources: `src/daemon/plugin-mcp-host.ts`

---

# Page: Plugin Store, Sources & Market

# Plugin Store, Sources & Market

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config/preinstalled-plugins.json
- docs/plugin-logos.md
- docs/ui-languages.md
- scripts/prepare-preinstalled-plugins.ts
- src/daemon/plugin-conversion.ts
- src/daemon/plugin-market.ts
- src/daemon/plugin-sources.ts
- src/daemon/publish/archive.ts
- src/daemon/publish/client.ts
- src/daemon/server.ts
- src/desktop/daemon-process.ts
- src/desktop/main.ts
- src/desktop/preload.cts
- src/desktop/window.ts
- src/renderer/desktop-window-frame.tsx
- src/renderer/plugin-add-dialog.tsx
- src/shared/publish-v1.ts
- test/archive.test.ts
- test/command-menu.test.tsx
- test/daemon-process.test.ts
- test/desktop-preload.test.ts
- test/desktop-window-frame.test.tsx
- test/plugin-add-dialog.test.tsx
- test/plugin-sources.test.ts
- test/preinstalled-plugins.test.ts
- test/publish.test.ts
- test/window.test.ts

</details>



## Overview & Scope

This leaf page details the plugin discovery, source inspection, installation pipelines, signed market indices, preinstalled asset generation, and format conversion utilities within the OhMyGame plugin platform. It bridges the renderer's store interface (`[src/renderer/plugin-add-dialog.tsx]()`) with the daemon's source resolution engine (`[src/daemon/plugin-sources.ts]()`) and cryptographic market index validators (`[src/daemon/plugin-market.ts]`).

---

## 1. Store UI: Discover & Mine Tabs

The plugin store interface allows users to browse available extensions, inspect remote packages, and manage currently installed plugins. Implemented primarily via React components in the renderer, the store is segmented into discovery and local management ("mine") tabs.

### UI Architecture & Data Flow
The store dialog coordinates user interactions with daemon HTTP routes, fetching available catalog listings and validating grants before committing additions.

```mermaid
graph TD
    "PluginAddDialog"["src/renderer/plugin-add-dialog.tsx"] -->|"GET /plugins/explore"| "PluginMarket"["src/daemon/plugin-market.ts"]
    "PluginAddDialog" -->|"POST /plugins/inspect"| "PluginSources"["src/daemon/plugin-sources.ts"]
    "PluginAddDialog" -->|"POST /plugins/install"| "PluginServices"["src/daemon/plugin-services.ts"]
    "PluginAddDialog" -->|"GET /plugins"| "ProjectPlugins"["src/daemon/project-plugins.ts"]

    style "PluginAddDialog" fill:none
    style "PluginMarket" fill:none
    style "PluginSources" fill:none
    style "PluginServices" fill:none
    style "ProjectPlugins" fill:none
```
Sources: `[src/renderer/plugin-add-dialog.tsx]()`, `[src/daemon/plugin-sources.ts:93-120]()`

---

## 2. Plugin Sources, Inspection & Installation

The `PluginSources` class (`[src/daemon/plugin-sources.ts:93-571]()`) manages external package ingestion from npm registries, local directories, and direct file uploads. 

### Key Classes & Methods
* `PluginSources`: Coordinates inspection, installation, and update checks.
* `inspect(source, locale)`: Fetches package metadata without executing code, returning a `PluginAddPreview` containing manifest definitions and capability requirements (`[src/daemon/plugin-sources.ts:105-108]()`).
* `install(source, digest)`: Verifies package checksums against reviewed digests, unpacks tarballs into staging directories, and registers the plugin (`[src/daemon/plugin-sources.ts:109-112]()`).

```mermaid
sequenceDiagram
    participant UI as "PluginAddDialog"
    participant Src as "PluginSources"
    participant Net as "PluginSourceNetwork"
    participant Pck as "unpackPlugin"

    UI->>Src: inspect(source, locale)
    Src->>Net: Fetch metadata / tarball
    Net-->>Src: Raw package buffer
    Src->>Pck: Unpack & validate manifest
    Pck-->>Src: PluginAddPreview
    Src-->>UI: Preview metadata & grants
    UI->>Src: install(source, digest)
    Src->>Net: Download tarball
    Src->>Pck: Stage & index package
    Pck-->>Src: PluginIndexEntry
    Src-->>UI: Success confirmation
```
Sources: `[src/daemon/plugin-sources.ts:93-120]`, `[src/daemon/plugin-pack.js]()`

---

## 3. Signed Market Index & Release Validation

The plugin marketplace relies on signed metadata indices to verify package authenticity and prevent tampering.

### Market Validation Flow
* `PluginMarket` (`[src/daemon/plugin-market.ts]()`) fetches remote indices via `PLUGIN_INDEX_URL` (`[src/daemon/server.ts:11-68]()`).
* Releases are checked against cryptographic signatures before being exposed to installation routes (`[src/daemon/plugin-sources.ts:137-140]()`).

```mermaid
graph TD
    "PluginMarket"["src/daemon/plugin-market.ts"] -->|"Fetch index"| "RemoteIndex"["Signed Market Index"]
    "RemoteIndex" -->|"Verify signature"| "MarketRelease"["MarketRelease"]
    "MarketRelease" -->|"Approve package"| "PluginSources"["src/daemon/plugin-sources.ts"]

    style "PluginMarket" fill:none
    style "RemoteIndex" fill:none
    style "MarketRelease" fill:none
    style "PluginSources" fill:none
```
Sources: `[src/daemon/plugin-market.ts]`, `[src/daemon/plugin-sources.ts:126-145]()`, `[src/daemon/server.ts:11-68]()`

---

## 4. Preinstalled Plugin Preparation & Bundling

Bundled and preinstalled plugins are prepared during build or application startup stages to ensure core engine integrations are immediately available to projects.

### Preparation Pipeline
* Configuration is maintained in `[config/preinstalled-plugins.json]()`.
* The build script `[scripts/prepare-preinstalled-plugins.ts]()` copies and compiles preinstalled extensions into `.runtime/preinstalled-plugins` for daemon consumption (`[src/daemon/server.ts:70-72]()`).

```mermaid
graph TD
    "Config"["config/preinstalled-plugins.json"] -->|"Read specs"| "Builder"["scripts/prepare-preinstalled-plugins.ts"]
    "Builder" -->|"Stage packages"| "PreinstalledDir"[".runtime/preinstalled-plugins"]
    "PreinstalledDir" -->|"Load at startup"| "Daemon"["src/daemon/server.ts"]

    style "Config" fill:none
    style "Builder" fill:none
    style "PreinstalledDir" fill:none
    style "Daemon" fill:none
```
Sources: `[scripts/prepare-preinstalled-plugins.ts]`, `[config/preinstalled-plugins.json]`, `[src/daemon/server.ts:70-72]()`

---

## 5. Plugin Conversion

Legacy or alternative plugin structures are migrated via conversion utilities to comply with the current OhMyGame manifest specification (`[src/daemon/plugin-conversion.ts]()`).

### Conversion Mechanics
* Transforms legacy field names, maps old skill directories to the current `contributes.skills` schema, and injects default grants where necessary.
* Integrated into `PluginSources` when uploading custom legacy archives.

Sources: `[src/daemon/plugin-conversion.ts]`, `[src/daemon/plugin-sources.ts:113-119]()`

---

# Page: Plugin Authoring: Builder, CLI & UI Kit

# Plugin Authoring: Builder, CLI & UI Kit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/plugin-cli/src/cli.ts
- packages/plugin-ui/gallery/.ohmygame-plugin/plugin.json
- packages/plugin-ui/gallery/panel/index.html
- packages/plugin-ui/gallery/panel/main.js
- packages/plugin-ui/index.d.ts
- packages/plugin-ui/index.js
- packages/plugin-ui/package.json
- packages/plugin-ui/ui/1/base.js
- packages/plugin-ui/ui/1/controls.js
- packages/plugin-ui/ui/1/custom-elements.json
- packages/plugin-ui/ui/1/feedback.js
- packages/plugin-ui/ui/1/index.d.ts
- packages/plugin-ui/ui/1/index.js
- packages/plugin-ui/ui/1/layout.js
- scripts/plugin-ui-contract.ts
- src/daemon/plugin-development.ts
- src/daemon/plugin-export.ts
- src/daemon/plugin-icons.ts
- src/daemon/plugin-pack.ts
- src/daemon/plugin-setup.ts
- src/daemon/plugin-ui-server.ts
- src/daemon/preview-static.ts
- src/renderer/panel-layout.css
- src/renderer/plugin-builder.css
- src/renderer/plugin-builder.tsx
- src/renderer/plugin-frame.tsx
- src/renderer/plugin-icon-picker.tsx
- src/renderer/plugin-icons.tsx
- src/shared/plugin-setup.ts
- src/shared/plugin-ui-protocol.ts
- src/shared/plugin-ui-versions.ts
- test/plugin-builder-ui.test.tsx
- test/plugin-builder.test.ts
- test/plugin-files-api.test.ts
- test/plugin-pack.test.ts
- test/plugin-ui-components.test.ts
- test/preview-static.test.ts

</details>



This page documents the technical architecture of OhMyGame’s plugin authoring subsystem. It covers the Plugin Builder interactive UI, the daemon-side `PluginSetupManager` session state, icon management, package export/packing logic (`packages/plugin-cli`, `plugin-export.ts`), the web components UI Kit (`packages/plugin-ui`), and the secure plugin frame protocol that bridges host applications with untrusted extensions.

---

## 1. Plugin Builder UI & Setup Session Architecture

The Plugin Builder provides an interactive, chat-driven development environment where developers can create, test, and modify plugins. Sessions are maintained on the daemon side via `PluginSetupManager` and rendered in the React layer through `PluginBuilder` and associated panel components.

```mermaid
graph TD
    A["PluginBuilderUI"] -->|"HTTP /api/plugins/setup-sessions"| B["PluginSetupManager"]
    B -->|"Manages Working State"| C["SetupRuntimeState"]
    B -->|"Spawns Background Project"| D["PluginWorkspaceProjects"]
    B -->|"Validates Draft Manifest"| E["PluginServices"]

    sub5["Code Entity Space"]
    style sub5 fill:none,stroke:none
```
*Figure 1: Natural Language to Code Entity Space for Plugin Setup and Builder Workflow.*

Sources: `src/renderer/plugin-builder.tsx`, `src/daemon/plugin-setup.ts`, `test/plugin-builder-ui.test.tsx`

### Daemon Session Management
The `PluginSetupManager` class in `src/daemon/plugin-setup.ts` coordinates plugin creation and modification workflows:
* **Session Lifecycle**: Instantiates workspaces inside hidden project folders (`workspacePath`), linking them to an internal `ProjectState` via `PluginWorkspaceProjects`.
* **Exclusive Access**: Prevents agent turn conflicts during build/install phases using `exclusive<T>()` locks [src/daemon/plugin-setup.ts:52-56]().
* **Draft Inspection**: Validates draft files against manifest schemas via `inspectPluginDraft` [src/daemon/plugin-setup.ts:27]().

---

## 2. Icons, Export, and Packaging

Plugins support custom vector or raster icons and can be exported as publishable npm-compatible packages.

```mermaid
graph TD
    A["PluginIndexEntry"] -->|"exportPlugin()"| B["PluginExportError Check"]
    B -->|"Validate and Copy Files"| C["stagingDirectory"]
    C -->|"Rewrite Plugin ID"| D["plugin.json"]
    C -->|"Inject Publishing Metadata"| E["pluginPublishingFiles()"]
    E -->|"indexPluginPackage()"| F["Exported Package Path"]

    sub6["Code Entity Space"]
    style sub6 fill:none,stroke:none
```
*Figure 2: Natural Language to Code Entity Space for Plugin Export Pipelines.*

Sources: `src/daemon/plugin-export.ts`, `src/daemon/plugin-icons.ts`, `test/plugin-pack.test.ts`

### Export Implementation
The `exportPlugin` function (`src/daemon/plugin-export.ts`) transforms a `personal/<name>` development plugin into a publishable template:
* **ID Normalization**: Translates local personal IDs to target publisher IDs (e.g., `publisher/name`) [src/daemon/plugin-export.ts:38]().
* **Preset Rewriting**: Adjusts canvas presets in board configurations to reference the updated plugin identifier [src/daemon/plugin-export.ts:40-46]().
* **Validation**: Runs `indexPluginPackage` on the staged directory before final atomic rename [src/daemon/plugin-export.ts:65-72]().

---

## 3. CLI Tools: `packages/plugin-cli` & `create-ohmygame-plugin`

The plugin CLI package facilitates scaffolding and local validation outside the desktop environment.
* **Scaffolding**: `create-ohmygame-plugin` initializes standard directory structures containing `.ohmygame-plugin/plugin.json`, `SKILL.md`, and assets.
* **Validation Script**: `scripts/plugin-check.js` checks manifests, skill frontmatter metadata, and structural constraints.

Sources: `packages/plugin-cli/src/cli.ts`, `scripts/plugin-check.js`

---

## 4. Plugin UI Web Components & Gallery

Plugins render custom user interfaces within isolated frames using `packages/plugin-ui`.

```mermaid
graph TD
    A["Plugin UI Components"] -->|"Inherits Base Class"| B["OmgElement"]
    A -->|"Registers Element"| C["omg-button & omg-command-button"]
    A -->|"Uses Contract Generator"| D["scripts/plugin-ui-contract.ts"]
    D -->|"Outputs Manifest"| E["custom-elements.json"]

    sub7["Code Entity Space"]
    style sub7 fill:none,stroke:none
```
*Figure 3: Natural Language to Code Entity Space for Plugin UI Web Components.*

Sources: `packages/plugin-ui/ui/1/controls.js`, `packages/plugin-ui/ui/1/base.js`, `scripts/plugin-ui-contract.ts`, `packages/plugin-ui/ui/1/custom-elements.json`

### UI Kit Primitives
* **`OmgElement`**: Base class providing shadow DOM encapsulation and reactive property bindings (`packages/plugin-ui/ui/1/base.js`).
* **`OmgCommandButton`**: Extends `<omg-button>` to automatically execute plugin manifest commands, manage loading states, and handle execution errors [packages/plugin-ui/ui/1/controls.js:130-160]().
* **Contract Generation**: `scripts/plugin-ui-contract.ts` parses JSDoc annotations to automatically build Custom Elements Manifests (`custom-elements.json`) and TypeScript declarations [scripts/plugin-ui-contract.ts:1-25]().

---

## 5. Plugin Frame Protocol & Communication

To ensure security, plugin UI panels execute inside isolated iframes or extension hosts, communicating with the renderer through a strict messaging protocol (`src/shared/plugin-ui-protocol.ts`).

| Protocol Message Type | Direction | Purpose |
|-----------------------|-----------|---------|
| `ohmygame-plugin-ui` | Host -> Frame | Handshake message passing initial context, locale, and MessagePort channel [test/plugin-ui-components.test.ts:35-41]() |
| `command-run` | Frame -> Host | Requests execution of a registered plugin command |
| `event-notify` | Bidirectional | Broadcasts state updates or error notifications |

Sources: `src/shared/plugin-ui-protocol.ts`, `src/renderer/plugin-frame.tsx`, `src/daemon/plugin-ui-server.ts`

---

## 6. Verification and Testing

Plugin validation and UI components are tested comprehensively using Vitest and Happy DOM environments.
* **UI Component Tests**: Validate shadow DOM rendering, keyboard navigation, tab switching, and command execution [test/plugin-ui-components.test.ts:61-124]().
* **Builder Tests**: Verify manifest parsing rules, skill metadata validation, and error recovery behaviors [test/plugin-builder.test.ts:91-120]().

Sources: `test/plugin-builder-ui.test.tsx`, `test/plugin-ui-components.test.ts`, `test/plugin-builder.test.ts`

---

# Page: Bundled Engine Plugins & Skills

# Bundled Engine Plugins & Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/plugin-beta-testing.zh-CN.md
- plugins/godot/locales/en.json
- plugins/godot/locales/zh-CN.json
- plugins/godot/native/godot.mjs
- plugins/taptap-maker/native/game.mjs
- plugins/taptap-maker/native/index.mjs
- plugins/taptap-maker/native/runtime.mjs
- plugins/taptap-maker/panel/index.html
- plugins/taptap-maker/panel/main.js
- plugins/taptap-maker/panel/style.css
- plugins/web-game-studio/skills/game-ui-frontend/SKILL.md
- plugins/web-game-studio/skills/sprite-pipeline/SKILL.md
- plugins/web-game-studio/skills/web-3d-asset-pipeline/SKILL.md
- plugins/web-game-studio/skills/web-game-studio/SKILL.md
- src/renderer/project-plugins-sheet.tsx
- test/godot-plugin.test.ts
- test/project-plugins-sheet.test.tsx
- test/taptap-maker.test.ts

</details>



## Purpose & Scope
This page details the implementation, architecture, and directory layout of the bundled engine plugins and specialist agent skills located under the `plugins/` directory [plugins/web-game-studio/skills/web-game-studio/SKILL.md:1-64](). It covers project-specific plugin configuration [src/renderer/project-plugins-sheet.tsx:1-120](), native engine integration drivers such as Godot [plugins/godot/native/godot.mjs:1-115]() and TapTap Maker [plugins/taptap-maker/native/game.mjs:1-127](), asset and platform extension plugins, and skill markdown conventions.

---

## 1. Plugin Ecosystem & Project Management

OhMyGame manages plugins via metadata definitions and per-project toggles managed in the renderer UI and daemon state. The `ProjectPluginsSheet` component (`[src/renderer/project-plugins-sheet.tsx:12-114]()`) handles project plugin activation, version selection, consent verification, and every-project defaults.

```mermaid
title "Plugin Activation and Resolution Flow"
graph TD
    UI["ProjectPluginsSheet"] -->|Calls getProjectPlugins| API["src/renderer/api.ts"]
    API -->|HTTP Request| Daemon["PluginServices"]
    Daemon -->|Reads manifest| Manifest["ohmygame.json"]
    UI -->|Triggers setProjectPlugin| SetAPI["setProjectPlugin"]
    SetAPI -->|Validates Capabilities| Consent["PluginConsentDialog"]
    Consent -->|Grants Permissions| Core["consentToPlugin"]
    Core -->|Updates State| Config["Project Plugin Store"]
```
Sources: `src/renderer/project-plugins-sheet.tsx:1-120()`, `test/project-plugins-sheet.test.tsx:1-117()`

---

## 2. Engine & Platform Plugins Tour

The `plugins/` directory contains integrations for major game engines, minigame platforms, and digital content creation tools:

- **Godot**: Located in `plugins/godot/`, provides native executable discovery (`[plugins/godot/native/godot.mjs:99-115]()`), parsing custom paths, Steam libraries (`[plugins/godot/native/godot.mjs:54-61]()`), Scoop, and WinGet folders (`[plugins/godot/native/godot.mjs:64-70]()`).
- **TapTap Maker**: Located in `plugins/taptap-maker/`, implements authentication, project binding, panel UI (`[plugins/web-game-studio/skills/web-game-studio/SKILL.md:1-64]()`), and `game_use` frame capture (`[plugins/taptap-maker/native/game.mjs:15-36]()`).
- **Unity & Unreal Engine**: Native agent tool bridges and Model Context Protocol (MCP) integrations for scene and actor manipulation (`[docs/plugin-beta-testing.zh-CN.md:96-150]()`).
- **Cocos Creator & Mini Games**: WeChat and Douyin minigame builders, supporting local persistence, web previews, and builder tool integration (`[docs/plugin-beta-testing.zh-CN.md:28-95]()`).
- **Content Tools**: Aseprite (`[docs/plugin-beta-testing.zh-CN.md:151-172]()`), Tiled (`[docs/plugin-beta-testing.zh-CN.md:173-195]()`), Blender, and ThreeJS-World asset pipelines.

```mermaid
title "Godot Executable Resolution Engine"
graph TD
    Start["findGodot()"] --> CheckSetting["executableAt()"]
    CheckSetting --> CheckEnv["variable(env, GODOT_PATH)"]
    CheckEnv --> CheckPath["candidates() on PATH"]
    CheckPath --> CheckWin["windowsFolders() / steamFolders()"]
    CheckWin --> Validate["access(candidate, constants.X_OK)"]
    Validate -->|Valid| ReturnPath["Return Executable Path"]
    Validate -->|Invalid| Next["Try Next Candidate"]
```
Sources: `plugins/godot/native/godot.mjs:1-116()`, `test/godot-plugin.test.ts:1-124()`

---

## 3. Skill Markdown Conventions & Locales

Specialist skills are packaged inside plugin directories as Markdown files with YAML frontmatter. For example, `web-game-studio` (`[plugins/web-game-studio/skills/web-game-studio/SKILL.md:1-4]`) defines task classifications (`create`, `feature`, `bugfix`, `polish`, `refactor`), creation workflows, and domain routing.

- **Frontmatter**: Requires `name` and `description` fields.
- **Task Modes**: Instruct the agent on scope bounding (e.g., preventing a bugfix from escalating into a full redesign).
- **Domain Routing**: References relative specialist skill paths like `../phaser-2d-game/SKILL.md` or `../three-webgl-game/SKILL.md` (`[plugins/web-game-studio/skills/web-game-studio/SKILL.md:37-45]()`).
- **Locales**: Companion translation JSON files (e.g., `plugins/godot/locales/en.json`, `plugins/godot/locales/zh-CN.json`) supply localized strings for plugin panels and error messages.

Sources: `plugins/web-game-studio/skills/web-game-studio/SKILL.md:1-65()`, `plugins/taptap-maker/panel/main.js:10-90()`

---

## 4. Playtest Integration & `game_use` Protocol

Plugins supporting interactive playtesting implement the `game_use` protocol to open sessions, manage viewports, and capture frames for agent visual inspection. For instance, TapTap Maker implements `gameUse` (`[plugins/taptap-maker/native/game.mjs:15-36]()`) by validating workspace bindings, checking running preview status, and invoking `preview validate` to extract screenshots (`[plugins/taptap-maker/native/game.mjs:59-127]()`).

```mermaid
title "TapTap Maker Game Use Capture Loop"
graph TD
    Start["gameUse(operation: captureFrame)"] --> CheckReady["ready(directory, workspace)"]
    CheckReady --> CheckStatus["maker(preview status)"]
    CheckStatus --> Validate["maker(preview validate --mode screenshot)"]
    Validate --> CheckArtifacts["Extract screenshot artifact"]
    CheckArtifacts --> CopyFile["copyFile(shot.path, output)"]
    CopyFile --> ReturnResult["Return frame & assessment notes"]
```
Sources: `plugins/taptap-maker/native/game.mjs:1-128()`, `test/taptap-maker.test.ts:1-114()`

---

# Page: Renderer UI Shell

# Renderer UI Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/renderer/app-sidebar.tsx
- src/renderer/app.tsx
- src/renderer/home.tsx
- src/renderer/icons.ts
- src/renderer/popover-placement.ts
- src/renderer/project-card.tsx
- src/renderer/projects.tsx
- src/renderer/routes.ts
- src/renderer/settings-page.tsx
- test/project-card.test.ts
- test/renderer-routes.test.ts

</details>



This page provides an overview of the React application shell for OhMyGame. The UI shell is responsible for hash-based routing [src/renderer/routes.ts:42-133](), application layout orchestration [src/renderer/app.tsx:38-46](), sidebar navigation and preferences [src/renderer/app-sidebar.tsx:41-114](), project management views [src/renderer/projects.tsx:40-80](), settings configuration [src/renderer/settings-page.tsx:42-103](), and design system primitives.

As a parent page, this document outlines the high-level architecture of the shell components and directs readers to specialized child pages for exhaustive technical details.

---

## 9.1 Routing, Home & Sidebar

For details, see [Routing, Home & Sidebar](#9.1).

The routing system parses URL hash fragments using `parseAppRoute` [src/renderer/routes.ts:42-133]() to determine the active application view, supporting sidebar pages, project workspaces, plugin builders, and settings sections. The default landing view is implemented by the `Home` component [src/renderer/home.tsx:36-59](), which provides prompt-based project creation, recent projects shelf management, and template entry points. 

Sidebar layout and collapsed preferences are synchronized via `useSidebarLayout` and stored in local persistence [src/renderer/app-sidebar.tsx:49-114](). Recent projects are published globally via `publishRecentProjects` to ensure immediate updates across navigation changes [src/renderer/app-sidebar.tsx:123-128]().

```mermaid
graph TD
  A["Hash Route Fragment"] --> B["parseAppRoute()"]
  B --> C["Home Component (home.tsx)"]
  B --> D["ProjectsPage (projects.tsx)"]
  B --> E["SettingsPage (settings-page.tsx)"]
  B --> F["ProjectShell (project-shell.js)"]
  
  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
  style F fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Route resolution mapping hash targets to code entities.*

Sources: [src/renderer/routes.ts:42-133](), [src/renderer/home.tsx:36-59](), [src/renderer/app-sidebar.tsx:41-114](), [src/renderer/app.tsx:38-46]()

---

## 9.2 ProjectShell & Workspace Panels

For details, see [ProjectShell & Workspace Panels](#9.2).

The `ProjectsPage` component renders project collections in grid or list layouts [src/renderer/projects.tsx:40-80](), backed by actions like renaming, duplication, archiving, and folder navigation managed in `useProjectMenu` [src/renderer/project-card.tsx:64-107](). When a project is opened, `ProjectShell` orchestrates workspace panels, SSE event subscriptions, file diff viewers, and project-level settings dialogs.

Sources: [src/renderer/projects.tsx:40-80](), [src/renderer/project-card.tsx:64-107](), [src/renderer/app.tsx:28-37]()

---

## 9.3 Design System, Theming & i18n

For details, see [Design System, Theming & i18n](#9.3).

The UI shell relies on a custom design system located under `src/renderer/ui/`, offering primitives such as `Button`, `DropdownMenu`, `Select`, `Switch`, and `Popover`. The application supports light and dark appearance modes [src/renderer/settings-page.tsx:14-18](), dynamic plugin themes [src/renderer/app.tsx:63-66](), and internationalization via translation helpers like `t()` [src/renderer/i18n.ts](). Icons are integrated from Solar Icons wrappers in `src/renderer/icons.ts` [src/renderer/icons.ts:1-125]().

```mermaid
graph TD
  A["Settings UI (settings-page.tsx)"] --> B["Appearance Settings"]
  B --> C["persistAppearance()"]
  B --> D["setChatFont()"]
  B --> E["setPluginTheme()"]
  C --> F["appearance.js"]
  D --> F
  E --> F
  
  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
  style F fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Theming and appearance state management flow.*

Sources: [src/renderer/settings-page.tsx:14-33](), [src/renderer/icons.ts:1-125](), [src/renderer/app.tsx:63-66]()

---

## 9.4 Settings, Network & Diagnostics

For details, see [Settings, Network & Diagnostics](#9.4).

The `SettingsPage` component renders structured configuration views across multiple sections defined in `SETTINGS_NAV` [src/renderer/settings-page.tsx:42-103](). These include general preferences [src/renderer/settings-page.tsx:107-122](), appearance, billing, notifications, provider settings (`ModelsSettings`), agent configurations (`AgentsSettings`), network/proxy controls, and diagnostics export hooks (`exportDiagnostics`) [src/renderer/settings-page.tsx:26]().

Sources: [src/renderer/settings-page.tsx:42-103](), [src/renderer/routes.ts:12]()

---

# Page: Routing, Home & Sidebar

# Routing, Home & Sidebar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/renderer/app-sidebar.css
- src/renderer/app-sidebar.tsx
- src/renderer/app.tsx
- src/renderer/command-menu.tsx
- src/renderer/home.tsx
- src/renderer/icons.ts
- src/renderer/popover-placement.ts
- src/renderer/project-card.tsx
- src/renderer/projects.tsx
- src/renderer/routes.ts
- src/renderer/settings-page.tsx
- test/app-sidebar.test.tsx
- test/project-card.test.ts
- test/renderer-routes.test.ts

</details>



## Purpose and Scope

This section covers the implementation of client-side navigation, hash-based route resolution, the Home landing page, the persistent application sidebar (`AppSidebar`), the command menu system, and the project management pages within the OhMyGame React renderer shell. It details how URL fragments are parsed into typed application routes, how sidebar layout preferences and recent projects are synchronized using external stores, and how keyboard shortcuts and modal flows operate across views.

Sources: `[src/renderer/app.tsx:1-46](), [src/renderer/routes.ts:1-41](), [src/renderer/app-sidebar.tsx:1-88]()`

---

## 1. Hash Routing & App Route Resolution

The application uses hash-based routing (`window.location.hash`) managed by `parseAppRoute` in `src/renderer/routes.ts`. The router parses route strings into a discriminated union type `AppRoute`, supporting sidebar views, project detail views, settings sections, plugin registries, and community pages.

```typescript
export type AppRoute =
  | { page: SidebarRoutePage }
  | ({ page: "projects" } & ProjectListFilters)
  | { page: "community" }
  | { page: "community-profile"; authorId: string }
  | { page: "plugins"; pluginId?: string; adds?: PluginContribution; tab?: PluginsTab }
  | { page: "settings"; section: SettingsSection; agent?: string }
  | { page: "plugin-builder"; sessionId: string; conversationId?: string }
  | { page: "game"; gameId: string }
  | { page: "playtest"; projectId: string }
  | { page: "thumbnail"; projectId: string; nodeId: string }
  | { page: "project"; projectId: string; conversationId?: string; view?: "design" };
```

The function `parseAppRoute(hash: string)` evaluates regular expressions against the hash string to extract path segments, query parameters, and identifiers, returning default navigation (`{ page: "home" }`) when parsing fails or the hash is empty.

### Diagram: Route Parsing and Resolution Pipeline

```mermaid
graph TD
    WindowHash["window.location.hash"] --> ParseAppRoute["parseAppRoute(hash: string)"]
    
    ParseAppRoute --> MatchBuilder["#\/plugins\/builder\/..."]
    ParseAppRoute --> MatchSettings["#\/settings\/..."]
    ParseAppRoute --> MatchProjects["#\/projects?..."]
    ParseAppRoute --> MatchProject["#\/projects\/:id..."]
    ParseAppRoute --> MatchSidebar["#\/home | #\/library"]

    MatchBuilder --> RetBuilder["{ page: 'plugin-builder', sessionId }"]
    MatchSettings --> RetSettings["{ page: 'settings', section, agent }"]
    MatchProjects --> RetProjects["{ page: 'projects', projectType, query, sort }"]
    MatchProject --> RetProject["{ page: 'project', projectId, conversationId, view }"]
    MatchSidebar --> RetSidebar["{ page: SidebarRoutePage }"]

    RetBuilder --> AppRoute["AppRoute Union Type"]
    RetSettings --> AppRoute
    RetProjects --> AppRoute
    RetProject --> AppRoute
    RetSidebar --> AppRoute
```

Sources: `[src/renderer/routes.ts:28-133](), [src/renderer/app.tsx:38-46]()`

---

## 2. Home Landing Shelf & Template Actions

The `Home` component (`src/renderer/home.tsx`) serves as the default landing view (`#/`) when launching the application or navigating home. It coordinates project loading, background activity subscriptions, example project shelves, pixel art template generators, and folder/archive imports.

Key functions and states within `Home`:
- `loadProjects()`: Asynchronously waits for the daemon runtime via `waitForRuntime()` and populates local project state using `listProjects()` [src/renderer/home.tsx:78-90]().
- `importFolder()`: Invokes desktop folder pickers (`pickProjectFolder()`) to open existing directories as projects or initialize new ones [src/renderer/home.tsx:95-105]().
- `createTemplate()`: Generates pixel asset template projects or effect libraries via dynamic imports (`asset-canvas-templates.ts` / `asset-canvas-template-project.ts`) and transitions directly to the Asset Canvas editor [src/renderer/home.tsx:108-121]().

Sources: `[src/renderer/home.tsx:59-139]()`

---

## 3. AppSidebar, ProjectRail & Preferences

The application sidebar (`src/renderer/app-sidebar.tsx`) renders the primary navigation rails, recent projects list, account state, and update status indicators. 

### Preference Management and External Stores
Sidebar dimensions, collapsed states, and fold states for recent lists are persisted to `localStorage` and synchronized across component boundaries via `useSyncExternalStore`:
- `WIDTH_KEY`: `"ohmygame-sidebar-width"` (clamped between `200`px and `360`px) [src/renderer/app-sidebar.css:9-22]().
- `COLLAPSED_KEY`: `"ohmygame-sidebar-collapsed"` [src/renderer/app-sidebar.storage]()
- `RECENT_OPEN_KEY`: `"ohmygame-sidebar-recent-open"` [src/renderer/app-sidebar.tsx:51]().

Recent projects are maintained globally via `publishRecentProjects(projects)` and `refreshRecentProject(project)`, ensuring that renames or removals performed on the Projects page or inside project editors immediately reflect in the sidebar without forcing redundant API calls [src/renderer/app-sidebar.tsx:123-134]().

### Diagram: Sidebar State Synchronization and Store Architecture

```mermaid
graph TD
    LocalStorage["localStorage"] --> ReadPrefs["readPreferences()"]
    ReadPrefs --> SubStore["useSyncExternalStore(subscribePreferences)"]
    SubStore --> SidebarComp["AppSidebar Component"]

    ProjectAction["Project Rename / Mutation"] --> PublishRecent["publishRecentProjects(projects)"]
    PublishRecent --> RecentListeners["recentListeners Set"]
    RecentListeners --> RecentHook["useRecentProjects()"]
    RecentHook --> SidebarComp

    SidebarPrefChange["User Resize / Collapse"] --> SetPrefs["setPreferences(change)"]
    SetPrefs --> LocalStorage
    SetPrefs --> PrefListeners["preferenceListeners Set"]
    PrefListeners --> SubStore
```

Sources: `[src/renderer/app-sidebar.tsx:53-155](), [src/renderer/app-sidebar.css:8-34]()`

---

## 4. Command Menu Host & Keyboard Navigation

Global command execution and keyboard shortcuts are coordinated by `CommandMenuHost` (`src/renderer/command-menu.tsx`). 

### Global Hotkeys
- `⌘K` / `Ctrl+K`: Toggles the command menu dialog (guarded against active input compositions and modal dialog overlays) [src/renderer/command-menu.tsx:137-140]().
- `⌘N` / `Ctrl+N`: Triggers new project creation workflows (`leave(newProject)`) [src/renderer/command-menu.tsx:141-144]().
- `⌘,` / `Ctrl+,`: Navigates to general settings (`settingsHash("general")`) [src/renderer/command-menu.tsx:144-148]().

### Dynamic Commands & Leave Guards
- `useCommands(commands)`: Allows mounted leaf pages (e.g., project workspace panels, canvases) to inject contextual commands into the active command menu session [src/renderer/command-menu.tsx:29-41]().
- `useLeaveGuard(guard)`: Intercepts navigation attempts (such as switching away from a dirty project workspace) to prompt the user or execute cleanup logic before unmounting [src/renderer/command-menu.tsx:48-56]().

Sources: `[src/renderer/command-menu.tsx:1-171]()`

---

## 5. Projects Page & Card Management

The `ProjectsPage` component (`src/renderer/projects.tsx`) manages project organization across grid and list view layouts, storing user layout preferences in `LAYOUT_STORAGE_KEY` (`"ohmygame:projects-layout"`) [src/renderer/projects.tsx:30-32]().

### Filtering, Sorting, and Batch Selection
- `filterAndSortProjects()` processes raw project arrays against active search queries, type filters (`ProjectType`), and sorting strategies (`updated` vs `name`) [src/renderer/projects.tsx:76]().
- `useProjectsSelection()` manages multi-project selection states, supporting batch operations, shift-click range selections, and context menus [src/renderer/projects.tsx:79]().

### Project Actions
Individual project cards (`src/renderer/project-card.tsx`) supply context menus via `useProjectMenu` [src/renderer/project-card.tsx:64-107](). Supported actions include:
- Renaming via `ProjectRenameDialog` [src/renderer/project-card.tsx:8]().
- Duplicating via `duplicateProject()` [src/renderer/project-card.tsx:95]().
- Exporting project zip archives via `downloadProjectArchive()` [src/renderer/project-card.tsx:84]().
- Opening containing directories via desktop IPC bindings (`openProjectFile`) [src/renderer/project-card.tsx:73]().

Sources: `[src/renderer/projects.tsx:1-153](), [src/renderer/project-card.tsx:1-152]()`

---

# Page: ProjectShell & Workspace Panels

# ProjectShell & Workspace Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/assets/workspace-code-highlight.png
- docs/workspace-git.md
- src/daemon/app.ts
- src/daemon/workspace-git.ts
- src/renderer/api.ts
- src/renderer/coding-workspace.tsx
- src/renderer/composer.tsx
- src/renderer/file-diff.tsx
- src/renderer/project-settings-dialog.tsx
- src/renderer/project-shell.tsx
- src/renderer/prompt-box.tsx
- src/renderer/styles.css
- src/shared/contracts.ts
- test/app.test.ts
- test/coding-workspace.test.ts
- test/project-settings-dialog.test.tsx
- test/project-shell-checkpoints.test.tsx
- test/renderer-api.test.ts
- test/workspace-git-renderer.test.tsx
- test/workspace-git.test.ts

</details>



This page details the implementation of `ProjectShell` and its associated workspace panels within the OhMyGame renderer architecture (`src/renderer/project-shell.tsx`). It covers component orchestration, Server-Sent Events (SSE) synchronization, multi-view workspace tab layouts, coding workspace file management, and project-level settings modification.

---

## 1. ProjectShell Orchestration & Lifecycle

`ProjectShell` functions as the primary container component responsible for bootstrapping an active project session. It manages conversation selection, agent execution state, project metadata, layout persistence, and event subscriptions [src/renderer/project-shell.tsx:168-200]().

When instantiated with a `projectId` and optional `conversationId`, `ProjectShell` initializes the renderer state via `rendererReducer` [src/renderer/project-shell.tsx:142](), fetches conversation details, and establishes communication channels with the local daemon backend.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Active Project Session"] --> B["Agent Conversation Thread"]
        B --> C["Real-Time State Synchronization"]
    end

    subgraph "Code Entity Space"
        D["ProjectShell(src/renderer/project-shell.tsx)"] --> E["rendererReducer(src/renderer/state.js)"]
        D --> F["subscribeToProject(src/renderer/api.js)"]
        E --> G["CodingWorkspace(src/renderer/coding-workspace.tsx)"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
```
*Diagram: Bridging natural language project session concepts to renderer orchestration classes and functions.*

Sources: `[src/renderer/project-shell.tsx:142](), [src/renderer/project-shell.tsx:168-200]()`

---

## 2. SSE Subscriptions & Real-Time Sync

To maintain consistency between the local daemon and the renderer UI, `ProjectShell` leverages Server-Sent Events (SSE) streams [src/renderer/project-shell.tsx:99](). The API client wrapper provides `subscribeToProject` to listen for asynchronous runtime events, turn state changes, and file modifications [src/renderer/api.ts:8]().

```mermaid
sequenceDiagram
    participant R as ProjectShell (Renderer)
    participant A as api.ts (Client)
    participant D as Fastify Daemon (Backend)

    R->>A: subscribeToProject(projectId)
    A->>D: GET /api/projects/:id/events (SSE)
    loop Event Stream
        D-->>A: event: runtime-event / activity
        A-->>R: Dispatch RuntimeEvent to reducer
        R->>R: Update Agent Timeline & Workspace UI
    end
```
*Diagram: SSE lifecycle and event stream propagation from daemon to the renderer shell.*

Sources: `[src/renderer/api.ts:8](), [src/renderer/project-shell.tsx:99](), [test/app.test.ts:42-62]()`

---

## 3. Workspace Tabs & Layout Management

The coding workspace supports multiple interactive views (referred to as `CodingView`) including `preview`, `design`, `canvas`, `code`, and `assets` [src/renderer/coding-workspace.tsx:134](). 

These views are orchestrated via flexible panel layout primitives (`src/renderer/panel-layout.js` and `src/renderer/workspace-layout.js`) that handle split panes, visibility toggles, and persistent tab states [src/renderer/project-shell.tsx:151-152]().

| Coding View | Component Module | Purpose |
| :--- | :--- | :--- |
| `preview` | `DesktopGamePreview` / `PreviewView` | Live iframe or external preview execution of the target game [src/renderer/coding-workspace.tsx:74]() |
| `design` | `DesignDocumentPanel` | Markdown-based design spec authoring and contextual references [src/renderer/coding-workspace.tsx:82]() |
| `canvas` | `CanvasWorkspace` | Node-based visual asset canvas and asset pipeline editing [src/renderer/coding-workspace.tsx:81]() |
| `code` | `CodingWorkspace` / `WorkspaceCodeView` | File tree explorer, code editor, and line diff inspection [src/renderer/project-shell.tsx:130]() |
| `assets` | `AssetsView` / `ProjectAssetDialog` | Media library browser, asset filtering, and tagging [src/renderer/coding-workspace.tsx:57]() |

Sources: `[src/renderer/coding-workspace.tsx:74-82](), [src/renderer/coding-workspace.tsx:134](), [src/renderer/project-shell.tsx:151-152]()`

---

## 4. Coding Workspace, File Diff & Git Integration

The coding workspace embeds `react-arborist` for hierarchical file tree navigation (`workspaceFileTree`) and offers syntax-highlighted code editing alongside Git change inspection [src/renderer/coding-workspace.tsx:45]().

File modifications and unstaged changes are tracked via `useWorkspaceGitChanges` and rendered using `WorkspaceGitDiff` [src/renderer/coding-workspace.tsx:76](). File path updates and renames propagate dynamically across open tabs via `workspacePathAfterChange` [src/renderer/coding-workspace.tsx:87]().

```mermaid
graph TD
    subgraph "Workspace Navigation & Editing"
        A["Workspace File Tree (react-arborist)"] --> B["WorkspaceCodeView"]
        B --> C["HighlightedCode (src/renderer/highlighted-code.tsx)"]
    end

    subgraph "Version Control & Diff"
        D["useWorkspaceGitChanges"] --> E["WorkspaceGitDiff"]
        E --> F["Line-Level Diff Inspection"]
    end

    A -.-> D
```
*Diagram: Code exploration and Git integration components within the coding workspace.*

Sources: `[src/renderer/coding-workspace.tsx:45](), [src/renderer/coding-workspace.tsx:76](), [src/renderer/coding-workspace.tsx:87]()`

---

## 5. Project Settings Dialog

Project-level configurations are managed through `ProjectSettingsDialog` [src/renderer/project-settings-dialog.tsx]() accessed from the workspace header or command menu [src/renderer/coding-workspace.tsx:65](). It enables tuning parameters such as:
* Startup directory selection (`startupDirectory`) [test/renderer-api.test.ts:30-41]()
* Package manager preferences (`packageManager`: `npm`, `pnpm`, `yarn`, `bun`) [src/shared/contracts.ts:15-16]()
* Preview viewport configuration (`previewViewport`: `fit`, `tablet`, `mobile`, `mobile-landscape`) [src/shared/contracts.ts:17-18]()
* Run settings and startup script definitions [test/renderer-api.test.ts:43-55]()

Sources: `[src/renderer/project-settings-dialog.tsx](), [src/renderer/coding-workspace.tsx:65](), [src/shared/contracts.ts:15-18](), [test/renderer-api.test.ts:30-55]()`

---

# Page: Design System, Theming & i18n

# Design System, Theming & i18n

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/assets/first-run-onboarding.png
- docs/plugins.md
- patches/@earendil-works%2Fpi-ai@1.3.0.patch
- src/daemon/custom-model-capabilities.ts
- src/daemon/plugin-services.ts
- src/renderer/appearance.ts
- src/renderer/locales/en.ts
- src/renderer/locales/zh-CN.ts
- src/renderer/main.tsx
- src/renderer/onboarding.css
- src/renderer/onboarding.tsx
- src/renderer/plugin-store.tsx
- src/renderer/plugins.tsx
- src/renderer/ui/form.css
- src/renderer/ui/form.tsx
- src/renderer/ui/index.ts
- src/renderer/ui/overlay.css
- src/renderer/ui/overlay.tsx
- src/renderer/ui/segmented-control.css
- src/renderer/ui/tokens.css
- src/shared/agent-models.ts
- src/shared/onboarding.ts
- src/shared/plugins.ts
- test/agent-models.test.ts
- test/appearance.test.ts
- test/gemini-4.test.ts
- test/onboarding-renderer.test.tsx
- test/plugin-catalog-api.test.ts
- test/plugin-catalog-view.test.tsx
- test/plugin-library-ui.test.tsx
- test/ui-components.test.tsx

</details>



## Purpose and Scope
This page documents section 9.3 of the OhMyGame architecture, covering the renderer UI primitives, CSS variable tokens, appearance and theme engines, icon management, localization (`en` and `zh-CN`) with translation structures, and the first-run onboarding workflow.

Sources: `src/renderer/appearance.ts:1-163` [src/renderer/appearance.ts:1-162]()

## 1. UI Primitives & Component Architecture
The OhMyGame renderer design system is built upon a reusable component library housed under `src/renderer/ui/`. These components ensure strict adherence to accessibility, token-driven styling, and consistent interaction paradigms across windows.

Key components and modules include:
- Interactive primitives such as `Button`, `Switch`, `Checkbox`, `Tabs`, `Dialog`, `Alert`, `Skeleton`, and `SearchInput` (`[src/renderer/plugin-store.tsx:18-18]()`).
- Global providers such as `ToastProvider` for notifications and `ErrorBoundary` for catching UI failures and offering graceful recovery routes (`[src/renderer/main.tsx:16-16]()`, `[src/renderer/main.tsx:48-63]()`).

Sources: `src/renderer/plugins.tsx:14-16` [src/renderer/plugins.tsx:14-16](), `src/renderer/plugin-store.tsx:18-18` [src/renderer/plugin-store.tsx:18-18]()

## 2. CSS Tokens, Appearance Modes & Theming Engine
The theming system is implemented in `src/renderer/appearance.ts`. It manages appearance modes (`system`, `light`, `dark`), UI palettes (`neutral`, `warm`, `contrast`), reading typography fonts (`sans`, `serif`), and custom plugin-provided themes.

### Appearance and Palette Application
During application bootstrap (`[src/renderer/main.tsx:33-36]()`), stored preferences are read and applied:
- **Appearance Modes**: `setAppearance()` writes the mode to `localStorage` (`ohmygame:appearance`) and communicates with the Electron main process via `window.ohMyGameDesktop.setAppearance()` (`[src/renderer/appearance.ts:11-19]()`, `[src/renderer/appearance.ts:25-30]()`). When set to `"system"`, a media query listener tracks `(prefers-color-scheme: dark)` changes to update `document.documentElement.dataset.appearance` (`[src/renderer/appearance.ts:34-39]()`).
- **Palettes & Font Settings**: Palettes (`neutral`, `warm`, `contrast`) swap out CSS grey ramps by modifying `document.documentElement.dataset.palette` (`[src/renderer/appearance.ts:132-135]()`). Chat fonts switch reading typography via `data-chat-font` (`[src/renderer/appearance.ts:146-149]()`).
- **Plugin Themes**: Plugins can supply custom token maps over the neutral palette. `applyPluginTheme()` injects a dynamic `<style>` element (`ohmygame-plugin-theme`) into `document.head`, overriding CSS custom properties for specific appearances (`[src/renderer/appearance.ts:96-112]()`).

```mermaid
title "Appearance and Theming Engine (appearance.ts)"
graph TD
    A["User Appearance Preference"] -->|Calls| B["readAppearance() src/renderer/appearance.ts:11-14"]
    B -->|Resolved Mode| C["applyAppearance() src/renderer/appearance.ts:25-39"]
    C -->|Updates DOM Root| D["document.documentElement.dataset.appearance"]
    C -->|IPC Bridge| E["window.ohMyGameDesktop.setAppearance()"]
    F["Palette Configuration"] -->|Calls| G["setPalette() src/renderer/appearance.ts:59-65"]
    H["Plugin Theme Injection"] -->|Calls| I["applyPluginTheme() src/renderer/appearance.ts:96-112"]
```
Sources: `src/renderer/appearance.ts:1-163` [src/renderer/appearance.ts:1-162](), `src/renderer/main.tsx:33-36` [src/renderer/main.tsx:33-36]()

## 3. Localization (i18n) & Translation Dictionaries
Multi-language support is provided through dictionary files in English (`src/renderer/locales/en.ts`) and Simplified Chinese (`src/renderer/locales/zh-CN.ts`).

- **Source Schema**: English (`en.ts`) acts as the source language where all UI strings are defined first (`[src/renderer/locales/en.ts:1-2]()`).
- **Target Dictionaries**: `zh-CN.ts` enforces type safety by using `typeof en` as its type contract (`[src/renderer/locales/zh-CN.ts:1-3]()`).
- **Dynamic Interpolation**: Dictionaries support template arguments such as `{{count}}`, `{{name}}`, and `{{option}}` for localized notifications, error descriptions, and studio options (`[src/renderer/locales/en.ts:49-50]()`, `[src/renderer/locales/zh-CN.ts:14-14]()`).

```mermaid
title "Localization & Bootstrap Routing (main.tsx & locales)"
graph TD
    A["App Startup src/renderer/main.tsx:22-42"] -->|Reads Settings| B["readAppearance() & readPalette()"]
    C["Dictionary Source en.ts"] -->|Defines Schema| D["zh-CN.ts Type Alignment"]
    E["UI Text Lookup"] -->|Invokes| F["t() src/renderer/i18n.ts"]
    F -->|Interpolates Keys| G["Rendered UI Component"]
```
Sources: `src/renderer/locales/en.ts:1-3` [src/renderer/locales/en.ts:1-3](), `src/renderer/locales/zh-CN.ts:1-4` [src/renderer/locales/zh-CN.ts:1-4](), `src/renderer/main.tsx:22-42` [src/renderer/main.tsx:22-42]()

## 4. Onboarding Flow & First-Run Setup
The onboarding system introduces new users to OhMyGame through a multi-step setup wizard covering model provider selection, local agent discovery, and project initialization.

- **Localized Copy**: Text strings for each onboarding step (`welcomeStep`, `providerStep`, `startStep`) reside within the `onboarding` dictionary namespaces (`[src/renderer/locales/zh-CN.ts:187-229]()`, `[src/renderer/locales/en.ts:187-229]()` equivalent).
- **Setup Stages**: The workflow guides users through welcoming hints (`welcomeHint`), connecting model providers or custom services (`chooseProvider`, `addCustomProvider`), and selecting a project creation starting point (`startTitle`, `startPrompt`) (`[src/renderer/locales/zh-CN.ts:202-217]()`).

Sources: `src/renderer/locales/zh-CN.ts:187-229` [src/renderer/locales/zh-CN.ts:187-229]()

---

# Page: Settings, Network & Diagnostics

# Settings, Network & Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/assets/community-profile.webp
- docs/assets/community-publish-update.webp
- docs/assets/network-settings.webp
- docs/external-agents.md
- index.html
- src/daemon/network-settings.ts
- src/desktop/external-mcp-launcher.ts
- src/desktop/external-mcp-main.ts
- src/desktop/network.ts
- src/renderer/analytics-url.ts
- src/renderer/analytics.ts
- src/renderer/auth.tsx
- src/renderer/external-agents-settings.tsx
- src/renderer/network-settings.tsx
- src/shared/network-settings.ts
- test/desktop-network.test.ts
- test/external-agents-settings-ui.test.tsx
- test/external-mcp-launcher.test.ts
- test/network-runtime.test.ts
- test/network-settings-api.test.ts
- test/network-settings-ui.test.tsx
- test/network-settings.test.ts
- test/renderer-analytics-url.test.ts
- test/runtime-recovery.test.tsx

</details>



This page details the implementation of application settings, network proxy configurations, external agent integrations via the Model Context Protocol (MCP) launcher, analytics tracking, user authentication, and system diagnostics export within OhMyGame.

---

## 1. Network & Proxy Settings

OhMyGame provides configurable network proxy routing to support corporate environments, custom tunneling, and offline-first workflows. The proxy subsystem handles HTTP, HTTPS, Server-Sent Events (SSE), model SDK requests, and WebSockets while supporting bypass lists (`NO_PROXY`).

### Implementation and Data Flow

The network configuration state is managed by `NetworkSettingsPanel` on the renderer side and backed by `NetworkSettingsService` on the daemon side. 

- **Renderer UI**: `NetworkSettingsPanel` (`[src/renderer/network-settings.tsx:32-248]()`) provides a settings interface with segmented controls for proxy mode (`auto`, `manual`, `direct`), input fields for `proxyUrl` and `noProxy` bypass rules, and connection diagnostic triggers.
- **Daemon Service**: `NetworkSettingsService` (`[test/network-runtime.test.ts:36-44]()`) loads environment-based or stored proxy configuration parameters, determining whether to route traffic through an active proxy dispatcher.
- **Proxy Activation**: `activateNetworkProxy` and `resolveNetworkProxy` (`[test/network-runtime.test.ts:35-36]()`) configure Node.js and fetch/SDK runtimes to route requests via `undici` or custom dispatchers, selectively bypassing local loopback addresses (`127.0.0.1`, `localhost`, `::1`, `[::1]`).

### Diagram: Network Proxy Architecture (Natural Language to Code Entity Space)

```mermaid
graph TD
    UI["NetworkSettingsPanel\n(src/renderer/network-settings.tsx)"] -->|GET / PUT /settings/network| API["Network API Client\n(src/renderer/api.ts)"]
    API --> Service["NetworkSettingsService\n(src/daemon/network-settings.ts)"]
    Service --> Resolver["resolveNetworkProxy()\n(src/daemon/proxy.ts)"]
    Resolver --> Activator["activateNetworkProxy()\n(src/daemon/proxy.ts)"]
    Activator --> Runtime["Runtime Fetch / OpenAI / Anthropic SDKs\n(test/network-runtime.test.ts)"]
```

Sources: `[src/renderer/network-settings.tsx:32-249]`, `[test/network-runtime.test.ts:11-92]()`

---

## 2. External Agents & MCP Launcher

OhMyGame can operate as an MCP (Model Context Protocol) server named `ohmygame-studio` [docs/external-agents.md:1-7](). This allows external coding agents (such as Claude Code, Codex, and DeepSeek Harness `dsh`) to access OhMyGame's specialized capabilities—such as media generation providers, design/asset canvases, and playtest windows—while retaining their own models and planning loops.

### Architecture & Components

The external agent integration spans three primary layers:
1. **Daemon MCP Service (`ExternalMcpService`)**: Manages tool registration, project sessions, tool execution through `ToolBridge`, and generation jobs [docs/external-agents.md:88-92]().
2. **stdio MCP Launcher (`ExternalMcpLauncher`)**: A command-line utility (`ohmygame-mcp`) that communicates via stdio JSON-RPC with external clients and forwards tool calls to the daemon over HTTP POST (`/external-mcp`) using short-lived bearer tokens [docs/external-agents.md:59-62]().
3. **Renderer Settings UI (`ExternalAgentsSettings`)**: Provides toggle switches, copy-to-clipboard commands (`claude mcp add`, `codex mcp add`), environment variable setups, and lists active recent client connections [src/renderer/external-agents-settings.tsx:20-111]().

### Diagram: External MCP Server Bridge (Natural Language to Code Entity Space)

```mermaid
graph TD
    Client["External MCP Client\n(Claude Code / Codex / dsh)"] -->|stdio JSON-RPC| Launcher["ExternalMcpLauncher\n(src/desktop/external-mcp-launcher.ts)"]
    Launcher -->|HTTP POST /external-mcp| Service["ExternalMcpService\n(src/daemon/external-mcp.ts)"]
    Service --> Bridge["ToolBridge\n(src/daemon/external-mcp.ts)"]
    Bridge --> Handlers["createAgentTools Handlers\n(src/daemon/external-mcp.ts)"]
```

Sources: `[docs/external-agents.md:1-122]`, `[src/desktop/external-mcp-launcher.ts:72-128]`, `[src/renderer/external-agents-settings.tsx:20-111]()`

---

## 3. Analytics & Authentication

### Analytics (`analytics.ts`)

Opt-out usage analytics are handled via PostHog integration (`[src/renderer/analytics.ts:1-85]()`). 
- `initializeAnalytics()` checks storage preferences (`USAGE_DATA_STORAGE_KEY`) and initializes the tracking client dynamically without bundling telemetry code into the core startup path (`[src/renderer/analytics.ts:12-15]`, `[src/renderer/analytics.ts:51-52]`).
- `AnalyticsUrlScrubber` sanitizes event parameters and URLs before dispatch (`[src/renderer/analytics.ts:2-65]()`).
- `setAnalyticsAccount(id)` associates usage data exclusively with authenticated OhMyGame user account IDs (`[src/renderer/analytics.ts:38-42]()`).

### Authentication (`auth.tsx`)

Authentication state and Supabase integration are encapsulated in `AuthProvider` (`[src/renderer/auth.tsx:42-160]()`).
- Manages `AuthState` (`loading`, `signed-out`, `signed-in`) and synchronizes cloud sessions via `syncCloudSession` (`[src/renderer/auth.tsx:10-13]`, `[src/renderer/auth.tsx:60-66]()`).
- Supports local development bypass via `isLocalDebugEnabled()` and `LOCAL_DEBUG_USER` when loopback hostnames are active (`[src/renderer/auth.tsx:31-35]`, `[src/renderer/auth.tsx:46-49]()`).
- Handles OAuth callbacks coming from desktop bridge interfaces (`[src/renderer/auth.tsx:105-136]()`).

Sources: `[src/renderer/analytics.ts:1-85]`, `[src/renderer/auth.tsx:42-160]()`

---

## 4. Diagnostics & System Export

The diagnostics subsystem gathers telemetry, runtime logs, data directory paths, and process health metrics to assist in troubleshooting.

- **Status Checks**: The renderer monitors daemon generation generation and recovery states via `useReadyRuntimeGeneration()` (`[src/renderer/network-settings.tsx:33]()`) and `updateRuntimeConnection()` (`[test/runtime-recovery.test.tsx:99]()`).
- **Endpoint Inspection**: Desktop runtime connections record daemon URLs, tokens, process PIDs, and contract versions within data directory metadata files (`endpoint.json`, `settings.json`, `tools.json`) [docs/external-agents.md:112-119]().
- **Error Boundaries & Recovery**: When service disconnects occur, recovery flows automatically re-establish event streams and pause active previews while preserving user input buffers (`[test/runtime-recovery.test.tsx:123-156]()`).

Sources: `[test/runtime-recovery.test.tsx:1-156]`, `[docs/external-agents.md:112-120]()`

---

# Page: Build, Packaging & Release

# Build, Packaging & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/release-desktop.yml
- CHANGELOG.md
- bun.lock
- docs/desktop-releases.md
- electron-builder.yml
- package.json
- scripts/check-packaged-desktop.mjs
- scripts/isolated-desktop-archive.mjs
- scripts/prepare-desktop-runtime.mjs
- src/shared/changelog.ts
- test/desktop-runtime-packaging.test.ts
- test/release-notes.test.ts

</details>



The build, packaging, and release subsystem provides the automation, compilation pipelines, desktop packaging configurations, and release workflows required to transform the `ohmygame` source code into production-ready desktop applications for macOS and Windows. This layer coordinates TypeScript compilation, Vite bundling, Node.js runtime embedding, ASAR packing, code signing, CI/CD pipeline automation via GitHub Actions, and strict changelog validation.

For detailed instructions and lower-level configuration, see the child pages:
- [Desktop Packaging & Updates](#10.1)
- [CI, Testing & Changelog](#10.2)

---

## Build & Packaging Overview

The build pipeline compiles the host/daemon processes, bundles the React renderer, embeds a minimal standalone Node.js runtime, and packages the entire application archive via `electron-builder`.

```mermaid
graph TD
    A["Bun Workspace"] --> B["build:host (TypeScript/esbuild)"]
    A --> C["build:renderer (Vite)"]
    A --> D["prepare:desktop-runtime (Node.js)"]
    B --> E["build:desktop-app"]
    C --> E
    D --> E
    E --> F["electron-builder.yml"]
    F --> G["checkPackagedDesktop (scripts/check-packaged-desktop.mjs)"]
    G --> H["Packed App / Installer (.dmg, .exe)"]
```
*Figure 1: High-level compilation and desktop packaging pipeline.*

Sources: [package.json:17-55](), [electron-builder.yml:1-88](), [scripts/check-packaged-desktop.mjs:12-97]()

---

## 10.1 Desktop Packaging & Updates

The desktop packaging layer takes the compiled distribution artifacts and bundles them into secure, self-contained desktop applications. Configuration is managed via `electron-builder.yml`, which dictates ASAR packing, file exclusions, unpacked native dependencies (such as `ffmpeg-static` and `sharp`), and extra resources like bundled plugins and skill markdown files [electron-builder.yml:1-57](). 

Runtime preparation scripts download and verify standalone Node.js binaries for target platforms (`darwin-arm64` and `win32-x64`) to ensure the background Fastify daemon functions independently of any host Node installation [scripts/prepare-desktop-runtime.mjs:8-69](). Post-pack validation scripts (`checkPackagedDesktop`) execute smoke tests against assembled application archives to verify authentication enforcement, MCP protocol handshakes, and asset integrity prior to publishing [scripts/check-packaged-desktop.mjs:12-97](). Auto-updates are driven by `electron-updater` querying a generic HTTPS update feed hosted on cloud storage [docs/desktop-releases.md:3-17]().

For deep technical details on builder settings, runtime isolation, installer scripts, and smoke check routines, see [Desktop Packaging & Updates](#10.1).

Sources: [electron-builder.yml:1-88](), [scripts/prepare-desktop-runtime.mjs:8-69](), [scripts/check-packaged-desktop.mjs:12-97](), [docs/desktop-releases.md:3-123]()

---

## 10.2 CI, Testing & Changelog

Release automation and quality assurance are governed by GitHub Actions workflow configurations, Vitest test suites, and strict changelog compliance protocols [/.github/workflows/release-desktop.yml:1-174](), [package.json:45-54](), [src/shared/changelog.ts:25-83]().

```mermaid
graph TD
    A["Push Tag v* or workflow_dispatch"] --> B["release-notes job (scripts/release-notes.mjs)"]
    B --> C["Windows Job (windows-latest)"]
    B --> D["Mac Job (macos-15)"]
    C --> E["package:win (electron-builder)"]
    D --> F["package:mac (electron-builder)"]
    E --> G["Upload Windows Artifacts"]
    F --> H["Upload macOS Artifacts"]
    G --> I["release Job (GitHub Release & R2 Sync)"]
    H --> I
```
*Figure 2: CI workflow execution graph for desktop builds and releases.*

Sources: [/.github/workflows/release-desktop.yml:1-174](), [package.json:39-40](), [src/shared/changelog.ts:25-83]()

The `release-desktop.yml` workflow enforces changelog validity before initiating platform-specific builds [/.github/workflows/release-desktop.yml:20-31](). The changelog parser (`parseChangelog`) validates release versions against semver specifications, ensures date formats are correct, and verifies that every pull request reference includes its contributing author (`by @login`) [src/shared/changelog.ts:7-101](). Unit and integration test suites run via Vitest to confirm codebase stability across core daemon APIs, publisher contracts, and node runtimes [package.json:45-54]().

For full details on workflow steps, test fixtures, patch files, and changelog verification rules, see [CI, Testing & Changelog](#10.2).

Sources: [/.github/workflows/release-desktop.yml:1-174](), [package.json:45-54](), [src/shared/changelog.ts:25-101](), [test/release-notes.test.ts:50-176]()

---

# Page: Desktop Packaging & Updates

# Desktop Packaging & Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/release-desktop.yml
- .oxlintrc.json
- CHANGELOG.md
- build/check-process.cmd
- build/icon-macos.svg
- build/icon-windows.svg
- build/icon.icns
- build/icon.ico
- build/installer.nsh
- build/logo.svg
- build/messages.yml
- bun.lock
- docs/desktop-releases.md
- docs/runtime-recovery.md
- electron-builder.yml
- package.json
- patches/app-builder-lib@26.15.3.patch
- scripts/build-mac-icon.swift
- scripts/build-win-icon.mjs
- scripts/check-packaged-desktop.mjs
- scripts/isolated-desktop-archive.mjs
- scripts/prepare-desktop-runtime.mjs
- scripts/test-ablation.mjs
- scripts/test-installer-progress.mjs
- src/desktop/updater.ts
- src/shared/changelog.ts
- src/shared/desktop-update.ts
- test/desktop-installer-contract.test.ts
- test/desktop-installer-process.test.ts
- test/desktop-runtime-packaging.test.ts
- test/desktop-update-ui.test.tsx
- test/desktop-updater-close.test.ts
- test/desktop-updater.test.ts
- test/release-notes.test.ts

</details>



This page details the desktop packaging, runtime preparation, ASAR unpacking rules, Windows/macOS installer scripts, application icons, auto-updater flows, and packaged smoke checks used to build production distributions of OhMyGame.

---

## 1. Electron-Builder Configuration & Resource Layout

OhMyGame uses `electron-builder` to package the compiled application into distributable artifacts for macOS (`.dmg`, `.zip`) and Windows (`.nsis`) [electron-builder.yml:1-90](). The build parameters are specified in `electron-builder.yml`, which defines ASAR archiving, unpacked native modules, file inclusions, and extra resources.

```mermaid
graph TD
  A["electron-builder.yml"] --> B["app.asar Archive"]
  A --> C["app.asar.unpacked"]
  A --> D["extraResources"]
  B --> B1["dist/desktop/**/*.js"]
  B --> B2["dist/daemon/**/*.js"]
  B --> B3["dist/renderer/**/*"]
  C --> C1["node_modules/esbuild/**/*"]
  C --> C2["node_modules/ffmpeg-static/**/*"]
  C --> C3["node_modules/sharp/**/*"]
  D --> D1["plugins/ & preinstalled-plugins/"]
  D --> D2["runtime/node/ (Node.js binary)"]
  D --> D3["desktop-config.json"]

  classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Title: Packaging Resource Architecture*

Sources: `electron-builder.yml:1-57` [], `package.json:1-134` []

The `electron-builder.yml` configuration mandates several critical behaviors:
- **ASAR Archiving**: Main code and assets are packed into an ASAR archive, but binary modules that spawn processes or load native libraries (`esbuild`, `ffmpeg-static`, `sharp`, and `@img`) are explicitly placed in `asarUnpack` so they remain accessible as loose files on disk [electron-builder.yml:3-13]().
- **Extra Resources**: Standalone tools, bundled templates, and the isolated Node.js runtime are copied into the application package via `extraResources` [electron-builder.yml:39-57](). This includes `plugins`, `plugin-ui`, `integrations/skills`, `preinstalled-plugins`, `examples`, and `desktop-config.json`.
- **Pre-pack & Post-pack Hooks**: Before packing, `scripts/prepare-desktop-typebox.mjs` runs [electron-builder.yml:4](). After packing, `scripts/check-packaged-desktop.mjs` executes smoke checks against the assembled directory [electron-builder.yml:5]().

Sources: `electron-builder.yml:1-57` [], `scripts/check-packaged-desktop.mjs:12-97` []

---

## 2. Runtime Preparation & Native Binaries

Because OhMyGame relies on an embedded Fastify daemon [1.2]() and external CLI tools (like Claude Code and Codex bridges), desktop distributions bundle a minimal, standalone Node.js runtime [scripts/prepare-desktop-runtime.mjs:8-25]().

```mermaid
graph TD
  A["scripts/prepare-desktop-runtime.mjs"] --> B["Download Node.js v22.19.0 Tarball/Zip"]
  B --> C["Verify SHA256 Checksum"]
  C --> D["Extract into .runtime/node"]
  D --> E["Remove include/share/docs"]
  E --> F["Generate desktop-config.json"]
  F --> G["Bundled via extraResources in electron-builder.yml"]

  classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Title: Desktop Runtime Preparation Flow*

Sources: `scripts/prepare-desktop-runtime.mjs:8-100` [], `electron-builder.yml:51-54` []

### Runtime Footprint & Native Modules
- **Minimal Node Runtime**: `scripts/prepare-desktop-runtime.mjs` fetches Node.js v22.19.0 for the target architecture (`darwin-arm64` or `win32-x64`), strips unnecessary headers (`include/`, `share/`, `CHANGELOG.md`, `README.md`), and packages it into `runtime/node` [scripts/prepare-desktop-runtime.mjs:8-68]().
- **FFmpeg & Sharp Unpacking**: `ffmpeg-static` and `sharp` (which loads native `libvips` binaries) cannot execute correctly from inside a compressed ASAR archive [electron-builder.yml:6-13](). `electron-builder.yml` unpacks them into `app.asar.unpacked`, and `scripts/check-packaged-desktop.mjs` asserts their presence and validates binary licenses before final packaging [scripts/check-packaged-desktop.mjs:37-42]().

Sources: `scripts/prepare-desktop-runtime.mjs:8-68]`, `scripts/check-packaged-desktop.mjs:37-42` []

---

## 3. Windows Installer Scripts & Localization

Windows distributions use the Nullsoft Scriptable Install System (NSIS) configured via `electron-builder.yml` and customized using `build/installer.nsh` [electron-builder.yml:67-83]().

### Installer Features & Safeguards
- **Installation Scope & Directory**: The installer runs in multi-user or single-user mode (`oneClick: false`), allowing users to select a custom installation directory (`allowToChangeInstallationDirectory: true`) [electron-builder.yml:80-82]().
- **Data Preservation**: `deleteAppDataOnUninstall: false` ensures that user projects, configuration data, and local databases stored in `.ohmygame/` are never deleted when upgrading or uninstalling the application [electron-builder.yml:79]().
- **Progress & Process Checking**: Pinned patches to `app-builder-lib` (`patches/app-builder-lib@26.15.3.patch`) expose extraction hooks and progress indicators [docs/desktop-releases.md:106-110](). The script `build/installer.nsh` executes robust process checks (`build/check-process.cmd`) using PowerShell/CIM with fallback error codes to verify if running instances of OhMyGame are locking target files [test/desktop-installer-contract.test.ts:84-94]().
- **Localization**: Installer strings in `build/messages.yml` provide dual-language support for `en_US` and `zh_CN` [docs/desktop-releases.md:114-122]().

Sources: `electron-builder.yml:67-83]`, `docs/desktop-releases.md:98-122]`, `test/desktop-installer-contract.test.ts:8-103` []

---

## 4. Auto-Updater Flows & Release Feeds

Packaged builds check for application updates using `electron-updater` connected to a generic HTTPS update feed [docs/desktop-releases.md:3-5]().

```mermaid
sequenceDiagram
  participant App as "OhMyGame Desktop"
  participant Updater as "DesktopUpdater (src/desktop/updater.ts)"
  participant Feed as "Cloudflare R2 Update Feed"
  participant OS as "OS Shell / Squirrel.Mac"

  App->>Updater: check() triggered (Startup / Timer / Focus)
  Updater->>Feed: Request latest.yml / latest-mac.yml
  Feed--agerurn: UpdateInfo (version, blockmap)
  alt Update Available
    Updater->>App: Emit "update-available"
    alt Automatic Updates Enabled
      Updater->>Feed: downloadUpdate()
      Feed--agerurn: Binary Transfer & Progress Events
      Updater->>App: Emit "update-downloaded"
      Note over Updater,OS: Windows: Installs on quit.<br/>macOS: Handed to Squirrel.Mac for staging.
    end
  end
```
*Title: Auto-Updater Sequence and Lifecycle*

Sources: `src/desktop/updater.ts:32-163]`, `docs/desktop-releases.md:3-92` []

### Update Logic & Throttling
- **Check Schedule**: Packaged builds check once upon opening the main window, then every four hours, and upon window focus/reveal if the previous check occurred more than thirty minutes ago [docs/desktop-releases.md:54-61]().
- **Release Feed**: Artifacts (`latest.yml`, `latest-mac.yml`, installer binaries, and blockmaps) are uploaded to a Cloudflare R2 bucket with immutable cache headers [docs/desktop-releases.md:3-22](). The repository variable `DESKTOP_UPDATE_URL` points to this public feed URL [docs/desktop-releases.md:23-31]().
- **Platform Specific Staging**: On Windows, downloading a newer release replaces prior downloads [docs/desktop-releases.md:79-84](). On macOS, completed downloads are handed off to `Squirrel.Mac` to stage for installation on quit [src/desktop/updater.ts:91-95]().

Sources: `src/desktop/updater.ts:32-163]`, `docs/desktop-releases.md:3-92` []

---

## 5. Packaged Smoke Checks & CI Verification

Before release installers are finalized, `scripts/check-packaged-desktop.mjs` runs inside the `afterPack` lifecycle hook of `electron-builder` [electron-builder.yml:5](). It validates the integrity of the packaged archive without requiring a full desktop UI session.

```mermaid
graph TD
  A["electron-builder afterPack hook"] --> B["scripts/check-packaged-desktop.mjs"]
  B --> C["Verify Story Resources & Pi AI Patches"]
  C --> D["Isolate Desktop Archive"]
  D --> E["Start Daemon Process with Packaged Executable"]
  E --> F["Test Authenticated API (/projects -> 401 & 200)"]
  F --> G["Execute External MCP Handshake (ohmygame-studio)"]
  G --> H["Validate FFmpeg Binary & License Files"]

  classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Title: Packaged Desktop Verification Pipeline*

Sources: `scripts/check-packaged-desktop.mjs:12-97]`, `electron-builder.yml:5` []

### Verification Steps
1. **ASAR & Patch Consistency**: Verifies that packaged story resources match build outputs and that runtime patches (such as `@earendil-works/pi-ai` provider failure handlers) are correctly applied [scripts/check-packaged-desktop.mjs:19-31]().
2. **Daemon Isolation & Authentication**: Spawns the daemon process using the packaged binary and isolated data directories, confirming that unauthenticated requests receive a `401 Unauthorized` status while bearer-token requests return `200 OK` [scripts/check-packaged-desktop.mjs:47-81]().
3. **External MCP Handshake**: Tests the external MCP launcher script (`external-mcp-main.js`) via JSON-RPC `initialize` to ensure it correctly identifies the `ohmygame-studio` server from the packaged archive [scripts/check-packaged-desktop.mjs:82-119]().

Sources: `scripts/check-packaged-desktop.mjs:12-119]`, `.github/workflows/release-desktop.yml:32-158` []

---

Sources: `package.json:1-134` [], `electron-builder.yml:1-91` [], `docs/desktop-releases.md:1-123` [], `.github/workflows/release-desktop.yml:1-174` [], `test/desktop-runtime-packaging.test.ts:1-198` [], `scripts/check-packaged-desktop.mjs:1-120` [], `scripts/prepare-desktop-runtime.mjs:1-124` [], `test/desktop-installer-contract.test.ts:1-104` [], `src/desktop/updater.ts:1-368` []

---

# Page: CI, Testing & Changelog

# CI, Testing & Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/config.yml
- .github/actions/setup-platform/action.yml
- .github/actions/setup-platform/windows-modules.ps1
- .github/workflows/ci.yml
- .github/workflows/release-desktop.yml
- CHANGELOG.md
- SECURITY.md
- bun.lock
- docs/desktop-releases.md
- electron-builder.yml
- package.json
- scripts/check-packaged-desktop.mjs
- scripts/isolated-desktop-archive.mjs
- scripts/plugin-ui-regression-browser.cjs
- scripts/prepare-desktop-runtime.mjs
- src/daemon/process-lifecycle.ts
- src/renderer/assets/home/OFL.txt
- src/renderer/assets/sidebar/OFL.txt
- src/shared/changelog.ts
- test/desktop-runtime-packaging.test.ts
- test/provider-environment.ts
- test/provider-model-settings.test.ts
- test/release-notes.test.ts
- tsconfig.json
- vite.config.ts
- vitest.windows.config.ts

</details>



This page details the continuous integration (CI) workflows, test execution environment, vitest configurations, changelog validation mechanisms, release notes generation, and patched dependency structures used in the OhMyGame codebase.

## Purpose and Scope

The CI, testing, and release pipeline ensures cross-platform stability (Ubuntu, macOS, Windows), validates versioning and changelog compliance prior to releases, and manages downstream patches for third-party dependencies. The configuration relies heavily on GitHub Actions [`.github/workflows/ci.yml:1-109](), Bun as the primary package manager and test runner [`package.json:45-45](), and Vitest as the core testing engine [`vite.config.ts:50-59]().

Sources: [package.json:45-55](), [.github/workflows/ci.yml:1-108](), [vite.config.ts:50-59]()

---

## GitHub Workflows & CI Pipeline

The continuous integration architecture is split across multiple GitHub Actions workflows: pull request validation and push integration on `ci.yml` [.github/workflows/ci.yml:1-108](), and desktop packaging and release signing on `release-desktop.yml` [.github/workflows/release-desktop.yml:1-278]().

### CI Workflow (`ci.yml`)

The main CI pipeline (`CI`) executes three primary job groups on pull requests and pushes to `dev` and `main` branches [.github/workflows/ci.yml:1-9]():
1. **`ubuntu-build`**: Sets up Node.js `22.19.0` and Bun `1.4.2`, installs dependencies with `bun install --frozen-lockfile`, executes `bun run changelog:check`, validates type definitions (`bun run typecheck`), runs linters (`bun run lint`), checks component contracts, runs ablation dry-runs, builds the renderer, and tests the node runtime [.github/workflows/ci.yml:18-48]().
2. **`platform-tests`**: Matrix job spanning `ubuntu-latest`, `macos-15`, and `windows-latest` across two test shards (`shard: [1, 2]`). It executes `bun run test` with sharding arguments and uses specialized Vitest configurations on Windows [`-c vitest.windows.config.ts`] [.github/workflows/ci.yml:49-61]().
3. **`platform-build`**: Matrix build for macOS and Windows that verifies desktop builds, renderer compilation, game recording integration, and plugin UI regression testing [`.github/workflows/ci.yml:62-98]().

```mermaid
graph TD
  A["Push / PR Event"] --> B["ubuntu-build"]
  A --> C["platform-tests (Ubuntu, macOS, Windows)"]
  A --> D["platform-build (macOS, Windows)"]
  
  B -->|"bun run changelog:check"| E["Changelog Validation"]
  B -->|"bun run typecheck & lint"| F["Static Analysis"]
  B -->|"bun run test:node-runtime"| G["Daemon Runtime Verification"]
  
  C -->|"bun run test -- --shard=N/2"| H["Vitest Unit & Integration Suites"]
  
  D -->|"bun run build:renderer"| I["Vite Renderer Build"]
  D -->|"node scripts/test-game-recording.mjs"| J["Game Recording Test"]
  D -->|"bun run plugin-ui:regression"| K["UI Regression Suite"]
  
  E --> L["check Job"]
  F --> L
  G --> L
  H --> L
  I --> L
  J --> L
  K --> L
  
  classDef default stroke:#000,fill:#fff;
```
*Figure 1: GitHub Actions CI workflow execution topology.*

Sources: [.github/workflows/ci.yml:1-108](), [.github/workflows/release-desktop.yml:1-31]()

---

## Vitest Configurations & Test Suite Layout

Tests are located under the `test/` directory and executed via Vitest configured in `vite.config.ts` [vite.config.ts:50-59]() and specialized configurations such as `vitest.windows.config.ts`.

### Test Environment & Parameters

The global Vitest settings defined in `vite.config.ts` specify:
- **Test file patterns**: Matches all files matching `test/**/*.test.{ts,tsx}` [vite.config.ts:50-51]().
- **Setup files**: Loads provider environments and DOM testing environment fixtures via `test/provider-environment.ts` and `test/dom-environment.ts` [vite.config.ts:52-52]().
- **Workers & Timeouts**: Restricts maximum parallel workers to `4` to prevent parser or grammar initialization race conditions on Bun, elevates `testTimeout` to `30,000`ms for playable builds, and sets poll expectations to `10,000`ms [vite.config.ts:53-58]().

```mermaid
graph TD
  subgraph TestExecution ["Test Suite Layout & Config"]
    VC["vite.config.ts"] -->|setupFiles| PE["test/provider-environment.ts"]
    VC -->|setupFiles| DE["test/dom-environment.ts"]
    VC -->|include| TF["test/**/*.test.{ts,tsx}"]
    TF --> PT["Publish & Client Tests\n(test/publish.test.ts)"]
    TF --> RT["Desktop Runtime Packaging Tests\n(test/desktop-runtime-packaging.test.ts)"]
    TF --> MS["Model Settings Tests\n(test/provider-model-settings.test.ts)"]
  end

  classDef default stroke:#000,fill:#fff;
```
*File entity map for the Vitest test architecture.*

Sources: [vite.config.ts:50-59](), [test/desktop-runtime-packaging.test.ts:1-29]()

---

## Changelog Validation & Release Notes Automation

Changelog maintenance and release notes generation are enforced programmatically using `CHANGELOG.md` [CHANGELOG.md:1-142](), `src/shared/changelog.ts`, and scripts such as `scripts/release-notes.mjs`.

### Changelog Schema and Checking

Releases and pull requests validate changelog entries using `bun run changelog:check`, which invokes `node scripts/release-notes.mjs --check` [package.json:39-40](). The changelog string is parsed into structured version blocks containing `Added`, `Changed`, and `Fixed` sections, which are embedded into the client application build at compile time via Vite's `define` block [vite.config.ts:19-22]().

```mermaid
sequenceDiagram
  participant CI as CI Workflow
  participant RN as scripts/release-notes.mjs
  participant CL as CHANGELOG.md
  participant VT as vite.config.ts
  
  CI->>RN: bun run changelog:check [--check]
  RN->>CL: Read and parse version entries
  alt Invalid or Missing Entry
    RN-->>CI: Exit code non-zero (Fail build)
  else Valid Changelog
    RN-->>CI: Success exit code (0)
  end
  VT->>CL: readFileSync(CHANGELOG.md)
  VT->>VT: parseChangelog() injected to __APP_CHANGELOG__
```
*Figure 2: Changelog validation and build-time injection flow.*

Sources: [package.json:39-40](), [CHANGELOG.md:1-10](), [vite.config.ts:19-22](), [src/shared/changelog.ts:1-30]()

---

## Patched Dependencies & Workspace Patches

The project manages specific third-party module modifications through the `patchedDependencies` section in `package.json` [package.json:124-130](). These patches target upstream libraries required for desktop integration, ASAR extraction safety, and compiler compatibility.

### Patched Packages

The following package patches are maintained under the `patches/` directory and automatically applied during dependency installation:
- `app-builder-lib@26.15.3`: `patches/app-builder-lib@26.15.3.patch` [package.json:125-125]()
- `@earendil-works/pi-ai@1.3.0`: `patches/@earendil-works%2Fpi-ai@1.3.0.patch` [package.json:126-126]()
- `electron-updater@6.8.9`: `patches/electron-updater@6.8.9.patch` [package.json:127-127]()
- `pi-mcp-adapter@2.27.0`: `patches/pi-mcp-adapter@2.27.0.patch` [package.json:128-128]()
- `prismjs@1.30.0`: `patches/prismjs@1.30.0.patch` [package.json:129-129]()

These patches are verified during packaged desktop checks (`scripts/check-packaged-desktop.mjs`) to ensure binary equivalence between runtime modules and expected source patches [scripts/check-packaged-desktop.mjs:23-31]().

Sources: [package.json:124-130](), [scripts/check-packaged-desktop.mjs:23-31]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/README.md
- docs/plugins.md
- docs/runtime.md
- src/daemon/agent.ts
- src/daemon/app.ts
- src/daemon/plugin-services.ts
- src/daemon/projects.ts
- src/renderer/agent-timeline.tsx
- src/renderer/api.ts
- src/renderer/composer.tsx
- src/renderer/locales/en.ts
- src/renderer/locales/zh-CN.ts
- src/renderer/playtest.tsx
- src/renderer/plugin-store.tsx
- src/renderer/plugins.tsx
- src/renderer/project-shell.tsx
- src/renderer/prompt-box.tsx
- src/renderer/state.ts
- src/renderer/styles.css
- src/renderer/turn-display.ts
- src/shared/contracts.ts
- src/shared/plugins.ts
- test/agent-timeline.test.tsx
- test/agent.test.ts
- test/app.test.ts
- test/plugin-catalog-api.test.ts
- test/plugin-catalog-view.test.tsx
- test/plugin-library-ui.test.tsx
- test/project-shell-checkpoints.test.tsx
- test/projects.test.ts
- test/renderer-api.test.ts
- test/renderer-state.test.ts
- test/turn-display.test.ts

</details>



## Purpose and Scope
This page defines OhMyGame-specific terms, core architectural concepts, data structures, and runtime primitives across the daemon, renderer, agent systems, canvas workspaces, playables, plugin platform, and publishing pipeline. Each entry provides technical context, data flow details, and code pointers to facilitate navigation of the codebase.

---

## 1. Core Architecture & Runtime

### Daemon
The local-first Fastify HTTP and Server-Sent Events (SSE) server that manages projects, conversations, file system operations, background agent execution, and preview servers (`[src/daemon/app.ts:32-35]()`, `[docs/runtime.md:8-11]()`). Spawned and supervised by the Electron main process, it listens on loopback (`127.0.0.1`) and acts as the authoritative computation engine for all workspace state.

### Runtime Token
A cryptographically secure, process-scoped secret token generated by the Electron main process when spawning the daemon (`[docs/runtime.md:28-34]`). It is passed to the secure preload bridge (`[src/renderer/api.ts:133-136]()`) and included in HTTP headers for client-daemon communication, ensuring that only the authorized desktop renderer instance can access daemon REST and SSE endpoints.

### ProjectState
The shared TypeScript contract representing an OhMyGame project's metadata configuration, including its unique identifier, display name, project type (`web-game`, `interactive-story`, `asset-canvas`, `godot-game`, or `plugin`), modification timestamps, preview settings, and appearance overrides (`[src/shared/contracts.ts:64]`, `[src/daemon/projects.ts:34-58]()`).

### Preview Readiness
The lifecycle state of a project's preview server indicating whether static assets or dev servers (such as Vite/Node subprocesses) have fully initialized and are actively responding to HTTP requests (`[src/daemon/preview.ts:81]()`, `[src/shared/contracts.ts:9]`). Managed by `PreviewManager`, it transitions through `waiting`, `starting`, `ready`, or `error` states.

### ASAR Unpack
An electron-builder packaging configuration that extracts specific native binaries, scripts, or dependency packages (such as Node.js distributions and CLI toolchains) outside of the compressed Electron `.asar` archive (`[docs/runtime.md:44-51]()`). This ensures external tools and workspace scripts can execute via standard file system paths without failing on packed archive reads.

### Update Feed
The release telemetry and patch endpoint configuration managed by the desktop update manager (`[src/renderer/api.ts:90]()`), polling remote distribution metadata to orchestrate background downloads and in-app desktop installer notifications.

```mermaid
title "Architecture Bridge: Core Runtime & Daemon"
graph TD
    DesktopApp[""Electron Main Process""] -->|Spawns & Supervises| Daemon[""Fastify Daemon (src/daemon/app.ts)""]
    DesktopApp -->|Passes Token| PreloadBridge[""Preload Bridge (src/renderer/api.ts)""]
    PreloadBridge -->|HTTP + SSE + Token| Daemon
    Daemon -->|Manages| ProjectState[""ProjectMetadata (src/daemon/projects.ts)""]
    Daemon -->|Controls| PreviewManager[""Preview Readiness (src/daemon/preview.ts)""]
```
*Sources: `[src/daemon/app.ts:32-35]()`, `[src/renderer/api.ts:133-136]()`, `[src/shared/contracts.ts:64]`, `[src/daemon/projects.ts:34-58]()`, `[src/daemon/preview.ts:81]()`, `[docs/runtime.md:28-34]()`*

---

## 2. Agent Conversations & Execution

### Turn
A discrete agent execution cycle triggered by a user prompt (`[src/daemon/agent.ts:130-135]()`, `[docs/runtime.md:67-68]()`). A turn begins when the client posts a prompt to a conversation (`[test/app.test.ts:70-73]()`), runs through language model generation and tool executions, and ends when the agent returns a completion or encounters an error or cancellation.

### ThreadItem
A unified serialization unit representing a single item in a conversation timeline (`[src/shared/contracts.ts]`, `[src/daemon/agent.ts:124-139]()`). Thread items include user prompts, assistant text messages, dynamic tool calls (`dynamicToolCall`), MCP tool invocations (`mcpToolCall`), questionnaire requests (`userInputRequest`), plan approval requests, and checkpoint markers.

### Checkpoint
A point-in-time snapshot of project workspace changes tied to a specific session entry (`[src/daemon/checkpoints.ts:3-7]()`, `[src/daemon/checkpoint-extension.ts:46-50]()`). Checkpoints allow the UI to display diffs of files modified during a turn, revert unwanted modifications, or roll back conversation state to prior milestones.

### Steering
The ability to inject instructions or follow-up prompts into an ongoing agent turn without interrupting or terminating the current reasoning loop (`[src/daemon/agent.ts:63]()`, `[src/renderer/project-shell.tsx:92]()`). Steering prompts are queued and processed by the coding agent session manager to guide live generation.

### Compaction
The process of summarizing and compressing older conversation logs in a session history to fit within model context window limits while preserving critical workspace context (`[src/daemon/agent.ts:64-65]()`, `[src/renderer/project-shell.tsx:63]()`).

### Handoff Summary
A structured summary generated during conversation compaction or tree navigation (`[src/daemon/agent.ts:68]()`) that encapsulates previous task states, decisions, and file modifications so the agent retains continuity across compacted boundaries.

```mermaid
title "Architecture Bridge: Agent Execution & Turns"
graph TD
    UserPrompt[""Client Prompt (test/app.test.ts)""] -->|Initiates| Turn[""Agent Turn (src/daemon/agent.ts)""]
    Turn -->|Executes Tools & LLM| ThreadItem[""ThreadItem Array (src/shared/contracts.ts)""]
    ThreadItem -->|Creates Snapshot| Checkpoint[""CheckpointStore (src/daemon/checkpoints.ts)""]
    Turn -->|Context Overflow| Compaction[""Compaction & Handoff Summary""]
    Turn -->|Live Guidance| Steering[""Steering Queue (src/renderer/project-shell.tsx)""]
```
*Sources: `[src/daemon/app.ts:49]`, `[src/daemon/agent.ts:63-68]`, `[src/shared/contracts.ts]`, `[src/daemon/checkpoints.ts:3-7]()`, `[test/app.test.ts:70-73]()`*

---

## 3. Agent Runtimes, Tools & Skills

### Native Runtime
External coding agent drivers (such as Claude Code, Codex, OpenCode, or ACP) integrated into OhMyGame through adapter services (`[src/daemon/agent-runtimes/service.ts]`, `[docs/runtime.md:108-115]()`). They run as managed subprocesses with dedicated authentication profiles and model catalogs.

### Tool Bridge
The execution middleware that exposes built-in workspace tools, media generation tools, playtest tools, and external MCP servers to the coding agent (`[src/daemon/agent-tools.ts:51]()`, `[docs/runtime.md:9-10]()`). It validates tool parameters, bounds output lengths (`[src/daemon/tool-output.ts:9]()`), and tracks execution status.

### Staged Skills
Markdown skill catalogs parsed from plugin folders (`[src/daemon/agent-runtimes/skills.js]`, `[src/daemon/agent.ts:77]()`) that define specialized instructions, domain knowledge, and workflow patterns for the agent. These skills are dynamically loaded into the agent's system prompt and context.

### `game_use`
A playtest integration tool enabling the AI coding agent to launch, inspect, interact with, capture frames from, and record running games (`[src/daemon/playtest-tools.ts:61]()`, `[docs/plugins.md:116-119]()`). Through `game_use`, the agent can autonomously verify game mechanics and debug interactive behavior.

```mermaid
title "Architecture Bridge: Agent Runtimes & Tools"
graph TD
    AgentManager[""AgentManager (src/daemon/agent.ts)""] -->|Delegates to| NativeRuntime[""AgentRuntimeService (src/daemon/agent-runtimes/service.ts)""]
    AgentManager -->|Registers Tools| ToolBridge[""Agent Tools (src/daemon/agent-tools.ts)""]
    ToolBridge -->|Launches Playtest| GameUse[""game_use Tool (src/daemon/playtest-tools.ts)""]
    PluginFolders[""Plugin Folders (src/daemon/agent-runtimes/skills.js)""] -->|Loads Catalog| StagedSkills[""Staged Skills (src/daemon/agent.ts)""]
```
*Sources: `[src/daemon/agent.ts:51-77]()`, `[src/daemon/agent-runtimes/service.ts]`, `[src/daemon/playtest-tools.ts:61]()`, `[docs/plugins.md:116-119]()`*

---

## 4. Canvas Workspaces & Visual Assets

### Canvas Board / Editor State
The reactive data structures and React Flow graph states that govern visual canvases, asset whiteboards, node connections, and structured documents (`[src/daemon/canvas-workspace.ts]`, `[src/renderer/project-shell.tsx:131]()`). Managed under the `.ohmygame/canvas/` directory layout.

### Canvas Chain / Stale Node
A directed dependency relationship between canvas nodes where upstream asset modifications or prompt changes invalidate downstream nodes, marking them as `stale` (`[src/daemon/canvas-workspace.ts]`). The UI displays these stale states to prompt re-generation or re-evaluation.

### Pixel Density
Resolution scaling presets and pixel-grid configurations (`[src/renderer/styles.css:78-83]()`) used by pixel art asset templates, tilemap generators, and canvas preview viewports to maintain crisp pixel art aesthetics.

```mermaid
title "Architecture Bridge: Canvas Workspaces"
graph TD
    CanvasRoutes[""Canvas Routes (src/daemon/canvas-routes.ts)""] -->|Calls with Lock| CanvasWorkspace[""Canvas Workspace (src/daemon/canvas-workspace.ts)""]
    CanvasWorkspace -->|Validates Schema| CanvasState[""Board / Editor State & Documents""]
    CanvasState -->|Tracks Dependencies| CanvasChain[""Canvas Chain & Stale Nodes""]
```
*Sources: `[src/daemon/canvas-workspace.ts]`, `[src/renderer/styles.css:78-83]()`, `[src/daemon/canvas-routes.ts]`*

---

## 5. Playables & Web Stories

### Playable Node / Scene / Signal / Exit
The structural primitives of the interactive story and web story graph model (`[src/shared/playable-nodes.ts]`, `[src/daemon/projects.ts:16-17]()`).
- **Node**: An authoring card representing narrative beats, minigames, or dialogue blocks.
- **Scene**: A container grouping related playable nodes.
- **Signal**: Event triggers passing data between nodes.
- **Exit**: Conditional pathways routing player choices to subsequent nodes.

### Back Stack
A runtime navigation stack within the playable player protocol that records visited scene IDs and node histories, allowing players to step backward through narrative branches.

### Node Runtime
The isolated iframe or web worker execution container governed by `src/shared/playable-player-protocol.js` that renders playable game scenes, executes story scripts, and communicates telemetry back to the editor workspace.

### Playtest Viewport
The dimension and scaling configuration governing the playtest render target (`[src/shared/contracts.ts:17-21]()`). Options include built-in viewports (`fit`, `tablet`, `mobile`, `mobile-landscape`) or custom plugin-defined preview devices (`publisher/name:device`).

```mermaid
title "Architecture Bridge: Playables & Story Web"
graph TD
    PlayableEditor[""Playable Editor (src/renderer/playable-editor-workspace.tsx)""] -->|Validates Graph| GraphSchema[""graph.json Schema (src/daemon/projects.ts)""]
    GraphSchema -->|Executes in| NodeRuntime[""Node Runtime (src/shared/playable-player-protocol.js)""]
    NodeRuntime -->|Managed by| PlaytestViewport[""Preview Viewports (src/shared/contracts.ts)""]
```
*Sources: `[src/shared/contracts.ts:17-21]`, `[src/daemon/projects.ts:16-17]`, `[src/shared/playable-player-protocol.js]`, `[src/renderer/playable-editor-workspace.tsx]`*

---

## 6. Plugin Platform & Publishing

### Plugin Manifest
The foundational JSON descriptor located at `.ohmygame-plugin/plugin.json` (`[src/shared/plugin-manifest.ts]`, `[docs/plugins.md:3-6]()`). It specifies the plugin ID (`publisher/name`), API compatibility constraints (`engines["ohmygame-api"]`), exposed tools, MCP servers, commands, and project type contributions.

### Grants
User-approved permission scopes stored in `grants.json` (`[docs/plugins.md:74-76]()`) that dictate what system resources a plugin may access, including file system paths, network endpoints, and background execution privileges.

### Extension Host
A dedicated Node.js child process spawned per project (`[src/daemon/extension-hosts.ts]`, `[docs/plugins.md:94-96]()`) that executes native plugin lifecycle hooks (`activate(context)`) in complete isolation from the main daemon.

### `everyProject`
A configuration boolean stored in `grants.json` (`[docs/plugins.md:46-47, 75]()`) determining whether an installed plugin is automatically enabled across all project workspaces or restricted to explicitly opted-in projects.

### Quarantine / Safe Mode
Security containment states triggered when a plugin encounters fatal runtime exceptions, violates grant boundaries, or fails startup validation, disabling its extension host and isolating its file storage.

### Plugin Market Listing
A signed index entry (`market-index.json`, `[docs/plugins.md:31-33, 73]()`) published by the OhMyGame ecosystem that enables discoverability, version checking, and one-click installation of community plugins.

### Personal Publisher
A local publisher namespace (`personal/<name>`, `[docs/plugins.md:34-36]()`) assigned to plugins created locally by users through the Plugin Builder or local authoring CLI workflows.

### Plugin UI Version
The API versioning standard (`PLUGIN_HOST_API_VERSION`, `[docs/plugins.md:55-61]()`) governing web component rendering, UI gallery components (`packages/plugin-ui`), and iframe message bridge compatibility.

### Publish Archive
A compressed tarball or zip artifact generated by `ArtifactBuilder` (`[src/daemon/publish/archive.js:75]`, `[docs/runtime.md:12-15]()`) containing the compiled static web build and metadata required for community publishing and cloud deployments.

```mermaid
title "Architecture Bridge: Plugin Platform & Publishing"
graph TD
    PluginManifest[""plugin.json Manifest (src/shared/plugin-manifest.ts)""] -->|Validated By| PluginServices[""PluginServices (src/daemon/plugin-services.ts)""]
    PluginServices -->|Enforces Grants| GrantsStore[""grants.json & everyProject (docs/plugins.md)""]
    PluginServices -->|Spawns Child Process| ExtensionHost[""Extension Host (src/daemon/extension-hosts.ts)""]
    ExtensionHost -->|Packages Artifact| PublishArchive[""ArtifactBuilder (src/daemon/publish/archive.js)""]
```
*Sources: `[src/daemon/plugin-services.ts]`, `[src/daemon/extension-hosts.ts]`, `[src/daemon/publish/archive.js:75]`, `[docs/plugins.md:3-76]()`*

---

## Sources
- `[src/daemon/app.ts:32-35]()`
- `[src/renderer/api.ts:90-136]()`
- `[src/shared/contracts.ts:17-70]()`
- `[src/daemon/projects.ts:16-58]()`
- `[src/daemon/preview.ts:81]()`
- `[src/daemon/agent.ts:51-139]()`
- `[src/daemon/checkpoints.ts:3-7]()`
- `[src/daemon/checkpoint-extension.ts:46-50]()`
- `[src/daemon/playtest-tools.ts:61]()`
- `[src/daemon/tool-output.ts:9]()`
- `[src/renderer/styles.css:78-83]()`
- `[src/renderer/project-shell.tsx:63-92, 131]()`
- `[test/app.test.ts:70-73]()`
- `[docs/runtime.md:8-115]()`
- `[docs/plugins.md:3-119]()`