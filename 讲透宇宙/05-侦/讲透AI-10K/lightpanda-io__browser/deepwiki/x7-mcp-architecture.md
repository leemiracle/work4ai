<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · extra page MCP Architecture · fetched 2026-11-19 -->

# MCP Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/Conversation.zig](src/agent/Conversation.zig)
- [src/agent/ansi.zig](src/agent/ansi.zig)
- [src/agent/js_highlight.zig](src/agent/js_highlight.zig)
- [src/agent/md_term.zig](src/agent/md_term.zig)
- [src/agent/picker.zig](src/agent/picker.zig)
- [src/agent/prompt_assist.zig](src/agent/prompt_assist.zig)
- [src/agent/welcome.zig](src/agent/welcome.zig)
- [src/mcp/HttpServer.zig](src/mcp/HttpServer.zig)
- [src/mcp/Server.zig](src/mcp/Server.zig)
- [src/mcp/Transport.zig](src/mcp/Transport.zig)
- [src/mcp/protocol.zig](src/mcp/protocol.zig)
- [src/mcp/resources.zig](src/mcp/resources.zig)
- [src/mcp/router.zig](src/mcp/router.zig)

</details>



## Purpose and Scope

This document details the architecture of the Model Context Protocol (MCP) server within the Lightpanda browser project. MCP enables AI models and agents to interact programmatically with web pages via a standardized JSON-RPC 2.0 protocol, supporting operations such as navigation, content extraction, JavaScript execution, and session management.

The MCP server supports multiple transport mechanisms, including stdio and HTTP, and integrates tightly with the browser’s session lifecycle to provide context-aware command handling. This page explains the MCP server core components, the transport layers, the message routing and dispatch, JSON-RPC handling, and how browser sessions are incorporated.

For information on specific MCP tools and resources, see the related child pages.

Sources:  
[src/mcp/Server.zig:1-84](), [src/mcp/router.zig:1-106](), [src/mcp/protocol.zig:1-223](), [src/mcp/resources.zig:1-132](), [src/mcp/Transport.zig:1-84](), [src/mcp/HttpServer.zig:1-186]()

---

## 1. MCP Server Core

### 1.1 Server Structure and Lifecycle

The MCP server is encapsulated in the `Server` struct located in `src/mcp/Server.zig`. It manages a single "session" — effectively a browsing context backed by a `lp.ToolSession` — with direct access to the browser state and resources.

Key fields within `Server` include:

| Field              | Type               | Description                                                                         |
|--------------------|--------------------|-------------------------------------------------------------------------------------|
| `allocator`        | `std.mem.Allocator` | Memory allocator used throughout the server's lifetime.                            |
| `app`              | `*App`             | Reference to the application context.                                              |
| `active_session`   | `*lp.ToolSession`  | The active browsing session the server drives.                                     |
| `session_id`       | `[]const u8`       | Identifier of the session; `"default"` for stdio mode or a named session for HTTP. |
| `transport`        | `Transport`        | MCP JSON-RPC transport layer instance for serializing/deserializing messages.      |
| `directory`        | `?*HttpServer`     | Optional HTTP server directory (only set for HTTP transport).                      |

#### Initialization

`Server.init` prepares an MCP server bound to stdio and starts the single default session. `Server.initSession` supports named session instances, e.g., for HTTP clients.

During initialization:

- The `lp.ToolSession` wrapping the browser session is created and initialized.
- For default sessions, cookies may be loaded from disk via `lp.cookies.loadFromFile`.
- The MCP transport is initialized with the provided output writer.
- The server keeps track of session id and active session.

```mermaid
sequenceDiagram
    participant Caller as Client/Launcher
    participant Server as MCP.Server
    participant ToolSession as lp.ToolSession
    participant CookieJar as Cookie File

    Caller->>Server: initSession(allocator, app, writer, id)
    Server->>ToolSession: create & init
    alt default session
        ToolSession->>CookieJar: loadFromFile(cookie_path)
    end
    Server-->>Caller: *Server instance ready
```

#### Cleanup

On shutdown via `deinit`:

- For default sessions, cookies are saved back to disk.
- The tool session isolate is entered and deinitialized.
- Allocations for session and server are freed.
- The transport is deinitialized.

