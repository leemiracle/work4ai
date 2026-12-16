<!-- source: DeepWiki mcp.deepwiki.com · repo openchamber/openchamber · page 5 Backend Services · fetched 2026-11-19 -->

# Backend Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/ui/src/components/layout/ContextPanel.tsx](packages/ui/src/components/layout/ContextPanel.tsx)
- [packages/ui/src/components/sections/openchamber/OpenChamberPage.tsx](packages/ui/src/components/sections/openchamber/OpenChamberPage.tsx)
- [packages/ui/src/components/sections/openchamber/OpenChamberVisualSettings.tsx](packages/ui/src/components/sections/openchamber/OpenChamberVisualSettings.tsx)
- [packages/ui/src/lib/api/types.ts](packages/ui/src/lib/api/types.ts)
- [packages/ui/src/lib/desktop.ts](packages/ui/src/lib/desktop.ts)
- [packages/ui/src/lib/guests/surfaces.ts](packages/ui/src/lib/guests/surfaces.ts)
- [packages/ui/src/lib/persistence.test.ts](packages/ui/src/lib/persistence.test.ts)
- [packages/ui/src/lib/persistence.ts](packages/ui/src/lib/persistence.ts)
- [packages/ui/src/lib/settings/registry.ts](packages/ui/src/lib/settings/registry.ts)
- [packages/ui/src/lib/surfaces/DOCUMENTATION.md](packages/ui/src/lib/surfaces/DOCUMENTATION.md)
- [packages/ui/src/lib/surfaces/registry.test.ts](packages/ui/src/lib/surfaces/registry.test.ts)
- [packages/ui/src/lib/surfaces/registry.ts](packages/ui/src/lib/surfaces/registry.ts)
- [packages/ui/src/stores/useUIStore.contextPanel.test.ts](packages/ui/src/stores/useUIStore.contextPanel.test.ts)
- [packages/ui/src/stores/useUIStore.ts](packages/ui/src/stores/useUIStore.ts)
- [packages/vscode/README.md](packages/vscode/README.md)
- [packages/vscode/extension.jpg](packages/vscode/extension.jpg)
- [packages/vscode/src/opencode.ts](packages/vscode/src/opencode.ts)
- [packages/vscode/src/settings-registry.json](packages/vscode/src/settings-registry.json)
- [packages/web/README.md](packages/web/README.md)
- [packages/web/server/index.js](packages/web/server/index.js)
- [packages/web/server/lib/opencode/DOCUMENTATION.md](packages/web/server/lib/opencode/DOCUMENTATION.md)
- [packages/web/server/lib/opencode/auth-state-runtime.js](packages/web/server/lib/opencode/auth-state-runtime.js)
- [packages/web/server/lib/opencode/compatibility.js](packages/web/server/lib/opencode/compatibility.js)
- [packages/web/server/lib/opencode/compatibility.test.js](packages/web/server/lib/opencode/compatibility.test.js)
- [packages/web/server/lib/opencode/env-runtime.js](packages/web/server/lib/opencode/env-runtime.js)
- [packages/web/server/lib/opencode/env-runtime.test.js](packages/web/server/lib/opencode/env-runtime.test.js)
- [packages/web/server/lib/opencode/hmr-state-runtime.js](packages/web/server/lib/opencode/hmr-state-runtime.js)
- [packages/web/server/lib/opencode/hmr-state-runtime.test.js](packages/web/server/lib/opencode/hmr-state-runtime.test.js)
- [packages/web/server/lib/opencode/lifecycle.js](packages/web/server/lib/opencode/lifecycle.js)
- [packages/web/server/lib/opencode/lifecycle.test.js](packages/web/server/lib/opencode/lifecycle.test.js)
- [packages/web/server/lib/opencode/server-utils-runtime.js](packages/web/server/lib/opencode/server-utils-runtime.js)
- [packages/web/server/lib/opencode/server-utils-runtime.test.js](packages/web/server/lib/opencode/server-utils-runtime.test.js)
- [packages/web/server/lib/opencode/settings-helpers.js](packages/web/server/lib/opencode/settings-helpers.js)
- [packages/web/server/lib/opencode/settings-helpers.test.js](packages/web/server/lib/opencode/settings-helpers.test.js)
- [packages/web/server/lib/opencode/settings-registry.json](packages/web/server/lib/opencode/settings-registry.json)
- [packages/web/server/lib/opencode/v2-install.test.js](packages/web/server/lib/opencode/v2-install.test.js)

