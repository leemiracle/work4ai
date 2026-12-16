<!-- source: DeepWiki mcp.deepwiki.com · repo ParadevAI/Paradev · extra page PTY Daemon & Session Persistence · fetched 2026-11-16 -->

# PTY Daemon & Session Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/main/lib/terminal/daemon/daemon-manager.ts](apps/desktop/src/main/lib/terminal/daemon/daemon-manager.ts)
- [apps/desktop/src/main/pty-daemon/index.ts](apps/desktop/src/main/pty-daemon/index.ts)
- [apps/desktop/src/renderer/hooks/host-service/useTerminalResumedSuccessor/index.ts](apps/desktop/src/renderer/hooks/host-service/useTerminalResumedSuccessor/index.ts)
- [apps/desktop/src/renderer/lib/v1-migration/terminals.ts](apps/desktop/src/renderer/lib/v1-migration/terminals.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/useCreatePendingMigratedTerminals/index.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/useCreatePendingMigratedTerminals/index.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/useCreatePendingMigratedTerminals/useCreatePendingMigratedTerminals.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/useCreatePendingMigratedTerminals/useCreatePendingMigratedTerminals.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/TerminalPane/components/TerminalAgentAutoResume/TerminalAgentAutoResume.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/usePaneRegistry/components/TerminalPane/components/TerminalAgentAutoResume/TerminalAgentAutoResume.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/settings/usage/hooks/useRestartAgentSessions/useRestartAgentSessions.ts](apps/desktop/src/renderer/routes/_authenticated/settings/usage/hooks/useRestartAgentSessions/useRestartAgentSessions.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/ScrollToBottomButton/ScrollToBottomButton.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/ScrollToBottomButton/ScrollToBottomButton.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/ScrollToBottomButton/index.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/ScrollToBottomButton/index.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/components/RestoredModeOverlay/RestoredModeOverlay.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/components/RestoredModeOverlay/RestoredModeOverlay.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/components/RestoredModeOverlay/index.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/components/RestoredModeOverlay/index.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/components/SessionKilledOverlay/SessionKilledOverlay.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/components/SessionKilledOverlay/SessionKilledOverlay.tsx)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/components/SessionKilledOverlay/index.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/components/SessionKilledOverlay/index.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/components/index.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/components/index.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/index.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/index.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalColdRestore.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalColdRestore.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalHotkeys.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalHotkeys.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalRestore.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalRestore.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalStream.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/hooks/useTerminalStream.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/types.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/types.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/utils.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/ContentView/TabsContent/Terminal/utils.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/RightSidebar/FilesView/types.ts](apps/desktop/src/renderer/screens/main/components/WorkspaceView/RightSidebar/FilesView/types.ts)
- [apps/desktop/src/renderer/stores/workspace-creates/appendPendingMigratedTerminals.ts](apps/desktop/src/renderer/stores/workspace-creates/appendPendingMigratedTerminals.ts)
- [packages/host-service/drizzle/0033_binding_resumed_into.sql](packages/host-service/drizzle/0033_binding_resumed_into.sql)
- [packages/host-service/drizzle/meta/0033_snapshot.json](packages/host-service/drizzle/meta/0033_snapshot.json)
- [packages/host-service/src/daemon/DaemonSupervisor.node-test.ts](packages/host-service/src/daemon/DaemonSupervisor.node-test.ts)
- [packages/host-service/src/daemon/DaemonSupervisor.test.ts](packages/host-service/src/daemon/DaemonSupervisor.test.ts)
- [packages/host-service/src/daemon/DaemonSupervisor.ts](packages/host-service/src/daemon/DaemonSupervisor.ts)
- [packages/host-service/src/terminal-agents/index.ts](packages/host-service/src/terminal-agents/index.ts)
- [packages/host-service/src/terminal-agents/persistence.test.ts](packages/host-service/src/terminal-agents/persistence.test.ts)
- [packages/host-service/src/terminal-agents/persistence.ts](packages/host-service/src/terminal-agents/persistence.ts)
- [packages/host-service/src/terminal-agents/store.test.ts](packages/host-service/src/terminal-agents/store.test.ts)
- [packages/host-service/src/terminal-agents/store.ts](packages/host-service/src/terminal-agents/store.ts)
- [packages/host-service/src/terminal-agents/types.ts](packages/host-service/src/terminal-agents/types.ts)
- [packages/host-service/src/terminal/DaemonClient/DaemonClient.ts](packages/host-service/src/terminal/DaemonClient/DaemonClient.ts)
- [packages/host-service/src/terminal/reaper/reaper.test.ts](packages/host-service/src/terminal/reaper/reaper.test.ts)
- [packages/host-service/src/terminal/reaper/reaper.ts](packages/host-service/src/terminal/reaper/reaper.ts)
- [packages/host-service/src/trpc/router/terminal-agents/terminal-agents.test.ts](packages/host-service/src/trpc/router/terminal-agents/terminal-agents.test.ts)
- [packages/host-service/src/trpc/router/terminal-agents/terminal-agents.ts](packages/host-service/src/trpc/router/terminal-agents/terminal-agents.ts)
- [packages/pty-daemon/package.json](packages/pty-daemon/package.json)
- [packages/pty-daemon/src/Pty/Pty.ts](packages/pty-daemon/src/Pty/Pty.ts)
- [packages/pty-daemon/src/Pty/index.ts](packages/pty-daemon/src/Pty/index.ts)
- [packages/pty-daemon/src/Server/Server.ts](packages/pty-daemon/src/Server/Server.ts)
- [packages/pty-daemon/src/SessionStore/SessionStore.test.ts](packages/pty-daemon/src/SessionStore/SessionStore.test.ts)
- [packages/pty-daemon/src/SessionStore/snapshot.test.ts](packages/pty-daemon/src/SessionStore/snapshot.test.ts)
- [packages/pty-daemon/src/handlers/handlers.test.ts](packages/pty-daemon/src/handlers/handlers.test.ts)
- [packages/pty-daemon/src/handlers/handlers.ts](packages/pty-daemon/src/handlers/handlers.ts)
- [packages/pty-daemon/src/index.ts](packages/pty-daemon/src/index.ts)
- [packages/pty-daemon/src/main.ts](packages/pty-daemon/src/main.ts)
- [packages/pty-daemon/src/protocol/index.ts](packages/pty-daemon/src/protocol/index.ts)
- [packages/pty-daemon/src/protocol/messages.ts](packages/pty-daemon/src/protocol/messages.ts)
- [packages/pty-daemon/test/byte-fidelity.test.ts](packages/pty-daemon/test/byte-fidelity.test.ts)
- [packages/pty-daemon/test/flow-control.test.ts](packages/pty-daemon/test/flow-control.test.ts)
- [packages/pty-daemon/test/handoff.test.ts](packages/pty-daemon/test/handoff.test.ts)
- [packages/pty-daemon/test/helpers/client.ts](packages/pty-daemon/test/helpers/client.ts)
- [packages/pty-daemon/test/kill-tree.test.ts](packages/pty-daemon/test/kill-tree.test.ts)

