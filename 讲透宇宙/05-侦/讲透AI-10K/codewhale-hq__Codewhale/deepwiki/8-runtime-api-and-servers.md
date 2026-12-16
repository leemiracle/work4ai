<!-- source: DeepWiki mcp.deepwiki.com · repo codewhale-hq/Codewhale · page 8 Runtime API and Servers · fetched 2026-11-19 -->

# Runtime API and Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/app-server/src/lib.rs](crates/app-server/src/lib.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/hooks/src/lib.rs](crates/hooks/src/lib.rs)
- [crates/hooks/src/lifecycle_outbox.rs](crates/hooks/src/lifecycle_outbox.rs)
- [crates/protocol/src/lib.rs](crates/protocol/src/lib.rs)
- [crates/protocol/src/runtime/mod.rs](crates/protocol/src/runtime/mod.rs)
- [crates/protocol/tests/parity_protocol.rs](crates/protocol/tests/parity_protocol.rs)
- [crates/state/src/lib.rs](crates/state/src/lib.rs)
- [crates/state/tests/parity_state.rs](crates/state/tests/parity_state.rs)
- [crates/tui/src/core/events.rs](crates/tui/src/core/events.rs)
- [crates/tui/src/runtime_api.rs](crates/tui/src/runtime_api.rs)
- [crates/tui/src/runtime_api/sessions.rs](crates/tui/src/runtime_api/sessions.rs)
- [crates/tui/src/runtime_api/tests.rs](crates/tui/src/runtime_api/tests.rs)
- [crates/tui/src/runtime_threads.rs](crates/tui/src/runtime_threads.rs)
- [crates/tui/src/runtime_threads/tests.rs](crates/tui/src/runtime_threads/tests.rs)
- [crates/tui/src/tools/goal.rs](crates/tui/src/tools/goal.rs)
- [crates/tui/tests/integration/lifecycle_outbox_exec.rs](crates/tui/tests/integration/lifecycle_outbox_exec.rs)
- [docs/RUNTIME_API.md](docs/RUNTIME_API.md)
- [pet/scripts/check-shared.py](pet/scripts/check-shared.py)

</details>



Codewhale exposes its core agent engine via a local control plane and app-server architecture [docs/RUNTIME_API.md:1-12](). This control plane enables local SDKs, remote/mobile control clients, and editor integrations to interact with the engine without screen-scraping terminal output [docs/RUNTIME_API.md:5-10](). The runtime runs entirely locally on loopback interfaces, ensuring zero provider-token custody leakage or hosted relays [docs/RUNTIME_API.md:41-43]().

