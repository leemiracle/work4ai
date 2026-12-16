<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code · extra page Web Shell Daemon Data Flow · fetched 2026-11-18 -->

# Web Shell Daemon Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/design/2026-10-23-web-shell-output-language-setting.md](docs/design/2026-10-23-web-shell-output-language-setting.md)
- [docs/design/2026-10-23-web-shell-output-language-setting.zh-CN.md](docs/design/2026-10-23-web-shell-output-language-setting.zh-CN.md)
- [docs/design/remote-web-shell-daemon.md](docs/design/remote-web-shell-daemon.md)
- [docs/design/remote-web-shell-daemon.zh-CN.md](docs/design/remote-web-shell-daemon.zh-CN.md)
- [docs/design/web-shell-loading-phrases.md](docs/design/web-shell-loading-phrases.md)
- [docs/design/web-shell-loading-phrases.zh-CN.md](docs/design/web-shell-loading-phrases.zh-CN.md)
- [docs/users/features/channels/_meta.ts](docs/users/features/channels/_meta.ts)
- [packages/cli/src/commands/channel/channel-registry-builtins.test.ts](packages/cli/src/commands/channel/channel-registry-builtins.test.ts)
- [packages/cli/src/commands/channel/channel-registry.test.ts](packages/cli/src/commands/channel/channel-registry.test.ts)
- [packages/cli/src/commands/channel/channel-registry.ts](packages/cli/src/commands/channel/channel-registry.ts)
- [packages/cli/src/serve/daemon-metrics-ring.test.ts](packages/cli/src/serve/daemon-metrics-ring.test.ts)
- [packages/cli/src/serve/daemon-metrics-ring.ts](packages/cli/src/serve/daemon-metrics-ring.ts)
- [packages/cli/src/serve/routes/workspace-settings.test.ts](packages/cli/src/serve/routes/workspace-settings.test.ts)
- [packages/cli/src/serve/routes/workspace-settings.ts](packages/cli/src/serve/routes/workspace-settings.ts)
- [packages/cli/src/serve/web-shell-static.test.ts](packages/cli/src/serve/web-shell-static.test.ts)
- [packages/cli/src/serve/web-shell-static.ts](packages/cli/src/serve/web-shell-static.ts)
- [packages/web-shell/client/components/StandaloneAuth.test.tsx](packages/web-shell/client/components/StandaloneAuth.test.tsx)
- [packages/web-shell/client/components/StandaloneAuth.tsx](packages/web-shell/client/components/StandaloneAuth.tsx)
- [packages/web-shell/client/components/WorkspaceSessionProvider.test.tsx](packages/web-shell/client/components/WorkspaceSessionProvider.test.tsx)
- [packages/web-shell/client/components/WorkspaceSessionProvider.tsx](packages/web-shell/client/components/WorkspaceSessionProvider.tsx)
- [packages/web-shell/client/components/channels/ChannelEditorDialog.module.css](packages/web-shell/client/components/channels/ChannelEditorDialog.module.css)
- [packages/web-shell/client/components/channels/ChannelEditorDialog.test.tsx](packages/web-shell/client/components/channels/ChannelEditorDialog.test.tsx)
- [packages/web-shell/client/components/channels/ChannelEditorDialog.tsx](packages/web-shell/client/components/channels/ChannelEditorDialog.tsx)
- [packages/web-shell/client/components/channels/ChannelPairingRequests.module.css](packages/web-shell/client/components/channels/ChannelPairingRequests.module.css)
- [packages/web-shell/client/components/channels/ChannelPairingRequests.test.tsx](packages/web-shell/client/components/channels/ChannelPairingRequests.test.tsx)
- [packages/web-shell/client/components/channels/ChannelPairingRequests.tsx](packages/web-shell/client/components/channels/ChannelPairingRequests.tsx)
- [packages/web-shell/client/components/channels/ChannelsManagerPage.module.css](packages/web-shell/client/components/channels/ChannelsManagerPage.module.css)
- [packages/web-shell/client/components/channels/ChannelsManagerPage.test.tsx](packages/web-shell/client/components/channels/ChannelsManagerPage.test.tsx)
- [packages/web-shell/client/components/channels/ChannelsManagerPage.tsx](packages/web-shell/client/components/channels/ChannelsManagerPage.tsx)
- [packages/web-shell/client/components/channels/channel-editor-state.test.ts](packages/web-shell/client/components/channels/channel-editor-state.test.ts)
- [packages/web-shell/client/components/channels/channel-editor-state.ts](packages/web-shell/client/components/channels/channel-editor-state.ts)
- [packages/web-shell/client/components/dialogs/DaemonStatusDialog.module.css](packages/web-shell/client/components/dialogs/DaemonStatusDialog.module.css)
- [packages/web-shell/client/components/dialogs/DaemonStatusDialog.test.tsx](packages/web-shell/client/components/dialogs/DaemonStatusDialog.test.tsx)
- [packages/web-shell/client/components/dialogs/DaemonStatusDialog.tsx](packages/web-shell/client/components/dialogs/DaemonStatusDialog.tsx)
- [packages/web-shell/client/components/messages/SettingsMessage.dom.test.tsx](packages/web-shell/client/components/messages/SettingsMessage.dom.test.tsx)
- [packages/web-shell/client/components/messages/SettingsMessage.tsx](packages/web-shell/client/components/messages/SettingsMessage.tsx)
- [packages/web-shell/client/config/daemon.test.ts](packages/web-shell/client/config/daemon.test.ts)
- [packages/web-shell/client/config/daemon.ts](packages/web-shell/client/config/daemon.ts)
- [packages/web-shell/client/config/remote-connections.test.ts](packages/web-shell/client/config/remote-connections.test.ts)
- [packages/web-shell/client/config/remote-connections.ts](packages/web-shell/client/config/remote-connections.ts)
- [packages/web-shell/client/config/remote-workspace-add.test.ts](packages/web-shell/client/config/remote-workspace-add.test.ts)
- [packages/web-shell/client/config/remote-workspace-add.ts](packages/web-shell/client/config/remote-workspace-add.ts)
- [packages/web-shell/client/constants/localCommands.test.ts](packages/web-shell/client/constants/localCommands.test.ts)
- [packages/web-shell/client/constants/localCommands.ts](packages/web-shell/client/constants/localCommands.ts)
- [packages/web-shell/client/daemon/session/DaemonSessionProvider.test.tsx](packages/web-shell/client/daemon/session/DaemonSessionProvider.test.tsx)
- [packages/web-shell/client/daemon/session/DaemonSessionProvider.tsx](packages/web-shell/client/daemon/session/DaemonSessionProvider.tsx)
- [packages/web-shell/client/daemon/session/actions.test.ts](packages/web-shell/client/daemon/session/actions.test.ts)
- [packages/web-shell/client/daemon/session/actions.ts](packages/web-shell/client/daemon/session/actions.ts)
- [packages/web-shell/client/daemon/session/types.ts](packages/web-shell/client/daemon/session/types.ts)
- [packages/web-shell/client/e2e/settings-harness.tsx](packages/web-shell/client/e2e/settings-harness.tsx)
- [packages/web-shell/client/e2e/utils/mockDaemon.ts](packages/web-shell/client/e2e/utils/mockDaemon.ts)
- [packages/web-shell/client/e2e/visuals/screenshots.spec.ts](packages/web-shell/client/e2e/visuals/screenshots.spec.ts)
- [packages/web-shell/client/e2e/web-shell.channels.spec.ts](packages/web-shell/client/e2e/web-shell.channels.spec.ts)
- [packages/web-shell/client/e2e/web-shell.loading-phrases.spec.ts](packages/web-shell/client/e2e/web-shell.loading-phrases.spec.ts)
- [packages/web-shell/client/index.test.tsx](packages/web-shell/client/index.test.tsx)
- [packages/web-shell/client/main.test.tsx](packages/web-shell/client/main.test.tsx)
- [packages/web-shell/client/main.tsx](packages/web-shell/client/main.tsx)
- [packages/web-shell/client/settings.test.ts](packages/web-shell/client/settings.test.ts)
- [packages/web-shell/client/settings.ts](packages/web-shell/client/settings.ts)
- [packages/web-shell/client/settings/messages.ts](packages/web-shell/client/settings/messages.ts)

