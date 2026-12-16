<!-- source: DeepWiki mcp.deepwiki.com · repo harnessclaw/harnessclaw-engine · page 6 WebSocket Channel and Protocol · fetched 2026-11-13 -->

# WebSocket Channel and Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/protocols/websocket.md](docs/protocols/websocket.md)
- [docs/release-rules.md](docs/release-rules.md)
- [internal/channel/websocket/channel_test.go](internal/channel/websocket/channel_test.go)
- [internal/channel/websocket/conn.go](internal/channel/websocket/conn.go)
- [internal/channel/websocket/recovery_test.go](internal/channel/websocket/recovery_test.go)
- [internal/skill/loader.go](internal/skill/loader.go)

</details>



The WebSocket layer serves as the primary communication bridge between the HarnessClaw Engine and external clients. It provides a real-time, bidirectional, and stateful streaming interface for user interactions, tool execution feedback, and multi-agent observability.

### Overview
The system implements a custom wire protocol (v1.13+) that translates internal `EngineEvent` objects into JSON text frames [docs/protocols/websocket.md:8-10](). This layer handles connection multiplexing, session binding, and the conversion of granular engine states into a format suitable for frontend rendering. It supports advanced features like session recovery, where unanswered prompts are re-emitted upon reconnection [internal/channel/websocket/conn.go:205-214]().

### System Architecture and Code Entities

The following diagram illustrates how the WebSocket subsystem bridges the gap between raw network connections and the internal engine event system.

**WebSocket Translation Pipeline**
```mermaid
graph TD
    subgraph "Channel Layer (Network Space)"
        WS_UP["upgrade (internal/channel/websocket/channel.go)"]
        REG["ConnRegistry (internal/channel/websocket/registry.go)"]
        CONN["Conn (internal/channel/websocket/conn.go)"]
    end

    subgraph "Translation Layer (Protocol Space)"
        MAP["EventMapper (internal/channel/websocket/mapper.go)"]
        WSP["WSMessageType (internal/channel/websocket/protocol.go)"]
        EMITV2["Emitter (internal/emit/v2)"]
    end

    subgraph "Engine Layer (Core Space)"
        EE["EngineEvent (pkg/types/event.go)"]
        QE["QueryEngine (internal/engine/query.go)"]
    end

    EE -->|SendEvent| MAP
    MAP -->|Map| WSP
    WSP -->|JSON Frames| CONN
    REG -->|Lookup| CONN
    WS_UP -->|Register| REG
    CONN -->|handleUserMessage| QE
    CONN -->|New Emitter| EMITV2
```
**Sources:** [internal/channel/websocket/channel.go:179-186](), [internal/channel/websocket/conn.go:169-186](), [internal/channel/websocket/mapper.go:13-17](), [internal/channel/websocket/registry.go:5-10](), [pkg/types/event.go:113-115]()

---

### Connection Lifecycle
Connections are managed by the `Channel` struct, which implements the `channel.Channel` interface [internal/channel/websocket/channel.go:23-42]().

1.  **Upgrade**: The `upgrade` method accepts incoming HTTP requests and upgrades them to WebSocket using `nhooyr.io/websocket` [internal/channel/websocket/channel.go:179-186]().
2.  **Registration**: New connections are stored in the `ConnRegistry`, indexed by `sessionID`. Multiple connections can be registered to the same session ID [internal/channel/websocket/registry.go:5-10]().
3.  **Initialization**: Connections start in an uninitialized state. A client must send a `session.create` or `session.resume` message. Upon creation, the server allocates an `Emitter` bound to the session [internal/channel/websocket/conn.go:122-132](), [internal/channel/websocket/conn.go:169-177]().
4.  **Pump Loops**: Each `Conn` maintains a `readPump` for incoming client frames and a `writePump` for outgoing server events [internal/channel/websocket/conn.go:63-95]().

**Sources:** [internal/channel/websocket/channel.go:20-42](), [internal/channel/websocket/conn.go:63-154](), [internal/channel/websocket/registry.go:1-30]()

---

### Event Mapping and State
The `EventMapper` is the core translation component. It converts internal `EngineEvent` types into one or more WebSocket wire frames [internal/channel/websocket/mapper.go:13-17]().

*   **State Tracking**: It tracks `blockIndex` and `inTextBlock` to correctly emit `content.start`, `content.delta`, and `content.stop` frames for streaming LLM responses [internal/channel/websocket/mapper.go:18-21]().
*   **Artifacts and Contracts**: In v1.13+, the protocol supports `ArtifactRef` shapes and contract validation via `SubmitTaskResult`. The mapper aggregates artifacts from `tool.end` and `subagent.end` events [docs/protocols/websocket.md:8]().
*   **Metadata Promotion**: It promotes well-known metadata keys (like `render_hint`, `language`, and `file_path`) to top-level fields in the `tool.end` message [docs/protocols/websocket.md:12]().

For a detailed look at the mapping logic, see [Event Mapper and Emit System](#6.2).

**Sources:** [internal/channel/websocket/mapper.go:13-43](), [docs/protocols/websocket.md:8-12]()

---

### Wire Protocol v1.13+
The protocol defines a wide array of message types to support the three-tier agent architecture, complex orchestration plans, and artifact management.

| Category | Key Message Types | Purpose |
| :--- | :--- | :--- |
| **Session** | `session.create`, `session.resume` | Handshake and state recovery [internal/channel/websocket/conn.go:124, 145]() |
| **Streaming** | `content.delta`, `message.stop` | Real-time LLM token delivery [internal/channel/websocket/mapper.go:70, 84]() |
| **Tools** | `tool.start`, `tool.end`, `tool.result` | Execution lifecycle and client feedback [internal/channel/websocket/conn.go:141, 264]() |
| **Agents** | `subagent.start`, `agent.intent` | Observability for L2/L3 agents and intents [docs/protocols/websocket.md:9, 14]() |
| **Artifacts** | `ArtifactWrite`, `ArtifactRead` | Pass-by-reference data sharing [docs/protocols/websocket.md:8]() |
| **Planning** | `plan.proposed`, `plan.response` | Human-in-the-loop plan review (v1.15) [docs/protocols/websocket.md:6]() |

**Message Routing Flow**
```mermaid
graph LR
    subgraph "Client Space"
        CLI["Client"]
    end

    subgraph "WebSocket Channel"
        RP["readPump (internal/channel/websocket/conn.go)"]
        WP["writePump (internal/channel/websocket/conn.go)"]
    end

    subgraph "Router / Engine"
        MH["handler (internal/channel/websocket/channel.go)"]
        QE["QueryEngine (internal/engine/query.go)"]
    end

    CLI -->|user.message| RP
    RP -->|Dispatch| MH
    MH --> QE
    QE -->|EngineEvent| WP
    WP -->|content.delta| CLI
```
**Sources:** [internal/channel/websocket/conn.go:139-144](), [internal/channel/websocket/channel.go:111-167](), [docs/protocols/websocket.md:5-10]()

For the complete schema of every message type and field, see the [WebSocket Protocol Reference](#6.1).

### Child Pages
- **[WebSocket Protocol Reference](#6.1)**: Detailed schema definitions for all message types, including the `ArtifactRef` wire shape and the `plan.proposed` lifecycle.
- **[Event Mapper and Emit System](#6.2)**: Deep dive into how the engine's internal `emit` package generates structured envelopes and how the `EventMapper` maintains streaming state.

---

