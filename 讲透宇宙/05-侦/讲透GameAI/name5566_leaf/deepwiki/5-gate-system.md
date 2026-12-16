<!-- source: DeepWiki mcp.deepwiki.com · repo name5566/leaf · page 5 Gate System · fetched 2026-11-12 -->

# Gate System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- gate/agent.go
- gate/gate.go
- network/conn.go
- version.go

</details>



## Purpose and Scope

The Gate System in the Leaf framework serves as the entry point for all client communications, managing connections and routing messages between clients and game server modules. It handles both TCP and WebSocket protocols, providing a unified interface for message processing regardless of the underlying connection type.

This document explains the architecture and components of the Gate System, how it processes incoming and outgoing messages, and how it integrates with other modules in the Leaf framework. For information about message processors that handle serialization and deserialization of messages, see [Message Processing System](#4.4).

## Gate System Architecture

The Gate System consists of two main components:

1. **Gate Module**: Manages server configurations, creates TCP and WebSocket servers, and handles connection establishment
2. **Agent**: Represents a client connection and manages message flow between the client and server modules

```mermaid
graph TD
    subgraph "Client Side"
        Client1["Game Client (TCP)"]
        Client2["Game Client (WebSocket)"]
    end

    subgraph "Gate System"
        G["Gate Module"]
        G --> TCPServer["TCP Server"]
        G --> WSServer["WebSocket Server"]
        
        TCPServer --> TCPAgent["TCP Agent"]
        WSServer --> WSAgent["WebSocket Agent"]
        
        TCPAgent --> Processor["Message Processor"]
        WSAgent --> Processor
    end

    subgraph "Game Modules"
        GameModule["Game Module"]
        LoginModule["Login Module"]
        OtherModule["Other Modules"]
    end

    Client1 --> TCPServer
    Client2 --> WSServer
    
    Processor --> GameModule
    Processor --> LoginModule
    Processor --> OtherModule
```

Sources: [gate/gate.go:12-29](), [gate/gate.go:31-84]()

## Gate Configuration

The Gate module is highly configurable, allowing you to customize connection parameters, message handling, and protocol settings.

| Configuration Option | Type | Description |
|----------------------|------|-------------|
| MaxConnNum | int | Maximum number of client connections allowed |
| PendingWriteNum | int | Size of the pending write buffer for each connection |
| MaxMsgLen | uint32 | Maximum allowed message length in bytes |
| Processor | network.Processor | Message processor for serialization/deserialization and routing |
| AgentChanRPC | *chanrpc.Server | ChanRPC server for agent lifecycle events |
| WSAddr | string | WebSocket listening address (e.g., "127.0.0.1:3653") |
| HTTPTimeout | time.Duration | Timeout for HTTP connections in WebSocket |
| CertFile, KeyFile | string | SSL certificate files for secure WebSocket |
| TCPAddr | string | TCP listening address (e.g., "127.0.0.1:3563") |
| LenMsgLen | int | Byte size of message length field (default: 2) |
| LittleEndian | bool | Whether to use little endian for message length encoding |

Sources: [gate/gate.go:12-29]()

## Agent Interface

The Agent interface represents a client connection and provides methods for interacting with it. Each client connection is wrapped in an Agent object that manages the message flow between the client and server.

```mermaid
classDiagram
    class Agent {
        <<interface>>
        +WriteMsg(msg interface{})
        +LocalAddr() net.Addr
        +RemoteAddr() net.Addr
        +Close()
        +Destroy()
        +UserData() interface{}
        +SetUserData(data interface{})
    }

    class agent {
        -conn network.Conn
        -gate *Gate
        -userData interface{}
        +Run()
        +OnClose()
    }

    class Conn {
        <<interface>>
        +ReadMsg() ([]byte, error)
        +WriteMsg(args ...[]byte) error
        +LocalAddr() net.Addr
        +RemoteAddr() net.Addr
        +Close()
        +Destroy()
    }

    Agent <|.. agent : implements
    agent --> Conn : uses
```

Sources: [gate/agent.go:7-15](), [gate/gate.go:86-160](), [network/conn.go:7-14]()

## Connection Setup Process

When the Gate module starts, it initializes TCP and/or WebSocket servers based on the configuration. The connection setup process works as follows:

```mermaid
sequenceDiagram
    participant Client as Game Client
    participant Gate as Gate Module
    participant Server as TCP/WebSocket Server
    participant Agent as Agent
    participant Module as Game Module

    Gate->>Server: Start server
    Client->>Server: Connect
    Server->>Agent: Create agent for connection
    Agent->>Module: Call NewAgent ChanRPC
    Module-->>Agent: Initialize agent data
    Agent->>Agent: Start message loop
```

Sources: [gate/gate.go:31-84](), [gate/gate.go:42-48](), [gate/gate.go:60-66]()

## Message Processing Flow

The Agent handles the message processing flow between clients and server modules:

```mermaid
flowchart TD
    A["Client"] -->|"Send message"| B["Agent (Run method)"]
    B -->|"ReadMsg()"| C["Read raw message bytes"]
    C -->|"Processor.Unmarshal()"| D["Convert to message object"]
    D -->|"Processor.Route()"| E["Route to appropriate module"]
    E -->|"Process message"| F["Generate response"]
    F -->|"agent.WriteMsg()"| G["Marshal response"]
    G -->|"conn.WriteMsg()"| H["Send raw bytes"]
    H --> A
```

Sources: [gate/gate.go:92-113](), [gate/gate.go:124-136]()

## Agent Message Handling

The agent's `Run` method contains the main message handling loop:

1. Read raw message bytes from the connection
2. Unmarshal bytes into a structured message using the Processor
3. Route the message to the appropriate module handler
4. Continue until an error occurs (e.g., client disconnects)

When the loop exits, the `OnClose` method is called to notify modules that the agent is being closed.

The `WriteMsg` method handles sending messages back to the client:

1. Marshal the structured message into bytes using the Processor
2. Write the bytes to the connection

Sources: [gate/gate.go:92-113](), [gate/gate.go:115-122](), [gate/gate.go:124-136]()

## Integration with Other Modules

The Gate module integrates with other modules through the Channel RPC system. When a client connects or disconnects, the Gate module notifies other modules through ChanRPC calls:

- `NewAgent`: Called when a client connects, passing the Agent as an argument
- `CloseAgent`: Called when a client disconnects, passing the Agent as an argument

```mermaid
sequenceDiagram
    participant Client as Game Client
    participant Gate as Gate Module
    participant Agent as Agent
    participant Game as Game Module

    Client->>Gate: Connect
    Gate->>Agent: Create agent
    Agent->>Game: ChanRPC.Go("NewAgent", agent)
    
    Client->>Agent: Send message
    Agent->>Game: Route message
    Game-->>Agent: Send response
    Agent-->>Client: Forward response
    
    Client->>Gate: Disconnect
    Agent->>Game: ChanRPC.Call0("CloseAgent", agent)
```

Messages are routed to specific modules based on the message type. This routing is configured through the Processor when the server is initialized.

Sources: [gate/gate.go:42-48](), [gate/gate.go:60-66](), [gate/gate.go:115-122]()

## Gate Implementation

The core implementation of the Gate module is in the `Run` method, which starts the TCP and WebSocket servers and waits for a signal to shut down:

```mermaid
flowchart TD
    A["Gate.Run()"] --> B{"WSAddr configured?"}
    B -->|"Yes"| C["Create WSServer"]
    C --> D["Set WSServer parameters"]
    D --> E["Configure NewAgent callback"]
    
    B -->|"No"| F{"TCPAddr configured?"}
    F -->|"Yes"| G["Create TCPServer"]
    G --> H["Set TCPServer parameters"]
    H --> I["Configure NewAgent callback"]
    
    F -->|"No"| J["No servers to start"]
    
    E --> K{"Server(s) configured?"}
    I --> K
    
    K -->|"Yes"| L["Start servers"]
    L --> M["Wait for close signal"]
    M --> N["Close servers"]
    
    J --> O["Return immediately"]
```

Sources: [gate/gate.go:31-84]()

## Conclusion

The Gate System serves as the communication bridge between clients and the game server, handling connection management, message routing, and protocol abstraction. By supporting both TCP and WebSocket protocols, it enables the development of games for various platforms while providing a consistent interface for message processing.

The system's modular design allows for easy integration with other components of the Leaf framework, particularly through the Channel RPC mechanism that notifies modules about agent lifecycle events and the Processor that routes messages to appropriate handlers.

---

