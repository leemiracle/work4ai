# Page: Overview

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

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE
- README.md
- docs/communication_protocol_zh_CN.md
- docs/design_patterns.md
- docs/get_started.md
- docs/get_started_zh_CN.md
- docs/route_compression_zh_CN.md

</details>



This page introduces the fundamental concepts and terminology used throughout the Nano framework. Understanding these core concepts is essential for effectively developing applications with Nano. For information about the high-level architecture overview, see [Overview](#1).

## Component System

The foundation of Nano is its component-based architecture. Components serve as containers for handlers and business logic.

```mermaid
classDiagram
    class Component {
        +Init()
        +AfterInit()
        +BeforeShutdown()
        +Shutdown()
    }
    
    class Room {
        +component.Base
        +group *nano.Group
        +Join(session *Session, msg []byte) error
        +Message(session *Session, msg *UserMessage) error
    }
    
    class Handler {
        +Method(session *Session, payload)
    }
    
    Component <|-- Room : implements
    Component "1" *-- "n" Handler : contains
```

Components have a defined lifecycle with four callback methods:

| Method | Description |
|--------|-------------|
| `Init()` | Called when the component is first initialized |
| `AfterInit()` | Called after all components have been initialized |
| `BeforeShutdown()` | Called before the component begins shutdown |
| `Shutdown()` | Called when the component is being shut down |

To create a component, you can either implement these methods directly or embed the `component.Base` struct, which provides empty implementations of these methods.

Sources: [docs/get_started.md:32-50](), [docs/get_started_zh_CN.md:31-43]()

## Handlers and Routes

Handlers are methods within components that process client requests. They handle specific message types and operate on sessions.

```mermaid
graph TD
    subgraph "Message Routing"
        Client["Client"]
        Server["Server"]
        RoomComponent["Room Component"]
        JoinHandler["Join Handler"]
        MessageHandler["Message Handler"]
        
        Client -->|"Request: Room.Join"| Server
        Client -->|"Request: Room.Message"| Server
        Server -->|"Route to Room.Join"| RoomComponent
        Server -->|"Route to Room.Message"| RoomComponent
        RoomComponent -->|"Execute"| JoinHandler
        RoomComponent -->|"Execute"| MessageHandler
        JoinHandler -->|"Response"| Client
        MessageHandler -->|"Broadcast"| Client
    end
```

### Handler Signatures

Handlers in Nano can have two different signatures:

```
// Handler receiving unmarshalled data
func (c *Component) HandlerName(s *session.Session, payload *ProtocolStruct) error

// Handler receiving raw data
func (c *Component) HandlerName(s *session.Session, raw []byte) error
```

When a component is registered, all methods that match these signatures are automatically registered as handlers.

### Route Format

Routes identify specific service endpoints:

- For server-side handlers: `Component.Handler` (e.g., "Room.Join")
- For client-side callbacks: `onEventName` (e.g., "onMessage")

Sources: [docs/get_started.md:52-72](), [docs/get_started_zh_CN.md:45-65]()

## Session Management

Sessions represent client connections to the server and maintain client-specific data.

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
    
    class NetworkEntity {
        <<interface>>
        +Push(route, data)
        +Response(data)
        +Close()
    }
    
    Session --> NetworkEntity : has
```

### Session Properties and Methods

| Method | Description |
|--------|-------------|
| `ID()` | Returns the session ID |
| `UID()` | Returns the user ID bound to the session |
| `Bind(uid)` | Associates a user ID with the session |
| `Push(route, data)` | Sends a push message to the client |
| `Response(data)` | Sends a response to a client request |
| `Set(key, value)` | Stores a value in the session |
| `Value(key)` | Retrieves a value from the session |

Sessions are created when a client connects and are destroyed when the connection is closed. During their lifetime, they can be used to store user-specific data.

Sources: [docs/get_started.md:88-91](), [docs/get_started_zh_CN.md:77-80]()

## Group System

Groups are collections of sessions that enable efficient message broadcasting.

```mermaid
graph TD
    subgraph "Group Example from Chat Demo"
        RoomGroup["group: nano.Group (room)"]
        Session1["Session ID: 1"]
        Session2["Session ID: 2"]
        Session3["Session ID: 3"]
        
        RoomGroup -->|"Add(s)"| Session1
        RoomGroup -->|"Add(s)"| Session2
        RoomGroup -->|"Add(s)"| Session3
        RoomGroup -->|"Broadcast(onMessage, msg)"| Session1
        RoomGroup -->|"Broadcast(onMessage, msg)"| Session2
        RoomGroup -->|"Broadcast(onMessage, msg)"| Session3
    end
```

### Group Methods

| Method | Description |
|--------|-------------|
| `Add(session)` | Adds a session to the group |
| `Leave(session)` | Removes a session from the group |
| `LeaveAll()` | Removes all sessions from the group |
| `Broadcast(route, msg)` | Sends a message to all sessions in the group |
| `Multicast(route, msg, filter)` | Sends a message to sessions that match the filter |
| `Members()` | Returns all session IDs in the group |

Groups are particularly useful in chat applications, game rooms, or any scenario where you need to send messages to multiple clients.

Sources: [docs/get_started.md:93-97](), [docs/get_started_zh_CN.md:82-86]()

## Message Types

Nano supports four types of messages for communication between clients and servers:

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Client->>Server: Request (Room.Join)
    Note right of Server: Server processes Join request
    Server->>Client: Response (JoinResponse)
    
    Client->>Server: Notify (no response needed)
    Note right of Server: Server processes Notify
    
    Note right of Server: Server initiates Push
    Server->>Client: Push (onNewUser)
    
    Note right of Server: Server broadcasts to group
    Server->>Client: Broadcast Push (onMessage)
```

| Message Type | Direction | Description |
|--------------|-----------|-------------|
| Request | Client → Server | Requires a response from the server |
| Response | Server → Client | Answer to a client request |
| Notify | Client → Server | Doesn't require a response |
| Push | Server → Client | Proactive message from server |

Sources: [docs/get_started.md:99-104](), [docs/get_started_zh_CN.md:88-93]()

## Cluster System

Nano supports clustering for distributed deployments with different node types:

```mermaid
graph TD
    subgraph "Nano Cluster Architecture"
        Client["Client Application"]
        Master["Master Node"]
        Gate["Gate Node"]
        Member1["Member Node (Room Component)"]
        Member2["Member Node (Game Component)"]
        
        Client -->|"WebSocket/TCP"| Gate
        Gate -->|"gRPC Forward Request"| Member1
        Gate -->|"gRPC Forward Request"| Member2
        Member1 -->|"gRPC Push/Response"| Gate
        Member2 -->|"gRPC Push/Response"| Gate
        Master -->|"Register/Heartbeat"| Gate
        Master -->|"Register/Heartbeat"| Member1
        Master -->|"Register/Heartbeat"| Member2
        Gate -->|"WebSocket/TCP"| Client
    end
```

### Node Types

| Node Type | Role |
|-----------|------|
| Master Node | Maintains registry of all member nodes, handles node discovery |
| Gate Node | Accepts client connections, forwards requests to appropriate member nodes |
| Member Node | Contains components and business logic, processes requests |

Clustering allows Nano applications to scale horizontally, distributing load across multiple servers.

Sources: [README.md:37-43]()

## Message Pipeline

Messages in Nano flow through a pipeline for processing:

```mermaid
graph LR
    subgraph "Message Processing Pipeline"
        Receive["Receive Message"]
        Decode["Decode Packet"]
        Deserialize["Deserialize Message"]
        Route["Route to Handler"]
        Process["Process in Handler"]
        Response["Generate Response"]
        Serialize["Serialize Response"]
        Send["Send Response"]
        
        Receive --> Decode
        Decode --> Deserialize
        Deserialize --> Route
        Route --> Process
        Process --> Response
        Response --> Serialize
        Serialize --> Send
    end
```

The pipeline handles:
1. Message reception and decoding
2. Deserializing message content (JSON/Protobuf)
3. Routing to the appropriate handler
4. Handler execution
5. Response generation and serialization
6. Response transmission

Nano supports both JSON and Protocol Buffers serialization formats, which can be configured at startup.

Sources: [README.md:175-193]()

## Asynchronous Task Handling

Nano provides mechanisms for handling asynchronous tasks, such as database operations, while maintaining the main logical routine for processing:

```mermaid
sequenceDiagram
    participant Client
    participant Handler
    participant AsyncTask
    participant MainLogic
    
    Client->>Handler: Request
    Handler->>AsyncTask: Start async task
    AsyncTask->>AsyncTask: Perform slow operation
    Handler->>Client: Immediate response (if needed)
    AsyncTask->>MainLogic: nano.Invoke(callback)
    MainLogic->>Client: Push result
```

The `nano.Invoke()` function allows results from asynchronous operations to be handled in the main logical goroutine, ensuring thread safety when updating shared state or communicating with clients.

Sources: [README.md:47-61]()

## Communication Protocol

Nano uses a binary protocol consisting of two layers:

1. **Package Layer**: Handles connection handshake, heartbeat, and data transfer
2. **Message Layer**: Manages message types, route compression, and data serialization

```mermaid
graph TD
    subgraph "Protocol Layers"
        Client["Client"]
        PackageLayer["Package Layer"]
        MessageLayer["Message Layer"]
        Handler["Component Handler"]
        
        Client -->|"Binary Data"| PackageLayer
        PackageLayer -->|"Decoded Packet"| MessageLayer
        MessageLayer -->|"Routed Message"| Handler
        Handler -->|"Response"| MessageLayer
        MessageLayer -->|"Encoded Message"| PackageLayer
        PackageLayer -->|"Binary Data"| Client
    end
```

The protocol supports route compression to reduce network traffic by mapping route strings to small integers during transmission.

Sources: [docs/communication_protocol_zh_CN.md:3-11](), [docs/route_compression_zh_CN.md:5-38]()

These fundamental concepts form the core of the Nano framework. For more detailed information on specific topics, refer to the relevant sections in the documentation.

---

# Page: Component System

# Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- component/method.go
- component/options.go
- component/service.go
- docs/get_started.md
- group_test.go
- scheduler/scheduler.go
- scheduler/timer.go

</details>



The Component System is the architectural foundation of the Nano framework, providing a structured way to organize business logic through components and handlers. This page explains the core concepts, structure, and lifecycle of components, as well as how they interact with other parts of the Nano framework.

For information about the specific handlers and routes implementation, see [Handlers and Routes](#2.1). For information about how components work with sessions, see [Session Management](#3).

## Core Concepts

The Component System is built around two key abstractions:

1. **Components**: Container objects that bundle related functionality and maintain lifecycle hooks
2. **Handlers**: Methods within components that process incoming messages from clients

Components form the building blocks of a Nano application, providing a modular approach to organizing server-side logic.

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
    
    class Service {
        +Name string
        +Type reflect.Type
        +Receiver reflect.Value
        +Handlers map[string]*Handler
    }
    
    Component <|-- "implements" UserDefinedComponent
    Service "1" *-- "1" UserDefinedComponent : "wraps"
    Service "1" *-- "n" Handler : "contains"
    Handler --> "processes" Message
```

Sources: [component/service.go:38-46](), [docs/get_started.md:38-50]()

## Component Structure

In Nano, a component is any struct that implements the `Component` interface. At minimum, a component should embed the `component.Base` struct, which provides default implementations of the lifecycle methods.

```mermaid
classDiagram
    class Component {
        <<interface>>
        +Init()
        +AfterInit()
        +BeforeShutdown()
        +Shutdown()
    }
    
    class Base {
        +Init()
        +AfterInit()
        +BeforeShutdown()
        +Shutdown()
    }
    
    class UserComponent {
        +Base
        +customField1
        +customField2
        +Handler1(session, payload)
        +Handler2(session, payload)
    }
    
    Component <|.. Base : "implements"
    Base <|-- UserComponent : "embeds"
```

Sources: [docs/get_started.md:38-50](), [README.md:31-35]()

### Component Registration

When creating a Nano application, components must be registered with the framework. This is done through the `nano.Register()` function or by adding components to a `component.Components` instance and registering it with Nano.

```go
// Register a single component
nano.Register(NewRoom())

// Or register multiple components via components container
components := &component.Components{}
components.Register(NewRoom())
components.Register(NewChat())
nano.WithComponents(components)
```

Sources: [README.md:31-35](), [docs/get_started.md:179-180]()

## Component Lifecycle

Each component in Nano has a defined lifecycle with four key methods:

| Lifecycle Method | Description | Timing |
|------------------|-------------|--------|
| `Init()` | Initial setup of the component | Called when the component is first registered |
| `AfterInit()` | Secondary initialization | Called after all components have been initialized |
| `BeforeShutdown()` | Cleanup operations | Called before the framework begins shutdown |
| `Shutdown()` | Final cleanup | Called during framework shutdown |

These lifecycle methods allow components to properly initialize resources, establish connections, and clean up when the application is shutting down.

Sources: [docs/get_started.md:38-50](), [component/service.go:38-46]()

## Handlers

Handlers are methods within components that process specific message types. They follow a specific signature:

```go
func (c *MyComponent) HandlerName(s *session.Session, msg *MyMessageType) error
```

or for raw message handling:

```go
func (c *MyComponent) HandlerName(s *session.Session, msg []byte) error
```

### Handler Registration

Handlers are automatically registered when their parent component is registered. The framework uses reflection to identify eligible handler methods based on their signature.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Nano as "Nano Framework"
    participant Comp as "Component"
    participant Serv as "Service"
    
    App->>Nano: Register(component)
    Nano->>Serv: NewService(component)
    Serv->>Serv: ExtractHandler()
    Serv->>Serv: suitableHandlerMethods()
    
    loop For each method in component
        Serv->>Serv: isHandlerMethod(method)
        Serv->>Serv: Add to Handlers map
    end
    
    Nano->>Comp: Init()
    Nano->>Comp: AfterInit()
```

Sources: [component/service.go:70-90](), [component/service.go:92-127](), [component/method.go:51-77]()

### Handler Method Criteria

For a method to be considered a valid handler, it must:

1. Be exported (start with an uppercase letter)
2. Take exactly three parameters:
   - The receiver (the component itself)
   - A pointer to a `session.Session`
   - Either a pointer to a message structure or a `[]byte` for raw messages
3. Return a single `error` value

The framework uses reflection to examine each method and determine if it meets these criteria.

Sources: [component/method.go:51-77]()

## Service Container

When components are registered, they are wrapped in a `Service` struct that provides metadata and access to the component's handlers. The `Service` struct includes:

- **Name**: The name of the component (used for routing)
- **Type**: The reflection type of the component
- **Receiver**: The reflection value of the component (for calling methods)
- **Handlers**: A map of handler names to Handler objects

```mermaid
flowchart TB
    subgraph "Nano Framework"
        subgraph "Service Container"
            S1["Service: Room"]
            S2["Service: Chat"]
            S3["Service: Player"]
        end
        
        subgraph "Handler Registry"
            H1["Room.Join"]
            H2["Room.Message"]
            H3["Chat.Send"]
            H4["Player.Move"]
        end
        
        S1 --> H1
        S1 --> H2
        S2 --> H3
        S3 --> H4
    end
    
    Client["Client"] -- "Room.Join" --> H1
    Client -- "Room.Message" --> H2
    Client -- "Chat.Send" --> H3
    Client -- "Player.Move" --> H4
```

Sources: [component/service.go:38-46](), [component/service.go:49-68]()

## Component Options

The Component System provides several options for customizing component behavior:

| Option | Description |
|--------|-------------|
| `WithName(name)` | Override the default component name |
| `WithNameFunc(func)` | Provide a function to transform handler names (e.g., `strings.ToLower`) |
| `WithSchedulerName(name)` | Set the name of the scheduler used by the component |

These options can be passed when registering components to modify their behavior.

Sources: [component/options.go:21-54]()

## Component and Scheduler Integration

Components can integrate with Nano's scheduler system for executing delayed or periodic tasks. This is particularly useful for game logic that requires timing, such as:

- Periodic updates
- Delayed actions
- Timed events

The scheduler can be accessed through the `scheduler` package or by using the scheduling facilities provided by Nano.

```mermaid
flowchart TB
    subgraph "Component System"
        Comp["Component"]
        Handler["Handler Methods"]
    end
    
    subgraph "Scheduler System"
        Sched["Scheduler"]
        Timer["Timers"]
        Task["Tasks"]
    end
    
    Comp -- "Creates" --> Timer
    Comp -- "Schedules" --> Task
    Handler -- "Executed via" --> Sched
    Sched -- "Invokes" --> Handler
    Timer -- "Triggers" --> Task
```

Sources: [scheduler/scheduler.go:38-46](), [scheduler/timer.go:51-71]()

## Example Component Implementation

Here's an example structure of a typical component in Nano:

```go
type Room struct {
    component.Base               // Embed base component
    group        *nano.Group     // Custom fields
}

func NewRoom() *Room {
    return &Room{
        group: nano.NewGroup("room"),
    }
}

// Lifecycle method
func (r *Room) AfterInit() {
    nano.OnSessionClosed(func(s *session.Session) {
        r.group.Leave(s)
    })
}

// Handler method
func (r *Room) Join(s *session.Session, msg []byte) error {
    s.Bind(s.ID())
    r.group.Add(s)
    return s.Response(&JoinResponse{Result: "success"})
}

// Another handler method
func (r *Room) Message(s *session.Session, msg *UserMessage) error {
    return r.group.Broadcast("onMessage", msg)
}
```

Sources: [docs/get_started.md:123-176]()

## Component System in the Nano Architecture

The Component System forms the core of the Nano framework, interacting with various other systems:

```mermaid
flowchart TB
    subgraph "Component System"
        Comp["Components"]
        Handler["Handlers"]
        Service["Services"]
    end
    
    subgraph "Session Management"
        Session["Sessions"]
        Group["Groups"]
    end
    
    subgraph "Message System"
        Router["Router"]
        Pipeline["Message Pipeline"]
        Serializer["Serializer"]
    end
    
    subgraph "Scheduling"
        Scheduler["Scheduler"]
        Timer["Timers"]
    end
    
    Client["Client"] --> Router
    Router --> Handler
    Handler --> Session
    Handler --> Group
    Session --> Client
    Group --> Session
    Handler --> Scheduler
    Scheduler --> Handler
    Handler <--> Serializer
```

Sources: [README.md:25-29](), [docs/get_started.md:25-37]()

## Best Practices

When designing components for your Nano application:

1. **Logical Organization**: Group related functionality into single components
2. **Lifecycle Management**: Use lifecycle methods to properly initialize and clean up resources
3. **Session Handling**: Consider how your component will manage player sessions
4. **Concurrency**: Be aware that handlers run in the main goroutine by default
5. **Asynchronous Operations**: Use `nano.Invoke()` to schedule callbacks from asynchronous operations

Sources: [README.md:47-61](), [docs/get_started.md:147-176]()

## Summary

The Component System is the backbone of the Nano framework, providing a structured way to organize server-side game logic. By using components and handlers, developers can build modular, maintainable applications with clear separation of concerns.

Key benefits of the Component System include:
- Clear organization of game logic
- Automatic message routing
- Lifecycle management
- Integration with other Nano systems

For more detailed information on specific aspects of components, see the related pages on [Handlers and Routes](#2.1) and [Session Management](#3).

---

# Page: Handlers and Routes

# Handlers and Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE
- README.md
- component/service.go
- docs/communication_protocol_zh_CN.md
- docs/design_patterns.md
- docs/get_started.md
- docs/route_compression_zh_CN.md
- group_test.go

</details>



This page explains how handlers work in the Nano framework, how they are registered with the system, and how routes are resolved to direct messages to appropriate handlers. For information about the larger component system architecture, see [Component System](#2).

## Handler Concept and Definition

Handlers in Nano are methods defined within components that process incoming client messages. They form the core of the business logic in a Nano application by processing client requests and notifications.

A handler in Nano must follow one of these two signatures:

```go
// Handler that receives unmarshalled data
func (c *Component) HandlerName(s *session.Session, msg *CustomType) error

// Handler that receives raw data
func (c *Component) HandlerName(s *session.Session, data []byte) error
```

The first parameter is always a session pointer representing the client connection. The second parameter can either be a pointer to a struct (populated by unmarshalling the incoming message) or a byte slice containing the raw message data.

Sources: [docs/get_started.md:52-72]()

## Handler Requirements

For a method to be recognized as a handler by Nano, it must meet all of the following criteria:

- It must be an exported method of an exported type
- It must have exactly two arguments 
- The first argument must be `*session.Session`
- The second argument must be either a `[]byte` or a pointer to a struct

These requirements are enforced by the `ExtractHandler` method which scans components for valid handler methods.

Sources: [component/service.go:92-127]()

## Handler Structure

### Handler Internal Representation

The following diagram shows how handlers are represented internally in the Nano framework:

```mermaid
classDiagram
    class Handler {
        +Receiver reflect.Value
        +Method reflect.Method
        +Type reflect.Type
        +IsRawArg bool
    }
    
    class Service {
        +Name string
        +Type reflect.Type
        +Receiver reflect.Value
        +Handlers map[string]*Handler
        +SchedName string
    }
    
    class Component {
        +Init()
        +AfterInit()
        +BeforeShutdown()
        +Shutdown()
    }
    
    Service "1" --* "n" Handler : Contains
    Component -- Service : Registered as
```

The `Handler` struct maintains metadata about handler methods, including:
- `Receiver`: The component instance that contains the handler method
- `Method`: The actual method to be called
- `Type`: The argument type for the method
- `IsRawArg`: Whether the handler accepts raw byte data

Sources: [component/service.go:28-46]()

## Routes in Nano

Routes in Nano are string identifiers that direct messages to specific handlers. They follow the format `ComponentName.HandlerName`.

### Route Format

```
ComponentName.HandlerName
```

For example, if you have a component named `Room` with a handler method called `Join`, the route would be `Room.Join`. When clients send requests to the server, they specify this route to indicate which handler should process their request.

Sources: [docs/get_started.md:75-86](), [README.md:31-35]()

## Handler Registration Process

When a component is registered with Nano, the framework automatically scans it for methods that can serve as handlers and registers them with the service system.

### Handler Registration Flow

```mermaid
flowchart TD
    A["components.Register(component)"] --> B
    B["NewService(component, opts)"] --> C
    C["service.ExtractHandler()"] --> D
    D["suitableHandlerMethods(type)"] --> E
    E["Identify Handler Methods"] --> F
    F["Add to Handlers map[string]*Handler"]
    
    subgraph "Component Registration"
        A
    end
    
    subgraph "Service Creation"
        B
        C
    end
    
    subgraph "Handler Extraction"
        D
        E
        F
    end
```

The process works as follows:

1. A component is registered using `components.Register(component)`
2. Nano creates a new service for the component using `NewService()`
3. The service extracts handlers from the component using `ExtractHandler()`
4. For each method that meets the handler criteria, a new handler is created and added to the service's handler map
5. The handlers are mapped to routes in the format `ComponentName.HandlerName`

Sources: [component/service.go:49-127]()

## Message Routing and Handler Invocation

When a client sends a message to the server, it specifies a route to indicate which handler should process the message. Nano uses this route to locate and invoke the appropriate handler.

### Message Routing Flow

```mermaid
sequenceDiagram
    participant Client
    participant Server
    participant Router as "Router"
    participant Service as "Service.Handlers map"
    participant Handler as "Handler.Method.Call"
    
    Client->>Server: Send Message(route="Room.Join", data)
    Server->>Router: Route Message
    Router->>Service: Look up Handler by "Room.Join"
    Service-->>Router: Return Handler
    Router->>Handler: Call([session, data])
    Handler-->>Client: session.Response(result)
```

When a message arrives:

1. The client sends a message specifying a route (e.g., "Room.Join") and payload data
2. The server's router component receives the message
3. The router looks up the corresponding handler using the route string
4. The handler method is invoked with the session and payload
5. The handler processes the request and may send a response back to the client

Sources: [README.md:31-35]()

## Handler Interaction with Sessions

Handlers interact with client sessions through various methods:

### Request-Response Pattern

```go
func (r *Room) Join(s *session.Session, msg *JoinRequest) error {
    // Process join request
    // ...
    
    // Send a response back to the requesting client
    return s.Response(&JoinResponse{Success: true})
}
```

### Push Notifications

```go
func (r *Room) NotifyMembers(s *session.Session, msg *Notification) error {
    // Push a notification to the client
    s.Push("onNotification", &EventData{Message: msg.Content})
    return nil
}
```

### Broadcasting to Groups

```go
func (r *Room) Broadcast(s *session.Session, msg *BroadcastRequest) error {
    // Broadcast a message to all clients in the group
    return r.group.Broadcast("onBroadcast", &BroadcastData{
        Content: msg.Content,
        Sender: s.UID(),
    })
}
```

Sources: [docs/get_started.md:162-176]()

## Route Compression

To optimize network traffic, Nano supports route compression. This feature replaces full route strings with shorter numerical identifiers, reducing bandwidth usage.

### Route Compression Process

```mermaid
flowchart TD
    A["Scan registered handlers"] --> B
    B["Build route dictionary"] --> C
    C["Assign numerical IDs to routes"] --> D
    D["Send dictionary during handshake"] --> E
    E["Use IDs instead of route strings"]
```

Route compression works as follows:

1. Nano scans all registered handlers to build a dictionary of routes
2. Each route is assigned a unique numerical ID
3. During the handshake process, this dictionary is sent to the client
4. In subsequent communications, only the numerical IDs are transmitted instead of full route strings

This is particularly valuable for mobile applications where bandwidth is limited and messages are frequent but small.

Sources: [docs/route_compression_zh_CN.md:1-50]()

## Handler Registration Example

The following example demonstrates how to register a component with handlers:

```go
// Define a component with handlers
type RoomComponent struct {
    component.Base
    group *nano.Group
}

// Join handler processes join requests
func (r *RoomComponent) Join(s *session.Session, msg *JoinRequest) error {
    s.Bind(s.ID()) // Bind session ID
    r.group.Add(s) // Add to group
    return s.Response(&JoinResponse{Success: true})
}

// Message handler processes chat messages
func (r *RoomComponent) Message(s *session.Session, msg *ChatMessage) error {
    // Broadcast message to all members
    return r.group.Broadcast("onMessage", msg)
}

// Register the component
func main() {
    components := &component.Components{}
    components.Register(NewRoomComponent())
    
    // Start server with components
    nano.Listen(":3250",
        nano.WithComponents(components),
        // Other options...
    )
}
```

The example above defines a `RoomComponent` with two handlers: `Join` and `Message`. When registered, these handlers will be available through the routes `RoomComponent.Join` and `RoomComponent.Message` respectively.

Sources: [docs/get_started.md:109-195]()

## Handler Lifecycle

Handlers are part of components, which have a defined lifecycle. Components implement these methods:

| Method | Description | When Called |
|--------|-------------|------------|
| `Init()` | Initialize component | When the component is registered |
| `AfterInit()` | Post-initialization tasks | After all components are initialized |
| `BeforeShutdown()` | Prepare for shutdown | Before the server shuts down |
| `Shutdown()` | Clean up resources | During server shutdown |

Handlers can be registered and used after the `Init()` phase and before the `Shutdown()` phase.

Sources: [docs/get_started.md:43-50]()

## Advanced Route Topics

### Custom Route Names

By default, the route name is derived from the component name and handler method name. However, you can customize routes using the `WithNameFunc` option:

```go
// Register with custom naming function
components.Register(comp, component.WithNameFunc(
    func(methodName string) string {
        return strings.ToLower(methodName)
    }
))
```

This allows you to transform method names in the route (e.g., turning "JoinRoom" into "joinroom").

Sources: [component/service.go:83-86]()

### Route Resolution Order

When a message is received, Nano attempts to resolve the route in the following order:

1. Look for a handler matching the exact route string
2. If route compression is enabled, look for a handler matching the route ID
3. If no match is found, return an error

This process ensures that both compressed and uncompressed routes work correctly.

## Conclusion

Handlers and routes form the core of Nano's message processing system. Handlers implement your application's business logic, while routes direct incoming messages to the appropriate handlers. Understanding how handlers are defined, registered, and invoked is crucial for developing effective Nano applications.

---

# Page: Session Management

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

# Page: Groups

# Groups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- component/service.go
- group.go
- group_test.go

</details>



The Group system in the Nano framework provides a powerful mechanism for managing collections of sessions and enables efficient communication with multiple clients simultaneously. Groups allow you to organize related sessions together and perform operations like broadcasting and multicasting messages to all or selected members within the group.

For information about individual session management, see [Session Management](#3).

## Group Overview

A Group in Nano represents a logical collection of client sessions that can be managed as a single entity. This abstraction is particularly useful in multiplayer games, chat applications, or any scenario where messages need to be sent to multiple clients efficiently.

```mermaid
classDiagram
    class Group {
        +string name
        +map[int64]*Session sessions
        +int32 status
        +Add(session *Session)
        +Leave(session *Session)
        +LeaveAll()
        +Contains(uid int64) bool
        +Count() int
        +Member(uid int64) *Session
        +Members() []int64
        +Broadcast(route string, v interface{})
        +Multicast(route string, v interface{}, filter)
        +Close()
    }
    
    class Session {
        +ID() int64
        +UID() int64
        +Push(route, data)
    }
    
    Group "1" o-- "many" Session : Contains
```

Sources: [group.go:43-244]()

## Group Structure

The Group structure in Nano maintains a collection of sessions and provides methods to operate on them. Each Group has a unique name, a status flag, and a map that stores sessions indexed by their session ID.

```mermaid
graph TD
    subgraph "Group"
        GroupName["Name (string)"]
        Status["Status (int32)"]
        Sessions["Sessions Map[int64]*Session"]
    end
    
    subgraph "Session 1"
        S1ID["ID: int64"]
        S1UID["UID: int64"]
    end
    
    subgraph "Session 2"
        S2ID["ID: int64"]
        S2UID["UID: int64"]
    end
    
    subgraph "Session N"
        SNID["ID: int64"]
        SNUID["UID: int64"]
    end
    
    Sessions --> S1ID
    Sessions --> S2ID
    Sessions --> SNID
```

Sources: [group.go:45-50]()

The Group structure contains:
- `mu`: A read-write mutex for thread-safe operations
- `status`: The current status of the group (working or closed)
- `name`: A string identifier for the group
- `sessions`: A map of session IDs to Session instances

## Creating and Managing Groups

### Creating a Group

To create a new Group, use the `NewGroup` function with a name parameter:

```go
group := nano.NewGroup("room1")
```

Sources: [group.go:52-59]()

### Adding Sessions to a Group

Sessions can be added to a group using the `Add` method:

```mermaid
sequenceDiagram
    participant App as Application
    participant Group
    participant Session
    
    App->>Group: "Add(session)"
    Group->>Group: "Check if closed"
    Group->>Group: "Add session to sessions map"
    Note over Group: "Store session by session.ID()"
```

Sources: [group.go:165-186]()

### Removing Sessions

To remove a session from a group, use the `Leave` method:

```mermaid
sequenceDiagram
    participant App as Application
    participant Group
    participant Session
    
    App->>Group: "Leave(session)"
    Group->>Group: "Check if closed"
    Group->>Group: "Remove session from sessions map"
    Note over Group: "Delete using session.ID() as key"
```

Sources: [group.go:189-203]()

To remove all sessions at once, use the `LeaveAll` method:

```go
group.LeaveAll()
```

Sources: [group.go:205-216]()

### Finding Sessions in a Group

The Group system provides several methods to find and inspect sessions:

| Method | Description | Return Value |
|--------|-------------|--------------|
| `Member(uid int64)` | Find a session by UID | Session pointer, error |
| `FindMember(filter func(*session.Session) bool)` | Find a session using a custom filter | Session pointer, error |
| `Members()` | Get all UIDs of group members | []int64 |
| `Contains(uid int64)` | Check if a UID is in the group | bool |
| `Count()` | Get the number of sessions in the group | int |

Sources: [group.go:62-224]()

## Group Communication

One of the primary purposes of the Group system is to facilitate communication with multiple clients at once.

### Broadcasting

Broadcasting sends a message to all sessions in the group:

```mermaid
sequenceDiagram
    participant App as Application
    participant Group
    participant Message as Message Serializer
    participant Sessions as Multiple Sessions
    
    App->>Group: "Broadcast(route, data)"
    Group->>Group: "Check if closed"
    Group->>Message: "Serialize(data)"
    Group->>Sessions: "Loop through all sessions"
    loop For each session
        Group->>Sessions: "session.Push(route, data)"
    end
```

Sources: [group.go:132-157]()

### Multicasting

Multicasting sends a message only to sessions that match a specific filter:

```mermaid
sequenceDiagram
    participant App as Application
    participant Group
    participant Filter as Session Filter
    participant Message as Message Serializer
    participant Sessions as Multiple Sessions
    
    App->>Group: "Multicast(route, data, filter)"
    Group->>Group: "Check if closed"
    Group->>Message: "Serialize(data)"
    Group->>Sessions: "Loop through all sessions"
    loop For each session
        Group->>Filter: "filter(session)"
        alt Filter returns true
            Group->>Sessions: "session.Push(route, data)"
        end
    end
```

Sources: [group.go:103-130]()

### Session Filters

The SessionFilter is a function type that determines which sessions should receive a multicast message:

```go
type SessionFilter func(*session.Session) bool
```

For example, to send a message only to sessions with a specific attribute:

```go
group.Multicast("game.update", gameState, func(s *session.Session) bool {
    return s.Value("inGame").(bool) == true
})
```

Sources: [group.go:39-41]()

## Group Lifecycle

Groups in Nano have a simple lifecycle consisting of two states: working and closed.

```mermaid
stateDiagram-v2
    [*] --> Working: NewGroup()
    Working --> Closed: Close()
    Closed --> [*]
    
    note right of Working
        - Can add/remove sessions
        - Can broadcast/multicast
        - Can query members
    end note
    
    note right of Closed
        - Operations return ErrClosedGroup
        - Sessions map is cleared
    end note
```

Sources: [group.go:34-37](), [group.go:226-244]()

### Checking Group Status

You can check if a group is closed using the `isClosed` method:

```go
if group.isClosed() {
    // Group is closed
}
```

Sources: [group.go:226-231]()

### Closing a Group

To close a group and release its resources:

```go
group.Close()
```

When a group is closed, it:
1. Sets its status to `groupStatusClosed`
2. Clears the sessions map
3. Returns an error for any further operations

Sources: [group.go:233-244]()

## Error Handling

The Group system defines several errors that you should handle when working with groups:

- `ErrClosedGroup`: Returned when operating on a closed group
- `ErrCloseClosedGroup`: Returned when trying to close an already closed group
- `ErrSessionDuplication`: Returned when trying to add a session that already exists in the group
- `ErrMemberNotFound`: Returned when trying to find a non-existent member

These errors are returned by the respective methods and should be checked to ensure proper operation.

Sources: [group.go:105-106](), [group.go:135-136](), [group.go:168-169](), [group.go:190-191](), [group.go:207-208](), [group.go:235-237]()

## Integration with Nano Components

The Group system is designed to work seamlessly with other Nano components, especially the Session and Component systems.

```mermaid
graph TD
    subgraph "Nano Framework"
        Component["Component System"]
        Session["Session Management"]
        Group["Group Management"]
        Handler["Message Handlers"]
    end
    
    Component --> Handler
    Handler --> Session
    Session --> Group
    
    Group --"Broadcast"--> Session
    Session --"Push Messages"--> Client["Client"]
```

Sources: [group.go:30-32](), [component/service.go:38-46]()

### Using Groups in Handlers

Groups are commonly used in component handlers to manage and communicate with collections of sessions. For example, a chat room handler might use groups to broadcast messages to all members:

```go
func (r *RoomComponent) JoinRoom(s *session.Session, msg *JoinRoomRequest) error {
    roomID := msg.RoomID
    room := rooms[roomID]
    
    // Add session to the room group
    if err := room.Add(s); err != nil {
        return err
    }
    
    // Broadcast join notification to all room members
    room.Broadcast("room.join", &JoinNotification{
        UserID: s.UID(),
        Username: msg.Username,
    })
    
    return nil
}
```

## Performance Considerations

When working with Groups, keep the following performance considerations in mind:

1. **Concurrency**: Group operations are thread-safe due to the internal mutex, but excessive lock contention could become a bottleneck under high load.

2. **Group Size**: Large groups with many sessions can impact performance during broadcasts. Consider using multiple smaller groups when possible.

3. **Filter Complexity**: Complex session filters in Multicast operations are executed for every session in the group. Keep filter functions efficient.

4. **Memory Usage**: Each group maintains a map of sessions. If you create many groups, monitor memory usage accordingly.

Sources: [group.go:46-47](), [group.go:117-129](), [group.go:147-156]()

## Example Usage Patterns

Groups are particularly useful in the following scenarios:

### Game Rooms

In multiplayer games, each game room can be represented as a group. Players join the group when they enter the room and leave when they exit. Game state updates can be efficiently broadcast to all players in the room.

### Chat Channels

Chat applications can use groups to represent channels or chat rooms. Messages sent to a channel are broadcast to all members of the corresponding group.

### Geo-Based Notifications

Applications with location-based features can create groups for different geographic areas and multicast notifications to users in specific regions.

### Team Collaboration

Collaborative applications can use groups to organize team members and push updates to specific teams or project members.

Sources: [group_test.go:10-42]()

By effectively using the Group system, you can build scalable, real-time applications that efficiently manage communication with multiple clients.

---

# Page: Clustering

# Clustering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cluster/cluster.go
- cluster/clusterpb/cluster.pb.go
- cluster/clusterpb/proto/cluster.proto
- cluster/handler.go
- cluster/node.go

</details>



This document describes Nano's clustering system, which enables distributed deployment of Nano applications across multiple nodes. Clustering allows you to scale your application horizontally, distribute game components across servers, and create resilient architectures. For information about specific node types and their responsibilities, see [Node Types](#4.1).

## Overview

The Nano clustering system allows applications to scale beyond a single server by distributing services across multiple nodes while maintaining transparent communication between them. This enables you to:

1. Increase capacity beyond a single server
2. Separate concerns (e.g., having dedicated gate nodes for client connections)
3. Provide redundancy for fault tolerance
4. Allocate specialized resources for different game services

```mermaid
flowchart TD
    Client["Client"] <--WebSocket/TCP--> Gate["Gate Node"]
    
    Gate --gRPC--> Backend1["Backend Node 1"]
    Gate --gRPC--> Backend2["Backend Node 2"]
    Gate --gRPC--> BackendN["Backend Node N"]
    
    Master["Master Node"] --gRPC--> Gate
    Master --gRPC--> Backend1
    Master --gRPC--> Backend2
    Master --gRPC--> BackendN
    
    subgraph "Cluster"
        Master
        Gate
        Backend1
        Backend2
        BackendN
    end
```

Sources: [cluster/node.go:61-78](), [cluster/cluster.go:34-44]()

## Cluster Architecture

The Nano cluster consists of several node types working together to provide a cohesive system. At the core of the clustering implementation are the following components:

### Key Cluster Components

```mermaid
classDiagram
    class Node {
        +ServiceAddr string
        +Options
        +cluster *cluster
        +handler *LocalHandler
        +server *grpc.Server
        +rpcClient *rpcClient
        +sessions map[int64]*Session
        +Startup() error
        +Shutdown()
    }
    
    class cluster {
        +currentNode *Node
        +members []*Member
        +Register()
        +Unregister()
        +Heartbeat()
        +checkMemberHeartbeat()
    }
    
    class LocalHandler {
        +localServices map[string]*Service
        +localHandlers map[string]*Handler
        +remoteServices map[string][]*MemberInfo
        +processMessage()
        +remoteProcess()
        +localProcess()
    }
    
    class Member {
        +isMaster bool
        +memberInfo *MemberInfo
        +lastHeartbeatAt time.Time
    }
    
    class MemberInfo {
        +Label string
        +ServiceAddr string
        +Services []string
    }
    
    Node "1" *-- "1" cluster : contains
    Node "1" *-- "1" LocalHandler : contains
    cluster "1" *-- "*" Member : contains
    Member "1" *-- "1" MemberInfo : contains
```

Sources: [cluster/node.go:61-78](), [cluster/cluster.go:34-44](), [cluster/handler.go:99-108](), [cluster/clusterpb/proto/cluster.proto:5-9]()

The core clustering components are:

1. **Node**: Represents a server in the cluster. It can be configured as a master, member, or gate node.

2. **Cluster**: Manages the collection of member nodes, handles node registration, and monitors node health.

3. **LocalHandler**: Manages local and remote service routing, determining whether to process a message locally or forward it to another node.

4. **Member**: Represents a node registered in the cluster, containing service information and status.

## Node Registration and Discovery

When Nano operates in cluster mode, nodes must register with the master node to join the cluster. This process establishes communication channels and shares service information.

### Registration Flow

```mermaid
sequenceDiagram
    participant MemberNode as Member Node
    participant MasterNode as Master Node
    participant OtherMembers as Other Members
    
    MemberNode->>MasterNode: Register(MemberInfo)
    MasterNode->>MasterNode: Add Member to registry
    
    loop For each existing member
        MasterNode->>OtherMembers: NewMember(MemberInfo)
        OtherMembers->>OtherMembers: Update remote services
    end
    
    MasterNode->>MemberNode: RegisterResponse(all members)
    MemberNode->>MemberNode: Initialize remote services
    
    loop Every heartbeat interval
        MemberNode->>MasterNode: Heartbeat(MemberInfo)
        MasterNode->>MasterNode: Update last heartbeat time
    end
```

Sources: [cluster/node.go:133-191](), [cluster/cluster.go:54-101](), [cluster/cluster.go:162-186]()

The registration process involves:

1. A member node calls the `Register` method on the master with its info (address and services)
2. The master adds the node to its registry and notifies all existing members about the new member
3. The master returns information about all existing members to the new node
4. The new node initializes its remote service registry with information about other members
5. The node begins sending periodic heartbeats to the master

If a node fails to send heartbeats for a certain period (4 times the heartbeat interval), the master will consider it failed and unregister it from the cluster.

## Service Registration and Discovery

Components running on a node register themselves as services. When a node joins the cluster, it announces its services, making them discoverable by other nodes.

### Service Management

```mermaid
graph TD
    subgraph "Member Node"
        Component1["Component 1"] --> |"register"| LocalServices["Local Services Registry"]
        Component2["Component 2"] --> |"register"| LocalServices
        RemoteServices["Remote Services Registry"]
    end
    
    subgraph "Member Node 2"
        Component3["Component 3"] --> |"register"| LocalServices2["Local Services Registry"]
        RemoteServices2["Remote Services Registry"]
    end
    
    subgraph "Master Node"
        MemberRegistry["Member Registry"]
    end
    
    LocalServices --> |"announce during registration"| MemberRegistry
    LocalServices2 --> |"announce during registration"| MemberRegistry
    
    MemberRegistry --> |"update during registration"| RemoteServices
    MemberRegistry --> |"update during registration"| RemoteServices2
```

Sources: [cluster/handler.go:122-141](), [cluster/node.go:166-176](), [cluster/handler.go:143-157]()

The service registry process:

1. Components register with their local node, creating a local service registry
2. When the node registers with the master, it announces all its local services
3. The master forwards this information to other nodes
4. Each node maintains a remote service registry with information about services on other nodes

This information is used during message routing to determine where to forward requests.

## Message Routing

When a message arrives from a client, the system needs to determine if it should be handled locally or forwarded to another node. This routing decision is based on the service requested.

### Message Routing Process

```mermaid
flowchart TD
    Start["Receive message from client"] --> CheckRoute["Extract service from route"]
    CheckRoute --> LocalCheck{"Service available locally?"}
    
    LocalCheck -->|"Yes"| ProcessLocal["Process message locally"]
    LocalCheck -->|"No"| FindRemote["Find node with service"]
    
    FindRemote --> BindCheck{"Route already bound?"}
    BindCheck -->|"Yes"| UseExisting["Use existing binding"]
    BindCheck -->|"No"| SelectNode["Select node randomly or with custom route"]
    
    SelectNode --> BindRoute["Bind route to selected node"]
    UseExisting --> Forward["Forward message to remote node"]
    BindRoute --> Forward
    
    Forward --> RemoteProcess["Remote node processes message"]
    RemoteProcess --> ResponseBack["Response sent back to gate"]
    ResponseBack --> ClientResponse["Response delivered to client"]
    
    ProcessLocal --> LocalResponse["Generate response"]
    LocalResponse --> ClientResponse
```

Sources: [cluster/handler.go:327-409](), [cluster/handler.go:411-429]()

Key points in message routing:

1. The system extracts the service name from the message route (format: `service.method`)
2. It checks if the service is available locally
3. If not, it finds nodes that provide the service
4. For the first request, it selects a node (randomly by default, or using a custom routing strategy)
5. It binds the service route to the selected node for subsequent requests
6. The message is forwarded to the remote node using gRPC
7. Responses are routed back through the original path

## Heartbeating and Health Monitoring

The cluster uses a heartbeat mechanism to detect node failures. Each member node periodically sends a heartbeat to the master, which tracks the last heartbeat time for each member.

### Heartbeat Mechanism

```mermaid
sequenceDiagram
    participant Member as Member Node
    participant Master as Master Node
    
    loop Every heartbeat interval
        Member->>Master: Heartbeat(MemberInfo)
        Master->>Master: Update lastHeartbeatAt
    end
    
    loop Every heartbeat interval (on master)
        Master->>Master: Check all members' lastHeartbeatAt
        opt If (now - lastHeartbeatAt) > 4*heartbeatInterval
            Master->>Master: Unregister member
            Master->>OtherMembers: DelMember(serviceAddr)
        end
    end
```

Sources: [cluster/node.go:425-462](), [cluster/cluster.go:162-186](), [cluster/cluster.go:188-219]()

The heartbeat process:

1. Member nodes send heartbeat messages to the master at regular intervals (defined in `env.Heartbeat`)
2. The master updates the `lastHeartbeatAt` timestamp for each member
3. The master periodically checks if any member has failed to send heartbeats
4. If a member hasn't sent a heartbeat for 4 times the heartbeat interval, it's considered failed
5. The master unregisters the failed node and notifies other members

## Session Management in Clusters

A key challenge in a clustered environment is managing sessions that span multiple nodes. Nano solves this by having the gate node maintain the physical connection with clients while creating virtual sessions on backend nodes.

### Distributed Session Mechanism

```mermaid
graph TD
    subgraph "Gate Node"
        GateSession["Physical Session"] --> |"stores"| SessionRegistry["Sessions Registry"]
    end
    
    subgraph "Backend Node 1"
        VirtualSession1["Virtual Session"] 
        Acceptor1["Acceptor"]
    end
    
    subgraph "Backend Node 2"
        VirtualSession2["Virtual Session"]
        Acceptor2["Acceptor"]
    end
    
    GateSession --> |"maps to"| VirtualSession1
    GateSession --> |"maps to"| VirtualSession2
    
    VirtualSession1 --> Acceptor1
    VirtualSession2 --> Acceptor2
    
    Acceptor1 --> |"communicates via"| GRPCToGate1["gRPC to Gate"]
    Acceptor2 --> |"communicates via"| GRPCToGate2["gRPC to Gate"]
    
    GRPCToGate1 --> GateSession
    GRPCToGate2 --> GateSession
```

Sources: [cluster/node.go:297-332](), [cluster/node.go:376-385]()

Session handling in a cluster:

1. Gate nodes maintain physical connections with clients
2. When a message is forwarded to a backend node, a virtual session is created if it doesn't exist
3. The virtual session uses an "acceptor" that communicates back to the gate node via gRPC
4. When a session is closed at the gate, the closure is propagated to all backend nodes
5. Backend nodes can push messages to clients through their virtual sessions, which route through the gate

## Configuration Options

Configuring a Nano cluster involves setting various options for each node. The `Options` struct in the `Node` type provides these configuration parameters.

### Core Cluster Configuration Parameters

| Option | Type | Description |
|--------|------|-------------|
| IsMaster | bool | Determines if the node is a master node |
| AdvertiseAddr | string | The address of the master node (for non-master nodes) |
| ServiceAddr | string | The RPC service address for this node |
| ClientAddr | string | The address for client connections (for gate nodes) |
| IsWebsocket | bool | Whether to use WebSocket for client connections |
| RetryInterval | time.Duration | Interval for registration retry on failure |
| RemoteServiceRoute | func | Custom function for routing service requests |
| UnregisterCallback | func | Callback function when a node unregisters |

Sources: [cluster/node.go:45-59]()

To configure a Nano cluster:

1. Designate one node as the master by setting `IsMaster: true`
2. For all other nodes, provide the master's address in `AdvertiseAddr`
3. Provide a unique `ServiceAddr` for each node for inter-node communication
4. For nodes that accept client connections, set `ClientAddr`

## Example Cluster Initialization

Here's a basic outline of how to initialize different node types in a Nano cluster:

### Master Node Initialization

```go
// Initialize components
components := component.NewComponents()

// Register your game components
components.Register(...)

// Create master node
masterNode := &cluster.Node{
    Options: cluster.Options{
        IsMaster:      true,
        Components:    components,
        ServiceAddr:   "127.0.0.1:3010",
    },
}

// Start the node
masterNode.Startup()
```

### Backend Node Initialization

```go
// Initialize components
components := component.NewComponents()

// Register your game components
components.Register(...)

// Create backend node
backendNode := &cluster.Node{
    Options: cluster.Options{
        IsMaster:      false,
        AdvertiseAddr: "127.0.0.1:3010", // Master address
        Components:    components,
        ServiceAddr:   "127.0.0.1:3011",
    },
}

// Start the node
backendNode.Startup()
```

### Gate Node Initialization

```go
// Initialize components
components := component.NewComponents()

// Create gate node
gateNode := &cluster.Node{
    Options: cluster.Options{
        IsMaster:      false,
        AdvertiseAddr: "127.0.0.1:3010", // Master address
        Components:    components,
        ServiceAddr:   "127.0.0.1:3012",
        ClientAddr:    "127.0.0.1:3250",
        IsWebsocket:   true,
    },
}

// Start the node
gateNode.Startup()
```

Sources: [cluster/node.go:80-123]()

## Conclusion

Nano's clustering system provides a flexible way to scale applications across multiple servers. The system handles the complexities of service discovery, message routing, session management, and health monitoring, allowing you to focus on building game components and business logic.

Key features of the clustering system include:

1. Dynamic node registration and discovery
2. Automatic service routing
3. Transparent session management across nodes
4. Health monitoring and fault detection
5. Flexible configuration options

For more detailed information on the different node types and their specific responsibilities, see [Node Types](#4.1). For information on how nodes communicate with each other, see [Inter-Node Communication](#4.2).

---

# Page: Node Types

# Node Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cluster/cluster.go
- cluster/handler.go
- cluster/node.go
- interface.go

</details>



This page details the different node types in Nano's clustering architecture and explains their responsibilities within a distributed deployment. For information about how these nodes communicate with each other, see [Inter-Node Communication](#4.2).

## Overview

Nano supports a distributed deployment architecture through its clustering system. Within a Nano cluster, there are three distinct node types, each serving specific functions:

1. **Master Node** - Coordinates the cluster and maintains registry of members
2. **Gate Node** - Handles client connections and routes messages to backend nodes
3. **Member Node** - Processes game logic and business rules

These node types work together to provide a scalable, distributed game server system capable of handling many concurrent connections.

**Node Types and Their Relationships**

```mermaid
graph TD
    Client["Client"] --"WebSocket/TCP"--> Gate["Gate Node"]
    
    subgraph "Nano Cluster"
        Master["Master Node"]
        Gate
        Member1["Member Node (Game Logic)"]
        Member2["Member Node (Chat Service)"]
        Member3["Member Node (Match Service)"]
    end
    
    Master <--> |"Register/Heartbeat"| Gate
    Master <--> |"Register/Heartbeat"| Member1
    Master <--> |"Register/Heartbeat"| Member2
    Master <--> |"Register/Heartbeat"| Member3
    
    Gate <--> |"Forward Request/Response"| Member1
    Gate <--> |"Forward Request/Response"| Member2
    Gate <--> |"Forward Request/Response"| Member3
```

Sources: [cluster/node.go:62-78](), [cluster/cluster.go:34-44](), [interface.go:74-94]()

## Master Node

The Master Node is responsible for coordinating the entire cluster. It maintains a registry of all nodes in the cluster, handling registration, heartbeats, and unregistration of members.

### Responsibilities

- Maintains registry of all cluster members
- Processes registration requests from new nodes
- Monitors node health through heartbeats
- Notifies all nodes when membership changes
- Coordinates service discovery

### Implementation

The Master Node is implemented through the `cluster` struct and identified by setting the `IsMaster` option to `true` when configuring the node. It exposes gRPC services for member registration and heartbeat monitoring.

```mermaid
sequenceDiagram
    participant Member as Member Node
    participant Master as Master Node
    
    Member->>Master: Register(MemberInfo)
    Note right of Master: Stores member information
    Master->>Member: RegisterResponse(AllMembers)
    
    loop Heartbeat Interval
        Member->>Master: Heartbeat(MemberInfo)
        Master->>Member: HeartbeatResponse()
    end
    
    Note over Master: Checks for missed heartbeats
    Note over Master: If node is unresponsive
    Master->>Member: NotifyOtherMembers(DelMember)
    
    Member->>Master: Unregister(ServiceAddr)
    Master->>Member: UnregisterResponse()
```

Sources: [cluster/cluster.go:45-160](), [cluster/node.go:130-191](), [cluster/cluster.go:188-219]()

## Gate Node

Gate Nodes serve as entry points for client connections. They accept client connections via WebSocket or TCP, process client messages, and forward them to the appropriate Member Nodes for handling.

### Responsibilities

- Accept and maintain client connections
- Process client messages through the pipeline
- Route messages to appropriate Member Nodes
- Return responses to clients

### Implementation

A node becomes a Gate Node when configured with a `ClientAddr` parameter, which is the address it will listen on for client connections. Gate Nodes implement both a gRPC client to communicate with Member Nodes and servers for client connections.

```mermaid
flowchart TD
    Client["Client"] --> |"Connect"| Gate["Gate Node"]
    
    subgraph "Gate Node Internals"
        WSHandler["WebSocket/TCP Handler"]
        Agent["Agent"]
        LocalHandler["LocalHandler"]
        RPCClient["RPC Client"]
        Router["Session Router"]
    end
    
    Gate --> WSHandler
    WSHandler --> Agent
    Agent --> LocalHandler
    LocalHandler --> |"Local Route"| LocalProcess["Process Locally"]
    LocalHandler --> |"Remote Route"| Router
    Router --> RPCClient
    RPCClient --> |"Forward Request"| MemberNode["Member Node"]
    MemberNode --> |"Response"| RPCClient
    RPCClient --> Agent
    Agent --> Client
```

Sources: [cluster/handler.go:99-120](), [cluster/node.go:235-295](), [cluster/handler.go:277-319]()

## Member Node (Backend Node)

Member Nodes are responsible for processing game logic and business rules. They host the actual game components and handlers that process client requests.

### Responsibilities

- Register with the Master Node
- Host game components and handlers
- Process requests forwarded from Gate Nodes
- Maintain session state for connected clients

### Implementation

Member Nodes register themselves with the Master Node and expose their services. They implement gRPC services to handle requests forwarded from Gate Nodes.

```mermaid
flowchart TD
    Gate["Gate Node"] --> |"Forward Request"| Member["Member Node"]
    
    subgraph "Member Node Internals"
        RPCServer["gRPC Server"]
        LocalHandler["LocalHandler"]
        Components["Game Components"]
        Handler["Message Handlers"]
        Session["Session Management"]
    end
    
    Member --> RPCServer
    RPCServer --> |"HandleRequest/HandleNotify"| LocalHandler
    LocalHandler --> Components
    Components --> Handler
    Handler --> Session
    Session --> |"Response"| RPCServer
    RPCServer --> Gate
```

Sources: [cluster/node.go:334-369](), [cluster/handler.go:440-508]()

## Node Configuration and Deployment

Nodes are configured through the `Options` struct in the cluster package. The type of node is determined by the configuration options provided.

| Option | Description | Affects Node Type |
|--------|-------------|------------------|
| `IsMaster` | Determines if the node is a master node | Master Node when true |
| `ClientAddr` | Address to accept client connections | Gate Node when set |
| `AdvertiseAddr` | Address of master node for registration | Member Node when set |
| `ServiceAddr` | Address for RPC services | All node types |

### Master Node Configuration

To configure a Master Node, set the `IsMaster` option to `true` and provide a `ServiceAddr`:

```
Options{
    IsMaster: true,
    ServiceAddr: "masterip:port",
    Components: components
}
```

### Gate Node Configuration

To configure a Gate Node, provide both `ClientAddr` for client connections and `AdvertiseAddr` to locate the Master Node:

```
Options{
    ClientAddr: "clientip:port",
    AdvertiseAddr: "masterip:port",
    ServiceAddr: "gateip:port",
    Components: components
}
```

### Member Node Configuration

To configure a Member Node, provide `AdvertiseAddr` to locate the Master Node:

```
Options{
    AdvertiseAddr: "masterip:port",
    ServiceAddr: "memberip:port", 
    Components: components
}
```

Sources: [cluster/node.go:45-59](), [interface.go:74-94]()

## Node Lifecycle

All node types in a Nano cluster follow a similar lifecycle:

1. **Initialization**: Node is created with specific configuration
2. **Startup**: Node registers services and handlers
3. **Registration**: Non-master nodes register with master
4. **Operation**: Node processes requests and communicates with other nodes
5. **Heartbeat**: Non-master nodes send periodic heartbeats to master
6. **Shutdown**: Node unregisters from master and cleans up resources

The following diagram illustrates the lifecycle of different node types:

```mermaid
stateDiagram-v2
    [*] --> Initialization
    Initialization --> Startup
    
    state "Node Type Decision" as Decision
    Startup --> Decision
    
    Decision --> MasterStartup: IsMaster=true
    Decision --> MemberStartup: IsMaster=false
    
    state MasterStartup {
        [*] --> InitializeRPCServer
        InitializeRPCServer --> StartHeartbeatCheck
        StartHeartbeatCheck --> [*]
    }
    
    state MemberStartup {
        [*] --> InitializeRPCServer
        InitializeRPCServer --> RegisterWithMaster
        RegisterWithMaster --> StartHeartbeatSender
        StartHeartbeatSender --> [*]
    }
    
    MasterStartup --> Operation
    MemberStartup --> Operation
    
    Operation --> Shutdown
    Shutdown --> Unregister
    Unregister --> [*]
```

Sources: [cluster/node.go:80-191](), [cluster/node.go:193-232](), [cluster/cluster.go:160-186]()

## Summary

Nano's clustering system provides a flexible architecture for distributed deployments through three primary node types:

- **Master Node**: Coordinates the cluster and tracks membership
- **Gate Node**: Handles client connections and routes messages
- **Member Node**: Processes game logic and business rules

These node types can be configured to build a scalable game server architecture that distributes load across multiple machines while providing a unified interface to clients.

Sources: [cluster/node.go:62-78](), [interface.go:74-94]()

---

# Page: Inter-Node Communication

# Inter-Node Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cluster/clusterpb/cluster.pb.go
- cluster/clusterpb/cluster_grpc.pb.go
- cluster/clusterpb/proto/cluster.proto
- cluster/connpool.go
- cluster/errors.go
- cluster/member.go
- cluster/node_test.go
- internal/env/env.go

</details>



This document details how different nodes in a Nano cluster communicate with each other. Inter-node communication is a critical component that enables Nano's distributed deployment capabilities by providing reliable message passing between master, gate, and backend nodes.

For information about the different node types and their specific responsibilities, see [Node Types](#4.1).

## 1. Communication Protocol Overview

Nano uses gRPC (Google Remote Procedure Call) with Protocol Buffers for inter-node communication. This combination provides a high-performance, language-neutral platform with strongly typed interfaces.

### Node Communication Architecture

```mermaid
graph TD
    subgraph "Master Node"
        MasterService["MasterService"]
        MemberRegistry["Member Registry"]
    end
    
    subgraph "Gate Node"
        GateMemberService["MemberService"]
        ClientSessions["Client Sessions"]
        GateRPCClient["rpcClient"]
    end
    
    subgraph "Backend Node"
        BackendMemberService["MemberService"]
        Components["Game Components"]
        BackendRPCClient["rpcClient"]
    end
    
    Client["Client"] -- "WebSocket/TCP" --> GateMemberService
    
    GateRPCClient -- "Register/Heartbeat" --> MasterService
    BackendRPCClient -- "Register/Heartbeat" --> MasterService
    
    MasterService -- "NewMember/DelMember" --> GateMemberService
    MasterService -- "NewMember/DelMember" --> BackendMemberService
    
    GateRPCClient -- "HandleRequest/HandleNotify" --> BackendMemberService
    BackendRPCClient -- "HandleResponse/HandlePush" --> GateMemberService
```

Sources: [cluster/clusterpb/proto/cluster.proto:32-101](), [cluster/node_test.go:50-143]()

## 2. gRPC Services

The communication between nodes is structured around two main gRPC services defined in the Protocol Buffer specification:

### 2.1 Master Service

The Master Service handles cluster membership management:

```protobuf
service Master {
    rpc Register (RegisterRequest) returns (RegisterResponse) {}
    rpc Unregister (UnregisterRequest) returns (UnregisterResponse) {}
    rpc Heartbeat (HeartbeatRequest) returns (HeartbeatResponse) {}
}
```

Sources: [cluster/clusterpb/proto/cluster.proto:32-36]()

### 2.2 Member Service

The Member Service handles message passing between nodes:

```protobuf
service Member {
    rpc HandleRequest (RequestMessage) returns (MemberHandleResponse) {}
    rpc HandleNotify (NotifyMessage) returns (MemberHandleResponse) {}
    rpc HandlePush (PushMessage) returns (MemberHandleResponse) {}
    rpc HandleResponse (ResponseMessage) returns (MemberHandleResponse) {}
    
    rpc NewMember (NewMemberRequest) returns (NewMemberResponse) {}
    rpc DelMember (DelMemberRequest) returns (DelMemberResponse) {}
    rpc SessionClosed(SessionClosedRequest) returns(SessionClosedResponse) {}
    rpc CloseSession(CloseSessionRequest) returns(CloseSessionResponse) {}
}
```

Sources: [cluster/clusterpb/proto/cluster.proto:91-101]()

## 3. Message Types

### 3.1 Cluster Management Messages

| Message Type | Purpose |
|--------------|---------|
| MemberInfo | Contains node metadata (label, address, services) |
| RegisterRequest/Response | Used for node registration with master |
| UnregisterRequest/Response | Used for graceful node removal |
| HeartbeatRequest/Response | Used for periodic health checks |
| NewMemberRequest/Response | Notifies nodes about new members |
| DelMemberRequest/Response | Notifies nodes about departing members |

Sources: [cluster/clusterpb/proto/cluster.proto:5-77]()

### 3.2 Communication Messages

| Message Type | Purpose |
|--------------|---------|
| RequestMessage | Client request forwarded to backend node |
| NotifyMessage | Client notification forwarded to backend node |
| ResponseMessage | Response to a request (backend to gate) |
| PushMessage | Push notification (backend to client via gate) |
| SessionClosedRequest/Response | Notification about closed sessions |
| CloseSessionRequest/Response | Command to forcibly close a session |

Sources: [cluster/clusterpb/proto/cluster.proto:38-63](), [cluster/clusterpb/proto/cluster.proto:79-89]()

## 4. Connection Management

### 4.1 Connection Pooling

Nano implements a connection pooling mechanism to efficiently manage gRPC connections between nodes:

```mermaid
classDiagram
    class rpcClient {
        +pools: map[string]*connPool
        +getConnPool(addr string) *connPool
        +createConnPool(addr string) *connPool
        +closePool()
    }
    
    class connPool {
        +index uint32
        +v []*grpc.ClientConn
        +init(addr string) error
        +Get() *grpc.ClientConn
        +Close()
    }
    
    rpcClient "1" *-- "many" connPool : contains
    connPool "1" *-- "many" grpc.ClientConn : manages
```

Sources: [cluster/connpool.go:34-143]()

The connection pooling system provides:
- Round-robin load balancing across multiple connections to the same node
- Automatic connection establishment
- Proper connection cleanup on shutdown

### 4.2 Connection Pool Implementation

Each node maintains a map of connection pools, with one pool per remote node address:

```go
type connPool struct {
    index uint32
    v     []*grpc.ClientConn
}

// Get returns the next connection in round-robin fashion
func (a *connPool) Get() *grpc.ClientConn {
    next := atomic.AddUint32(&a.index, 1) % uint32(len(a.v))
    return a.v[next]
}
```

By default, each pool maintains 10 concurrent connections to a single remote address, with connections distributed in a round-robin fashion.

Sources: [cluster/connpool.go:34-91](), [cluster/connpool.go:124]()

## 5. Communication Flows

### 5.1 Node Registration and Discovery

```mermaid
sequenceDiagram
    participant MemberNode as "Member Node"
    participant MasterNode as "Master Node"
    participant OtherNodes as "Other Nodes"
    
    MemberNode->>MasterNode: Register(MemberInfo)
    Note over MasterNode: Add to registry
    MasterNode->>MemberNode: RegisterResponse(All Members)
    
    loop For each existing node
        MasterNode->>OtherNodes: NewMember(MemberInfo)
        Note over OtherNodes: Update member list
    end
    
    loop Every heartbeat interval
        MemberNode->>MasterNode: Heartbeat(MemberInfo)
        Note over MasterNode: Update lastHeartbeatAt
        MasterNode->>MemberNode: HeartbeatResponse()
    end
```

Sources: [cluster/clusterpb/proto/cluster.proto:11-30](), [cluster/member.go:30-42]()

### 5.2 Request-Response Flow

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Gate as "Gate Node"
    participant Backend as "Backend Node"
    
    Client->>Gate: Client Request (route.method)
    Note over Gate: Parse route
    
    alt Local Handler
        Gate->>Gate: Process request
        Gate->>Client: Response
    else Remote Handler
        Gate->>Backend: HandleRequest(RequestMessage)
        Note over Backend: Process request
        Backend->>Gate: HandleResponse(ResponseMessage)
        Gate->>Client: Response
    end
```

Sources: [cluster/clusterpb/proto/cluster.proto:38-63](), [cluster/clusterpb/cluster_grpc.pb.go:180-233]()

### 5.3 Push Notification Flow

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Gate as "Gate Node"
    participant Backend as "Backend Node"
    
    Note over Backend: Generate notification
    Backend->>Gate: HandlePush(PushMessage)
    Gate->>Client: Push notification
```

Sources: [cluster/clusterpb/proto/cluster.proto:59-63](), [cluster/clusterpb/cluster_grpc.pb.go:217-224]()

## 6. Message Format Details

The key message types used for inter-node communication:

### 6.1 MemberInfo

Contains information about a cluster member:

```protobuf
message MemberInfo {
    string label = 1;        // Identifier for the node
    string serviceAddr = 2;  // gRPC service address
    repeated string services = 3; // List of services provided
}
```

Sources: [cluster/clusterpb/proto/cluster.proto:5-9]()

### 6.2 RequestMessage

Used to forward client requests to remote handlers:

```protobuf
message RequestMessage {
    string gateAddr = 1;    // Address of the originating gate
    int64 sessionId = 2;    // Client session ID
    uint64 id = 3;          // Request ID for matching response
    string route = 4;       // Target route (component.method)
    bytes data = 5;         // Serialized request payload
}
```

Sources: [cluster/clusterpb/proto/cluster.proto:38-44]()

### 6.3 ResponseMessage

Used to return responses to forwarded requests:

```protobuf
message ResponseMessage {
    int64 sessionId = 1;    // Client session ID
    uint64 id = 2;          // Request ID from original request
    bytes data = 3;         // Serialized response payload
}
```

Sources: [cluster/clusterpb/proto/cluster.proto:53-57]()

## 7. Configuration

The gRPC communication options are configured in the environment:

```go
// Default options
var GrpcOptions = []grpc.DialOption{grpc.WithInsecure()}
```

Sources: [internal/env/env.go:53]()

For production deployments, it's recommended to configure secure connections with TLS certificates by modifying these options.

## 8. Error Handling

Common errors in inter-node communication:

| Error | Description |
|-------|-------------|
| ErrSessionOnNotify | Session is in notify mode when it shouldn't be |
| ErrCloseClosedSession | Attempted to close an already closed session |
| ErrInvalidRegisterReq | Received an invalid registration request |

Sources: [cluster/errors.go:26-30]()

## 9. Real-World Example

A test in the codebase demonstrates how different nodes communicate with each other:

1. A master node is created and started
2. A gate node connects to the master and registers itself
3. A backend node (game node) connects to the master and registers itself
4. A client connects to the gate node via WebSocket
5. The client sends requests to components on all three nodes
6. Messages are automatically routed to the appropriate node

Sources: [cluster/node_test.go:50-143]()

---

# Page: Message Processing

# Message Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/codec/codec.go
- internal/codec/codec_test.go
- internal/message/message.go
- internal/packet/packet.go

</details>



The Nano framework employs a structured message processing system that handles the encoding, decoding, and routing of messages between clients and servers. This document details the flow of messages through the Nano system, from binary packet transmission to high-level message handling.

For information about message serialization options, see [Serialization](#5.1).

## Message Structure and Types

Messages in Nano represent the core communication units between clients and servers. Each message has a specific type that determines its purpose and handling behavior.

### Message Types

Nano defines four fundamental message types:

| Type     | Value | Description                                                  |
|----------|-------|--------------------------------------------------------------|
| Request  | 0x00  | Client requests that require a response from the server      |
| Notify   | 0x01  | Client notifications that don't require a server response    |
| Response | 0x02  | Server responses to client requests                          |
| Push     | 0x03  | Server-initiated messages pushed to clients                  |

### Message Structure

The `Message` struct is the primary data structure for message processing:

```go
type Message struct {
    Type       Type   // message type (Request, Notify, Response, Push)
    ID         uint64 // unique id, zero for Notify type
    Route      string // route for locating service
    Data       []byte // payload
    compressed bool   // is message compressed
}
```

The Type field determines message behavior, ID uniquely identifies Request/Response pairs, Route specifies the handler path, and Data contains the actual payload.

Sources: [internal/message/message.go:74-81]()

## Network Protocol Layers

Nano's message processing involves two distinct protocol layers: the packet layer and the message layer.

```mermaid
flowchart TD
    subgraph "Application Layer"
        M["Message (Request, Notify, Response, Push)"]
    end
    
    subgraph "Transport Layer"
        P["Packet (Handshake, Data, Heartbeat, etc.)"]
    end
    
    subgraph "Network Layer"
        R["Raw Bytes"]
    end
    
    M <--"Encode/Decode"--> P
    P <--"Encode/Decode"--> R
```

### Packet Protocol

Packets represent the transport layer, defining how data is transmitted over the network.

#### Packet Types

| Type        | Value | Description                                 |
|-------------|-------|---------------------------------------------|
| Handshake   | 0x01  | Initial connection handshake                |
| HandshakeAck| 0x02  | Handshake acknowledgment                    |
| Heartbeat   | 0x03  | Connection liveness check                   |
| Data        | 0x04  | Actual message data                         |
| Kick        | 0x05  | Disconnection notification                  |

#### Packet Structure

```go
type Packet struct {
    Type   Type
    Length int
    Data   []byte
}
```

Sources: [internal/packet/packet.go:29-47](), [internal/packet/packet.go:52-57]()

## Message Encoding and Decoding

The encoding and decoding processes convert between high-level message objects and binary data for network transmission.

### Packet Encoding

Network packets follow this binary format:

```mermaid
flowchart LR
    subgraph "Packet Header"
        T["Type<br>(1 byte)"]
        L["Length<br>(3 bytes)"]
    end
    
    subgraph "Packet Data"
        D["Data<br>(variable length)"]
    end
    
    T --> L --> D
```

The binary protocol is optimized for network efficiency, with a minimal 4-byte header:
- 1 byte for packet type
- 3 bytes for data length in big-endian format

Sources: [internal/codec/codec.go:108-127]()

### Message Encoding

Messages are encoded with a more complex structure that depends on the message type:

```mermaid
flowchart LR
    subgraph "Message Header"
        F["Flag<br>(1 byte)"]
        ID["Message ID<br>(Variable)"]
        R["Route<br>(Variable)"]
    end
    
    subgraph "Message Body"
        D["Payload<br>(Variable)"]
    end
    
    F --> ID --> R --> D
```

The flag byte contains:
- Bits 1-3: Message type (Request, Notify, Response, Push)
- Bit 0: Route compression flag

The presence of Message ID and Route depends on the message type:
- Request/Response include Message ID
- Request/Notify/Push include Route

Sources: [internal/message/message.go:107-161]()

## Message Processing Flow

Messages flow through the system following a structured path from client to server and back.

```mermaid
sequenceDiagram
    participant C as "Client"
    participant G as "Gate Node"
    participant P as "Message Pipeline"
    participant H as "Handler"
    participant B as "Backend Node"
    
    C->>G: WebSocket/TCP Packet
    G->>G: Decode Packet to Message
    
    alt Local Processing
        G->>P: Process Message
        P->>H: Invoke Handler
        H->>G: Generate Response
        G->>C: Encode & Send Response
    else Remote Processing
        G->>B: Forward Message via gRPC
        B->>P: Process Message
        P->>H: Invoke Handler
        H->>B: Generate Response
        B->>G: Return Response
        G->>C: Encode & Send Response
    end
```

The message processing journey:

1. Client sends binary packet to gate node
2. Gate node decodes packet to extract message
3. Message is processed according to its type and route
4. For routable messages (Request, Notify, Push), the appropriate handler is located
5. Handler processes the message and generates a response (for Request types)
6. Response follows reverse path back to client

Sources: [internal/message/message.go:92-96](), [internal/message/message.go:163-225]()

## Route Compression

Route compression is a key optimization technique that minimizes network overhead by replacing string-based routes with numeric codes.

### How Route Compression Works

```mermaid
flowchart TD
    subgraph "Uncompressed Route"
        SR["String Route<br>e.g. 'room.join'"]
        LF["Length Field<br>(1 byte)"]
        RD["Route Data<br>(Variable Length)"]
    end
    
    subgraph "Compressed Route"
        CR["Compressed Route<br>Flag = 1"]
        RC["Route Code<br>(2 bytes)"]
    end
    
    subgraph "Dictionary"
        DIC["Route to Code Mapping<br>routes[string] = uint16<br>codes[uint16] = string"]
    end
    
    SR -->|"Encoding"| DIC
    DIC -->|"Lookup"| RC
    RC -->|"Decoding"| DIC -->|"Reverse Lookup"| SR
```

Route compression reduces network traffic by:
1. Establishing a dictionary of routes to numeric codes
2. Replacing string routes (e.g., "room.join") with 2-byte codes
3. Setting a compression flag in the message header
4. Using the dictionary for encoding and decoding

Sources: [internal/message/message.go:61-64](), [internal/message/message.go:227-253]()

## Integration with Session and Component Systems

Message processing integrates closely with Nano's session and component systems to enable seamless application development.

```mermaid
flowchart LR
    subgraph "Client Connection"
        C["Client"]
        S["Session"]
    end
    
    subgraph "Message Handling"
        M["Message"]
        P["Pipeline"]
    end
    
    subgraph "Business Logic"
        COM["Component"]
        H["Handler"]
    end
    
    C <-->|"Packets"| S
    S <-->|"Messages"| P
    P -->|"Route"| COM
    COM -->|"Method"| H
    H -->|"Process"| M
```

The message processing pipeline:

1. Session receives raw packets from client connections
2. Packets are decoded into messages
3. Messages are routed to appropriate components based on route
4. Component handler methods process messages
5. Handler can generate response messages that flow back to the client

Sources: [internal/message/message.go:74-91]()

## Error Handling

The message processing system defines several errors to handle various failure scenarios:

| Error | Description |
|-------|-------------|
| ErrWrongMessageType | Encountered an invalid message type |
| ErrInvalidMessage | Message format is invalid |
| ErrRouteInfoNotFound | Compressed route code not found in dictionary |
| ErrWrongMessage | Malformed message structure |

These errors help diagnose issues in message encoding, decoding, and routing.

Sources: [internal/message/message.go:66-72]()

## Performance Considerations

The message processing system is designed for high performance:

1. **Minimal Allocations**: The codec system avoids unnecessary memory allocations
2. **Binary Protocol**: Uses an efficient binary protocol to minimize network overhead
3. **Route Compression**: Reduces network traffic by compressing route strings
4. **Variable-Length Encoding**: Uses variable-length encoding for message IDs to save bandwidth

The system is capable of handling high volumes of messages with low latency, making it suitable for real-time applications.

Sources: [internal/codec/codec.go:30-34](), [internal/message/message.go:43-48]()

## Protocol Specification Reference

For complete details on the Nano communication protocol, refer to the protocol specification document available in the repository:
[https://github.com/lonnng/nano/blob/master/docs/communication_protocol.md](https://github.com/lonnng/nano/blob/master/docs/communication_protocol.md)

Sources: [internal/message/message.go:119](), [internal/message/message.go:164]()

---

# Page: Serialization

# Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- benchmark/testdata/gen_proto.bat
- benchmark/testdata/test.pb.go
- benchmark/testdata/test.proto
- cluster/clusterpb/proto/gen_proto.bat
- errors.go
- serialize/json/json.go
- serialize/json/json_test.go
- serialize/protobuf/protobuf.go
- serialize/protobuf/protobuf_test.go
- serialize/serializer.go
- session/session_test.go

</details>



## Introduction

The Nano framework provides a flexible serialization system that allows for encoding message data between different formats. This page explains the serialization options available in Nano, how they are implemented, and how to configure them for your application.

Serialization in Nano is primarily used during message processing to convert structured data objects into bytes for transmission over the network, and to convert received bytes back into structured data objects for processing by handlers.

Sources: [serialize/serializer.go:35-40]()

## Serializer Interface

The Nano framework defines a common serialization interface that abstracts the specifics of different serialization formats:

```mermaid
classDiagram
    class Marshaler {
        <<interface>>
        +Marshal(interface{}) ([]byte, error)
    }
    
    class Unmarshaler {
        <<interface>>
        +Unmarshal([]byte, interface{}) error
    }
    
    class Serializer {
        <<interface>>
    }
    
    Serializer --|> Marshaler : extends
    Serializer --|> Unmarshaler : extends
    
    class JSONSerializer {
        +Marshal(interface{}) ([]byte, error)
        +Unmarshal([]byte, interface{}) error
    }
    
    class ProtobufSerializer {
        +Marshal(interface{}) ([]byte, error)
        +Unmarshal([]byte, interface{}) error
    }
    
    Serializer <|.. JSONSerializer : implements
    Serializer <|.. ProtobufSerializer : implements
```

The `Serializer` interface combines two sub-interfaces:
- `Marshaler`: Converts in-memory data structures to byte arrays
- `Unmarshaler`: Converts byte arrays back to in-memory data structures

Any implementation of the `Serializer` interface must provide these two methods to handle the conversion between structured data and bytes.

Sources: [serialize/serializer.go:23-40]()

## Supported Serialization Formats

Nano currently provides two implementations of the Serializer interface:

### JSON Serializer

The JSON serializer is a straightforward wrapper around Go's standard `encoding/json` package:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant JSONSerializer as "JSON Serializer"
    participant EncodingJSON as "encoding/json"
    
    App->>JSONSerializer: Marshal(data)
    JSONSerializer->>EncodingJSON: json.Marshal(data)
    EncodingJSON-->>JSONSerializer: JSON bytes
    JSONSerializer-->>App: JSON bytes
    
    App->>JSONSerializer: Unmarshal(bytes, data)
    JSONSerializer->>EncodingJSON: json.Unmarshal(bytes, data)
    EncodingJSON-->>JSONSerializer: Populated data
    JSONSerializer-->>App: Success/error
```

The JSON serializer:
- Is simple to use with any Go struct
- Doesn't require any special interfaces to be implemented
- Supports many Go types out of the box
- Produces human-readable output

Sources: [serialize/json/json.go:27-44]()

### Protocol Buffers Serializer

The Protocol Buffers (protobuf) serializer is a wrapper around Google's protobuf library:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant ProtobufSerializer as "Protobuf Serializer"
    participant ProtoLib as "google.golang.org/protobuf"
    
    Note over App,ProtoLib: Marshal
    App->>ProtobufSerializer: Marshal(protoMsg)
    ProtobufSerializer->>ProtobufSerializer: Check if implements proto.Message
    alt Implements proto.Message
        ProtobufSerializer->>ProtoLib: proto.Marshal(protoMsg)
        ProtoLib-->>ProtobufSerializer: Protobuf bytes
        ProtobufSerializer-->>App: Protobuf bytes
    else Does not implement proto.Message
        ProtobufSerializer-->>App: ErrWrongValueType
    end
    
    Note over App,ProtoLib: Unmarshal
    App->>ProtobufSerializer: Unmarshal(bytes, protoMsg)
    ProtobufSerializer->>ProtobufSerializer: Check if implements proto.Message
    alt Implements proto.Message
        ProtobufSerializer->>ProtoLib: proto.Unmarshal(bytes, protoMsg)
        ProtoLib-->>ProtobufSerializer: Success/error
        ProtobufSerializer-->>App: Success/error
    else Does not implement proto.Message
        ProtobufSerializer-->>App: ErrWrongValueType
    end
```

The protobuf serializer:
- Requires messages to implement the `proto.Message` interface
- Needs protobuf definitions (.proto files) and generated Go code
- Provides more efficient binary serialization
- Offers better type safety
- Has schema versioning capabilities

Sources: [serialize/protobuf/protobuf.go:32-57]()

## JSON vs. Protobuf Comparison

| Feature | JSON | Protocol Buffers |
|---------|------|------------------|
| Format | Text-based | Binary |
| Human Readability | Yes | No |
| Size | Larger | Smaller |
| Performance | Slower | Faster |
| Schema Required | No | Yes |
| Type Safety | Limited | Strong |
| Language Support | Universal | Good (needs code generation) |
| Versioning Support | Limited | Strong |
| Integration Complexity | Low | Medium |

Sources: [serialize/json/json.go](), [serialize/protobuf/protobuf.go]()

## Choosing a Serializer

When deciding which serializer to use in your Nano application, consider the following factors:

1. **Performance Requirements**: If you need the highest performance, Protocol Buffers offers more efficient serialization and deserialization.

2. **Development Speed**: JSON is easier to work with during development since it doesn't require schema definitions or code generation.

3. **Schema Evolution**: If your message formats might change over time, Protocol Buffers provides better support for schema evolution.

4. **Human Readability**: If you need human-readable messages (e.g., for debugging), JSON is a better choice.

5. **Existing Systems**: Consider compatibility with existing systems that your application needs to communicate with.

## Integrating Serializers with Nano

The serialization system integrates with Nano's message processing pipeline. Here's how it fits into the overall architecture:

```mermaid
graph TD
    subgraph "Message Flow"
        ClientMessage["Client Message"]
        ServerResponse["Server Response"]
        
        subgraph "Nano Framework"
            MessageDecoding["Message Decoding"]
            Deserialization["Deserialization"]
            Handler["Message Handler"]
            Serialization["Serialization"]
            MessageEncoding["Message Encoding"]
        end
    end
    
    ClientMessage --> MessageDecoding
    MessageDecoding --> Deserialization
    Deserialization --> Handler
    Handler --> Serialization
    Serialization --> MessageEncoding
    MessageEncoding --> ServerResponse
    
    subgraph "Serialization System"
        SerializerInterface["Serializer Interface"]
        JSONImpl["JSON Implementation"]
        ProtobufImpl["Protobuf Implementation"]
    end
    
    SerializerInterface --> JSONImpl
    SerializerInterface --> ProtobufImpl
    
    Deserialization --> SerializerInterface
    Serialization --> SerializerInterface
```

Sources: [serialize/serializer.go](), [serialize/json/json.go](), [serialize/protobuf/protobuf.go]()

## Using JSON Serialization

To use JSON serialization in your Nano application:

1. Create a new JSON serializer:
```go
import "github.com/lonng/nano/serialize/json"

serializer := json.NewSerializer()
```

2. Use the serializer to marshal and unmarshal data:
```go
// Marshal data to JSON
type Message struct {
    Code int    `json:"code"`
    Data string `json:"data"`
}
msg := Message{Code: 200, Data: "success"}
data, err := serializer.Marshal(msg)

// Unmarshal JSON to data
var receivedMsg Message
err = serializer.Unmarshal(data, &receivedMsg)
```

JSON serialization works with any Go struct and doesn't require any special interfaces.

Sources: [serialize/json/json.go:31-44](), [serialize/json/json_test.go:12-29]()

## Using Protocol Buffers Serialization

To use Protocol Buffers in your Nano application:

1. Define your message formats in a `.proto` file:
```protobuf
syntax = "proto3";
package mygame;

message PlayerData {
    int32 id = 1;
    string name = 2;
    float x = 3;
    float y = 4;
}
```

2. Generate Go code from the protobuf definitions:
```
protoc --go_opt=paths=source_relative --go_out=. --proto_path=. *.proto
```

3. Create a new Protobuf serializer:
```go
import "github.com/lonng/nano/serialize/protobuf"

serializer := protobuf.NewSerializer()
```

4. Use the serializer to marshal and unmarshal data:
```go
// Marshal protobuf message
msg := &mygame.PlayerData{
    Id: 123,
    Name: "player1",
    X: 10.5,
    Y: 20.3,
}
data, err := serializer.Marshal(msg)

// Unmarshal to protobuf message
receivedMsg := &mygame.PlayerData{}
err = serializer.Unmarshal(data, receivedMsg)
```

Note that Protobuf serialization requires all messages to implement the `proto.Message` interface, which the generated code will do automatically.

Sources: [serialize/protobuf/protobuf.go:36-57](), [serialize/protobuf/protobuf_test.go:10-27](), [benchmark/testdata/test.proto:1-11]()

## Performance Considerations

When choosing a serialization format, performance is often an important factor. The Nano codebase includes benchmarks for both JSON and Protobuf serializers.

In general:

- Protocol Buffers provides better serialization and deserialization performance, especially for complex data structures.
- Protocol Buffers generates more compact binary output, reducing network bandwidth usage.
- JSON is slightly faster for very simple data structures but becomes less efficient as complexity increases.
- JSON has higher memory allocation overhead due to its text-based nature.

You can run the benchmarks in the codebase to compare the performance on your specific hardware:

```
go test -bench=. github.com/lonng/nano/serialize/json
go test -bench=. github.com/lonng/nano/serialize/protobuf
```

Sources: [serialize/json/json_test.go:31-59](), [serialize/protobuf/protobuf_test.go:29-57]()

## Summary

Nano provides a flexible serialization system with support for both JSON and Protocol Buffers formats. The choice between them depends on your specific requirements:

- Use JSON for simplicity, human readability, and when rapid development is a priority.
- Use Protocol Buffers for better performance, compact binary format, and strong schema evolution.

Both serializers implement the same interface, making it easy to switch between them if your requirements change over time.

For more information about how messages are processed through the system, see [Message Processing](#5).

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cluster/clusterpb/cluster_grpc.pb.go
- cluster/errors.go
- cluster/member.go
- internal/env/env.go
- options.go

</details>



This page documents the configuration options available in the Nano framework. Nano uses a functional options pattern to configure various aspects of the server and cluster behavior. Configuration is applied when initializing the application through option functions.

For information about serialization options, see [Serialization](#5.1). For details on clustering configuration, see [Clustering](#4).

## Overview of Configuration System

Nano uses a functional options pattern where configuration is applied by passing option functions to the `nano.Listen()` or `nano.Init()` methods. Each option function modifies specific settings in the underlying configuration structure.

```mermaid
flowchart TD
    A["Application"] -->|"nano.Listen(...options)"| B["Configuration Applied"]
    B --> C["Server Started"]
    
    D["Option Functions"] -->|"Modify"| E["cluster.Options Structure"]
    E --> B
    
    subgraph "Option Categories"
        F["Network Options"]
        G["Node Options"]
        H["Cluster Options"]
        I["Message Options"]
        J["Security Options"]
        K["Debug Options"]
    end
    
    F --> D
    G --> D
    H --> D
    I --> D
    J --> D
    K --> D
```

Sources: [options.go:19-20]()

## Configuration Options

### Network Configuration

These options control how Nano listens for connections and communicates with clients and other nodes.

| Option | Description | Default |
|--------|-------------|---------|
| `WithAdvertiseAddr` | Sets the address for cluster communication | None |
| `WithClientAddr` | Sets the address for client connections | None |
| `WithIsWebsocket` | Enables/disables WebSocket for the node | false |
| `WithWSPath` | Sets the WebSocket endpoint path | "/" |
| `WithTSLConfig` | Sets TLS certificate and key for secure connections | None |
| `WithGrpcOptions` | Sets gRPC dial options for inter-node communication | `grpc.WithInsecure()` |

Example usage:

```go
nano.Listen(":3250", 
    nano.WithIsWebsocket(true),
    nano.WithWSPath("/ws"),
    nano.WithAdvertiseAddr("example.com:3251")
)
```

Sources: [options.go:34-43](), [options.go:48-52](), [options.go:137-141](), [options.go:103-107](), [options.go:144-149](), [options.go:61-66]()

### Node Configuration

These options define the role and identity of a node in the Nano system.

| Option | Description | Default |
|--------|-------------|---------|
| `WithMaster` | Designates this node as a master node | false |
| `WithLabel` | Sets a label for this node in the cluster | "" |
| `WithNodeId` | Sets node ID for session ID generation | process ID |
| `WithComponents` | Sets the component system container | None |

Example usage:

```go
nano.Listen(":3250",
    nano.WithMaster(),
    nano.WithLabel("game-server-1"),
    nano.WithComponents(components)
)
```

Sources: [options.go:54-59](), [options.go:130-134](), [options.go:166-170](), [options.go:68-73]()

### Cluster Configuration

These options control how nodes in a cluster communicate and coordinate with each other.

| Option | Description | Default |
|--------|-------------|---------|
| `WithHeartbeatInterval` | Sets interval for cluster heartbeats | 30 seconds |
| `WithCustomerRemoteServiceRoute` | Sets custom routing for remote services | None |
| `WithUnregisterCallback` | Sets callback for member unregistration | None |

Example usage:

```go
nano.Listen(":3250",
    nano.WithHeartbeatInterval(15 * time.Second),
    nano.WithUnregisterCallback(func(member cluster.Member) {
        log.Println("Member unregistered:", member.MemberInfo().ID)
    })
)
```

Sources: [options.go:75-80](), [options.go:28-32](), [options.go:173-177](), [internal/env/env.go:57-63]()

### Message Processing Configuration

These options control how messages are processed, encoded, and routed within the system.

```mermaid
graph TB
    subgraph "Message Configuration"
        A["Incoming Message"]
        B["Pipeline"]
        C["Serializer"]
        D["Dictionary"]
        E["Handler"]
        
        A -->|"Process"| B
        B -->|"Deserialize"| C
        C -->|"Route Compression"| D
        B -->|"Route to"| E
    end
    
    F["WithPipeline()"] -->|"Configure"| B
    G["WithSerializer()"] -->|"Configure"| C
    H["WithDictionary()"] -->|"Configure"| D
```

| Option | Description | Default |
|--------|-------------|---------|
| `WithPipeline` | Sets the message processing pipeline | Default pipeline |
| `WithSerializer` | Sets the serialization method | protobuf |
| `WithDictionary` | Sets route compression dictionary | None |

Sources: [options.go:21-25](), [options.go:122-127](), [options.go:97-101](), [internal/env/env.go:62]()

### Debug and Performance Configuration

These options control debugging, logging, and performance tuning.

| Option | Description | Default |
|--------|-------------|---------|
| `WithDebugMode` | Enables debug mode | false |
| `WithLogger` | Overrides the default logger | internal logger |
| `WithTimerPrecision` | Sets scheduler timer precision | 1 second |

Example usage:

```go
nano.Listen(":3250",
    nano.WithDebugMode(),
    nano.WithTimerPrecision(100 * time.Millisecond)
)
```

Sources: [options.go:89-94](), [options.go:152-156](), [options.go:112-119](), [internal/env/env.go:45]()

### Security Configuration

These options control connection security and validation.

| Option | Description | Default |
|--------|-------------|---------|
| `WithCheckOriginFunc` | Sets function to check WebSocket origin | Allow all |
| `WithHandshakeValidator` | Sets function to validate client handshakes | Accept all |

Example usage:

```go
nano.Listen(":3250",
    nano.WithCheckOriginFunc(func(r *http.Request) bool {
        return r.Header.Get("Origin") == "https://example.com"
    }),
    nano.WithHandshakeValidator(func(session *session.Session, data []byte) error {
        // Validate handshake data
        return nil
    })
)
```

Sources: [options.go:83-87](), [options.go:159-163](), [internal/env/env.go:60-61]()

## Configuration Structure and Flow

The following diagram illustrates how configuration options flow through the Nano system to configure different components:

```mermaid
classDiagram
    class "nano.Option" {
        <<function>>
        +Apply(*cluster.Options)
    }
    
    class "cluster.Options" {
        +ClientAddr string
        +AdvertiseAddr string
        +IsMaster bool
        +Components *component.Components
        +IsWebsocket bool
        +Label string
        +TSLCertificate string
        +TSLKey string
        +Pipeline pipeline.Pipeline
    }
    
    class "env" {
        +Debug bool
        +Heartbeat time.Duration
        +TimerPrecision time.Duration
        +Serializer serialize.Serializer
        +CheckOrigin func(*http.Request) bool
        +HandshakeValidator func(*session.Session, []byte) error
        +WSPath string
    }
    
    "nano.Option" --> "cluster.Options" : Modifies
    "nano.Option" --> "env" : Some options modify
    
    class "Application" {
        +Initialize()
        +Configure(options ...Option)
        +Start()
    }
    
    "Application" --> "nano.Option" : Uses
```

Sources: [options.go:19-20](), [internal/env/env.go:35-53]()

## Default Values

Nano provides sensible defaults for many configuration options:

| Option | Default Value | Source |
|--------|---------------|--------|
| Heartbeat interval | 30 seconds | [internal/env/env.go:58]() |
| Debug mode | false | [internal/env/env.go:59]() |
| WebSocket origin check | Allow all origins | [internal/env/env.go:60]() |
| Handshake validator | Accept all handshakes | [internal/env/env.go:61]() |
| Serializer | Protobuf | [internal/env/env.go:62]() |
| Timer precision | 1 second | [internal/env/env.go:45]() |

Sources: [internal/env/env.go:56-63]()

## Configuration Examples

### Basic WebSocket Server

```go
nano.Listen(":3250",
    nano.WithIsWebsocket(true),
    nano.WithDebugMode()
)
```

### Master Node in Cluster

```go
nano.Listen(":3250",
    nano.WithMaster(),
    nano.WithAdvertiseAddr("master.example.com:3250"),
    nano.WithHeartbeatInterval(15 * time.Second)
)
```

### Game Server Node with TLS

```go
nano.Listen(":3250",
    nano.WithTSLConfig("cert.pem", "key.pem"),
    nano.WithLabel("game-server"),
    nano.WithSerializer(json.NewSerializer()),
    nano.WithComponents(components)
)
```

## Best Practices

1. **Always configure the node type** - Use `WithMaster()` for master nodes to ensure proper cluster operation.

2. **Set appropriate heartbeat intervals** for your network environment - The default is 30 seconds, but you may need to adjust this for high-latency networks.

3. **Use TLS in production** - Configure TLS certificates using `WithTSLConfig()` for secure client communications.

4. **Choose appropriate serialization** - Protobuf (default) is efficient for bandwidth, but JSON might be easier for debugging.

5. **Set a custom node ID in distributed environments** - Use `WithNodeId()` to ensure unique session IDs across multiple nodes.

6. **Configure appropriate timer precision** - The default is 1 second, but you may need higher precision for certain applications.

---

# Page: Scheduler and Timer

# Scheduler and Timer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- component/method.go
- component/options.go
- examples/cluster/master/topic_service.go
- examples/cluster/master/web/index.html
- scheduler/scheduler.go
- scheduler/timer.go
- session/router.go

</details>



The Nano framework provides a scheduler and timer system to handle task scheduling and execution of time-based operations. This page documents the scheduler and timer components, how they work together, and how to use them in your Nano applications.

## 1. Overview

The scheduler and timer system in Nano serves two primary purposes:

1. Executing tasks in a controlled, sequential manner through a dedicated goroutine
2. Running functions at specified intervals or after specific delays

This system is designed to ensure that time-based operations execute reliably while providing protection against panics and ensuring proper cleanup of resources.

Sources: [scheduler/scheduler.go:21-101](), [scheduler/timer.go:21-217]()

## 2. Scheduler System

### 2.1 Purpose and Design

The scheduler provides a single-threaded execution environment for tasks. It handles the execution of both timer callbacks and arbitrary tasks that need to be executed in a sequential manner. This design prevents race conditions that might occur if these operations were executed concurrently across multiple goroutines.

```mermaid
flowchart TD
    subgraph "Scheduler System"
        direction LR
        chTasks["chTasks channel"]
        ticker["Environment Timer"]
        scheduler["Sched() function"]
        cron["cron() function"]
        
        chTasks --> scheduler
        ticker --> scheduler
        scheduler --> cron
    end
    
    subgraph "External Components"
        components["Nano Components"]
        components -- "PushTask()" --> chTasks
    end
    
    subgraph "Timer System"
        timerManager["timerManager"]
        cron -- "Process timers" --> timerManager
    end
```

The scheduler runs in a dedicated goroutine and processes tasks from a channel. It also invokes the `cron()` function periodically to process timers.

Sources: [scheduler/scheduler.go:38-101]()

### 2.2 Main Components

- **Task**: A function type that represents an executable task with no parameters and no return value
- **LocalScheduler**: An interface that defines a `Schedule` method for scheduling tasks
- **Scheduler functions**:
  - `Sched()`: Starts the scheduler
  - `Close()`: Stops the scheduler
  - `PushTask(task Task)`: Adds a task to the scheduler's execution queue

The scheduler uses several internal channels:
- `chTasks`: Queue for tasks to be executed
- `chDie`: Signal to stop the scheduler
- `chExit`: Signal that the scheduler has stopped

Sources: [scheduler/scheduler.go:38-100]()

### 2.3 Usage

The scheduler is typically started when the Nano application begins, and it runs until the application shuts down. Tasks can be pushed to the scheduler from any goroutine:

```go
// Push a task to the scheduler
scheduler.PushTask(func() {
    // Task code here
})
```

The scheduler provides panic protection through the `try()` function, which catches and logs panics without crashing the application.

Sources: [scheduler/scheduler.go:55-62](), [scheduler/scheduler.go:98-100]()

## 3. Timer System

### 3.1 Purpose and Design

The timer system builds on top of the scheduler to provide time-based function execution. It allows functions to be executed:
- After a specified delay
- At regular intervals
- A specified number of times
- When a condition is met

```mermaid
classDiagram
    class Timer {
        +id int64
        +fn TimerFunc
        +createAt int64
        +interval time.Duration
        +condition TimerCondition
        +elapse int64
        +closed int32
        +counter int
        +ID() int64
        +Stop()
    }
    
    class TimerManager {
        +incrementID int64
        +timers map[int64]*Timer
        +closingTimer []int64
        +createdTimer []*Timer
    }
    
    class TimerFunc {
        <<function>>
    }
    
    class TimerCondition {
        <<interface>>
        +Check(now time.Time) bool
    }
    
    TimerManager "1" --> "*" Timer : manages
    Timer --> "1" TimerFunc : executes
    Timer --> "0..1" TimerCondition : checked by
```

All timers are managed by a global `timerManager` that keeps track of active timers and handles their lifecycle.

Sources: [scheduler/timer.go:33-47](), [scheduler/timer.go:51-72]()

### 3.2 Types of Timers

Nano provides several functions to create different types of timers:

1. **Recurring Timers** - `NewTimer(interval, fn)`: Executes a function repeatedly at a specified interval
2. **Counted Timers** - `NewCountTimer(interval, count, fn)`: Executes a function a specific number of times at the given interval
3. **One-time Timers** - `NewAfterTimer(duration, fn)`: Executes a function once after a specified duration
4. **Condition-based Timers** - `NewCondTimer(condition, fn)`: Executes a function when a specified condition is met

Sources: [scheduler/timer.go:159-217]()

### 3.3 Timer Lifecycle

```mermaid
flowchart LR
    subgraph "Timer Creation"
        new["NewTimer()"]
        newCount["NewCountTimer()"]
        newAfter["NewAfterTimer()"]
        newCond["NewCondTimer()"]
    end
    
    subgraph "Timer Registration"
        create["Create Timer object"]
        register["Add to createdTimer list"]
    end
    
    subgraph "Timer Execution"
        cronFunc["cron() function"]
        addTimers["Add new timers to timerManager"]
        checkTimers["Check timer conditions"]
        execute["Execute timer functions"]
        decrement["Decrement counter if needed"]
        cleanup["Mark completed timers for cleanup"]
    end
    
    subgraph "Timer Cleanup"
        removeTimers["Remove completed timers"]
    end
    
    new --> create
    newCount --> create
    newAfter --> create
    newCond --> create
    create --> register
    register --> addTimers
    
    addTimers --> checkTimers
    checkTimers --> execute
    execute --> decrement
    decrement --> cleanup
    cleanup --> removeTimers
```

1. **Creation**: When a timer is created, it's added to a temporary list of created timers
2. **Registration**: During the next tick of the scheduler, these new timers are registered with the timer manager
3. **Execution**: When a timer is due to execute, its function is called within a protected context
4. **Cleanup**: Timers that have completed their executions are marked for removal and cleaned up on the next tick

Sources: [scheduler/timer.go:93-157](), [scheduler/timer.go:174-217]()

### 3.4 Timer Usage Examples

#### Recurring Timer
```go
// Create a timer that executes every 5 seconds indefinitely
timer := scheduler.NewTimer(5*time.Second, func() {
    // This function will be called every 5 seconds
})
```

#### Counted Timer
```go
// Create a timer that executes 10 times, every 1 second
timer := scheduler.NewCountTimer(1*time.Second, 10, func() {
    // This function will be called 10 times at 1-second intervals
})
```

#### One-time Timer
```go
// Create a timer that executes once after 30 seconds
timer := scheduler.NewAfterTimer(30*time.Second, func() {
    // This function will be called once after 30 seconds
})
```

#### Condition-based Timer

For condition-based timers, you need to implement the `TimerCondition` interface:

```go
type MyCondition struct {
    // condition state
}

func (c *MyCondition) Check(now time.Time) bool {
    // Return true when the condition is met
    return true
}

// Create a timer that executes when the condition is met
timer := scheduler.NewCondTimer(&MyCondition{}, func() {
    // This function will be called when the condition is met
})
```

All timers can be stopped manually using the `Stop()` method:

```go
timer.Stop()  // Stops the timer
```

Sources: [scheduler/timer.go:78-90](), [scheduler/timer.go:159-217]()

## 4. Integration with Component System

The scheduler and timer system integrates with Nano's component system through the scheduler options in component configuration.

```mermaid
flowchart TD
    subgraph "Component System"
        component["Component"]
        handlers["Handlers"]
        options["Component Options"]
    end
    
    subgraph "Scheduler System"
        scheduler["Scheduler"]
        timer["Timer"]
    end
    
    options -- "WithSchedulerName()" --> scheduler
    component --> handlers
    handlers -- "Execute timed tasks" --> timer
    timer -- "Execute handlers" --> handlers
```

Components can be configured to use a specific scheduler name:

```go
component.Register(myComponent, component.WithSchedulerName("customScheduler"))
```

This allows components to have their handlers executed in specific scheduler contexts, which can be useful for organizing handler execution by logical domain.

Sources: [component/options.go:21-54]()

## 5. Best Practices

### 5.1 Use Cases

The scheduler and timer system is particularly useful for:

1. **Regular maintenance tasks** - Cleaning up expired data, updating cached information
2. **Delayed processing** - Executing operations after a specific delay
3. **Game mechanics** - Time-based events, cooldowns, periodic effects
4. **Rate limiting** - Controlling the frequency of certain operations

### 5.2 Performance Considerations

- **Timer Precision**: The precision of timers is determined by the `env.TimerPrecision` setting, which controls how frequently the `cron()` function is called. Higher precision means more frequent checking but also higher CPU usage.
- **Timer Function Execution Time**: Timer functions should be relatively quick to execute. Long-running operations should be offloaded to a separate goroutine to avoid blocking the scheduler.
- **Number of Timers**: While the system can handle many timers, having an extremely large number of active timers can impact performance as each must be checked on every tick.

### 5.3 Error Handling

Timer functions and scheduled tasks execute within a protected context that catches and logs panics, preventing them from crashing the application. However, you should still handle errors appropriately within your timer functions.

Sources: [scheduler/scheduler.go:55-62](), [scheduler/timer.go:93-101]()

## 6. Summary

The scheduler and timer system in Nano provides a robust foundation for time-based operations and sequential task execution. By leveraging this system, you can implement reliable time-dependent features in your application while maintaining control over execution flow and error handling.

For more information about how this system integrates with other parts of the Nano framework, see:
- [Component System](#2) for details on component architecture
- [Configuration](#6) for information on configuring the timer precision

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/cluster/main.go
- examples/demo/chat/main.go
- examples/demo/chat/web/index.html
- examples/demo/chat/web/starx-wsclient.js
- examples/demo/tadpole/main.go
- mock/network_entity_test.go
- pipeline/pipeline.go

</details>



This page provides an overview of the example applications included with the Nano framework. These examples demonstrate how to implement different patterns and architectures using Nano's features. For details about the framework's core concepts, see [Key Concepts](#1.1).

## Overview of Example Applications

Nano includes several example applications that showcase different aspects of the framework:

1. **Chat Demo** - A simple chat application demonstrating core communication patterns
2. **Cluster Demo** - A distributed application showing Nano's clustering capabilities
3. **Tadpole Demo** - A WebSocket-based interactive application

The following diagram shows the relationship between these examples and the key Nano features they demonstrate:

```mermaid
graph TD
    subgraph "Nano Example Applications"
        Chat["Chat Demo"]
        Cluster["Cluster Demo"]
        Tadpole["Tadpole Demo"]
    end

    subgraph "Key Features Demonstrated"
        Components["Component System"]
        Sessions["Session Management"]
        Groups["Group Management"]
        Messaging["Message Passing"]
        ClusterFeature["Clustering"]
        WebSocket["WebSocket Communication"]
        Pipeline["Message Pipeline"]
        Serialization["JSON Serialization"]
    end

    Chat --> Components
    Chat --> Sessions
    Chat --> Groups
    Chat --> Messaging
    Chat --> WebSocket
    Chat --> Pipeline
    Chat --> Serialization

    Cluster --> ClusterFeature
    Cluster --> Components
    Cluster --> Sessions
    Cluster --> Messaging
    
    Tadpole --> Components
    Tadpole --> WebSocket
    Tadpole --> Serialization
```

Sources: [examples/demo/chat/main.go](), [examples/cluster/main.go](), [examples/demo/tadpole/main.go]()

## Chat Demo

The Chat Demo is a simple application that demonstrates the core features of Nano, including component-based architecture, session management, and group communication.

### Architecture Overview

```mermaid
graph TD
    Client["Web Client"]
    WebSocket["WebSocket Server"]
    RoomManager["RoomManager Component"]
    Room["Room (Group)"]
    Session["Client Session"]
    Pipeline["Message Pipeline"]
    
    Client <--> |"WebSocket"| WebSocket
    WebSocket --> Pipeline
    Pipeline --> RoomManager
    RoomManager --> Room
    Room --> |"Broadcast"| Session
    Session --> |"Push"| Client
    
    subgraph "Server Side"
        WebSocket
        RoomManager
        Room
        Session
        Pipeline
    end
```

Sources: [examples/demo/chat/main.go:10-16](), [examples/demo/chat/main.go:136-162]()

### Core Components

The Chat demo consists of these main components:

1. **RoomManager**: Central component that manages rooms and handles joining/messaging
2. **Room**: Contains a group of sessions that can receive broadcast messages
3. **Stats Component**: Tracks message traffic (inbound/outbound bytes)
4. **Web Client**: HTML/JavaScript interface for interacting with the server

| Component | Role | Key Methods |
|-----------|------|-------------|
| RoomManager | Manages chat rooms and users | `Join()`, `Message()` |
| Room | Groups users together | Uses Nano's group system for broadcasts |
| Stats | Monitors message traffic | `outbound()`, `inbound()` |

Sources: [examples/demo/chat/main.go:18-57]()

### Message Flow

The following diagram shows the message flow between client and server in the Chat demo:

```mermaid
sequenceDiagram
    participant Client as "Web Client"
    participant Server as "Nano Server"
    participant Room as "Room Component"
    participant Group as "Group"
    
    Client->>Server: Request "room.join"
    Server->>Room: Join(session, msg)
    Room->>Group: Add(session)
    Room->>Client: Push "onMembers" (all members)
    Room->>Group: Broadcast "onNewUser"
    Group-->>Client: Push to all clients
    
    Client->>Server: Notify "room.message"
    Server->>Room: Message(session, msg)
    Room->>Group: Broadcast "onMessage"
    Group-->>Client: Push to all clients
```

Sources: [examples/demo/chat/main.go:105-134]()

### Implementation Details

#### RoomManager Component

The RoomManager component extends `component.Base` and manages chat rooms:

- It maintains a map of rooms by ID
- Handles user join requests and adds sessions to room groups
- Processes and broadcasts chat messages
- Uses a scheduler timer to periodically log room statistics

```
type RoomManager struct {
    component.Base
    timer *scheduler.Timer
    rooms map[int]*Room
}
```

Sources: [examples/demo/chat/main.go:23-28](), [examples/demo/chat/main.go:82-86](), [examples/demo/chat/main.go:89-103]()

#### Message Pipeline

The Chat demo shows how to use Nano's message pipeline to process messages:

```mermaid
graph LR
    Inbound["Inbound Message"]
    Outbound["Outbound Message"]
    StatsIn["Stats.inbound()"]
    StatsOut["Stats.outbound()"]
    Handler["Handler Processing"]
    
    Inbound --> StatsIn
    StatsIn --> Handler
    Handler --> StatsOut
    StatsOut --> Outbound
```

The pipeline components track message traffic statistics by counting bytes:

Sources: [examples/demo/chat/main.go:60-68](), [examples/demo/chat/main.go:145-148]()

### How to Run the Chat Demo

To run the Chat demo:

1. Navigate to the chat demo directory
2. Run `go run main.go`
3. Open a web browser to `http://localhost:3250/web/`
4. Enter a nickname and start sending messages

The demo runs an HTTP server on port 3250 with WebSocket support and serves the web client interface.

Sources: [examples/demo/chat/main.go:150-161](), [examples/demo/chat/web/index.html:61-66]()

## Cluster Demo

The Cluster Demo demonstrates Nano's distributed architecture capabilities with separate master, gate, and chat nodes.

### Cluster Architecture

```mermaid
graph TD
    subgraph "Cluster Demo Architecture"
        Client["Web Client"]
        
        subgraph "Gate Node"
            GateComp["Gate Component"]
            WSHandler["WebSocket Handler"]
        end
        
        subgraph "Master Node"
            MasterComp["Master Component"]
            NodeRegistry["Node Registry"]
        end
        
        subgraph "Chat Node"
            ChatComp["Chat Component"]
            ChatRoom["Chat Room"]
        end
        
        Client <--> |"WebSocket"| WSHandler
        WSHandler --> GateComp
        GateComp <--> |"gRPC"| MasterComp
        ChatComp <--> |"gRPC"| MasterComp
        GateComp <--> |"gRPC"| ChatComp
    end
```

Sources: [examples/cluster/main.go:21-81](), [examples/cluster/main.go:88-184]()

### Node Types

The Cluster Demo consists of three node types:

1. **Master Node**: Coordinates the cluster and manages node registration
2. **Gate Node**: Handles WebSocket connections from clients and routes messages
3. **Chat Node**: Contains the actual business logic for chat functionality

| Node Type | Role | Configuration |
|-----------|------|--------------|
| Master | Cluster coordinator | Standalone server with node registry |
| Gate | Client gateway | WebSocket server that forwards to backend |
| Chat | Business logic | Backend server with chat implementation |

Sources: [examples/cluster/main.go:88-121](), [examples/cluster/main.go:123-156](), [examples/cluster/main.go:158-184]()

### Running the Cluster Demo

The Cluster Demo uses a command-line interface to start different node types:

```
# Start master node
go run main.go master --listen 127.0.0.1:34567

# Start gate node
go run main.go gate --master 127.0.0.1:34567 --listen 127.0.0.1:3250 --gate-address 127.0.0.1:3250

# Start chat node
go run main.go chat --master 127.0.0.1:34567 --listen 127.0.0.1:3251
```

Each node type has its own command and specific parameters to configure networking.

Sources: [examples/cluster/main.go:21-81]()

### Implementation Details

The Cluster Demo shows how to configure Nano for clustered deployment:

- Master node uses `nano.WithMaster()` to enable master mode
- Gate node uses `nano.WithAdvertiseAddr()` to connect to master
- Chat node also connects to master and registers its handlers
- All nodes use the same JSON serializer for consistency

#### Master Node Configuration

```mermaid
graph LR
    Start["nano.Listen()"]
    Master["WithMaster()"]
    Components["WithComponents(master.Services)"]
    Serializer["WithSerializer(json.NewSerializer())"]
    Debug["WithDebugMode()"]
    
    Start --> Master
    Start --> Components
    Start --> Serializer
    Start --> Debug
```

Sources: [examples/cluster/main.go:110-117]()

#### Client-Server Communication

Communication between components flows:
- Web client connects to Gate node via WebSocket
- Gate forwards messages to appropriate Chat node
- Chat node processes messages and returns responses through Gate
- Gate delivers responses back to client

Sources: [examples/cluster/main.go:144-153](), [examples/cluster/main.go:176-180]()

## Tadpole Demo

The Tadpole Demo is a simpler example that demonstrates basic WebSocket integration with Nano.

```mermaid
graph TD
    Client["Web Client"]
    Server["Nano Server"]
    Manager["Manager Component"]
    World["World Component"]
    
    Client <--> |"WebSocket"| Server
    Server --> Manager
    Server --> World
    
    subgraph "Components"
        Manager
        World
    end
```

The Tadpole Demo:
- Registers two components: Manager and World
- Uses WebSocket for client communication
- Configures JSON serialization
- Serves static files from the /static directory

Sources: [examples/demo/tadpole/main.go:15-57]()

## Common Patterns Across Examples

All the examples demonstrate these common Nano patterns:

1. **Component Registration**: Components are registered with the Nano server
2. **WebSocket Configuration**: Most examples use WebSocket for client communication
3. **JSON Serialization**: Examples use JSON for data serialization
4. **Static File Serving**: Web clients are served via integrated HTTP servers
5. **Session Management**: Session lifecycle management is demonstrated

```mermaid
graph TD
    subgraph "Common Nano Patterns"
        Components["1. Register Components"]
        Options["2. Configure Options"]
        Listen["3. Start Server"]
        Handle["4. Process Messages"]
    end
    
    Components --> Options
    Options --> Listen
    Listen --> Handle
    
    subgraph "Configuration Options"
        WithWS["WithIsWebsocket()"]
        WithComponents["WithComponents()"]
        WithSerializer["WithSerializer()"]
        WithDebug["WithDebugMode()"]
    end
    
    Options --> WithWS
    Options --> WithComponents
    Options --> WithSerializer
    Options --> WithDebug
```

Sources: [examples/demo/chat/main.go:136-162](), [examples/cluster/main.go:110-117](), [examples/cluster/main.go:144-153](), [examples/demo/tadpole/main.go:38-57]()

---

# Page: Chat Demo

# Chat Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/get_started.md
- examples/demo/chat/main.go
- examples/demo/chat/web/index.html
- examples/demo/chat/web/starx-wsclient.js

</details>



## Purpose and Overview

The Chat Demo is a simple real-time chat application that demonstrates the core functionality of the Nano framework. This example showcases how to build a basic real-time application with minimal code using Nano's component system, session management, and group broadcasting capabilities. 

This page focuses specifically on the implementation and architecture of the chat example. For information about clustering capabilities, see [Cluster Demo](#8.2). For component system fundamentals, see [Component System](#2).

## Architecture Overview

The Chat Demo implements a straightforward client-server architecture with WebSocket communication. The server manages user sessions and message broadcasting, while the client provides a simple web interface for sending and receiving messages.

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Client Side"
        WebUI["Web UI (Vue.js)"]
        WSClient["WebSocket Client"]
    end

    subgraph "Server Side"
        WSHandler["WebSocket Handler"]
        RoomManager["RoomManager Component"]
        Room["Room (Group Container)"]
        StatTracker["Stats Component"]
    end

    WebUI --> |"User Messages"| WSClient
    WSClient <--> |"WebSocket Connection"| WSHandler
    WSHandler --> RoomManager
    RoomManager --> Room
    Room --> |"Broadcast Messages"| WSHandler
    WSHandler --> |"Traffic Monitoring"| StatTracker
```

Sources: [examples/demo/chat/main.go:1-162](), [examples/demo/chat/web/index.html:1-69]()

## Key Components

### Server-Side Components

The server implementation is built around two main components:

1. **RoomManager**: Manages chat room operations and user sessions
2. **Stats**: Tracks message traffic for monitoring purposes

#### RoomManager Component

```mermaid
classDiagram
    class RoomManager {
        +Base: component.Base
        +timer: *scheduler.Timer
        +rooms: map[int]*Room
        +AfterInit()
        +Join(session, msg)
        +Message(session, msg)
    }
    
    class Room {
        +group: *nano.Group
    }
    
    class Group {
        +Add(session)
        +Leave(session)
        +Members()
        +Broadcast(route, msg)
    }
    
    RoomManager "1" *-- "*" Room : manages
    Room "1" *-- "1" Group : contains
```

Sources: [examples/demo/chat/main.go:18-58]()

The `RoomManager` component is responsible for:
- Creating and managing chat rooms
- Handling user join requests
- Processing and broadcasting chat messages
- Managing user sessions when they disconnect

### Message Types

The server defines several message structures for communication:

| Message Type | Purpose | Structure |
|--------------|---------|-----------|
| UserMessage | Chat message from user | `{name: string, content: string}` |
| NewUser | Notification of new user | `{content: string}` |
| AllMembers | List of all room members | `{members: []int64}` |
| JoinResponse | Response to join request | `{code: int, result: string}` |

Sources: [examples/demo/chat/main.go:30-50]()

## Message Flow

The following diagram illustrates the flow of messages in the Chat Demo:

```mermaid
sequenceDiagram
    participant Client as "Web Client"
    participant Server as "Nano Server"
    participant Room as "Room Component"
    participant Group as "Group"
    
    Client->>Server: Connect (WebSocket)
    Client->>Server: Request "room.join"
    Server->>Room: Join(session, msg)
    Room->>Group: Add(session)
    Room->>Client: Push "onMembers" with existing members
    Room->>Group: Broadcast "onNewUser"
    Group-->>Client: Push notification to all clients
    Room->>Client: Response with success
    
    Note over Client,Group: Chat Message Flow
    
    Client->>Server: Notify "room.message" with UserMessage
    Server->>Room: Message(session, msg)
    Room->>Group: Broadcast "onMessage" with UserMessage
    Group-->>Client: Push message to all clients
```

Sources: [examples/demo/chat/main.go:106-134](), [examples/demo/chat/web/index.html:31-41]()

## Implementation Details

### Server Implementation

The server is implemented using the following key components:

1. **Room Structure**: Contains a `nano.Group` which manages multiple sessions
   ```go
   type Room struct {
       group *nano.Group
   }
   ```

2. **RoomManager Component**: Handles room operations with the following methods:
   - `AfterInit()`: Sets up session closed event handler
   - `Join()`: Handles user join requests
   - `Message()`: Processes and broadcasts chat messages

3. **Session Lifecycle Management**: When a session is closed, the user is removed from the room group

Sources: [examples/demo/chat/main.go:80-134]()

### Client Implementation

The client is a simple web application built with:

1. **Vue.js**: Provides the UI and data binding
2. **Nano WebSocket Client**: Handles communication with the server

The client sends and receives several types of messages:

- **Request**: `room.join` - Join the chat room
- **Notify**: `room.message` - Send a chat message
- **Push Handlers**:
  - `onMessage` - Receive chat messages
  - `onNewUser` - Notification when a new user joins
  - `onMembers` - List of current room members

Sources: [examples/demo/chat/web/index.html:18-66]()

## Starting the Application

The main function sets up the Nano server with the following configuration:

```go
nano.Listen(":3250",
    nano.WithIsWebsocket(true),
    nano.WithPipeline(pip),
    nano.WithCheckOriginFunc(func(_ *http.Request) bool { return true }),
    nano.WithWSPath("/nano"),
    nano.WithDebugMode(),
    nano.WithSerializer(json.NewSerializer()),
    nano.WithComponents(components),
)
```

This configures the server to:
- Listen on port 3250
- Use WebSocket for communication
- Enable debug mode
- Use JSON serialization
- Serve static web files
- Register the RoomManager component

Sources: [examples/demo/chat/main.go:136-162]()

## Key Framework Concepts Demonstrated

The Chat Demo effectively demonstrates several core concepts of the Nano framework:

### 1. Component-Based Architecture

The demo shows how to create and register components with handler methods. The `RoomManager` component contains handlers for joining rooms and sending messages.

### 2. Session Management

Sessions are used to track user connections. When users connect, they are assigned a session that maintains their state for the duration of their connection.

### 3. Group Broadcasting

The `nano.Group` system is used to efficiently broadcast messages to all users in a room without having to individually send messages to each client.

### 4. Event-Driven Communication

The demo uses Nano's event system for communication between server and client, with defined routes for messages.

## Summary

The Chat Demo provides a practical example of how to implement a real-time application using the Nano framework. With less than 200 lines of server code, it demonstrates session management, component architecture, and broadcasting capabilities - all essential patterns for building more complex real-time applications.

This demo serves as an excellent starting point for understanding how Nano works and how to implement basic functionality before moving on to more complex applications like clustered systems.

Sources: [README.md:90-93](), [docs/get_started.md:1-217]()

---

# Page: Cluster Demo

# Cluster Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/cluster/chat/chat_service.go
- examples/cluster/chat/init.go
- examples/cluster/gate/gate_service.go
- examples/cluster/main.go
- examples/cluster/protocol/rpc.go

</details>



## Purpose and Overview

The Cluster Demo is a practical implementation that showcases Nano's distributed architecture capabilities. This example demonstrates how to build a simple chat application that operates across multiple server nodes, illustrating Nano's clustering features, inter-node communication, and session management in a distributed environment.

For information about the single-server implementation, see [Chat Demo](#8.1). For more details about clustering concepts, see [Clustering](#4).

## Architecture Overview

The Cluster Demo implements a distributed architecture with three distinct node types:

```mermaid
graph TD
    Client["Client (Browser)"] <--"WebSocket"--> Gate["Gate Node"]
    Gate <--"gRPC"--> Master["Master Node"]
    Chat["Chat Node"] <--"gRPC"--> Master
    Gate <--"gRPC"--> Chat
    
    subgraph "Master Node"
        MasterService["TopicService"]
        MemberRegistry["Member Registry"]
    end
    
    subgraph "Gate Node"
        BindService["BindService"]
        WSHandler["WebSocket Handler"]
    end
    
    subgraph "Chat Node"
        RoomService["RoomService"]
        ChatGroup["nano.Group (all-users)"]
    end
```

Sources: [examples/cluster/main.go:21-184](), [examples/cluster/gate/gate_service.go:1-43](), [examples/cluster/chat/chat_service.go:1-60]()

### Node Types and Responsibilities

| Node Type | Primary Responsibilities |
|-----------|--------------------------|
| Master    | Manages the cluster, tracks member nodes, coordinates communication |
| Gate      | Handles client connections via WebSockets, forwards requests to backend nodes |
| Chat      | Contains business logic, manages chat rooms and message broadcasting |

## Component Structure

```mermaid
classDiagram
    class BindService {
        +nextGateUid int64
        +Login(session, LoginRequest) error
        +BindChatServer(session, []byte) error
    }
    
    class RoomService {
        +group *nano.Group
        +JoinRoom(session, JoinRoomRequest) error
        +SyncMessage(session, SyncMessage) error
        +userDisconnected(session)
    }
    
    class Protocol {
        <<package>>
        +NewUserRequest
        +JoinRoomRequest
        +MasterStats
    }
    
    class Gate {
        <<package>>
        +Services *component.Components
    }
    
    class Chat {
        <<package>>
        +Services *component.Components
        +OnSessionClosed(session)
    }
    
    Gate --> BindService : contains
    Chat --> RoomService : contains
    BindService ..> Protocol : uses
    RoomService ..> Protocol : uses
```

Sources: [examples/cluster/gate/gate_service.go:1-43](), [examples/cluster/chat/chat_service.go:1-60](), [examples/cluster/protocol/rpc.go:1-16]()

## Node Implementation

### Master Node

The Master node is the central registry for the cluster, coordinating communication between nodes.

```go
nano.Listen(listen,
    nano.WithMaster(),
    nano.WithComponents(master.Services),
    nano.WithSerializer(json.NewSerializer()),
    nano.WithDebugMode(),
    nano.WithUnregisterCallback(func(m cluster.Member) {
        log.Println("Todo alarm unregister:", m.String())
    }),
)
```

The Master node also serves a web UI for monitoring the cluster status on port 12345.

Sources: [examples/cluster/main.go:88-120]()

### Gate Node

The Gate node serves as the entry point for clients, managing WebSocket connections and authentication.

```go
nano.Listen(listen,
    nano.WithAdvertiseAddr(masterAddr),
    nano.WithClientAddr(gateAddr),
    nano.WithComponents(gate.Services),
    nano.WithSerializer(json.NewSerializer()),
    nano.WithIsWebsocket(true),
    nano.WithWSPath("/nano"),
    nano.WithCheckOriginFunc(func(_ *http.Request) bool { return true }),
    nano.WithDebugMode(),
    nano.WithNodeId(2), // for multiple gate nodes
)
```

The `BindService` component handles user login and creates unique IDs for new users:

```go
func (bs *BindService) Login(s *session.Session, msg *LoginRequest) error {
    bs.nextGateUid++
    uid := bs.nextGateUid
    request := &protocol.NewUserRequest{
        Nickname: msg.Nickname,
        GateUid:  uid,
    }
    if err := s.RPC("TopicService.NewUser", request); err != nil {
        return errors.Trace(err)
    }
    return s.Response(&LoginResponse{})
}
```

Sources: [examples/cluster/main.go:123-156](), [examples/cluster/gate/gate_service.go:10-39]()

### Chat Node

The Chat node implements the business logic for the chat application, handling room management and message distribution.

```go
nano.Listen(listen,
    nano.WithAdvertiseAddr(masterAddr),
    nano.WithComponents(chat.Services),
    nano.WithSerializer(json.NewSerializer()),
    nano.WithDebugMode(),
)
```

The `RoomService` manages user groups and message broadcasting:

```go
func (rs *RoomService) JoinRoom(s *session.Session, msg *protocol.JoinRoomRequest) error {
    if err := s.Bind(msg.MasterUid); err != nil {
        return errors.Trace(err)
    }

    broadcast := &protocol.NewUserBroadcast{
        Content: fmt.Sprintf("User user join: %v", msg.Nickname),
    }
    if err := rs.group.Broadcast("onNewUser", broadcast); err != nil {
        return errors.Trace(err)
    }
    return rs.group.Add(s)
}

func (rs *RoomService) SyncMessage(s *session.Session, msg *SyncMessage) error {
    // Send an RPC to master server to stats
    if err := s.RPC("TopicService.Stats", &protocol.MasterStats{Uid: s.UID()}); err != nil {
        return errors.Trace(err)
    }

    // Sync message to all members in this room
    return rs.group.Broadcast("onMessage", msg)
}
```

Sources: [examples/cluster/main.go:158-184](), [examples/cluster/chat/chat_service.go:14-52]()

## Message Flow

The following diagram illustrates the message flow through the cluster for common operations:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Gate as "Gate Node (BindService)"
    participant Master as "Master Node (TopicService)"
    participant Chat as "Chat Node (RoomService)"
    
    Client->>Gate: "Login(nickname)"
    Gate->>Master: "RPC TopicService.NewUser"
    Master->>Chat: "RPC RoomService.JoinRoom"
    Chat->>Chat: "group.Add(session)"
    Chat-->>Client: "Broadcast(onNewUser)"
    
    Client->>Gate: "SyncMessage(content)"
    Gate->>Chat: "Forward to RoomService.SyncMessage"
    Chat->>Master: "RPC TopicService.Stats"
    Chat-->>Client: "group.Broadcast(onMessage)"
```

Sources: [examples/cluster/gate/gate_service.go:28-39](), [examples/cluster/chat/chat_service.go:25-52]()

## Protocol Definitions

The protocol package defines the message structures used for communication between nodes:

| Message Type | Purpose | Fields |
|--------------|---------|--------|
| NewUserRequest | Sent from Gate to Master when a user logs in | Nickname, GateUid |
| JoinRoomRequest | Sent from Master to Chat to add user to a room | Nickname, GateUid, MasterUid |
| MasterStats | Sent from Chat to Master for statistics | Uid |

Sources: [examples/cluster/protocol/rpc.go:1-16]()

## Running the Demo

The demo application can be started using the CLI commands built into the main executable. The nodes should be started in the following order:

### 1. Start the Master Node

```bash
./nano-cluster master -l 127.0.0.1:34567
```

This starts the master server and a web UI available at http://127.0.0.1:12345/web/

### 2. Start the Gate Node

```bash
./nano-cluster gate --master 127.0.0.1:34567 -l ":3250" --gate-address 127.0.0.1:3250
```

### 3. Start the Chat Node

```bash
./nano-cluster chat --master 127.0.0.1:34567 -l ":3251"
```

Sources: [examples/cluster/main.go:21-81]()

## Command Line Options

| Node Type | Option | Description | Default |
|-----------|--------|-------------|---------|
| Master | `-l, --listen` | Master service listen address | 127.0.0.1:34567 |
| Gate | `--master` | Master server address | 127.0.0.1:34567 |
| Gate | `-l, --listen` | Gate service listen address | (Required) |
| Gate | `--gate-address` | Client connect address | (Required) |
| Chat | `--master` | Master server address | 127.0.0.1:34567 |
| Chat | `-l, --listen` | Chat service listen address | (Required) |

Sources: [examples/cluster/main.go:29-74]()

## Session Handling

Both the Chat and Master nodes implement session closed callbacks to clean up resources when a client disconnects:

```go
// In main.go for Master node
session.Lifetime.OnClosed(master.OnSessionClosed)

// In main.go for Chat node
session.Lifetime.OnClosed(chat.OnSessionClosed)

// In chat/init.go
func OnSessionClosed(s *session.Session) {
    roomService.userDisconnected(s)
}
```

Sources: [examples/cluster/main.go:107](), [examples/cluster/main.go:173](), [examples/cluster/chat/init.go:19-21]()

## Summary

The Cluster Demo illustrates several key capabilities of the Nano framework:

1. Role separation between specialized node types (Master, Gate, Chat)
2. Inter-node communication using RPC
3. Session management across distributed nodes
4. Group-based message broadcasting
5. WebSocket client connections with frontend integration

This example provides a foundation for understanding how to build scalable, distributed applications with Nano's clustering framework, demonstrating patterns that can be applied to more complex game or application architectures.

---

# Page: Performance and Benchmarking

# Performance and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- benchmark/io/connector.go
- benchmark/io/io_test.go
- serialize/json/json_test.go
- serialize/protobuf/protobuf_test.go
- session/session_test.go

</details>



This document provides information about Nano's performance characteristics and the benchmarking tools available to measure and test various aspects of the framework. For information about optimizing network traffic specifically, see [Route Compression](#10).

## 1. Overview

Nano includes built-in benchmarking tools that allow developers to evaluate performance under various conditions. These tools focus on key performance aspects:

1. I/O throughput measurements
2. Serialization performance comparisons
3. Concurrent client handling

The benchmarking suite helps developers understand how Nano performs under load and enables informed decisions about configuration options for production deployments.

Sources: [benchmark/io/io_test.go](), [serialize/protobuf/protobuf_test.go](), [serialize/json/json_test.go]()

## 2. Built-in Benchmarking Tools

### 2.1. I/O Benchmarking Tool

Nano provides a comprehensive I/O benchmarking tool that simulates multiple concurrent clients connecting to a server. This tool measures the Query Per Second (QPS) rate that the server can sustain under load.

```mermaid
sequenceDiagram
    participant "TestClient" as Client
    participant "TestServer" as Server
    participant "TestHandler" as Handler
    
    Client->>Server: Connect (WebSocket/TCP)
    Server->>Client: Handshake
    Client->>Client: OnConnected() callback
    
    loop Continuous Messaging
        Client->>Server: Notify("TestHandler.Ping", data)
        Server->>Handler: TestHandler.Ping(session, data)
        Handler->>Handler: Increment metrics counter
        Handler->>Client: Push("pong", pong_data)
    end
    
    note over Handler: Every second: Print QPS and reset counter
```

The benchmark uses a simple ping-pong pattern:
1. Multiple clients send ping messages to the server
2. A handler processes each message, increments a counter, and responds with a pong
3. The server outputs the QPS (Queries Per Second) metric every second

The benchmark supports configuring the number of concurrent clients (default: 1000) to simulate various load scenarios.

Sources: [benchmark/io/io_test.go:21-54](), [benchmark/io/io_test.go:88-105]()

### 2.2. Connector Implementation

The benchmarking tool implements a lightweight client connector that handles:
- Connection setup and handshaking
- Message sending and receiving
- Event callbacks
- Request/response tracking

```mermaid
classDiagram
    class Connector {
        -conn net.Conn
        -codec *codec.Decoder
        -die chan struct{}
        -chSend chan []byte
        -mid uint64
        -events map[string]Callback
        -responses map[uint64]Callback
        -connectedCallback func()
        +Start(addr string) error
        +OnConnected(callback func())
        +Request(route string, v proto.Message, callback Callback) error
        +Notify(route string, v proto.Message) error
        +On(event string, callback Callback)
        +Close()
    }
    
    class Callback {
        <<function>>
        func(data interface{})
    }
    
    Connector -- Callback : Uses
```

This connector simulates a real client application connecting to a Nano server, providing a realistic test environment for measuring performance.

Sources: [benchmark/io/connector.go:52-77](), [benchmark/io/connector.go:90-108](), [benchmark/io/connector.go:138-151]()

### 2.3. Serialization Benchmarks

Nano includes benchmark tests for comparing the performance of different serialization methods. These benchmarks measure both serialization (marshaling) and deserialization (unmarshaling) performance.

The framework supports two primary serialization methods:
- JSON
- Protocol Buffers (Protobuf)

#### Benchmark Results Comparison

The following table provides a general comparison of serialization performance (specific numbers will vary by environment):

| Serializer | Operation    | Performance Characteristics                      |
|------------|--------------|--------------------------------------------------|
| JSON       | Marshal      | Good for readability, moderate performance       |
| JSON       | Unmarshal    | Moderate performance, higher CPU usage           |
| Protobuf   | Marshal      | High performance, compact binary representation  |
| Protobuf   | Unmarshal    | High performance, efficient memory usage         |

Protobuf generally offers better performance and smaller message sizes compared to JSON, making it the recommended choice for production environments where performance is critical.

Sources: [serialize/protobuf/protobuf_test.go:29-57](), [serialize/json/json_test.go:31-59]()

## 3. Running Benchmarks

### 3.1. I/O Benchmark

To run the I/O benchmark test:

1. Navigate to the benchmark directory
2. Run the test with the benchmark build tag:

```
cd benchmark/io
go test -tags benchmark -v
```

The test will:
- Start a server on localhost port 13250
- Create 1000 concurrent client connections
- Display QPS statistics in real-time
- Continue running until interrupted (SIGINT, SIGQUIT, or SIGKILL)

You can modify the test parameters in [benchmark/io/io_test.go:21-24]() to adjust:
- Server address
- Number of concurrent connections
- Message sending frequency

Sources: [benchmark/io/io_test.go:88-105]()

### 3.2. Serialization Benchmarks

To run the serialization benchmarks:

```
# For Protobuf benchmarks
cd serialize/protobuf
go test -bench=. -benchmem

# For JSON benchmarks
cd serialize/json
go test -bench=. -benchmem
```

The `-benchmem` flag adds memory allocation statistics to help understand the memory usage patterns of different serializers.

Sources: [serialize/protobuf/protobuf_test.go:29-57](), [serialize/json/json_test.go:31-59]()

## 4. Performance Considerations

### 4.1. Serialization Impact

Choosing the right serializer has a significant impact on overall performance:

```mermaid
graph LR
    subgraph "Client-Server Communication"
        Client["Client"] --> |"1. Serialize Msg"| Serializer
        Serializer --> |"2. Send Bytes"| Network["Network"]
        Network --> |"3. Receive Bytes"| Deserializer
        Deserializer --> |"4. Deserialize Msg"| Server["Server"]
    end
```

Factors to consider:
- **Serialization speed**: Affects how quickly messages can be prepared for transmission
- **Message size**: Smaller messages reduce network bandwidth requirements
- **Deserialization speed**: Affects server processing capacity
- **Client-side performance**: Important for resource-constrained clients (mobile devices)

Nano's benchmarks show that Protobuf generally outperforms JSON in all these aspects, with particularly significant advantages in message size and processing speed.

Sources: [serialize/protobuf/protobuf_test.go](), [serialize/json/json_test.go]()

### 4.2. Concurrent Client Handling

Nano's architecture is designed to efficiently handle large numbers of concurrent clients. The benchmark suite helps evaluate how the system performs under varying levels of concurrency.

Key factors affecting concurrent client performance:
- Available system resources (CPU, memory)
- Network I/O capacity
- Message processing pipeline efficiency
- Handler implementation efficiency

The `TestIO` benchmark in [benchmark/io/io_test.go:88-105]() simulates 1000 concurrent clients by default, providing insights into how the system handles this level of concurrency.

Sources: [benchmark/io/io_test.go:21-24](), [benchmark/io/io_test.go:88-105]()

## 5. Best Practices for Performance Optimization

Based on the benchmarking tools and results, here are key recommendations for optimizing Nano performance:

### 5.1. Serialization

- Use Protobuf serialization in production environments:
  ```go
  nano.Listen(addr,
      nano.WithSerializer(protobuf.NewSerializer()),
      // other options...
  )
  ```

- Keep message structures compact and only include necessary fields
- Consider using route compression for frequently used routes (see [Route Compression](#10))

Sources: [benchmark/io/io_test.go:60-64]()

### 5.2. Handler Implementation

- Keep handler methods lightweight
- Use asynchronous processing for CPU-intensive tasks
- Avoid blocking operations in handlers
- Profile handler performance under load using the benchmark tools

### 5.3. System Configuration

- Tune system resources appropriately for your expected load
- Monitor QPS metrics during load testing to determine capacity limits
- Consider distributing load across multiple nodes using Nano's clustering capabilities (see [Clustering](#4))

## 6. Testing Your Own Application Performance

The built-in benchmark tools can be adapted to test specific application scenarios:

1. Create a custom handler that simulates your application's message patterns
2. Modify the client connector to send relevant messages
3. Adjust the concurrency level and message frequency to match expected usage
4. Run the benchmark and monitor QPS and system resource usage

This approach provides a realistic assessment of how your specific application will perform when deployed with Nano.

Sources: [benchmark/io/io_test.go:26-54](), [benchmark/io/connector.go:138-151]()

## 7. Conclusion

Nano's benchmark tools provide valuable insights into system performance under various conditions. By understanding the performance characteristics and following best practices, you can optimize your application for both throughput and efficiency.

The framework's architecture is designed to handle high concurrency and throughput, with additional optimization options like Protobuf serialization and route compression available for performance-critical applications.

---

# Page: Route Compression

# Route Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE
- docs/communication_protocol_zh_CN.md
- docs/design_patterns.md
- docs/route_compression_zh_CN.md
- internal/message/message.go

</details>



Route compression is a bandwidth optimization feature in Nano that reduces network traffic by replacing long string route identifiers with small numeric codes. This document describes how route compression works, how it's implemented, and how to use it in your Nano applications. For information about the overall message protocol, see [Message Processing](#5).

## Purpose and Benefits

In network applications, especially mobile games or chat applications, minimizing bandwidth usage is crucial. Routes in Nano (like "Room.Join" or "Chat.SendMessage") are sent with every message, creating significant overhead when messages are frequent but small.

Route compression addresses this by:

1. Replacing string routes with small integer codes (16-bit)
2. Reducing message size by 70-80% for route information
3. Improving bandwidth efficiency for small messages
4. Maintaining human-readable routes in code

Sources: [docs/route_compression_zh_CN.md:5-23]()

## How Route Compression Works

Route compression uses a dictionary-based approach where each route string is mapped to a unique numeric code. The system maintains two maps:

1. Route-to-code map: Maps route strings to numeric codes
2. Code-to-route map: Maps numeric codes back to route strings

When a message is sent, the route string is replaced with its corresponding code if found in the dictionary. When received, the code is translated back to the original route string.

```mermaid
flowchart LR
    subgraph "Client"
        clientDict["Route Dictionary"]
        clientEncoder["Message Encoder"]
        clientDecoder["Message Decoder"]
    end
    
    subgraph "Server"
        serverDict["Route Dictionary"]
        serverEncoder["Message Encoder"]
        serverDecoder["Message Decoder"]
    end
    
    clientDict <-->|"Share during handshake"| serverDict
    
    clientEncoder -->|"route 'Room.Join' → code 1"| Network
    Network -->|"code 1 → route 'Room.Join'"| serverDecoder
    
    serverEncoder -->|"route 'Chat.Message' → code 2"| Network
    Network -->|"code 2 → route 'Chat.Message'"| clientDecoder
```

Sources: [internal/message/message.go:61-65](), [docs/route_compression_zh_CN.md:24-35]()

### Message Format Comparison

The diagram below illustrates the difference between messages with and without route compression:

```mermaid
flowchart TD
    subgraph "Uncompressed Message"
        um1["Flag Byte"] --> um2["Message ID (if needed)"]
        um2 --> um3["Route Length (1 byte)"]
        um3 --> um4["Route String (variable length)"]
        um4 --> um5["Message Data"]
    end
    
    subgraph "Compressed Message"
        cm1["Flag Byte (with compression bit set)"] --> cm2["Message ID (if needed)"]
        cm2 --> cm3["Route Code (2 bytes)"]
        cm3 --> cm4["Message Data"]
    end
```

With route compression, a string like "Room.Join" (9 bytes) is replaced with a 2-byte integer code, saving 7 bytes per message. The compression bit in the flag byte indicates whether the route is compressed.

Sources: [internal/message/message.go:94-161](), [docs/communication_protocol_zh_CN.md:151-161]()

## Implementation Details

### Dictionary Configuration

The route dictionary is configured using a map from route strings to 16-bit integers. Nano maintains two maps internally:

1. `routes` - Maps route strings to codes
2. `codes` - Maps codes back to route strings

```mermaid
classDiagram
    class Message {
        +Type Type
        +ID uint64
        +Route string
        +Data []byte
        +compressed bool
        +Encode() []byte
    }
    
    class MessageSystem {
        +routes map[string]uint16
        +codes map[uint16]string
        +SetDictionary(dict map[string]uint16)
        +GetDictionary() (map[string]uint16, bool)
        +Encode(m *Message) []byte
        +Decode(data []byte) *Message
    }
    
    Message -- MessageSystem: Uses
```

Sources: [internal/message/message.go:61-65](), [internal/message/message.go:227-253]()

### Message Encoding with Compression

When encoding a message, Nano checks if the route exists in the dictionary:

1. If found, set the compression flag bit and use the 2-byte code
2. If not found, encode the route as a regular string

The encoding process works as follows:

```mermaid
flowchart TD
    start["Start Encoding"] --> check{"Route in Dictionary?"}
    check -->|"Yes"| compress["Set compression flag bit"]
    compress --> appendCode["Append 2-byte code to message"]
    check -->|"No"| noCompress["Encode with uncompressed format"]
    noCompress --> appendRoute["Append route length + route string"]
    appendCode --> finish["Continue encoding message body"]
    appendRoute --> finish
```

Sources: [internal/message/message.go:120-161]()

### Message Decoding with Compression

When decoding a message, Nano examines the compression flag:

1. If the compression bit is set, read the 2-byte code and look up the route
2. If not set, read the route length followed by the route string

```mermaid
flowchart TD
    start["Start Decoding"] --> checkFlag{"Compression bit set?"}
    checkFlag -->|"Yes"| readCode["Read 2-byte code"]
    readCode --> lookupRoute["Look up route string in dictionary"]
    lookupRoute --> checkFound{"Route found?"}
    checkFound -->|"Yes"| setRoute["Set message route"]
    checkFound -->|"No"| errorRoute["Return RouteInfoNotFound error"]
    
    checkFlag -->|"No"| readLen["Read route length byte"]
    readLen --> readString["Read route string"]
    readString --> setRoute
    
    setRoute --> finish["Continue decoding message body"]
```

Sources: [internal/message/message.go:165-225]()

## Using Route Compression

### Dictionary Exchange

The route dictionary is exchanged during the handshake process between client and server:

1. Server scans all handlers to build the server-side routes
2. Client provides its route handlers in the handshake
3. The complete dictionary is sent to the client during handshake

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Client->>Server: Handshake Request
    Server->>Server: Build Dictionary
    Server->>Client: Handshake Response (with dictionary)
    Client->>Client: Store Dictionary
    Client->>Server: Handshake ACK
    
    Note over Client,Server: Begin compressed communication
```

Sources: [docs/route_compression_zh_CN.md:24-35](), [docs/communication_protocol_zh_CN.md:65-82]()

### Configuration

To use route compression in your Nano application:

1. Server automatically builds the dictionary from registered handlers
2. Client must be configured with a matching dictionary if using a custom client

The dictionary is a simple mapping from route strings to integer codes:

```
{
  "Room.Join": 1,
  "Room.Leave": 2,
  "Chat.Message": 3,
  "User.Online": 4,
  ...
}
```

Sources: [docs/route_compression_zh_CN.md:36-38]()

## Fallback Mechanism

If a route is not found in the dictionary, Nano falls back to the standard uncompressed format. This ensures backward compatibility and allows for flexible routing even when some routes aren't in the dictionary.

This is particularly useful during development when routes might change frequently. In production, however, it's best to ensure all routes are in the dictionary for maximum efficiency.

Sources: [docs/route_compression_zh_CN.md:37-38](), [internal/message/message.go:127-132]()

## Implementation Example

Here's how route compression is implemented in the message encoding process:

1. Check if route exists in dictionary:
   ```go
   code, compressed := routes[m.Route]
   if compressed {
       flag |= msgRouteCompressMask
   }
   ```

2. Encode route based on compression status:
   ```go
   if compressed {
       buf = append(buf, byte((code>>8)&0xFF))
       buf = append(buf, byte(code&0xFF))
   } else {
       buf = append(buf, byte(len(m.Route)))
       buf = append(buf, []byte(m.Route)...)
   }
   ```

Sources: [internal/message/message.go:127-156]()

## Performance Considerations

### Bandwidth Savings

Route compression can significantly reduce bandwidth usage, especially in applications with:

1. Frequent small messages
2. Long route names
3. Mobile clients with limited bandwidth

For example, a route like "GameRoom.PlayerAction" (20 bytes) is reduced to 2 bytes, a 90% reduction in route size.

### Memory Trade-offs

Route compression requires memory to store the dictionary on both client and server. For a typical application with 100 routes, the dictionary size is negligible compared to the bandwidth savings.

### When to Use Route Compression

Route compression is most beneficial when:

1. Your application has many messages with small payloads
2. Bandwidth efficiency is a priority (mobile applications)
3. You have a relatively stable set of routes

## Conclusion

Route compression is a powerful optimization technique in Nano that can significantly reduce bandwidth usage without sacrificing code readability or functionality. By mapping route strings to small integer codes, it minimizes the overhead of route information in messages, making your application more efficient, especially for mobile clients.

For applications with frequent small messages, enabling route compression should be considered a standard practice.