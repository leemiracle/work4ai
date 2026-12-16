<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/python-sdk · page 4 Transport Layer · fetched 2026-11-13 -->

# Transport Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcp/client/__main__.py](src/mcp/client/__main__.py)
- [src/mcp/client/sse.py](src/mcp/client/sse.py)
- [src/mcp/client/streamable_http.py](src/mcp/client/streamable_http.py)
- [src/mcp/server/sse.py](src/mcp/server/sse.py)
- [src/mcp/server/stdio.py](src/mcp/server/stdio.py)
- [src/mcp/server/streamable_http.py](src/mcp/server/streamable_http.py)
- [src/mcp/shared/memory.py](src/mcp/shared/memory.py)
- [tests/client/test_logging_callback.py](tests/client/test_logging_callback.py)
- [tests/shared/test_sse.py](tests/shared/test_sse.py)
- [tests/shared/test_streamable_http.py](tests/shared/test_streamable_http.py)

</details>



## Purpose and Scope

The transport layer provides the communication backbone for MCP, abstracting network protocols into a uniform interface based on memory object streams. This layer enables MCP clients and servers to exchange JSON-RPC messages over different communication channels (stdio, SSE, HTTP) without requiring protocol-aware code in the application layer.

This page covers the general transport architecture, memory stream abstraction, and the `SessionMessage` envelope format. For implementation details of specific transports, see:
- [STDIO Transport](#4.1) — Process-based communication via standard I/O.
- [SSE Transport](#4.2) — Server-Sent Events with asymmetric HTTP POST.
- [StreamableHTTP Transport](#4.3) — Bidirectional HTTP with resumability and session management.
- [Transport Security & Configuration](#4.4) — DNS rebinding protection and request validation.

For information about session management and message handling above the transport layer, see [Client & ClientSession API](#3.1) and [ServerSession Management](#6.2).

## Transport Abstraction Model

The transport layer uses **memory object streams** (primarily from the `anyio` library) to decouple message exchange from the underlying network protocol. All transports expose the same interface: a pair of streams for reading and writing `SessionMessage` objects.

### Memory Stream Architecture

```mermaid
graph TB
    subgraph "Application Space"
        APP["Application Logic<br/>(ClientSession / ServerSession)"]
    end
    
    subgraph "Transport Abstraction (Code Entities)"
        READ_STREAM["ContextReceiveStream[SessionMessage | Exception]<br/>(mcp.shared._context_streams)"]
        WRITE_STREAM["ContextSendStream[SessionMessage]<br/>(mcp.shared._context_streams)"]
        SESSION_MSG["SessionMessage<br/>(mcp.shared.message)"]
    end
    
    subgraph "Transport Implementations (Code Entities)"
        STDIO["stdio_client()<br/>stdio_server()"]
        SSE["sse_client()<br/>SseServerTransport"]
        HTTP["StreamableHTTPTransport<br/>StreamableHTTPServerTransport"]
    end
    
    subgraph "Physical Layer"
        STDIO_IO["stdin / stdout pipes"]
        SSE_NET["HTTP GET (SSE)<br/>HTTP POST (messages)"]
        HTTP_NET["HTTP POST (requests)<br/>HTTP GET (server messages)"]
    end
    
    APP --> READ_STREAM
    APP --> WRITE_STREAM
    
    READ_STREAM --> SESSION_MSG
    WRITE_STREAM --> SESSION_MSG
    
    SESSION_MSG --> STDIO
    SESSION_MSG --> SSE
    SESSION_MSG --> HTTP
    
    STDIO --> STDIO_IO
    SSE --> SSE_NET
    HTTP --> HTTP_NET
```

**Sources:** [src/mcp/client/sse.py:62-63](), [src/mcp/server/sse.py:138-139](), [src/mcp/client/streamable_http.py:35-36](), [src/mcp/server/stdio.py:181-182]()

### Stream Interface Contract

All transport implementations provide a consistent stream interface, typically created via `create_context_streams`:

| Stream | Type | Direction | Contents |
|--------|------|-----------|----------|
| **read_stream** | `ContextReceiveStream[SessionMessage \| Exception]` | Incoming | Messages received from remote peer, or exceptions (validation/network) |
| **write_stream** | `ContextSendStream[SessionMessage]` | Outgoing | Messages to send to remote peer |

The application layer (sessions) reads from `read_stream` and writes to `write_stream`. The transport implementation handles serialization, network I/O, and error recovery.

**Sources:** [src/mcp/shared/_context_streams.py:1-20](), [src/mcp/server/stdio.py:181-182](), [src/mcp/client/sse.py:62-63]()

## SessionMessage Envelope

The `SessionMessage` class wraps JSON-RPC messages. This envelope format is consistent across all transports, ensuring that protocol-level concerns (like request context) can be attached without modifying the core message.

### SessionMessage Structure

```mermaid
graph LR
    SESSION["mcp.shared.message.SessionMessage"]
    MESSAGE["message: JSONRPCMessage"]
    METADATA["metadata: ClientMessageMetadata | ServerMessageMetadata?"]
    
    MESSAGE_TYPES["JSONRPCRequest<br/>JSONRPCResponse<br/>JSONRPCNotification<br/>JSONRPCError"]
    
    META_FIELDS["request_context<br/>(Starlette Request/Scope)"]
    
    SESSION --> MESSAGE
    SESSION --> METADATA
    MESSAGE --> MESSAGE_TYPES
    METADATA --> META_FIELDS
```

**Sources:** [src/mcp/shared/message.py:39-48](), [src/mcp/client/streamable_http.py:23-26]()

### Key Components

*   **JSONRPCMessage**: A Pydantic union type containing `JSONRPCRequest`, `JSONRPCResponse`, `JSONRPCError`, or `JSONRPCNotification`.
*   **Metadata**: `ServerMessageMetadata` is attached to incoming messages by server-side transports (like SSE). It can contain a `request_context` providing access to the underlying ASGI scope or HTTP request.

**Sources:** [src/mcp/shared/message.py:47-48](), [src/mcp/server/sse.py:59-61]()

## Transport Integration Points

### Client-Side Usage

Client transports are typically implemented as async context managers. For example, the `sse_client` and `stdio_client` yield a stream pair:

```python
# SSE client example
async with sse_client(url) as (read_stream, write_stream):
    async with ClientSession(read_stream, write_stream) as session:
        await session.initialize()
```

The transport manages the lifecycle of the connection, including `sse_reader` and `post_writer` tasks that bridge the network to the memory streams.

**Sources:** [src/mcp/client/sse.py:30-158](), [src/mcp/client/stdio.py:37-45]()

### Server-Side Usage

Server transports integrate with ASGI frameworks (like Starlette) or standard process pipes.

*   **SseServerTransport**: Provides `connect_sse` (for the GET stream) and `handle_post_message` (for client-to-server POSTs).
*   **stdio_server**: Uses `anyio.wrap_file` to wrap claimed `sys.stdin` and `sys.stdout` into async streams while isolating descriptors.
*   **StreamableHTTPServerTransport**: Handles JSON-RPC messages in HTTP POST requests with SSE streaming and resumability support via an `EventStore`.

**Sources:** [src/mcp/server/sse.py:64-73](), [src/mcp/server/stdio.py:162-180](), [src/mcp/server/streamable_http.py:142-147]()

## Choosing a Transport

| Transport | Use Case | Connection Model | Resumability |
|-----------|----------|------------------|--------------|
| **stdio** | Local tools, CLI, Claude Desktop | Process pipes (stdin/stdout) | No |
| **SSE** | Web dashboards, browser clients | Long-lived GET + POST | No |
| **StreamableHTTP** | Production APIs, microservices | HTTP POST + GET | Yes (Event Store) |

**stdio**: Best for local development and desktop integrations where the server is a subprocess. It uses descriptor isolation to prevent stray output from corrupting the wire.
**SSE**: A standard choice for server-to-client streaming in web environments, using an asymmetric GET/POST pattern.
**StreamableHTTP**: The recommended production transport. It uses `mcp-session-id` and `last-event-id` headers to support session resumption and reconnection logic.

**Sources:** [src/mcp/server/stdio.py:163-168](), [src/mcp/client/sse.py:31-39](), [src/mcp/client/streamable_http.py:89-106]()

## Transport-Agnostic Session Design

The `ClientSession` and `ServerSession` classes are designed to be transport-agnostic. They interact only with `read_stream` and `write_stream`.

```mermaid
graph TB
    subgraph "Protocol Layer (Agnostic)"
        CLIENT["ClientSession"]
        SERVER["ServerSession"]
        BASE["BaseSession"]
    end
    
    subgraph "Abstraction"
        STREAMS["MemoryObjectStreams<br/>(ContextSend/Receive)"]
    end
    
    subgraph "Implementations"
        STDIO["stdio"]
        SSE["sse"]
        HTTP["streamable_http"]
    end
    
    CLIENT --> BASE
    SERVER --> BASE
    BASE --> STREAMS
    STREAMS -.-> STDIO
    STREAMS -.-> SSE
    STREAMS -.-> HTTP
```

This separation ensures that transport-specific logic (like stdio's `_claim_fd` or SSE's endpoint announcement) does not leak into the protocol handling logic.

**Sources:** [src/mcp/server/stdio.py:106-118](), [src/mcp/client/sse.py:62-63](), [src/mcp/client/streamable_http.py:45-47]()

## Error Handling & Cleanup

Transports are responsible for propagating network and validation errors through the `read_stream`.

*   **Validation Errors**: If a transport receives malformed JSON, it validates the message using `jsonrpc_message_adapter` and sends any resulting `Exception` into the `read_stream`.
*   **Cleanup**: Transports use `try...finally` blocks to ensure that stream writers are closed (e.g., `read_stream_writer.aclose()`) and descriptors are restored (e.g., `_restore_fd`).

**Sources:** [src/mcp/client/sse.py:98-102](), [src/mcp/client/sse.py:116](), [src/mcp/server/stdio.py:94-103]()

## Next Steps

- [STDIO Transport](#4.1) — Local process communication.
- [SSE Transport](#4.2) — Server-Sent Events implementation.
- [StreamableHTTP Transport](#4.3) — Resumable production transport.
- [Transport Security & Configuration](#4.4) — Security settings and middleware.

---