</details>



## Purpose and Scope
This page details the client-server architecture and data flow between the `@qwen-code/web-shell` React client application and the `qwen serve` daemon backend. It covers the core session management layer (`DaemonSessionProvider` and `actions.ts`), transcript reduction and Server-Sent Events (SSE) replay synchronization, workspace settings routes, static asset serving, standalone authentication mechanisms, and Playwright end-to-end (E2E) and visual testing harnesses.

---

## 1. Client-Daemon Architecture and `DaemonSessionProvider`

The Web Shell client connects to the `qwen serve` daemon HTTP and SSE endpoints via the TypeScript SDK's `DaemonClient` and `DaemonSessionClient` classes [packages/web-shell/client/daemon/session/DaemonSessionProvider.tsx:25-28](). State initialization, action dispatching, and streaming subscriptions are orchestrated by `DaemonSessionProvider` and its associated action builders.

### Connection Lifecycle and Actions
When the application initializes [packages/web-shell/client/main.tsx:1-50](), it resolves the daemon base URL and client credentials. Stable client identifiers are persisted locally to maintain session continuity across page reloads [packages/web-shell/client/daemon/session/clientLifecycle.js:1](). 

Session creation and recovery routines utilize calculated timeout thresholds based on server capabilities [packages/web-shell/client/daemon/session/actions.ts:169-210]():
- `resolveSessionRestoreTimeouts`: Computes request and watchdog timeout bounds from advertised `sessionRestoreTimeoutMs` limits [packages/web-shell/client/daemon/session/actions.ts:180-192]().
- `resolveCreateWatchdogTimeoutMs`: Accounts for capability preflight checks and cold spawn intervals [packages/web-shell/client/daemon/session/actions.ts:200-210]().

