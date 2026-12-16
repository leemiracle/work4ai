<!-- source: DeepWiki mcp.deepwiki.com · repo SetsunaYukiOvO/x64dbg-mcp · page 3 Communication Layer · fetched 2026-11-16 -->

# Communication Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/communication/MCPHttpServer.cpp](src/communication/MCPHttpServer.cpp)
- [src/communication/MCPHttpServer.h](src/communication/MCPHttpServer.h)

</details>



The **Communication Layer** is the external-facing boundary of the x64dbg-mcp plugin. It provides the transport mechanisms necessary for Model Context Protocol (MCP) clients—such as AI agents (Claude Desktop), IDEs, or custom scripts—to interact with the debugger. This layer abstracts the underlying network protocols (HTTP/SSE or TCP) and translates incoming requests into a format understood by the internal [MethodDispatcher and JSON-RPC Pipeline](#2.2.1).

## Architecture Overview

The communication system is designed to support multiple concurrent transport methods. While the **HTTP/SSE** transport is the modern standard for MCP integration, a legacy **TCP** path is maintained for specialized low-level tooling. Both transports converge at the `MethodDispatcher`, ensuring that the business logic remains transport-agnostic.

### Communication Data Flow
The following diagram illustrates how external requests move from the network into the core plugin logic.

**Diagram: Request Transport Pipeline**
```mermaid
graph TD
    subgraph "External Space (MCP Clients)"
        ClientA["Claude Desktop (HTTP/SSE)"]
        ClientB["Python Script (TCP)"]
    end

    subgraph "Communication Layer (Code Entity Space)"
        HTTPServer["MCPHttpServer"]
        TCPServer["TCPServer"]
        ConnMgr["ConnectionManager"]
        
        HTTPServer -->|HandleMCPMethod| Dispatcher
        TCPServer -->|ProcessClientReceive| ConnMgr
        ConnMgr -->|Dispatch| Dispatcher
    end

    subgraph "Core Layer"
        Dispatcher["MethodDispatcher::Dispatch"]
    end

    ClientA -.->|POST /message| HTTPServer
    ClientB -.->|JSON-RPC over TCP| TCPServer
```
Sources: [src/communication/MCPHttpServer.h:23-32](), [src/communication/MCPHttpServer.cpp:74-75]()

## Transport Implementations

The plugin currently supports two primary communication channels:

### 1. HTTP and SSE (Server-Sent Events)
The `MCPHttpServer` is the primary interface for modern MCP clients. It implements a specialized HTTP server using WinSock that supports:
*   **Standard HTTP Endpoints**: Handles `POST /message` for incoming JSON-RPC requests [src/communication/MCPHttpServer.h:29-30]().
*   **SSE (Server-Sent Events)**: Provides a persistent `GET /sse` connection for streaming notifications and responses from the debugger to the client [src/communication/MCPHttpServer.h:29]().
*   **Concurrency**: Uses a task-based threading model (`m_clientTasks`) to handle multiple simultaneous connections without blocking the x64dbg UI thread [src/communication/MCPHttpServer.h:99-101]().

For detailed implementation specifics, see [HTTP and SSE Server (MCPHttpServer)](#3.1).

### 2. TCP and Connection Management
The `TCPServer` and `ConnectionManager` provide a raw socket interface. This path is optimized for performance and low-overhead communication:
*   **Connection Lifecycle**: Manages client lifetimes via `ClientContext` and `ClientId`.
*   **Framing**: Uses `MessageTransport` to handle the framing of JSON-RPC messages over a stream-oriented TCP connection.
*   **Broadcasting**: Supports broadcasting messages to all connected TCP clients simultaneously.

For details on the TCP stack, see [TCP Server and Connection Manager](#3.2).

## Bridging to Core Logic

Regardless of the transport used, all messages are eventually parsed into JSON-RPC 2.0 structures. The communication layer performs the following hand-off:

| Step | Component | Action |
| :--- | :--- | :--- |
| **Parsing** | `JSONRPCParser` | Converts raw buffers into `nlohmann::json` objects. |
| **Routing** | `MCPHttpServer::HandleMCPMethod` | Identifies if the method is a tool call, resource read, or prompt request. |
| **Dispatching** | `MethodDispatcher` | Executes the registered handler associated with the method name. |
| **Response** | `ResponseBuilder` | Wraps the handler output into a valid JSON-RPC response. |

**Diagram: Entity Association Map**
```mermaid
graph LR
    subgraph "Network Entities"
        Socket["SOCKET (WinSock2)"]
        HTTP["HTTP POST/GET"]
        SSE["SSE Stream"]
    end

    subgraph "Communication Classes"
        Server["MCPHttpServer"]
        Loop["ServerLoop()"]
        Handler["HandleHttpRequest()"]
    end

    subgraph "Dispatch Logic"
        Dispatcher["MethodDispatcher"]
        Registry["MCPToolRegistry"]
    end

    Socket --> Server
    Server --> Loop
    Loop --> Handler
    Handler -->|JSON-RPC| Dispatcher
    Dispatcher --> Registry
```
Sources: [src/communication/MCPHttpServer.cpp:58-75](), [src/communication/MCPHttpServer.h:58-74]()

## Security and Limits
To ensure debugger stability, the communication layer enforces several constraints:
*   **Payload Limits**: A maximum request size defined by `kMaxHttpRequestSize` (default 1MB) prevents memory exhaustion attacks [src/communication/MCPHttpServer.cpp:32]().
*   **Thread Safety**: Access to active client sockets and task lists is protected by `std::mutex` (e.g., `m_activeClientSocketsMutex`, `m_sseSendMutex`) [src/communication/MCPHttpServer.h:101-106]().
*   **Address Binding**: Supports binding to specific interfaces (e.g., `127.0.0.1`) to prevent unauthorized remote access [src/communication/MCPHttpServer.cpp:148-152]().

Sources: [src/communication/MCPHttpServer.cpp:31-32](), [src/communication/MCPHttpServer.h:95-110]()

---

