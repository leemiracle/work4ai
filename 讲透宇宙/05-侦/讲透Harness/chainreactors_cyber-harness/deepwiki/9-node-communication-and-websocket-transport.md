<!-- source: DeepWiki mcp.deepwiki.com · repo chainreactors/cyber-harness · page 9 Node Communication and WebSocket Transport · fetched 2026-11-13 -->

# Node Communication and WebSocket Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/aiscan/stdio.go](cmd/aiscan/stdio.go)
- [pkg/node/agent.go](pkg/node/agent.go)
- [pkg/node/connection.go](pkg/node/connection.go)
- [pkg/node/connection_error.go](pkg/node/connection_error.go)
- [pkg/node/connection_error_test.go](pkg/node/connection_error_test.go)
- [pkg/node/proto_connection.go](pkg/node/proto_connection.go)
- [pkg/node/proto_connection_test.go](pkg/node/proto_connection_test.go)
- [pkg/node/reload_test.go](pkg/node/reload_test.go)
- [pkg/node/tool/node.go](pkg/node/tool/node.go)

</details>



This page provides a high-level overview of how `aiscan` components, particularly remote tool nodes, communicate using WebSockets. It covers the core mechanisms for establishing and maintaining connections, data serialization, authentication, and error handling. Detailed explanations of specific protocols and integration examples are deferred to child pages.

## Remote Tool Node Subsystem

The `aiscan` platform supports remote execution of tools via a dedicated tool node subsystem. This allows `aiscan` agents to leverage capabilities provided by external processes or machines. The entry point for running a tool node is the `Run` function [pkg/node/tool/node.go:61-110]().

A `Config` struct [pkg/node/tool/node.go:38-55]() defines the configuration for a tool-only runner, including the server URL, authentication token, executor, and event buses. This configuration enables the tool node to connect to an `aiscan` hub and expose its capabilities.

