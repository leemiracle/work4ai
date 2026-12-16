<!-- source: DeepWiki mcp.deepwiki.com · repo Frodo45127/rpfm · page 4 Server and IPC Layer · fetched 2026-11-16 -->

# Server and IPC Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpfm_ipc/Cargo.toml](rpfm_ipc/Cargo.toml)
- [rpfm_ipc/README.md](rpfm_ipc/README.md)
- [rpfm_ipc/src/helpers.rs](rpfm_ipc/src/helpers.rs)
- [rpfm_ipc/src/lib.rs](rpfm_ipc/src/lib.rs)
- [rpfm_ipc/src/messages.rs](rpfm_ipc/src/messages.rs)
- [rpfm_log/Cargo.toml](rpfm_log/Cargo.toml)
- [rpfm_log/src/lib.rs](rpfm_log/src/lib.rs)
- [rpfm_server/Cargo.toml](rpfm_server/Cargo.toml)
- [rpfm_server/src/background_thread.rs](rpfm_server/src/background_thread.rs)
- [rpfm_server/src/comms.rs](rpfm_server/src/comms.rs)
- [rpfm_server/src/main.rs](rpfm_server/src/main.rs)
- [rpfm_server/src/server_mcp.rs](rpfm_server/src/server_mcp.rs)
- [rpfm_server/src/server_websocket.rs](rpfm_server/src/server_websocket.rs)
- [rpfm_server/src/session.rs](rpfm_server/src/session.rs)
- [rpfm_server/src/settings.rs](rpfm_server/src/settings.rs)
- [rpfm_server/src/updater.rs](rpfm_server/src/updater.rs)
- [rpfm_ui/src/updater_ui/mod.rs](rpfm_ui/src/updater_ui/mod.rs)

</details>



The **Server and IPC Layer** defines the decoupled architecture of RPFM. Unlike traditional monolithic desktop applications, RPFM separates the graphical user interface (`rpfm_ui`) from the core logic via a client-server model. The backend, `rpfm_server`, handles heavy computations, file I/O, and state management, while `rpfm_ipc` defines the protocol used for communication over WebSockets or MCP.

### System Overview Diagram

This diagram illustrates the relationship between the UI, the Server, and the underlying library layers, identifying the primary communication channels.

```mermaid
graph TD
    subgraph "Frontend Space (rpfm_ui)"
        UI["rpfm_ui::app_ui"]
        WS_LOOP["rpfm_ui::communications::websocket_loop"]
    end

    subgraph "IPC Layer (rpfm_ipc)"
        MSG["Message&lt;T&gt;"]
        CMD["Command Enum"]
        RES["Response Enum"]
    end

    subgraph "Backend Space (rpfm_server)"
        WS_HAND["server_websocket::ws_handler"]
        SESS_MAN["session::SessionManager"]
        BACK_LOOP["background_thread::background_loop"]
        MCP["server_mcp::McpServer"]
    end

    subgraph "Core Logic"
        LIB["rpfm_lib"]
        EXT["rpfm_extensions"]
    end

    UI <--> WS_LOOP
    WS_LOOP <-->|WebSocket / JSON| WS_HAND
    WS_HAND <--> SESS_MAN
    SESS_MAN <--> BACK_LOOP
    BACK_LOOP <--> LIB
    BACK_LOOP <--> EXT
    MCP <-->|HTTP / JSON| SESS_MAN
```
**Sources:** [rpfm_server/src/main.rs:103-107](), [rpfm_server/src/session.rs:112-117](), [rpfm_ipc/src/messages.rs:89-93]()

---

## 4.1 rpfm_server Architecture
The `rpfm_server` crate is an [Axum](https://github.com/tokio-rs/axum)-based web server that manages multiple user sessions. Each session is isolated, spawning its own `background_loop` in a dedicated thread to process commands without blocking other clients.

*   **Session Management**: The `SessionManager` tracks active `Session` objects, each identified by a `SessionId`. Sessions persist after disconnection based on a configurable timeout to allow for UI restarts or reconnections.
*   **Command Processing**: The `background_loop` is the heart of the server. It receives `Command` variants, executes the requested logic using `rpfm_lib` or `rpfm_extensions`, and sends back a `Response`.
*   **Logging**: Integration with `rpfm_log` provides structured logging and Sentry crash reporting, ensuring backend errors are captured even if the UI is unresponsive.

For details, see [rpfm_server Architecture](#4.1).

**Sources:** [rpfm_server/src/main.rs:88-90](), [rpfm_server/src/session.rs:41-48](), [rpfm_server/src/background_thread.rs:122-159]()

---

## 4.2 IPC Protocol (rpfm_ipc)
The `rpfm_ipc` crate defines the "language" spoken between the frontend and backend. It is designed to be lightweight and serializable via `serde`.

| Entity | Role |
| :--- | :--- |
| `Message<T>` | A wrapper containing a `u64` correlation ID and the payload. |
| `Command` | Enum of all possible requests (e.g., `OpenPack`, `DecodePackedFile`, `SavePack`). |
| `Response` | Enum of all possible outcomes (e.g., `Success`, `PackInfo`, `Error(String)`). |
| `DataSource` | Metadata identifying if a file comes from the PackFile, GameFiles, or ParentMods. |

The use of correlation IDs in `Message<T>` allows the UI to send multiple asynchronous requests and correctly match incoming responses to the specific UI component that requested them.

For details, see [IPC Protocol (rpfm_ipc)](#4.2).

**Sources:** [rpfm_ipc/src/messages.rs:89-120](), [rpfm_ipc/src/helpers.rs:178-195]()

---

## 4.3 MCP (Model Context Protocol) Interface
In addition to the standard WebSocket interface, `rpfm_server` implements the **Model Context Protocol (MCP)**. This allows the RPFM backend to act as a "tool provider" for external agents, such as AI assistants or custom scripts.

*   **Tool Exposure**: RPFM commands like `TsvImport`, `TsvExport`, and `GetTableDefinition` are exposed as MCP tools.
*   **Integration**: The server nests an `http_service` under the `/mcp` route, utilizing the `rmcp` crate to handle the protocol handshake and tool execution.
*   **Stateless Interaction**: While WebSockets are preferred for the high-frequency updates of the Desktop UI, the MCP interface provides a standardized way for third-party tools to inspect and modify PackFiles.

For details, see [MCP (Model Context Protocol) Interface](#4.3).

**Sources:** [rpfm_server/src/main.rs:106-107](), [rpfm_server/src/server_mcp.rs:105-110](), [rpfm_server/src/server_mcp.rs:136-153]()

---

### Protocol Flow Diagram

This diagram maps the natural language "Request/Response" flow to the specific code entities involved in a typical operation (e.g., opening a PackFile).

```mermaid
sequenceDiagram
    participant UI as rpfm_ui::AppUI
    participant WS as rpfm_server::server_websocket
    participant BL as rpfm_server::background_thread
    
    UI->>WS: Message { id: 101, data: Command::OpenPack(path) }
    WS->>BL: send(Command::OpenPack)
    Note over BL: background_loop processes<br/>using rpfm_lib::pack::Pack::read()
    BL-->>WS: Response::ContainerInfo(info)
    WS-->>UI: Message { id: 101, data: Response::ContainerInfo(info) }
```
**Sources:** [rpfm_server/src/background_thread.rs:158-160](), [rpfm_server/src/session.rs:182-189](), [rpfm_ipc/src/messages.rs:20-32]()

---