```mermaid
title "WebShellToDaemonSessionLifecycle"
graph TD
    A["main.tsx"] -->|GetBaseUrl| B["DaemonTargetProvider"]
    B -->|Initialize| C["DaemonSessionProvider.tsx"]
    C -->|PersistClientId| D["clientLifecycle.js"]
    C -->|CreateOrRestore| E["actions.ts"]
    E -->|PreflightCheck| F["DaemonClient"]
    F -->|HTTP REST & SSE| G["qwen serve Daemon"]
```
Sources: `packages/web-shell/client/main.tsx:1-50](), `packages/web-shell/client/daemon/session/DaemonSessionProvider.tsx:25-75](), `packages/web-shell/client/daemon/session/actions.ts:169-210]()

---

## 2. Transcript Reduction, Adapters, and SSE Replay

To render real-time agent trajectories, the Web Shell combines historical transcript pages with live SSE event streams.

### Replay and Live Journal Architecture
Sessions maintain synchronization through a two-phase replay model:
1. **Compacted Replay**: Snapshot stores history blocks retrieved via paginated API endpoints (`GET /session/:id/transcript`).
2. **Live Journal**: Real-time event streams delivered over SSE (`GET /session/:id/events`) containing incremental updates (`DaemonEvent`) [packages/web-shell/client/e2e/utils/mockDaemon.ts:10-53]().

Events are normalized via `normalizeDaemonEvent` and reduced into UI-friendly transcript structures. The client handles mid-turn recovery and repairs live journal gaps using suffix matching and checkpointing mechanisms [packages/web-shell/client/daemon/session/DaemonSessionProvider.tsx:65-70]().

```mermaid
title "TranscriptReductionAndSseReplay"
graph TD
    A["Daemon SSE Stream"] -->|DaemonEvent| B["normalizeDaemonEvent"]
    B --> C["DaemonSessionProvider"]
    C -->|Compacted Replay| D["Transcript Store"]
    C -->|Live Journal Increments| E["Live Journal Repair"]
    D --> F["Transcript Blocks"]
    E --> F
    F --> G["Message List & Trajectory UI"]