</details>



## Purpose and Scope

This page documents the terminal virtualization subsystem in Paradev, centered around `packages/pty-daemon`, `DaemonSupervisor`, and host-service session persistence. The PTY Daemon runs as an independent per-organization background process (`pty-daemon`) communicating over owner-only Unix domain sockets (`0o600` permissions). By separating terminal process ownership from both the Electron desktop client and the `host-service` API layer, shells, coding agent subprocs, and dev servers survive crashes, software updates, and daemon restarts without loss of state or output.

Sources: 
- `packages/pty-daemon/package.json:[1-55]()`
- `packages/host-service/src/daemon/DaemonSupervisor.ts:[1-58]()`

---

## 1. PTY Daemon Server & Protocol Architecture

The PTY Daemon server (`Server`) accepts multiplexed terminal control and data streams over a Unix domain socket. Communication uses a binary framing protocol implemented by `FrameDecoder` and `encodeFrame()`. 

The protocol supports several primary message types:
- `ClientMessage`: `hello`, `open`, `input`, `resize`, `close`, `list`, `subscribe`, `unsubscribe`, `handoff`.
- `ServerMessage`: `hello-ack`, `output`, `exit`, `error`, `list-ack`, `handoff-ack`.

The server initializes its listener using `listen()` or `listenWithRetry()` to handle race conditions during zero-downtime binary upgrades, restricting file permissions to `0o600` for security isolation.

```mermaid
graph TD
    subgraph "Code Entity Space: pty-daemon Server"
    A["ClientMessage"] --> B["FrameDecoder"]
    B --> C["Server"]
    C --> D["SessionStore"]
    D --> E["PtyAdapter"]
    E --> F["node-pty"]
    end
```
Sources: 
- `packages/pty-daemon/src/Server/Server.ts:[34-153]()`
- `packages/pty-daemon/src/protocol/index.ts:[1-50]()`

---

## 2. Supervisor & Daemon Lifecycle (`DaemonSupervisor`)

`DaemonSupervisor` manages the lifecycle of the per-organization `pty-daemon` process. It spawns, monitors, and adopts running daemon instances, exposing socket paths via `getSocketPath(orgId)`.

Key mechanisms implemented by `DaemonSupervisor`:
- **Crash Supervision**: Enforces a crash budget (`CRASH_BUDGET = 3`, `CRASH_WINDOW_MS = 60_000`), halting respawn loops if a daemon crashes repeatedly.
- **Version Probing**: Executes `probeDaemonVersion()` and `probeDaemonHelloWithRetry()` against the daemon's Unix socket to verify protocol compatibility (`EXPECTED_DAEMON_VERSION`).
- **Unreachable Tracking**: Tracks `unreachableSince` timestamps to distinguish between transient CPU starvation stalls and complete daemon failures.

