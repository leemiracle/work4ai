<!-- source: DeepWiki mcp.deepwiki.com · repo openinterpreter/openinterpreter · page 5 App Server and Protocol · fetched 2026-11-19 -->

# App Server and Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/Cargo.lock](codex-rs/Cargo.lock)
- [codex-rs/Cargo.toml](codex-rs/Cargo.toml)
- [codex-rs/README.md](codex-rs/README.md)
- [codex-rs/app-server-client/Cargo.toml](codex-rs/app-server-client/Cargo.toml)
- [codex-rs/app-server-client/src/lib.rs](codex-rs/app-server-client/src/lib.rs)
- [codex-rs/app-server-client/src/remote.rs](codex-rs/app-server-client/src/remote.rs)
- [codex-rs/app-server-protocol/schema/json/ClientRequest.json](codex-rs/app-server-protocol/schema/json/ClientRequest.json)
- [codex-rs/app-server-protocol/schema/json/ServerNotification.json](codex-rs/app-server-protocol/schema/json/ServerNotification.json)
- [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json](codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json)
- [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.v2.schemas.json](codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.v2.schemas.json)
- [codex-rs/app-server-protocol/schema/typescript/ClientRequest.ts](codex-rs/app-server-protocol/schema/typescript/ClientRequest.ts)
- [codex-rs/app-server-protocol/schema/typescript/v2/index.ts](codex-rs/app-server-protocol/schema/typescript/v2/index.ts)
- [codex-rs/app-server-protocol/src/protocol/common.rs](codex-rs/app-server-protocol/src/protocol/common.rs)
- [codex-rs/app-server-protocol/src/protocol/v2/tests.rs](codex-rs/app-server-protocol/src/protocol/v2/tests.rs)
- [codex-rs/app-server/Cargo.toml](codex-rs/app-server/Cargo.toml)
- [codex-rs/app-server/README.md](codex-rs/app-server/README.md)
- [codex-rs/app-server/src/bespoke_event_handling.rs](codex-rs/app-server/src/bespoke_event_handling.rs)
- [codex-rs/app-server/src/in_process.rs](codex-rs/app-server/src/in_process.rs)
- [codex-rs/app-server/src/lib.rs](codex-rs/app-server/src/lib.rs)
- [codex-rs/app-server/src/main.rs](codex-rs/app-server/src/main.rs)
- [codex-rs/app-server/src/message_processor.rs](codex-rs/app-server/src/message_processor.rs)
- [codex-rs/app-server/src/transport.rs](codex-rs/app-server/src/transport.rs)
- [codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs](codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs)
- [codex-rs/app-server/tests/suite/v2/mod.rs](codex-rs/app-server/tests/suite/v2/mod.rs)
- [codex-rs/cli/Cargo.toml](codex-rs/cli/Cargo.toml)
- [codex-rs/cli/src/debug_sandbox.rs](codex-rs/cli/src/debug_sandbox.rs)
- [codex-rs/cli/src/lib.rs](codex-rs/cli/src/lib.rs)
- [codex-rs/cli/src/main.rs](codex-rs/cli/src/main.rs)
- [codex-rs/core/Cargo.toml](codex-rs/core/Cargo.toml)
- [codex-rs/core/src/lib.rs](codex-rs/core/src/lib.rs)
- [codex-rs/core/src/state/service.rs](codex-rs/core/src/state/service.rs)
- [codex-rs/exec/Cargo.toml](codex-rs/exec/Cargo.toml)
- [codex-rs/exec/src/event_processor.rs](codex-rs/exec/src/event_processor.rs)
- [codex-rs/exec/src/main.rs](codex-rs/exec/src/main.rs)
- [codex-rs/mcp-server/Cargo.toml](codex-rs/mcp-server/Cargo.toml)
- [codex-rs/mcp-server/src/main.rs](codex-rs/mcp-server/src/main.rs)
- [codex-rs/tui/Cargo.toml](codex-rs/tui/Cargo.toml)
- [codex-rs/tui/src/lib.rs](codex-rs/tui/src/lib.rs)
- [codex-rs/tui/src/main.rs](codex-rs/tui/src/main.rs)

</details>



The **App Server** is a long-running daemon architecture that provides a stable, cross-platform interface for Open Interpreter. It serves as the primary bridge between rich client interfaces (such as the VS Code extension or external SDKs) and the core Rust execution engine [codex-rs/app-server/README.md:3-3](). By abstracting thread management, tool execution, and sandboxing into a standardized protocol, it allows diverse clients to drive complex agentic workflows.

## System Architecture

The server is built around a central `MessageProcessor` which orchestrates multiple specialized APIs [codex-rs/app-server/src/message_processor.rs:102-128](). It manages the lifecycle of connections, dispatches JSON-RPC requests to the appropriate handlers, and routes asynchronous notifications back to clients.

### High-Level Component Relationship
The following diagram illustrates how the `MessageProcessor` connects the transport layer to the core logic.

