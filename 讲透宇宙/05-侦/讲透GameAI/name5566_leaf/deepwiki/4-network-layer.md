<!-- source: DeepWiki mcp.deepwiki.com · repo name5566/leaf · page 4 Network Layer · fetched 2026-11-12 -->

# Network Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- network/agent.go
- network/tcp_client.go
- network/tcp_server.go
- network/ws_client.go
- network/ws_conn.go
- network/ws_server.go

</details>



The Network Layer in Leaf provides the foundation for client-server communication, supporting both TCP and WebSocket protocols for versatile connectivity options. This layer handles connection management, message encoding/decoding, and provides a clean abstraction through the Agent interface. The Network Layer is designed to be protocol-agnostic to application logic, allowing game servers to process client messages uniformly regardless of the connection type.

## Architecture Overview

The Network Layer consists of server components, client components, connection handlers, and message processors that work together to facilitate communication between game clients and the server.

```mermaid
classDiagram
    class Agent {
        <<interface>>
        +Run()
        +OnClose()
    }
    
    class TCPServer {
        +Addr string
        +MaxConnNum int
        +PendingWriteNum int
        +NewAgent func(*TCPConn) Agent
        +Start()
        +Close()
    }
    
    class WSServer {
        +Addr string
        +MaxConnNum int
        +PendingWriteNum int
        +MaxMsgLen uint32
        +HTTPTimeout time.Duration
        +NewAgent func(*WSConn) Agent
        +Start()
        +Close()
    }
    
    class TCPClient {
        +Addr string
        +ConnNum int
        +PendingWriteNum int
        +AutoReconnect bool
        +NewAgent func(*TCPConn) Agent
        +Start()
        +Close()
    }
    
    class WSClient {
        +Addr string
        +ConnNum int
        +PendingWriteNum int
        +AutoReconnect bool
        +NewAgent func(*WSConn) Agent
        +Start()
        +Close()
    }
    
    class TCPConn {
        +ReadMsg() ([]byte, error)
        +WriteMsg(...[]byte) error
        +LocalAddr() net.Addr
        +RemoteAddr() net.Addr
        +Close()
        +Destroy()
    }
    
    class WSConn {
        +ReadMsg() ([]byte, error)
        +WriteMsg(...[]byte) error
        +LocalAddr() net.Addr
        +RemoteAddr() net.Addr
        +Close()
        +Destroy()
    }
    
    class MsgParser {
        +SetMsgLen(lenMsgLen int, minMsgLen uint32, maxMsgLen uint32)
        +SetByteOrder(littleEndian bool)
        +Read(conn net.Conn) ([]byte, error)
        +Write(conn net.Conn, args ...[]byte) error
    }
    
    TCPServer --> TCPConn : creates
    WSServer --> WSConn : creates
    TCPClient --> TCPConn : creates
    WSClient --> WSConn : creates
    
    TCPConn --> Agent : utilized by
    WSConn --> Agent : utilized by
    
    TCPServer --> MsgParser : uses
    TCPClient --> MsgParser : uses
    TCPConn --> MsgParser : uses
```

Sources: [network/agent.go](), [network/tcp_server.go](), [network/tcp_client.go](), [network/ws_server.go](), [network/ws_client.go](), [network/ws_conn.go]()

## Protocol Support

Leaf's Network Layer supports two primary protocols:

1. **TCP**: Traditional TCP connections for game clients
2. **WebSocket**: Web-based connections, ideal for HTML5 games and browser clients

Both protocols can be used simultaneously in a single Leaf server application, providing flexibility in client implementation choices.

```mermaid
flowchart LR
    Client1["Game Client\n(Native)"] <-->|"TCP\n(Binary Messages)"| TCPServer
    Client2["Web Client\n(Browser)"] <-->|"WebSocket\n(Binary Messages)"| WSServer
    
    subgraph "Leaf Server"
        TCPServer["TCPServer"]
        WSServer["WSServer"]
        ModuleSystem["Module System\n(Gate, Game, etc)"]
    end
    
    TCPServer --> ModuleSystem
    WSServer --> ModuleSystem
```

Sources: [TUTORIAL_ZH.md:251-282](), [TUTORIAL_EN.md:257-288]()

