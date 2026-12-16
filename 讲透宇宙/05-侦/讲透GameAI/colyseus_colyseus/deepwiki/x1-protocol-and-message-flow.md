<!-- source: DeepWiki mcp.deepwiki.com · repo colyseus/colyseus · extra page Protocol and Message Flow · fetched 2026-11-12 -->

# Protocol and Message Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG_0.17.md
- bundles/colyseus/test/Integration.test.ts
- bundles/colyseus/test/Room.test.ts
- bundles/colyseus/test/RoomIntegration.test.ts
- bundles/colyseus/test/RoomReconnection.test.ts
- bundles/colyseus/test/Server.test.ts
- bundles/colyseus/test/Stats.test.ts
- packages/core/src/Protocol.ts
- packages/core/src/utils/DevMode.ts
- packages/sdk/src/Room.ts
- packages/shared-types/src/Protocol.ts
- packages/transport/bun-websockets/src/WebSocketClient.ts
- packages/transport/bun-websockets/tsconfig.json
- packages/transport/uwebsockets-transport/src/uWebSocketClient.ts
- packages/transport/ws-transport/src/WebSocketClient.ts

</details>



This document explains the binary protocol used for communication between Colyseus clients and servers, the message types (opcodes) defined by the Protocol class, error codes, and how messages flow through the transport layer.

