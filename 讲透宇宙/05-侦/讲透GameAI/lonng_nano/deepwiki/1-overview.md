<!-- source: DeepWiki mcp.deepwiki.com · repo lonng/nano · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/get_started.md
- go.mod
- go.sum
- interface.go

</details>



Nano is a lightweight, high-performance game server networking framework written in Go. It provides a component-based architecture and networking primitives designed to simplify the development of real-time multiplayer games and applications. The framework offers both standalone and distributed deployment options, making it suitable for projects of various scales.

For more detailed information about specific features, refer to the individual topic pages linked throughout this document.

## Purpose and Features

Nano was designed specifically for server-side applications such as:
- Real-time multiplayer games
- Social games
- Mobile games 
- Any application requiring low-latency, real-time communication

Key features include:
- Component-based architecture for modular code organization
- Session and group management for player connections
- Message processing pipeline with serialization support (JSON/Protobuf)
- Clustering capability for distributed deployments
- Scheduler system for handling timed tasks
- WebSocket/TCP support for client connections
- Route compression for optimizing network traffic

Sources: [README.md:12-19](), [interface.go:43-44]()

## Architecture Overview

Nano's architecture consists of two main parts: the core framework and the clustering system. The diagram below shows the high-level architecture:

```mermaid
graph TD
    Client[Client Application] <--> |WebSocket/TCP| Gate[Gate Node]
    
    subgraph "Nano Core Framework"
        Component["Component System"]
        Session["Session Management"]
        Group["Group Management"]
        Pipeline["Message Pipeline"]
        Scheduler["Scheduler & Timer"]
        Serializer["Serializer"]
    end
    
    subgraph "Cluster System"
        Master["Master Node"]
        Member["Member Node"]
        Gate
    end
    
    Master <--> |gRPC| Member
    Master <--> |gRPC| Gate
    Member <--> |gRPC| Member
    
    Component --> Handler["Handler Methods"]
    Session --> Group
    Pipeline --> Handler
    
    Scheduler --> Component
```

Sources: [interface.go:22-31](), [README.md:25-29]()

## Key Concepts

### Component System

Components are the building blocks of a Nano application. They act as containers for handlers and have defined lifecycle methods:

```mermaid
classDiagram
    class Component {
        +Init()
        +AfterInit()
        +BeforeShutdown()
        +Shutdown()
    }
    
    class Handler {
        +Method(session *Session, payload)
    }
    
    Component "1" *-- "n" Handler : Contains
    
    class NanoApplication {
    }
    
    NanoApplication *-- Component : Registers
```

Each component implements four lifecycle methods:
- `Init()` - Called during component initialization
- `AfterInit()` - Called after all components are initialized
- `BeforeShutdown()` - Called before the server begins shutting down
- `Shutdown()` - Called when the server is shutting down

Within components, handler methods process specific message types and operate on sessions.

Sources: [docs/get_started.md:34-50](), [docs/get_started.md:52-73]()

### Session Management

Sessions represent client connections and contain client context information. The session system:
- Maintains client connection state
- Provides methods for sending messages to clients
- Allows binding user IDs to sessions
- Supports storage of session-specific data

```mermaid
classDiagram
    class Session {
        +ID() int64
        +UID() int64
        +Bind(uid)
        +Push(route, data)
        +Response(data)
        +Set(key, value)
        +Value(key)
        +Close()
    }
    
    class Group {
        +Add(session)
        +Leave(session)
        +LeaveAll()
        +Broadcast(route, msg)
        +Members()
    }
    
    Group "1" o-- "n" Session : Contains
```

Sources: [docs/get_started.md:88-92](), [README.md:31-33]()

### Message Processing

Nano supports four types of message communication:

1. **Request** - Client sends a request to the server, expecting a response
2. **Response** - Server sends a response to a client request
3. **Notify** - Client sends a notification to the server (no response expected)
4. **Push** - Server actively pushes a message to the client

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Client->>Server: Request("Room.Join", data)
    Server->>Client: Response(result)
    
    Client->>Server: Notify("Game.Move", move)
    
    Server->>Client: Push("OnNewUser", userData)
```

Messages are routed based on a string identifier that follows the pattern "Component.Handler" (e.g., "Room.Message"). The Component portion identifies which component contains the handler, and the Handler portion identifies the specific method to be called.

Sources: [docs/get_started.md:99-104](), [README.md:31-35]()

## Deployment Modes

Nano supports two deployment modes:

### Standalone Mode

In standalone mode, a single Nano instance handles all client connections and game logic. This is suitable for smaller applications or development environments.

### Cluster Mode

For larger applications, Nano supports a distributed architecture with different node types:

```mermaid
graph TD
    Client1["Client"] -->|WebSocket/TCP| Gate1["Gate Node 1"]
    Client2["Client"] -->|WebSocket/TCP| Gate1
    Client3["Client"] -->|WebSocket/TCP| Gate2["Gate Node 2"]
    
    subgraph "Nano Cluster"
        Master["Master Node"]
        Gate1 -->|gRPC| Master
        Gate2 -->|gRPC| Master
        
        Backend1["Backend Node 1"] -->|gRPC| Master
        Backend2["Backend Node 2"] -->|gRPC| Master
        
        Gate1 <-->|gRPC| Backend1
        Gate1 <-->|gRPC| Backend2
        Gate2 <-->|gRPC| Backend1
        Gate2 <-->|gRPC| Backend2
    end
```

- **Master Node**: Maintains registry of all nodes in the cluster
- **Gate Node**: Handles client connections and forwards messages to appropriate backend nodes
- **Backend Node**: Contains game logic components that process messages

Sources: [README.md:37-43](), [interface.go:55-100]()

## Getting Started

To start using Nano, you need to:

1. Define your components and handlers
2. Register your components with Nano
3. Configure and start the server

For detailed information on how to implement your first Nano application, see [Key Concepts](#1.1) and the examples section at [Examples](#8).

Sources: [docs/get_started.md:106-207](), [README.md:64-68]()

## Version and Requirements

Nano requires Go 1.8 or later. The current version is 0.5.0.

Sources: [go.mod:1-3](), [interface.go:44](), [README.md:106]()

---