## TCP Implementation

The TCP implementation consists of server and client components:

### TCP Server

The `TCPServer` handles incoming TCP connections and manages active connections. 

Key features:
- Connection limiting
- Configurable pending write buffer size
- Customizable message format
- Graceful connection handling with exponential backoff for temporary errors

```mermaid
sequenceDiagram
    participant Client as Game Client
    participant Server as TCPServer
    participant Agent as Agent Implementation
    
    Client->>Server: Connect
    Server->>Server: Accept Connection
    Server->>Agent: Create Agent
    activate Agent
    
    loop Message Exchange
        Client->>Server: Send Message
        Server->>Agent: Forward Message
        Agent->>Agent: Process Message
        Agent->>Server: Send Response
        Server->>Client: Forward Response
    end
    
    Client->>Server: Disconnect
    Server->>Agent: Signal Closure
    Agent->>Agent: Cleanup
    deactivate Agent
```

Sources: [network/tcp_server.go]()

### TCP Client

The `TCPClient` establishes and maintains TCP connections to a remote server.

Key features:
- Multiple connection support
- Automatic reconnection
- Configurable connection parameters
- Connection pooling

Sources: [network/tcp_client.go]()

## WebSocket Implementation

The WebSocket implementation provides similar functionality to the TCP implementation but uses the WebSocket protocol:

### WebSocket Server

The `WSServer` handles incoming WebSocket connections through HTTP protocol upgrade.

Key features:
- HTTP-based handshake
- TLS/SSL support
- Connection limiting
- Configurable timeouts and message size limits

Sources: [network/ws_server.go]()

### WebSocket Client

The `WSClient` establishes and maintains WebSocket connections to a remote server.

Key features:
- Multiple connection support
- Automatic reconnection
- Configurable handshake timeout
- Connection pooling

Sources: [network/ws_client.go]()

## Connection Handling

### Connection Objects

Both `TCPConn` and `WSConn` provide a common interface for interacting with connections:

- `ReadMsg()`: Read a message from the connection
- `WriteMsg()`: Write one or more messages to the connection
- `Close()`: Gracefully close the connection
- `Destroy()`: Forcefully close the connection
- `LocalAddr()` and `RemoteAddr()`: Get connection addresses

### Agent Interface

The `Agent` interface defines the behavior for connection handlers:

```go
type Agent interface {
    Run()
    OnClose()
}
```

Game-specific code implements this interface to:
1. Process incoming messages
2. Manage session state
3. Handle cleanup when connections close

The Agent implementation is responsible for the application logic associated with a client connection.

Sources: [network/agent.go]()

## Message Processing

### Message Format

Messages in Leaf use a simple binary format with a length-prefixed structure:

```
--------------
| len | data |
--------------
```

- `len`: Length of the message data (typically 2 bytes)
- `data`: The actual message content, encoded using JSON or protobuf

### Message Parser

The `MsgParser` handles the serialization and deserialization of messages:

1. Configurable length field size
2. Minimum and maximum message size limits
3. Byte order selection (big-endian or little-endian)
4. Automatic message fragmentation and combination

This component ensures that messages are correctly framed and parsed regardless of the underlying protocol.

```mermaid
flowchart TD
    ReadOperation["Read Operation"] --> ReadLength["Read Message Length"]
    ReadLength --> ValidateLength["Validate Length"]
    ValidateLength --> ReadData["Read Message Data"]
    ReadData --> ReturnData["Return Complete Message"]
    
    WriteOperation["Write Operation"] --> CalculateLength["Calculate Total Length"]
    CalculateLength --> ValidateWriteLength["Validate Length"]
    ValidateWriteLength --> WriteLength["Write Length Field"]
    WriteLength --> WriteData["Write Message Data"]
```

Sources: [TUTORIAL_ZH.md:193-206](), [TUTORIAL_EN.md:199-212]()

## Connection Lifecycle

### Initialization and Startup

1. Server components (`TCPServer`/`WSServer`) are configured with connection parameters and an `Agent` factory function
2. `Start()` is called to begin listening for connections
3. When a client connects, a connection object (`TCPConn`/`WSConn`) is created
4. An `Agent` is created for the connection using the factory function
5. The `Agent.Run()` method is executed in a new goroutine