Sources:  
[src/mcp/Server.zig:38-99]()

---

## 2. Transport Layer

The MCP server supports transports that handle serializing and sending JSON-RPC messages, and receiving requests.

### 2.1 Stdio Transport

The default transport drives MCP communication over stdio (standard input/output):

- Buffered line-delimited JSON messages are read from stdin.
- Output writer streams the JSON-RPC 2.0 responses.
- `Transport` encapsulates a mutex-guarded `std.io.Writer.Allocating` buffer that serializes responses atomically to avoid interleaving on concurrent writes.

Key methods in `Transport` include:

- `sendResult(id, result)`: Sends a JSON-RPC response with a result.
- `sendError(id, code, msg)`: Sends an error response.
- `retarget(writer)`: Redirects output to a different writer (used by HTTP transport).

Output serialization is always mutex-guarded to maintain thread safety.

Sources:  
[src/mcp/Transport.zig:19-84]()

### 2.2 HTTP Transport

The HTTP transport (`HttpServer.zig`) allows multiple clients to interact with a single process, each with its own browsing session:

- Each HTTP client associates with a session identified by `Mcp-Session-Id` HTTP header.
- Unknown session IDs cause the server to spawn a new session.
- Each session runs in its own worker thread with an isolated V8 environment.
- HTTP connections and requests are queued as `Job`s and handed off to the worker owning that session.
- The HTTP transport retargets the MCP `Transport` output to a buffer per HTTP request, then streams the buffered response over the HTTP connection.

This transport multiplexes concurrent clients across multi-threaded session workers, each with fully independent browser contexts.

Sources:  
[src/mcp/HttpServer.zig:19-186]()

---

## 3. Message Routing and Handling

### 3.1 Router

The core message dispatcher (`router.zig`) is generic over a server type and handles JSON-RPC message parsing and dispatch:

- Uses `std.json.parseFromSliceLeaky` to parse incoming JSON messages into `protocol.Request` structs.
- Maintains a `method_map` mapping method names (strings) to enum values.
- Dispatches requests by invoking server methods (`handleInitialize`, `handleToolList`, `handleToolCall`, etc.).
- Supports optional resource-related methods (`handleResourceList`, `handleResourceRead`).
- Handles JSON-RPC errors: parse errors, unknown methods, and sending standard error responses.
- Non-blocking poll loop with wakeups to interleave pumping the browser session.

```mermaid
graph TB
    Router["router.handleMessage"]
    MethodMap["method_map (StaticStringMap)"]

    Router -->|"method_map.get(req.method)"| MethodMap

    MethodMap -->| "initialize" | HandleInit["server.handleInitialize"]
    MethodMap -->| "ping" | HandlePing["handlePing"]
    MethodMap -->| "tools/list" | ToolList["tools.handleList"]
    MethodMap -->| "tools/call" | ToolCall["tools.handleCall"]
    MethodMap -->| "resources/list" | ResourceList["resources.handleList"]
    MethodMap -->| "resources/read" | ResourceRead["resources.handleRead"]
```

Sources:  
[src/mcp/router.zig:6-107]()

### 3.2 MCP Server Message Handling

The `Server` implements handlers for major MCP requests:

- `handleInitialize`: Negotiates protocol version, reports capabilities and server info, records telemetry on client name.
- `handleToolList`: Returns the list of available tools by delegating to `tools.handleList`.
- `handleToolCall`: Executes tool requests, enters the browser isolate before dispatch to allow script execution.
- `handleResourceList`/`handleResourceRead`: Enumerate and read accessible page resources.

These handlers coordinate with the active `ToolSession`, carefully entering and exiting the V8 isolate context to run JavaScript or browser operations safely.

Sources:  
[src/mcp/Server.zig:110-161]()

---

## 4. Protocol Layer and JSON-RPC Schema

The MCP protocol defines the JSON-RPC 2.0 message structures and domain-specific types in `protocol.zig`.

### 4.1 JSON-RPC Messages

| Type                | Description                                                       |
|---------------------|-------------------------------------------------------------------|
| `Request`           | MCP request payload including `id`, `method`, and optional `params` |
| `Response`          | MCP response with `id` and either `result` or `error`             |
| `Error`             | Standard JSON-RPC error object with `code`, `message`, and optional `data` |

