<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/servers · extra page Transport Implementations · fetched 2026-11-16 -->

# Transport Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everything/resources/subscriptions.ts](src/everything/resources/subscriptions.ts)
- [src/everything/server/index.ts](src/everything/server/index.ts)
- [src/everything/server/logging.ts](src/everything/server/logging.ts)
- [src/everything/transports/sse.ts](src/everything/transports/sse.ts)
- [src/everything/transports/stdio.ts](src/everything/transports/stdio.ts)
- [src/everything/transports/streamableHttp.ts](src/everything/transports/streamableHttp.ts)

</details>



This document explains the three transport mechanisms implemented by the `everything` server: **stdio**, **SSE** (Server-Sent Events), and **Streamable HTTP**. These transports demonstrate different communication patterns for Model Context Protocol (MCP) interactions, ranging from simple process-based communication to sophisticated HTTP-based sessions with resumability.

## Overview

The `everything` server implements all three MCP transport mechanisms to serve as a comprehensive reference for protocol capabilities. Each transport provides different tradeoffs between complexity, deployment flexibility, and feature support:

| Transport | Protocol | Session Management | Resumability | Primary Use Case |
|-----------|----------|-------------------|--------------|------------------|
| **stdio** | Standard I/O streams | Single session lifecycle | No | Local process integration (e.g., Claude Desktop) |
| **SSE** | HTTP + Server-Sent Events | Multiple concurrent sessions | No | Web-based clients with bidirectional communication |
| **Streamable HTTP** | HTTP POST/GET/DELETE | Multiple sessions with event store | Yes | Production deployments requiring connection resilience |

The transport implementations share a common server factory `createServer()` defined in [src/everything/server/index.ts:35-118](). This factory returns an `McpServer` instance along with a `cleanup` function to handle session-scoped resource teardown.

**Sources:** [src/everything/server/index.ts:35-118](), [src/everything/transports/stdio.ts:1-33](), [src/everything/transports/sse.ts:1-77](), [src/everything/transports/streamableHttp.ts:1-204]()

## Server Factory and Lifecycle

The `createServer` function initializes the core MCP logic, including tool registration, resource handlers, and task management.

```mermaid
graph TD
    subgraph "Server Factory: createServer()"
        [Init] --> [Reg]
        [Reg] --> [Sub]
        [Sub] --> [OnInit]
        
        [Init] ["Initialize McpServer<br/>(name, version, capabilities)"]
        [Reg] ["Register Components:<br/>Tools, Resources, Prompts"]
        [Sub] ["setSubscriptionHandlers()"]
        [OnInit] ["server.server.oninitialized handler"]
    end

    subgraph "Cleanup Lifecycle"
        [StopLog] --> [StopRes]
        [StopRes] --> [TaskClean]
        
        [StopLog] ["stopSimulatedLogging(sessionId)"]
        [StopRes] ["stopSimulatedResourceUpdates(sessionId)"]
        [TaskClean] ["taskStore.cleanup()"]
    end

    [OnInit] -.->|"sessionId available"| [Sync]
    [OnInit] -.->|"register"| [Cond]
    
    [Sync] ["syncRoots(server, sessionId)"]
    [Cond] ["registerConditionalTools(server)"]
```
**Diagram: The `createServer` factory and its associated cleanup lifecycle**

- **Post-Initialization**: The `oninitialized` hook [src/everything/server/index.ts:94-104]() handles tasks that require client capability knowledge, such as `registerConditionalTools` [src/everything/server/index.ts:97]() and `syncRoots` [src/everything/server/index.103]().
- **Cleanup**: The `cleanup` function [src/everything/server/index.ts:109-117]() stops simulated logging [src/everything/server/logging.ts:75-82]() and resource updates [src/everything/resources/subscriptions.ts:164-168]() specifically for the provided `sessionId`. It also triggers `taskStore.cleanup()` to clear timers [src/everything/server/index.ts:114]().

**Sources:** [src/everything/server/index.ts:94-117](), [src/everything/server/logging.ts:75-82](), [src/everything/resources/subscriptions.ts:164-168]()

## stdio Transport

The **stdio** transport provides the simplest implementation, communicating through standard input/output streams. It is the primary transport for local integrations where the client launches the server as a child process.

```mermaid
sequenceDiagram
    participant Process as "OS Process"
    participant Main as "main()"
    participant Transport as "StdioServerTransport"
    participant Server as "McpServer (via createServer)"

    Process->>Main: Execute node stdio.js
    Main->>Transport: new StdioServerTransport()
    Main->>Server: createServer()
    Main->>Server: server.connect(transport)
    Process->>Main: SIGINT (Ctrl+C)
    Main->>Server: server.server.close()
    Main->>Server: cleanup()
    Main->>Process: exit(0)
```
**Diagram: Lifecycle of the stdio transport from process start to SIGINT**

