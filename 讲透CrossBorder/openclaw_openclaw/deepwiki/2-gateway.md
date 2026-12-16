<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · page 2 Gateway · fetched 2026-11-17 -->

# Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/test-lines-allocations/session-members-profile-admission.txt](config/test-lines-allocations/session-members-profile-admission.txt)
- [config/test-lines-allocations/session-row-prepared-state.txt](config/test-lines-allocations/session-row-prepared-state.txt)
- [config/test-lines-allocations/session-search-sigma-matching.txt](config/test-lines-allocations/session-search-sigma-matching.txt)
- [config/test-lines-allocations/sidebar-all-row-facts.txt](config/test-lines-allocations/sidebar-all-row-facts.txt)
- [config/test-lines-allocations/talk-shutdown-grace.txt](config/test-lines-allocations/talk-shutdown-grace.txt)
- [docs/nodes/talk/session-ownership.md](docs/nodes/talk/session-ownership.md)
- [scripts/perf/agent-event-frame-census-preload.mjs](scripts/perf/agent-event-frame-census-preload.mjs)
- [scripts/perf/async-work-scope-measure.ts](scripts/perf/async-work-scope-measure.ts)
- [scripts/perf/plugin-scope-attribution-preload.mjs](scripts/perf/plugin-scope-attribution-preload.mjs)
- [scripts/perf/session-array-encoding.ts](scripts/perf/session-array-encoding.ts)
- [scripts/perf/session-involvement-measure.ts](scripts/perf/session-involvement-measure.ts)
- [scripts/perf/session-list-partition-measure.ts](scripts/perf/session-list-partition-measure.ts)
- [scripts/perf/session-list-search-measure.ts](scripts/perf/session-list-search-measure.ts)
- [scripts/perf/session-prepared-list-measure.ts](scripts/perf/session-prepared-list-measure.ts)
- [scripts/perf/session-row-churn-pair.py](scripts/perf/session-row-churn-pair.py)
- [scripts/perf/session-row-churn-probe.ts](scripts/perf/session-row-churn-probe.ts)
- [scripts/perf/session-row-churn-summary.py](scripts/perf/session-row-churn-summary.py)
- [scripts/perf/session-row-index-measure.ts](scripts/perf/session-row-index-measure.ts)
- [scripts/perf/session-row-lineage-measure.ts](scripts/perf/session-row-lineage-measure.ts)
- [scripts/perf/session-row-prepared-state-measure.ts](scripts/perf/session-row-prepared-state-measure.ts)
- [scripts/perf/session-row-retention-measure.ts](scripts/perf/session-row-retention-measure.ts)
- [scripts/perf/session-selection-facts-measure.ts](scripts/perf/session-selection-facts-measure.ts)
- [scripts/perf/sidebar-fact-sharing-measure.ts](scripts/perf/sidebar-fact-sharing-measure.ts)
- [scripts/perf/sidebar-presentation-measure.ts](scripts/perf/sidebar-presentation-measure.ts)
- [scripts/perf/stream-dispatch-scope-measure.ts](scripts/perf/stream-dispatch-scope-measure.ts)
- [scripts/perf/talk-shutdown-measure.ts](scripts/perf/talk-shutdown-measure.ts)
- [src/agents/embedded-agent-runner/run/attempt-session-prepare-input.ts](src/agents/embedded-agent-runner/run/attempt-session-prepare-input.ts)
- [src/agents/embedded-agent-runner/run/attempt-session-projection-recovery.ts](src/agents/embedded-agent-runner/run/attempt-session-projection-recovery.ts)
- [src/agents/embedded-agent-runner/run/attempt-session-recovery.test.ts](src/agents/embedded-agent-runner/run/attempt-session-recovery.test.ts)
- [src/agents/embedded-agent-runner/run/attempt-session-replay.test-support.ts](src/agents/embedded-agent-runner/run/attempt-session-replay.test-support.ts)
- [src/agents/embedded-agent-runner/run/execution-capacity.test.ts](src/agents/embedded-agent-runner/run/execution-capacity.test.ts)
- [src/agents/embedded-agent-runner/run/execution-capacity.ts](src/agents/embedded-agent-runner/run/execution-capacity.ts)
- [src/agents/subagents/registry/subagent-session-metrics.ts](src/agents/subagents/registry/subagent-session-metrics.ts)
- [src/agents/tool-search-scheduling.test.ts](src/agents/tool-search-scheduling.test.ts)
- [src/agents/tool-search-scheduling.ts](src/agents/tool-search-scheduling.ts)
- [src/config/sessions/session-suggestion-store.test.ts](src/config/sessions/session-suggestion-store.test.ts)
- [src/config/write-lock.ts](src/config/write-lock.ts)
- [src/gateway/control-ui-session-path-resolve.test.ts](src/gateway/control-ui-session-path-resolve.test.ts)
- [src/gateway/gateway.sessions-list-provider-reload.e2e.test.ts](src/gateway/gateway.sessions-list-provider-reload.e2e.test.ts)
- [src/gateway/server-close.talk.test.ts](src/gateway/server-close.talk.test.ts)
- [src/gateway/server-lifecycle.ts](src/gateway/server-lifecycle.ts)
- [src/gateway/server-maintenance-lifecycle.ts](src/gateway/server-maintenance-lifecycle.ts)
- [src/gateway/server-methods/models-session.test.ts](src/gateway/server-methods/models-session.test.ts)
- [src/gateway/server-methods/models.ts](src/gateway/server-methods/models.ts)
- [src/gateway/server-methods/session-placement-read-projection.ts](src/gateway/server-methods/session-placement-read-projection.ts)
- [src/gateway/server-methods/sessions-search-projected.ts](src/gateway/server-methods/sessions-search-projected.ts)
- [src/gateway/server-methods/sessions-sharing-identities.ts](src/gateway/server-methods/sessions-sharing-identities.ts)
- [src/gateway/server-methods/sessions-sharing.identities.test.ts](src/gateway/server-methods/sessions-sharing.identities.test.ts)
- [src/gateway/server-methods/sessions-sharing.ts](src/gateway/server-methods/sessions-sharing.ts)
- [src/gateway/server-shutdown.ts](src/gateway/server-shutdown.ts)
- [src/gateway/server-startup-transcripts.ts](src/gateway/server-startup-transcripts.ts)
- [src/gateway/session-list-filters.ts](src/gateway/session-list-filters.ts)
- [src/gateway/session-list-plugin-reload.test.ts](src/gateway/session-list-plugin-reload.test.ts)
- [src/gateway/session-list-search.test.ts](src/gateway/session-list-search.test.ts)
- [src/gateway/session-list-serialization.test.ts](src/gateway/session-list-serialization.test.ts)
- [src/gateway/session-list-target.ts](src/gateway/session-list-target.ts)
- [src/gateway/session-list-view-cache.test.ts](src/gateway/session-list-view-cache.test.ts)
- [src/gateway/session-list-view-cache.ts](src/gateway/session-list-view-cache.ts)
- [src/gateway/session-model-revision.ts](src/gateway/session-model-revision.ts)
- [src/gateway/session-row-model-facts.ts](src/gateway/session-row-model-facts.ts)
- [src/gateway/session-row-placement-projection.lifecycle.test.ts](src/gateway/session-row-placement-projection.lifecycle.test.ts)
- [src/gateway/session-row-placement-projection.ts](src/gateway/session-row-placement-projection.ts)
- [src/gateway/session-row-prepared-read.test.ts](src/gateway/session-row-prepared-read.test.ts)
- [src/gateway/session-row-prepared-read.ts](src/gateway/session-row-prepared-read.ts)
- [src/gateway/session-row-presentation.test.ts](src/gateway/session-row-presentation.test.ts)
- [src/gateway/session-row-presentation.ts](src/gateway/session-row-presentation.ts)
- [src/gateway/session-row-projection-ancestors.ts](src/gateway/session-row-projection-ancestors.ts)
- [src/gateway/session-row-projection-archive.ts](src/gateway/session-row-projection-archive.ts)
- [src/gateway/session-row-projection-catalog.test.ts](src/gateway/session-row-projection-catalog.test.ts)
- [src/gateway/session-row-projection-catalog.ts](src/gateway/session-row-projection-catalog.ts)
- [src/gateway/session-row-projection-context.ts](src/gateway/session-row-projection-context.ts)
- [src/gateway/session-row-projection-identities.ts](src/gateway/session-row-projection-identities.ts)
- [src/gateway/session-row-projection-materialize.ts](src/gateway/session-row-projection-materialize.ts)
- [src/gateway/session-row-projection-record.test.ts](src/gateway/session-row-projection-record.test.ts)
- [src/gateway/session-row-projection-record.ts](src/gateway/session-row-projection-record.ts)
- [src/gateway/session-row-projection-refresh.ts](src/gateway/session-row-projection-refresh.ts)
- [src/gateway/session-row-projection-revisions.ts](src/gateway/session-row-projection-revisions.ts)
- [src/gateway/session-row-projection.archived.test.ts](src/gateway/session-row-projection.archived.test.ts)
- [src/gateway/session-row-projection.category.test.ts](src/gateway/session-row-projection.category.test.ts)
- [src/gateway/session-row-projection.list-page.test.ts](src/gateway/session-row-projection.list-page.test.ts)
- [src/gateway/session-row-projection.runtime-ownership.test.ts](src/gateway/session-row-projection.runtime-ownership.test.ts)
- [src/gateway/session-row-projection.test-support.ts](src/gateway/session-row-projection.test-support.ts)
- [src/gateway/session-row-projection.test.ts](src/gateway/session-row-projection.test.ts)
- [src/gateway/session-row-projection.ts](src/gateway/session-row-projection.ts)
- [src/gateway/session-row-scope.ts](src/gateway/session-row-scope.ts)
- [src/gateway/session-row-selection-facts.ts](src/gateway/session-row-selection-facts.ts)
- [src/gateway/session-row-selection.retained.test.ts](src/gateway/session-row-selection.retained.test.ts)
- [src/gateway/session-row-selection.test.ts](src/gateway/session-row-selection.test.ts)
- [src/gateway/session-row-selection.ts](src/gateway/session-row-selection.ts)
- [src/gateway/session-row-serialization.ts](src/gateway/session-row-serialization.ts)
- [src/gateway/session-subagent-resume.test.ts](src/gateway/session-subagent-resume.test.ts)
- [src/gateway/session-utils-display.ts](src/gateway/session-utils-display.ts)
- [src/gateway/session-utils-list.ts](src/gateway/session-utils-list.ts)
- [src/gateway/session-utils-projection.ts](src/gateway/session-utils-projection.ts)
- [src/gateway/session-utils-row.ts](src/gateway/session-utils-row.ts)
- [src/gateway/session-utils.filters.test.ts](src/gateway/session-utils.filters.test.ts)
- [src/gateway/session-utils.search.test.ts](src/gateway/session-utils.search.test.ts)
- [src/gateway/session-utils.types.ts](src/gateway/session-utils.types.ts)
- [src/gateway/talk/relay-session-lifecycle.ts](src/gateway/talk/relay-session-lifecycle.ts)
- [src/gateway/talk/session-registry.test.ts](src/gateway/talk/session-registry.test.ts)
- [src/gateway/talk/session-registry.ts](src/gateway/talk/session-registry.ts)
- [src/gateway/worker-environments/computer-service.ts](src/gateway/worker-environments/computer-service.ts)
- [src/infra/diagnostic-tool-execution-liveness.test.ts](src/infra/diagnostic-tool-execution-liveness.test.ts)
- [src/infra/diagnostic-tool-execution-liveness.ts](src/infra/diagnostic-tool-execution-liveness.ts)
- [src/infra/gateway-work-metrics.ts](src/infra/gateway-work-metrics.ts)
- [src/llm/model-transport-context.ts](src/llm/model-transport-context.ts)
- [src/mcp/tools-stdio-server.ts](src/mcp/tools-stdio-server.ts)
- [src/plugins/tool-inspection-state.ts](src/plugins/tool-inspection-state.ts)
- [src/shared/async-work-resources.ts](src/shared/async-work-resources.ts)
- [src/shared/async-work-scope.test.ts](src/shared/async-work-scope.test.ts)
- [src/shared/async-work-scope.ts](src/shared/async-work-scope.ts)
- [src/shared/session-search-text.ts](src/shared/session-search-text.ts)
- [src/talk/client-voice-mutation-digest-owner.test.ts](src/talk/client-voice-mutation-digest-owner.test.ts)
- [src/talk/client-voice-mutation-digest-owner.ts](src/talk/client-voice-mutation-digest-owner.ts)
- [src/talk/client-voice-session-lifecycle.ts](src/talk/client-voice-session-lifecycle.ts)
- [ui/src/components/command-palette-session-search.test.ts](ui/src/components/command-palette-session-search.test.ts)
- [ui/src/components/command-palette-session-search.ts](ui/src/components/command-palette-session-search.ts)