### 4.2 MCP-specific Types

- `Version`: Supported protocol versions and version negotiation logic.
- `InitializeParams` and `InitializeResult`: Initialization handshake parameters and response.
- `Tool`: Describes tools with metadata, input/output JSON schemas, and optional annotations.
- `Resource`: Describes resources exposed via URIs with metadata.
- Error codes conform to JSON-RPC standard and add application-specific values like `FrameNotLoaded`.

Sources:  
[src/mcp/protocol.zig:3-223]()

---

## 5. Resource Handling and Streaming

MCP exposes page content through resources that clients can request and consume.

### 5.1 Resource List

Declared resource URIs include:

- `mcp://page/html`: The serialized HTML DOM of the current page.
- `mcp://page/markdown`: Token-efficient markdown representation of the current page.
- `mcp://skill/pandascript`: PandaScript scripting language support.

### 5.2 Resource Read Streaming

To handle potentially large page contents efficiently, the MCP server streams resource content:

- `handleRead` parses the URI requested in parameters.
- If the resource is a page content type, it fetches the current frame from the active `ToolSession`.
- Content is dumped dynamically using `lp.dump.root` (for HTML) or `lp.markdown.dump` (for markdown).
- Uses `protocol.JsonEscapingWriter` to serialize string content safely within JSON strings without massive buffering.

```mermaid
sequenceDiagram
    participant Client
    participant Server as MCP.Server.handleResourceRead
    participant Session as lp.ToolSession
    participant Frame as lp.Frame
    participant Dump as lp.dump / lp.markdown.dump
    participant JsonEscaper as protocol.JsonEscapingWriter

    Client->>Server: request resource read (URI)
    Server->>Session: currentFrame()
    Server->>Dump: dump document via escaped writer
    Dump->>JsonEscaper: write raw content safely escaped into JSON
    JsonEscaper-->>Server: streamed JSON string
    Server-->>Client: JSON-RPC result with streamed content
```

Source:  
[src/mcp/resources.zig:1-132](), [src/mcp/protocol.zig:183-211]()

---

## 6. MCP Server Data Flow Overview

```mermaid
flowchart TB
    subgraph Transport Layer
        direction TB
        Stdio["Stdio transport (Transport)"]
        Http["HTTP transport (HttpServer + Worker)"]
    end

    subgraph Server Layer
        direction TB
        Router["router.handleMessage()"]
        Server["mcp.Server"]
        Tools["tools.zig (tool handlers)"]
        Resources["resources.zig (resource handlers)"]
    end

    subgraph Browser Session
        direction TB
        ToolSession["lp.ToolSession"]
        Browser["lp.Browser"]
        Frame["lp.Frame (current page frame)"]
    end

    ClientApp["MCP Client / AI Model"]

    ClientApp -->|JSON-RPC request| Stdio
    ClientApp -->|HTTP request with Mcp-Session-Id| Http
    
    Stdio --> Router
    Http --> Router
    
    Router --> Server

    Server -->|Tool calls| Tools
    Server -->|Resource calls| Resources

    Server --> ToolSession
    ToolSession --> Browser --> Frame
```

---

## 7. Testing and Validation

The server includes synchronous integration tests:

- Smoke test exercising initialization over stdio streams.
- Router unit tests covering message parsing, dispatch, and error responses.

Sources:  
[src/mcp/Server.zig:163-181](), [src/mcp/router.zig:124-173]()

---

# Summary

The MCP server in Lightpanda is a modular JSON-RPC 2.0 protocol server implemented in Zig that integrates closely with the embedded browser architecture. Through stdio and HTTP transports, it facilitates AI-driven browser automation by exposing a rich toolset and page content resources. The server carefully manages concurrency, isolates V8 execution contexts, and streams large content efficiently, enabling robust interaction with complex web content.

Sources:  
[src/mcp/Server.zig](), [src/mcp/router.zig](), [src/mcp/protocol.zig](), [src/mcp/resources.zig](), [src/mcp/Transport.zig](), [src/mcp/HttpServer.zig]()

---