"App Server Logic Flow"
```mermaid
graph TD
    subgraph "Transport Layer"
        STDIO["stdio_connection"]
        WS["websocket_acceptor"]
        UNIX["control_socket"]
    end

    subgraph "Message Processing Space"
        MP["MessageProcessor"]
        OUT["OutgoingMessageSender"]
        CS["ConnectionSessionState"]
    end

    subgraph "Request Processors"
        TRP["ThreadRequestProcessor"]
        TNP["TurnRequestProcessor"]
        ARP["AccountRequestProcessor"]
    end

    subgraph "Core Logic Space"
        TM["ThreadManager"]
        CM["ConfigManager"]
        AM["AuthManager"]
    end

    STDIO & WS & UNIX -->|"JSON-RPC Request"| MP
    MP --> CS
    MP --> TRP & TNP & ARP
    TRP --> TM
    ARP --> AM
    TM & AM --> OUT
    OUT -->|"ServerNotification"| STDIO & WS & UNIX
```
Sources: [codex-rs/app-server/src/message_processor.rs:102-144](), [codex-rs/app-server/src/message_processor.rs:131-144](), [codex-rs/app-server/src/transport.rs:1-20]()

## JSON-RPC 2.0 Protocol

The system communicates using a bidirectional JSON-RPC 2.0 protocol (with the `"jsonrpc":"2.0"` header often omitted on the wire) [codex-rs/app-server/README.md:20-22](). The protocol is strictly typed and versioned, supporting a robust handshake and complex streaming events.

*   **Initialize Handshake**: Clients must send an `initialize` request immediately upon connecting. The server returns metadata including `platformOs`, `codexHome`, and `userAgent` [codex-rs/app-server/README.md:83-85]().
*   **Request/Response**: Standard methods for thread lifecycle (`thread/start`, `thread/resume`, `thread/fork`) and turn management (`turn/start`, `turn/interrupt`) [codex-rs/app-server/README.md:76-81]().
*   **Notifications**: Asynchronous events such as `item/delta` for streaming text or `item/started` for tool execution progress [codex-rs/app-server/src/bespoke_event_handling.rs:34-81]().

For a full specification of methods and types, see **[App Server Protocol (v2 API)](#5.1)**.

## Transport and Message Processing

The server supports multiple transport layers to accommodate different deployment scenarios:
1.  **STDIO**: Default for local CLI-spawned processes via `--stdio` [codex-rs/app-server/README.md:26-26]().
2.  **Unix Domain Sockets**: Used for local control-plane communication via `unix://` [codex-rs/app-server/README.md:28-28]().
3.  **WebSockets**: Enables remote or browser-based client connections via `ws://` [codex-rs/app-server/README.md:27-27]().

"Natural Language to Code: Transport and Dispatch"
```mermaid
graph LR
    subgraph "Natural Language Concept"
        A["'Start a conversation'"]
        B["'Watch the output'"]
    end

    subgraph "Code Entity Space"
        A -->|"Method: thread/start"| CR["ClientRequest::ThreadStart"]
        B -->|"Notification: item/delta"| SN["ServerNotification::ItemAgentMessageDelta"]
        
        CR --> TRP_H["ThreadRequestProcessor::handle_thread_start"]
        TRP_H --> TM_S["ThreadManager::start_thread"]
    end
```
Sources: [codex-rs/app-server-protocol/src/protocol/common.rs:194-200](), [codex-rs/app-server/src/message_processor.rs:124-125](), [codex-rs/core/src/lib.rs:121-122]()

For details on how messages are framed and dispatched, see **[App Server Transport and Message Processing](#5.2)**.

## Daemon Lifecycle and Security

The app-server is designed to run as a persistent daemon. It manages its own lifecycle through health checks (`/readyz`, `/healthz`) and a graceful shutdown mechanism [codex-rs/app-server/README.md:31-35]().

Security is enforced through:
*   **Auth Refresh**: Handling ChatGPT OAuth tokens and refreshes via `chatgpt/auth/tokens/refresh` [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json:105-124]().
*   **Approval Workflow**: Complex approval requests for tool calls, file changes, and permissions [codex-rs/app-server/src/bespoke_event_handling.rs:18-48]().
*   **Sandboxing**: Integration with the core execution policies to restrict file system and network access per turn [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.v2.schemas.json:257-268]().

For more information on running the daemon and remote connectivity, see **[Daemon Lifecycle and Remote Mode](#5.3)**.

## Core Primitives

The protocol organizes interaction into three primary entities [codex-rs/app-server/README.md:64-71]():

| Primitive | Description | Code Entity |
| :--- | :--- | :--- |
| **Thread** | A conversation between a user and the agent. | `CodexThread` [codex-rs/core/src/lib.rs:28-28]() |
| **Turn** | One exchange, typically User input -> Agent output. | `Turn` [codex-rs/app-server/src/bespoke_event_handling.rs:72-72]() |
| **Item** | Individual units of output (text, tool calls, reasoning). | `ThreadItem` [codex-rs/app-server/src/bespoke_event_handling.rs:54-54]() |

Sources: [codex-rs/app-server/README.md:64-71](), [codex-rs/app-server/src/bespoke_event_handling.rs:54-82]()

---

