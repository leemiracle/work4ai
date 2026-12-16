<!-- source: DeepWiki mcp.deepwiki.com · repo nexmoe/VidBee · page 3 Core Systems · fetched 2026-11-17 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/api/src/lib/downloader.ts](apps/api/src/lib/downloader.ts)
- [apps/api/src/server.ts](apps/api/src/server.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/web/Dockerfile](apps/web/Dockerfile)
- [apps/web/package.json](apps/web/package.json)
- [packages/downloader-core/src/downloader-core.ts](packages/downloader-core/src/downloader-core.ts)
- [packages/ui/package.json](packages/ui/package.json)

</details>



This page provides an overview of the major subsystems that power VidBee's functionality across all platforms (desktop, web, and API). These systems are shared where possible, with platform-specific adaptations when necessary.

The core systems documented in this section include:
- **Download Engine ([3.1](#))**: The `DownloaderCore` class that manages download tasks, concurrency, and event emission
- **yt-dlp Integration ([3.2](#))**: Binary wrapper for spawning and controlling `yt-dlp` child processes
- **FFmpeg Integration ([3.3](#))**: Media processing for format merging and audio extraction
- **RPC API System ([3.4](#))**: oRPC-based type-safe API for the web platform
- **Real-Time Updates ([3.5](#))**: Server-Sent Events (SSE) for pushing progress updates to web clients
- **Database and History Management ([3.6](#))**: SQLite persistence layer for download history
- **Settings and Configuration ([3.7](#))**: Configuration systems across desktop and API platforms

---

## System Architecture Overview

VidBee's core systems are organized into two primary layers: shared business logic and platform-specific implementations. The `packages/downloader-core` package contains the platform-agnostic download engine that is consumed by both the desktop application (Electron) and the API server (Fastify).

**Diagram: Core Systems and Platform Integration**

```mermaid
graph TB
  subgraph "Shared Core Systems"
    DLCORE["DownloaderCore<br/>(packages/downloader-core)"]
    CONTRACT["downloaderContract<br/>(oRPC API definition)"]
    YTDLP_WRAP["YtDlpWrapInstance<br/>(yt-dlp-wrap-plus)"]
  end

  subgraph "External Binaries"
    YTDLP_BIN["yt-dlp binary<br/>(resources/ or PATH)"]
    FFMPEG_BIN["ffmpeg/ffprobe<br/>(resources/ffmpeg/ or PATH)"]
  end

  subgraph "Desktop Platform (apps/desktop)"
    MAIN["Main Process"]
    HISTORY_MGR["HistoryManager<br/>(in-memory cache)"]
    SETTINGS_STORE["electron-store<br/>(persistent settings)"]
    IPC["IPC handlers<br/>(ipcMain)"]
  end

  subgraph "Web Platform (apps/api + apps/web)"
    API_SERVER["Fastify Server<br/>(apps/api)"]
    RPC_HANDLER["RPCHandler<br/>(oRPC server)"]
    SSE_HUB["SseHub<br/>(Server-Sent Events)"]
    HISTORY_STORE["HistoryStore<br/>(direct SQLite)"]
    WEB_SETTINGS["WebSettingsStore<br/>(file-based)"]
  end

  subgraph "Database Layer"
    SQLITE["SQLite Database<br/>(better-sqlite3)"]
    DRIZZLE["Drizzle ORM<br/>(schema + migrations)"]
  end

  DLCORE --> YTDLP_WRAP
  YTDLP_WRAP --> YTDLP_BIN
  YTDLP_BIN --> FFMPEG_BIN

  MAIN --> DLCORE
  MAIN --> HISTORY_MGR
  MAIN --> SETTINGS_STORE
  MAIN --> IPC

  API_SERVER --> RPC_HANDLER
  API_SERVER --> SSE_HUB
  RPC_HANDLER --> DLCORE
  RPC_HANDLER --> HISTORY_STORE
  RPC_HANDLER --> WEB_SETTINGS
  DLCORE -.->|"emits events"| SSE_HUB

  HISTORY_MGR --> DRIZZLE
  HISTORY_STORE --> DRIZZLE
  DRIZZLE --> SQLITE

  CONTRACT -.->|"type-safe contract"| RPC_HANDLER
```

Sources: [packages/downloader-core/src/downloader-core.ts:1-1063](), [apps/api/src/lib/downloader.ts:1-36](), [apps/api/src/server.ts:1-312]()

---

## Download Engine (DownloaderCore)

The `DownloaderCore` class in [packages/downloader-core/src/downloader-core.ts:489-1062]() is the central orchestration system for all video and audio downloads. It provides a unified interface that both the desktop application and API server consume.

**Diagram: DownloaderCore Internal Architecture**

```mermaid
graph TB
  subgraph "DownloaderCore Class"
    API["Public API Methods"]
    TASK_MGR["Task Management"]
    QUEUE_MGR["Queue Processing"]
    EVENT_SYS["EventEmitter"]
  end

  subgraph "Internal State"
    TASKS_MAP["tasks: Map<string, DownloadTask>"]
    ACTIVE_MAP["active: Map<string, ActiveTask>"]
    PENDING_ARR["pending: string[]"]
    HISTORY_MAP["history: Map<string, DownloadTask>"]
    INPUT_MAP["taskInputs: Map<string, CreateDownloadInput>"]
  end

  subgraph "External Dependencies"
    YTDLP_INST["YtDlpWrapInstance"]
    PROCESS["Child Process<br/>(yt-dlp)"]
  end

  API --> TASK_MGR
  API --> QUEUE_MGR
  TASK_MGR --> TASKS_MAP
  TASK_MGR --> HISTORY_MAP
  TASK_MGR --> INPUT_MAP
  QUEUE_MGR --> ACTIVE_MAP
  QUEUE_MGR --> PENDING_ARR
  QUEUE_MGR --> YTDLP_INST
  YTDLP_INST --> PROCESS
  TASK_MGR -.->|"emits"| EVENT_SYS
```

### Key Responsibilities

The `DownloaderCore` manages four primary collections:

| Collection | Type | Purpose |
|---|---|---|
| `tasks` | `Map<string, DownloadTask>` | Master registry of all download tasks (pending, active, completed, errored, cancelled) |
| `active` | `Map<string, ActiveTask>` | Currently executing downloads with their `AbortController` and `YtDlpExecProcess` |
| `pending` | `string[]` | Queue of download IDs waiting for available slots |
| `history` | `Map<string, DownloadTask>` | Terminal-status tasks (completed, error, cancelled) for UI display |

The engine enforces a `maxConcurrent` limit (default: 3, configurable via `VIDBEE_MAX_CONCURRENT`). When a new download is created via `createDownload()`, it is added to `pending` and `processQueue()` schedules it when a slot becomes available.

### Event-Driven Updates

`DownloaderCore` extends `EventEmitter` and emits three event types:

```typescript
// Emitted when a task's status, progress, or metadata changes
downloaderCore.on('task-updated', (task: DownloadTask) => { ... })

// Emitted when active/pending queue state changes
downloaderCore.on('queue-updated', (downloads: DownloadTask[]) => { ... })

// Emitted when history is modified (task completion, removal)
downloaderCore.on('history-updated', (history: DownloadTask[]) => { ... })
```

These events enable real-time UI updates in both desktop (via IPC forwarding) and web (via SSE broadcasting).

**See [3.1](#) for complete documentation of the download engine.**

Sources: [packages/downloader-core/src/downloader-core.ts:489-1062](), [apps/api/src/lib/downloader.ts:23-35]()

---

## yt-dlp Integration

VidBee wraps `yt-dlp` using the `yt-dlp-wrap-plus` library, which provides a Node.js interface for spawning and controlling the `yt-dlp` binary as a child process. The `DownloaderCore` class instantiates a `YtDlpWrapInstance` during initialization.

**Diagram: yt-dlp Binary Resolution and Execution**

```mermaid
graph TB
  subgraph "Binary Resolution (resolveYtDlpPath)"
    ENV_VAR["process.env.YTDLP_PATH"]
    BUNDLED["resolveBundledYtDlpPath()"]
    PATH_CMD["tryCommandPath('yt-dlp')"]
  end

  subgraph "Bundled Binary Locations"
    DESKTOP_RES["apps/desktop/resources/<br/>yt-dlp.exe / yt-dlp_macos / yt-dlp_linux"]
    ASAR["process.resourcesPath/<br/>app.asar.unpacked/resources/"]
  end

  subgraph "yt-dlp Execution"
    YTDLP_WRAP["YtDlpWrapInstance"]
    EXEC_PROC["exec(args, {signal})"]
    CHILD_PROC["Child Process"]
  end

  ENV_VAR -.->|"if exists"| YTDLP_WRAP
  BUNDLED --> DESKTOP_RES
  BUNDLED --> ASAR
  BUNDLED -.->|"fallback"| YTDLP_WRAP
  PATH_CMD -.->|"final fallback"| YTDLP_WRAP

  YTDLP_WRAP --> EXEC_PROC
  EXEC_PROC --> CHILD_PROC
```

### Binary Path Resolution

The system follows a three-tier resolution strategy in [packages/downloader-core/src/downloader-core.ts:210-224]():

1. **Environment Variable**: `YTDLP_PATH` (highest priority)
2. **Bundled Binary**: Platform-specific binaries in `resources/` directory
3. **System PATH**: `yt-dlp` command in `$PATH`

The bundled binary search checks multiple directories to accommodate both development and packaged environments. For the desktop app, binaries are bundled by `electron-builder` and unpacked to `app.asar.unpacked/resources/`.

### JavaScript Runtime Support

Some websites require JavaScript execution for video extraction. `yt-dlp` supports multiple JavaScript runtimes via the `--js-runtimes` flag. VidBee resolves the runtime path in [packages/downloader-core/src/downloader-core.ts:289-338]():

```typescript
const jsRuntimeArgs = resolveJsRuntimeArgs()
// Returns: ['--js-runtimes', 'deno:/path/to/deno'] or ['--js-runtimes', 'node:/path/to/node']
```

The default runtime is `deno`, but this can be overridden via `YTDLP_JS_RUNTIME` environment variable.

**See [3.2](#) for detailed yt-dlp integration documentation.**

Sources: [packages/downloader-core/src/downloader-core.ts:157-224](), [packages/downloader-core/src/downloader-core.ts:289-338]()

---

## FFmpeg Integration

`ffmpeg` and `ffprobe` are used for media processing tasks such as merging separate video and audio streams, extracting audio from video files, and probing media metadata. The binaries are located through a similar resolution strategy to `yt-dlp`.

**Diagram: FFmpeg Binary Resolution**

```mermaid
graph TB
  subgraph "Resolution Strategy (resolveFfmpegLocation)"
    ENV_CHECK["process.env.FFMPEG_PATH"]
    YTDLP_DIR["path.dirname(ytDlpPath)"]
    BUNDLED_LOC["resolveBundledFfmpegLocation()"]
    PATH_CHECK["tryCommandPath('ffmpeg')"]
    MAC_COMMON["/opt/homebrew/bin<br/>/usr/local/bin"]
  end

  subgraph "Bundled Structure"
    RES_FFMPEG["apps/desktop/resources/ffmpeg/<br/>ffmpeg + ffprobe"]
  end

  ENV_CHECK -.->|"priority 1"| RESULT["ffmpegLocation"]
  YTDLP_DIR -.->|"priority 2"| RESULT
  BUNDLED_LOC --> RES_FFMPEG
  RES_FFMPEG -.->|"priority 3"| RESULT
  PATH_CHECK -.->|"priority 4"| RESULT
  MAC_COMMON -.->|"macOS only"| RESULT
```

### Binary Bundling and Universal Binaries

For the desktop application, `ffmpeg` and `ffprobe` are bundled under `apps/desktop/resources/ffmpeg/`. On macOS, the build process creates universal binaries that support both Intel (x64) and Apple Silicon (arm64) architectures using the `lipo` tool. This is handled in [.github/workflows/build.yml]().

The resolved `ffmpegLocation` is passed to `yt-dlp` via the `--ffmpeg-location` argument in [packages/downloader-core/src/downloader-core.ts:865-866]():

```typescript
args.push('--ffmpeg-location', this.ffmpegLocation)
```

Additionally, `process.env.FFMPEG_PATH` is set during initialization to ensure that any subprocess spawned by `yt-dlp` can locate the binaries.

**See [3.3](#) for complete FFmpeg integration details.**

Sources: [packages/downloader-core/src/downloader-core.ts:226-287](), [packages/downloader-core/src/downloader-core.ts:516-520]()

---

## RPC API System (Web Platform)

The web platform uses oRPC (OpenAPI RPC) to provide type-safe communication between the web client ([apps/web]()) and API server ([apps/api]()). The `downloaderContract` in [packages/downloader-core/src/contract.ts]() defines the API surface using Zod schemas for runtime validation.

**Diagram: oRPC Contract and Implementation**

```mermaid
graph TB
  subgraph "Contract Definition (packages/downloader-core)"
    CONTRACT["downloaderContract"]
    ZOD_SCHEMAS["Zod Schemas<br/>(input/output validation)"]
    PROCEDURES["RPC Procedures<br/>(getVideoInfo, createDownload, etc.)"]
    CONTRACT --> ZOD_SCHEMAS
    CONTRACT --> PROCEDURES
  end

  subgraph "Server Implementation (apps/api)"
    RPC_ROUTER["rpcRouter<br/>(apps/api/src/lib/rpc-router.ts)"]
    RPC_HANDLER["RPCHandler<br/>(@orpc/server/fastify)"]
    FASTIFY_ROUTES["fastify.all('/rpc/*')"]
    RPC_ROUTER -.->|"implements"| CONTRACT
    RPC_HANDLER --> RPC_ROUTER
    FASTIFY_ROUTES --> RPC_HANDLER
  end

  subgraph "Client Implementation (apps/web)"
    ORPC_CLIENT["oRPC Client<br/>(@orpc/client)"]
    WEB_UI["React Components"]
    ORPC_CLIENT -.->|"type-safe calls"| CONTRACT
    WEB_UI --> ORPC_CLIENT
  end

  ORPC_CLIENT -->|"HTTP POST /rpc/*"| FASTIFY_ROUTES
```

### Type-Safe RPC Methods

The contract exposes methods that mirror the `DownloaderCore` API. Example from [packages/downloader-core/src/contract.ts]():

```typescript
downloaderContract.router({
  getVideoInfo: downloaderContract.input(z.object({ url: z.string() })),
  createDownload: downloaderContract.input(z.object({ ... })),
  cancelDownload: downloaderContract.input(z.object({ id: z.string() })),
  // ... additional methods
})
```

Both the server implementation in [apps/api/src/lib/rpc-router.ts]() and client calls in the web UI are fully type-checked. Changes to the contract automatically propagate type errors to consumers, preventing runtime type mismatches.

### OpenAPI Documentation

The API server generates interactive Swagger documentation at `/docs` using the `OpenAPIHandler` from `@orpc/openapi/fastify`. This is configured in [apps/api/src/server.ts:121-138]():

```typescript
const openApiHandler = new OpenAPIHandler(rpcRouter, {
  plugins: [
    new OpenAPIReferencePlugin({
      schemaConverters: [new ZodToJsonSchemaConverter()],
      docsProvider: 'swagger',
      docsPath: '/docs',
      specPath: '/openapi.json'
    })
  ]
})
```

**See [3.4](#) for complete RPC API documentation.**

Sources: [packages/downloader-core/src/contract.ts](), [apps/api/src/lib/rpc-router.ts](), [apps/api/src/server.ts:106-138]()

---

## Real-Time Updates (SSE)

The web platform implements Server-Sent Events (SSE) to push real-time download progress and queue updates from the API server to connected web clients. This eliminates the need for polling and provides instant UI feedback.

**Diagram: SSE Event Flow**

```mermaid
sequenceDiagram
  participant WEB as "Web Client<br/>(apps/web)"
  participant SSE as "SseHub<br/>(apps/api/src/lib/sse.ts)"
  participant DLCORE as "DownloaderCore"

  WEB->>SSE: "GET /events (SSE connection)"
  SSE-->>WEB: "Connection established"
  
  Note over DLCORE: Download progress update
  DLCORE->>SSE: "emit('task-updated', task)"
  SSE->>WEB: "event: task-updated<br/>data: {task: {...}}"
  
  Note over DLCORE: Queue state change
  DLCORE->>SSE: "emit('queue-updated', downloads)"
  SSE->>WEB: "event: queue-updated<br/>data: {downloads: [...]}"
```

### SseHub Implementation

The `SseHub` class in [apps/api/src/lib/sse.ts]() manages multiple SSE client connections. It maintains a `Set` of `ServerResponse` objects and broadcasts events to all connected clients:

```typescript
class SseHub {
  private clients = new Set<ServerResponse>()
  
  addClient(response: ServerResponse) { ... }
  removeClient(response: ServerResponse) { ... }
  publish(event: string, data: unknown) { ... }
  closeAll() { ... }
}
```

The API server wires `DownloaderCore` events to `SseHub` in [apps/api/src/server.ts:142-147]():

```typescript
downloaderCore.on('task-updated', (task: DownloadTask) => {
  sseHub.publish('task-updated', { task })
})
downloaderCore.on('queue-updated', (downloads: DownloadTask[]) => {
  sseHub.publish('queue-updated', { downloads })
})
```

Web clients establish an SSE connection at `/events` and listen for these event types to update the UI in real-time.

**See [3.5](#) for complete SSE system documentation.**

Sources: [apps/api/src/lib/sse.ts](), [apps/api/src/server.ts:140-147](), [apps/api/src/server.ts:263-286]()

---

## Database and History Management

Download history is persisted to a SQLite database using Drizzle ORM. Both the desktop application and API server share the same database schema defined in [packages/db](), but use different persistence strategies.

**Diagram: History Persistence Architecture**

```mermaid
graph TB
  subgraph "Shared Schema (packages/db)"
    DRIZZLE_SCHEMA["downloadHistoryTable<br/>(Drizzle ORM schema)"]
    MIGRATIONS["Migration Scripts"]
  end

  subgraph "Desktop Implementation"
    HISTORY_MGR["HistoryManager<br/>(apps/desktop/src/main/lib/history-manager.ts)"]
    DESKTOP_CACHE["In-Memory Cache<br/>(Map<string, HistoryRecord>)"]
    DESKTOP_DB["SQLite Database<br/>(user data directory)"]
    HISTORY_MGR --> DESKTOP_CACHE
    HISTORY_MGR --> DESKTOP_DB
  end

  subgraph "API Implementation"
    HISTORY_STORE["HistoryStore<br/>(apps/api/src/lib/history-store.ts)"]
    API_DB["SQLite Database<br/>(VIDBEE_HISTORY_STORE_PATH)"]
    HISTORY_STORE --> API_DB
  end

  DRIZZLE_SCHEMA --> HISTORY_MGR
  DRIZZLE_SCHEMA --> HISTORY_STORE
  MIGRATIONS --> DESKTOP_DB
  MIGRATIONS --> API_DB
```

### Desktop: HistoryManager with In-Memory Cache

The desktop application uses `HistoryManager`, which maintains an in-memory cache of history records for fast access. When the application starts, it loads all history from SQLite into the cache. Terminal-status tasks are saved to the database in [apps/desktop/src/main/lib/history-manager.ts]().

### API: HistoryStore with Direct SQLite Access

The API server uses `HistoryStore` in [apps/api/src/lib/history-store.ts](), which performs direct SQLite queries without caching. Each terminal task is immediately persisted when `DownloaderCore` emits the `task-updated` event in [apps/api/src/lib/downloader.ts:30-35]():

```typescript
downloaderCore.on('task-updated', (task: DownloadTask) => {
  if (!terminalStatuses.has(task.status)) {
    return
  }
  historyStore.save(task)
})
```

### Schema Definition

The `downloadHistoryTable` schema includes columns for task ID, URL, title, status, timestamps, file paths, and playlist metadata. Only tasks with terminal statuses (`completed`, `error`, `cancelled`) are persisted.

**See [3.6](#) for complete database and history documentation.**

Sources: [packages/db](), [apps/api/src/lib/history-store.ts](), [apps/desktop/src/main/lib/history-manager.ts](), [apps/api/src/lib/downloader.ts:28-35]()

---

## Settings and Configuration

VidBee supports multiple configuration mechanisms depending on the platform. Both desktop and API use environment variables for deployment-time configuration, while user-modifiable settings differ between platforms.

**Configuration Systems Comparison**

| Platform | Settings Storage | Configuration Method | File Location |
|---|---|---|---|
| Desktop | `electron-store` | Persistent JSON file in user data directory | Platform-specific (AppData, ~/Library, etc.) |
| API | File system | `WebSettingsStore` with JSON files | `VIDBEE_DATA_DIR` or download directory |
| Both | Environment variables | `VIDBEE_DOWNLOAD_DIR`, `VIDBEE_MAX_CONCURRENT`, etc. | Process environment |

### Desktop Settings

The desktop application uses `electron-store` to persist user preferences in [apps/desktop/src/main/settings.ts](). Settings are exposed to the renderer via IPC handlers and include:

- Download directory path
- Theme (light/dark/system)
- Language preference
- Proxy configuration
- Concurrent download limit
- Cookie file path
- Custom yt-dlp arguments

### API Settings (WebSettingsStore)

The API server implements `WebSettingsStore` in [apps/api/src/lib/web-settings-store.ts]() for managing uploaded configuration files such as cookies and custom yt-dlp config files. These settings are persisted to the file system.

### Environment Variables

Both platforms support environment variable configuration:

| Variable | Purpose | Default |
|---|---|---|
| `VIDBEE_DOWNLOAD_DIR` / `DOWNLOAD_DIR` | Download destination directory | `~/Downloads/VidBee` (desktop) or current directory (API) |
| `VIDBEE_MAX_CONCURRENT` | Maximum concurrent downloads | `3` |
| `YTDLP_PATH` | Custom yt-dlp binary path | Bundled binary or PATH |
| `FFMPEG_PATH` | Custom ffmpeg directory | Bundled binaries or PATH |
| `VIDBEE_API_PORT` | API server port | `3100` |
| `VIDBEE_API_HOST` | API server bind address | `0.0.0.0` |
| `VIDBEE_HISTORY_STORE_PATH` | SQLite database location (API) | `<DOWNLOAD_DIR>/.vidbee/vidbee.db` |

**See [3.7](#) for complete settings and configuration documentation.**

Sources: [apps/api/src/lib/downloader.ts:6-19](), [packages/downloader-core/src/downloader-core.ts:503-509](), [README.md:125-131]()

---

## Cross-Platform Request Flow

The following diagram illustrates how a download request flows through the system in both desktop and web platforms, highlighting the shared core and platform-specific implementations.

**Diagram: Download Request Lifecycle Comparison**

```mermaid
sequenceDiagram
  participant DESKTOP_UI as "Desktop UI<br/>(Electron Renderer)"
  participant IPC as "IPC Bridge<br/>(contextBridge)"
  participant DESKTOP_MAIN as "Desktop Main<br/>(Electron Main Process)"
  
  participant WEB_UI as "Web UI<br/>(React + TanStack)"
  participant RPC_CLIENT as "oRPC Client"
  participant API_SERVER as "API Server<br/>(Fastify)"
  
  participant DLCORE as "DownloaderCore<br/>(shared)"
  participant YTDLP as "yt-dlp<br/>(child process)"

  rect rgb(240, 240, 240)
    Note over DESKTOP_UI,DESKTOP_MAIN: Desktop Platform
    DESKTOP_UI->>IPC: "api.createDownload(input)"
    IPC->>DESKTOP_MAIN: "ipcRenderer.invoke('downloads:create')"
    DESKTOP_MAIN->>DLCORE: "downloaderCore.createDownload(input)"
  end

  rect rgb(245, 245, 245)
    Note over WEB_UI,API_SERVER: Web Platform
    WEB_UI->>RPC_CLIENT: "client.createDownload(input)"
    RPC_CLIENT->>API_SERVER: "POST /rpc/createDownload"
    API_SERVER->>DLCORE: "downloaderCore.createDownload(input)"
  end

  Note over DLCORE: Shared download engine logic
  DLCORE->>YTDLP: "spawn yt-dlp with args"
  YTDLP-->>DLCORE: "progress events"
  DLCORE-->>DESKTOP_MAIN: "emit('task-updated')"
  DLCORE-->>API_SERVER: "emit('task-updated')"
  DESKTOP_MAIN-->>DESKTOP_UI: "IPC event → re-render"
  API_SERVER-->>WEB_UI: "SSE event → re-render"
```

Sources: [packages/downloader-core/src/downloader-core.ts:754-796](), [apps/api/src/lib/rpc-router.ts](), [apps/api/src/server.ts:142-147]()

---

## Technology Summary

| Technology | Role in the desktop app |
|---|---|
| Electron 38 | Host runtime, window management, process isolation |
| electron-vite | Build pipeline for main, preload, and renderer |
| electron-builder | Packaging into `.exe`, `.dmg`, `.AppImage` |
| React 19 + React Router | Renderer UI and client-side routing |
| Jotai | Global state atoms in the renderer |
| Tailwind CSS 4 + shadcn/ui | Styling and component primitives |
| electron-store | Persistent settings in the main process |
| electron-log | Structured logging in the main process |
| electron-updater | Auto-update support |
| i18next | Localization (`en`, `zh-CN`) |
| `DownloaderCore` | Shared yt-dlp/ffmpeg orchestration logic |

Sources: [CONTRIBUTING.md:10-13]()

---