```
Sources: `packages/web-shell/client/daemon/session/DaemonSessionProvider.tsx:32-70](), `packages/web-shell/client/e2e/utils/mockDaemon.ts:10-53]()

---

## 3. Workspace Settings Routes & Schema Mediation

The Web Shell settings panel communicates with `qwen serve` backend routes to inspect and mutate user and workspace configurations [packages/cli/src/serve/routes/workspace-settings.ts:1-115]().

### Security and Scope Guards
- **Restricted Keys**: Workspace-scope writes for protected settings (such as restricted root configurations or security keys) are intercepted and rejected to prevent unhonored committable entries [packages/cli/src/serve/routes/workspace-settings.ts:171-185]().
- **Allowed Whitelist**: The daemon exposes a filtered set of configuration descriptors via `getAllowedKeys()`, excluding TUI-only parameters and sensitive security tokens [packages/cli/src/serve/routes/workspace-settings.ts:188-201]().
- **Settings Message Integration**: The frontend component `SettingsMessage.tsx` consumes these descriptors, maps internal schema keys to stable public presentation aliases, and coordinates optimistic updates [packages/web-shell/client/components/messages/SettingsMessage.tsx:1-125](), [packages/web-shell/client/settings.ts:1-70]().

```mermaid
title "WorkspaceSettingsDataFlow"
graph TD
    A["SettingsMessage.tsx"] -->|POST /workspace/settings| B["workspace-settings.ts"]
    B -->|Validate Scope| C{"Is Workspace Scope?"}
    C -->|Yes| D["rejectWorkspaceRestrictedWrite"]
    C -->|No| E["loadSettings / persistSetting"]
    D -->|400 Error| A
    E -->|Success| F["Broadcast Settings Changed SSE"]
    F --> A
```
Sources: `packages/cli/src/serve/routes/workspace-settings.ts:1-201](), `packages/web-shell/client/components/messages/SettingsMessage.tsx:1-125](), `packages/web-shell/client/settings.ts:1-70]()

---

## 4. Static Asset Serving and Standalone Auth

When run in standalone daemon mode, `qwen serve` hosts the compiled Web Shell static distribution [packages/cli/src/serve/web-shell-static.ts:1]().

### Static Asset Pipeline
- **Asset Routing**: The server maps static bundles, index files, and resource assets to dedicated handler routes with caching headers and fallback routes for client-side routing.
- **Standalone Authentication**: Standalone client sessions verify connection security using URL parameters, reload-survivable tokens, and explicit pairing code exchanges [packages/web-shell/client/main.tsx:30-40](), [packages/web-shell/client/components/StandaloneAuth.tsx:1]().

```mermaid
title "StaticAssetServingAndAuthFlow"
graph TD
    A["Browser Client"] -->|GET /| B["qwen serve Static Handler"]
    B -->|Serve Index & Assets| A
    A -->|Initialize Session| C["StandaloneAuth.tsx"]
    C -->|Exchange Pairing Token| D["Daemon Auth Middleware"]
    D -->|Validate Token| E["Authorized Daemon Session"]
```
Sources: `packages/cli/src/serve/web-shell-static.ts:1-50](), `packages/web-shell/client/main.tsx:30-40](), `packages/web-shell/client/components/StandaloneAuth.tsx:1-40]()

---

## 5. Playwright E2E and Visual Harnesses

The Web Shell uses Playwright for end-to-end validation and visual regression testing. Test suites mock backend daemon responses via `mockDaemon.ts` and simulate complex session transcripts [packages/web-shell/client/e2e/utils/mockDaemon.ts:1-168](), [packages/web-shell/client/e2e/visuals/screenshots.spec.ts:1-50]().

### Mock Daemon Scenarios
- **Trajectory Scenarios**: `screenshots.spec.ts` configures structured daemon events simulating multi-turn dialogs, failed requests with retries, tool execution durations, and subagent delegation round-trips [packages/web-shell/client/e2e/visuals/screenshots.spec.ts:40-116]().
- **SseTransport Simulation**: Mock controllers simulate robust SSE connections, burst event delivery, and fault injections for thorough UI state verification.

```mermaid
title "PlaywrightVisualHarnessArchitecture"
graph TD
    A["screenshots.spec.ts"] -->|Install Scenario| B["mockDaemon.ts"]
    B -->|Mock REST Endpoints| C["Playwright Page"]
    B -->|Simulate SSE Events| C
    C -->|Render Web Shell UI| D["Visual Snapshot Comparison"]
```
Sources: `packages/web-shell/client/e2e/visuals/screenshots.spec.ts:1-116](), `packages/web-shell/client/e2e/utils/mockDaemon.ts:1-168]()

---