Key implementation details:
- **Initialization**: Creates a `StdioServerTransport` [src/everything/transports/stdio.ts:16]() and connects it to the server instance [src/everything/transports/stdio.ts:20]().
- **Cleanup**: Uses `process.on("SIGINT", ...)` [src/everything/transports/stdio.ts:23-27]() to ensure the server is closed and resource intervals are cleared before the process exits.

**Sources:** [src/everything/transports/stdio.ts:15-33]()

## SSE Transport

The **SSE** transport implements bidirectional communication over HTTP. It uses Server-Sent Events for server-to-client notifications and standard POST requests for client-to-server messages.

### Session Management
The implementation uses a `Map<string, SSEServerTransport>` [src/everything/transports/sse.ts:20-23]() to track active client sessions, where the key is the `transport.sessionId`.

| Endpoint | Method | Role | Logic |
|----------|--------|------|-------|
| `/sse` | `GET` | Session Init | Creates `SSEServerTransport`, calls `server.connect()`, and stores in map [src/everything/transports/sse.ts:26-56](). |
| `/message`| `POST` | Message Inbound | Retrieves transport from map using `sessionId` query param and calls `handlePostMessage()` [src/everything/transports/sse.ts:59-71](). |

### Lifecycle
When a client disconnects, the `server.server.onclose` handler [src/everything/transports/sse.ts:49-54]() triggers:
1. Removal of the transport from the `transports` map [src/everything/transports/sse.ts:52]().
2. Invocation of the `cleanup(sessionId)` function to stop intervals [src/everything/transports/sse.ts:53]().

**Sources:** [src/everything/transports/sse.ts:19-71]()

## Streamable HTTP Transport

The **Streamable HTTP** transport is the most advanced implementation, featuring session resumability through an event store and a unified endpoint structure.

### Event Store and Resumability
It implements an `InMemoryEventStore` [src/everything/transports/streamableHttp.ts:11-37]() to persist events for specific streams.
- **storeEvent**: Assigns a `randomUUID` to each message and stores it [src/everything/transports/streamableHttp.ts:15-19]().
- **replayEventsAfter**: Replays missed messages if a client reconnects with a `last-event-id` header [src/everything/transports/streamableHttp.ts:21-36]().

### Unified Routing
Unlike the SSE transport, Streamable HTTP uses a single `/mcp` path with different HTTP methods:

```mermaid
graph LR
    subgraph "Streamable HTTP Endpoints"
        [POST] ["POST /mcp"]
        [GET] ["GET /mcp"]
        [DELETE] ["DELETE /mcp"]
    end

    subgraph "Code Entities"
        [SHT] ["StreamableHTTPServerTransport"]
        [ES] ["InMemoryEventStore"]
        [MAP] ["transports Map"]
    end

    [POST] -->|"New Session"| [SHT]
    [POST] -->|"Message"| [MAP]
    [GET] -->|"Establish SSE"| [MAP]
    [GET] -->|"Resumability"| [ES]
    [DELETE] -->|"Terminate"| [MAP]
```
**Diagram: Streamable HTTP routing mapped to internal code entities**

- **POST /mcp**: If no `mcp-session-id` header is present, it initializes a new `StreamableHTTPServerTransport` with an `onsessioninitialized` callback [src/everything/transports/streamableHttp.ts:71-85]().
- **GET /mcp**: Used to establish the SSE stream [src/everything/transports/streamableHttp.ts:137-162](). It checks for the `last-event-id` header [src/everything/transports/streamableHttp.ts:153]() to handle reconnection.
- **DELETE /mcp**: Explicitly terminates a session by calling `transport.handleRequest` with the DELETE method [src/everything/transports/streamableHttp.ts:165-198]().

**Sources:** [src/everything/transports/streamableHttp.ts:11-198]()

## Summary of Transport Classes

| Class | Source File | Responsibility |
|-------|-------------|----------------|
| `StdioServerTransport` | `@modelcontextprotocol/sdk/server/stdio.js` | Handles `stdin`/`stdout` JSON-RPC streams [src/everything/transports/stdio.ts:3](). |
| `SSEServerTransport` | `@modelcontextprotocol/sdk/server/sse.js` | Manages SSE connection and POST message delegation [src/everything/transports/sse.ts:1](). |
| `StreamableHTTPServerTransport` | `@modelcontextprotocol/sdk/server/streamableHttp.js` | Advanced HTTP transport with resumability support [src/everything/transports/streamableHttp.ts:2](). |
| `InMemoryEventStore` | [src/everything/transports/streamableHttp.ts:11]() | Stores and replays events for Streamable HTTP [src/everything/transports/streamableHttp.ts:11](). |

**Sources:** [src/everything/transports/stdio.ts:3-16](), [src/everything/transports/sse.ts:1-40](), [src/everything/transports/streamableHttp.ts:2-11]()

---