For information about Transport implementations (WebSocket, µWebSockets, etc.), see [Transport Implementations](#2.2.1). For details on state synchronization and delta compression, see [State Synchronization](#5).

---

## Overview

The Colyseus protocol defines a lightweight binary message format for efficient communication between clients and servers. The `Protocol` class provides constants for message type identifiers (opcodes), while the `ErrorCode` enum defines standardized error codes for client notification. All messages are prefixed with a single-byte opcode that identifies the message type, followed by the message payload.

**Sources:** [packages/core/src/index.ts:6]()

---

## Protocol Message Types

The `Protocol` class defines numeric constants that identify different message types. These opcodes are used as the first byte of every message sent over the transport layer.

### Core Message Types

| Message Type | Direction | Purpose |
|--------------|-----------|---------|
| `ROOM_STATE` | Server → Client | Full state synchronization (initial state on join) |
| `ROOM_STATE_PATCH` | Server → Client | Incremental state updates (delta patches) |
| `ROOM_DATA` | Bidirectional | Custom application messages with type/payload |
| `ROOM_DATA_BYTES` | Bidirectional | Custom raw binary messages |

### Connection Lifecycle Messages

The protocol includes additional message types for managing the connection lifecycle, authentication, and error handling. These are used internally by the framework during the join/leave/reconnect flows.

**Sources:** [packages/core/src/index.ts:6](), [packages/core/src/serializer/SchemaSerializerDebug.ts:62]()

---

## Message Format

### Binary Structure

All Colyseus messages follow this basic structure:

```
[opcode:1 byte][payload:N bytes]
```

- **opcode**: Single byte identifying the message type (from Protocol constants)
- **payload**: Variable-length data depending on message type

### State Message Format

State synchronization messages (`ROOM_STATE` and `ROOM_STATE_PATCH`) are encoded by the serializer:

```
[Protocol.ROOM_STATE_PATCH:1 byte][encoded state changes:N bytes]
```

The encoder sets the opcode before encoding:

```typescript
this.encoder.sharedBuffer[0] = Protocol.ROOM_STATE_PATCH;
```

**Sources:** [packages/core/src/serializer/SchemaSerializerDebug.ts:61-62]()

### Custom Message Format

Application-defined messages use `ROOM_DATA` with MessagePack encoding:

```
[Protocol.ROOM_DATA:1 byte][message type][msgpack payload]
```

Messages sent via `client.send(type, message)` are automatically wrapped with the protocol opcode and encoded with MessagePack.

**Sources:** [packages/core/src/Transport.ts:97-98]()

---

## Error Codes

The `ErrorCode` enum provides standardized error codes that can be sent to clients. These codes are used throughout the framework to communicate specific failure reasons.

### Matchmaking Error Codes

```mermaid
graph TB
    subgraph "ErrorCode Enum"
        MATCHMAKE_NO_HANDLER["MATCHMAKE_NO_HANDLER<br/>Invalid matchmaking method"]
        MATCHMAKE_UNHANDLED["MATCHMAKE_UNHANDLED<br/>Unhandled matchmaking error"]
    end
    
    subgraph "Usage in Controller"
        invokeMethod["matchMaker.controller.invokeMethod()"]
        checkMethod["Check if method in exposedMethods"]
        throwError["throw ServerError"]
    end
    
    invokeMethod --> checkMethod
    checkMethod -->|"method not exposed"| throwError
    throwError --> MATCHMAKE_NO_HANDLER
    
    checkMethod -->|"exception during execution"| throwError
    throwError --> MATCHMAKE_UNHANDLED
```

**Sources:** [packages/core/src/matchmaker/controller.ts:7](), [packages/core/src/matchmaker/controller.ts:54](), [packages/core/src/matchmaker/controller.ts:61]()

### Sending Errors to Clients

The `Client.error()` method sends error notifications to clients:

```typescript
client.error(e.code, e.message, () => client.leave());
```

This triggers the `onError` callback on the client-side SDK, allowing graceful error handling before disconnection.

**Sources:** [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:192]()

---

## Message Flow Patterns

### Client-to-Server Message Flow

```mermaid
sequenceDiagram
    participant C as "Client<br/>(WebSocket)"
    participant T as "Transport<br/>(uWebSocketsTransport)"
    participant W as "uWebSocketWrapper"
    participant R as "Room"
    
    Note over C,R: Incoming Message Flow
    
    C->>T: ArrayBuffer (binary message)
    Note over T: message callback<br/>[uWebSocketsTransport.ts:110]()
    
    T->>W: emit('message', Buffer)
    Note over W: EventEmitter
    
    W->>R: _onMessage(client, buffer)
    Note over R: Protocol opcode parsing<br/>Message handler dispatch
    
    alt Custom Message (ROOM_DATA)
        R->>R: onMessage handler
    else State Request
        R->>R: Internal state handling
    end
```

**Sources:** [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:110-113]()

### Server-to-Client Message Flow

```mermaid
sequenceDiagram
    participant R as "Room"
    participant C as "Client"
    participant W as "uWebSocketWrapper"
    participant T as "Transport<br/>(raw WebSocket)"
    participant Net as "Network"
    
    Note over R,Net: Outgoing Message Flow
    
    alt State Synchronization
        R->>R: Serializer.applyPatches()
        Note over R: Encode state changes<br/>Prefix with Protocol.ROOM_STATE_PATCH
        R->>C: client.raw(encodedChanges)
    else Custom Message
        R->>C: client.send(type, message)
        Note over C: Encode with MsgPack<br/>Prefix with Protocol.ROOM_DATA
    else Raw Bytes
        R->>C: client.sendBytes(type, bytes)
    end
    
    C->>W: raw(buffer, options, callback)
    Note over W: May queue if options.afterNextPatch
    
    W->>T: ws.send(buffer)
    T->>Net: Binary frame
```

**Sources:** [packages/core/src/Transport.ts:86-107](), [packages/core/src/serializer/SchemaSerializerDebug.ts:83-84]()

### HTTP Matchmaking Request Flow

```mermaid
sequenceDiagram
    participant C as "Client"
    participant T as "Transport<br/>(HTTP Handler)"
    participant Ctl as "matchMaker.controller"
    participant MM as "MatchMaker"
    participant R as "Room"
    
    Note over C,R: Matchmaking via HTTP POST
    
    C->>T: POST /matchmake/{method}/{roomName}
    Note over C: JSON body with options<br/>Authorization header
    
    T->>T: Parse URL & Headers
    Note over T: Extract method, roomName<br/>Get Bearer token<br/>[uWebSocketsTransport.ts:256-263]()
    
    T->>T: readJson(res, callback)
    Note over T: Read request body<br/>[uWebSocketsTransport.ts:306-345]()
    
    T->>Ctl: invokeMethod(method, roomName, options, authContext)
    Note over Ctl: Validate method in exposedMethods<br/>[controller.ts:47-63]()
    
    alt Invalid Method
        Ctl-->>T: throw ServerError(MATCHMAKE_NO_HANDLER)
        T->>T: writeError(res, error)
        T-->>C: 406 + JSON error
    else Valid Method
        Ctl->>MM: matchMaker[method](roomName, options, authContext)
        MM->>R: Create/Join Room
        R-->>MM: SeatReservation
        MM-->>Ctl: {roomId, sessionId, ...}
        Ctl-->>T: response object
        T-->>C: 200 + JSON response
    end
```

**Sources:** [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:243-303](), [packages/core/src/matchmaker/controller.ts:47-63](), [packages/core/src/Server.ts:339-402]()

---

## WebSocket Connection Establishment

After HTTP matchmaking returns room details, clients establish WebSocket connections with the assigned room:

```mermaid
sequenceDiagram
    participant C as "Client"
    participant T as "Transport<br/>(WebSocket Handler)"
    participant W as "uWebSocketWrapper"
    participant MM as "MatchMaker"
    participant R as "Room"
    
    Note over C,R: WebSocket Connection Phase
    
    C->>T: WebSocket Upgrade<br/>/roomId?sessionId=xxx&_authToken=yyy
    Note over T: upgrade callback<br/>[uWebSocketsTransport.ts:62-86]()
    
    T->>T: Parse Query Params & Headers
    Note over T: Extract sessionId, token<br/>Build AuthContext
    
    T->>T: res.upgrade(userData, ...)
    Note over T: userData contains:<br/>url, searchParams, context
    
    T->>T: open callback
    Note over T: [uWebSocketsTransport.ts:88-91]()
    
    T->>W: new uWebSocketWrapper(rawClient)
    T->>W: Store in clientWrappers WeakMap
    Note over T: [uWebSocketsTransport.ts:162-165]()
    
    T->>MM: matchMaker.getLocalRoomById(roomId)
    MM-->>T: Room instance
    
    alt Seat Reservation Valid
        T->>R: room._onJoin(client, authContext)
        R->>R: onAuth(client, options, authContext)
        R->>R: onJoin(client, options, auth)
        R->>C: Protocol.ROOM_STATE + full state
    else Seat Reservation Expired
        T->>C: client.error(code, message)
        T->>C: client.leave()
    end
```

**Sources:** [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:62-194]()

---

## Message Queuing and Ordering

### afterNextPatch Option

The `ISendOptions` interface provides an `afterNextPatch` flag that allows deferring message delivery until after the next state patch:

```typescript
interface ISendOptions {
  afterNextPatch?: boolean;
}
```

This ensures that custom messages are sent in the correct order relative to state updates, maintaining consistency on the client side.

**Sources:** [packages/core/src/Transport.ts:28-30](), [packages/core/src/Transport.ts:97]()

### Client Message Queue

The `ClientPrivate` interface reveals internal queuing mechanisms:

```typescript
interface ClientPrivate {
  _enqueuedMessages?: any[];
  _afterNextPatchQueue: Array<[string | Client, IArguments]>;
}
```

Messages marked with `afterNextPatch: true` are queued in `_afterNextPatchQueue` and flushed after the next state synchronization patch is sent.

**Sources:** [packages/core/src/Transport.ts:139-144]()

---

## CORS Headers and HTTP Matchmaking

The matchmaking controller defines default CORS headers for HTTP endpoints:

### Default CORS Configuration

```typescript
DEFAULT_CORS_HEADERS: {
  'Access-Control-Allow-Headers': 'Origin, X-Requested-With, Content-Type, Accept, Authorization',
  'Access-Control-Allow-Methods': 'OPTIONS, POST, GET',
  'Access-Control-Allow-Credentials': 'true',
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Max-Age': '2592000',
}
```

### Dynamic Origin Handling

The `getCorsHeaders()` method allows dynamic CORS configuration based on the request:

```typescript
getCorsHeaders(req: IncomingMessage): { [header: string]: string } {
  const origin = (req.headers && req.headers['origin']) || 
                 (req as any).getHeader && (req as any).getHeader('origin');
  return {
    ['Access-Control-Allow-Origin']: origin || "*",
  };
}
```

This enables origin-specific CORS policies while maintaining broad compatibility.

**Sources:** [packages/core/src/matchmaker/controller.ts:13-45]()

---

## Transport-Specific Protocol Handling

### µWebSockets.js Implementation

The `uWebSocketsTransport` demonstrates how protocol messages are handled at the transport layer:

#### Message Reception

```mermaid
graph TB
    subgraph "µWebSockets.js Event Handlers"
        upgrade["upgrade<br/>[62-86]()"]
        open["open<br/>[88-91]()"]
        message["message<br/>[110-113]()"]
        close["close<br/>[97-108]()"]
    end
    
    subgraph "Wrapper Layer"
        wrapper["uWebSocketWrapper"]
        emitMessage["emit('message', Buffer)"]
        emitClose["emit('close', code)"]
    end
    
    subgraph "Client Management"
        clients["clients: RawWebSocketClient[]"]
        wrappers["clientWrappers: WeakMap"]
    end
    
    upgrade --> open
    open --> onConnection["onConnection(rawClient)"]
    onConnection --> wrapper
    onConnection --> clients
    onConnection --> wrappers
    
    message --> emitMessage
    emitMessage --> wrapper
    
    close --> emitClose
    close --> removeClient["spliceOne(clients, index)"]
    close --> deleteWrapper["clientWrappers.delete(ws)"]
```

**Sources:** [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:59-115]()

#### Buffer Handling

Messages received as `ArrayBuffer` from µWebSockets.js are converted to Node.js `Buffer` objects:

```typescript
message: (ws: RawWebSocketClient, message: ArrayBuffer, isBinary: boolean) => {
  // emit 'message' on wrapper
  this.clientWrappers.get(ws)?.emit('message', Buffer.from(message));
}
```

This ensures compatibility with the rest of the Colyseus framework, which expects Buffer instances.

**Sources:** [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:110-113]()

---

## AuthContext and Protocol Flow

The `AuthContext` object carries authentication data through the protocol flow:

```typescript
type AuthContext = {
  token?: string,
  headers: http.IncomingHttpHeaders,
  ip: string | string[];
  req?: http.IncomingMessage;
};
```

### AuthContext Construction

During WebSocket upgrade, the transport builds an `AuthContext`:

```typescript
context: {
  token: searchParams._authToken ?? getBearerToken(req.getHeader('authorization')),
  headers,
  ip: headers['x-real-ip'] ?? headers['x-forwarded-for'] ?? 
      Buffer.from(res.getRemoteAddressAsText()).toString(),
}
```

This context is passed to `room._onJoin(client, authContext)` for authentication and authorization.

**Sources:** [packages/core/src/Transport.ts:19-26](), [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:75-79](), [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:186]()

---

## Latency Simulation

The protocol supports artificial latency injection for testing:

```typescript
public simulateLatency(milliseconds: number) {
  if (this._originalRawSend == null) {
    this._originalRawSend = uWebSocketClient.prototype.raw;
  }

  const originalRawSend = this._originalRawSend;
  uWebSocketClient.prototype.raw = milliseconds <= Number.EPSILON 
    ? originalRawSend 
    : function (...args: any[]) {
        let [buf, ...rest] = args;
        buf = Buffer.from(buf); // copy buffer
        setTimeout(() => originalRawSend.apply(this, [buf, ...rest]), milliseconds);
      };
}
```

This delays all outgoing messages by the specified number of milliseconds, allowing developers to test their game logic under poor network conditions.

**Sources:** [packages/transport/uwebsockets-transport/src/uWebSocketsTransport.ts:147-159](), [packages/core/src/Server.ts:275-298]()

---

## Summary

The Colyseus protocol provides:

1. **Lightweight binary format**: Single-byte opcode + variable payload
2. **Standardized message types**: State synchronization, custom messages, lifecycle events
3. **Error code system**: Consistent error reporting via `ErrorCode` enum
4. **Message ordering**: `afterNextPatch` option ensures correct sequencing
5. **Transport abstraction**: Protocol works across WebSocket, µWebSockets, TCP, etc.
6. **AuthContext flow**: Unified authentication data structure through HTTP and WebSocket phases

The protocol design prioritizes efficiency (binary encoding, delta patches) while maintaining simplicity (opcode + payload) and extensibility (custom message types).

---