For details on the child modules, see the respective child pages:
- [Threads, Turns and Events](#8.1)
- [HTTP Endpoint Reference](#8.2)
- [Local Web UI and SDK](#8.3)

```mermaid
graph TD
    subgraph "Clients"
        CLI["codewhale CLI"]
        Web["Web UI / Runtime SDK"]
        Editor["Editor / ACP / MCP"]
    end

    subgraph "Control Plane Transports"
        AppServer["crates/tui/src/runtime_api.rs:RuntimeApiState"]
        Stdio["JSON-RPC over Stdio"]
        Socket["Unix Domain Socket / Named Pipe"]
    end

    subgraph "Runtime Core"
        ThreadMgr["crates/tui/src/runtime_threads.rs:RuntimeThreadManager"]
        Engine["Engine Loop"]
        StateStore["crates/state/src/lib.rs:StateStore"]
    end

    CLI --> AppServer
    Web --> AppServer
    Editor --> Stdio
    Editor --> Socket
    AppServer --> ThreadMgr
    Stdio --> ThreadMgr
    Socket --> ThreadMgr
    ThreadMgr --> Engine
    ThreadMgr --> StateStore
```
**Sources:** [docs/RUNTIME_API.md:26-40](), [crates/tui/src/runtime_api.rs:183-186](), [crates/tui/src/runtime_threads.rs:1-110](), [crates/state/src/lib.rs:1-10]()

---

## 8.1 Threads, Turns and Events

The runtime thread management layer provides durable conversation state, turn lifecycles, and replayable SSE event streams [crates/tui/src/runtime_threads.rs:1-6](). Managed by `RuntimeThreadManager` [crates/tui/src/runtime_threads.rs:70-77](), state is persisted across core directories (`threads`, `turns`, `items`, `events`, `goals`, `agent-mail`, `turn-operations`) [crates/tui/src/runtime_threads.rs:98-110]() to support zero-loss recovery and session switching [crates/tui/src/runtime_threads.rs:98-101]().

Turns advance through execution blocks while broadcasting structured `EngineEvent` updates over broadcast channels (`EVENT_CHANNEL_CAPACITY`) [crates/tui/src/runtime_threads.rs:75-76](). Clients can replay missed events via tail buffers (`MAX_RUNTIME_EVENT_REPLAY_TAIL`) [crates/tui/src/runtime_threads.rs:77]() or recover complete conversation graphs through `LegacyThreadHistory` [crates/protocol/src/lib.rs:64-75]().

For deep technical details, event replay state machines, and durability models, see [Threads, Turns and Events](#8.1).

**Sources:** [crates/tui/src/runtime_threads.rs:1-110](), [crates/protocol/src/lib.rs:64-75]()

---

## 8.2 HTTP Endpoint Reference

The runtime server exposes a comprehensive RESTful and Server-Sent Events (SSE) API under `/v1/*` [docs/RUNTIME_API.md:8-9](). State is coordinated through `RuntimeApiState`, which encapsulates configuration locks, workspace paths, session managers, and thread managers [crates/tui/src/runtime_api.rs:183-186]().

Key endpoint domains include:
- **Threads & Turns**: Creation, streaming execution, interruption, steering, and history inspection [crates/tui/src/runtime_threads.rs:70-77]()
- **Sessions**: Session listing, summaries, patching, and saving [crates/tui/src/runtime_api/sessions.rs:24-126]()
- **Workspace Files**: Workspace file search (`GET /v1/workspace/files/search`), status checks, and read/write operations [docs/RUNTIME_API.md:90-95](), [crates/tui/src/runtime_api.rs:138-142]()
- **Approvals & Governance**: Managing external tool approvals and execution policies [crates/tui/src/runtime_threads.rs:73]()
- **Fleet & Tasks**: Multi-agent orchestration, task management, and automations [crates/tui/src/runtime_api.rs:52-88]()

```mermaid
graph LR
    subgraph "HTTP/SSE /v1/* API"
        Threads["/v1/threads/*"]
        Sessions["/v1/sessions/*"]
        Workspace["/v1/workspace/*"]
        Approvals["/v1/approvals/*"]
        Fleet["/v1/fleet/*"]
    end

    subgraph "Backend Coordinators"
        ApiState["crates/tui/src/runtime_api.rs:RuntimeApiState"]
        ThreadMgr["RuntimeThreadManager"]
        SessionMgr["SessionManager"]
        TaskManager["TaskManager"]
        FleetMgr["FleetManager"]
    end

    Threads --> ApiState
    Sessions --> ApiState
    Workspace --> ApiState
    Approvals --> ApiState
    Fleet --> ApiState

    ApiState --> ThreadMgr
    ApiState --> SessionMgr
    ApiState --> TaskManager
    ApiState --> FleetMgr
```
**Sources:** [docs/RUNTIME_API.md:8-9](), [crates/tui/src/runtime_api.rs:52-186](), [crates/tui/src/runtime_api/sessions.rs:24-126]()

For complete URL schemas, request/response payloads, error codes, and authentication requirements, see [HTTP Endpoint Reference](#8.2).

---

## 8.3 Local Web UI and SDK

To support browser-based user interfaces and programmatic integrations, Codewhale packages embedded web assets and client libraries [docs/RUNTIME_API.md:53-55]().

- **`codewhale web` / `runtime_web`**: Boots an embedded local HTTP/SSE server and opens the browser interface against loopback [docs/RUNTIME_API.md:53]()
- **`runtime-sdk`**: NPM package providing typed client bindings for TypeScript and JavaScript applications connecting to the runtime API control plane
- **Integration Bridges**: Vendored bridges located under `integrations/` for terminal multiplexers, IDE extensions, and desktop shells

For build scripts, asset deployment procedures, and SDK usage examples, see [Local Web UI and SDK](#8.3).

**Sources:** [docs/RUNTIME_API.md:51-60]()

---

