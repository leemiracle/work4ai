<!-- source: DeepWiki mcp.deepwiki.com · repo lonng/nano · page 3 Session Management · fetched 2026-11-12 -->

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cluster/acceptor.go
- cluster/agent.go
- group.go
- mock/network_entity.go
- session/session.go

</details>



## Purpose and Overview

This document describes the session management system in Nano framework. A session represents a client connection and provides functionality for message passing, data storage, and user identification. Session management is a core component that enables communication between clients and the server while maintaining state.

For information about grouping sessions together for broadcast operations, see [Groups](#3.1).

## Core Concepts

The session management system is built around two primary abstractions:

1. **Session**: Represents a client connection with identity and state
2. **NetworkEntity**: Provides an abstraction for the underlying network connection

```mermaid
classDiagram
    class Session {
        -id int64
        -uid int64
        -lastTime int64
        -entity NetworkEntity
        -data map[string]interface{}
        -router *Router
        +ID() int64
        +UID() int64
        +Bind(uid int64) error
        +Push(route string, v interface{}) error
        +Response(v interface{}) error
        +RPC(route string, v interface{}) error
        +Set(key string, value interface{})
        +Value(key string) interface{}
        +Remove(key string)
        +Clear()
    }

    class NetworkEntity {
        <<interface>>
        +Push(route string, v interface{}) error
        +RPC(route string, v interface{}) error
        +Response(v interface{}) error
        +ResponseMid(mid uint64, v interface{}) error
        +LastMid() uint64
        +Close() error
        +RemoteAddr() net.Addr
    }

    Session --> NetworkEntity : uses
```

Sources: [session/session.go:33-42](), [session/session.go:49-61]()

### Session Structure

A Session instance contains:

- **id**: A globally unique identifier for the session
- **uid**: Optional user identifier bound to the session
- **lastTime**: Timestamp of the last heartbeat
- **entity**: The underlying NetworkEntity implementation
- **data**: Storage for session-specific data
- **router**: Session router for message routing

Sessions are created when a client connects to the server and are destroyed when the connection closes or times out.

Sources: [session/session.go:53-61]()

### NetworkEntity Implementations

The NetworkEntity interface abstracts the underlying network implementation. Nano provides several implementations:

```mermaid
classDiagram
    class NetworkEntity {
        <<interface>>
        +Push(route string, v interface{}) error
        +RPC(route string, v interface{}) error
        +Response(v interface{}) error
        +ResponseMid(mid uint64, v interface{}) error
        +LastMid() uint64
        +Close() error
        +RemoteAddr() net.Addr
    }

    class Agent {
        -session *Session
        -conn net.Conn
        -lastMid uint64
        -state int32
        -chDie chan struct{}
        -chSend chan pendingMessage
        -lastAt int64
        -decoder *codec.Decoder
        -pipeline pipeline.Pipeline
        +status() int32
        +setStatus(state int32)
        +write()
    }

    class Acceptor {
        -sid int64
        -gateClient clusterpb.MemberClient
        -session *Session
        -lastMid uint64
        -rpcHandler rpcHandler
        -gateAddr string
    }

    class MockNetworkEntity {
        -messages []message
        -responses []interface{}
        -msgmap map[uint64]interface{}
        -rpcCall []message
    }

    NetworkEntity <|.. Agent : implements
    NetworkEntity <|.. Acceptor : implements
    NetworkEntity <|.. MockNetworkEntity : implements
```

Sources: [cluster/agent.go:54-69](), [cluster/acceptor.go:13-20](), [mock/network_entity.go:42-49]()

- **Agent**: Used for direct client connections
- **Acceptor**: Used in a cluster setup for connections through a gate node
- **MockNetworkEntity**: Used for testing without actual network connections

## Session Lifecycle

```mermaid
stateDiagram-v2
    [*] --> "Created" : New(entity)
    "Created" --> "Authenticated" : Bind(uid)
    "Authenticated" --> "Data Storage" : Set(key, value)
    "Data Storage" --> "Communication" : Push/Response/RPC
    "Communication" --> "Data Storage" : Set/Value
    "Communication" --> "Closed" : Close()
    "Created" --> "Closed" : Close()
    "Authenticated" --> "Closed" : Close()
    "Data Storage" --> "Closed" : Close()
    "Closed" --> [*]
```

1. **Creation**: A session is created when a client connects, using `session.New(entity)`
2. **Authentication**: After successful authentication, a UID can be bound to the session using `Bind(uid)`
3. **Operation**: During its lifetime, the session can store data, send/receive messages
4. **Termination**: When the connection ends, the session is closed and resources are released

Sources: [session/session.go:65-73](), [session/session.go:121-129](), [session/session.go:133-135]()

## Session Operations

### Communication Methods

Sessions provide several methods for communicating with clients:

- **Push**: Sends a message to the client without expecting a response
- **Response**: Responds to the most recent request
- **ResponseMID**: Responds to a specific request by message ID
- **RPC**: Makes a remote procedure call

```mermaid
sequenceDiagram
    participant Client
    participant Session
    participant NetworkEntity
    participant Handler

    Client->>Session: Message
    Session->>Handler: Process message
    Handler->>Session: Call Push(route, data)
    Session->>NetworkEntity: Push(route, data)
    NetworkEntity->>Client: Send message

    Client->>Session: Request message
    Session->>Handler: Process request
    Handler->>Session: Call Response(data)
    Session->>NetworkEntity: Response(data)
    NetworkEntity->>Client: Send response
```

Sources: [session/session.go:85-104]()

### Data Management

Sessions provide a key-value store for maintaining client-specific state:

```mermaid
flowchart TD
    subgraph "Session"
        data["data map[string]interface{}"]
        Set["Set(key, value)"]
        Value["Value(key)"]
        Remove["Remove(key)"]
        Clear["Clear()"]
        
        Set --> data
        data --> Value
        Remove --> data
        Clear --> data
    end
```

The session data store supports various data types with type-specific getter methods:

| Method | Description | Return Type |
|--------|-------------|-------------|
| `Int(key)` | Get an integer value | `int` |
| `Int8(key)` | Get an 8-bit integer value | `int8` |
| `Int16(key)` | Get a 16-bit integer value | `int16` |
| `Int32(key)` | Get a 32-bit integer value | `int32` |
| `Int64(key)` | Get a 64-bit integer value | `int64` |
| `Uint(key)` | Get an unsigned integer value | `uint` |
| `Uint8(key)` | Get an 8-bit unsigned integer value | `uint8` |
| `Uint16(key)` | Get a 16-bit unsigned integer value | `uint16` |
| `Uint32(key)` | Get a 32-bit unsigned integer value | `uint32` |
| `Uint64(key)` | Get a 64-bit unsigned integer value | `uint64` |
| `Float32(key)` | Get a 32-bit floating-point value | `float32` |
| `Float64(key)` | Get a 64-bit floating-point value | `float64` |
| `String(key)` | Get a string value | `string` |
| `Value(key)` | Get a value of any type | `interface{}` |

Sources: [session/session.go:150-394]()

### User Identification

Sessions can be associated with a user through the UID binding:

```go
// Bind a user ID to the session
session.Bind(userID)

// Get the bound user ID
userID := session.UID()
```

The UID is stored atomically to ensure thread safety and can be used to identify and track users across sessions.

Sources: [session/session.go:112-129]()

## Sessions in a Cluster

In a clustered environment, sessions can exist in different forms based on the node type:

```mermaid
flowchart TD
    subgraph "Client"
        C["Client Application"]
    end

    subgraph "Gate Node"
        GS["Gate Service"]
        AS["Agent Session"]
    end

    subgraph "Backend Node"
        BS["Backend Service"]
        RS["Remote Session"]
    end

    C <--> GS
    GS <--> AS
    GS <--> BS
    BS <--> RS

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

1. **Direct Sessions (Agent)**:
   - Used on gate nodes that handle direct client connections
   - Implements NetworkEntity with a real network connection
   - Translates between network messages and session API calls

2. **Remote Sessions (Acceptor)**:
   - Used on backend nodes that don't have direct client connections
   - Implements NetworkEntity with gRPC calls to the gate node
   - Maintains the session abstraction even across node boundaries

This dual-implementation approach ensures that components using sessions don't need to know whether they're working with local or remote clients.

Sources: [cluster/agent.go:54-69](), [cluster/acceptor.go:13-20]()

## Thread Safety

The Session implementation includes several features to ensure thread safety:

1. **Read-Write Mutex**: Protects access to the session data store
2. **Atomic Operations**: Used for UID access and status management
3. **Channel-based Communication**: Used in the Agent implementation for thread-safe message passing

Example of thread safety in action:

```go
// Thread-safe data access
session.Set("key", value)  // Protected by lock
value := session.Value("key")  // Protected by read lock

// Thread-safe UID management
session.Bind(userID)  // Uses atomic.StoreInt64
uid := session.UID()  // Uses atomic.LoadInt64
```

Sources: [session/session.go:54](), [session/session.go:112-114](), [session/session.go:143-155]()

## Best Practices

For effective session management in Nano applications:

1. **Bind UIDs promptly**: Bind user IDs to sessions after authentication to enable user tracking
2. **Use the session data store**: Store session-specific state in the session rather than external stores when appropriate
3. **Implement session cleanup**: Use the `Clear()` method when sessions close to ensure resources are properly released
4. **Session groups**: For broadcasting messages to multiple users, use the Group system (see [Groups](#3.1))
5. **Consider session persistence**: For applications requiring reconnection support, implement state persistence using `session.State()` and `session.Restore()`

Sources: [session/session.go:396-409]()

## Performance Considerations

- Sessions are lightweight objects but can consume memory if they store large amounts of data
- Session operations are optimized for many concurrent sessions
- For high-load scenarios, consider grouping sessions and using broadcast/multicast operations
- The session `Remove()` method should be used to delete unused data and prevent memory leaks

Sources: [session/session.go:143-148]()

---