### Running State

1. The connection object reads incoming messages
2. Messages are parsed using the `MsgParser`
3. Parsed messages are processed by the `Agent`
4. The `Agent` may send responses using the connection's `WriteMsg()` method

### Termination

1. When a client disconnects or an error occurs, the connection is closed
2. Cleanup operations are performed on the connection
3. The `Agent.OnClose()` method is called for application-level cleanup
4. Connection resources are released

## Configuration Options

The Network Layer provides numerous configuration options to fine-tune behavior:

### Server Configuration

| Option | Description | Default | File Reference |
|--------|-------------|---------|----------------|
| `Addr` | Address to listen on (e.g., "127.0.0.1:3563") | Required | tcp_server.go, ws_server.go |
| `MaxConnNum` | Maximum number of concurrent connections | 100 | tcp_server.go:41-44, ws_server.go:85-88 |
| `PendingWriteNum` | Size of the write buffer for each connection | 100 | tcp_server.go:44-47, ws_server.go:89-92 |
| `LenMsgLen` | Number of bytes for the message length field | Variable | tcp_server.go:57 |
| `MinMsgLen` | Minimum allowed message length | Variable | tcp_server.go:57 |
| `MaxMsgLen` | Maximum allowed message length | 4096 (WS) | tcp_server.go:57, ws_server.go:93-96 |
| `LittleEndian` | Use little-endian byte order for message length | false | tcp_server.go:58 |
| `HTTPTimeout` | Timeout for HTTP operations (WebSocket only) | 10s | ws_server.go:97-100 |
| `CertFile` | TLS certificate file path (WebSocket only) | "" | ws_server.go:105-117 |
| `KeyFile` | TLS key file path (WebSocket only) | "" | ws_server.go:105-117 |

### Client Configuration

| Option | Description | Default | File Reference |
|--------|-------------|---------|----------------|
| `Addr` | Address to connect to | Required | tcp_client.go, ws_client.go |
| `ConnNum` | Number of connections to establish | 1 | tcp_client.go:43-46, ws_client.go:39-42 |
| `ConnectInterval` | Interval between reconnection attempts | 3s | tcp_client.go:47-50, ws_client.go:43-46 |
| `PendingWriteNum` | Size of the write buffer for each connection | 100 | tcp_client.go:51-54, ws_client.go:47-50 |
| `AutoReconnect` | Whether to automatically reconnect | Variable | tcp_client.go:114-117, ws_client.go:116-119 |
| `HandshakeTimeout` | Timeout for WebSocket handshake | 10s | ws_client.go:55-58 |

Sources: [network/tcp_server.go](), [network/tcp_client.go](), [network/ws_server.go](), [network/ws_client.go]()

## Integration with Gate Module

The Network Layer is typically used in conjunction with the Gate module, which serves as a bridge between network connections and game logic:

```mermaid
flowchart TD
    TCPServer["TCPServer"] --> GateAgent["Gate Agent"]
    WSServer["WSServer"] --> GateAgent
    
    subgraph "Gate Module"
        GateAgent --> MessageRouter["Message Router"]
    end
    
    subgraph "Game Modules"
        GameModule["Game Module"]
        LoginModule["Login Module"]
        OtherModules["Other Modules"]
    end
    
    MessageRouter --> GameModule
    MessageRouter --> LoginModule
    MessageRouter --> OtherModules
    
    GameModule --> MessageRouter
    LoginModule --> MessageRouter
    OtherModules --> MessageRouter
```

For more information about the Gate module and how it integrates with the Network Layer, see [Gate System](#5).

Sources: [TUTORIAL_ZH.md:284-290](), [TUTORIAL_EN.md:290-296]()

## Message Processor Interface

The Network Layer works with message processors that handle message serialization and deserialization. Leaf provides implementations for JSON and protobuf formats, but custom processors can be implemented as needed.

For more information about message processors, see [Message Processing System](#4.4).

Sources: [TUTORIAL_ZH.md:97-135](), [TUTORIAL_EN.md:103-141]()

---