</details>



This page provides an overview of OpenChamber's server-side infrastructure components, which power the AI-assisted coding experience across multiple platforms. These backend services encompass the Express web server that exposes APIs and manages real-time communication; OpenCode process lifecycle management responsible for orchestrating the external AI backend process; the VS Code bridge layer that relays messages between the extension’s webview UI and native platform APIs; the quota provider system that tracks and enforces usage quotas for AI service providers; isolated spaces to support environment isolation; and specialized runtime modules implementing advanced features such as session assistance and agent control.

For comprehensive and in-depth technical documentation, please consult the dedicated child pages listed below:

- [Web Server API Reference](#5.1) — Detailed HTTP endpoint reference covering configuration, filesystem, Git, GitHub, terminal, notifications, tunnels, authentication, skills, session-folder management, and update routes. Also covers OpenCode proxying, lifecycle management, preview proxy, message queue runtime, and reverse-proxy design.
- [CLI and Updates](#5.2) — Documentation of the `openchamber` CLI commands (`serve`, `stop`, `restart`, `status`, `update`), daemon mode, instance tracking, package manager detection, update checks, and update dialog polling.
- [Quota Providers](#5.3) — Explains the quota provider abstraction including provider IDs, usage results, usage windows, authentication file parsing, provider fetch implementations, integration with VSCode, and pacing, tone, and time formatting utilities.
- [Session Assist and Small Model](#5.4) — Covers session assist runtime features such as idle timers, recap and suggestion generation, message freshness gating, along with the small model subsystem handling model resolution and input clamping, plus UI components and the session goals state machine.
- [Agent Control Tool and CLI](#5.5) — Describes the OpenChamber Control Service including typed action allowlists for sessions and worktrees, service validation and execution, authenticated CLI HTTP adapter routes, agent-tool adapter exposing filtered CLI actions, CLI subcommands, ephemeral loopback credentials, and session knowledge runtime.
- [Isolated Spaces](#5.6) — Details the isolated spaces subsystem including design, layouts, hardening, Docker and fake-Docker backends, release lifecycle, and related UI settings components.
- [Model Routing and Classification](#5.7) — Details the server-side routing subsystem (`packages/web/server/lib/routing`), routing page settings UI, routingApi client, and classification provider pages used for per-request model selection.

---

## Architecture Overview

OpenChamber's backend services are architected as modular runtimes integrating the external OpenCode AI backend process with UI clients across web, desktop, and VS Code platforms. The backend is primarily composed of a Node.js Express server (`packages/web/server/index.js`) that manages various runtimes for AI workflows, request handling, lifecycle orchestration, and real-time streaming.

In the VS Code extension environment, a dedicated bridge layer implemented in `packages/vscode/src/bridge.ts` handles message routing and delegates to domain-specific runtimes, enabling seamless native functionality from the webview UI.

The diagram below contextualizes these components, correlating natural language system names with code entities:

```mermaid
flowchart TD
  UI["packages/ui (React)"]

  subgraph "Web / Desktop Backend"
    WebServer["packages/web/server/index.js\n(Express app)"]
    OpenCodeProcess["OpenCode Process\n(packages/web/server/lib/opencode/lifecycle.js)"]
    CloudflareTunnel["packages/web/server/lib/tunnels/providers/cloudflare.js\n(Tunnel Provider)"]
    QuotaSystem["packages/web/server/lib/opencode/auth-state-runtime.js\n(Quota Provider System)"]
    SmallModel["packages/web/server/lib/small-model\n(Subsystem)"]
    ControlService["packages/web/server/lib/openchamber-control/service.js\n(Agent Control Service)"]
    IsolatedSpaces["packages/web/server/lib/spaces\n(Isolated Spaces Subsystem)"]
    
    WebServer --> OpenCodeProcess
    WebServer --> CloudflareTunnel
    WebServer --> QuotaSystem
    WebServer --> SmallModel
    WebServer --> ControlService
    WebServer --> IsolatedSpaces
  end

  subgraph "VS Code Extension"
    Bridge["packages/vscode/src/bridge.ts\n(Bridge Layer)"]
    OpenCodeManager["packages/vscode/src/opencode.ts\n(OpenCodeManager)"]
    VSCodeFS["packages/vscode/src/bridge-fs-runtime.ts\n(FS Bridge Runtime)"]

    Bridge --> OpenCodeManager
    Bridge --> VSCodeFS
  end

  UI --> WebServer
  UI --> Bridge
```

Sources:  
[packages/web/server/index.js:1-116](),  
[packages/vscode/src/bridge.ts:1-169](),  
[packages/ui/src/lib/api/types.ts:4-14]()

---

## Express Web Server

The Express server located at `packages/web/server/index.js` is the core backend runtime for web and desktop deployments. It provides:

- HTTP and WebSocket API endpoints supporting configuration, filesystem, Git, GitHub, terminal operations, notifications, tunnel management, authentication, skill orchestration, session-folder manipulation, and update routes.
- Lifecycle management for the OpenCode AI backend process, including spawning, monitoring, restart, and readiness detection.
- Integration with tunnel providers like Cloudflare and Ngrok for secure remote connectivity.
- Implementations of session assist features, session goal tracking, agent control API, terminal and dictation runtimes, message queueing, notification emitters, and other advanced services.
- Modular runtime pattern enabling individual features to operate as isolated components within the server.

### Server Core and Constants

The server defines key constants ensuring standardized operation, such as default listen port and health check intervals:

| Constant                | Value     | Description                                   |
|------------------------|-----------|-----------------------------------------------|
| `DEFAULT_PORT`          | `3000`    | Default HTTP server listening port            |
| `HEALTH_CHECK_INTERVAL` | `15000ms` | Interval for backend health check probes      |
| `SHUTDOWN_TIMEOUT`      | `10000ms` | Timeout duration for graceful server shutdown |

Sources:  
[packages/web/server/index.js:120-126]()

### Modular Runtime Architecture

OpenChamber backend implementations embrace a modular runtime architecture. Each feature set is encapsulated in a runtime module with a naming convention `createXYZRuntime()`. These modules register middleware, routes, event handlers, and manage internal state. This keeps the backend scalable and maintainable by isolating feature concerns.

```mermaid
flowchart LR
  Entry["packages/web/server/index.js\n(Express app)"]

  subgraph "OpenCode Lifecycle"
    Lifecycle["packages/web/server/lib/opencode/lifecycle.js\ncreateOpenCodeLifecycleRuntime()"]
    Startup["packages/web/server/lib/opencode/server-startup-runtime.js\ncreateServerStartupRuntime()"]
    Shutdown["packages/web/server/lib/opencode/shutdown-runtime.js\ncreateGracefulShutdownRuntime()"]
  end

  subgraph "Session Intelligence"
    SessionAssist["packages/web/server/lib/session-assist/runtime.js\ncreateSessionAssistRuntime()"]
    SessionGoal["packages/web/server/lib/session-goal/runtime.js\ncreateSessionGoalRuntime()"]
    SessionKnowledge["packages/web/server/lib/session-knowledge/runtime.js\ncreateSessionKnowledgeRuntime()"]
  end

  subgraph "Tunnel Management"
    TunnelRegistry["packages/web/server/lib/tunnels/registry.js\ncreateTunnelProviderRegistry()"]
    TunnelWiring["packages/web/server/lib/opencode/tunnel-wiring-runtime.js\ncreateTunnelWiringRuntime()"]
    CloudflareProvider["packages/web/server/lib/tunnels/providers/cloudflare.js\ncreateCloudflareTunnelProvider()"]
  end

  subgraph "Control and Agent Tool"
    ControlService["packages/web/server/lib/openchamber-control/service.js\ncreateOpenChamberControlService()"]
    AgentTool["packages/web/server/lib/agent-tool/runtime.js\ncreateAgentToolRuntime()"]
  end

  subgraph "Other Backend Runtimes"
    NotificationEmitter["packages/web/server/lib/notifications/emitter-runtime.js\ncreateNotificationEmitterRuntime()"]
    TerminalRuntime["packages/web/server/lib/terminal/runtime.js\ncreateTerminalRuntime()"]
    DictationRuntime["packages/web/server/lib/dictation/runtime.js\ncreateDictationRuntime()"]
    MessageQueue["packages/web/server/lib/message-queue/runtime.js\ncreateMessageQueueRuntime()"]
    SettingsRuntime["packages/web/server/lib/opencode/settings-runtime.js\ncreateSettingsRuntime()"]
  end

  Entry --> Lifecycle
  Entry --> Startup
  Entry --> Shutdown
  Entry --> SessionAssist
  Entry --> SessionGoal
  Entry --> SessionKnowledge
  Entry --> TunnelRegistry
  Entry --> TunnelWiring
  Entry --> ControlService
  Entry --> AgentTool
  Entry --> NotificationEmitter
  Entry --> TerminalRuntime
  Entry --> DictationRuntime
  Entry --> MessageQueue
  Entry --> SettingsRuntime
```

Sources:  
[packages/web/server/index.js:1-117,40-78](),  
[packages/web/server/lib/opencode/DOCUMENTATION.md:1-54]()

### Key Functional Areas

- **OpenCode Process Lifecycle Management**  
  The lifecycle runtime (`createOpenCodeLifecycleRuntime`) handles spawning the `opencode` binary process, manages health checks, handles graceful restarts, and performs directory warm-up post-startup to optimize performance on the first request [packages/web/server/lib/opencode/lifecycle.js:1-171](). For details, see [CLI and Updates](#5.2).

- **Session Assist and Goals**  
  Runtime modules support smart session features: the Session Assist runtime manages idle timers, message recap and suggestion generation; the Session Goal runtime handles AI-driven goal progress tracking, including a finite state machine for goal states [packages/web/server/index.js:89-90](). For details, see [Session Assist and Small Model](#5.4).

- **Settings and Configuration Management**  
  A dedicated settings runtime normalizes configuration and exposes REST endpoints for `PUT /api/config/settings`, managing user preferences and project-level overrides [packages/web/server/lib/opencode/DOCUMENTATION.md:26-30](). For details, see [Web Server API Reference](#5.1).

- **Terminal and Dictation Services**  
  The terminal runtime runs PTY-backed shell sessions accessible via API, supporting interactive and command modes. The dictation runtime offers speech-to-text streaming integration for voice input [packages/web/server/index.js:45-46](). For details, see [Web Server API Reference](#5.1).

- **Agent Control Service and CLI Adapter**  
  The control service runtime manages authentication and execution for session, worktree, and scheduled task actions via an allowlist model [packages/web/server/index.js:96-98](). For details, see [Agent Control Tool and CLI](#5.5).

- **Tunnels and Reverse Proxy Management**  
  A tunnel provider registry runtime manages available tunnel solutions; wiring runtimes integrate providers such as Cloudflare and Ngrok, facilitating secure external TCP/HTTP access to local services [packages/web/server/index.js:17-20](). For details, see [Web Server API Reference](#5.1).

Developers seeking detailed API routes, configurations, and endpoint descriptions should refer to the [Web Server API Reference](#5.1) and [CLI and Updates](#5.2) child pages.

Sources:  
[packages/web/server/index.js:40-90](),  
[packages/web/server/lib/opencode/lifecycle.js:1-171](),  
[packages/web/server/lib/opencode/DOCUMENTATION.md:1-30]()

---

## VS Code Bridge Layer

The VS Code extension uses a specialized backend bridge runtime implemented in `packages/vscode/src/bridge.ts` to route messages from the VS Code Webview UI to native VS Code APIs or long-running background services.

The bridge receives `BridgeRequest` messages via a generic handler, then delegates them across domain-specific runtimes:

- Filesystem operations (`bridge-fs-runtime.ts`)
- Git commands, including special Git handling (`bridge-git-runtime.ts` and `bridge-git-special-runtime.ts`)
- Configuration (`bridge-config-runtime.ts`)
- System-level APIs (`bridge-system-runtime.ts`)
- Proxy services (`bridge-proxy-runtime.ts`)
- Permission auto-accept and related policies

### Bridge Communication Flow

```mermaid
flowchart LR
  UI["VS Code Webview (Frontend)"]
  Bridge["packages/vscode/src/bridge.ts\n(handleBridgeMessage)"]
  GitStandard["packages/vscode/src/bridge-git-runtime.ts"]
  GitSpecial["packages/vscode/src/bridge-git-special-runtime.ts"]
  FS["packages/vscode/src/bridge-fs-runtime.ts"]
  Config["packages/vscode/src/bridge-config-runtime.ts"]
  System["packages/vscode/src/bridge-system-runtime.ts"]
  Proxy["packages/vscode/src/bridge-proxy-runtime.ts"]
  PermissionAutoAccept["packages/vscode/src/bridge-permission-auto-accept-runtime.ts"]

  UI -->|"BridgeRequest"| Bridge
  Bridge --> GitStandard
  Bridge --> GitSpecial
  Bridge --> FS
  Bridge --> Config
  Bridge --> System
  Bridge --> Proxy
  Bridge --> PermissionAutoAccept
```

Additionally, the bridge layer integrates with an instance of `OpenCodeManager` (from `packages/vscode/src/opencode.ts`) to handle lifecycle management of the OpenCode binary specific to the VS Code environment, including spawn, restart, and version checks [packages/vscode/src/opencode.ts:71-88]().

Sources:  
[packages/vscode/src/bridge.ts:1-169](),  
[packages/vscode/src/opencode.ts:71-88]()

---

## Quota Providers and Usage Management

OpenChamber implements a quota provider system tracking usage limits across different AI service providers to enforce access policies and alert users.

Highlights include:

- **Core Types and Models**: `QuotaProviderId`, `ProviderResult`, and `UsageWindow` types model provider identification and usage periods.
- **Authentication**: Credentials and authorization are loaded from structured files such as `auth.json`, supporting dynamic updates and per-provider auth details.
- **Fetch Functions**: Dedicated fetching functions implement quota requests for providers like Hyper, DeepSeek, OpenCode-Go, and others.
- **VS Code Mirroring**: The VS Code extension maintains a mirror of quota provider states for responsive UI presentation and synchronization.
- **Utility Libraries**: Helper utilities format pacing, tone, and time displays, enhancing the readability of quota usage in settings and session UIs.

For implementation details including models and fetch logic, see [Quota Providers](#5.3).

Sources:  
[packages/web/server/index.js:52-54,59-61](),  
[packages/ui/src/lib/desktop.ts:41-44]()

---

## Specialized Runtime Modules

Beyond core services, several specialized runtime modules enhance OpenChamber’s feature set with AI-centric and integration capabilities:

- **Small Model Subsystem**  
  Located under `packages/web/server/lib/small-model`, this subsystem manages AI model resolution chains, provider-specific authentication formats, input clamping, and exposes `/api/small-model` REST routes [packages/web/server/index.js:85](). For details, see [Session Assist and Small Model](#5.4).

- **Real-time Event Streaming**  
  Modules such as `createGlobalMessageStreamHub()` and `createMessageStreamWsRuntime()` coordinate server-sent events (SSE) and WebSocket streams. They debounce, coalesce, and proxy event streams upstream and into connected VS Code webviews, enabling a live synchronization pipeline [packages/web/server/index.js:47-55](). For details, see [Web Server API Reference](#5.1).

- **Startup Pipeline**  
  The `createStartupPipelineRuntime()` controls the ordered initialization of backend runtimes ensuring deterministic startup and dependencies among runtime modules during the server boot sequence [packages/web/server/index.js:101](). For details, see [Web Server API Reference](#5.1).

- **Isolated Spaces Subsystem**  
  The isolated spaces feature (implemented inside `packages/web/server/lib/spaces`) provides environment sandboxing for terminal sessions, filesystem isolation, and runtime hardening. It supports backends such as Docker and fake Docker for testing and secure multi-tenant use [packages/web/server/index.js:4-10](). For details, see [Isolated Spaces](#5.6).

- **Model Routing and Classification**  
  The routing subsystem (`packages/web/server/lib/routing`) handles classifier testing and dynamic model routing per request [packages/web/server/index.js:112-113](). For details, see [Model Routing and Classification](#5.7).

These runtimes form the glue that connects AI-powered features, native system integration, and user-facing capabilities of OpenChamber’s backend.

Sources:  
[packages/web/server/index.js:44-116](),  
[packages/web/server/lib/opencode/DOCUMENTATION.md:33-54]()

---