```mermaid
graph TD
    subgraph "Code Entity Space: Supervisor Lifecycle"
    S["DaemonSupervisor"] -->|Spawns/Adopts| D["pty-daemon Process"]
    S -->|Probes Hello| P["probeDaemonHelloWithRetry"]
    S -->|Monitors PIDs| L["PID Liveness Poll"]
    D -->|Unix Socket 0o600| S
    end
```
Sources: 
- `packages/host-service/src/daemon/DaemonSupervisor.ts:[60-153]()`
- `packages/host-service/src/daemon/DaemonSupervisor.test.ts:[73-142]()`

---

## 3. Client Communication & Session Management

Clients interact with the daemon via `DaemonClient` and `DaemonTerminalManager`. The manager maintains local session tracking, terminal exit tombstones (`killedSessionTombstones`), and input/output stream event forwarding.

When the daemon disconnects, `DaemonTerminalManager` clears active state caches, handles reconnection sweeps, and flags terminal sessions as disconnected until re-attached.

```mermaid
graph TD
    subgraph "Code Entity Space: Client Terminal Bridge"
    DTM["DaemonTerminalManager"] -->|Uses| DC["DaemonClient"]
    DC -->|Unix Socket| DS["Server"]
    DTM -->|Emits Data Events| X["XTerm Headless / Renderer"]
    DTM -->|Tracks Tombstones| TS["killedSessionTombstones"]
    end
```
Sources: 
- `apps/desktop/src/main/lib/terminal/daemon/daemon-manager.ts:[55-107]()`
- `apps/desktop/src/main/lib/terminal/daemon/daemon-manager.ts:[134-200]()`

---

## 4. Session Snapshots, Adoption & Zero-Downtime Handoff

To achieve seamless updates without terminating active shell sessions, `pty-daemon` supports zero-downtime binary handoffs. 

1. **Snapshot Generation**: The predecessor daemon serializes all active sessions (`SessionStore`, PTY master file descriptors, environment state, replay ring buffers) into a `HandoffSnapshot`.
2. **FD Inheritance**: Master PTY file descriptors are passed to the successor process via inherited stdio file descriptor indexes (`session.fdIndex`).
3. **Adoption**: The successor daemon invokes `adoptSnapshot()`, rebuilding its internal `SessionStore` by calling `adoptFromFd()` on each inherited file descriptor.

```mermaid
graph TD
    subgraph "Code Entity Space: Zero-Downtime Handoff"
    PD1["Predecessor Daemon"] -->|Serializes Snapshot & Passes FDs| PD2["Successor Daemon"]
    PD2 -->|adoptSnapshot| SS["SessionStore"]
    PD2 -->|adoptFromFd| PTY["node-pty Master Fd"]
    end
```
Sources: 
- `packages/pty-daemon/src/Server/Server.ts:[160-191]()`
- `packages/pty-daemon/src/Pty/Pty.ts:[70-147]()`

---

## 5. Flow Control & Congestion Management

To prevent slow or blocked consumers from exhausting memory via unbounded buffering, `pty-daemon` implements socket-level flow control in `Server`:

- **Outbound Pause Threshold**: When an individual subscriber's socket buffer exceeds `DEFAULT_OUTBOUND_PAUSE_THRESHOLD_BYTES` (1 MB), the server pauses producing PTY output for those specific sessions.
- **Backpressure via Kernel**: Pausing the PTY causes the kernel PTY buffer to fill, blocking foreground processes at the write system call (`node-pty`).
- **Paused Connection Timeout**: If a subscriber remains congested beyond `DEFAULT_PAUSED_CONN_TIMEOUT_MS` (30 seconds), the server forcefully disconnects the stagnant connection to prevent freezing terminals globally.

Sources: 
- `packages/pty-daemon/src/Server/Server.ts:[59-84]()`
- `packages/pty-daemon/src/Server/Server.ts:[375-430]()`

---

## 6. Reaper & Missing Terminal Reconciliation

The host-service `reaper` subsystem periodically checks synchronization between active database records (`terminalSessions`) and the daemon's live session state.

Key reaper routines:
- **Missing Session Reconciliation**: `planMissingTerminalSessions()` evaluates whether unlisted terminal sessions are recoverable or should be marked disposed based on grace periods (`STALE_ACTIVE_GRACE_MS = 60_000`).
- **Port Scanner Synchronization**: `planPortScanSync()` reconciles active daemon PTY pids with the port manager (`portManager`) to automatically track dev-server ports on restarted or adopted sessions.
- **Terminal Agent Bindings**: Integration with `packages/host-service/src/terminal-agents/persistence.ts` ensures agent bindings correctly track lifecycle exit reasons, supporting auto-resume functionality across restarts.

Sources: 
- `packages/host-service/src/terminal/reaper/reaper.ts:[48-151]()`
- `packages/host-service/src/terminal-agents/persistence.ts:[89-131]()`

---

