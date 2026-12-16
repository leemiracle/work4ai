<!-- source: DeepWiki mcp.deepwiki.com · repo colyseus/colyseus · extra page Transport Implementations · fetched 2026-11-12 -->

# WebSocket Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/transport/bun-websockets/package.json
- packages/transport/bun-websockets/src/BunWebSockets.ts
- packages/transport/bun-websockets/src/WebSocketClient.ts
- packages/transport/h3-transport/package.json
- packages/transport/h3-transport/src/H3Client.ts
- packages/transport/h3-transport/src/H3Transport.ts
- packages/transport/uwebsockets-transport/package.json
- packages/transport/uwebsockets-transport/src/uWebSocketClient.ts
- packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts
- packages/transport/ws-transport/package.json
- packages/transport/ws-transport/src/WebSocketClient.ts
- packages/transport/ws-transport/src/WebSocketTransport.ts

</details>



This page documents the various WebSocket transport implementations available for Colyseus, their characteristics, configuration options, and selection criteria. The transport layer is responsible for handling the WebSocket connections between clients and the Colyseus server. For information about the Transport abstraction itself, see [Transport Layer](#4).

## Transport Architecture

The Colyseus framework uses a modular approach to WebSocket implementations through its Transport abstraction. All WebSocket implementations inherit from the abstract `Transport` class, which defines the core interface for any transport implementation.

```mermaid
classDiagram
    class Transport {
        <<abstract>>
        +protocol?: string
        +server?: Server
        +listen(port, hostname, backlog, listeningListener): this
        +shutdown(): void
        +simulateLatency(milliseconds): void
    }
    
    class WebSocketTransport {
        +wss: WebSocketServer
        +pingInterval: NodeJS.Timeout
        +pingIntervalMS: number
        +pingMaxRetries: number
        +constructor(options: TransportOptions)
        +listen(port, hostname, backlog, listeningListener): this
        +shutdown(): void
        +simulateLatency(milliseconds): void
    }
    
    class uWebSocketsTransport {
        +app: uWebSockets.TemplatedApp
        +expressApp: Application
        +clients: RawWebSocketClient[]
        +clientWrappers: WeakMap
        +constructor(options: TransportOptions, appOptions: AppOptions)
        +listen(port, hostname, backlog, listeningListener): this
        +shutdown(): void
        +simulateLatency(milliseconds): void
    }
    
    class BunWebSockets {
        +expressApp: Application
        +clients: ServerWebSocket[]
        +clientWrappers: WeakMap
        +constructor(options: TransportOptions)
        +listen(port, hostname, backlog, listeningListener): this
        +shutdown(): void
        +simulateLatency(milliseconds): void
    }
    
    Transport <|-- WebSocketTransport
    Transport <|-- uWebSocketsTransport
    Transport <|-- BunWebSockets
```

Sources: [packages/core/src/Transport.ts:9-17](), [packages/transport/ws-transport/src/WebSocketTransport.ts:18-156](), [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:17-345](), [packages/transport/bun-websockets/src/BunWebSockets.ts:21-224]()

## Available WebSocket Implementations

Colyseus provides three official WebSocket transport implementations:

| Transport | Package | Based On | Description |
|-----------|---------|----------|-------------|
| Standard WebSocket | `@colyseus/ws-transport` | `ws` | Standard WebSocket implementation based on the popular `ws` npm package. Good balance of compatibility and performance. |
| µWebSockets | `@colyseus/uwebsockets-transport` | `uWebSockets.js` | High-performance WebSocket implementation based on µWebSockets.js, which is a C++ WebSocket library with Node.js bindings. |
| Bun WebSockets | `@colyseus/bun-websockets` | Bun's native WebSockets | WebSocket implementation for the Bun JavaScript runtime, utilizing Bun's built-in WebSocket server. |

Sources: [packages/transport/ws-transport/package.json:1-46](), [packages/transport/uwebsockets-transport/package.json:1-48](), [packages/transport/bun-websockets/package.json:1-44]()

## Client-Server Communication Flow

```mermaid
sequenceDiagram
    participant Client
    participant Transport as WebSocket Transport
    participant Room as Colyseus Room
    participant MatchMaker as MatchMaker
    
    Note over Transport: Each transport implementation follows this flow
    
    Client->>+Transport: WebSocket Connection
    Transport->>Transport: onConnection()
    Transport->>-Room: _onJoin(client, authContext)
    
    Client->>+Transport: WebSocket Message
    Transport->>-Room: _onMessage(client, message)
    
    Room->>+Transport: client.send()
    Transport->>-Client: WebSocket Message
    
    Client->>+Transport: WebSocket Close
    Transport->>Transport: Handle client disconnect
    Transport->>-Room: _onLeave(client)
    
    Note over Transport, Room: Each transport also handles matchmaking routes
    Client->>+Transport: HTTP POST /matchmake/*
    Transport->>MatchMaker: handleMatchMakeRequest()
    MatchMaker->>Transport: response
    Transport->>-Client: HTTP Response with match details
```

Sources: [packages/transport/ws-transport/src/WebSocketTransport.ts:113-154](), [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:159-193](), [packages/transport/bun-websockets/src/BunWebSockets.ts:112-148]()

## Standard WebSocket Transport

The standard WebSocket transport (`@colyseus/ws-transport`) provides a WebSocket implementation based on the popular `ws` npm package. It offers a good balance of compatibility and performance for most use cases.

### Configuration Options

The `WebSocketTransport` constructor accepts options that are passed to the underlying `WebSocketServer` from the `ws` package, along with some additional options:

```typescript
interface TransportOptions extends ServerOptions {
  pingInterval?: number;     // Interval in ms for checking client connection (default: 3000)
  pingMaxRetries?: number;   // Maximum number of pings before terminating connection (default: 2)
}
```

Key configuration options include:

| Option | Default | Description |
|--------|---------|-------------|
| `pingInterval` | 3000 | Interval in milliseconds for checking client connections |
| `pingMaxRetries` | 2 | Maximum number of unanswered pings before terminating a client connection |
| `server` | Created internally | HTTP server to attach the WebSocket server to |
| `maxPayload` | 4 * 1024 (4KB) | Maximum allowed message size in bytes |
| `perMessageDeflate` | false | Whether to enable per-message deflate compression |

### Example Usage

```typescript
import { Server } from "colyseus";
import { WebSocketTransport } from "@colyseus/ws-transport";

const server = new Server({
  transport: new WebSocketTransport({
    pingInterval: 5000,
    pingMaxRetries: 3,
    // Other ws options as needed
  })
});

server.listen(3000);
```

Sources: [packages/transport/ws-transport/src/WebSocketTransport.ts:13-16](), [packages/transport/ws-transport/src/WebSocketTransport.ts:27-66]()

## µWebSockets Transport

The µWebSockets transport (`@colyseus/uwebsockets-transport`) is a high-performance WebSocket implementation based on the `uWebSockets.js` library, which is a C++ WebSocket library with Node.js bindings. It offers significant performance improvements over the standard WebSocket implementation, especially for high-concurrency scenarios.

### Configuration Options

The `uWebSocketsTransport` constructor accepts two parameter objects:

1. `options`: Options for the WebSocket behavior
2. `appOptions`: Options for the uWebSockets.js app (including SSL configuration)

```typescript
type TransportOptions = Omit<uWebSockets.WebSocketBehavior<any>, 
  "upgrade" | "open" | "pong" | "close" | "message">;
```

Key configuration options include:

| Option | Default | Description |
|--------|---------|-------------|
| `maxBackpressure` | 1024 * 1024 | Maximum backpressure in bytes allowed |
| `compression` | `uWebSockets.DISABLED` | WebSocket compression setting |
| `maxPayloadLength` | 4 * 1024 (4KB) | Maximum allowed message size in bytes |
| `sendPingsAutomatically` | true | Whether to automatically send pings to clients |
| `cert_file_name` (in appOptions) | - | SSL certificate file path (for SSL mode) |
| `key_file_name` (in appOptions) | - | SSL key file path (for SSL mode) |

### Example Usage

```typescript
import { Server } from "colyseus";
import { uWebSocketsTransport } from "@colyseus/uwebsockets-transport";

const server = new Server({
  transport: new uWebSocketsTransport({
    maxPayloadLength: 16 * 1024,  // 16KB
    // Other WebSocket behavior options
  }, {
    // App options, including SSL if needed
    // cert_file_name: "cert.pem",
    // key_file_name: "key.pem"
  })
});

server.listen(3000);
```

Sources: [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:9-16](), [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:27-114]()

## Bun WebSockets Transport

The Bun WebSockets transport (`@colyseus/bun-websockets`) is designed specifically for the Bun JavaScript runtime. It leverages Bun's built-in WebSocket server implementation for optimal performance in the Bun environment.

### Configuration Options

The `BunWebSockets` constructor accepts a parameter object with WebSocket handler options:

```typescript
type TransportOptions = Partial<Omit<WebSocketHandler, 
  "message" | "open" | "drain" | "close" | "ping" | "pong">>;
```

### Example Usage

```typescript
import { Server } from "colyseus";
import { BunWebSockets } from "@colyseus/bun-websockets";

const server = new Server({
  transport: new BunWebSockets({
    // Bun WebSocket handler options
  })
});

server.listen(3000);
```

Sources: [packages/transport/bun-websockets/src/BunWebSockets.ts:14](), [packages/transport/bun-websockets/src/BunWebSockets.ts:27-61]()

## Transport Implementation Comparison

```mermaid
graph TB
    subgraph "Selection Criteria"
        Performance[Performance Requirements]
        Ecosystem[JavaScript Ecosystem]
        Features[Feature Requirements]
        SSL[SSL/TLS Requirements]
    end

    subgraph "WebSocket Implementations"
        WS["Standard WebSocket<br>(ws)"]
        UWS["µWebSockets<br>(uWebSockets.js)"]
        BUN["Bun WebSockets"]
    end

    Performance -->|"Medium"| WS
    Performance -->|"High"| UWS
    Performance -->|"High (Bun runtime)"| BUN
    
    Ecosystem -->|"Node.js"| WS
    Ecosystem -->|"Node.js"| UWS
    Ecosystem -->|"Bun runtime"| BUN
    
    Features -->|"Full HTTP server integration"| WS
    Features -->|"Low-level control"| UWS
    Features -->|"Bun platform integration"| BUN
    
    SSL -->|"Standard Node.js SSL"| WS
    SSL -->|"Custom SSL implementation"| UWS
    SSL -->|"Bun SSL support"| BUN
```

Sources: [packages/transport/ws-transport/src/WebSocketTransport.ts:18-156](), [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:17-345](), [packages/transport/bun-websockets/src/BunWebSockets.ts:21-224]()

## Transport Selection Guide

When choosing a WebSocket implementation for your Colyseus server, consider the following factors:

### Standard WebSocket Transport (`@colyseus/ws-transport`)

**Best for:**
- General-purpose applications with moderate concurrency
- Projects requiring broad compatibility with standard Node.js environments
- Scenarios where standard HTTP/HTTPS server integration is needed

**Advantages:**
- Well-established and stable implementation
- Simple integration with Express or other Node.js HTTP frameworks
- Straightforward debugging and familiar API

### µWebSockets Transport (`@colyseus/uwebsockets-transport`)

**Best for:**
- High-performance applications requiring support for many concurrent connections
- Production environments where memory usage and CPU efficiency are critical
- Games with many simultaneous players

**Advantages:**
- Significantly higher throughput and lower latency compared to standard WebSockets
- Reduced memory footprint (up to 5-10x lower memory usage)
- Better CPU efficiency for high-concurrency scenarios

**Limitations:**
- Different API for HTTP handling compared to standard Node.js
- May require adaptation of existing middleware or HTTP routes

### Bun WebSockets Transport (`@colyseus/bun-websockets`)

**Best for:**
- Applications running in the Bun JavaScript runtime
- Projects wanting to leverage Bun's performance characteristics

**Advantages:**
- Native integration with Bun's performance optimizations
- Simplified deployment in Bun environments

**Limitations:**
- Requires using the Bun runtime instead of Node.js
- Newer implementation with potentially fewer community resources

Sources: [packages/core/src/Server.ts:72-405](), [packages/transport/ws-transport/package.json:1-46](), [packages/transport/uwebsockets-transport/package.json:1-48](), [packages/transport/bun-websockets/package.json:1-44]()

## Common Transport Interface

Despite their differences, all WebSocket transports in Colyseus implement the same core interface defined by the abstract `Transport` class:

```typescript
abstract class Transport {
    public protocol?: string;
    public server?: net.Server | http.Server | https.Server;

    public abstract listen(port?: number, hostname?: string, backlog?: number, listeningListener?: Function): this;
    public abstract shutdown(): void;
    public abstract simulateLatency(milliseconds: number): void;
}
```

This consistent interface ensures that your application code doesn't need to change when switching between different WebSocket implementations. You only need to change the transport instantiation.

Sources: [packages/core/src/Transport.ts:9-17]()

## Connection Handling Flow

Each WebSocket transport follows a similar pattern for handling client connections:

1. Client connects via WebSocket to the server
2. Transport's `onConnection` method processes the connection
3. Client parameters are extracted (sessionId, roomId, etc.)
4. The transport finds the target room via the MatchMaker
5. A client instance specific to the transport is created
6. The client is joined to the room via `room._onJoin()`
7. Error handling is implemented to manage failed connections

Each transport also handles the matchmaking HTTP routes through their specific HTTP/request handling mechanism.

Sources: [packages/transport/ws-transport/src/WebSocketTransport.ts:113-154](), [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:159-193](), [packages/transport/bun-websockets/src/BunWebSockets.ts:112-148]()

## Latency Simulation

All transport implementations include a `simulateLatency` method that allows developers to simulate network latency during development and testing. This is particularly useful for testing how your game behaves under sub-optimal network conditions.

Example usage:

```typescript
// Add 200ms round-trip latency
server.simulateLatency(200);
```

This works regardless of which transport implementation you're using, as it's part of the core Transport interface.

Sources: [packages/core/src/Server.ts:276-298](), [packages/transport/ws-transport/src/WebSocketTransport.ts:79-92](), [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:145-157](), [packages/transport/bun-websockets/src/BunWebSockets.ts:99-110]()

## Conclusion

Colyseus provides flexible WebSocket transport options to accommodate different performance requirements and runtime environments. By understanding the characteristics of each implementation, you can select the most appropriate transport for your specific use case.

For most applications, the standard WebSocket transport (`@colyseus/ws-transport`) provides a good balance of compatibility and performance. For high-concurrency applications or production environments with many simultaneous connections, the µWebSockets transport (`@colyseus/uwebsockets-transport`) offers significant performance benefits. For applications running in the Bun runtime, the Bun WebSockets transport (`@colyseus/bun-websockets`) provides native integration with Bun's performance optimizations.

---

