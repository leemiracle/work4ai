<!-- source: DeepWiki mcp.deepwiki.com · repo herdrdev/herdr · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/actions.rs](src/app/actions.rs)
- [src/app/api.rs](src/app/api.rs)
- [src/app/mod.rs](src/app/mod.rs)
- [src/app/runtime.rs](src/app/runtime.rs)
- [src/app/state.rs](src/app/state.rs)
- [src/config.rs](src/config.rs)
- [src/config/keybinds.rs](src/config/keybinds.rs)
- [src/config/model.rs](src/config/model.rs)
- [src/events.rs](src/events.rs)
- [src/main.rs](src/main.rs)
- [src/persist.rs](src/persist.rs)
- [src/server/headless.rs](src/server/headless.rs)
- [src/ui.rs](src/ui.rs)
- [src/workspace.rs](src/workspace.rs)
- [src/workspace/tab.rs](src/workspace/tab.rs)

</details>



Herdr utilizes a client/server architecture designed to provide persistent terminal sessions that survive client disconnects, remote SSH sessions, and even live handoffs between server processes. The system is built around a central event loop that orchestrates state mutations, PTY I/O, and a virtual rendering pipeline.

---

## System Overview

The following diagram illustrates the high-level relationship between the `HeadlessServer` [src/server/headless.rs:192-194](), the `App` orchestration layer [src/app/mod.rs:105-169](), and external client connections, bridging natural language system concepts to their respective code entities.

### Core Component Interaction
```mermaid
graph TD
    subgraph "Headless Server Space"
        Server["HeadlessServer src/server/headless.rs"]
        ClientConn["ClientConnection src/server/clients.rs"]
    end

    subgraph "Application Core"
        AppStruct["App src/app/mod.rs"]
        AppStateStruct["AppState src/app/state.rs"]
        EventLoop["tokio::select! src/server/headless.rs"]
    end

    subgraph "Terminal Subsystem"
        Registry["TerminalRuntimeRegistry src/terminal/mod.rs"]
        PTY["PaneRuntime src/pane/mod.rs"]
    end

    subgraph "External Space"
        Client["client::run_terminal_session src/client/mod.rs"]
        Socket["herdr-client.sock"]
    end

    Client <--> Socket
    Socket <--> ClientConn
    ClientConn -- "Input Events" --> EventLoop
    EventLoop -- "Mutate" --> AppStateStruct
    AppStruct -- "Manages" --> Registry
    Registry -- "I/O" --> PTY
    AppStruct -- "Render" --> Server
    Server -- "Encoded Frames" --> ClientConn
```
Sources: [src/app/mod.rs:105-169](), [src/server/headless.rs:192-194](), [src/client/mod.rs:1-14]().

---

## App Orchestration and State Management

The `App` struct [src/app/mod.rs:105-169]() is the central orchestrator holding the `AppState` [src/app/state.rs:34-100](), which contains the pure data representation of workspaces, tabs, and panes. The `App` manages the main event loop, handling internal events, API requests, raw input, and scheduled timers [src/app/mod.rs:36-44]().

### App Event Loop
```mermaid
graph TD
    subgraph "Application Core"
        AppStruct["App src/app/mod.rs"]
        AppStateStruct["AppState src/app/state.rs"]
        EventTx["event_tx src/app/mod.rs"]
        EventRx["event_rx src/app/mod.rs"]
        ApiRx["api_rx src/app/mod.rs"]
        RenderDirty["render_dirty src/render_signal.rs"]
    end

    subgraph "Event Sources"
        InternalEvents["AppEvent src/events.rs"]
        ApiRequests["ApiRequestMessage src/api/mod.rs"]
        RenderRequests["RenderSignal src/render_signal.rs"]
    end

    subgraph "Main Loop"
        Loop["tokio::select! src/server/headless.rs"]
        DrainHandleRender["drain_internal_events src/app/runtime.rs"]
    end

    InternalEvents --> EventTx
    ApiRequests --> ApiRx
    RenderRequests --> RenderDirty

    EventTx --> EventRx
    EventRx --> Loop
    ApiRx --> Loop
    RenderDirty --> RenderRequests

    Loop -- "Process" --> DrainHandleRender
    DrainHandleRender -- "Mutate" --> AppStateStruct
    AppStruct -- "Contains" --> AppStateStruct
```
Sources: [src/app/mod.rs:105-169](), [src/app/runtime.rs:1-10](), [src/server/headless.rs:120-135]().

For details, see [App Orchestration and State Management](#2.1).

---

## Headless Server and Client Protocol

Herdr runs a `HeadlessServer` [src/server/headless.rs:192-194]() that maintains sessions when no UI is visible. It performs virtual rendering into a memory buffer using Ratatui. When clients attach via the Unix domain socket (`herdr-client.sock`), the server streams frames using binary protocols and transport lanes [src/server/headless.rs:1-16]().

For details, see [Headless Server and Client Protocol](#2.2).

Sources: [src/server/headless.rs:1-16](), [src/client/mod.rs:1-14]().

---

## PTY and Terminal Runtime

Each terminal pane in Herdr is backed by a `PaneRuntime` and managed through the `TerminalRuntimeRegistry` [src/app/mod.rs:108](). These runtimes ensure that I/O actors process shell output and PTY lifecycles independently of whether the pane is actively being viewed in the TUI [src/server/headless.rs:1-16]().

For details, see [PTY and Terminal Runtime](#2.3).

Sources: [src/app/mod.rs:108](), [src/server/headless.rs:1-16]().

---

## Layout Engine

Herdr uses a Binary Space Partitioning (BSP) tree to manage pane layouts within a tab. The engine handles split, resize, and swap operations, zoom mode, and computes view geometries for rendering [src/ui.rs:52-108]().

For details, see [Layout Engine](#2.4).

Sources: [src/ui.rs:52-108](), [src/app/state.rs:1-27]().

---

## Session Persistence and Handoff

Persistence is handled via periodic snapshots debounced by `SESSION_SAVE_DEBOUNCE` [src/app/mod.rs:44]() writing to `session.json`, and live handoffs passing open PTY file descriptors via `SCM_RIGHTS` [src/server/headless.rs:1-16]() during server upgrades.

For details, see [Session Persistence and Handoff](#2.5).

Sources: [src/app/mod.rs:44](), [src/server/headless.rs:1-16]().

---