For details, see [Tool Node and Agent Connection Protocol](#9.1).

Sources:
- [pkg/node/tool/node.go:38-110]()

## WebSocket Envelope Streaming

Communication between `aiscan` components, especially between a tool node and the `aiscan` hub, primarily occurs over WebSockets. Data is exchanged using `aop.Envelope` messages [pkg/node/proto_connection.go:119-120]().

The `aopws.Stream` [pkg/aopws/stream.go:20-20]() manages the WebSocket connection and handles sending and receiving `aop.Envelope` messages. It supports both binary protobuf and ProtoJSON text frames for serialization, configurable via `aopws.Options.Encoding` [pkg/node/tool/node.go:139-141]().

The `Send` method [pkg/aopws/stream.go:100-117]() marshals an `aop.Envelope` into either binary or JSON format and sends it over the WebSocket. Conversely, the `Recv` method [pkg/aopws/stream.go:82-97]() reads incoming messages and unmarshals them into `aop.Envelope` objects.

Sources:
- [pkg/node/proto_connection.go:119-120]()
- [pkg/aopws/stream.go:20-20]()
- [pkg/aopws/stream.go:82-97]()
- [pkg/aopws/stream.go:100-117]()
- [pkg/node/tool/node.go:139-141]()

### Serialization: Binary and ProtoJSON

The `aopws.Stream` [pkg/aopws/stream.go:20-20]() supports two serialization formats for `aop.Envelope` messages:
- **Binary Protobuf**: This is the default and more efficient format, used when `cfg.JSON` is `false` [pkg/node/tool/node.go:139-141]().
- **ProtoJSON**: This human-readable text format is used when `cfg.JSON` is `true` [pkg/node/tool/node.go:140-140]().

The choice of serialization is determined by the `JSON` field in `toolnode.Config` [pkg/node/tool/node.go:45-45]() and `aopws.Options.Encoding` [pkg/node/tool/node.go:139-141]().

Sources:
- [pkg/aopws/stream.go:20-20]()
- [pkg/node/tool/node.go:45-45]()
- [pkg/node/tool/node.go:139-141]()

## Authentication

Authentication for WebSocket connections is handled via an `Authorization` header containing a `Bearer` token [pkg/node/tool/node.go:127-129](). The `dialProtoWebSocket` function [pkg/node/proto_connection.go:35-67]() and `runConnection` [pkg/node/tool/node.go:119-130]() extract the access key from the `ServerURL` or use a provided `Token` [pkg/node/tool/node.go:124-126]() to construct this header during the WebSocket handshake.

If authentication fails, the server returns an HTTP 401 or 403 status code, which is captured and reported by `dialProtoWebSocket` [pkg/node/proto_connection.go:51-52]() and `describeConnectionFailure` [pkg/node/connection_error.go:29]().

Sources:
- [pkg/node/proto_connection.go:35-67]()
- [pkg/node/proto_connection.go:51-52]()
- [pkg/node/connection_error.go:29]()
- [pkg/node/tool/node.go:119-130]()
- [pkg/node/tool/node.go:124-129]()

## Reconnection with Exponential Backoff

To ensure robust communication, `aiscan` tool nodes implement an automatic reconnection mechanism with exponential backoff. The `connect` function [pkg/node/proto_connection.go:73-105]() and `toolnode.Run` [pkg/node/tool/node.go:90-109]() continuously attempt to establish a connection. If a connection is lost, it waits for a calculated `RetryDelay` [pkg/node/tool/node.go:113-116]() before retrying. The backoff is reset if a stable connection is maintained for a sufficient period [pkg/node/proto_connection.go:69-71]().

Sources:
- [pkg/node/proto_connection.go:69-71]()
- [pkg/node/proto_connection.go:73-105]()
- [pkg/node/tool/node.go:90-109]()
- [pkg/node/tool/node.go:113-116]()

## Heartbeats

WebSocket connections maintain liveness through a heartbeat mechanism. The `aopws.Stream` [pkg/aopws/stream.go:20-20]() sends periodic ping frames and expects pong responses. This helps detect and close stale connections, especially in the presence of network proxies or NAT devices that might have idle timeouts [pkg/node/proto_connection.go:25-26]().

The `websocketPingPeriod` [pkg/node/proto_connection.go:25-25]() and `websocketPongWait` [pkg/node/proto_connection.go:31-31]() constants define the intervals for these heartbeats.

Sources:
- [pkg/aopws/stream.go:20-20]()
- [pkg/node/proto_connection.go:25-26]()
- [pkg/node/proto_connection.go:25-25]()
- [pkg/node/proto_connection.go:31-31]()

## Namespace Multiplexing

The `aiscan` communication protocol utilizes `aop.NamespaceMux` [pkg/aop/namespacemux.go:20-20]() for routing messages to appropriate handlers based on their namespace. This allows different types of messages (e.g., core protocol, tool calls, file operations, PTY commands) to share a single WebSocket connection.

During the `serveAgentConnection` handshake [pkg/node/proto_connection.go:107-199](), various handlers are registered with the `NamespaceMux` for namespaces like `toolpb.ProtocolMessage` [pkg/node/proto_connection.go:167-169](), `filepb.ProtocolMessage` [pkg/node/proto_connection.go:170-179](), and `types.ReloadProtocolMessage` [pkg/node/proto_connection.go:180-189](). This ensures that incoming `aop.Envelope` messages are dispatched to the correct processing logic.

For details, see [Tool Node and Agent Connection Protocol](#9.1).

Sources:
- [pkg/aop/namespacemux.go:20-20]()
- [pkg/node/proto_connection.go:107-199]()
- [pkg/node/proto_connection.go:167-169]()
- [pkg/node/proto_connection.go:170-179]()
- [pkg/node/proto_connection.go:180-189]()

## Connection Error Diagnostics

The `aiscan` node communication layer provides detailed diagnostics for connection failures. The `describeConnectionFailure` function [pkg/node/connection_error.go:11-29]() analyzes various error types, including:
- TLS certificate verification failures [pkg/node/connection_error.go:16-19]()
- WebSocket handshake errors, such as authentication rejections (HTTP 401, 403) or missing endpoints (HTTP 404) [pkg/node/proto_connection.go:51-55]()
- WebSocket close errors from the peer [pkg/node/connection_error.go:21-27]()

These diagnostics help users understand and troubleshoot connection issues.

Sources:
- [pkg/node/connection_error.go:11-29]()
- [pkg/node/connection_error.go:16-19]()
- [pkg/node/connection_error.go:21-27]()
- [pkg/node/proto_connection.go:51-55]()

## High-Level Communication Flow

The following diagram illustrates the high-level communication flow between an `aiscan` hub and a remote tool node.

```mermaid
graph TD
    subgraph "AIScan Hub"
        Hub["AIScan Hub (Web Service)"]
        HubWS["WebSocket Endpoint (/api/aop/node/ws)"]
        HubMux["aop.NamespaceMux"]
        HubHandlers["Core, Tool, File, Exec, PTY Handlers"]
    end

    subgraph "Remote Tool Node"
        ToolNode["Tool Node (toolnode.Run)"]
        ToolNodeConfig[toolnode.Config]
        ConnectLoop[connect]
        DialProtoWS[dialProtoWebSocket]
        AOPWSStream[aopws.Stream]
        ServeAgentConnection[serveAgentConnection]
        NodeMux["aop.NamespaceMux"]
        NodeToolHandler[toolnode.CallHandler]
        NodeFileHandler[handleAgentFileMessage]
        NodeReloadHandler[handleAgentReloadMessage]
        CoreToolExecutor[coretool.Executor]
        CoreEventsStream[coreevents.Stream]
    end

    ToolNode -- Configures --> ToolNodeConfig
    ToolNodeConfig -- Initiates --> ConnectLoop
    ConnectLoop -- Dials WS --> DialProtoWS
    DialProtoWS -- Establishes --> AOPWSStream
    AOPWSStream -- Uses --> ServeAgentConnection
    ServeAgentConnection -- Registers Handlers --> NodeMux
    NodeMux -- Dispatches to --> NodeToolHandler
    NodeMux -- Dispatches to --> NodeFileHandler
    NodeMux -- Dispatches to --> NodeReloadHandler
    NodeToolHandler -- Executes --> CoreToolExecutor
    NodeToolHandler -- Publishes --> CoreEventsStream
    NodeFileHandler -- Handles --> CoreToolExecutor
    NodeReloadHandler -- Handles --> CoreToolExecutor

    HubWS -- Receives --> HubMux
    HubMux -- Dispatches to --> HubHandlers

    AOPWSStream -- Sends/Receives "aop.Envelope" --> HubWS
    HubWS -- Sends/Receives "aop.Envelope" --> AOPWSStream

    style Hub fill:#ace,stroke:#333,stroke-width:2px
    style ToolNode fill:#ace,stroke:#333,stroke-width:2px
    style HubWS fill:#f9f,stroke:#333,stroke-width:2px
    style AOPWSStream fill:#f9f,stroke:#333,stroke-width:2px
    style ConnectLoop fill:#f9f,stroke:#333,stroke-width:2px
    style DialProtoWS fill:#f9f,stroke:#333,stroke-width:2px
    style ServeAgentConnection fill:#f9f,stroke:#333,stroke-width:2px
    style HubMux fill:#f9f,stroke:#333,stroke-width:2px
    style NodeMux fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
- [pkg/node/tool/node.go:61-110]()
- [pkg/node/tool/node.go:38-55]()
- [pkg/node/proto_connection.go:73-105]()
- [pkg/node/proto_connection.go:35-67]()
- [pkg/aopws/stream.go:20-20]()
- [pkg/node/proto_connection.go:107-199]()
- [pkg/node/proto_connection.go:164-165]()
- [pkg/node/proto_connection.go:170-179]()
- [pkg/node/proto_connection.go:180-189]()
- [pkg/node/tool/node.go:199-200]()
- [pkg/node/connection.go:17-17]()

## External Client Integration

`aiscan` also supports integration with external clients using both AOP WebSocket and ConnectRPC protocols. This allows applications written in other languages (e.g., Kotlin, Python, TypeScript) to interact with the `aiscan` hub.

The `examples/` directory contains various integration examples:
- `examples/acp/server`: A headless server demonstrating the Application Control Protocol (ACP).
- `examples/acp/client`: A WebSocket client for ACP.
- `examples/acp/connectrpc`: A ConnectRPC client for ACP.
- `examples/rmcp`: A remote tool node runner.
- `examples/custom`: Demonstrates custom tool composition.
- `examples/session`: Shows an embedded session.

These examples showcase how external applications can generate protobuf schemas and implement the necessary WebSocket and RPC clients to communicate with `aiscan`. The `docs/integration.md` file provides further guidance for non-Go client generation.

For details, see [Integration Examples and External Clients](#9.2).

Sources:
- [docs/integration.md]()

---