</details>



The Gateway is the central control plane for OpenClaw, responsible for managing WebSocket connections, dispatching RPC methods, coordinating messaging channels, orchestrating agent runs, and maintaining system state. It runs as a single multiplexed process serving protocol clients (CLI, native apps, Control UI) and channel providers simultaneously [src/gateway/server-channels.ts:1-2]().

As a parent page, this overview provides a high-level architectural summary of the Gateway. For specific subsystem implementations, refer to the child pages below:
- **[WebSocket Protocol & RPC](#2.1)** — Document the Gateway protocol v3, including `ConnectFrame`, `RequestFrame`, `ResponseFrame`, and `EventFrame`. Cover `TypeBox` as the schema source of truth and the steering queue for active-run message delivery [packages/gateway-protocol/src/schema/frames.ts:9-13]().
- **[Authentication & Authorization](#2.2)** — Explain Gateway authentication modes (token/password/none), scope-based authorization (`READ`/`WRITE`/`ADMIN`/`PAIRING`/`APPROVALS`), and rate limiting [src/gateway/server-methods/shared-types.ts:36-36](), [src/gateway/server-runtime-state-prepare.ts:44-53]().
- **[Configuration System](#2.3)** — Overview of `openclaw.json`, `models.json`, `auth-profiles.json`, configuration loading, Zod schema validation, and migrations [src/gateway/server-startup-finish.ts:3-8]().
  - **[Configuration Reference](#2.3.1)** — Comprehensive reference of configuration keys, types, defaults, and effects organized by subsystem.
  - **[Schema Generation & UI Integration](#2.3.2)** — Explain how configuration schemas are built, cached, merged with plugin schemas, and consumed by Control UI dynamic forms.
- **[Session & State Management](#2.4)** — Document session scoping (per-channel-peer/shared/global), session storage in SQLite state databases, state directory organization, and session lifecycle [src/gateway/server-startup-post-attach.ts:27-29]().
  - **[State Databases & Migrations](#2.4.1)** — Document `openclaw-state-db`, `openclaw-agent-db`, synchronous Kysely/`node:sqlite` infrastructure, schema repair, migrations, and database schema reference.
  - **[Backup & Restore](#2.4.2)** — Document the backup CLI, archive creation and verification, SQLite snapshotting, resource inventory, and storage-change handling across upgrades.
- **[Multi-Agent Routing](#2.5)** — Explain agent bindings, how channels route to specific agents, isolated workspaces, and agent-specific auth profiles [src/gateway/server-channels.ts:41-46]().
- **[Service Lifecycle & Diagnostics](#2.6)** — Cover Gateway daemon management (launchd/systemd), health checks, `status` command, and `doctor` command for diagnostics and auto-repair [src/gateway/server-startup-post-attach.ts:38-42](), [src/gateway/server-lifecycle.ts:57-67]().
- **[Control UI & WebChat](#2.7)** — Document the browser-based Control UI served by the Gateway, including the chat interface, settings panels, and session management views [src/gateway/server-startup-finish.ts:125-126]().
  - **[Chat Surface](#2.7.1)** — Deep dive into the Control UI chat pane: composer, transcript projection, message rendering/markdown, tool cards, model picker, split view, and realtime talk input.
  - **[App Shell, Sidebar & Navigation](#2.7.2)** — Document the Solid app shell, bootstrap, lazy custom elements, sidebar session rows/navigation, attention panel, and panel tab strip (browser/terminal panels).
  - **[Settings, Sessions & Feature Pages](#2.7.3)** — Cover config page, model providers page, sessions page, new-session page, cron page, activity/run inspector, and dashboards/boards widgets.
  - **[Control UI Testing, i18n & Performance](#2.7.4)** — Document the Control UI e2e harness, browser tests, localization catalogs and translation memory, and the startup performance budget checks.
- **[HTTP APIs](#2.8)** — Document the Gateway's HTTP surfaces: OpenAI-compatible endpoints, `/tools/invoke`, and the MCP bridge (`openclaw mcp serve`) [src/gateway/server-startup-finish.ts:143-146]().
- **[Client SDK](#2.9)** — Document the `@openclaw/sdk` TypeScript client package for programmatic access to the Gateway via `GatewayClientTransport` [src/gateway/server-methods/shared-types.ts:71-71]().
- **[Terminal UI (TUI)](#2.10)** — Document the terminal-based chat interface (`openclaw tui` / `openclaw chat`), including Gateway-backed mode and session navigation [src/gateway/server-methods/shared-types.ts:54-55]().
- **[Cloud Workers & Worker Environments](#2.11)** — Document worker environments, provisioning lifecycles, Crabbox worker provider, node enrollment, tunnels, and placement dispatch [src/gateway/server-runtime-state-prepare.ts:123-136]().

---

## Gateway Role in the System

The Gateway acts as the single source of truth for:
- **Protocol connections**: WebSocket clients connect to the Gateway for RPC and events using a versioned protocol [src/gateway/server-startup-finish.ts:147-182]().
- **Agent orchestration**: The Gateway invokes agent runs and tracks their lifecycle across restarts, handling recovery for orphaned sessions [src/gateway/server-startup-post-attach.ts:66-72]().
- **Transcript Management**: Manages session history and lifecycle persistence via session state events [src/gateway/server-startup-post-attach.ts:27-29]().
- **Sidecar Coordination**: Orchestrates background tasks like cron, maintenance, and health monitoring [src/gateway/server-startup-finish.ts:193-202]().

### Gateway Architecture & Request Routing

The following diagram bridges natural language architecture spaces to specific codebase classes and modules managing incoming requests:

```mermaid
graph TB
    subgraph "Network & Transport"
        IncomingMessage["IncomingMessage"] --> GatewayHttpTransport["GatewayHttpTransport"]
        GatewayHttpTransport --> Wss["WebSocketServer"]
    end
    
    subgraph "Kernel & Registry"
        Wss --> GatewayKernelRuntime["GatewayKernelRuntime"]
        GatewayKernelRuntime --> GatewayMethodRegistry["GatewayMethodRegistry"]
    end
    
    subgraph "Subsystem Dispatch"
        GatewayMethodRegistry --> ChannelManager["ChannelManager"]
        GatewayMethodRegistry --> GatewayCronServiceContract["GatewayCronServiceContract"]
    end
```
Title: Gateway Architecture & Request Routing

Sources: [src/gateway/server-runtime-state.ts:104-144](), [src/gateway/server-startup-finish.ts:147-182]()

---

## Core Responsibilities

### 1. WebSocket Protocol & RPC Dispatch
The Gateway implements a versioned WebSocket protocol (v3). It projects agent events into chat/session subscriber streams for live UI updates [src/gateway/server-startup-finish.ts:147-150]().

- **Client Transport**: The `GatewayHttpTransport` manages the binding of HTTP and WebSocket listeners [src/gateway/server-runtime-state.ts:104-144]().
- **Method Resolution**: Methods are registered via `createGatewayMethodRegistry` and classified by scope to ensure least-privilege access [src/gateway/server-methods.ts:82-115]().
- **Event Fanout**: The Gateway broadcasts events (e.g., `health`, `presence`) to connected clients based on session interest [src/gateway/server-broadcast.ts:1-43]().

```mermaid
graph LR
    Client["GatewayClient"] -->|"ConnectFrame"| WsHandler["attachGatewayWsMessageHandler"]
    WsHandler --> AuthResolver["resolveConnectAuthState"]
    AuthResolver --> SessionFinalizer["attachAuthenticatedGatewayConnect"]
    SessionFinalizer --> HelloOk["sendGatewayHello"]
```
Title: WebSocket Connection & Authentication Lifecycle

Sources: [src/gateway/server-startup-finish.ts:147-182](), [src/gateway/server/ws-connection/message-handler.ts:1-20](), [src/gateway/server/ws-connection/connect-session.ts:81-133](), [src/gateway/server/ws-connection/connect-hello.ts:52-71]()

### 2. Channel and Account Management
The Gateway manages the lifecycle of messaging channels (Telegram, Discord, etc.) and their specific accounts [src/gateway/server-channels.ts:1-2]().

- **Lifecycle Management**: The `ChannelManager` starts, stops, and restarts plugin channel account runtimes with retry supervision [src/gateway/server-channels.ts:3-12]().
- **Account Snapshots**: Maintains `ChannelAccountSnapshot` state, including connectivity status and diagnostic errors [src/gateway/server-channels.ts:13-17]().
- **Approval Routing**: Bridges channel-specific approvals to the Gateway's native approval runtime [src/gateway/server-channels.ts:19-21]().

Sources: [src/gateway/server-channels.ts:1-160]()

### 3. Service Lifecycle & Maintenance
The Gateway coordinates sidecar services and manages its own maintenance lifecycle through periodic timers [src/gateway/server-maintenance.ts:1-2]().

- **Maintenance Timers**: `startGatewayMaintenanceTimers` initializes loops for health summaries, dedupe cleanup, and media cleanup [src/gateway/server-maintenance.ts:70-120]().
- **Startup Sidecars**: Manages the transition from startup to a "ready" state, initializing model prewarming (`scheduleGatewayHandlerPrewarm`) and update checks [src/gateway/server-startup-post-attach.ts:44-52]().
- **Work Admission**: Critical operations are protected by `GatewayWorkAdmission` to prevent race conditions during restarts or draining [src/gateway/server-startup-post-attach.ts:23-26]().

Sources: [src/gateway/server-maintenance.ts:70-120](), [src/gateway/server-lifecycle.ts:57-107]()

### 4. Chat Run State Management

The Gateway maintains the state of active chat runs, including buffering agent events, managing tool recipients, and handling abort signals. This ensures a consistent and responsive user experience across various clients.

- **Chat Run Registry**: The `ChatRunRegistry` tracks active chat runs, associating them with sessions and client-specific run IDs. It manages the ordering and lifecycle of these runs [src/gateway/server-chat-state.ts:166-171]().
- **Event Buffering**: Agent events are buffered in `ChatRunRecord` objects, allowing for live text projection and progress snapshots [src/gateway/server-chat-state.ts:107-128]().
- **Tool Event Recipients**: The `ToolEventRecipientRegistry` tracks which connections are subscribed to tool events for specific runs, ensuring events are delivered to the correct clients [src/gateway/server-chat-state.test.ts:69-72]().
- **Abort Markers**: `ChatAbortMarker` instances are used to signal and track when a chat run has been aborted, preventing further processing of events for that run [src/gateway/server-chat-state.ts:44-46]().

```mermaid
graph TD
    ClientRequest["ClientRequest [chat.send]"] --> ChatRunRegistry["ChatRunRegistry [add]"]
    ChatRunRegistry --> ChatRunRecord["ChatRunRecord [per runId]"]
    AgentEvent["AgentEvent [emitAgentEvent]"] --> AgentEventHandler["createAgentEventHandler"]
    AgentEventHandler --> ChatRunRecord["ChatRunRecord [update buffer, progress]"]
    ChatRunRecord --> ChatRunProgressSnapshot["ChatRunProgressSnapshot [updateChatRunProgressSnapshot]"]
    ChatRunRecord --> LiveDisplayState["LiveDisplayState [projectLiveAssistantBufferedText]"]
    ChatRunRecord --> ToolEventRecipientRegistry["ToolEventRecipientRegistry [add/markFinal]"]
    ClientDisconnect["ClientDisconnect"] --> ToolEventRecipientRegistry["ToolEventRecipientRegistry [remove connId]"]
    UserAbort["UserAbort [chat.abort]"] --> ChatAbortMarker["ChatAbortMarker [createChatAbortMarker]"]
    ChatAbortMarker --> AgentEventHandler["AgentEventHandler [isChatAbortMarkerCurrent]"]
```
Title: Chat Run State Flow

Sources: [src/gateway/server-chat.ts:91-97](), [src/gateway/server-chat-state.ts:166-171](), [src/gateway/server-chat-state.ts:107-128](), [src/gateway/server-chat-state.test.ts:69-72](), [src/gateway/server-chat-state.ts:44-46]()

---

## Gateway Boundaries and Safety

The Gateway enforces security and stability through several layers:
- **Credential Protection**: Plugin runtime claims and secrets are isolated via `GatewayPluginRuntimeClaim` [src/gateway/server-plugin-runtime-generation.ts:27-40]().
- **Restart Sentinel**: Detects and handles orphaned sessions using a persistent sentinel file (`hasRestartSentinel`) [src/gateway/server-startup-post-attach.ts:11-15]().
- **Health Monitoring**: Periodically evaluates channel health and connectivity stability [src/gateway/server-lifecycle.ts:47-50]().

Sources: [src/gateway/server-runtime-state-prepare.ts:44-53](), [src/gateway/server-startup-finish.ts:147-182](), [src/gateway/server-channels.ts:189-195]()

---

