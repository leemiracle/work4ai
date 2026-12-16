# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/API.md
- docs/examples.md
- docs/features.md
- docs/index.rst
- docs/overview.md
- go.mod
- go.sum
- go.work.sum

</details>



This document provides a high-level introduction to Pitaya, explaining its purpose, core architecture, and key components. For detailed information about specific features, see [Key Features](#1.1). For configuration details, see [Configuration](#7). For hands-on examples, see [Example Applications](#9).

## What is Pitaya

Pitaya is a distributed game server framework written in Go, designed for building scalable multiplayer games and real-time server applications. It provides a modular architecture that abstracts the complexity of distributed systems, session management, and client-server communication.

The framework is inspired by [starx](https://github.com/lonnng/starx) and [pomelo](https://github.com/NetEase/pomelo) and built on top of [nano](https://github.com/lonnng/nano)'s networking library. Pitaya enables developers to focus on game logic rather than infrastructure concerns like service discovery, load balancing, and inter-server communication.

**Sources:** [docs/overview.md:1-6](), [go.mod:1-3]()

## Core Architecture

Pitaya follows a distributed microservices architecture where different server types handle specific responsibilities. The framework operates in two primary modes: standalone for simple applications and cluster mode for distributed deployments.

```mermaid
graph TB
    subgraph "Client Layer"
        WEB["Web Clients"]
        MOBILE["Mobile Clients"]
        DESKTOP["Desktop Games"]
    end
    
    subgraph "Pitaya Application Layer"
        FRONTEND1["Frontend Server"]
        FRONTEND2["Frontend Server"]
        BACKEND1["Backend Server (Room)"]
        BACKEND2["Backend Server (Game)"]
        BACKEND3["Worker Server"]
    end
    
    subgraph "Communication Infrastructure"
        NATS["NATS Message Bus"]
        GRPC["gRPC Services"]
        WS["WebSocket Acceptors"]
        TCP["TCP Acceptors"]
    end
    
    subgraph "Service Coordination"
        ETCD["etcd Service Discovery"]
        SESSIONS["Session Manager"]
        GROUPS["Group Manager"]
    end
    
    subgraph "Observability"
        PROMETHEUS["Prometheus Metrics"]
        JAEGER["OpenTelemetry Tracing"]
        LOGGING["Structured Logging"]
    end
    
    WEB --> WS
    MOBILE --> WS
    DESKTOP --> TCP
    
    WS --> FRONTEND1
    TCP --> FRONTEND2
    
    FRONTEND1 --> NATS
    FRONTEND2 --> NATS
    BACKEND1 --> NATS
    BACKEND2 --> NATS
    BACKEND3 --> NATS
    
    FRONTEND1 --> GRPC
    BACKEND1 --> GRPC
    BACKEND2 --> GRPC
    
    FRONTEND1 --> ETCD
    FRONTEND2 --> ETCD
    BACKEND1 --> ETCD
    BACKEND2 --> ETCD
    BACKEND3 --> ETCD
    
    FRONTEND1 --> SESSIONS
    FRONTEND2 --> SESSIONS
    FRONTEND1 --> GROUPS
    
    FRONTEND1 --> PROMETHEUS
    BACKEND1 --> PROMETHEUS
    FRONTEND1 --> JAEGER
    BACKEND1 --> JAEGER
```

The architecture separates concerns between frontend servers that handle client connections and backend servers that process business logic. All communication flows through established messaging protocols with comprehensive observability.

**Sources:** [docs/features.md:8-15](), [go.mod:17-36]()

## Operational Modes

Pitaya supports two distinct operational modes depending on application complexity and scaling requirements.

### Standalone Mode

A single-server deployment where all functionality runs in one process. This mode is suitable for simple applications, development, or testing scenarios where distributed features are not required.

```mermaid
graph LR
    CLIENT["Game Client"] --> WS["WebSocket/TCP Acceptor"]
    WS --> HANDLER["Message Handlers"]
    HANDLER --> LOGIC["Game Logic"]
    LOGIC --> SESSION["Session Storage"]
    LOGIC --> RESPONSE["Response"]
    RESPONSE --> CLIENT
```

**Sources:** [docs/features.md:149-152]()

### Cluster Mode

A distributed deployment supporting multiple server instances with service discovery, inter-server communication, and load balancing. This mode enables horizontal scaling and separation of concerns across different server types.

```mermaid
graph TB
    subgraph "Cluster Deployment"
        subgraph "Frontend Tier"
            FE1["connector-01"]
            FE2["connector-02"]
        end
        
        subgraph "Backend Tier"
            BE1["room-01"]
            BE2["room-02"] 
            BE3["game-01"]
            BE4["worker-01"]
        end
        
        subgraph "Infrastructure"
            NATS_CLUSTER["NATS Cluster"]
            ETCD_CLUSTER["etcd Cluster"]
        end
    end
    
    FE1 -.->|"RPC Calls"| BE1
    FE1 -.->|"RPC Calls"| BE3
    FE2 -.->|"RPC Calls"| BE2
    FE2 -.->|"RPC Calls"| BE4
    
    BE1 -.->|"Inter-Service RPC"| BE3
    BE2 -.->|"Inter-Service RPC"| BE4
    
    FE1 --> NATS_CLUSTER
    FE2 --> NATS_CLUSTER
    BE1 --> NATS_CLUSTER
    BE2 --> NATS_CLUSTER
    BE3 --> NATS_CLUSTER
    BE4 --> NATS_CLUSTER
    
    FE1 --> ETCD_CLUSTER
    FE2 --> ETCD_CLUSTER
    BE1 --> ETCD_CLUSTER
    BE2 --> ETCD_CLUSTER
    BE3 --> ETCD_CLUSTER
    BE4 --> ETCD_CLUSTER
```

**Sources:** [docs/features.md:153-156]()

## Key Components

Pitaya's modular design consists of several core components that work together to provide a complete distributed gaming platform.

```mermaid
graph TB
    subgraph "Application Components"
        HANDLERS["Handlers\n(Client Request Processing)"]
        REMOTES["Remotes\n(RPC Method Definitions)"]
        COMPONENTS["Components\n(Business Logic Modules)"]
    end
    
    subgraph "Session Management"
        SESSION_MGR["Session Manager"]
        BINDING["ID Binding"]
        DATA_STORAGE["Session Data Storage"]
    end
    
    subgraph "Communication Layer"
        ACCEPTORS["Acceptors\n(WebSocket, TCP)"]
        RPC_CLIENT["RPC Client"]
        RPC_SERVER["RPC Server"]
        MESSAGE_ROUTER["Message Router"]
    end
    
    subgraph "Service Infrastructure"
        SERVICE_DISCOVERY["Service Discovery\n(etcd)"]
        GROUP_MGR["Group Manager\n(Broadcasting)"]
        WORKER_SYS["Worker System\n(Background Jobs)"]
    end
    
    subgraph "Middleware & Extensions"
        PIPELINES["Request Pipelines\n(Before/After Hooks)"]
        MODULES["Custom Modules"]
        SERIALIZERS["Message Serializers\n(JSON, Protobuf)"]
    end
    
    HANDLERS --> SESSION_MGR
    HANDLERS --> MESSAGE_ROUTER
    REMOTES --> RPC_SERVER
    COMPONENTS --> HANDLERS
    COMPONENTS --> REMOTES
    
    ACCEPTORS --> MESSAGE_ROUTER
    MESSAGE_ROUTER --> RPC_CLIENT
    RPC_CLIENT --> SERVICE_DISCOVERY
    
    SESSION_MGR --> BINDING
    SESSION_MGR --> DATA_STORAGE
    SESSION_MGR --> GROUP_MGR
    
    MESSAGE_ROUTER --> PIPELINES
    PIPELINES --> SERIALIZERS
    
    WORKER_SYS --> RPC_CLIENT
    MODULES --> SESSION_MGR
```

### Component Descriptions

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| **Handlers** | Process incoming client requests and return responses | `component.Base` |
| **Remotes** | Define RPC methods callable by other servers | `RegisterRemote()` |
| **Sessions** | Manage client connection state and user data | `session.Session` |
| **Acceptors** | Handle incoming network connections (WebSocket/TCP) | `acceptor.Acceptor` |
| **Service Discovery** | Register and discover available servers in cluster | `etcd` client |
| **Groups** | Manage user collections for broadcasting | `groups.Group` |
| **Pipelines** | Execute middleware before/after request processing | Request/Response hooks |

**Sources:** [docs/API.md:4-46](), [docs/features.md:52-79](), [docs/features.md:167-190]()

## Technology Stack

Pitaya integrates with a comprehensive technology ecosystem to provide enterprise-grade distributed gaming infrastructure.

### Core Dependencies

| Technology | Purpose | Configuration |
|------------|---------|---------------|
| **NATS** | Inter-service messaging and RPC communication | [go.mod:17-19]() |
| **etcd** | Service discovery and configuration management | [go.mod:26-29]() |
| **gRPC** | Alternative RPC protocol for high-performance communication | [go.mod:36]() |
| **Gorilla WebSocket** | WebSocket protocol implementation | [go.mod:12]() |
| **Prometheus** | Metrics collection and monitoring | [go.mod:20]() |
| **OpenTelemetry** | Distributed tracing and observability | [go.mod:30-34]() |

### Optional Integrations

| Technology | Purpose | Usage |
|------------|---------|-------|
| **Redis** | Session storage and caching | Worker job queues |
| **Jaeger** | Trace collection and visualization | Distributed request tracing |
| **Protocol Buffers** | Efficient message serialization | RPC message format |
| **DataDog** | Alternative metrics reporting | Custom metric collection |

**Sources:** [go.mod:5-38](), [docs/features.md:80-83](), [docs/features.md:157-166]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/API.md
- docs/examples.md
- docs/features.md
- docs/index.rst
- docs/overview.md
- go.mod
- go.sum
- go.work.sum

</details>



This page documents the key features of the Pitaya framework that make it particularly well-suited for developing scalable, real-time game servers and distributed applications. This technical overview explains the core capabilities that distinguish Pitaya and their implementation details. For a general introduction to the framework, see [Overview](#1).

## Core Architecture Features

Pitaya provides a modular and configurable architecture that abstracts the complexity of scaling applications and managing client communications. The following diagram illustrates the high-level architecture of Pitaya:

```mermaid
graph TD
    Client["Client Applications"] --> |"TCP/WebSocket"| Frontend["Frontend Servers"]
    Frontend --> |"RPC"| Backend["Backend Servers"]
    
    subgraph "Core Features"
        Frontend --> HandlerSystem["Handler System"]
        Backend --> HandlerSystem
        Frontend <--> SessionMgmt["Session Management"]
        Backend <--> SessionMgmt
        Frontend <--> GroupSystem["Group System"]
        Backend <--> GroupSystem
        Frontend <--> RPCSystem["RPC System"]
        Backend <--> RPCSystem
        RPCSystem --> ServiceDiscovery["Service Discovery"]
    end
    
    subgraph "Communication"
        Frontend --> TCP["TCP Acceptor"]
        Frontend --> WS["WebSocket Acceptor"]
        RPCSystem --> NATS["NATS"]
        RPCSystem --> GRPC["gRPC"]
        ServiceDiscovery --> ETCD["ETCD"]
    end
    
    subgraph "Observability"
        Monitoring["Monitoring"]
        Tracing["Tracing"]
    end
```

Title: Pitaya High-Level Architecture

Sources: [docs/features.md:4-6], [docs/overview.md:24-26]

### Frontend and Backend Servers

Pitaya supports a distributed architecture with specialized server roles:

- **Frontend servers**: Handle incoming client connections via TCP/WebSocket acceptors and forward messages to appropriate backend servers.
- **Backend servers**: Don't listen for client connections directly, but process game logic via RPC messages from frontend servers or other backend servers.

This separation allows for flexible scaling of connection handling and business logic independently.

```mermaid
sequenceDiagram
    participant Client
    participant FrontendServer
    participant BackendServer
    
    Client->>FrontendServer: Connect (TCP/WebSocket)
    Client->>FrontendServer: Request ("room.join")
    
    alt Local Handler ("connector.*")
        FrontendServer->>FrontendServer: Process locally
        FrontendServer->>Client: Response
    else Remote Handler ("room.*")
        FrontendServer->>BackendServer: Forward via RPC
        BackendServer->>BackendServer: Process request
        BackendServer->>FrontendServer: Response
        FrontendServer->>Client: Response
    end
    
    BackendServer->>FrontendServer: Push notification
    FrontendServer->>Client: Deliver push
```

Title: Message Flow between Client, Frontend, and Backend Servers

Sources: [docs/features.md:8-14], [docs/features.md:42-46]

### Component System

Pitaya uses a component-based architecture that organizes the application logic into reusable units with defined lifecycle methods:

- **Handlers**: Process client requests directly
- **Remotes**: Process RPC calls from other servers

Both components support lifecycle methods (`Init()`, `AfterInit()`, `BeforeShutdown()`, and `Shutdown()`) that help manage resource initialization and cleanup.

```mermaid
classDiagram
    class Component {
        +Init()
        +AfterInit()
        +BeforeShutdown()
        +Shutdown()
    }
    
    class Handler {
        +HandleRequest(ctx, msg) : response, error
        +HandleNotify(ctx, msg)
    }
    
    class Remote {
        +RemoteMethod(ctx, msg) : response, error
    }
    
    Component <|-- Handler
    Component <|-- Remote
    
    class Pitaya {
        +Register(component, options)
        +RegisterRemote(component, options)
    }
    
    Pitaya --> Handler : registers
    Pitaya --> Remote : registers
```

Title: Pitaya Component System

Sources: [docs/API.md:4-102], [docs/API.md:104-146]

### Session Management

Sessions represent client connections and provide a way to:

- Bind sessions to user IDs
- Store custom data between requests
- Push messages to clients
- Kick users from the server

Frontend sessions are directly tied to client connections, while backend sessions are virtual representations that provide access to client sessions from backend servers.

```mermaid
graph TD
    subgraph "Frontend Server"
        FrontendSession["Frontend Session"]
        Connection["Client Connection"]
        FrontendSession --> Connection
        FrontendSession --> SessionData["Session Data Storage"]
    end
    
    subgraph "Backend Server"
        BackendSession["Backend Session"]
        BackendSession -.-> |"Virtual Reference"| FrontendSession
        BackendSession --> PushToFront["PushToFront()"]
    end
    
    Client["Client"] <--> Connection
    
    FrontendSession --> Bind["Bind(uid)"]
    FrontendSession --> Push["Push(route, data)"]
    FrontendSession --> Kick["Kick()"]
    
    BackendSession --> Bind
    BackendSession --> Push
    BackendSession --> Kick
```

Title: Session Management in Pitaya

Sources: [docs/features.md:167-189]

## Communication Features

### Message Forwarding and Routing

Pitaya automatically routes messages between servers based on the message route (e.g., `game.room.join`). The first part of the route indicates the server type, allowing messages to be forwarded to the appropriate server type automatically.

Custom routing functions can be defined to control how messages are routed between servers of the same type:

```mermaid
graph TD
    Client["Client"] --> |"Request: room.join"| Frontend["Frontend Server"]
    
    subgraph "Routing Decision"
        Route["Route Analysis (room.*)"]
        CustomRouter["Custom Router Function"]
        Route --> CustomRouter
    end
    
    Frontend --> Route
    CustomRouter --> |"Select Server"| BackendServers["Backend Servers (room type)"]
    
    BackendServers --> Room1["Room Server 1"]
    BackendServers --> Room2["Room Server 2"]
    BackendServers --> Room3["Room Server 3"]
```

Title: Message Routing System

Sources: [docs/features.md:42-46], [docs/API.md:28-36]

### Group System

Groups allow servers to organize users and send messages to multiple clients efficiently:

- **Broadcast**: Send messages to all users in a group
- **Multicast**: Send messages to a subset of users in a group based on criteria

Groups are particularly useful for implementing features like game rooms, chat rooms, or team-based communication.

```mermaid
graph TD
    subgraph "Group Management"
        GroupCreate["GroupCreate()"]
        GroupAddMember["GroupAddMember(groupName, uid)"]
        GroupBroadcast["GroupBroadcast(groupName, route, msg)"]
    end
    
    Server --> GroupCreate
    Server --> GroupAddMember
    Server --> GroupBroadcast
    
    GameRoom["Game Room Group"] --> Player1["Player 1"]
    GameRoom --> Player2["Player 2"]
    GameRoom --> Player3["Player 3"]
    
    GroupBroadcast --> |"Broadcast Game State"| GameRoom
```

Title: Group Management System

Sources: [docs/features.md:16-20]

### RPC System

Pitaya provides a robust RPC system for inter-server communication with multiple transport options:

- **Sys RPCs**: Used for forwarding client messages between server types
- **User RPCs**: Explicitly called by application code to invoke methods on other servers
- **Reliable RPCs**: Asynchronous RPCs with automatic retry for critical operations

```mermaid
graph TD
    subgraph "RPC Types"
        SysRPC["Sys RPC (Message Forwarding)"]
        UserRPC["User RPC (Direct Call)"]
        ReliableRPC["Reliable RPC (With Retry)"]
    end
    
    subgraph "Transport Options"
        NATS["NATS"]
        GRPC["gRPC"]
    end
    
    Server1["Server 1"] --> SysRPC
    Server1 --> UserRPC
    Server1 --> ReliableRPC
    
    SysRPC --> NATS
    UserRPC --> NATS
    ReliableRPC --> NATS
    
    SysRPC --> GRPC
    UserRPC --> GRPC
    ReliableRPC --> GRPC
    
    NATS --> Server2["Server 2"]
    GRPC --> Server2
```

Title: RPC System Architecture

Sources: [docs/features.md:113-141]

## Operational Features

### Server Operation Modes

Pitaya supports two operational modes:

- **Standalone Mode**: Simple mode without server-to-server communication, suitable for single-server applications
- **Cluster Mode**: Full distributed mode with service discovery and RPC communication, suitable for complex applications requiring scale

```mermaid
graph TD
    subgraph "Standalone Mode"
        StandaloneServer["Pitaya Server"]
        StandaloneServer --> Handlers["Handlers"]
        StandaloneServer --> Sessions["Sessions"]
        StandaloneServer --> Groups["Groups"]
    end
    
    subgraph "Cluster Mode"
        FrontendServer["Frontend Server"]
        BackendServer["Backend Server"]
        
        FrontendServer --> FHandlers["Handlers"]
        FrontendServer --> FSessions["Sessions"]
        FrontendServer --> FGroups["Groups"]
        FrontendServer --> RPC["RPC Client/Server"]
        FrontendServer --> SD["Service Discovery"]
        
        BackendServer --> BHandlers["Handlers"]
        BackendServer --> BRemotes["Remotes"]
        BackendServer --> BSessions["Sessions"]
        BackendServer --> BGroups["Groups"]
        BackendServer --> BRPC["RPC Client/Server"]
        BackendServer --> BSD["Service Discovery"]
        
        RPC <--> BRPC
        SD <--> BSD
    end
```

Title: Pitaya Server Operation Modes

Sources: [docs/features.md:145-156]

### Serialization Options

Pitaya provides flexible message serialization options:

- **JSON**: Default serializer for easy debugging and integration
- **Protobuf**: High-performance binary serialization
- **Custom Serializers**: Extensible interface for implementing additional serializers

This allows developers to balance between development simplicity and production performance.

Sources: [docs/features.md:157-162]

### Monitoring and Tracing

Pitaya includes comprehensive monitoring and observability features:

- **Metrics Reporting**: Built-in support for Prometheus and StatsD
- **Custom Metrics**: API for defining application-specific metrics
- **OpenTelemetry Compatibility**: Support for distributed tracing with systems like Jaeger

The framework reports a variety of metrics automatically:

| Metric Category | Description | Segmentation |
|----------------|-------------|--------------|
| Response Time | Time to process messages | route, status, server type, code |
| Process Delay | Delay before processing messages | route, server type |
| Connected Clients | Number of connected clients | - |
| Server Count | Discovered servers | server type |
| Channel Capacity | Available channel capacity | - |
| Heap Statistics | Memory usage information | - |
| Worker Statistics | RPC reliability worker metrics | job status, queue |

Sources: [docs/features.md:80-107]

## Extensibility Features

### Modules System

Pitaya supports a module system that allows extending the framework functionality:

- **Built-in Modules**: Binary execution, unique sessions, binding storage
- **Custom Modules**: Can be implemented by applications to add functionality
- **SessionModules**: Special modules that participate in graceful shutdown

Modules implement lifecycle methods and can be retrieved by name after registration.

```mermaid
graph TD
    subgraph "Module Interface"
        Init["Init()"]
        AfterInit["AfterInit()"]
        BeforeShutdown["BeforeShutdown()"]
        Shutdown["Shutdown()"]
    end
    
    subgraph "Built-in Modules"
        BinaryModule["Binary Module"]
        UniqueSessionModule["Unique Session Module"]
        BindingStorageModule["Binding Storage Module"]
    end
    
    subgraph "SessionModule Interface"
        StartSessionDraining["StartSessionDraining()"]
        SessionCount["SessionCount() int"]
    end
    
    PitayaApp["Pitaya Application"] --> |"Register"| ModuleRegistry["Module Registry"]
    ModuleRegistry --> BinaryModule
    ModuleRegistry --> UniqueSessionModule
    ModuleRegistry --> BindingStorageModule
    ModuleRegistry --> CustomModule["Custom Module"]
    
    CustomModule --> Init
    CustomModule --> AfterInit
    CustomModule --> BeforeShutdown
    CustomModule --> Shutdown
    
    SessionModuleImpl["Session Module Implementation"] --> StartSessionDraining
    SessionModuleImpl --> SessionCount
```

Title: Pitaya Module System

Sources: [docs/features.md:52-79]

### Pipeline System

Pipelines provide middleware capabilities to execute code before and after request handlers:

```mermaid
sequenceDiagram
    participant Client
    participant Pipeline
    participant Handler
    
    Client->>Pipeline: Request
    
    Pipeline->>Pipeline: BeforeHandler Middleware
    Pipeline->>Handler: Modified Request
    Handler->>Pipeline: Response
    Pipeline->>Pipeline: AfterHandler Middleware
    
    Pipeline->>Client: Modified Response
```

Title: Pipeline System Flow

Sources: [docs/features.md:109-112]

### Acceptor Wrappers

Wrappers can be applied to TCP and WebSocket acceptors to intercept and modify incoming data:

- **Rate Limiting**: Limit request throughput using algorithms like Leaky Bucket
- **Custom Wrappers**: Implement the Wrapper interface for additional functionality

```mermaid
graph TD
    Client["Client"] --> Acceptor["TCP/WebSocket Acceptor"]
    
    subgraph "Acceptor Wrappers"
        RateLimiter["Rate Limiting Wrapper"]
        CustomWrapper["Custom Wrapper"]
    end
    
    Acceptor --> RateLimiter
    RateLimiter --> CustomWrapper
    CustomWrapper --> MessageHandler["Message Handler"]
```

Title: Acceptor Wrapper Chain

Sources: [docs/features.md:22-41]

## Development Tools

Pitaya offers several tools to support development, testing, and operation:

- **Client Library SDK**: [libpitaya](https://github.com/topfreegames/libpitaya) for client integration
- **REPL Client**: [Pitaya-cli](https://github.com/topfreegames/pitaya-cli) for development and debugging
- **Bot Framework**: [Pitaya-bot](https://github.com/topfreegames/pitaya-bot) for integration and stress testing
- **Cross-language Support**: [libpitaya-cluster](https://github.com/topfreegames/libpitaya-cluster) for implementing compatible servers in other languages

Sources: [docs/overview.md:17-22]

## Summary

Pitaya provides a comprehensive set of features that make it suitable for developing scalable, real-time game servers and distributed applications:

| Feature Category | Key Components |
|-----------------|----------------|
| Core Architecture | Frontend/Backend Servers, Component System, Session Management |
| Communication | Message Forwarding, Group System, RPC System |
| Operational | Multiple Server Modes, Serialization Options, Monitoring/Tracing |
| Extensibility | Modules, Pipelines, Acceptor Wrappers |
| Development | Client SDK, Testing Tools, Cross-language Support |

These features work together to provide a flexible, powerful framework for building complex distributed systems while abstracting away many of the challenges of network programming, cluster management, and scalability.

Sources: [docs/features.md:4-6], [docs/overview.md:9-22]

---

# Page: Dependencies and Ecosystem

# Dependencies and Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- go.mod
- go.sum
- go.work.sum

</details>



This document outlines the external dependencies and technology ecosystem that powers the Pitaya framework. It covers the core technology stack, third-party libraries, and infrastructure components that enable Pitaya's distributed game server capabilities.

For information about building and testing the framework, see [Building and Testing](#8). For details about configuration management, see [Configuration](#7).

## Technology Stack Overview

Pitaya is built on a foundation of proven technologies that enable distributed, scalable game server architectures. The framework integrates multiple communication protocols, service discovery mechanisms, and observability tools to provide a comprehensive solution for multiplayer game development.

```mermaid
graph TB
    subgraph "Application Layer"
        PITAYA["Pitaya Framework<br/>github.com/topfreegames/pitaya/v3"]
    end
    
    subgraph "Communication Stack"
        WEBSOCKET["WebSocket<br/>gorilla/websocket"]
        NATS["NATS Message Bus<br/>nats-io/nats.go"]
        GRPC["gRPC<br/>google.golang.org/grpc"]
        PROTOBUF["Protocol Buffers<br/>google.golang.org/protobuf"]
    end
    
    subgraph "Service Discovery"
        ETCD["etcd<br/>go.etcd.io/etcd/client/v3"]
    end
    
    subgraph "Observability"
        PROMETHEUS["Prometheus<br/>prometheus/client_golang"]
        OTEL["OpenTelemetry<br/>go.opentelemetry.io/otel"]
        LOGRUS["Logrus<br/>sirupsen/logrus"]
        DATADOG["DataDog<br/>DataDog/datadog-go"]
    end
    
    subgraph "Background Processing"
        WORKERS["Workers<br/>topfreegames/go-workers"]
    end
    
    PITAYA --> WEBSOCKET
    PITAYA --> NATS
    PITAYA --> GRPC
    PITAYA --> PROTOBUF
    PITAYA --> ETCD
    PITAYA --> PROMETHEUS
    PITAYA --> OTEL
    PITAYA --> LOGRUS
    PITAYA --> DATADOG
    PITAYA --> WORKERS
    
    NATS --> PROTOBUF
    GRPC --> PROTOBUF
```

**Sources:** [go.mod:1-38]()

## Communication Dependencies

### Message Bus and RPC Communication

Pitaya's distributed architecture relies heavily on NATS for inter-service communication and gRPC as an alternative RPC protocol.

| Component | Version | Purpose |
|-----------|---------|---------|
| `nats-io/nats.go` | v1.39.0 | NATS client library for pub/sub messaging |
| `nats-io/nats-server/v2` | v2.10.24 | Embedded NATS server capabilities |
| `nats-io/nuid` | v1.0.1 | NATS unique identifier generation |
| `google.golang.org/grpc` | v1.64.0 | gRPC framework for RPC communication |

```mermaid
graph TB
    subgraph "NATS Ecosystem"
        NATS_CLIENT["nats.go v1.39.0<br/>Client Library"]
        NATS_SERVER["nats-server/v2 v2.10.24<br/>Embedded Server"]
        NATS_NUID["nuid v1.0.1<br/>ID Generation"]
    end
    
    subgraph "gRPC Ecosystem"
        GRPC_CORE["grpc v1.64.0<br/>Core Framework"]
        GRPC_OTEL["otelgrpc<br/>Tracing Integration"]
    end
    
    subgraph "Protocol Buffers"
        PROTOBUF_GO["protobuf v1.34.2<br/>Go Implementation"]
        PROTOBUF_LEGACY["golang/protobuf v1.5.4<br/>Legacy Support"]
        PROTOREFLECT["protoreflect v1.15.6<br/>Runtime Reflection"]
    end
    
    NATS_CLIENT --> NATS_NUID
    GRPC_CORE --> PROTOBUF_GO
    NATS_CLIENT --> PROTOBUF_GO
    GRPC_CORE --> GRPC_OTEL
```

**Sources:** [go.mod:17-19](), [go.mod:36-37](), [go.mod:10](), [go.mod:13]()

### WebSocket and Client Connectivity

For real-time client connections, Pitaya uses WebSocket technology with proxy protocol support.

| Component | Version | Purpose |
|-----------|---------|---------|
| `gorilla/websocket` | v1.5.1 | WebSocket implementation for client connections |
| `mailgun/proxyproto` | v1.0.0 | Proxy protocol support for load balancers |

**Sources:** [go.mod:12](), [go.mod:14]()

## Service Discovery and Coordination

Pitaya uses etcd for distributed service discovery and cluster coordination. This provides the foundation for dynamic service registration and health monitoring.

```mermaid
graph TB
    subgraph "etcd Integration"
        ETCD_API["etcd/api/v3 v3.5.11<br/>API Definitions"]
        ETCD_CLIENT["etcd/client/v3 v3.5.11<br/>Client Library"]
        ETCD_PKG["etcd/client/pkg/v3 v3.5.11<br/>Shared Packages"]
        ETCD_TESTS["etcd/tests/v3 v3.5.11<br/>Testing Utilities"]
    end
    
    ETCD_CLIENT --> ETCD_API
    ETCD_CLIENT --> ETCD_PKG
    ETCD_TESTS --> ETCD_CLIENT
```

**Sources:** [go.mod:26-29]()

## Observability Stack

### Metrics and Monitoring

Pitaya integrates with multiple observability platforms to provide comprehensive monitoring capabilities.

| Component | Version | Purpose |
|-----------|---------|---------|
| `prometheus/client_golang` | v1.16.0 | Prometheus metrics collection |
| `DataDog/datadog-go` | v4.8.3+incompatible | DataDog integration for metrics and tracing |

### Distributed Tracing

OpenTelemetry provides standardized distributed tracing capabilities across the Pitaya cluster.

```mermaid
graph TB
    subgraph "OpenTelemetry Stack"
        OTEL_CORE["otel v1.28.0<br/>Core SDK"]
        OTEL_SDK["otel/sdk v1.28.0<br/>SDK Implementation"]
        OTEL_TRACE["otel/trace v1.28.0<br/>Tracing API"]
        OTEL_OTLP["otlptrace v1.28.0<br/>OTLP Exporter"]
        OTEL_GRPC["otlptracegrpc v1.28.0<br/>gRPC OTLP Exporter"]
    end
    
    OTEL_SDK --> OTEL_CORE
    OTEL_TRACE --> OTEL_CORE
    OTEL_OTLP --> OTEL_TRACE
    OTEL_GRPC --> OTEL_OTLP
```

### Logging

| Component | Version | Purpose |
|-----------|---------|---------|
| `sirupsen/logrus` | v1.9.3 | Structured logging library |

**Sources:** [go.mod:6](), [go.mod:20](), [go.mod:21](), [go.mod:30-34]()

## Configuration and CLI Framework

Pitaya uses Viper for configuration management and Cobra for command-line interface construction.

| Component | Version | Purpose |
|-----------|---------|---------|
| `spf13/viper` | v1.15.0 | Configuration management with multiple sources |
| `spf13/cobra` | v1.4.0 | CLI framework for pitaya-cli |
| `abiosoft/ishell/v2` | v2.0.2 | Interactive shell capabilities |

**Sources:** [go.mod:22-23](), [go.mod:7]()

## Background Processing

| Component | Version | Purpose |
|-----------|---------|---------|
| `topfreegames/go-workers` | v1.2.1 | Redis-backed background job processing |

This library provides worker queue functionality, typically integrated with Redis for job persistence and distribution.

**Sources:** [go.mod:25]()

## Development and Testing Dependencies

### Testing Framework

```mermaid
graph TB
    subgraph "Testing Stack"
        TESTIFY["testify v1.9.0<br/>Testing Framework"]
        GOMOCK["golang/mock v1.6.0<br/>Mock Generation"]
    end
    
    subgraph "Validation"
        VALIDATOR["validator/v10 v10.13.0<br/>Struct Validation"]
    end
    
    subgraph "Utilities"
        UUID["google/uuid v1.6.0<br/>UUID Generation"]
        MAPSTRUCTURE["mapstructure v1.5.0<br/>Map/Struct Conversion"]
        HOMEDIR["go-homedir v1.1.0<br/>Home Directory Detection"]
    end
```

**Sources:** [go.mod:24](), [go.mod:9](), [go.mod:8](), [go.mod:11](), [go.mod:16](), [go.mod:15]()

## Protocol Buffer Ecosystem

Pitaya extensively uses Protocol Buffers for message serialization, with additional tooling for reflection and code generation.

### External Protocol Definitions

The framework includes a git submodule for shared protocol definitions:

```
[submodule "protos"]
    path = pitaya-protos
    url = https://github.com/topfreegames/pitaya-protos
```

This submodule contains the shared `.proto` files used across Pitaya services and client libraries.

**Sources:** [.gitmodules:1-4]()

## Network and System Dependencies

| Component | Version | Purpose |
|-----------|---------|---------|
| `golang.org/x/net` | v0.27.0 | Extended networking capabilities beyond standard library |

**Sources:** [go.mod:35]()

## External Infrastructure Requirements

While not Go dependencies, Pitaya's ecosystem typically requires these external services:

1. **Redis** - For session storage and background job queues (via go-workers)
2. **NATS Server** - For message bus functionality (can be embedded or external)
3. **etcd Cluster** - For service discovery and configuration
4. **Prometheus** - For metrics collection and alerting
5. **Jaeger/OTLP Collector** - For distributed trace collection

These services form the operational backbone that supports Pitaya's distributed architecture and are referenced throughout the codebase via the dependency libraries listed above.

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Makefile
- README.md
- examples/demo/chat/README.md
- examples/demo/cluster/services/connector.go
- examples/demo/cluster/services/room.go
- examples/demo/cluster_grpc/services/room.go
- pkg/service/handler.go
- pkg/service/handler_test.go

</details>



This document describes the overall system architecture of Pitaya, a distributed game server framework. It covers the high-level design patterns, core components, and how they interact to enable scalable multiplayer game servers.

For detailed information about specific subsystems, see [Frontend and Backend Servers](#2.1), [Handler System](#2.2), [Session Management](#2.3), and [Agent and Connection Management](#2.4). For distributed deployment patterns, see [Cluster Mode](#4).

## System Overview

Pitaya follows a distributed microservices architecture where game logic is organized into components that can run across multiple server instances. The framework separates concerns between frontend servers that handle client connections and backend servers that process game logic.

### Core Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        WEB["Web Clients"]
        MOBILE["Mobile Clients"]
        GAME["Game Clients"]
    end
    
    subgraph "Pitaya Application"
        APP["Pitaya App<br/>main.go"]
        BUILDER["App.Builder<br/>Configuration"]
    end
    
    subgraph "Service Layer"
        HANDLER["HandlerService<br/>pkg/service/handler.go"]
        REMOTE["RemoteService<br/>pkg/service/remote.go"]
        COMP["Component System<br/>pkg/component"]
    end
    
    subgraph "Communication Layer"
        ACCEPT["Acceptors<br/>pkg/acceptor"]
        AGENT["Agents<br/>pkg/agent"]
        SESSION["Sessions<br/>pkg/session"]
    end
    
    subgraph "Distributed Infrastructure"
        CLUSTER["Cluster<br/>pkg/cluster"]
        RPC["RPC Systems<br/>NATS/gRPC"]
        DISCOVERY["Service Discovery<br/>etcd"]
    end
    
    WEB --> ACCEPT
    MOBILE --> ACCEPT
    GAME --> ACCEPT
    
    APP --> BUILDER
    BUILDER --> HANDLER
    BUILDER --> REMOTE
    
    HANDLER --> COMP
    REMOTE --> COMP
    
    ACCEPT --> AGENT
    AGENT --> SESSION
    AGENT --> HANDLER
    
    HANDLER --> CLUSTER
    REMOTE --> CLUSTER
    CLUSTER --> RPC
    CLUSTER --> DISCOVERY
    
    style HANDLER fill:#f9f,stroke:#333,stroke-width:2px
    style CLUSTER fill:#bbf,stroke:#333,stroke-width:2px
```

**Core Architecture Components**

The Pitaya application is built around several key services that work together to process client requests and coordinate distributed game logic.

Sources: [pkg/service/handler.go:62-76](), [examples/demo/cluster/main.go](), [Makefile:43-77]()

## Distributed Server Model

Pitaya implements a frontend/backend server separation pattern where different server types handle specific responsibilities in the distributed system.

### Server Type Separation

```mermaid
graph TB
    subgraph "Frontend Servers (Connectors)"
        FE1["Connector Server<br/>--frontend=true"]
        FE2["Connector Server<br/>--frontend=true"]
        CONN_COMP["Connector Component<br/>services/connector.go"]
    end
    
    subgraph "Backend Servers"
        BE1["Room Server<br/>--type=room --frontend=false"]
        BE2["Game Server<br/>--type=game --frontend=false"]
        BE3["Worker Server<br/>--type=worker --frontend=false"]
        ROOM_COMP["Room Component<br/>services/room.go"]
    end
    
    subgraph "Infrastructure"
        NATS["NATS RPC<br/>Inter-service Communication"]
        ETCD["etcd<br/>Service Discovery"]
        GROUPS["Group Management<br/>Session Broadcasting"]
    end
    
    FE1 --> CONN_COMP
    FE2 --> CONN_COMP
    BE1 --> ROOM_COMP
    BE2 --> ROOM_COMP
    BE3 --> ROOM_COMP
    
    CONN_COMP -.->|"app.RPC()"| ROOM_COMP
    ROOM_COMP -.->|"app.GroupBroadcast()"| CONN_COMP
    
    FE1 --> NATS
    FE2 --> NATS
    BE1 --> NATS
    BE2 --> NATS
    BE3 --> NATS
    
    FE1 --> ETCD
    BE1 --> ETCD
    
    ROOM_COMP --> GROUPS
    CONN_COMP --> GROUPS
```

**Frontend Servers** handle client connections, WebSocket/TCP communication, and session management. They run components like `Connector` that manage client lifecycle and forward requests to backend servers.

**Backend Servers** process game logic, maintain game state, and handle business rules. They run components like `Room` that implement specific game functionality without direct client connectivity.

Sources: [examples/demo/cluster/services/connector.go:20-24](), [examples/demo/cluster/services/room.go:15-23](), [Makefile:52-77]()

## Message Processing Pipeline

The framework processes client messages through a structured pipeline that handles routing, serialization, and component execution.

### Handler Processing Flow

```mermaid
graph TD
    CLIENT["Client Message"]
    CONN["PlayerConn.GetNextMessage()"]
    DECODE["PacketDecoder.Decode()"]
    PACKET["Packet Processing"]
    ROUTE["route.Decode()"]
    
    subgraph "Message Routing"
        LOCAL["chLocalProcess"]
        REMOTE["chRemoteProcess"]
        DECISION{"Local or Remote?"}
    end
    
    subgraph "Handler Execution"
        POOL["HandlerPool.ProcessHandlerMessage()"]
        COMP_HANDLER["Component.Handler Method"]
        SERIALIZE["Serializer.Marshal/Unmarshal"]
    end
    
    subgraph "Response"
        RESPONSE["session.ResponseMID()"]
        AGENT_ANSWER["agent.AnswerWithError()"]
    end
    
    CLIENT --> CONN
    CONN --> DECODE
    DECODE --> PACKET
    PACKET --> ROUTE
    ROUTE --> DECISION
    
    DECISION -->|"route.SvType == server.Type"| LOCAL
    DECISION -->|"route.SvType != server.Type"| REMOTE
    
    LOCAL --> POOL
    REMOTE --> POOL
    
    POOL --> SERIALIZE
    SERIALIZE --> COMP_HANDLER
    COMP_HANDLER --> RESPONSE
    COMP_HANDLER --> AGENT_ANSWER
```

**Message Flow Steps:**
1. `HandlerService.Handle()` accepts client connections and creates agents
2. `processPacket()` decodes incoming packets and extracts messages
3. `processMessage()` determines routing based on server type matching
4. `HandlerPool.ProcessHandlerMessage()` executes the appropriate component handler
5. Results are serialized and sent back through the agent/session

Sources: [pkg/service/handler.go:166-222](), [pkg/service/handler.go:292-334](), [pkg/service/handler.go:336-365]()

## Component and Service Organization

Pitaya organizes game logic into reusable components that can be registered with the handler service and invoked through the routing system.

### Component Registration and Routing

```mermaid
graph TB
    subgraph "Component Definition"
        COMP["Component Struct<br/>component.Base"]
        METHODS["Handler Methods<br/>func(ctx, args) (result, error)"]
        SERVICE["component.Service<br/>ExtractHandler()"]
    end
    
    subgraph "Registration Process"
        REGISTER["HandlerService.Register()"]
        EXTRACT["service.ExtractHandler()"]
        POOL["HandlerPool.Register()"]
    end
    
    subgraph "Runtime Routing"
        ROUTE_MAP["handlers map[string]*Handler"]
        LOOKUP["HandlerPool.GetHandlers()"]
        INVOKE["reflect.Method.Call()"]
    end
    
    COMP --> METHODS
    METHODS --> SERVICE
    SERVICE --> REGISTER
    
    REGISTER --> EXTRACT
    EXTRACT --> POOL
    POOL --> ROUTE_MAP
    
    ROUTE_MAP --> LOOKUP
    LOOKUP --> INVOKE
```

**Component Structure:**
- Components embed `component.Base` and define handler methods
- `HandlerService.Register()` extracts methods and builds routing tables
- Routes follow the pattern `ServerType.ComponentName.MethodName`
- `HandlerPool` manages method invocation using reflection

**Example Route Resolution:**
- Route `"room.room.join"` maps to `Room` component's `Join` method on `room` server type
- Route `"connector.connector.setsessiondata"` maps to `Connector` component's `SetSessionData` method

Sources: [pkg/service/handler.go:146-164](), [examples/demo/cluster/services/room.go:134-158](), [examples/demo/cluster/services/connector.go:64-72]()

## Inter-Service Communication

The framework supports both local and remote method invocation through a unified RPC interface that abstracts the underlying transport mechanism.

### RPC Communication Patterns

```mermaid
graph LR
    subgraph "Frontend Server"
        FE_COMP["Connector Component"]
        FE_HANDLER["HandlerService"]
    end
    
    subgraph "Backend Server"
        BE_COMP["Room Component"]
        BE_HANDLER["HandlerService"]
        BE_REMOTE["RemoteService"]
    end
    
    subgraph "Transport Layer"
        NATS_RPC["NATS RPC Client/Server"]
        GRPC_RPC["gRPC Client/Server"]
    end
    
    FE_COMP -->|"app.RPC(route, result, args)"| FE_HANDLER
    FE_HANDLER -->|"route != local type"| NATS_RPC
    NATS_RPC --> BE_REMOTE
    BE_REMOTE --> BE_HANDLER
    BE_HANDLER --> BE_COMP
    
    BE_COMP -->|"app.GroupBroadcast()"| BE_HANDLER
    BE_HANDLER --> NATS_RPC
    NATS_RPC --> FE_HANDLER
    FE_HANDLER --> FE_COMP
```

**RPC Method Types:**
- `app.RPC(route, result, args)` - Generic RPC call to any service
- `app.RPCTo(serverID, route, result, args)` - RPC to specific server instance  
- `app.GroupBroadcast(serverType, group, route, args)` - Broadcast to client groups

**Transport Mechanisms:**
- NATS-based RPC for high-throughput messaging
- gRPC for typed service communication
- Automatic service discovery through etcd

Sources: [examples/demo/cluster/services/room.go:182-193](), [examples/demo/cluster/services/room.go:172-180](), [pkg/service/handler.go:325-333]()

---

# Page: Frontend and Backend Servers

# Frontend and Backend Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/demo/chat/main.go
- examples/demo/cluster/main.go
- examples/demo/cluster/services/connector.go
- examples/demo/cluster/services/room.go
- examples/demo/cluster_grpc/main.go
- examples/demo/cluster_grpc/services/connector.go

</details>



This page explains the division between frontend and backend servers in the Pitaya framework and how they communicate with each other. It covers server roles, configuration, communication patterns, and provides practical examples of implementing both server types. For information about the RPC system used for inter-server communication, see [RPC Communication](#4.2).

## Server Roles and Responsibilities

In Pitaya's cluster mode, servers are categorized into two types: frontend and backend servers. This separation of concerns allows for better scalability, resource allocation, and failure isolation.

```mermaid
flowchart TB
    subgraph "Client Layer"
        Client1["Client"]
        Client2["Client"]
        Client3["Client"]
    end

    subgraph "Frontend Servers"
        FE1["Frontend Server (connector)"]
        FE2["Frontend Server (connector)"]
    end

    subgraph "Backend Servers"
        BE1["Backend Server (room)"]
        BE2["Backend Server (game)"]
        BE3["Backend Server (match)"]
    end

    Client1 --> FE1
    Client2 --> FE1
    Client3 --> FE2
    
    FE1 <--> BE1
    FE1 <--> BE2
    FE2 <--> BE2
    FE2 <--> BE3
```

### Frontend Servers

Frontend servers:
- Accept and maintain client connections
- Handle client authentication and session management
- Forward client requests to appropriate backend servers
- Deliver responses and push notifications back to clients

Frontend servers are the only servers that have direct communication with clients. They expose acceptors (TCP/WebSocket) to receive client connections.

### Backend Servers

Backend servers:
- Process game logic and business rules
- Handle resource-intensive operations
- Maintain game state
- Process RPCs from frontend servers or other backend servers
- Have no direct connection with clients

Backend servers don't accept client connections directly, focusing entirely on processing game logic.

Sources: [docs/features.md:8-14](), [examples/demo/cluster/main.go:24-35](), [examples/demo/cluster/main.go:37-76]()

## Communication Flow

The following diagram illustrates how requests flow through the system:

```mermaid
sequenceDiagram
    participant Client
    participant Frontend as Frontend Server
    participant Backend as Backend Server
    
    Note over Client,Frontend: 1. Client Connects to Frontend
    Client->>Frontend: Connect (WebSocket/TCP)
    Frontend->>Client: Connection Established
    
    Note over Client,Frontend: 2. Request to Frontend Component
    Client->>Frontend: Request "connector.setsessiondata"
    Frontend->>Frontend: Process locally
    Frontend->>Client: Response
    
    Note over Client,Backend: 3. Request to Backend Component
    Client->>Frontend: Request "room.join"
    Frontend->>Backend: Forward request via RPC
    Backend->>Backend: Process request
    Backend->>Frontend: Response
    Frontend->>Client: Response
    
    Note over Client,Backend: 4. Backend Push/Broadcast
    Backend->>Frontend: Group broadcast "onNewUser"
    Frontend->>Client: Push notification
```

### Request Routing

When a client sends a request, the route (e.g., "room.join") determines which server type handles it:

1. **Frontend handler**: If the route starts with the frontend server type (e.g., "connector.xyz"), it's handled locally
2. **Backend handler**: If the route belongs to a backend server type (e.g., "room.xyz"), it's forwarded via RPC

The routing logic uses the format `serverType.component.method`.

Sources: [examples/demo/cluster/main.go:48-63](), [docs/features.md:42-45]()

## Server Configuration

### Creating Frontend and Backend Servers

Both server types are created using the same builder pattern but with different parameters:

```mermaid
classDiagram
    class PitayaBuilder {
        +bool frontend
        +string serverType
        +Mode mode
        +AddAcceptor(acceptor)
        +Build() Pitaya
    }
    
    class Pitaya {
        +Register(component)
        +RegisterRemote(component)
        +Start()
        +AddRoute(serverType, routingFunc)
    }
    
    PitayaBuilder --> Pitaya: builds
```

The key difference in initialization is:
1. The `frontend` boolean parameter
2. Frontend servers require at least one acceptor
3. Backend servers don't have acceptors

Sources: [examples/demo/cluster/main.go:94-100](), [examples/demo/cluster_grpc/main.go:105-137]()

### Example Server Creation

The following table shows the key differences in creating frontend vs backend servers:

| Parameter | Frontend Server | Backend Server |
|-----------|----------------|----------------|
| `frontend` flag | `true` | `false` |
| Acceptors | Required (TCP/WebSocket) | None |
| Server Type | e.g., "connector" | e.g., "room" |
| Components | UI/Connection handlers | Game logic handlers |

Sources: [examples/demo/cluster/main.go:86-111](), [examples/demo/cluster_grpc/main.go:25-36](), [examples/demo/cluster_grpc/main.go:38-76]()

## Component Registration

Both frontend and backend servers register components that handle requests. There are two types of components:

1. **Handler Components** - Handle client requests
2. **Remote Components** - Handle RPC calls from other servers

```mermaid
flowchart LR
    subgraph "Frontend Server"
        FEHandlers["Handler Components\n- connector"]
        FERemotes["Remote Components\n- connectorremote"]
    end
    
    subgraph "Backend Server"
        BEHandlers["Handler Components\n- room"]
        BERemotes["Remote Components\n- room"]
    end
    
    Client["Client"] --> FEHandlers
    FEHandlers --> BEHandlers
    FEHandlers --> BERemotes
    BEHandlers --> FERemotes
```

### Frontend Component Example

Frontend servers typically register components to handle client connections and session management:

```go
// Register local handler
app.Register(services.NewConnector(app),
    component.WithName("connector"),
    component.WithNameFunc(strings.ToLower),
)

// Register remote component to receive RPCs
app.RegisterRemote(services.NewConnectorRemote(app),
    component.WithName("connectorremote"),
    component.WithNameFunc(strings.ToLower),
)
```

Sources: [examples/demo/cluster/main.go:37-46](), [examples/demo/cluster/services/connector.go:1-104]()

### Backend Component Example

Backend servers register components that handle game logic:

```go
// Register local handler
app.Register(room,
    component.WithName("room"),
    component.WithNameFunc(strings.ToLower),
)

// Register remote component
app.RegisterRemote(room,
    component.WithName("room"),
    component.WithNameFunc(strings.ToLower),
)
```

Sources: [examples/demo/cluster/main.go:24-34](), [examples/demo/cluster/services/room.go:1-198]()

## Session Management Between Frontend and Backend

Client sessions are maintained in frontend servers. Backend servers can access session data but must handle it differently:

```mermaid
sequenceDiagram
    participant Client
    participant Frontend
    participant Backend
    
    Client->>Frontend: Connect
    Frontend->>Frontend: Create Session
    
    Client->>Frontend: Request to Backend
    Frontend->>Backend: Forward Request with Session Context
    
    Backend->>Backend: Read Session Data
    Backend->>Backend: Process Request
    
    opt Modify Session Data
        Backend->>Frontend: Push Session Changes
        Frontend->>Frontend: Update Session
    end
    
    Backend->>Frontend: Response
    Frontend->>Client: Response
```

Key differences in session handling:

| Action | Frontend Server | Backend Server |
|--------|----------------|---------------|
| Read Session Data | Direct access | Via context |
| Modify Session Data | Direct modification | Requires PushToFront() call |
| Bind User | Direct binding | Updates propagated to frontend |
| Push Messages | Direct push | Via frontend server |

Sources: [docs/features.md:177-189](), [examples/demo/cluster/services/room.go:104-126]()

## Example Implementation

The following example demonstrates setting up a cluster with frontend and backend servers:

### Main Configuration

```go
// Determine server type from command line flag
port := flag.Int("port", 3250, "the port to listen")
svType := flag.String("type", "connector", "the server type")
isFrontend := flag.Bool("frontend", true, "if server is frontend")

// Create server builder with proper configuration
builder := pitaya.NewDefaultBuilder(*isFrontend, *svType, pitaya.Cluster, 
                                   map[string]string{}, *config.NewDefaultPitayaConfig())

// For frontend servers, add an acceptor for client connections
if *isFrontend {
    tcp := acceptor.NewTCPAcceptor(fmt.Sprintf(":%d", *port))
    builder.AddAcceptor(tcp)
}

// Build the application
app = builder.Build()

// Configure appropriate components based on server type
if !*isFrontend {
    configureBackend()
} else {
    configureFrontend(*port)
}

// Start the server
app.Start()
```

Sources: [examples/demo/cluster/main.go:85-111]()

### Frontend Configuration

```go
func configureFrontend(port int) {
    // Register local handlers for client connections
    app.Register(services.NewConnector(app),
        component.WithName("connector"),
        component.WithNameFunc(strings.ToLower),
    )
    
    // Register remote handlers for RPCs from other servers
    app.RegisterRemote(services.NewConnectorRemote(app),
        component.WithName("connectorremote"),
        component.WithNameFunc(strings.ToLower),
    )
    
    // Add custom routing logic for server selection
    err := app.AddRoute("room", func(
        ctx context.Context,
        route *route.Route,
        payload []byte,
        servers map[string]*cluster.Server,
    ) (*cluster.Server, error) {
        // Select server instance logic
        for k := range servers {
            return servers[k], nil
        }
        return nil, nil
    })
}
```

Sources: [examples/demo/cluster/main.go:37-76]()

### Backend Configuration

```go
func configureBackend() {
    // Create room component
    room := services.NewRoom(app)
    
    // Register as local handler
    app.Register(room,
        component.WithName("room"),
        component.WithNameFunc(strings.ToLower),
    )
    
    // Register as remote component for RPCs
    app.RegisterRemote(room,
        component.WithName("room"),
        component.WithNameFunc(strings.ToLower),
    )
}
```

Sources: [examples/demo/cluster/main.go:24-35]()

## Best Practices

1. **Server Type Naming**: Choose clear, descriptive names for server types (e.g., "connector", "room", "game")

2. **Component Organization**: 
   - Frontend servers: Focus on connection handling, authentication, and message routing
   - Backend servers: Focus on game logic and business rules

3. **Route Planning**: Plan your route structure carefully, as it determines message routing between servers

4. **Session Data**: Keep session data minimal, especially data shared between frontend and backend

5. **Scaling Considerations**:
   - Frontend servers should be scaled based on connection count
   - Backend servers should be scaled based on processing demands

Sources: [examples/demo/cluster/main.go:24-76](), [docs/features.md:8-14]()

---

# Page: Handler System

# Handler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Makefile
- README.md
- examples/demo/chat/README.md
- examples/demo/cluster_grpc/services/room.go
- pkg/service/handler.go
- pkg/service/handler_test.go

</details>



The Handler System is the core message processing infrastructure in Pitaya that receives client requests, routes them to appropriate handler methods, and returns responses. It's responsible for decoding packets, message routing, handler invocation, and implementing the request/response lifecycle. This page focuses on the internal components of the handler system and how they work together to process messages.

For information about implementing handlers in your components, see [Handlers and Remotes](#3.1).

## Architecture Overview

The Handler System is comprised of several key components that work together to process incoming requests:

```mermaid
classDiagram
    class HandlerService {
      -services: map[string]*Service
      -handlers: map[string]*Handler
      -chLocalProcess: chan
      -chRemoteProcess: chan
      -decoder: PacketDecoder
      -serializer: Serializer
      -handlerHooks: HandlerHooks
      -handlerPool: HandlerPool
      +Register(comp, opts)
      +Handle(conn)
      +Dispatch(thread)
      +processPacket(agent, packet)
      +processMessage(agent, msg)
      +localProcess(ctx, agent, route, msg)
    }
    
    class HandlerPool {
      -handlers: map[string]*Handler
      +Register(serviceName, name, handler)
      +GetHandlers()
      +ProcessHandlerMessage()
    }
    
    class Service {
      +Name: string
      +Type: reflect.Type
      +Handlers: map[string]*Handler
      +RemoteName: string
      +Receiver: reflect.Value
      +ExtractHandler()
    }
    
    class Handler {
      +Method: reflect.Method
      +Type: reflect.Type
      +IsRawArg: bool
      +Receiver: reflect.Value
    }
    
    HandlerService --* HandlerPool: uses
    HandlerService --* "0..*" Service: manages
    Service --* "1..*" Handler: contains
```

Sources: [pkg/service/handler.go:62-76](), [pkg/service/handler.go:98-116]()

The `HandlerService` is the main entry point for the Handler System. It:
- Manages a registry of services and handlers
- Processes incoming packets from clients
- Routes messages to appropriate handlers
- Maintains channels for local and remote message processing

## Message Processing Flow

When a client connects to a Pitaya server, the following sequence of events occurs for message processing:

```mermaid
sequenceDiagram
    participant Client
    participant PlayerConn as "PlayerConn"
    participant Handler as "HandlerService"
    participant Agent as "Agent"
    participant HandlerPool as "HandlerPool"
    participant Component
    
    Client->>PlayerConn: Send message
    PlayerConn->>Handler: GetNextMessage()
    Handler->>Handler: processPacket()
    
    alt Packet Type
        Handler->>Agent: Handshake Processing
        Agent->>Handler: Set Status
    else
        Handler->>Handler: processMessage()
        Handler->>Handler: route.Decode()
        
        alt Local Route
            Handler->>+HandlerPool: ProcessHandlerMessage()
            HandlerPool->>+Component: Execute Handler Method
            Component-->>-HandlerPool: Return Result
            HandlerPool-->>-Handler: Return Response
            Handler->>Agent: ResponseMID()
        else Remote Route
            Handler->>RemoteService: remoteProcess()
        end
    end
    
    Agent->>Client: Send Response
```

Sources: [pkg/service/handler.go:118-222](), [pkg/service/handler.go:224-290](), [pkg/service/handler.go:292-334](), [pkg/service/handler.go:336-365]()

The message flow begins when:
1. The client sends a message to the server
2. The `HandlerService.Handle()` method reads the message from the connection
3. The message is decoded into packets
4. Each packet is processed based on its type:
   - Handshake packets initiate the session
   - Data packets contain actual requests
5. Data packets are further decoded into messages and routed
6. Messages are sent to either the local or remote processing channel
7. The `Dispatch()` method continuously reads from these channels and processes the messages

## Handler Registration

Components with handler methods must be registered with the Handler System before they can be used:

```mermaid
flowchart TD
    A["pitaya.Register(component)"] --> B["HandlerService.Register()"]
    B --> C["component.NewService()"]
    C --> D["service.ExtractHandler()"]
    D --> E["Reflect on component methods"]
    E --> F{{"Is method a valid handler?"}}
    F -- Yes --> G["Add to service.Handlers map"]
    G --> H["handlerPool.Register()"]
    F -- No --> I["Skip method"]
```

Sources: [pkg/service/handler.go:146-164](), [examples/demo/pipeline/main.go:110-114]()

The registration process:
1. Components are registered with the Pitaya application
2. The application passes the component to the `HandlerService.Register()` method
3. A new `Service` instance is created for the component
4. The `ExtractHandler()` method uses reflection to identify handler methods
5. Handler methods are added to the service's handlers map
6. Each handler is registered with the handler pool for efficient access

Handler methods must follow a specific signature format to be recognized:
- Must be public (capitalized name)
- Must accept a `context.Context` as the first parameter
- May accept a request structure as the second parameter
- Must return a response value and an error

## Packet and Message Processing

The Handler System processes packets in multiple stages, starting with raw packet decoding and ending with handler execution:

```mermaid
flowchart TB
    A["Raw packet data"] --> B["Decoder.Decode()"]
    B --> C["packet.Packet"]
    
    subgraph "Packet Processing"
        C --> D{"Packet Type?"}
        D -- "Handshake" --> E["Process handshake data"]
        D -- "HandshakeAck" --> F["Set status to Working"]
        D -- "Data" --> G["message.Decode()"]
        D -- "Heartbeat" --> H["Update session time"]
    end
    
    subgraph "Message Processing"
        G --> I["message.Message"]
        I --> J["route.Decode()"]
        J --> K{"Local or Remote?"}
        K -- "Local" --> L["chLocalProcess"]
        K -- "Remote" --> M["chRemoteProcess"]
    end
    
    subgraph "Handler Execution"
        L --> N["handlerPool.ProcessHandlerMessage()"]
        N --> O["Execute handler method"]
        O --> P["Return response"]
    end
```

Sources: [pkg/service/handler.go:224-290](), [pkg/service/handler.go:292-334](), [pkg/service/handler.go:336-365]()

Key processing stages:
1. **Packet Processing**: Raw binary data is decoded into packets
2. **Message Processing**: Data packets are decoded into messages, and routes are extracted
3. **Route Determination**: The route is analyzed to determine if processing should occur locally or remotely
4. **Handler Execution**: For local routes, the handler is looked up and executed

## The Dispatch Loop

The `Dispatch` method is a central component of the Handler System, continuously processing messages from two primary channels:

```mermaid
flowchart LR
    subgraph "chLocalProcess"
        A1["Message 1"] --> A2["Message 2"] --> A3["Message 3"]
    end
    
    subgraph "chRemoteProcess"
        B1["Message 1"] --> B2["Message 2"] --> B3["Message 3"]
    end
    
    subgraph "Timer Events"
        C1["Cron Task"] 
        C2["New Timer"]
        C3["Closing Timer"]
    end
    
    A3 --> D["Dispatch Loop"]
    B3 --> D
    C1 --> D
    C2 --> D
    C3 --> D
    
    D --> E["localProcess()"]
    D --> F["remoteProcess()"]
    D --> G["timer.Cron()"]
    D --> H["timer.AddTimer()"]
    D --> I["timer.RemoveTimer()"]
```

Sources: [pkg/service/handler.go:118-144]()

The `Dispatch` loop:
1. Listens to multiple channels for different types of events
2. Processes local messages by calling the appropriate handler
3. Forwards remote messages to the Remote Service
4. Handles timer events for scheduled tasks
5. Reports metrics about message processing delay

This design allows the Handler System to efficiently manage resources and prioritize processing of different types of messages.

## Performance Features

The Handler System includes several features designed for performance optimization:

1. **Channel Buffering**: Both local and remote processing channels are buffered to prevent blocking.

2. **Handler Pool**: Handlers are pre-registered in a pool for quick lookup, avoiding expensive reflection during request handling.

3. **Concurrent Processing**: The `Dispatch` method can be run in multiple goroutines to process messages concurrently.

4. **Metrics Reporting**: Processing delay and execution time are reported to help identify bottlenecks.

5. **Request Context**: Each request carries context data for tracing and performance monitoring.

Sources: [pkg/service/handler.go:86-116](), [pkg/service/handler.go:118-144]()

## Integration with Pipeline System

The Handler System integrates with the Pipeline System to support middleware for request processing:

```mermaid
flowchart LR
    A["Client Request"] --> B["HandlerService"]
    B --> C["Before Handler Hooks"]
    C --> D["Handler Method"]
    D --> E["After Handler Hooks"]
    E --> F["Client Response"]
    
    subgraph "Pipeline Example"
        G["Validation Pipeline"]
        H["Logging Pipeline"] 
        I["Auth Pipeline"]
    end
    
    G --- C
    H --- C
    I --- C
```

Sources: [examples/demo/pipeline/main.go:62-88](), [pkg/service/handler.go:336-365]()

Pitaya's pipeline system allows you to:
1. Register "before" hooks that execute before handler methods
2. Register "after" hooks that execute after handler methods
3. Implement cross-cutting concerns like validation, logging, and authentication

The example in the pipeline demo shows how to implement custom before and after hooks that can transform the request and response data.

## Handler Registration Example

Here's how to register components with handlers in your application:

```go
// Create a component with handler methods
metagameServer := NewMetagameMock()

// Register the component with the Pitaya application
app.Register(metagameServer,
    component.WithName("metagameHandler"),
)
```

Sources: [examples/demo/pipeline/main.go:98-114]()

When the component is registered, the Handler System:
1. Uses reflection to discover all handler methods
2. Creates handler descriptors for each method
3. Adds the handlers to the handler pool for quick lookup

## Conclusion

The Handler System is a core component of the Pitaya framework that manages the entire lifecycle of client requests. It efficiently routes messages to the appropriate handlers, supports both local and remote processing, and integrates with the pipeline system for middleware functionality.

This architecture allows Pitaya applications to handle high message volumes while maintaining a clean separation between transport concerns and business logic.

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/API.md
- docs/examples.md
- docs/features.md
- docs/index.rst
- docs/overview.md
- examples/demo/cluster/services/connector.go
- examples/demo/cluster/services/room.go

</details>



This document covers Pitaya's session management system, which provides stateful connections between clients and servers. Sessions enable user identification, data persistence across requests, and asynchronous message delivery. For information about the underlying connection handling, see [Agent and Connection Management](#2.4). For details about broadcasting to multiple users, see [Group Management](#5).

## Overview

Sessions in Pitaya are ephemeral objects that represent the state of a client connection. Each connection establishes an associated session instance that persists for the lifetime of the connection. Sessions provide four core capabilities: ID binding for user identification, data storage between requests, message passing for server-to-client communication, and access to connection management operations.

## Session Lifecycle

```mermaid
graph TD
    CLIENT_CONNECT["Client Connection Established"] --> SESSION_CREATE["Session Created"]
    SESSION_CREATE --> SESSION_UNBOUND["Unbound Session State"]
    SESSION_UNBOUND --> SESSION_BIND["s.Bind(ctx, userID)"]
    SESSION_BIND --> SESSION_BOUND["Bound Session State"]
    SESSION_BOUND --> SESSION_DATA["Session Data Operations"]
    SESSION_DATA --> SESSION_MESSAGING["Message Push Operations"]
    SESSION_MESSAGING --> SESSION_GROUPS["Group Membership"]
    SESSION_GROUPS --> SESSION_CLOSE["Connection Closed"]
    SESSION_CLOSE --> SESSION_DESTROY["Session Destroyed"]
    
    SESSION_BOUND --> SESSION_KICK["s.Kick(ctx)"]
    SESSION_KICK --> SESSION_CLOSE
```

Sessions are automatically created when a client establishes a connection to a frontend server. The session remains in an unbound state until explicitly bound to a user identifier. Once bound, the session can participate in group operations and receive targeted messages. Sessions are automatically destroyed when the underlying connection closes.

Sources: [docs/features.md:167-176](), [examples/demo/cluster/services/room.go:90-101]()

## Session Binding

Session binding associates a session with a user identifier, enabling the application to locate and communicate with specific users without knowledge of their connection details.

```mermaid
graph LR
    HANDLER["Handler Method"] --> GET_SESSION["app.GetSessionFromCtx(ctx)"]
    GET_SESSION --> SESSION_OBJ["Session Object"]
    SESSION_OBJ --> BIND_CALL["s.Bind(ctx, userID)"]
    BIND_CALL --> BOUND_SESSION["Bound Session"]
    BOUND_SESSION --> GROUP_ADD["app.GroupAddMember(ctx, group, s.UID())"]
    BOUND_SESSION --> PUSH_TO_USER["app.SendPushToUsers(route, msg, userIDs, serverType)"]
```

The binding process requires a context and user identifier. Once bound, the session's `UID()` method returns the bound identifier, which can be used for group operations and targeted messaging.

Sources: [examples/demo/cluster/services/room.go:94-99](), [examples/demo/cluster/services/room.go:137-138]()

## Session Data Management

Sessions provide key-value data storage that persists across multiple handler invocations for the same connection. Data management differs between frontend and backend sessions.

### Frontend Session Data Operations

```mermaid
graph TD
    FRONTEND_HANDLER["Frontend Handler"] --> GET_SESSION_F["app.GetSessionFromCtx(ctx)"]
    GET_SESSION_F --> SESSION_F["Frontend Session"]
    SESSION_F --> GET_DATA_F["s.GetData()"]
    SESSION_F --> SET_DATA_F["s.SetData(data)"]
    SET_DATA_F --> DATA_STORED_F["Data Stored Locally"]
```

Frontend sessions can directly read and write data without additional synchronization steps. Changes are immediately available to subsequent requests on the same connection.

### Backend Session Data Operations

```mermaid
graph TD
    BACKEND_HANDLER["Backend Handler"] --> GET_SESSION_B["app.GetSessionFromCtx(ctx)"]
    GET_SESSION_B --> SESSION_B["Backend Session Proxy"]
    SESSION_B --> GET_DATA_B["s.GetData()"]
    SESSION_B --> SET_DATA_B["s.SetData(data)"]
    SET_DATA_B --> PUSH_FRONT["s.PushToFront(ctx)"]
    PUSH_FRONT --> FRONTEND_UPDATE["Frontend Session Updated"]
```

Backend sessions require explicit synchronization using `PushToFront()` to propagate data changes back to the frontend server where the actual session resides.

Sources: [examples/demo/cluster/services/room.go:103-126](), [examples/demo/cluster/services/connector.go:55-72](), [docs/features.md:187-189]()

## Frontend vs Backend Session Behavior

| Capability | Frontend Session | Backend Session |
|------------|------------------|-----------------|
| Data Storage | Direct read/write | Requires `PushToFront()` |
| Lifecycle Callbacks | Supported | Not supported |
| Session Retrieval | By ID or user ID | Only through context |
| Connection Access | Direct | Proxy only |
| Group Operations | Full support | Limited support |

Frontend sessions provide full functionality since they are associated with the actual client connection. Backend sessions are lightweight proxies that represent the session state but have limited capabilities due to their distributed nature.

Sources: [docs/features.md:181-189]()

## Message Pushing and Communication

Sessions enable server-to-client message delivery through push operations. Messages can be sent to individual sessions or broadcast to multiple users.

```mermaid
graph TD
    MESSAGE_SOURCE["Message Source"] --> SESSION_PUSH["s.Push(route, message)"]
    MESSAGE_SOURCE --> USER_PUSH["app.SendPushToUsers(route, msg, userIDs, serverType)"]
    
    SESSION_PUSH --> DIRECT_SESSION["Direct Session Push"]
    USER_PUSH --> LOOKUP_SESSIONS["Lookup Sessions by User IDs"]
    LOOKUP_SESSIONS --> MULTIPLE_PUSHES["Push to Multiple Sessions"]
    
    DIRECT_SESSION --> CLIENT_RECEIVE["Client Receives Message"]
    MULTIPLE_PUSHES --> CLIENT_RECEIVE
```

Individual session pushes use the `Push()` method with a route identifier and message payload. Broadcast pushes use `SendPushToUsers()` to deliver messages to multiple users by their bound identifiers.

Sources: [examples/demo/cluster/services/room.go:150](), [examples/demo/cluster/services/room.go:131]()

## Session Integration with Groups

Sessions integrate with Pitaya's group system to enable efficient broadcasting and user management within logical collections.

```mermaid
graph LR
    BOUND_SESSION["Bound Session"] --> GROUP_ADD["app.GroupAddMember(ctx, groupName, s.UID())"]
    GROUP_ADD --> GROUP_MEMBERSHIP["Group Membership Established"]
    GROUP_MEMBERSHIP --> GROUP_BROADCAST["app.GroupBroadcast(ctx, serverType, groupName, route, msg)"]
    GROUP_BROADCAST --> ALL_MEMBERS["Message to All Group Members"]
    
    GROUP_MEMBERSHIP --> GROUP_REMOVE["app.GroupRemoveMember(ctx, groupName, s.UID())"]
    GROUP_REMOVE --> MEMBERSHIP_ENDED["Group Membership Ended"]
```

Sessions use their bound user ID to participate in group operations. Group membership enables efficient broadcasting to collections of users without individual session management.

Sources: [examples/demo/cluster/services/room.go:138-157](), [examples/demo/cluster/services/room.go:163-169]()

## Session API Methods

| Method | Purpose | Frontend | Backend |
|--------|---------|----------|---------|
| `Bind(ctx, userID)` | Bind session to user ID | ✓ | ✓ |
| `UID()` | Get bound user ID | ✓ | ✓ |
| `ID()` | Get session ID | ✓ | ✓ |
| `GetData()` | Retrieve session data | ✓ | ✓ |
| `SetData(data)` | Store session data | ✓ | Requires `PushToFront()` |
| `PushToFront(ctx)` | Sync backend changes | N/A | ✓ |
| `Push(route, msg)` | Send message to client | ✓ | ✓ |
| `Kick(ctx)` | Disconnect client | ✓ | Limited |

The session API provides consistent access patterns while accounting for the distributed nature of frontend and backend server roles.

Sources: [docs/features.md:170-176](), [examples/demo/cluster/services/room.go:92-170](), [examples/demo/cluster/services/connector.go:56-81]()

---

# Page: Agent and Connection Management

# Agent and Connection Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/tests.yaml
- .readthedocs.yaml
- Makefile
- README.md
- examples/demo/chat/README.md
- go.work
- pkg/agent/agent.go
- pkg/agent/agent_test.go
- pkg/cluster/nats_rpc_server_test.go
- pkg/metrics/constants.go
- pkg/metrics/prometheus_reporter.go
- pkg/service/handler.go
- pkg/service/handler_test.go

</details>



This document covers how Pitaya manages client connections through the agent abstraction layer. Agents serve as the primary interface between client connections and the Pitaya server framework, handling connection lifecycle, message processing, and session management.

For information about session data management and binding, see [Session Management](#2.3). For details about the overall message processing pipeline, see [Handler System](#2.2).

## Agent Abstraction

The agent system provides a unified abstraction for managing client connections regardless of the underlying transport protocol (WebSocket, TCP, etc.). Each client connection is represented by an `Agent` that encapsulates connection state, message handling, and lifecycle management.

### Core Agent Interface

The `Agent` interface defines the contract for client connection management:

```mermaid
classDiagram
    class Agent {
        <<interface>>
        +GetSession() Session
        +Push(route, data) error
        +ResponseMID(ctx, mid, data) error
        +Close() error
        +RemoteAddr() Addr
        +Kick(ctx) error
        +Handle()
        +SendHandshakeResponse() error
        +AnswerWithError(ctx, mid, err)
    }
    
    class agentImpl {
        -Session session.Session
        -conn net.Conn
        -chSend chan pendingWrite
        -chDie chan struct
        -encoder PacketEncoder
        -decoder PacketDecoder
        -serializer Serializer
        -state int32
        +Handle()
        +Push(route, data) error
        +ResponseMID(ctx, mid, data) error
        +write()
        +heartbeat()
    }
    
    class AgentFactory {
        <<interface>>
        +CreateAgent(conn) Agent
    }
    
    class agentFactoryImpl {
        -sessionPool SessionPool
        -encoder PacketEncoder
        -decoder PacketDecoder
        -serializer Serializer
        +CreateAgent(conn) Agent
    }
    
    Agent <|-- agentImpl
    AgentFactory <|-- agentFactoryImpl
    agentFactoryImpl --> agentImpl : creates
    agentImpl --> Session : manages
```

**Sources:** [pkg/agent/agent.go:107-143](), [pkg/agent/agent.go:69-89](), [pkg/agent/agent.go:131-142]()

## Connection Lifecycle

The agent connection lifecycle follows a well-defined sequence from initial connection establishment through cleanup:

```mermaid
sequenceDiagram
    participant Client
    participant Acceptor
    participant HandlerService
    participant AgentFactory
    participant Agent
    participant Session
    
    Client->>Acceptor: TCP/WebSocket Connection
    Acceptor->>HandlerService: Handle(conn)
    HandlerService->>AgentFactory: CreateAgent(conn)
    AgentFactory->>Agent: newAgent()
    AgentFactory->>Session: NewSession(agent)
    Agent->>Agent: go Handle()
    Agent->>Agent: go write()
    Agent->>Agent: go heartbeat()
    
    Client->>Agent: Handshake Packet
    Agent->>Client: Handshake Response
    Client->>Agent: HandshakeAck
    Agent->>Agent: SetStatus(StatusWorking)
    
    loop Message Processing
        Client->>Agent: Data Packet
        Agent->>HandlerService: processMessage()
        HandlerService->>Agent: ResponseMID()
        Agent->>Client: Response Packet
    end
    
    Client->>Agent: Connection Close
    Agent->>Session: Close()
    Agent->>Agent: cleanup goroutines
```

**Sources:** [pkg/service/handler.go:167-180](), [pkg/agent/agent.go:177-228](), [pkg/agent/agent.go:429-438]()

### Agent States

Agents maintain connection state through defined status constants:

| State | Value | Description |
|-------|-------|-------------|
| `StatusStart` | Initial | Agent created, handshake pending |
| `StatusHandshake` | After handshake | Handshake completed, awaiting ACK |
| `StatusWorking` | After handshake ACK | Fully connected, processing messages |
| `StatusClosed` | Terminal | Connection closed, cleanup complete |

**Sources:** [pkg/agent/agent.go:119](), [pkg/service/handler.go:260-270]()

## Agent Factory Pattern

The `AgentFactory` provides a factory pattern for creating agents with consistent configuration. This decouples agent creation from the handler service and enables dependency injection.

### Factory Implementation

```mermaid
classDiagram
    class agentFactoryImpl {
        -sessionPool SessionPool
        -appDieChan chan bool
        -decoder PacketDecoder
        -encoder PacketEncoder
        -heartbeatTimeout Duration
        -writeTimeout Duration
        -messageEncoder Encoder
        -messagesBufferSize int
        -metricsReporters []Reporter
        -serializer Serializer
        +CreateAgent(conn) Agent
    }
    
    class NewAgentFactory {
        <<function>>
        +NewAgentFactory(...params) AgentFactory
    }
    
    NewAgentFactory --> agentFactoryImpl : creates
```

The factory encapsulates all dependencies required for agent creation, including:
- Session pool for session management
- Packet encoders/decoders for message serialization
- Timeout configurations
- Metrics reporting
- Message buffer sizing

**Sources:** [pkg/agent/agent.go:145-170](), [pkg/agent/agent.go:173-175]()

## Message Processing Architecture

Agents handle multiple types of messages through dedicated processing channels and goroutines:

```mermaid
flowchart TD
    Client["Client Connection"] --> Agent["Agent"]
    
    Agent --> chSend["chSend Channel<br/>(pendingWrite)"]
    Agent --> chDie["chDie Channel<br/>(shutdown signal)"]
    Agent --> chStopWrite["chStopWrite Channel"]
    Agent --> chStopHeartbeat["chStopHeartbeat Channel"]
    
    subgraph "Agent Goroutines"
        HandleGoroutine["Handle()<br/>Main Loop"]
        WriteGoroutine["write()<br/>Output Processing"]
        HeartbeatGoroutine["heartbeat()<br/>Keep-alive"]
    end
    
    HandleGoroutine --> PacketDecoder["Packet Decoder"]
    PacketDecoder --> HandshakePacket["Handshake"]
    PacketDecoder --> DataPacket["Data"]
    PacketDecoder --> HeartbeatPacket["Heartbeat"]
    
    DataPacket --> MessageDecoder["Message Decoder"]
    MessageDecoder --> HandlerService["Handler Service"]
    
    HandlerService --> ResponseMID["ResponseMID()"]
    ResponseMID --> chSend
    
    Push["Push()"] --> chSend
    chSend --> WriteGoroutine
    WriteGoroutine --> PacketEncoder["Packet Encoder"]
    PacketEncoder --> Client
    
    HeartbeatGoroutine --> chSend
```

### Message Types and Processing

The agent processes several packet types with different handling logic:

| Packet Type | Processing | State Requirement |
|-------------|------------|-------------------|
| `Handshake` | Parse handshake data, validate, send response | Any |
| `HandshakeAck` | Set status to working | After handshake |
| `Data` | Decode message, route to handler service | Working |
| `Heartbeat` | Update last activity timestamp | Any |
| `Kick` | Graceful disconnect | Any |

**Sources:** [pkg/service/handler.go:224-290](), [pkg/agent/agent.go:519-558]()

## Pending Message System

Agents use a sophisticated pending message system to manage outbound communication:

```mermaid
classDiagram
    class pendingMessage {
        +ctx Context
        +typ MessageType
        +route string
        +mid uint
        +payload interface{}
        +err bool
    }
    
    class pendingWrite {
        +ctx Context
        +data []byte
        +err error
    }
    
    class agentImpl {
        -chSend chan pendingWrite
        -messagesBufferSize int
        +send(pendingMessage) error
        +Push(route, data) error
        +ResponseMID(ctx, mid, data) error
    }
    
    pendingMessage --> pendingWrite : serialized to
    agentImpl --> pendingMessage : creates
    agentImpl --> pendingWrite : sends via chSend
```

The system provides:
- **Buffered sending**: Messages queued in `chSend` channel to prevent blocking
- **Context propagation**: Request context carried through the message pipeline
- **Error handling**: Graceful degradation when channels are full or closed
- **Metrics reporting**: Channel capacity monitoring for performance insights

**Sources:** [pkg/agent/agent.go:91-104](), [pkg/agent/agent.go:265-311]()

## Heartbeat and Connection Health

Agents implement automatic heartbeat functionality to detect and handle disconnected clients:

### Heartbeat Mechanism

```mermaid
sequenceDiagram
    participant Agent
    participant Client
    participant HeartbeatTimer
    
    loop Every heartbeatTimeout
        HeartbeatTimer->>Agent: Ticker event
        Agent->>Agent: Check lastAt timestamp
        
        alt Client active (lastAt recent)
            Agent->>Client: Heartbeat packet
            Note over Agent: Continue monitoring
        else Client inactive (lastAt stale)
            Agent->>Agent: Close connection
            Note over Agent: Cleanup resources
        end
    end
    
    Note over Client: Client sends any packet
    Client->>Agent: Any packet
    Agent->>Agent: SetLastAt()
```

The heartbeat system:
- Monitors client activity via `lastAt` timestamp updates
- Sends periodic heartbeat packets to maintain connection
- Automatically closes stale connections after `2 * heartbeatTimeout`
- Updates activity timestamp on any received packet

**Sources:** [pkg/agent/agent.go:457-488](), [pkg/agent/agent.go:419-421]()

## Connection Cleanup and Resource Management

Agents implement comprehensive cleanup procedures to ensure proper resource deallocation:

### Cleanup Sequence

```mermaid
flowchart TD
    CloseCall["Close() called"] --> CheckStatus["Check if already closed"]
    CheckStatus -->|Already closed| ReturnError["Return ErrCloseClosedSession"]
    CheckStatus -->|Not closed| SetClosed["SetStatus(StatusClosed)"]
    
    SetClosed --> StopChannels["Close control channels"]
    StopChannels --> chStopWrite["close(chStopWrite)"]
    StopChannels --> chStopHeartbeat["close(chStopHeartbeat)"]
    StopChannels --> chDie["close(chDie)"]
    
    chDie --> SessionCallbacks["Execute session close callbacks"]
    SessionCallbacks --> ConnClose["conn.Close()"]
    ConnClose --> MetricsUpdate["Update connected clients metric"]
    
    subgraph "Goroutine Cleanup"
        WriteGoroutine["write() goroutine"] --> WriteExit["Exit on chStopWrite"]
        HeartbeatGoroutine["heartbeat() goroutine"] --> HeartbeatExit["Exit on chStopHeartbeat"]
        HandleGoroutine["Handle() goroutine"] --> HandleExit["Exit on chDie"]
    end
```

The cleanup process ensures:
- **Idempotent cleanup**: Multiple close calls are safe
- **Graceful shutdown**: All goroutines receive shutdown signals
- **Resource deallocation**: Network connections and channels are closed
- **Callback execution**: Session close callbacks are invoked
- **Metrics consistency**: Connected client counts are updated

**Sources:** [pkg/agent/agent.go:364-389](), [pkg/agent/agent.go:490-504]()

## Error Handling and Resilience

The agent system implements several patterns for robust error handling:

### Error Response System

When processing errors, agents can send structured error responses to clients:

```mermaid
flowchart TD
    Error["Handler Error"] --> AnswerWithError["AnswerWithError()"]
    AnswerWithError --> GetErrorPayload["util.GetErrorPayload()"]
    GetErrorPayload --> SerializeError["Serialize error with proper code"]
    SerializeError --> ResponseMID["Session.ResponseMID()"]
    ResponseMID --> Client["Send to client"]
    
    GetErrorPayload -->|Serialization fails| LogError["Log error, no response"]
    ResponseMID -->|Send fails| LogError
```

### Panic Recovery

Critical agent operations include panic recovery to prevent server crashes:

```mermaid
flowchart TD
    Operation["Agent Operation"] --> DeferRecover["defer recover()"]
    DeferRecover --> PanicCheck["Check for panic"]
    PanicCheck -->|No panic| Normal["Normal completion"]
    PanicCheck -->|Panic detected| LogPanic["Log panic details"]
    LogPanic --> ErrorResponse["Convert to error response"]
    ErrorResponse --> Client["Send error to client"]
```

**Sources:** [pkg/agent/agent.go:602-627](), [pkg/agent/agent.go:265-274]()

---

# Page: Component System

# Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/demo/cluster/services/connector.go
- examples/demo/cluster/services/room.go
- examples/demo/cluster_grpc/services/room.go

</details>



The Component System is Pitaya's architectural pattern for organizing game logic into modular, reusable units. Components encapsulate related functionality and provide a structured way to handle client requests, manage server-side logic, and facilitate inter-service communication through RPC calls.

For information about the request processing pipeline and middleware, see [Pipeline System](#3.2). For details about implementing specific handler and remote methods, see [Handlers and Remotes](#3.1).

## Component Structure

Components in Pitaya are Go structs that embed the `component.Base` type, providing access to the framework's core functionality. Each component typically manages a specific domain of game logic such as rooms, user management, or game mechanics.

```mermaid
classDiagram
    class component_Base {
        +Base
    }
    
    class Room {
        +component.Base
        +timer *timer.Timer
        +app pitaya.Pitaya
        +Stats *protos.Stats
        +Init()
        +AfterInit()
        +Entry(ctx, msg) JoinResponse
        +Join(ctx) JoinResponse
        +Message(ctx, msg)
        +MessageRemote(ctx, msg, bool, string) UserMessage
    }
    
    class Connector {
        +component.Base
        +app pitaya.Pitaya
        +GetSessionData(ctx) SessionData
        +SetSessionData(ctx, data) Response
        +NotifySessionData(ctx, data)
    }
    
    class ConnectorRemote {
        +component.Base
        +app pitaya.Pitaya
        +RemoteFunc(ctx, msg) RPCRes
        +Docs(ctx, doc) Doc
        +Descriptor(ctx, names) ProtoDescriptors
    }
    
    component_Base <|-- Room
    component_Base <|-- Connector
    component_Base <|-- ConnectorRemote
```

**Sources:** [examples/demo/cluster/services/room.go:15-24](), [examples/demo/cluster/services/connector.go:14-24]()

## Component Lifecycle

Components follow a defined lifecycle with initialization hooks that allow for setup and resource allocation. The framework automatically calls these methods during component registration and application startup.

```mermaid
sequenceDiagram
    participant App as "Pitaya Application"
    participant Comp as "Component Instance"
    participant Timer as "Timer Service"
    participant Group as "Group Service"
    
    App->>Comp: NewComponent(app)
    App->>Comp: Init()
    Comp->>Group: GroupCreate("room")
    App->>Comp: AfterInit()
    Comp->>Timer: NewTimer(interval, callback)
    Note over Comp: Component ready to handle requests
```

### Lifecycle Methods

| Method | Purpose | When Called |
|--------|---------|-------------|
| `Init()` | Initial setup, create groups, register data types | During component registration |
| `AfterInit()` | Post-initialization setup, start timers | After all components are initialized |

**Sources:** [examples/demo/cluster/services/room.go:74-87](), [examples/demo/cluster_grpc/services/room.go:82-98]()

## Handler Methods

Handler methods are public methods on components that process client requests. These methods follow specific naming and signature conventions to be automatically discoverable by Pitaya's routing system.

### Handler Method Signatures

```mermaid
graph TD
    Client["Client Request"] --> Router["Pitaya Router"]
    Router --> Handler["Handler Method"]
    
    Handler --> Session["GetSessionFromCtx(ctx)"]
    Handler --> Logger["GetDefaultLoggerFromCtx(ctx)"]
    Handler --> Response["Return Response"]
    
    subgraph "Handler Method Structure"
        Ctx["context.Context (required first param)"]
        Msg["Message struct (optional)"]
        Return["(response, error)"]
    end
```

### Handler Examples

The `Entry` handler demonstrates session binding:
- **Route:** `room.entry`
- **Purpose:** Initial client connection and session setup
- **Implementation:** [examples/demo/cluster/services/room.go:89-101]()

The `Join` handler manages group membership:
- **Route:** `room.join`  
- **Purpose:** Add user to room group and broadcast join event
- **Implementation:** [examples/demo/cluster/services/room.go:135-158]()

The `Message` handler broadcasts messages:
- **Route:** `room.message`
- **Purpose:** Distribute user messages to all room members
- **Implementation:** [examples/demo/cluster/services/room.go:172-180]()

**Sources:** [examples/demo/cluster/services/room.go:89-101,135-158,172-180](), [examples/demo/cluster/services/connector.go:55-72]()

## Remote Methods

Remote methods enable RPC communication between different Pitaya services in a distributed cluster. These methods are called by other services rather than directly by clients.

```mermaid
graph LR
    ServiceA["Service A"] -->|RPC Call| ServiceB["Service B"]
    ServiceB --> RemoteMethod["Remote Method"]
    RemoteMethod --> Response["RPC Response"]
    
    subgraph "Remote Component"
        ConnectorRemote["ConnectorRemote"]
        RemoteFunc["RemoteFunc(ctx, msg)"]
        Docs["Docs(ctx, doc)"]
    end
    
    ServiceB --> ConnectorRemote
    ConnectorRemote --> RemoteFunc
    ConnectorRemote --> Docs
```

### Remote Method Characteristics

- Must be public methods on components
- First parameter is always `context.Context`
- Can accept and return protocol buffer messages
- Called via `app.RPC()` or `app.RPCTo()` methods
- Enable cross-service communication in cluster mode

### Remote Examples

The `RemoteFunc` method handles generic RPC calls:
- **Route:** `connector.connectorremote.remotefunc`
- **Purpose:** Process remote function calls from other services
- **Implementation:** [examples/demo/cluster/services/connector.go:83-89]()

The `MessageRemote` method demonstrates RPC with multiple parameters:
- **Route:** `room.messageremote`
- **Purpose:** Echo messages for testing RPC functionality
- **Implementation:** [examples/demo/cluster/services/room.go:195-198]()

**Sources:** [examples/demo/cluster/services/connector.go:83-89](), [examples/demo/cluster/services/room.go:195-198](), [examples/demo/cluster_grpc/services/room.go:172-175]()

## Component Registration and Routing

Components are registered with the Pitaya application using constructor functions and the registration API. The framework automatically discovers handler and remote methods based on their signatures and naming conventions.

```mermaid
graph TD
    Constructor["NewRoom(app)"] --> Instance["Room Component Instance"]
    Constructor2["NewConnector(app)"] --> Instance2["Connector Component Instance"]
    
    Instance --> Registration["app.Register(room, WithName('room'))"]
    Instance2 --> Registration2["app.Register(connector, WithName('connector'))"]
    
    Registration --> Routes["Route Discovery"]
    Registration2 --> Routes
    
    Routes --> RoomRoutes["room.entry<br/>room.join<br/>room.message"]
    Routes --> ConnectorRoutes["connector.getsessiondata<br/>connector.setsessiondata"]
    Routes --> RemoteRoutes["room.messageremote<br/>connector.connectorremote.remotefunc"]
    
    subgraph "Route Format"
        Format["servicename.componentname.methodname"]
    end
```

### Constructor Pattern

Components use constructor functions that accept the Pitaya application instance:

- `NewRoom(app pitaya.Pitaya) *Room` - Creates room component
- `NewConnector(app pitaya.Pitaya) *Connector` - Creates connector component  
- `NewConnectorRemote(app pitaya.Pitaya) *ConnectorRemote` - Creates remote component

### Route Naming Convention

Routes are automatically generated from component and method names:
- **Format:** `servicename.componentname.methodname`
- **Example:** `room.join` for `Join` method on `Room` component
- **Remote Example:** `connector.connectorremote.remotefunc` for `RemoteFunc` method

**Sources:** [examples/demo/cluster/services/room.go:66-72](), [examples/demo/cluster/services/connector.go:37-45]()

---

# Page: Handlers and Remotes

# Handlers and Remotes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/demo/cluster/services/connector.go
- examples/demo/cluster/services/room.go
- examples/demo/cluster_grpc/services/room.go

</details>



This document explains how to implement handlers and remotes in Pitaya components. Handlers process incoming client requests, while remotes provide RPC endpoints that can be called by other services in a distributed cluster. Both are essential building blocks for implementing game logic in the component-based architecture.

For information about the overall component system architecture, see [Component System](#3). For details about request processing pipelines and middleware, see [Pipeline System](#3.2).

## Overview

In Pitaya, game logic is organized into **components** that expose two types of methods:

- **Handlers**: Methods that process requests from game clients (players)
- **Remotes**: Methods that can be called via RPC from other services in the cluster

Both handlers and remotes follow similar patterns but serve different purposes in the distributed architecture. Handlers form the client-facing API, while remotes enable inter-service communication in cluster deployments.

## Component Structure

Components in Pitaya embed `component.Base` and register their handler and remote methods automatically based on method signatures. The framework uses reflection to discover and route requests to the appropriate methods.

```mermaid
graph TD
    subgraph "Component Definition"
        ComponentStruct["Room struct<br/>component.Base"]
        HandlerMethods["Handler Methods<br/>Entry(), Join(), Message()"]
        RemoteMethods["Remote Methods<br/>MessageRemote()"]
    end
    
    subgraph "Request Routing"
        ClientRequest["Client Request<br/>room.join"]
        RPCRequest["RPC Request<br/>room.messageremote"]
        Router["Pitaya Router"]
    end
    
    subgraph "Method Execution"
        HandlerExec["Handler Execution<br/>ctx + request data"]
        RemoteExec["Remote Execution<br/>ctx + RPC parameters"]
    end
    
    ComponentStruct --> HandlerMethods
    ComponentStruct --> RemoteMethods
    
    ClientRequest --> Router
    RPCRequest --> Router
    
    Router --> HandlerExec
    Router --> RemoteExec
    
    HandlerExec --> HandlerMethods
    RemoteExec --> RemoteMethods
```

**Sources:** [examples/demo/cluster/services/room.go:16-24](), [examples/demo/cluster/services/connector.go:21-24]()

## Handler Implementation

Handlers are methods that process requests from game clients. They must follow a specific signature pattern and can accept various parameter types for request data.

### Handler Method Signature

Handler methods must:
- Take `context.Context` as the first parameter
- Accept request data as subsequent parameters (optional)
- Return a response and error

```mermaid
graph LR
    subgraph "Handler Examples"
        Entry["Entry(ctx, msg []byte)<br/>(*protos.JoinResponse, error)"]
        Join["Join(ctx)<br/>(*protos.JoinResponse, error)"]  
        Message["Message(ctx, *protos.UserMessage)<br/>(void)"]
        SetSession["SetSessionData(ctx, *SessionData)<br/>(*protos.Response, error)"]
    end
    
    subgraph "Parameter Types"
        ContextParam["context.Context<br/>(required first param)"]
        ByteParam["[]byte<br/>(raw message data)"]
        StructParam["*protos.UserMessage<br/>(decoded struct)"]
        NoParam["No additional params<br/>(request only)"]
    end
    
    subgraph "Return Types"
        StructReturn["*protos.JoinResponse<br/>(response struct)"]
        ByteReturn["[]byte<br/>(raw response)"]
        VoidReturn["void<br/>(notify only)"]
        ErrorReturn["error<br/>(required)"]
    end
    
    Entry --> ContextParam
    Entry --> ByteParam
    Entry --> StructReturn
    
    Join --> ContextParam
    Join --> NoParam
    Join --> StructReturn
    
    Message --> ContextParam
    Message --> StructParam
    Message --> VoidReturn
    
    SetSession --> ContextParam
    SetSession --> StructParam
    SetSession --> StructReturn
```

**Sources:** [examples/demo/cluster/services/room.go:90-101](), [examples/demo/cluster/services/room.go:135-158](), [examples/demo/cluster/services/room.go:173-180](), [examples/demo/cluster/services/connector.go:65-72]()

### Handler Types

Pitaya supports different handler types based on their return values:

| Handler Type | Return Signature | Purpose | Example |
|--------------|------------------|---------|---------|
| **Request** | `(response, error)` | Synchronous request-response | `Join()`, `GetSessionData()` |
| **Notify** | `()` | Fire-and-forget notifications | `Message()`, `NotifySessionData()` |
| **Raw** | `([]byte, error)` | Raw byte responses | `Leave()` |

### Common Handler Patterns

Most handlers follow these common patterns:

1. **Session Access**: Retrieve the client session from context
2. **Request Validation**: Validate input parameters
3. **Business Logic**: Execute game logic operations
4. **Response Generation**: Return structured response data

```mermaid
graph TD
    subgraph "Handler Execution Flow"
        Start["Handler Method Called"]
        GetSession["app.GetSessionFromCtx(ctx)"]
        GetLogger["pitaya.GetDefaultLoggerFromCtx(ctx)"]
        Validate["Validate Request Data"]
        Execute["Execute Business Logic"]
        Return["Return Response"]
    end
    
    subgraph "Session Operations"
        SessionBind["session.Bind(ctx, uid)"]
        SessionData["session.GetData() / SetData()"]
        SessionPush["session.Push(route, data)"]
    end
    
    subgraph "Group Operations"
        GroupAdd["app.GroupAddMember()"]
        GroupRemove["app.GroupRemoveMember()"]
        GroupBroadcast["app.GroupBroadcast()"]
    end
    
    Start --> GetSession
    GetSession --> GetLogger
    GetLogger --> Validate
    Validate --> Execute
    Execute --> Return
    
    Execute --> SessionBind
    Execute --> SessionData
    Execute --> SessionPush
    Execute --> GroupAdd
    Execute --> GroupRemove
    Execute --> GroupBroadcast
```

**Sources:** [examples/demo/cluster/services/room.go:90-101](), [examples/demo/cluster/services/room.go:135-158](), [examples/demo/cluster/services/connector.go:56-72]()

## Remote Implementation

Remotes are methods that can be called via RPC from other services in the cluster. They enable distributed communication between different server types (frontend/backend).

### Remote Method Signature

Remote methods follow similar patterns to handlers but are designed for inter-service communication:

- Take `context.Context` as the first parameter
- Accept RPC parameters as subsequent parameters
- Return response data and error
- Must be registered on components with "Remote" suffix in struct name

```mermaid
graph TD
    subgraph "Remote Component Examples"
        ConnectorRemote["ConnectorRemote struct<br/>component.Base"]
        RoomComponent["Room struct<br/>component.Base"]
    end
    
    subgraph "Remote Methods"
        RemoteFunc["RemoteFunc(ctx, *protos.RPCMsg)<br/>(*protos.RPCRes, error)"]
        MessageRemote["MessageRemote(ctx, *UserMessage, bool, string)<br/>(*UserMessage, error)"]
        Docs["Docs(ctx, *pitayaprotos.Doc)<br/>(*pitayaprotos.Doc, error)"]
    end
    
    subgraph "RPC Calls"
        RPCTo["app.RPCTo(ctx, serverID, route, response, request)"]
        RPC["app.RPC(ctx, route, response, request)"]
    end
    
    ConnectorRemote --> RemoteFunc
    ConnectorRemote --> Docs
    RoomComponent --> MessageRemote
    
    RPCTo --> RemoteFunc
    RPC --> MessageRemote
```

**Sources:** [examples/demo/cluster/services/connector.go:14-18](), [examples/demo/cluster/services/connector.go:84-89](), [examples/demo/cluster/services/room.go:196-198]()

### Remote Naming Convention

Remote components and methods follow specific naming conventions:

- **Remote Components**: Must have "Remote" suffix (e.g., `ConnectorRemote`)
- **Remote Routes**: Follow pattern `{service}.{component}.{method}` (lowercase)
- **Method Names**: Can be any valid Go method name

### RPC Call Patterns

Services can call remotes using two main patterns:

| Method | Purpose | Example Usage |
|--------|---------|---------------|
| `app.RPC()` | Call any available service | General distributed calls |
| `app.RPCTo()` | Call specific server instance | Targeted server communication |

**Sources:** [examples/demo/cluster/services/room.go:183-193](), [examples/demo/cluster_grpc/services/room.go:163-170]()

## Request and Response Flow

The following diagram illustrates how requests flow through the handler and remote system:

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant Frontend as "Frontend Server<br/>(Connector)"
    participant Backend as "Backend Server<br/>(Room)"
    participant RemoteService as "Remote Service<br/>(ConnectorRemote)"
    
    Note over Client,RemoteService: Handler Request Flow
    Client->>Frontend: "room.join" request
    Frontend->>Backend: RPC to room service
    Backend->>Backend: Room.Join() handler
    Backend->>Backend: app.GroupAddMember()
    Backend->>Frontend: response data
    Frontend->>Client: join response
    
    Note over Client,RemoteService: Remote Call Flow  
    Backend->>RemoteService: app.RPCTo("connector.connectorremote.remotefunc")
    RemoteService->>RemoteService: ConnectorRemote.RemoteFunc()
    RemoteService->>Backend: RPC response
    
    Note over Client,RemoteService: Push Notification Flow
    Backend->>Frontend: app.GroupBroadcast("onNewUser")
    Frontend->>Client: push notification
```

**Sources:** [examples/demo/cluster/services/room.go:135-158](), [examples/demo/cluster/services/connector.go:84-89](), [examples/demo/cluster/services/room.go:183-193]()

## Component Registration and Routing

Components are automatically registered with the Pitaya application, and their handler/remote methods are discovered via reflection:

```mermaid
graph TD
    subgraph "Component Registration"
        NewComponent["NewRoom(app) *Room<br/>NewConnectorRemote(app)"]
        AppRegister["app.Register(component)"]
        ReflectionScan["Reflection Method Discovery"]
    end
    
    subgraph "Route Generation"
        HandlerRoutes["Handler Routes<br/>room.join, room.message"]
        RemoteRoutes["Remote Routes<br/>connector.connectorremote.remotefunc"]
        RouteTable["Internal Route Table"]
    end
    
    subgraph "Request Dispatch"
        ClientRoute["Client: 'room.join'"]
        RPCRoute["RPC: 'connector.connectorremote.remotefunc'"]
        MethodInvocation["Method Invocation"]
    end
    
    NewComponent --> AppRegister
    AppRegister --> ReflectionScan
    ReflectionScan --> HandlerRoutes
    ReflectionScan --> RemoteRoutes
    HandlerRoutes --> RouteTable
    RemoteRoutes --> RouteTable
    
    ClientRoute --> RouteTable
    RPCRoute --> RouteTable
    RouteTable --> MethodInvocation
```

Routes are automatically generated based on:
- **Handler routes**: `{component}.{method}` (e.g., `room.join`)
- **Remote routes**: `{service}.{component}.{method}` (e.g., `connector.connectorremote.remotefunc`)

**Sources:** [examples/demo/cluster/services/room.go:66-72](), [examples/demo/cluster/services/connector.go:38-45]()

---

# Page: Pipeline System

# Pipeline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/demo/cluster_grpc/services/room.go
- examples/demo/pipeline/main.go

</details>



The Pipeline System provides a middleware architecture for processing requests and responses as they flow through the Pitaya framework. This system enables validation, logging, authentication, data transformation, and other cross-cutting concerns to be implemented in a reusable and composable manner.

This document covers the request processing pipeline and hooks. For information about message handlers themselves, see [Handler System](#2.2). For session data management, see [Session Management](#2.3).

## Overview

The pipeline system operates on two main levels:

1. **Handler Pipelines** - Execute before and after request handlers
2. **Data Pipelines** - Process inbound and outbound data streams
3. **Validation Pipelines** - Automatically validate request structures

Pipeline functions can modify context, transform data, perform validation, implement authentication, add logging, and handle errors in a centralized manner.

```mermaid
graph LR
    CLIENT["Client Request"] --> BEFORE["Before Pipeline"]
    BEFORE --> VALIDATION["Validation Pipeline"] 
    VALIDATION --> HANDLER["Request Handler"]
    HANDLER --> AFTER["After Pipeline"]
    AFTER --> RESPONSE["Response to Client"]
    
    INBOUND["Inbound Data Pipeline"] --> BEFORE
    AFTER --> OUTBOUND["Outbound Data Pipeline"]
```

**Sources:** [examples/demo/pipeline/main.go:1-117](), [examples/demo/cluster_grpc/services/room.go:62-72]()

## Handler Pipeline Hooks

Handler pipelines execute before and after each request handler invocation. They are configured using the `HandlerHooks` system during application setup.

### Before Handler Pipeline

Before pipelines execute prior to the request handler and can modify the request context and input parameters.

**Function Signature:**
```go
func(ctx context.Context, in interface{}) (context.Context, interface{}, error)
```

**Parameters:**
- `ctx` - Request context that can be modified
- `in` - Input parameters (typed as interface{})

**Returns:**
- Modified context
- Modified input parameters  
- Error to abort request processing

```mermaid
graph TD
    START["Request Received"] --> BP1["Before Pipeline 1"]
    BP1 --> BP2["Before Pipeline 2"] 
    BP2 --> BPN["Before Pipeline N"]
    BPN --> HANDLER["Handler Execution"]
    
    BP1 --> ERROR1["Error: Abort"]
    BP2 --> ERROR2["Error: Abort"] 
    BPN --> ERRORN["Error: Abort"]
```

**Example Implementation:**

```go
func (g *MetagameServer) simpleBefore(ctx context.Context, in interface{}) (context.Context, interface{}, error) {
    logger := pitaya.GetDefaultLoggerFromCtx(ctx)
    logger.Info("Simple Before exec")
    
    if in != nil {
        createPlayerArgs := in.(*CreatePlayerCheatArgs)
        logger.Infof("Name: %s", createPlayerArgs.Name)
        logger.Infof("Email: %s", createPlayerArgs.Email)
    }
    return ctx, in, nil
}
```

**Sources:** [examples/demo/pipeline/main.go:67-80]()

### After Handler Pipeline

After pipelines execute following handler completion and can modify responses or handle errors.

**Function Signature:**
```go
func(ctx context.Context, resp interface{}, err error) (interface{}, error)
```

**Parameters:**
- `ctx` - Request context
- `resp` - Handler response  
- `err` - Handler error (if any)

**Returns:**
- Modified response
- Modified error

**Example Implementation:**

```go
func (g *MetagameServer) simpleAfter(ctx context.Context, resp interface{}, err error) (interface{}, error) {
    logger := pitaya.GetDefaultLoggerFromCtx(ctx)
    logger.Infof("Simple After exec - response: %v , error: %v", resp, err)
    return resp, err
}
```

**Sources:** [examples/demo/pipeline/main.go:83-88]()

## Pipeline Registration

Pipelines are registered during application building using the `HandlerHooks` system:

```mermaid
graph TD
    BUILDER["Application Builder"] --> HOOKS["HandlerHooks"]
    HOOKS --> BEFORE_LIST["BeforeHandler List"]
    HOOKS --> AFTER_LIST["AfterHandler List"]
    
    BEFORE_LIST --> PB1["PushBack(beforeFunc1)"]
    BEFORE_LIST --> PB2["PushBack(beforeFunc2)"]
    
    AFTER_LIST --> PA1["PushBack(afterFunc1)"]
    AFTER_LIST --> PA2["PushBack(afterFunc2)"]
```

**Registration Example:**

```go
builder := pitaya.NewDefaultBuilder(*isFrontend, *svType, pitaya.Cluster, map[string]string{}, *config)
builder.HandlerHooks.BeforeHandler.PushBack(metagameServer.simpleBefore)
builder.HandlerHooks.AfterHandler.PushBack(metagameServer.simpleAfter)
```

Pipeline functions are executed in the order they are registered using `PushBack()`. Multiple pipelines can be chained together for complex processing workflows.

**Sources:** [examples/demo/pipeline/main.go:106-107]()

## Validation Pipeline

The validation pipeline automatically validates request structures using struct tags before handler execution.

### Configuration

Validation is enabled through the configuration system:

```go
config := config.NewDefaultPitayaConfig()
config.DefaultPipelines.StructValidation.Enabled = true
```

### Validation Tags

Request structures use validation tags to define constraints:

| Tag | Description | Example |
|-----|-------------|---------|
| `validate:"email"` | Email format validation | `Email string \`json:"email" validate:"email"\`` |
| `validate:"gte=0,lte=1000"` | Range validation | `Currency int \`validate:"gte=0,lte=1000"\`` |
| `validate:"required"` | Required field | `Name string \`validate:"required"\`` |

**Example Structure:**

```go
type CreatePlayerCheatArgs struct {
    Name         string `json:"name"`
    Email        string `json:"email" validate:"email"`
    SoftCurrency int    `json:"softCurrency" validate:"gte=0,lte=1000"`
    HardCurrency int    `json:"hardCurrency" validate:"gte=0,lte=200"`
}
```

The validation pipeline uses the `github.com/go-playground/validator` library for validation rules.

**Sources:** [examples/demo/pipeline/main.go:28-33](), [examples/demo/pipeline/main.go:101]()

## Data Processing Pipelines

Data pipelines process inbound and outbound byte streams, enabling compression, encryption, metrics collection, and other data transformations.

### Inbound Pipeline

Processes incoming data before deserialization:

```go
func (Stats *Stats) Inbound(ctx context.Context, in []byte) ([]byte, error) {
    Stats.inboundBytes += len(in)
    return in, nil
}
```

### Outbound Pipeline  

Processes outgoing data after serialization:

```go
func (Stats *Stats) Outbound(ctx context.Context, in []byte) ([]byte, error) {
    Stats.outboundBytes += len(in) 
    return in, nil
}
```

**Sources:** [examples/demo/cluster_grpc/services/room.go:63-72]()

## Pipeline Execution Flow

The complete pipeline execution sequence follows this pattern:

```mermaid
sequenceDiagram
    participant Client
    participant InboundPipeline as "Inbound Pipeline"
    participant BeforePipeline as "Before Pipeline"
    participant ValidationPipeline as "Validation Pipeline"  
    participant Handler
    participant AfterPipeline as "After Pipeline"
    participant OutboundPipeline as "Outbound Pipeline"
    
    Client->>InboundPipeline: Raw Request Data
    InboundPipeline->>BeforePipeline: Processed Data
    BeforePipeline->>ValidationPipeline: Context + Input
    ValidationPipeline->>Handler: Validated Input
    Handler->>AfterPipeline: Response + Error
    AfterPipeline->>OutboundPipeline: Final Response
    OutboundPipeline->>Client: Processed Response
    
    Note over ValidationPipeline: Validates struct tags
    Note over BeforePipeline: Can modify context/input
    Note over AfterPipeline: Can modify response/error
```

**Key Points:**

- Pipeline functions execute in registration order
- Any pipeline can abort processing by returning an error
- Context modifications propagate through the pipeline chain
- Data transformations are applied cumulatively

**Sources:** [examples/demo/pipeline/main.go:1-117](), [examples/demo/cluster_grpc/services/room.go:62-72]()

## Common Pipeline Patterns

### Authentication Pipeline

```go
func authBefore(ctx context.Context, in interface{}) (context.Context, interface{}, error) {
    // Extract and validate authentication token
    // Add user information to context
    return ctx, in, nil
}
```

### Logging Pipeline

```go
func loggingAfter(ctx context.Context, resp interface{}, err error) (interface{}, error) {
    logger := pitaya.GetDefaultLoggerFromCtx(ctx)
    logger.Infof("Handler completed - response: %v, error: %v", resp, err)
    return resp, err
}
```

### Metrics Pipeline

```go
func metricsBefore(ctx context.Context, in interface{}) (context.Context, interface{}, error) {
    // Record request metrics, timing, etc.
    return ctx, in, nil
}
```

**Sources:** [examples/demo/pipeline/main.go:67-88]()

---

# Page: Cluster Mode

# Cluster Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/tests.yaml
- .readthedocs.yaml
- docs/configuration.rst
- go.work
- pkg/agent/agent.go
- pkg/agent/agent_test.go
- pkg/builder.go
- pkg/cluster/nats_rpc_client.go
- pkg/cluster/nats_rpc_common.go
- pkg/cluster/nats_rpc_server.go
- pkg/cluster/nats_rpc_server_test.go
- pkg/config/config.go
- pkg/config/viper_config.go
- pkg/metrics/constants.go
- pkg/metrics/prometheus_reporter.go

</details>



Cluster mode enables Pitaya applications to run as distributed systems with multiple server instances coordinating through service discovery and inter-server communication. This mode allows horizontal scaling by deploying frontend servers to handle client connections and backend servers to process game logic, all communicating through a shared message bus.

For information about standalone single-server deployment, see [Architecture](#2). For details about individual components like service discovery and RPC communication, see [Service Discovery](#4.1) and [RPC Communication](#4.2).

## Architecture Overview

Cluster mode transforms Pitaya from a single-server application into a distributed system where servers discover each other and communicate via RPC calls. The architecture separates concerns between frontend servers that manage client connections and backend servers that handle business logic.

**Cluster Architecture Diagram**
```mermaid
graph TB
    subgraph "Client Layer"
        WEB["Web Browsers"]
        MOBILE["Mobile Apps"]
        GAMES["Game Clients"]
    end
    
    subgraph "Frontend Servers"
        FE1["Frontend Server 1<br/>connector"]
        FE2["Frontend Server 2<br/>connector"]
    end
    
    subgraph "Backend Servers"
        BE1["Room Server<br/>room"]
        BE2["Game Server<br/>game"]
        BE3["Worker Server<br/>worker"]
    end
    
    subgraph "Infrastructure"
        NATS["NATS Cluster<br/>Message Bus"]
        ETCD["etcd Cluster<br/>Service Discovery"]
        REDIS["Redis<br/>Worker Queue"]
    end
    
    WEB --> FE1
    MOBILE --> FE1
    GAMES --> FE2
    
    FE1 -.->|"RPC Calls"| BE1
    FE1 -.->|"RPC Calls"| BE2
    FE2 -.->|"RPC Calls"| BE3
    
    BE1 -.->|"RPC Calls"| BE2
    BE2 -.->|"RPC Calls"| BE3
    
    FE1 --> NATS
    FE2 --> NATS
    BE1 --> NATS
    BE2 --> NATS
    BE3 --> NATS
    
    FE1 --> ETCD
    FE2 --> ETCD
    BE1 --> ETCD
    BE2 --> ETCD
    BE3 --> ETCD
    
    BE3 --> REDIS
```

The cluster operates with three core infrastructure components:

- **NATS**: Message bus for inter-server RPC communication
- **etcd**: Distributed key-value store for service discovery
- **Redis**: Queue backend for worker job coordination

Sources: [pkg/cluster/nats_rpc_server.go:42-72](), [pkg/cluster/etcd_service_discovery.go](), [docs/configuration.rst:7-82]()

## Server Types and Roles

Cluster mode distinguishes between frontend and backend servers, each serving different purposes in the distributed architecture.

**Server Role Communication Flow**
```mermaid
graph LR
    subgraph "Frontend Servers"
        CONN["Connector<br/>Frontend=true"]
    end
    
    subgraph "Backend Servers"  
        ROOM["Room<br/>Frontend=false"]
        GAME["Game<br/>Frontend=false"]
        WORKER["Worker<br/>Frontend=false"]
    end
    
    subgraph "Client Communication"
        CLIENT["Game Clients"]
    end
    
    subgraph "Service Discovery"
        ETCD_SD["EtcdServiceDiscovery"]
    end
    
    subgraph "RPC Layer"
        NATS_CLIENT["NatsRPCClient"]
        NATS_SERVER["NatsRPCServer"]
    end
    
    CLIENT -->|"WebSocket/TCP"| CONN
    CONN -->|"Call()"| NATS_CLIENT
    NATS_CLIENT -->|"NATS Messages"| NATS_SERVER
    NATS_SERVER -->|"Process"| ROOM
    NATS_SERVER -->|"Process"| GAME
    NATS_SERVER -->|"Process"| WORKER
    
    CONN --> ETCD_SD
    ROOM --> ETCD_SD
    GAME --> ETCD_SD
    WORKER --> ETCD_SD
```

### Frontend Servers
Frontend servers (`Frontend=true`) handle client connections and act as gateways to the cluster:

- Accept WebSocket/TCP connections from clients
- Route client requests to appropriate backend servers via RPC
- Manage client sessions and connection state
- Subscribe to user-specific NATS topics for server-to-client messages

### Backend Servers  
Backend servers (`Frontend=false`) process application logic without direct client connections:

- Handle specific game logic (rooms, gameplay, user management)
- Process RPC requests from frontend servers
- Communicate with other backend servers as needed
- Can run specialized worker processes for background jobs

Sources: [pkg/cluster/nats_rpc_server.go:153-166](), [pkg/builder.go:116-132](), [pkg/cluster/server.go]()

## Initialization and Builder Configuration

Cluster mode is configured during application initialization through the `Builder` with `ServerMode` set to `Cluster`. The builder automatically sets up the required cluster components.

**Cluster Initialization Flow**
```mermaid
graph TD
    START["NewBuilder()"] --> MODE{"ServerMode == Cluster?"}
    MODE -->|"Yes"| ETCD["Create EtcdServiceDiscovery"]
    MODE -->|"No"| STANDALONE["Standalone Mode"]
    
    ETCD --> NATS_SERVER["Create NatsRPCServer"]
    NATS_SERVER --> NATS_CLIENT["Create NatsRPCClient"]
    NATS_CLIENT --> WORKER["Create Worker"]
    WORKER --> BUILD["Build() App"]
    
    BUILD --> INIT["app.Start()"]
    INIT --> SD_INIT["ServiceDiscovery.Init()"]
    INIT --> RPC_INIT["RPCServer.Init()"]
    INIT --> CLIENT_INIT["RPCClient.Init()"]
```

The builder creates cluster components automatically when `ServerMode` is set to `Cluster`:

```go
if serverMode == Cluster {
    serviceDiscovery, err = cluster.NewEtcdServiceDiscovery(config.Cluster.SD.Etcd, server, dieChan)
    rpcServer, err = cluster.NewNatsRPCServer(config.Cluster.RPC.Server.Nats, server, metricsReporters, dieChan, sessionPool)  
    rpcClient, err = cluster.NewNatsRPCClient(config.Cluster.RPC.Client.Nats, server, metricsReporters, dieChan)
}
```

Sources: [pkg/builder.go:116-132](), [pkg/builder.go:188-218]()

## Configuration Requirements

Cluster mode requires configuration of three main subsystems through the configuration system. Each component has extensive configuration options for production deployment.

### Service Discovery Configuration

| Configuration Key | Default | Description |
|-------------------|---------|-------------|
| `pitaya.cluster.sd.etcd.endpoints` | `localhost:2379` | Comma-separated etcd endpoints |
| `pitaya.cluster.sd.etcd.prefix` | `pitaya/` | Key prefix for service registration |
| `pitaya.cluster.sd.etcd.heartbeat.ttl` | `60s` | Heartbeat lease TTL |
| `pitaya.cluster.sd.etcd.syncservers.interval` | `120s` | Server sync interval |

### RPC Server Configuration  

| Configuration Key | Default | Description |
|-------------------|---------|-------------|
| `pitaya.cluster.rpc.server.nats.connect` | `nats://localhost:4222` | NATS server connection string |
| `pitaya.cluster.rpc.server.nats.services` | `30` | Number of concurrent service goroutines |
| `pitaya.cluster.rpc.server.nats.buffer.messages` | `75` | Message buffer size |
| `pitaya.cluster.rpc.server.nats.buffer.push` | `100` | Push message buffer size |

### RPC Client Configuration

| Configuration Key | Default | Description |
|-------------------|---------|-------------|
| `pitaya.cluster.rpc.client.nats.connect` | `nats://localhost:4222` | NATS server connection string |
| `pitaya.cluster.rpc.client.nats.requesttimeout` | `5s` | RPC request timeout |
| `pitaya.cluster.rpc.client.nats.maxreconnectionretries` | `15` | Maximum reconnection attempts |

Sources: [docs/configuration.rst:7-201](), [pkg/config/config.go:438-481]()

## Message Routing and Topics

Cluster mode uses a structured topic naming convention for NATS messages to route communications between servers and to specific users.

**NATS Topic Structure**
```mermaid
graph TD
    subgraph "Server-to-Server Topics"
        RPC["pitaya/servers/{serverType}/{serverID}"]
        BIND["pitaya/{serverType}/bindings"]
    end
    
    subgraph "User-Specific Topics"
        PUSH["pitaya/{serverType}/user/{userID}/push"]
        KICK["pitaya/{serverType}/user/{userID}/kick"]
    end
    
    subgraph "Message Flow"
        CLIENT_REQ["Client Request"] --> FRONTEND["Frontend Server"]
        FRONTEND --> RPC
        RPC --> BACKEND["Backend Server"]
        
        BACKEND --> PUSH
        PUSH --> FRONTEND
        FRONTEND --> CLIENT_RESP["Client Response"]
        
        BACKEND --> KICK
        KICK --> FRONTEND
        FRONTEND --> CLIENT_KICK["Client Kick"]
    end
```

### Topic Functions

The cluster uses specific functions to generate topic names consistently:

- `getChannel(serverType, serverID)`: Returns `pitaya/servers/{serverType}/{serverID}` for RPC calls
- `GetUserMessagesTopic(uid, svType)`: Returns `pitaya/{svType}/user/{uid}/push` for user messages  
- `GetUserKickTopic(uid, svType)`: Returns `pitaya/{svType}/user/{uid}/kick` for user kicks
- `GetBindBroadcastTopic(svType)`: Returns `pitaya/{svType}/bindings` for session binding notifications

Sources: [pkg/cluster/nats_rpc_server.go:137-150](), [pkg/cluster/nats_rpc_common.go:30-32]()

## Error Handling and Resilience

Cluster mode implements several resilience patterns to handle network failures and server outages gracefully.

### Connection Management

NATS connections include comprehensive error handlers:

- **Disconnect Handler**: Logs disconnection events and reasons
- **Reconnect Handler**: Logs successful reconnections with server details  
- **Closed Handler**: Triggers application shutdown on connection loss
- **Error Handler**: Handles slow consumer and other NATS-specific errors

### Request Timeout and Retry

RPC calls include timeout handling and error classification:

- Configurable request timeouts with `pitaya.cluster.rpc.client.nats.requesttimeout`
- Automatic retry logic with exponential backoff for connection failures
- Proper error propagation with custom error codes for timeout scenarios

### Message Buffer Management

The system includes buffer monitoring and capacity management:

- Configurable buffer sizes for different message types
- Metrics reporting for buffer capacity and dropped messages
- Graceful degradation when buffers reach capacity

Sources: [pkg/cluster/nats_rpc_common.go:34-71](), [pkg/cluster/nats_rpc_client.go:147-246](), [pkg/cluster/nats_rpc_server.go:399-433]()

---

# Page: Service Discovery

# Service Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/configuration.rst
- examples/demo/chat/main.go
- examples/demo/cluster/main.go
- examples/demo/cluster_grpc/main.go
- examples/demo/cluster_grpc/services/connector.go
- pkg/builder.go
- pkg/cluster/nats_rpc_client.go
- pkg/cluster/nats_rpc_common.go
- pkg/cluster/nats_rpc_server.go
- pkg/config/config.go
- pkg/config/viper_config.go

</details>



Service Discovery in Pitaya enables servers in a distributed cluster to automatically find and communicate with each other. This system maintains a registry of all available servers, their types, locations, and metadata, allowing for dynamic routing of RPC calls and coordination across the cluster.

For information about RPC communication between discovered services, see [RPC Communication](#4.2). For details about worker coordination, see [Worker System](#4.3).

## Overview

Pitaya's service discovery system is built on etcd, a distributed key-value store that provides strong consistency guarantees. When operating in cluster mode, each Pitaya server registers itself with the service discovery system, maintaining a heartbeat to indicate its availability. Other servers can then query the system to discover available services and route requests accordingly.

The service discovery system handles:
- Server registration and deregistration
- Health monitoring through heartbeat mechanisms
- Server metadata storage and retrieval
- Automatic cleanup of failed servers
- Service type-based filtering and routing

```mermaid
graph TB
    subgraph "Pitaya Cluster"
        FE1[Frontend1<br/>"connector"]
        FE2[Frontend2<br/>"connector"] 
        BE1[Backend1<br/>"room"]
        BE2[Backend2<br/>"game"]
    end
    
    subgraph "Service Discovery"
        ETCD[("etcd Cluster<br/>Key-Value Store")]
        SD[EtcdServiceDiscovery<br/>Component]
    end
    
    FE1 --> |"Register & Heartbeat"| SD
    FE2 --> |"Register & Heartbeat"| SD  
    BE1 --> |"Register & Heartbeat"| SD
    BE2 --> |"Register & Heartbeat"| SD
    
    SD --> |"Store Server Info"| ETCD
    
    FE1 --> |"Query Available Servers"| SD
    FE2 --> |"Query Available Servers"| SD
    BE1 --> |"Query Available Servers"| SD
    BE2 --> |"Query Available Servers"| SD
    
    SD --> |"Retrieve Server List"| ETCD
```

*Service Discovery Architecture Overview*

Sources: [pkg/builder.go:116-132](), [docs/configuration.rst:7-82]()

## etcd Implementation

Pitaya uses etcd as the backend for service discovery through the `EtcdServiceDiscovery` component. This implementation provides distributed coordination with strong consistency guarantees and automatic failover capabilities.

### Key Components

| Component | Purpose | Configuration Path |
|-----------|---------|-------------------|
| `EtcdServiceDiscovery` | Main service discovery implementation | `pitaya.cluster.sd.etcd` |
| etcd Client | Manages connection to etcd cluster | `pitaya.cluster.sd.etcd.endpoints` |
| Heartbeat Manager | Maintains server liveness | `pitaya.cluster.sd.etcd.heartbeat` |
| Server Registry | Stores server metadata | `pitaya.cluster.sd.etcd.prefix` |

```mermaid
graph TB
    subgraph "EtcdServiceDiscovery Component"
        ESD[EtcdServiceDiscovery]
        HC[Heartbeat Controller]
        SC[Server Cache]
        REG[Registration Manager]
    end
    
    subgraph "etcd Operations"
        LEASE[Lease Management]
        KV[Key-Value Operations] 
        WATCH[Watch Operations]
    end
    
    subgraph "etcd Key Structure"
        PREFIX["pitaya/servers/"]
        STYPE["/{serverType}/"]
        SID["/{serverID}"]
        META["{metadata}"]
    end
    
    ESD --> HC
    ESD --> SC  
    ESD --> REG
    
    HC --> LEASE
    REG --> KV
    SC --> WATCH
    
    KV --> PREFIX
    PREFIX --> STYPE
    STYPE --> SID
    SID --> META
```

*etcd Service Discovery Implementation Structure*

Sources: [pkg/config/config.go:288-360](), [pkg/builder.go:118-121]()

## Configuration

Service discovery configuration is defined in the `EtcdServiceDiscoveryConfig` structure and can be customized through various configuration keys.

### Core Settings

| Configuration Key | Default Value | Description |
|-------------------|---------------|-------------|
| `pitaya.cluster.sd.etcd.endpoints` | `["localhost:2379"]` | List of etcd server endpoints |
| `pitaya.cluster.sd.etcd.prefix` | `"pitaya/"` | Key prefix for server entries |
| `pitaya.cluster.sd.etcd.dialtimeout` | `5s` | Connection timeout for etcd |
| `pitaya.cluster.sd.etcd.heartbeat.ttl` | `60s` | Lease TTL for server registration |

### Advanced Configuration

```mermaid
graph LR
    subgraph "Connection Settings"
        ENDPOINTS["endpoints<br/>[]string"]
        TIMEOUT["dialtimeout<br/>time.Duration"]
        USER["user<br/>string"]  
        PASS["pass<br/>string"]
    end
    
    subgraph "Heartbeat Settings"
        TTL["heartbeat.ttl<br/>time.Duration"]
        LOG["heartbeat.log<br/>bool"]
    end
    
    subgraph "Sync Settings"  
        INTERVAL["syncservers.interval<br/>time.Duration"]
        PARALLEL["syncservers.parallelism<br/>int"]
    end
    
    subgraph "Lease Management"
        GRANT_TIMEOUT["grantlease.timeout<br/>time.Duration"]
        GRANT_RETRIES["grantlease.maxretries<br/>int"]
        GRANT_INTERVAL["grantlease.retryinterval<br/>time.Duration"]
    end
```

*Service Discovery Configuration Structure*

Sources: [pkg/config/config.go:288-360](), [docs/configuration.rst:22-82]()

## Server Registration Process

When a Pitaya server starts in cluster mode, it automatically registers itself with the service discovery system through a multi-step process.

### Registration Flow

1. **Initialization**: The `EtcdServiceDiscovery` component is created during application startup
2. **Connection**: Establishes connection to the etcd cluster  
3. **Lease Creation**: Obtains a lease for the server's registration
4. **Key Registration**: Stores server metadata under a structured key path
5. **Heartbeat**: Maintains the lease through periodic renewal

```mermaid
sequenceDiagram
    participant APP as "Pitaya App"
    participant ESD as "EtcdServiceDiscovery" 
    participant ETCD as "etcd Cluster"
    
    APP->>ESD: "NewEtcdServiceDiscovery(config, server, dieChan)"
    ESD->>ETCD: "Connect(endpoints)"
    ETCD-->>ESD: "Connection Established"
    
    APP->>ESD: "Init()"
    ESD->>ETCD: "Grant(lease, TTL)"
    ETCD-->>ESD: "Lease ID"
    
    ESD->>ETCD: "Put(serverKey, serverInfo, lease)"
    ETCD-->>ESD: "Registration Complete"
    
    loop "Heartbeat Loop"
        ESD->>ETCD: "KeepAlive(lease)"
        ETCD-->>ESD: "Lease Renewed"
    end
    
    APP->>ESD: "Shutdown()"
    ESD->>ETCD: "Revoke(lease)"
    ESD->>ETCD: "Close()"
```

*Server Registration Sequence*

Sources: [pkg/builder.go:118-121](), [docs/configuration.rst:38-73]()

## Service Discovery Integration

The service discovery system integrates tightly with other Pitaya components, particularly the RPC system and routing mechanisms.

### Integration Points

| Component | Integration Purpose | Key Interface |
|-----------|-------------------|---------------|
| Router | Server selection for RPC calls | `SetServiceDiscovery()` |
| RPC Client | Target server resolution | Server list queries |
| RPC Server | Service availability | Registration and heartbeat |
| Remote Service | Cross-server communication | Server metadata access |

```mermaid
graph TB
    subgraph "Service Discovery Core"
        SD[ServiceDiscovery<br/>Interface]
        ESD[EtcdServiceDiscovery<br/>Implementation]
    end
    
    subgraph "Routing System"  
        ROUTER[Router]
        ROUTES[Route Functions]
    end
    
    subgraph "RPC System"
        RPC_CLIENT[RPCClient]
        RPC_SERVER[RPCServer] 
        REMOTE_SVC[RemoteService]
    end
    
    subgraph "Application Layer"
        HANDLERS[Handler Components]
        REMOTES[Remote Components]
    end
    
    SD --> ESD
    
    ROUTER --> SD
    ROUTES --> ROUTER
    
    RPC_CLIENT --> SD
    REMOTE_SVC --> SD
    RPC_SERVER --> SD
    
    HANDLERS --> REMOTE_SVC
    REMOTES --> REMOTE_SVC
    
    REMOTE_SVC --> RPC_CLIENT
```

*Service Discovery Integration Architecture*

Sources: [pkg/builder.go:200-218](), [examples/demo/cluster/main.go:48-63]()

## Monitoring and Health Management

The service discovery system provides built-in monitoring and health management features to ensure cluster reliability.

### Health Check Mechanisms

- **Lease-based Heartbeat**: Each server maintains a lease that expires if not renewed
- **Automatic Cleanup**: Failed servers are automatically removed when leases expire  
- **Sync Operations**: Periodic synchronization ensures consistency across the cluster
- **Retry Logic**: Configurable retry mechanisms for transient failures

### Key Monitoring Configuration

| Setting | Purpose | Default |
|---------|---------|---------|
| `heartbeat.ttl` | How long a server can be unreachable | `60s` |
| `syncservers.interval` | How often to sync server list | `120s` |
| `grantlease.maxretries` | Max retries for lease operations | `15` |
| `shutdown.delay` | Delay before shutdown after deregistration | `10ms` |

```mermaid
graph TB
    subgraph "Health Monitoring"
        HB[Heartbeat Monitor]
        LEASE[Lease Manager]  
        SYNC[Sync Controller]
    end
    
    subgraph "Failure Detection"
        EXPIRED[Expired Lease Detection]
        CLEANUP[Automatic Cleanup]
        RETRY[Retry Logic]
    end
    
    subgraph "etcd Events"
        WATCH[Key Watch Events]
        EXPIRE[Lease Expiration]
        DELETE[Key Deletion]
    end
    
    HB --> LEASE
    LEASE --> EXPIRED
    EXPIRED --> CLEANUP
    
    SYNC --> WATCH
    WATCH --> CLEANUP
    
    CLEANUP --> DELETE
    RETRY --> LEASE
    
    EXPIRE --> CLEANUP
```

*Health Monitoring and Failure Detection*

Sources: [docs/configuration.rst:38-82](), [pkg/config/config.go:325-358]()

---

# Page: RPC Communication

# RPC Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/tests.yaml
- .readthedocs.yaml
- docs/configuration.rst
- go.work
- pkg/agent/agent.go
- pkg/agent/agent_test.go
- pkg/builder.go
- pkg/cluster/nats_rpc_client.go
- pkg/cluster/nats_rpc_common.go
- pkg/cluster/nats_rpc_server.go
- pkg/cluster/nats_rpc_server_test.go
- pkg/config/config.go
- pkg/config/viper_config.go
- pkg/metrics/constants.go
- pkg/metrics/prometheus_reporter.go

</details>



This page covers Pitaya's inter-service communication mechanisms in cluster mode, focusing on the RPC (Remote Procedure Call) protocols used for communication between distributed server instances. RPC communication enables frontend servers to call methods on backend servers and facilitates various distributed operations like session management, user messaging, and service coordination.

For information about service discovery and server registration, see [Service Discovery](#4.1). For details about the worker system that handles background jobs, see [Worker System](#4.3).

## RPC Protocol Support

Pitaya supports two RPC protocols for inter-service communication:

| Protocol | Primary Use Case | Implementation Status |
|----------|------------------|----------------------|
| **NATS** | Main RPC protocol for all cluster operations | Fully implemented |
| **gRPC** | Alternative RPC protocol option | Configurable via settings |

The NATS implementation serves as the primary RPC mechanism and provides publish-subscribe messaging capabilities alongside traditional request-response RPC patterns.

Sources: [docs/configuration.rst:83-245](), [pkg/config/config.go:178-274]()

## NATS RPC Architecture

### Core Components

```mermaid
graph TB
    subgraph "Frontend Server"
        FC["NatsRPCClient"]
        FS["NatsRPCServer"]
        FHandler["Handler Service"]
    end
    
    subgraph "Backend Server"
        BC["NatsRPCClient"]
        BS["NatsRPCServer"]
        BHandler["Handler Service"]
    end
    
    subgraph "NATS Infrastructure"
        NCluster["NATS Cluster"]
        Topics["Message Topics"]
    end
    
    FC -->|"Call()"| NCluster
    NCluster -->|"Request"| BS
    BS -->|"Response"| NCluster
    NCluster -->|"Response"| FC
    
    BC -->|"SendPush()"| Topics
    Topics -->|"User Messages"| FS
    
    FS -->|"processMessages()"| FHandler
    BS -->|"processMessages()"| BHandler
```

The NATS RPC system consists of client and server components on each Pitaya server instance, communicating through a NATS message broker cluster.

Sources: [pkg/cluster/nats_rpc_client.go:46-63](), [pkg/cluster/nats_rpc_server.go:42-72]()

### Message Channel Architecture

```mermaid
graph LR
    subgraph "NatsRPCServer Channels"
        subChan["subChan<br/>*nats.Msg"]
        bindingsChan["bindingsChan<br/>*nats.Msg"]
        userPushCh["userPushCh<br/>*protos.Push"]
        userKickCh["userKickCh<br/>*protos.KickMsg"]
        unhandledReqCh["unhandledReqCh<br/>*protos.Request"]
    end
    
    subgraph "Message Processing"
        handleMessages["handleMessages()"]
        processMessages["processMessages()"]
        processPushes["processPushes()"]
        processKick["processKick()"]
        processBindings["processSessionBindings()"]
    end
    
    subChan --> handleMessages
    handleMessages --> unhandledReqCh
    unhandledReqCh --> processMessages
    
    userPushCh --> processPushes
    userKickCh --> processKick
    bindingsChan --> processBindings
```

The server uses separate channels for different message types to enable concurrent processing and prevent message type interference.

Sources: [pkg/cluster/nats_rpc_server.go:53-59](), [pkg/cluster/nats_rpc_server.go:205-242]()

## NATS Topic Structure

### Request-Response Topics

The RPC system uses structured topic names for routing messages to specific server instances:

```mermaid
graph TD
    subgraph "Topic Naming Convention"
        ServerChannel["getChannel(serverType, serverID)<br/>'pitaya/servers/{type}/{id}'"]
        UserPush["GetUserMessagesTopic(uid, serverType)<br/>'pitaya/{type}/user/{uid}/push'"]
        UserKick["GetUserKickTopic(uid, serverType)<br/>'pitaya/{type}/user/{uid}/kick'"]
        Bindings["GetBindBroadcastTopic(serverType)<br/>'pitaya/{type}/bindings'"]
    end
    
    subgraph "Usage"
        RPCCalls["Direct RPC Calls"]
        PushMessages["Push to Users"]
        KickUsers["Kick Users"]
        SessionBinding["Session Binding Events"]
    end
    
    ServerChannel --> RPCCalls
    UserPush --> PushMessages
    UserKick --> KickUsers
    Bindings --> SessionBinding
```

Each topic serves a specific communication pattern in the distributed system.

Sources: [pkg/cluster/nats_rpc_common.go:30-32](), [pkg/cluster/nats_rpc_server.go:137-150]()

### Message Flow Patterns

```mermaid
sequenceDiagram
    participant FC as "Frontend Client"
    participant FS as "Frontend Server"
    participant NATS as "NATS Broker"
    participant BS as "Backend Server"
    
    Note over FC,BS: RPC Request-Response Flow
    FC->>FS: Game Request
    FS->>NATS: Call() to pitaya/servers/game/server1
    NATS->>BS: Route to Backend
    BS->>BS: processMessages()
    BS->>NATS: Response
    NATS->>FS: Response
    FS->>FC: Game Response
    
    Note over FC,BS: Push Message Flow
    BS->>NATS: SendPush() to pitaya/connector/user/123/push
    NATS->>FS: User Push Message
    FS->>FS: processPushes()
    FS->>FC: Push to Client
```

The system supports both synchronous RPC calls and asynchronous push messaging patterns.

Sources: [pkg/cluster/nats_rpc_client.go:147-246](), [pkg/cluster/nats_rpc_server.go:316-324]()

## RPC Client Implementation

### Core Client Operations

The `NatsRPCClient` provides methods for different types of remote communication:

| Method | Purpose | Target |
|--------|---------|---------|
| `Call()` | Synchronous RPC requests | Specific server instance |
| `SendPush()` | Asynchronous user messages | Frontend server handling user |
| `SendKick()` | User disconnection | Frontend server handling user |
| `BroadcastSessionBind()` | Session binding notifications | All servers of same type |

The client handles request routing, timeout management, and error handling for all outbound communications.

Sources: [pkg/cluster/nats_rpc_client.go:105-144](), [pkg/cluster/nats_rpc_client.go:147-246]()

### Request Processing

```mermaid
graph TD
    subgraph "RPC Call Flow"
        BuildReq["buildRequest()"]
        Marshal["proto.Marshal()"]
        NatsReq["conn.Request()"]
        Unmarshal["proto.Unmarshal()"]
        ErrorHandle["Error Handling"]
    end
    
    subgraph "Context Management"
        Tracing["tracing.StartSpan()"]
        Timeout["Request Timeout"]
        Metrics["metrics.ReportTimingFromCtx()"]
    end
    
    BuildReq --> Marshal
    Marshal --> NatsReq
    NatsReq --> Unmarshal
    Unmarshal --> ErrorHandle
    
    Tracing --> BuildReq
    Timeout --> NatsReq
    Metrics --> ErrorHandle
```

Each RPC call includes distributed tracing, timeout handling, and metrics collection.

Sources: [pkg/cluster/nats_rpc_client.go:192-246]()

## RPC Server Implementation

### Request Processing Architecture

The `NatsRPCServer` processes incoming requests using a configurable number of worker goroutines:

```mermaid
graph LR
    subgraph "Incoming Messages"
        NATSMsg["NATS Messages"]
        SubChan["subChan"]
    end
    
    subgraph "Processing Pool"
        Worker1["processMessages(0)"]
        Worker2["processMessages(1)"]
        WorkerN["processMessages(n)"]
    end
    
    subgraph "Request Handling"
        UnhandledCh["unhandledReqCh"]
        PitayaServer["pitayaServer.Call()"]
        Response["Response Marshal"]
        Publish["conn.Publish()"]
    end
    
    NATSMsg --> SubChan
    SubChan --> UnhandledCh
    UnhandledCh --> Worker1
    UnhandledCh --> Worker2
    UnhandledCh --> WorkerN
    
    Worker1 --> PitayaServer
    Worker2 --> PitayaServer
    WorkerN --> PitayaServer
    
    PitayaServer --> Response
    Response --> Publish
```

The server uses a pool of worker goroutines to process requests concurrently while maintaining message ordering per connection.

Sources: [pkg/cluster/nats_rpc_server.go:277-302](), [pkg/cluster/nats_rpc_server.go:366-368]()

### Buffer Management and Metrics

The server monitors channel capacities and reports metrics to prevent message dropping:

| Channel | Purpose | Buffer Configuration |
|---------|---------|---------------------|
| `subChan` | Incoming RPC requests | `pitaya.cluster.rpc.server.nats.buffer.messages` |
| `userPushCh` | User push messages | `pitaya.cluster.rpc.server.nats.buffer.push` |
| `bindingsChan` | Session binding events | Same as messages buffer |

The server reports channel capacity metrics and warns when channels approach maximum capacity.

Sources: [pkg/cluster/nats_rpc_server.go:399-433](), [docs/configuration.rst:97-104]()

## Configuration

### NATS RPC Configuration

The RPC system provides extensive configuration options for both client and server components:

#### Server Configuration
```
pitaya.cluster.rpc.server.nats.connect: "nats://localhost:4222"
pitaya.cluster.rpc.server.nats.services: 30
pitaya.cluster.rpc.server.nats.buffer.messages: 75
pitaya.cluster.rpc.server.nats.buffer.push: 100
```

#### Client Configuration  
```
pitaya.cluster.rpc.client.nats.connect: "nats://localhost:4222"
pitaya.cluster.rpc.client.nats.requesttimeout: "5s"
pitaya.cluster.rpc.client.nats.maxreconnectionretries: 15
```

### Connection Quality Settings

Both client and server support advanced connection management:

| Setting | Purpose | Default |
|---------|---------|---------|
| `websocketcompression` | Enable compression for NATS over WebSocket | `true` |
| `reconnectjitter` | Random delay for reconnection without TLS | `100ms` |
| `reconnectjittertls` | Random delay for reconnection with TLS | `1s` |
| `pinginterval` | Heartbeat interval for connection monitoring | `2m` |
| `maxpingsoutstanding` | Maximum pending pings before error | `3` |

Sources: [docs/configuration.rst:117-192](), [pkg/config/viper_config.go:66-86]()

## Integration Points

### Service Discovery Integration

The RPC system integrates with etcd service discovery to route requests to available servers:

```mermaid
graph TB
    subgraph "Service Discovery"
        ETCD["etcd Cluster"]
        ServiceInfo["Server Registration"]
    end
    
    subgraph "RPC Routing"
        Router["Router"]
        ServerLookup["Server Lookup"]
        Channel["getChannel(type, id)"]
    end
    
    subgraph "Message Delivery"
        NATSCall["NATS Request"]
        TargetServer["Target Server"]
    end
    
    ETCD --> ServiceInfo
    ServiceInfo --> Router
    Router --> ServerLookup
    ServerLookup --> Channel
    Channel --> NATSCall
    NATSCall --> TargetServer
```

The router uses service discovery information to determine the correct NATS topic for each RPC call.

Sources: [pkg/cluster/nats_rpc_client.go:215](), [pkg/cluster/nats_rpc_common.go:30-32]()

### Session Management Integration

The RPC server coordinates with session management for user-specific operations:

- **Session Binding**: Broadcasts session bind events to other servers via `GetBindBroadcastTopic()`
- **User Push**: Routes push messages to users via `GetUserMessagesTopic()`  
- **User Kick**: Handles user disconnection via `GetUserKickTopic()`

Each frontend server subscribes to user-specific topics when sessions are bound, enabling direct message delivery.

Sources: [pkg/cluster/nats_rpc_server.go:152-166](), [pkg/cluster/nats_rpc_server.go:190-203]()

---

# Page: Worker System

# Worker System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/configuration.rst
- examples/demo/worker/protos/arg.pb.go
- examples/demo/worker/protos/response.pb.go
- pkg/builder.go
- pkg/cluster/nats_rpc_client.go
- pkg/cluster/nats_rpc_common.go
- pkg/cluster/nats_rpc_server.go
- pkg/config/config.go
- pkg/config/viper_config.go

</details>



The Worker System in Pitaya provides a mechanism for asynchronous task processing, allowing game servers to offload time-consuming operations from the main request-response cycle. This enables your game server to remain responsive while handling resource-intensive background tasks.

## Overview

Pitaya's Worker System is built on top of the `topfreegames/go-workers` library (as seen in the go.mod dependencies), which provides a Redis-backed background job processing framework. This integration allows Pitaya applications to handle asynchronous tasks reliably and at scale.

```mermaid
graph TD
    A["Pitaya Application"] --> |"Enqueues tasks"| B[("Redis Queue")]
    B --> |"Dequeues tasks"| C["Worker Processes"]
    C --> |"Executes"| D["Task Handlers"]
```

Sources: [go.mod:25]()

## Architecture and Components

The Worker System consists of four main components:

1. **Task Producer** - Components in your Pitaya application that create and enqueue tasks
2. **Redis Queue** - Stores pending tasks in a distributed, persistent queue
3. **Worker Processes** - Separate processes that dequeue and execute tasks
4. **Task Handlers** - Code that implements the actual task logic

Tasks flow through the system in a well-defined sequence:

```mermaid
sequenceDiagram
    participant App as "Pitaya Application"
    participant Queue as "Redis Queue"
    participant Worker as "Worker Process"
    
    App->>Queue: Enqueue task with arguments
    Note over Queue: Task stored in queue
    Worker->>Queue: Poll for new tasks
    Queue->>Worker: Return task data
    Note over Worker: Execute task handler
    alt Task succeeds
        Note over Worker: Mark as completed
    else Task fails
        Note over Worker: Retry or move to error queue
    end
```

Sources: [go.mod:25]()

## Message Format

Tasks in the Worker System use Protocol Buffers for serialization, as demonstrated in the example code. This provides efficient serialization and type safety. Example message structures include:

| Message Type | Purpose | Fields |
|--------------|---------|--------|
| `Arg` | Task input parameters | `msg`: string |
| `Response` | Task execution result | `code`: int32, `msg`: string |

Sources: [examples/demo/worker/protos/arg.pb.go:21-26](), [examples/demo/worker/protos/response.pb.go:21-27]()

## Common Use Cases

The Worker System is particularly useful for the following scenarios:

1. **Long-running operations** - Database batch operations, complex calculations, or simulations
2. **Resource-intensive tasks** - Image/video processing, physics calculations, AI pathfinding
3. **Scheduled tasks** - Daily rewards, server maintenance, leaderboard resets
4. **External service integration** - Email sending, push notifications, third-party API calls
5. **Analytics processing** - Player behavior analysis, game metrics calculation

## Configuration and Setup

The Worker System requires Redis for its operation. Configuration typically includes:

- Redis connection settings (host, port, credentials)
- Worker pool size and concurrency settings
- Task queue names and namespaces
- Retry policies for failed tasks
- Task timeouts and resource limits

## Worker Implementation Structure

A typical worker implementation in Pitaya follows this pattern:

```mermaid
classDiagram
    class WorkerSystem {
        +Configure(config)
        +RegisterWorker(taskName, handler)
        +EnqueueTask(taskName, args)
        +StartWorkers()
        +StopWorkers()
    }
    
    class TaskHandler {
        +Process(args) Response
    }
    
    class RedisQueue {
        +Enqueue(task)
        +Dequeue() Task
    }
    
    WorkerSystem --> RedisQueue : uses
    WorkerSystem --> TaskHandler : registers
```

Sources: [go.mod:25]()

## Best Practices

For effective use of the Worker System, consider these best practices:

1. **Design for idempotency** - Tasks should produce the same result when executed multiple times
2. **Handle failures gracefully** - Implement proper error handling and retry strategies
3. **Use appropriate timeouts** - Set reasonable timeouts to avoid worker processes being blocked indefinitely
4. **Monitor queue sizes** - Track queue metrics to detect bottlenecks or system overload
5. **Limit task size** - Keep task payloads small, storing large data externally if needed
6. **Consider database transactions** - For tasks that modify data, ensure database operations are atomic

## Performance Considerations

The Worker System's performance depends on several factors:

| Factor | Impact | Recommendation |
|--------|--------|----------------|
| Redis performance | Queue throughput | Use dedicated Redis instance for production |
| Worker concurrency | Processing capacity | Set based on available CPU resources |
| Task complexity | Processing time | Break complex tasks into smaller subtasks |
| Serialization overhead | Enqueue/dequeue speed | Keep task payloads compact |
| Retry settings | System resilience | Configure appropriate retry limits and backoff |

## Integration with Pitaya Components

The Worker System integrates with other Pitaya components as follows:

```mermaid
graph TD
    A["Frontend Server"] --> B["Worker System"]
    C["Backend Server"] --> B
    B --> D[("Redis")]
    E["Components"] --> B
    F["Handlers"] --> B
    G["Remote Services"] --> B
```

This integration allows background tasks to be initiated from any part of your Pitaya application, whether it's a frontend server handling client connections, a backend server processing game logic, or a component handling specific game features.

Sources: [go.mod:25]()

## Conclusion

The Worker System provides a robust solution for handling asynchronous tasks in Pitaya applications. By leveraging Redis as a queue backend and the go-workers library, it enables efficient processing of background tasks without impacting the responsiveness of your game server.

---

# Page: Group Management

# Group Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/demo/chat/main.go
- examples/demo/cluster/main.go
- examples/demo/cluster/services/connector.go
- examples/demo/cluster/services/room.go
- examples/demo/cluster_grpc/main.go
- examples/demo/cluster_grpc/services/connector.go

</details>



Group Management in Pitaya provides a system for organizing client sessions into logical collections and enabling efficient broadcasting of messages to multiple users simultaneously. This system is fundamental for implementing features like chat rooms, game lobbies, multiplayer sessions, and any scenario requiring coordinated communication among multiple connected clients.

For information about session management and client connections, see [Session Management](#2.3). For details about message handling and routing, see [Handler System](#2.2).

## Overview

The group management system operates through the `groups` package and provides memory-based grouping of sessions identified by their unique identifiers (UIDs). Groups support dynamic membership management, allowing sessions to join and leave groups during their lifecycle, and provide broadcasting capabilities to efficiently send messages to all group members.

```mermaid
graph TB
    subgraph "Group Management Architecture"
        APP["Pitaya Application"]
        GS["Groups Service<br/>(MemoryGroupService)"]
        GM["Group Manager<br/>(groups.NewMemoryGroupService)"]
    end
    
    subgraph "Session Integration"
        S1["Session 1<br/>(UID: user123)"]
        S2["Session 2<br/>(UID: user456)"]
        S3["Session 3<br/>(UID: user789)"]
    end
    
    subgraph "Group Operations"
        CREATE["GroupCreate<br/>(room creation)"]
        ADD["GroupAddMember<br/>(join operations)"]
        REMOVE["GroupRemoveMember<br/>(leave operations)"]
        LIST["GroupMembers<br/>(member listing)"]
        COUNT["GroupCountMembers<br/>(statistics)"]
        BROADCAST["GroupBroadcast<br/>(message distribution)"]
    end
    
    subgraph "Group Storage"
        ROOM1["Group: 'room'<br/>[user123, user456]"]
        LOBBY1["Group: 'lobby'<br/>[user789]"]
        CHAT1["Group: 'chat'<br/>[user123, user789]"]
    end
    
    APP --> GS
    GS --> GM
    
    S1 --> ADD
    S2 --> ADD
    S3 --> ADD
    
    CREATE --> ROOM1
    ADD --> ROOM1
    ADD --> LOBBY1
    ADD --> CHAT1
    
    BROADCAST --> ROOM1
    BROADCAST --> LOBBY1
    BROADCAST --> CHAT1
    
    LIST --> ROOM1
    COUNT --> ROOM1
    REMOVE --> ROOM1
```

Sources: [examples/demo/chat/main.go:111](), [examples/demo/cluster/main.go:99](), [examples/demo/cluster_grpc/main.go:115]()

## Group Service Configuration

Group services are configured during application initialization through the builder pattern. Pitaya provides a memory-based group service implementation that stores group membership information in local memory.

```mermaid
graph LR
    subgraph "Application Builder"
        BUILDER["pitaya.NewDefaultBuilder"]
        CONFIG["builder.Config.Groups.Memory"]
        GROUPS["builder.Groups"]
    end
    
    subgraph "Group Service Creation"
        MEMORY["groups.NewMemoryGroupService"]
        SERVICE["MemoryGroupService Instance"]
    end
    
    subgraph "Application Build"
        APP["app = builder.Build()"]
        RUNTIME["Group Operations Available"]
    end
    
    BUILDER --> CONFIG
    CONFIG --> MEMORY
    MEMORY --> SERVICE
    SERVICE --> GROUPS
    GROUPS --> APP
    APP --> RUNTIME
```

The group service is assigned to the builder before application construction:

| Configuration Step | Code Location | Purpose |
|-------------------|---------------|---------|
| Service Creation | `groups.NewMemoryGroupService(builder.Config.Groups.Memory)` | Initialize memory-based group storage |
| Builder Assignment | `builder.Groups = service` | Attach group service to application builder |
| Application Build | `app = builder.Build()` | Integrate group service into runtime |

Sources: [examples/demo/chat/main.go:111](), [examples/demo/cluster/main.go:99](), [examples/demo/cluster_grpc/main.go:115]()

## Group Lifecycle Operations

### Group Creation

Groups must be explicitly created before members can be added. Group creation typically occurs during application initialization or when dynamic group creation is required.

```mermaid
graph TD
    subgraph "Group Creation Flow"
        START["Application Start"]
        CREATE["app.GroupCreate(ctx, groupName)"]
        STORAGE["Group Entry in MemoryGroupService"]
        READY["Group Ready for Members"]
        ERROR["Error Handling"]
    end
    
    START --> CREATE
    CREATE --> STORAGE
    STORAGE --> READY
    CREATE --> ERROR
    
    subgraph "Error Scenarios"
        DUP["Duplicate Group Name"]
        CTX["Context Cancellation"]
        SYS["System Error"]
    end
    
    ERROR --> DUP
    ERROR --> CTX
    ERROR --> SYS
```

Sources: [examples/demo/chat/main.go:116-119](), [examples/demo/cluster/services/room.go:76]()

### Member Management

Session UIDs are used as member identifiers within groups. The system provides operations for adding and removing members dynamically during session lifecycle.

```mermaid
graph TB
    subgraph "Member Management Operations"
        SESSION["Session with UID"]
        JOIN["GroupAddMember(ctx, groupName, uid)"]
        LEAVE["GroupRemoveMember(ctx, groupName, uid)"]
        QUERY["GroupMembers(ctx, groupName)"]
        COUNT["GroupCountMembers(ctx, groupName)"]
    end
    
    subgraph "Session Lifecycle Integration"
        BIND["Session.Bind(ctx, uid)"]
        ONCLOSE["Session.OnClose(callback)"]
        CLEANUP["Automatic Group Removal"]
    end
    
    subgraph "Group State"
        MEMBERS["Member List: [uid1, uid2, uid3]"]
        STATS["Member Count: 3"]
    end
    
    SESSION --> BIND
    BIND --> JOIN
    JOIN --> MEMBERS
    
    QUERY --> MEMBERS
    COUNT --> STATS
    
    ONCLOSE --> CLEANUP
    CLEANUP --> LEAVE
    LEAVE --> MEMBERS
```

Sources: [examples/demo/chat/main.go:87-92](), [examples/demo/cluster/services/room.go:138-143](), [examples/demo/cluster/services/room.go:161-169]()

## Broadcasting System

Group broadcasting enables efficient message distribution to all members of a group simultaneously. The broadcasting system integrates with the message routing infrastructure to deliver messages to appropriate frontend servers.

```mermaid
graph TB
    subgraph "Broadcasting Architecture"
        HANDLER["Message Handler"]
        BROADCAST["app.GroupBroadcast(ctx, frontend, group, route, message)"]
        ROUTER["Message Router"]
        MEMBERS["Group Member List"]
    end
    
    subgraph "Message Distribution"
        FRONTEND["Frontend Server Type"]
        ROUTE["Message Route"]
        PAYLOAD["Message Payload"]
        TARGETS["Target Sessions"]
    end
    
    subgraph "Delivery Mechanisms"
        PUSH["Session.Push()"]
        NOTIFY["Client Notification"]
        FRONTEND_DIST["Frontend Distribution"]
    end
    
    HANDLER --> BROADCAST
    BROADCAST --> ROUTER
    ROUTER --> MEMBERS
    
    BROADCAST --> FRONTEND
    BROADCAST --> ROUTE
    BROADCAST --> PAYLOAD
    
    MEMBERS --> TARGETS
    TARGETS --> PUSH
    PUSH --> NOTIFY
    
    FRONTEND --> FRONTEND_DIST
    FRONTEND_DIST --> NOTIFY
```

### Broadcasting Parameters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `ctx` | `context.Context` | Request context | `ctx` |
| `frontendType` | `string` | Target frontend server type | `"connector"`, `"chat"` |
| `groupName` | `string` | Target group identifier | `"room"`, `"lobby"` |
| `route` | `string` | Message route for client | `"onMessage"`, `"onNewUser"` |
| `message` | `interface{}` | Payload to broadcast | `&UserMessage{...}` |

Sources: [examples/demo/chat/main.go:85](), [examples/demo/chat/main.go:99](), [examples/demo/cluster/services/room.go:151](), [examples/demo/cluster/services/room.go:175]()

## Integration Patterns

### Chat Room Pattern

The chat room pattern demonstrates typical group management usage for real-time communication applications.

```mermaid
graph TD
    subgraph "Chat Room Lifecycle"
        CONNECT["Client Connection"]
        BIND["Session Binding"]
        JOIN_GROUP["Join Room Group"]
        GET_MEMBERS["Retrieve Current Members"]
        NOTIFY_JOIN["Broadcast New User"]
        CHAT["Message Exchange"]
        DISCONNECT["Client Disconnect"]
        LEAVE_GROUP["Leave Room Group"]
    end
    
    subgraph "Group Operations"
        CREATE_ROOM["app.GroupCreate('room')"]
        ADD_MEMBER["app.GroupAddMember(ctx, 'room', uid)"]
        LIST_MEMBERS["app.GroupMembers(ctx, 'room')"]
        BROADCAST_MSG["app.GroupBroadcast(ctx, 'chat', 'room', 'onMessage', msg)"]
        REMOVE_MEMBER["app.GroupRemoveMember(ctx, 'room', uid)"]
    end
    
    subgraph "Session Events"
        ON_CLOSE["session.OnClose(callback)"]
        PUSH_MEMBERS["session.Push('onMembers', members)"]
    end
    
    CONNECT --> BIND
    BIND --> JOIN_GROUP
    JOIN_GROUP --> ADD_MEMBER
    ADD_MEMBER --> GET_MEMBERS
    GET_MEMBERS --> LIST_MEMBERS
    LIST_MEMBERS --> PUSH_MEMBERS
    GET_MEMBERS --> NOTIFY_JOIN
    NOTIFY_JOIN --> BROADCAST_MSG
    
    CHAT --> BROADCAST_MSG
    
    DISCONNECT --> ON_CLOSE
    ON_CLOSE --> LEAVE_GROUP
    LEAVE_GROUP --> REMOVE_MEMBER
```

Sources: [examples/demo/chat/main.go:70-94](), [examples/demo/chat/main.go:98-103]()

### Cluster Room Pattern

In cluster deployments, group operations are coordinated across multiple server instances, with frontend servers handling client connections and backend servers managing room logic.

```mermaid
graph TB
    subgraph "Frontend Server (Connector)"
        CLIENT["Client Connection"]
        CONNECTOR["Connector Service"]
        ROUTE["Route to Backend"]
    end
    
    subgraph "Backend Server (Room)"
        ROOM["Room Service"]
        GROUP_OPS["Group Operations"]
        BROADCAST_LOGIC["Broadcast Logic"]
    end
    
    subgraph "Group Management"
        CREATE["GroupCreate"]
        JOIN["GroupAddMember"]
        MEMBERS["GroupMembers"]
        BROADCAST["GroupBroadcast"]
        LEAVE["GroupRemoveMember"]
    end
    
    subgraph "Message Flow"
        PUSH["Session.Push"]
        NOTIFY["Client Notification"]
        FRONTEND_DIST["Frontend Distribution"]
    end
    
    CLIENT --> CONNECTOR
    CONNECTOR --> ROUTE
    ROUTE --> ROOM
    ROOM --> GROUP_OPS
    
    GROUP_OPS --> CREATE
    GROUP_OPS --> JOIN
    GROUP_OPS --> MEMBERS
    GROUP_OPS --> BROADCAST
    GROUP_OPS --> LEAVE
    
    BROADCAST --> BROADCAST_LOGIC
    BROADCAST_LOGIC --> FRONTEND_DIST
    FRONTEND_DIST --> PUSH
    PUSH --> NOTIFY
    NOTIFY --> CLIENT
```

Sources: [examples/demo/cluster/services/room.go:134-157](), [examples/demo/cluster/services/room.go:172-179]()

## Error Handling and Monitoring

Group operations include comprehensive error handling and provide monitoring capabilities for tracking group membership and activity.

### Error Scenarios

| Operation | Common Errors | Handling Strategy |
|-----------|---------------|-------------------|
| `GroupCreate` | Duplicate group, system error | Check existence, retry logic |
| `GroupAddMember` | Group not found, invalid UID | Validate group, verify session |
| `GroupRemoveMember` | Group not found, member not found | Silent failure acceptable |
| `GroupBroadcast` | Group not found, routing error | Log error, continue execution |

### Monitoring Integration

Group statistics are commonly integrated with application monitoring through periodic reporting:

```mermaid
graph LR
    subgraph "Monitoring Timer"
        TIMER["pitaya.NewTimer(interval, callback)"]
        CALLBACK["Statistics Collection"]
    end
    
    subgraph "Group Statistics"
        COUNT["GroupCountMembers"]
        MEMBERS["GroupMembers"]
        METRICS["Usage Metrics"]
    end
    
    subgraph "Reporting"
        LOG["Logger Output"]
        METRICS_SYS["Metrics System"]
        DASHBOARD["Monitoring Dashboard"]
    end
    
    TIMER --> CALLBACK
    CALLBACK --> COUNT
    CALLBACK --> MEMBERS
    COUNT --> METRICS
    MEMBERS --> METRICS
    
    METRICS --> LOG
    METRICS --> METRICS_SYS
    METRICS_SYS --> DASHBOARD
```

Sources: [examples/demo/chat/main.go:63-66](), [examples/demo/cluster/services/room.go:81-86]()

---

# Page: Client Integration

# Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- e2e/e2e_test.go
- examples/testing/main.go
- pkg/conn/message/message_encoder.go
- xk6-pitaya/Dockerfile
- xk6-pitaya/README.md
- xk6-pitaya/go.mod
- xk6-pitaya/go.sum

</details>



This document covers how client applications integrate with Pitaya servers, including connection establishment, message protocols, session management, and available client libraries. For information about server-side component implementation, see [Component System](#3). For details on cluster communication between services, see [Cluster Mode](#4).

## Connection Establishment

Clients connect to Pitaya frontend servers using TCP or WebSocket connections. The connection process involves establishing a network connection to a frontend server and optionally performing a handshake with authentication data.

```mermaid
sequenceDiagram
    participant "Client" as client
    participant "Frontend Server" as frontend
    participant "Backend Service" as backend

    client->>frontend: "TCP/WebSocket Connect"
    frontend-->>client: "Connection Established"
    client->>frontend: "Optional Handshake Data"
    frontend-->>client: "Handshake Response"
    client->>frontend: "Request/Notify Messages"
    frontend->>backend: "Forward to Handler"
    backend-->>frontend: "Response"
    frontend-->>client: "Response/Push Messages"
```

**Client Connection Flow**

The test suite demonstrates connection establishment using the built-in client:

```go
c := client.New(logrus.InfoLevel)
err := c.ConnectTo(fmt.Sprintf("localhost:%d", port))
```

Sources: [e2e/e2e_test.go:74-77]()

## Message Types and Communication Patterns

Pitaya supports four message types for client-server communication, each serving different purposes in the request-response and push notification patterns.

```mermaid
graph LR
    Client["`**Client**`"]
    
    subgraph "Message Types"
        Request["`**Request**
        route + data
        expects response`"]
        Notify["`**Notify**
        route + data
        fire-and-forget`"]
        Response["`**Response**
        message id + data
        handler result`"]
        Push["`**Push**
        route + data
        server-initiated`"]
    end
    
    subgraph "Frontend Server"
        Handler["`**Handler**
        connector.testsvc.testrequest`"]
    end
    
    Client -->|"SendRequest()"| Request
    Client -->|"SendNotify()"| Notify
    Response -->|"IncomingMsgChan"| Client
    Push -->|"IncomingMsgChan"| Client
    
    Request --> Handler
    Notify --> Handler
    Handler --> Response
    Handler --> Push
```

**Message Types and Usage Patterns**

### Request Messages

Request messages expect a response from the server. Each request has a unique message ID for correlation:

```go
_, err = c.SendRequest("connector.testsvc.testrequest", []byte(`{"msg":"good"}`))
msg := helpers.ShouldEventuallyReceive(t, c.IncomingMsgChan).(*message.Message)
```

### Notify Messages

Notify messages are fire-and-forget with no expected response:

```go
c.SendNotify("connector.testsvc.testsendgroupmsg", []byte("testing group"))
```

### Push Messages

Push messages are server-initiated notifications sent to clients, often used for broadcasting:

```go
msg1 = helpers.ShouldEventuallyReceive(t, c1.IncomingMsgChan).(*message.Message)
assert.Equal(t, message.Push, msg1.Type)
```

Sources: [e2e/e2e_test.go:80-89](), [e2e/e2e_test.go:128-137](), [pkg/conn/message/message_encoder.go:51-63]()

## Session Management and User Binding

Sessions represent client connections and can be bound to user IDs for identification and cross-server communication. The session lifecycle includes binding, group membership, and kick functionality.

```mermaid
stateDiagram-v2
    [*] --> Connected: "client.ConnectTo()"
    Connected --> Bound: "session.Bind(uid)"
    Bound --> GroupMember: "GroupAddMember()"
    GroupMember --> Kicked: "session.Kick()"
    Connected --> Kicked: "session.Kick()"
    Kicked --> [*]
    
    note right of Bound: "Session has user ID\nCan receive targeted pushes"
    note right of GroupMember: "Can receive group broadcasts"
```

**Session Lifecycle States**

### Session Binding

Clients can bind their session to a user ID for identification:

```go
_, err = c1.SendRequest("connector.testsvc.testbindid", []byte(uid1))
```

The server-side handler performs the binding:

```go
func (t *TestSvc) TestBindID(ctx context.Context, byteUID []byte) ([]byte, error) {
    s := t.app.GetSessionFromCtx(ctx)
    err := s.Bind(ctx, string(byteUID))
    return []byte("ack"), nil
}
```

### Session Kicking

Sessions can be kicked by the server, either by user ID or directly:

```go
func (t *TestSvc) TestRequestKickUser(ctx context.Context, userID []byte) (*test.TestResponse, error) {
    s := t.sessionPool.GetSessionByUID(string(userID))
    err := s.Kick(ctx)
    return &test.TestResponse{Code: 200, Msg: "ok"}, nil
}
```

Sources: [e2e/e2e_test.go:188-195](), [examples/testing/main.go:198-210](), [examples/testing/main.go:110-124]()

## Route-Based Message Routing

Messages are routed to handlers using dot-notation routes that specify the server type, service name, and handler method. Routes can be compressed using a dictionary for efficiency.

| Route Component | Example | Description |
|-----------------|---------|-------------|
| Server Type | `connector` | Frontend or backend server type |
| Service Name | `testsvc` | Component service name |
| Handler Method | `testrequest` | Handler function name |

### Route Examples

```go
// Frontend handler routes
"connector.testsvc.testrequest"
"connector.testsvc.testbind"

// Backend handler routes  
"game.testsvc.testrequest"
"game.testsvc.testsendrpc"

// Remote RPC routes
"game.testremotesvc.rpctestrawptrreturnsptr"
```

### Route Compression

Routes can be compressed using a dictionary mapping:

```go
// From message encoder
routesCodesMutex.RLock()
code, compressed := routes[message.Route]
routesCodesMutex.RUnlock()
if compressed {
    flag |= msgRouteCompressMask
}
```

Sources: [e2e/e2e_test.go:61-68](), [e2e/e2e_test.go:381-386](), [pkg/conn/message/message_encoder.go:72-77]()

## Available Client Libraries

### Go Client Library

The official Go client library is used for testing and provides a complete implementation:

```go
import "github.com/topfreegames/pitaya/v3/pkg/client"

c := client.New(logrus.InfoLevel)
err := c.ConnectTo("localhost:3250")
```

### k6 Load Testing Extension

The `xk6-pitaya` extension provides k6 integration for load testing:

```javascript
import pitaya from 'k6/x/pitaya';

const opts = {
  handshakeData: {
    sys: { clientVersion: "1.0.1" },
    user: { deviceType: "ios" }
  },
  requestTimeoutMs: 1000,
  serializer: "json"
}

const pitayaClient = new pitaya.Client(opts)
pitayaClient.connect("localhost:3250")
var res = await pitayaClient.request("room.room.entry")
```

Sources: [e2e/e2e_test.go:34](), [xk6-pitaya/README.md:22-78]()

## Message Format and Serialization

Pitaya uses a binary message format with support for multiple serialization formats. Messages include headers for type identification, routing, and optional compression.

```mermaid
graph TB
    subgraph "Message Structure"
        Flag["`**Flag Byte**
        bits 1-3: message type
        bit 4: route compression
        bit 5: error flag  
        bit 6: gzip compression`"]
        
        ID["`**Message ID**
        (Request/Response only)
        varint encoding`"]
        
        Route["`**Route**
        string or compressed code`"]
        
        Data["`**Message Data**
        JSON or Protobuf payload`"]
    end
    
    Flag --> ID
    ID --> Route  
    Route --> Data
```

**Binary Message Format**

### Message Header Structure

The message format varies by type according to the protocol specification:

| Type | Flag | Header Fields |
|------|------|---------------|
| Request | `000` | `<message id><route>` |
| Notify | `001` | `<route>` |
| Response | `010` | `<message id>` |
| Push | `011` | `<route>` |

### Serialization Support

Pitaya supports multiple serialization formats:

```go
// JSON serialization (default)
builder.Serializer = json.NewSerializer()

// Protocol Buffers serialization  
builder.Serializer = protobuf.NewSerializer()
```

### Data Compression

Optional gzip compression for message payloads:

```go
if me.DataCompression {
    d, err := compression.DeflateData(message.Data)
    if len(d) < len(message.Data) {
        message.Data = d
        buf[0] |= gzipMask
    }
}
```

Sources: [pkg/conn/message/message_encoder.go:51-63](), [examples/testing/main.go:312-318](), [pkg/conn/message/message_encoder.go:110-120]()

## Group Broadcasting and Push Notifications

Clients can join groups to receive broadcast messages. Groups enable efficient one-to-many communication for features like chat rooms or game lobbies.

```mermaid
sequenceDiagram
    participant "Client 1" as c1
    participant "Client 2" as c2  
    participant "Frontend Server" as fe
    participant "Group Service" as group

    c1->>fe: "testbind (join group g1)"
    fe->>group: "GroupAddMember(g1, uid1)"
    c2->>fe: "testbind (join group g1)" 
    fe->>group: "GroupAddMember(g1, uid2)"
    
    c1->>fe: "testsendgroupmsg"
    fe->>group: "GroupBroadcast(g1, message)"
    group-->>c1: "Push: route.test"
    group-->>c2: "Push: route.test"
```

**Group Broadcasting Flow**

### Group Membership

Clients join groups through session binding:

```go
func (t *TestSvc) TestBind(ctx context.Context) ([]byte, error) {
    uid := uuid.New().String()
    s := t.app.GetSessionFromCtx(ctx)
    err := s.Bind(ctx, uid)
    err = t.app.GroupAddMember(ctx, "g1", s.UID())
    return []byte("ack"), nil
}
```

### Broadcasting Messages

Server handlers can broadcast to all group members:

```go
func (t *TestSvc) TestSendGroupMsg(ctx context.Context, msg []byte) {
    t.app.GroupBroadcast(ctx, "connector", "g1", "route.test", msg)
}
```

### Push to Specific Users

Messages can be sent to specific users across the cluster:

```go
func (t *TestSvc) TestSendToUsers(ctx context.Context, msg *TestSendToUsers) {
    t.app.SendPushToUsers("route.sendtousers", []byte(msg.Msg), msg.UIDs, "connector")
}
```

Sources: [examples/testing/main.go:183-196](), [examples/testing/main.go:212-215](), [examples/testing/main.go:222-225]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/configuration.rst
- go.mod
- go.sum
- go.work.sum
- pkg/builder.go
- pkg/cluster/nats_rpc_client.go
- pkg/cluster/nats_rpc_common.go
- pkg/cluster/nats_rpc_server.go
- pkg/config/config.go
- pkg/config/viper_config.go

</details>



This document describes Pitaya's comprehensive configuration system, including how configuration is structured, loaded, and used throughout the framework. Pitaya uses a hierarchical configuration approach with support for multiple sources including configuration files, environment variables, and programmatic defaults.

For information about building and setting up development environments, see [Building and Testing](#8). For details about cluster deployment patterns, see [Cluster Mode](#4).

## Configuration Architecture Overview

Pitaya's configuration system is built around Viper and provides a structured approach to managing application settings across different deployment environments.

```mermaid
graph TB
    subgraph "Configuration Sources"
        ENVVARS["Environment Variables<br/>PITAYA_*"]
        CONFIGFILES["Configuration Files<br/>.yaml, .json, .toml"]
        DEFAULTS["Programmatic Defaults<br/>NewDefaultPitayaConfig()"]
    end
    
    subgraph "Configuration Processing"
        VIPER["Viper Instance<br/>pkg/config/viper_config.go"]
        CONFIG["Config Wrapper<br/>config.Config"]
        UNMARSHAL["UnmarshalKey()<br/>Structure Mapping"]
    end
    
    subgraph "Configuration Structures"
        PITAYACONFIG["PitayaConfig<br/>Main Configuration"]
        CLUSTERCONFIG["ClusterConfig<br/>Distributed Settings"]
        METRICSCONFIG["MetricsConfig<br/>Observability Settings"]
        WORKERCONFIG["WorkerConfig<br/>Background Jobs"]
    end
    
    subgraph "Application Components"
        BUILDER["Builder<br/>pkg/builder.go"]
        RPCSERVER["NatsRPCServer<br/>pkg/cluster/nats_rpc_server.go"]
        RPCCLIENT["NatsRPCClient<br/>pkg/cluster/nats_rpc_client.go"]
        SERVICEDISCOVERY["EtcdServiceDiscovery<br/>Service Registration"]
    end
    
    ENVVARS --> VIPER
    CONFIGFILES --> VIPER
    DEFAULTS --> VIPER
    
    VIPER --> CONFIG
    CONFIG --> UNMARSHAL
    UNMARSHAL --> PITAYACONFIG
    
    PITAYACONFIG --> CLUSTERCONFIG
    PITAYACONFIG --> METRICSCONFIG
    PITAYACONFIG --> WORKERCONFIG
    
    PITAYACONFIG --> BUILDER
    CLUSTERCONFIG --> RPCSERVER
    CLUSTERCONFIG --> RPCCLIENT
    CLUSTERCONFIG --> SERVICEDISCOVERY
    
    style PITAYACONFIG fill:#f9f9f9
    style VIPER fill:#e1f5fe
    style BUILDER fill:#f3e5f5
```

**Sources:** [pkg/config/viper_config.go:32-51](), [pkg/config/config.go:11-62](), [pkg/builder.go:55-72]()

## Configuration Flow and Processing

This diagram shows how configuration values flow from sources through processing to application components, with specific focus on the key processing functions and data transformations.

```mermaid
graph TD
    subgraph "Initialization Phase"
        NEWCONFIG["NewConfig()<br/>viper_config.go:38"]
        FILLDEFAULTS["fillDefaultValues()<br/>viper_config.go:53"]
        ENVREPLACER["SetEnvKeyReplacer()<br/>. → _"]
        AUTOENV["AutomaticEnv()<br/>Environment Detection"]
    end
    
    subgraph "Configuration Loading"
        GETKEY["Get(key)<br/>Viper Value Retrieval"]
        UNMARSHALKEY["UnmarshalKey()<br/>viper_config.go:161"]
        DECODE["decode()<br/>mapstructure Processing"]
        STRUCTMAPPING["Struct Field Mapping<br/>mapstructure tags"]
    end
    
    subgraph "Application Configuration"
        NEWPITAYACONFIG["NewPitayaConfig()<br/>config.go:169"]
        BUILDERCONFIG["Builder.Config<br/>PitayaConfig Instance"]
        COMPONENTCONFIGS["Component Configurations<br/>NatsRPCServerConfig, etc."]
    end
    
    subgraph "Runtime Usage"
        NATSSERVER["NatsRPCServer.configure()<br/>nats_rpc_server.go:99"]
        NATSCLIENT["NatsRPCClient.configure()<br/>nats_rpc_client.go:85"]
        SERVICEDISCOVERY["EtcdServiceDiscovery.Init()<br/>Configuration Application"]
    end
    
    NEWCONFIG --> FILLDEFAULTS
    NEWCONFIG --> ENVREPLACER
    NEWCONFIG --> AUTOENV
    
    FILLDEFAULTS --> GETKEY
    GETKEY --> UNMARSHALKEY
    UNMARSHALKEY --> DECODE
    DECODE --> STRUCTMAPPING
    
    STRUCTMAPPING --> NEWPITAYACONFIG
    NEWPITAYACONFIG --> BUILDERCONFIG
    BUILDERCONFIG --> COMPONENTCONFIGS
    
    COMPONENTCONFIGS --> NATSSERVER
    COMPONENTCONFIGS --> NATSCLIENT
    COMPONENTCONFIGS --> SERVICEDISCOVERY
    
    style UNMARSHALKEY fill:#fff3e0
    style NEWPITAYACONFIG fill:#e8f5e8
    style COMPONENTCONFIGS fill:#f3e5f5
```

**Sources:** [pkg/config/viper_config.go:160-191](), [pkg/config/config.go:169-175](), [pkg/cluster/nats_rpc_server.go:99-130]()

## Configuration Categories

Pitaya's configuration is organized into several major categories, each handling different aspects of the framework's functionality.

### Core Application Settings

| Configuration Path | Default Value | Type | Description |
|-------------------|---------------|------|-------------|
| `pitaya.serializertype` | 1 | uint16 | Message serialization format |
| `pitaya.heartbeat.interval` | 30s | time.Duration | Client connection keepalive interval |
| `pitaya.handler.messages.compression` | true | bool | Enable message compression |
| `pitaya.session.unique` | true | bool | Enforce unique client sessions |

**Sources:** [pkg/config/config.go:65-82](), [docs/configuration.rst:246-282]()

### Cluster and RPC Configuration

The cluster configuration manages distributed communication between Pitaya servers using NATS and gRPC protocols.

```mermaid
graph LR
    subgraph "RPC Configuration Structure"
        CLUSTERCONFIG["ClusterConfig"]
        RPCCONFIG["RPC"]
        CLIENTCONFIG["Client"]
        SERVERCONFIG["Server"]
        
        NATSCLNTCONFIG["NatsRPCClientConfig<br/>Connection: nats://localhost:4222<br/>RequestTimeout: 5s<br/>MaxReconnectionRetries: 15"]
        NATSSRVCONFIG["NatsRPCServerConfig<br/>Services: 30<br/>Buffer.Messages: 75<br/>Buffer.Push: 100"]
        
        GRPCCLNTCONFIG["GRPCClientConfig<br/>DialTimeout: 5s<br/>LazyConnection: false<br/>RequestTimeout: 5s"]
        GRPCSRVCONFIG["GRPCServerConfig<br/>Port: 3434"]
    end
    
    CLUSTERCONFIG --> RPCCONFIG
    RPCCONFIG --> CLIENTCONFIG
    RPCCONFIG --> SERVERCONFIG
    
    CLIENTCONFIG --> NATSCLNTCONFIG
    CLIENTCONFIG --> GRPCCLNTCONFIG
    SERVERCONFIG --> NATSSRVCONFIG
    SERVERCONFIG --> GRPCSRVCONFIG
    
    style NATSCLNTCONFIG fill:#e3f2fd
    style NATSSRVCONFIG fill:#e8f5e8
```

**Sources:** [pkg/config/config.go:177-274](), [docs/configuration.rst:83-245]()

### Service Discovery Configuration

Service discovery uses etcd for cluster coordination and server registration.

| Configuration Path | Default Value | Type | Description |
|-------------------|---------------|------|-------------|
| `pitaya.cluster.sd.etcd.endpoints` | localhost:2379 | []string | Etcd server endpoints |
| `pitaya.cluster.sd.etcd.prefix` | pitaya/ | string | Key prefix for server registration |
| `pitaya.cluster.sd.etcd.heartbeat.ttl` | 60s | time.Duration | Server registration TTL |
| `pitaya.cluster.sd.etcd.syncservers.interval` | 120s | time.Duration | Server list sync interval |

**Sources:** [pkg/config/config.go:288-324](), [docs/configuration.rst:7-82]()

### Metrics and Observability

Pitaya supports multiple metrics backends including Prometheus and StatsD.

| Configuration Path | Default Value | Type | Description |
|-------------------|---------------|------|-------------|
| `pitaya.metrics.prometheus.enabled` | false | bool | Enable Prometheus metrics |
| `pitaya.metrics.prometheus.port` | 9090 | int | Prometheus metrics port |
| `pitaya.metrics.statsd.enabled` | false | bool | Enable StatsD metrics |
| `pitaya.metrics.statsd.host` | localhost:9125 | string | StatsD server address |

**Sources:** [pkg/config/config.go:337-393](), [docs/configuration.rst:283-395]()

## Environment Variable Mapping

Pitaya automatically maps environment variables to configuration keys using a dot-to-underscore conversion.

```mermaid
graph LR
    subgraph "Environment Variable Examples"
        ENV1["PITAYA_CLUSTER_RPC_CLIENT_NATS_CONNECT"]
        ENV2["PITAYA_METRICS_PROMETHEUS_ENABLED"]
        ENV3["PITAYA_CLUSTER_SD_ETCD_ENDPOINTS"]
        ENV4["PITAYA_HEARTBEAT_INTERVAL"]
    end
    
    subgraph "Configuration Keys"
        KEY1["pitaya.cluster.rpc.client.nats.connect"]
        KEY2["pitaya.metrics.prometheus.enabled"]
        KEY3["pitaya.cluster.sd.etcd.endpoints"]
        KEY4["pitaya.heartbeat.interval"]
    end
    
    subgraph "Processing"
        REPLACER["EnvKeyReplacer<br/>. → _<br/>viper_config.go:46"]
        AUTOENV["AutomaticEnv()<br/>viper_config.go:47"]
    end
    
    ENV1 --> REPLACER
    ENV2 --> REPLACER
    ENV3 --> REPLACER
    ENV4 --> REPLACER
    
    REPLACER --> AUTOENV
    
    AUTOENV --> KEY1
    AUTOENV --> KEY2
    AUTOENV --> KEY3
    AUTOENV --> KEY4
    
    style REPLACER fill:#fff8e1
    style AUTOENV fill:#f3e5f5
```

**Sources:** [pkg/config/viper_config.go:46-47](), [pkg/config/viper_config.go:146-158]()

## Configuration in Application Lifecycle

Configuration flows through the application lifecycle from initialization to runtime component configuration.

### Builder Integration

The `Builder` struct receives configuration and applies it to create properly configured components:

```mermaid
graph TD
    subgraph "Builder Configuration Flow"
        PITAYACONFIG["PitayaConfig<br/>builder.Config"]
        SERVERCONFIG["Server Configuration<br/>cluster.NewServer()"]
        RPCCOMPONENTS["RPC Components"]
        SERVICEDISCOVERY["Service Discovery"]
        METRICS["Metrics Reporters"]
        WORKER["Worker Instance"]
    end
    
    subgraph "Component Creation"
        NATSRPCSERVER["cluster.NewNatsRPCServer()<br/>config.Cluster.RPC.Server.Nats"]
        NATSRPCCLIENT["cluster.NewNatsRPCClient()<br/>config.Cluster.RPC.Client.Nats"]
        ETCDSD["cluster.NewEtcdServiceDiscovery()<br/>config.Cluster.SD.Etcd"]
        PROMETHEUS["CreatePrometheusReporter()<br/>config.Metrics"]
        WORKERNEW["worker.NewWorker()<br/>config.Worker"]
    end
    
    PITAYACONFIG --> SERVERCONFIG
    PITAYACONFIG --> RPCCOMPONENTS
    PITAYACONFIG --> SERVICEDISCOVERY
    PITAYACONFIG --> METRICS
    PITAYACONFIG --> WORKER
    
    RPCCOMPONENTS --> NATSRPCSERVER
    RPCCOMPONENTS --> NATSRPCCLIENT
    SERVICEDISCOVERY --> ETCDSD
    METRICS --> PROMETHEUS
    WORKER --> WORKERNEW
    
    style PITAYACONFIG fill:#e1f5fe
    style NATSRPCSERVER fill:#e8f5e8
    style NATSRPCCLIENT fill:#e8f5e8
```

**Sources:** [pkg/builder.go:115-137](), [pkg/builder.go:149-170]()

### Runtime Configuration Application

Components apply their specific configuration during initialization:

| Component | Configuration Method | Key Settings Applied |
|-----------|---------------------|---------------------|
| `NatsRPCServer` | `configure()` | Connection string, buffer sizes, timeout values |
| `NatsRPCClient` | `configure()` | Connection string, request timeout, retry settings |
| `EtcdServiceDiscovery` | Constructor | Endpoints, prefix, heartbeat settings |
| `Worker` | `NewWorker()` | Concurrency, Redis settings, retry configuration |

**Sources:** [pkg/cluster/nats_rpc_server.go:99-130](), [pkg/cluster/nats_rpc_client.go:85-102]()

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/tests.yaml
- .readthedocs.yaml
- Makefile
- README.md
- examples/demo/chat/README.md
- go.work
- pkg/agent/agent.go
- pkg/agent/agent_test.go
- pkg/cluster/nats_rpc_server_test.go
- pkg/metrics/constants.go
- pkg/metrics/prometheus_reporter.go
- pkg/service/handler.go
- pkg/service/handler_test.go

</details>



This document covers the comprehensive build system, testing infrastructure, and development workflow for the Pitaya distributed game server framework. It explains how to build the framework components, run various types of tests, and set up development environments. For information about load testing specifically, see [Load Testing with xk6-pitaya](#8.1). For monitoring and observability setup, see [Monitoring and Tracing](#8.2).

## Build System Overview

The Pitaya build system is centralized around a comprehensive Makefile that provides targets for building, testing, and running the framework components. The system supports cross-platform builds for Windows, macOS, and Linux.

```mermaid
graph TB
    subgraph "Build Targets"
        BUILD["build"]
        BUILD_K6["build-k6-extension"]
        SETUP["setup"]
        SETUP_CI["setup-ci"]
    end
    
    subgraph "Output Artifacts"
        CLI["build/pitaya-cli"]
        K6_EXT["build/k6"]
        MOCKS["pkg/*/mocks/*.go"]
    end
    
    subgraph "Source Dependencies"
        GO_MOD["go.mod"]
        XK6_DIR["xk6-pitaya/"]
        PKG_DIR["pkg/"]
        PROTO_FILES["pitaya-protos/*.proto"]
    end
    
    BUILD --> CLI
    BUILD_K6 --> K6_EXT
    SETUP --> GO_MOD
    SETUP_CI --> MOCKS
    
    BUILD --> GO_MOD
    BUILD_K6 --> XK6_DIR
    BUILD_K6 --> PKG_DIR
    
    style BUILD fill:#f9f
    style BUILD_K6 fill:#f9f
```

**Build System Architecture**

Sources: [Makefile:1-26](), [go.work:1-8]()

### Core Build Targets

| Target | Purpose | Output |
|--------|---------|---------|
| `build` | Compiles main Pitaya CLI tool | `build/pitaya-cli(.exe)` |
| `build-k6-extension` | Builds custom k6 binary with Pitaya extension | `build/k6(.exe)` |
| `setup` | Downloads Go dependencies | Updated `go.mod` |
| `setup-ci` | Installs CI-specific tools | `goveralls`, `gocovmerge` |

The build system automatically detects the operating system and adjusts binary names and commands accordingly using conditional logic in [Makefile:1-11]().

Sources: [Makefile:18-34]()

### Protocol Buffer Compilation

The framework includes automated Protocol Buffer compilation for both demo applications and core RPC definitions:

```bash
# Demo protobuf compilation
make protos-compile-demo

# Core protobuf compilation  
make protos-compile
```

Sources: [Makefile:85-91]()

## Testing Infrastructure

Pitaya implements a multi-layered testing strategy with unit tests, integration tests, end-to-end tests, and benchmark tests.

```mermaid
graph TD
    subgraph "Test Types"
        UNIT["Unit Tests"]
        E2E_NATS["E2E NATS Tests"]
        E2E_GRPC["E2E gRPC Tests"]
        BENCH["Benchmark Tests"]
        LOAD["Load Tests"]
    end
    
    subgraph "Test Commands"
        UNIT_CMD["unit-test-coverage"]
        E2E_NATS_CMD["e2e-test-nats"]
        E2E_GRPC_CMD["e2e-test-grpc"]
        BENCH_NATS_CMD["benchmark-test-nats"]
        BENCH_GRPC_CMD["benchmark-test-grpc"]
    end
    
    subgraph "Infrastructure"
        DOCKER["Docker Compose"]
        ETCD["etcd"]
        NATS["NATS"]
        TEST_SERVER["examples/testing/server"]
    end
    
    UNIT --> UNIT_CMD
    E2E_NATS --> E2E_NATS_CMD
    E2E_GRPC --> E2E_GRPC_CMD
    BENCH --> BENCH_NATS_CMD
    BENCH --> BENCH_GRPC_CMD
    
    E2E_NATS_CMD --> DOCKER
    E2E_GRPC_CMD --> DOCKER
    BENCH_NATS_CMD --> TEST_SERVER
    BENCH_GRPC_CMD --> TEST_SERVER
    
    DOCKER --> ETCD
    DOCKER --> NATS
    
    style UNIT fill:#e1f5fe
    style E2E_NATS fill:#f3e5f5
    style E2E_GRPC fill:#f3e5f5
    style BENCH fill:#fff3e0
```

**Testing Architecture Overview**

Sources: [Makefile:112-178](), [.github/workflows/tests.yaml:13-72]()

### Unit Testing

Unit tests cover individual components and use extensive mocking to isolate functionality. The system excludes certain packages from coverage analysis:

```bash
# Excluded packages: examples, constants, mocks, helpers, interfaces, protos, e2e, benchmark
TESTABLE_PACKAGES = `go list ./... | $(GREP_CMD) examples | $(GREP_CMD) constants...`
```

Key test files include:
- Agent tests: [pkg/agent/agent_test.go:1-1000+]()
- Handler service tests: [pkg/service/handler_test.go:1-453]()
- Cluster tests: [pkg/cluster/nats_rpc_server_test.go:1-511]()

Sources: [Makefile:13](), [Makefile:152-155]()

### End-to-End Testing

E2E tests validate complete system functionality using real infrastructure components:

```mermaid
graph LR
    subgraph "E2E Test Setup"
        DEPS["ensure-testing-deps"]
        BIN["ensure-testing-bin"]
        SERVER["examples/testing/server"]
    end
    
    subgraph "Test Execution"
        NATS_TEST["e2e/e2e_test.go -update"]
        GRPC_TEST["e2e/e2e_test.go -update -grpc"]
    end
    
    subgraph "Infrastructure"
        DOCKER["docker compose up -d"]
        ETCD_SVC["etcd service"]
        NATS_SVC["nats service"]
    end
    
    DEPS --> DOCKER
    DOCKER --> ETCD_SVC
    DOCKER --> NATS_SVC
    
    BIN --> SERVER
    
    DEPS --> NATS_TEST
    BIN --> NATS_TEST
    DEPS --> GRPC_TEST
    BIN --> GRPC_TEST
    
    style NATS_TEST fill:#e8f5e8
    style GRPC_TEST fill:#e8f5e8
```

**E2E Test Workflow**

Sources: [Makefile:97-121]()

### Benchmark Testing

Performance benchmarks test both NATS and gRPC communication patterns by spinning up test servers and measuring throughput:

| Test Type | Frontend Port | Backend Port | Protocol |
|-----------|---------------|--------------|----------|
| NATS | 9099 | 9098 | NATS |
| gRPC | 3436 | 3435 | gRPC |

Sources: [Makefile:122-151]()

## Development Workflow

```mermaid
graph TB
    subgraph "Developer Actions"
        DEV_START["Developer starts work"]
        MAKE_SETUP["make setup"]
        DEPS_UP["make ensure-testing-deps"]
        RUN_TESTS["make test"]
    end
    
    subgraph "Infrastructure Setup"
        DOCKER_UP["docker compose up -d"]
        ETCD_START["etcd container"]
        NATS_START["nats container"] 
        REDIS_START["redis container"]
    end
    
    subgraph "Test Execution Flow"
        KILL_DEPS["kill-testing-deps"]
        UNIT_TESTS["unit-test-coverage"]
        CLEANUP["rm-test-temp-files"]
        E2E_SETUP["ensure-testing-deps"]
        E2E_TESTS["e2e-test"]
    end
    
    DEV_START --> MAKE_SETUP
    MAKE_SETUP --> DEPS_UP
    DEPS_UP --> DOCKER_UP
    DOCKER_UP --> ETCD_START
    DOCKER_UP --> NATS_START
    DOCKER_UP --> REDIS_START
    
    DEPS_UP --> RUN_TESTS
    RUN_TESTS --> KILL_DEPS
    KILL_DEPS --> UNIT_TESTS
    UNIT_TESTS --> CLEANUP
    CLEANUP --> E2E_SETUP
    E2E_SETUP --> E2E_TESTS
    
    style MAKE_SETUP fill:#fff2cc
    style RUN_TESTS fill:#e1f5fe
```

**Development Workflow Process**

### Quick Start Commands

```bash
# Initial setup
make setup

# Run complete test suite
make test

# Run specific test types
make unit-test-coverage
make e2e-test-nats
make e2e-test-grpc
make benchmark-test-nats
```

### Example Applications

The framework provides multiple example applications for different use cases:

| Example | Command | Purpose |
|---------|---------|---------|
| Chat | `make run-chat-example` | Basic real-time chat |
| Cluster | `make run-cluster-example-frontend` | Distributed frontend |
| Worker | `make run-cluster-worker-example-room` | Background job processing |
| Rate Limiting | `make run-rate-limiting-example` | Request throttling demo |

Sources: [Makefile:43-84]()

## CI/CD Pipeline

The continuous integration pipeline runs on GitHub Actions with parallel job execution:

```mermaid
graph TB
    subgraph "GitHub Actions Workflow"
        TRIGGER["Push/PR to main/v2"]
        DEPS_JOB["Dependencies Job"]
        UNIT_JOB["Unit Test Job"]
        E2E_NATS_JOB["E2E NATS Job"]
        E2E_GRPC_JOB["E2E gRPC Job"]
    end
    
    subgraph "Job Dependencies"
        GO_SETUP["Set up Go 1.23"]
        GO_DOWNLOAD["go mod download"]
        SETUP_CI["make setup-ci"]
    end
    
    subgraph "Test Execution"
        COVERAGE["make test-coverage"]
        COVERALLS["goveralls"]
        E2E_NATS_RUN["make e2e-test-nats"]
        E2E_GRPC_RUN["make e2e-test-grpc"]
    end
    
    TRIGGER --> DEPS_JOB
    DEPS_JOB --> UNIT_JOB
    DEPS_JOB --> E2E_NATS_JOB  
    DEPS_JOB --> E2E_GRPC_JOB
    
    DEPS_JOB --> GO_SETUP
    DEPS_JOB --> GO_DOWNLOAD
    
    UNIT_JOB --> SETUP_CI
    UNIT_JOB --> COVERAGE
    COVERAGE --> COVERALLS
    
    E2E_NATS_JOB --> E2E_NATS_RUN
    E2E_GRPC_JOB --> E2E_GRPC_RUN
    
    style UNIT_JOB fill:#e8f5e8
    style E2E_NATS_JOB fill:#fff3e0
    style E2E_GRPC_JOB fill:#fff3e0
```

**CI/CD Pipeline Architecture**

### Pipeline Configuration

The pipeline uses Go 1.23 and includes coverage reporting to Coveralls. All jobs run on `ubuntu-latest` with dependency caching for performance.

Sources: [.github/workflows/tests.yaml:1-72]()

## Mock Generation

The framework provides automated mock generation for testing interfaces:

```bash
# Generate all mocks
make mocks

# Generate specific mocks
make agent-mock
make session-mock
make metrics-mock
```

Mock targets generate test doubles for core interfaces:
- `Agent` and `AgentFactory` interfaces
- `Session` and `SessionPool` interfaces  
- `NetworkEntity` interface
- `Reporter` and metrics interfaces

Sources: [Makefile:179-204]()

## Coverage Analysis

The system provides detailed coverage analysis with multiple output formats:

```bash
# Generate coverage report
make test-coverage

# View HTML coverage report
make test-coverage-html

# Show uncovered functions
make test-coverage-func
```

Coverage analysis excludes test files, examples, and generated code to focus on production code coverage.

Sources: [Makefile:162-178]()

---

# Page: Load Testing with xk6-pitaya

# Load Testing with xk6-pitaya

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- e2e/e2e_test.go
- examples/testing/main.go
- pkg/conn/message/message_encoder.go
- xk6-pitaya/Dockerfile
- xk6-pitaya/README.md
- xk6-pitaya/go.mod
- xk6-pitaya/go.sum

</details>



## Purpose and Scope

This document covers how to use the xk6-pitaya extension for load testing Pitaya applications. xk6-pitaya is a custom extension for the k6 load testing tool that provides a Pitaya client implementation, allowing you to simulate high traffic to your Pitaya servers and measure their performance under load.

## Overview

xk6-pitaya extends the k6 load testing framework with Pitaya client capabilities, enabling realistic simulation of client connections and operations against your Pitaya servers. Using this extension, you can write JavaScript-based test scenarios to measure performance, identify bottlenecks, and ensure your game server can handle expected traffic levels.

```mermaid
flowchart TB
    subgraph "Load Testing Infrastructure"
        k6["k6 Load Testing Tool"]
        xk6pitaya["xk6-pitaya Extension"]
        metrics["Metrics Collection"]
    end

    subgraph "Pitaya Server Environment"
        frontend["Pitaya Frontend Servers"]
        backend["Pitaya Backend Servers"]
        nats["NATS/gRPC"]
        etcd["ETCD"]
    end

    xk6pitaya --> |"extends"| k6
    k6 --> |"generates load"| frontend
    frontend <--> |"RPC"| backend
    backend <--> |"uses"| nats
    frontend <--> |"uses"| nats
    backend <--> |"service discovery"| etcd
    frontend <--> |"service discovery"| etcd
    k6 --> |"collects"| metrics
```

Sources: [xk6-pitaya/README.md:1-125]()

## Installation and Setup

### Building the k6 Binary with xk6-pitaya

To use xk6-pitaya, you first need to build a custom k6 binary that includes the extension:

```
xk6 build --with github.com/topfreegames/xk6-pitaya=. --with github.com/topfreegames/pitaya/v3/pkg=../pkg
```

Alternatively, you can build a Docker image:

```
docker build --build-arg pitaya_revision=ac6eb29bdb -t xk6-pitaya
```

Replace `pitaya_revision` with the specific revision of Pitaya you want to use.

Sources: [xk6-pitaya/README.md:7-18](), [xk6-pitaya/Dockerfile:1-17]()

## Creating Load Test Scripts

xk6-pitaya scripts are written in JavaScript and use the k6 API along with the pitaya extension. Here's the basic structure of a load test script:

```mermaid
flowchart TB
    subgraph "k6 Test Script Structure"
        imports["Import modules:\n- k6/x/pitaya\n- k6 functions"]
        options["Test options:\n- VUs\n- duration\n- stages"]
        clientConfig["Client configuration:\n- handshakeData\n- timeouts\n- serializer"]
        defaultFunction["default() function:\n- Main test logic"]
        setup["setup() function:\n- Test preparation"]
        teardown["teardown() function:\n- Test cleanup"]
    end

    subgraph "Client Operations"
        connect["connect()"]
        request["request()"]
        notify["notify()"]
        consumePush["consumePush()"]
        disconnect["disconnect()"]
    end

    imports --> options
    options --> clientConfig
    clientConfig --> defaultFunction
    defaultFunction --> connect
    connect --> request
    connect --> notify
    connect --> consumePush
    connect --> disconnect
    defaultFunction --> setup
    defaultFunction --> teardown
```

Sources: [xk6-pitaya/README.md:20-81](), [xk6-pitaya/examples/scenario1.js:1-62]()

### Basic Example

Here's a simplified example of a load test script:

```javascript
import pitaya from 'k6/x/pitaya';
import { check } from 'k6';

export const options = {
  vus: 10,         // Virtual Users
  duration: '10s', // Test duration
};

// Client configuration
const opts = {
  handshakeData: {
    sys: {
      clientVersion: "1.0.1",
      platform: "android"
    },
    user: {
      deviceType: "ios",
      region: "US"
    }
  },
  requestTimeoutMs: 1000,
  logLevel: "info",
  serializer: "json"
};

// Create Pitaya client
const pitayaClient = new pitaya.Client(opts);

// Main test function
export default async () => {
  // Connect to server if not connected
  if (!pitayaClient.isConnected()) {
    pitayaClient.connect("localhost:3250");
  }
  
  // Verify connection
  check(pitayaClient.isConnected(), { 
    'pitaya client is connected': (r) => r === true 
  });
  
  // Send request and check response
  var res = await pitayaClient.request("room.room.entry");
  check(res.result, { 
    'result is ok': (r) => r === "ok" 
  });
  
  // Clean up
  pitayaClient.disconnect();
};
```

Sources: [xk6-pitaya/README.md:22-81](), [xk6-pitaya/examples/scenario1.js:1-59]()

## Client API Reference

The xk6-pitaya client provides several methods for interacting with a Pitaya server:

| Method | Description | Parameters | Return |
|--------|-------------|------------|--------|
| `connect(addr)` | Connects to the server | `addr`: Server address (e.g., "localhost:3250") | Error if connection fails |
| `isConnected()` | Checks if client is connected | None | Boolean |
| `request(route, data)` | Sends a request to the server | `route`: Target route (e.g., "room.room.join"), `data`: Optional request data | Promise with response |
| `requestB64(route, b64msg)` | Sends a request with base64 encoded data | `route`, `b64msg`: Base64 encoded data | Promise with response |
| `notify(route, data)` | Sends a notification | `route`, `data`: Optional message data | Error if notify fails |
| `consumePush(route, timeoutMs)` | Waits for a push on specified route | `route`: Push route, `timeoutMs`: Timeout in milliseconds | Promise with push data |
| `disconnect()` | Disconnects from the server | None | None |

Sources: [xk6-pitaya/client.go:40-244]()

### Client Configuration Options

When creating a new `pitaya.Client`, you can specify various options:

```javascript
const opts = {
  handshakeData: {
    sys: { /* system parameters */ },
    user: { /* user parameters */ }
  },
  requestTimeoutMs: 1000,  // Default request timeout
  logLevel: "info",        // Log level (debug, info, warn, error)
  serializer: "json",      // Message serializer (only json supported)
  useTLS: false            // Whether to use TLS for connection
};
```

Sources: [xk6-pitaya/README.md:31-51](), [xk6-pitaya/examples/scenario1.js:9-28]()

## Load Testing Workflow

The typical workflow for load testing with xk6-pitaya involves:

```mermaid
sequenceDiagram
    participant Developer
    participant k6 as "k6 with xk6-pitaya"
    participant PitayaFrontend as "Pitaya Frontend Server"
    participant PitayaBackend as "Pitaya Backend Server"
    
    Developer->>Developer: Write test script
    Developer->>k6: Start test with VU count and duration
    
    loop For each Virtual User
        k6->>PitayaFrontend: Connect
        
        loop Test Scenario
            k6->>PitayaFrontend: Send Request
            PitayaFrontend->>PitayaBackend: Forward Request (if needed)
            PitayaBackend->>PitayaFrontend: Response
            PitayaFrontend->>k6: Response
            
            k6->>k6: Check response
            k6->>k6: Record metrics
            
            PitayaBackend-->>PitayaFrontend: Push Notification
            PitayaFrontend-->>k6: Push Notification
            k6->>k6: Consume Push
        end
        
        k6->>PitayaFrontend: Disconnect
    end
    
    k6->>Developer: Report test results
```

Sources: [xk6-pitaya/examples/scenario1.js:32-58](), [xk6-pitaya/client.go:40-294]()

## Running Load Tests

### Basic Execution

To run a load test:

1. Start your Pitaya servers (frontend and backend)
2. Run the test with the custom k6 binary:

```
./k6 run your-test-script.js
```

### Example with Cluster Setup

```
# Start Pitaya dependencies (ETCD, NATS, etc.)
make ensure-testing-deps

# Start Pitaya servers
make run-cluster-example-backend
make run-cluster-example-frontend

# Run the load test
./k6 run ./examples/scenario1.js
```

Sources: [xk6-pitaya/README.md:84-97]()

## Metrics

xk6-pitaya adds custom metrics to track Pitaya-specific performance:

| Metric | Type | Tags | Description |
|--------|------|------|-------------|
| `pitaya_client_request_duration_ms` | Histogram | `success`, `route` | Duration of requests in milliseconds |
| `pitaya_client_request_timeout_count` | Counter | `route` | Count of timed out requests |

These metrics are collected automatically and included in k6's output reports.

Sources: [xk6-pitaya/README.md:99-107](), [xk6-pitaya/client.go:197-239]()

## Distributed Load Testing

For testing with higher loads, you can run distributed tests across multiple machines:

```mermaid
flowchart TB
    subgraph "Test Controller"
        controller["k6 Controller"]
    end
    
    subgraph "Load Generators"
        worker1["k6 Worker 1"]
        worker2["k6 Worker 2"]
        worker3["k6 Worker 3"]
    end
    
    subgraph "Monitored System"
        pitaya1["Pitaya Instance 1"]
        pitaya2["Pitaya Instance 2"]
        pitaya3["Pitaya Instance 3"]
    end
    
    controller --> worker1
    controller --> worker2
    controller --> worker3
    
    worker1 --> pitaya1
    worker1 --> pitaya2
    worker1 --> pitaya3
    
    worker2 --> pitaya1
    worker2 --> pitaya2
    worker2 --> pitaya3
    
    worker3 --> pitaya1
    worker3 --> pitaya2
    worker3 --> pitaya3
```

xk6-pitaya can be used in distributed mode by following the k6 distributed testing guidelines and using the custom binary or the provided Docker image `tfgco/xk6-pitaya`.

Sources: [xk6-pitaya/README.md:123-125]()

## Limitations

- **Protobuf Serialization**: xk6-pitaya does not support Pitaya servers running with protobuf serialization. Use JSON serialization for load testing.
- **TLS Verification**: When using TLS (`useTLS: true`), certificate verification is skipped for testing purposes.

Sources: [xk6-pitaya/README.md:109-117](), [xk6-pitaya/client.go:50-53]()

## Best Practices

1. **Start Simple**: Begin with a low number of virtual users (VUs) and gradually increase to find performance limits.

2. **Realistic Scenarios**: Model your test scenarios after real user behavior patterns.

3. **Isolate Components**: Test individual routes/components before testing the entire system.

4. **Monitor Resources**: Track CPU, memory, and network usage on your Pitaya servers during tests.

5. **Analyze Timeouts**: Pay special attention to timed-out requests as they often indicate bottlenecks.

6. **Variable Load**: Use k6's stages feature to simulate varying load patterns:

```javascript
export const options = {
  stages: [
    { duration: '1m', target: 50 },   // Ramp up to 50 users
    { duration: '3m', target: 50 },   // Stay at 50 users
    { duration: '1m', target: 100 },  // Ramp up to 100 users
    { duration: '5m', target: 100 },  // Stay at 100 users
    { duration: '1m', target: 0 },    // Ramp down to 0 users
  ],
};
```

Sources: [xk6-pitaya/README.md:20-81](), [xk6-pitaya/client.go:197-239]()

---

# Page: Monitoring and Tracing

# Monitoring and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/tests.yaml
- .gitignore
- .readthedocs.yaml
- benchmark/benchmark_test.go
- docs/tracing.md
- examples/testing/docker-compose-jaeger.yml
- examples/testing/docker-compose.yml
- go.work
- pkg/agent/agent.go
- pkg/agent/agent_test.go
- pkg/cluster/nats_rpc_server_test.go
- pkg/metrics/constants.go
- pkg/metrics/prometheus_reporter.go

</details>



This page covers Pitaya's comprehensive observability system, including metrics collection, distributed tracing, and logging infrastructure. The monitoring system provides visibility into application performance, request flows across distributed services, and operational health metrics.

For information about load testing and performance benchmarking, see [Load Testing with xk6-pitaya](#8.1). For general configuration options, see [Configuration](#7).

## Metrics Collection with Prometheus

Pitaya integrates with Prometheus for comprehensive metrics collection across all system components. The `PrometheusReporter` provides built-in metrics for handlers, connections, channels, and system resources.

### Core Metrics Architecture

```mermaid
graph TB
    subgraph "Application Components"
        AGENT["agentImpl<br/>Connection Management"]
        HANDLER["Handler Service<br/>Request Processing"]
        RPC["NatsRPCServer<br/>Cluster Communication"]
        WORKER["Worker System<br/>Background Jobs"]
    end
    
    subgraph "Metrics Collection"
        REPORTER["PrometheusReporter<br/>metrics/prometheus_reporter.go"]
        CONSTANTS["Metric Definitions<br/>metrics/constants.go"]
    end
    
    subgraph "Metric Types"
        SUMMARY["Summary Metrics<br/>ResponseTime, ProcessDelay"]
        HISTOGRAM["Histogram Metrics<br/>ChannelCapacity"]
        GAUGE["Gauge Metrics<br/>ConnectedClients, CountServers"]
        COUNTER["Counter Metrics<br/>ExceededRateLimiting"]
    end
    
    subgraph "External Systems"
        PROMETHEUS["Prometheus Server<br/>:9090/metrics endpoint"]
        GRAFANA["Grafana Dashboard<br/>Visualization"]
    end
    
    AGENT --> REPORTER
    HANDLER --> REPORTER
    RPC --> REPORTER
    WORKER --> REPORTER
    
    REPORTER --> SUMMARY
    REPORTER --> HISTOGRAM
    REPORTER --> GAUGE
    REPORTER --> COUNTER
    
    CONSTANTS --> REPORTER
    
    REPORTER --> PROMETHEUS
    PROMETHEUS --> GRAFANA
```

Sources: [pkg/metrics/prometheus_reporter.go:1-398](), [pkg/metrics/constants.go:1-32](), [pkg/agent/agent.go:695-705]()

### Built-in Metrics

The framework provides comprehensive metrics across multiple subsystems:

| Metric Category | Metric Name | Type | Purpose |
|-----------------|-------------|------|---------|
| **Handler Performance** | `response_time_ns` | Summary/Histogram | Request processing latency |
| **Handler Performance** | `handler_delay_ns` | Summary | Message processing delay |
| **Connection Management** | `connected_clients` | Gauge | Current client connections |
| **Cluster Health** | `count_servers` | Gauge | Discovered servers by type |
| **Channel Monitoring** | `channel_capacity` | Histogram | Available channel capacity |
| **Message Processing** | `dropped_messages` | Gauge | Unhandled RPC messages |
| **System Resources** | `goroutines`, `heapsize`, `heapobjects` | Gauge | Runtime metrics |
| **Worker System** | `worker_jobs_total`, `worker_queue_size` | Gauge | Background job metrics |
| **Rate Limiting** | `exceeded_rate_limiting` | Counter | Blocked requests |

Sources: [pkg/metrics/constants.go:4-31](), [pkg/metrics/prometheus_reporter.go:130-289]()

### Metrics Reporter Integration

Components integrate with the metrics system through the `Reporter` interface:

```mermaid
graph TB
    subgraph "Component Integration"
        AGENT_IMPL["agentImpl"]
        NATS_RPC["NatsRPCServer"]
        HANDLER_SVC["Handler Service"]
    end
    
    subgraph "Metrics Reporting"
        REPORTER_IFACE["Reporter Interface<br/>ReportSummary()<br/>ReportHistogram()<br/>ReportGauge()<br/>ReportCount()"]
        PROM_REPORTER["PrometheusReporter<br/>Implements Reporter"]
    end
    
    subgraph "Metric Examples"
        RESPONSE_TIME["ResponseTime Tracking<br/>metrics.ReportTimingFromCtx()"]
        CHANNEL_CAP["Channel Capacity<br/>ReportHistogram(ChannelCapacity)"]
        CONN_COUNT["Connection Count<br/>ReportGauge(ConnectedClients)"]
        DROP_MSG["Dropped Messages<br/>ReportGauge(DroppedMessages)"]
    end
    
    AGENT_IMPL --> REPORTER_IFACE
    NATS_RPC --> REPORTER_IFACE
    HANDLER_SVC --> REPORTER_IFACE
    
    REPORTER_IFACE --> PROM_REPORTER
    
    PROM_REPORTER --> RESPONSE_TIME
    PROM_REPORTER --> CHANNEL_CAP
    PROM_REPORTER --> CONN_COUNT
    PROM_REPORTER --> DROP_MSG
```

Sources: [pkg/agent/agent.go:547-553](), [pkg/cluster/nats_rpc_server_test.go:507-509](), [pkg/agent/agent.go:225]()

## Distributed Tracing with OpenTelemetry

Pitaya supports distributed tracing using OpenTelemetry for tracking requests across service boundaries in cluster deployments.

### Tracing Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        MAIN["main()<br/>tracing.InitializeOtel()"]
        AGENT["agentImpl<br/>Connection Tracing"]
        HANDLER["Handler System<br/>Request Spans"]
        RPC["RPC Communication<br/>Cross-service Traces"]
    end
    
    subgraph "OpenTelemetry Integration"
        TRACER["OpenTelemetry SDK<br/>pkg/tracing"]
        SPAN_CTX["Span Context<br/>trace.SpanFromContext()"]
        ATTRS["Span Attributes<br/>Connection Info, Routes"]
    end
    
    subgraph "Trace Operations"
        START_SPAN["tracing.StartSpan()<br/>Create new spans"]
        FINISH_SPAN["tracing.FinishSpan()<br/>Complete spans"]
        RECORD_ERR["span.RecordError()<br/>Error tracking"]
        SET_STATUS["span.SetStatus()<br/>Success/Error status"]
    end
    
    subgraph "External Systems"
        JAEGER["Jaeger Backend<br/>Trace Collection"]
        COLLECTOR["OTLP Collector<br/>:4317 (gRPC), :4318 (HTTP)"]
        UI["Jaeger UI<br/>:16686 Trace Visualization"]
    end
    
    MAIN --> TRACER
    AGENT --> TRACER
    HANDLER --> TRACER
    RPC --> TRACER
    
    TRACER --> START_SPAN
    TRACER --> FINISH_SPAN
    TRACER --> SPAN_CTX
    
    START_SPAN --> ATTRS
    SPAN_CTX --> RECORD_ERR
    SPAN_CTX --> SET_STATUS
    
    TRACER --> COLLECTOR
    COLLECTOR --> JAEGER
    JAEGER --> UI
```

Sources: [docs/tracing.md:10-20](), [pkg/agent/agent.go:578-595](), [pkg/agent/agent.go:612-617]()

### Connection-Level Tracing

The agent system creates spans for low-level connection operations:

```mermaid
graph LR
    subgraph "Connection Tracing Flow"
        WRITE_REQ["writeToConnection()<br/>pkg/agent/agent.go:560"]
        CREATE_SPAN["createConnectionSpan()<br/>Operation: 'conn write'"]
        SPAN_ATTRS["Span Attributes<br/>addr: RemoteAddr()<br/>span.kind: 'connection'"]
        ERROR_HANDLING["Error Recording<br/>span.RecordError()<br/>span.SetStatus()"]
        SPAN_END["span.End()<br/>Complete span"]
    end
    
    WRITE_REQ --> CREATE_SPAN
    CREATE_SPAN --> SPAN_ATTRS
    SPAN_ATTRS --> ERROR_HANDLING
    ERROR_HANDLING --> SPAN_END
```

Sources: [pkg/agent/agent.go:560-576](), [pkg/agent/agent.go:578-595]()

### Configuration and Setup

OpenTelemetry configuration uses standard environment variables:

| Environment Variable | Purpose | Example |
|---------------------|---------|---------|
| `OTEL_SERVICE_NAME` | Service identifier | `example-frontend` |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | Collector endpoint | `http://localhost:4317` |
| `OTEL_EXPORTER_OTLP_PROTOCOL` | Transport protocol | `grpc` or `http/protobuf` |
| `OTEL_TRACES_SAMPLER` | Sampling strategy | `parentbased_traceidratio` |
| `OTEL_TRACES_SAMPLER_ARG` | Sampling rate | `"1"` (100% sampling) |
| `OTEL_SDK_DISABLED` | Disable tracing | `true` |

Sources: [docs/tracing.md:25-33]()

## Development and Testing Infrastructure

### Local Development Stack

```mermaid
graph TB
    subgraph "Development Infrastructure"
        DOCKER_COMPOSE["docker-compose.yml<br/>examples/testing/"]
        JAEGER_COMPOSE["docker-compose-jaeger.yml<br/>Jaeger All-in-One"]
    end
    
    subgraph "Core Services"
        NATS["NATS Server<br/>:4222<br/>Message Bus"]
        ETCD["etcd Server<br/>:2379<br/>Service Discovery"]
        REDIS["Redis Server<br/>:6379<br/>Session Storage"]
    end
    
    subgraph "Observability Services"
        JAEGER_AIO["Jaeger All-in-One<br/>:16686 UI<br/>:4317 gRPC<br/>:4318 HTTP"]
        PROM_ENDPOINT["Prometheus Endpoint<br/>:9090/metrics"]
    end
    
    subgraph "Make Targets"
        RUN_JAEGER["make run-jaeger-aio"]
        RUN_FRONTEND["make run-cluster-example-frontend-tracing"]
        RUN_BACKEND["make run-cluster-example-backend-tracing"]
    end
    
    DOCKER_COMPOSE --> NATS
    DOCKER_COMPOSE --> ETCD
    DOCKER_COMPOSE --> REDIS
    
    JAEGER_COMPOSE --> JAEGER_AIO
    
    RUN_JAEGER --> JAEGER_AIO
    RUN_FRONTEND --> PROM_ENDPOINT
    RUN_BACKEND --> PROM_ENDPOINT
```

Sources: [examples/testing/docker-compose.yml:1-16](), [examples/testing/docker-compose-jaeger.yml:1-16](), [docs/tracing.md:40-44]()

### Testing and Benchmarking Integration

The testing infrastructure includes comprehensive metrics validation:

```mermaid
graph TB
    subgraph "Test Infrastructure"
        AGENT_TESTS["Agent Tests<br/>pkg/agent/agent_test.go"]
        RPC_TESTS["RPC Server Tests<br/>pkg/cluster/nats_rpc_server_test.go"]
        BENCHMARK_TESTS["Benchmark Tests<br/>benchmark/benchmark_test.go"]
    end
    
    subgraph "Mock Components"
        MOCK_METRICS["MockReporter<br/>metricsmocks.NewMockReporter()"]
        MOCK_SESSION["MockSession<br/>sessionmocks.NewMockSession()"]
        MOCK_CONN["MockPlayerConn<br/>mocks.NewMockPlayerConn()"]
    end
    
    subgraph "Metrics Validation"
        EXPECT_GAUGE["EXPECT().ReportGauge()<br/>Connected clients tracking"]
        EXPECT_HISTOGRAM["EXPECT().ReportHistogram()<br/>Channel capacity monitoring"]
        EXPECT_SUMMARY["EXPECT().ReportSummary()<br/>Response time tracking"]
    end
    
    AGENT_TESTS --> MOCK_METRICS
    RPC_TESTS --> MOCK_METRICS
    BENCHMARK_TESTS --> MOCK_CONN
    
    MOCK_METRICS --> EXPECT_GAUGE
    MOCK_METRICS --> EXPECT_HISTOGRAM
    MOCK_METRICS --> EXPECT_SUMMARY
```

Sources: [pkg/agent/agent_test.go:100-104](), [pkg/cluster/nats_rpc_server_test.go:318-319](), [benchmark/benchmark_test.go:52-65]()

### GitHub Actions Integration

The CI/CD pipeline includes comprehensive testing with metrics validation:

```mermaid
graph LR
    subgraph "CI Pipeline"
        UNIT_TESTS["Unit Tests<br/>make test-coverage"]
        E2E_NATS["E2E NATS Tests<br/>make e2e-test-nats"]
        E2E_GRPC["E2E gRPC Tests<br/>make e2e-test-grpc"]
        COVERAGE["Coverage Report<br/>goveralls"]
    end
    
    subgraph "Test Infrastructure"
        SETUP_CI["make setup-ci<br/>Dependencies setup"]
        DOCKER_INFRA["Docker Services<br/>NATS, etcd, Redis"]
    end
    
    SETUP_CI --> UNIT_TESTS
    SETUP_CI --> E2E_NATS
    SETUP_CI --> E2E_GRPC
    
    DOCKER_INFRA --> E2E_NATS
    DOCKER_INFRA --> E2E_GRPC
    
    UNIT_TESTS --> COVERAGE
```

Sources: [.github/workflows/tests.yaml:14-72]()

## Configuration Examples

### Basic Prometheus Setup

To enable Prometheus metrics collection, configure the metrics reporter in your application:

```go
// Initialize Prometheus reporter
metricsReporter, err := metrics.GetPrometheusReporter(
    serverType,
    config.Metrics,
    customMetricsSpec,
)
```

The Prometheus endpoint will be available at `http://localhost:9090/metrics` by default.

Sources: [pkg/metrics/prometheus_reporter.go:307-314]()

### OpenTelemetry Tracing Setup

Enable distributed tracing by calling the initialization function and setting environment variables:

```bash
# Environment configuration
export OTEL_SERVICE_NAME=example-frontend
export OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317
export OTEL_EXPORTER_OTLP_PROTOCOL=grpc
export OTEL_TRACES_SAMPLER=parentbased_traceidratio
export OTEL_TRACES_SAMPLER_ARG="1"

# Start services
make run-jaeger-aio
make run-cluster-example-frontend-tracing
```

Access the Jaeger UI at `http://localhost:16686` to view traces.

Sources: [docs/tracing.md:48-52](), [docs/tracing.md:54]()

### Custom Metrics Integration

Components can report custom metrics through the standardized interface:

```go
// Report response time
metrics.ReportTimingFromCtx(ctx, metricsReporters, "handler", err)

// Report channel capacity
mr.ReportHistogram(metrics.ChannelCapacity, 
    map[string]string{"channel": "agent_chsend"}, 
    float64(capacity))

// Report connection count
metrics.ReportNumberOfConnectedClients(metricsReporters, sessionCount)
```

Sources: [pkg/agent/agent.go:547](), [pkg/agent/agent.go:701-703](), [pkg/agent/agent.go:225]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- docs/Makefile
- docs/conf.py
- docs/make.bat
- docs/requirements.txt

</details>



This page describes the documentation generation and build system for the Pitaya framework. The system uses Sphinx with MyST parser to generate HTML documentation from both Markdown and ReStructuredText source files.

For information about building and testing the main Pitaya application, see [Building and Testing](#8). For monitoring and observability setup, see [Monitoring and Tracing](#8.2).

## Purpose and Architecture

The Pitaya documentation system is built on Sphinx, a Python-based documentation generator commonly used for technical documentation. The system supports both Markdown and ReStructuredText formats and generates HTML output using the Read the Docs theme.

### Documentation Build Pipeline

```mermaid
graph TD
    subgraph "Source Files"
        MD_FILES["Markdown Files (.md)"]
        RST_FILES["ReStructuredText Files (.rst)"] 
        CONF_PY["docs/conf.py<br/>Sphinx Configuration"]
        REQ_TXT["docs/requirements.txt<br/>Python Dependencies"]
    end
    
    subgraph "Build Tools"
        SPHINX_BUILD["sphinx-build<br/>Documentation Generator"]
        MYST_PARSER["myst_parser<br/>Markdown Parser Extension"]
        RTD_THEME["sphinx_rtd_theme<br/>Read the Docs Theme"]
    end
    
    subgraph "Build System"
        MAKEFILE["docs/Makefile<br/>Unix Build Commands"]
        MAKE_BAT["docs/make.bat<br/>Windows Build Commands"]
    end
    
    subgraph "Output"
        HTML_OUTPUT["_build/html/<br/>Generated Documentation"]
        BUILD_DIR["_build/<br/>Build Artifacts"]
    end
    
    CONF_PY --> SPHINX_BUILD
    REQ_TXT --> MYST_PARSER
    REQ_TXT --> RTD_THEME
    
    MD_FILES --> MYST_PARSER
    RST_FILES --> SPHINX_BUILD
    MYST_PARSER --> SPHINX_BUILD
    RTD_THEME --> SPHINX_BUILD
    
    MAKEFILE --> SPHINX_BUILD
    MAKE_BAT --> SPHINX_BUILD
    
    SPHINX_BUILD --> HTML_OUTPUT
    SPHINX_BUILD --> BUILD_DIR
```

Sources: [docs/conf.py:1-160](), [docs/requirements.txt:1-5](), [docs/Makefile:1-22](), [docs/make.bat:1-37]()

## Configuration System

The documentation configuration is centralized in `docs/conf.py`, which defines all Sphinx settings and extensions.

### Core Configuration

| Setting | Value | Purpose |
|---------|-------|---------|
| `project` | "Pitaya" | Project name displayed in documentation |
| `copyright` | "2018, TFGCo" | Copyright notice |
| `html_theme` | "sphinx_rtd_theme" | Read the Docs theme for consistent styling |
| `master_doc` | "index" | Root document for documentation tree |

### Supported File Formats

The system supports multiple input formats through parser configuration:

```python
source_suffix = ['.rst', '.md']
source_parsers = {
    '.md': CommonMarkParser,
}
extensions = ['myst_parser']
```

This configuration enables processing of both ReStructuredText (`.rst`) and Markdown (`.md`) files, with the MyST parser handling advanced Markdown features.

Sources: [docs/conf.py:19-23](), [docs/conf.py:46-46](), [docs/conf.py:54-55]()

## Dependencies and Toolchain

### Python Dependencies

The documentation system requires specific Python packages defined in `requirements.txt`:

| Package | Version | Purpose |
|---------|---------|---------|
| `sphinx-markdown-tables` | 0.0.17 | Markdown table support in Sphinx |
| `recommonmark` | 0.7.1 | CommonMark Markdown parser |
| `sphinx-rtd-theme` | 2.0.0 | Read the Docs theme |
| `myst-parser` | 3.0.1 | MyST Markdown parser for advanced features |

### Documentation Toolchain Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        MD_SOURCE["Markdown Sources<br/>(.md files)"]
        RST_SOURCE["ReStructuredText Sources<br/>(.rst files)"]
        STATIC_FILES["Static Assets<br/>(_static/ directory)"]
    end
    
    subgraph "Parser Layer"
        RECOMMONMARK["recommonmark<br/>CommonMarkParser"]
        MYST["myst_parser<br/>MyST Parser Extension"]
        SPHINX_PARSERS["Sphinx Built-in<br/>RST Parser"]
    end
    
    subgraph "Processing Layer"
        SPHINX_CORE["sphinx-build<br/>Core Documentation Engine"]
        TABLE_EXT["sphinx-markdown-tables<br/>Table Processing"]
        THEME_ENGINE["sphinx_rtd_theme<br/>HTML Theme Engine"]
    end
    
    subgraph "Output Layer"
        HTML_DOCS["HTML Documentation<br/>(_build/html/)"]
        PDF_DOCS["PDF Output<br/>(Optional LaTeX)"]
        SEARCH_INDEX["Search Index<br/>(JavaScript)"]
    end
    
    MD_SOURCE --> RECOMMONMARK
    MD_SOURCE --> MYST
    RST_SOURCE --> SPHINX_PARSERS
    
    RECOMMONMARK --> SPHINX_CORE
    MYST --> SPHINX_CORE
    SPHINX_PARSERS --> SPHINX_CORE
    
    SPHINX_CORE --> TABLE_EXT
    SPHINX_CORE --> THEME_ENGINE
    STATIC_FILES --> THEME_ENGINE
    
    TABLE_EXT --> HTML_DOCS
    THEME_ENGINE --> HTML_DOCS
    SPHINX_CORE --> PDF_DOCS
    SPHINX_CORE --> SEARCH_INDEX
```

Sources: [docs/requirements.txt:1-5](), [docs/conf.py:46-46](), [docs/conf.py:81-81]()

## Build System

### Make-based Build Process

The documentation uses standard Sphinx Makefile conventions for cross-platform builds:

**Unix/Linux (Makefile):**
- `SPHINXBUILD = sphinx-build` - Documentation generator command
- `SOURCEDIR = .` - Current directory as source
- `BUILDDIR = _build` - Output directory for generated files

**Windows (make.bat):**
- Provides equivalent functionality through batch file
- Includes error handling for missing Sphinx installation
- Uses same `SPHINXBUILD`, `SOURCEDIR`, and `BUILDDIR` variables

### Build Commands and Targets

```mermaid
graph LR
    subgraph "Build Commands"
        MAKE_HELP["make help<br/>Display available targets"]
        MAKE_HTML["make html<br/>Generate HTML documentation"]
        MAKE_CLEAN["make clean<br/>Clean build artifacts"]
        MAKE_LATEXPDF["make latexpdf<br/>Generate PDF documentation"]
    end
    
    subgraph "Build Process"
        SPHINX_CMD["sphinx-build -M <target><br/>SOURCEDIR BUILDDIR"]
        SOURCE_SCAN["Source File Discovery<br/>(.md and .rst files)"]
        DEPENDENCY_CHECK["Dependency Resolution<br/>(requirements.txt)"]
    end
    
    subgraph "Output Generation"
        HTML_BUILD["HTML Generation<br/>(_build/html/)"]
        PDF_BUILD["PDF Generation<br/>(_build/latex/)"]
        DOCTREE_BUILD["Doctree Cache<br/>(_build/doctrees/)"]
    end
    
    MAKE_HTML --> SPHINX_CMD
    MAKE_CLEAN --> SPHINX_CMD
    MAKE_LATEXPDF --> SPHINX_CMD
    MAKE_HELP --> SPHINX_CMD
    
    SPHINX_CMD --> SOURCE_SCAN
    SPHINX_CMD --> DEPENDENCY_CHECK
    
    SOURCE_SCAN --> HTML_BUILD
    SOURCE_SCAN --> PDF_BUILD
    DEPENDENCY_CHECK --> DOCTREE_BUILD
```

The build system routes all targets through Sphinx's `-M` (make mode) option, which provides consistent behavior across different output formats.

Sources: [docs/Makefile:1-22](), [docs/make.bat:1-37](), [docs/conf.py:6-9]()

## Integration with Protocol Buffers

The documentation system integrates with Pitaya's protocol buffer definitions through a Git submodule:

```
[submodule "protos"]
    path = pitaya-protos
    url = https://github.com/topfreegames/pitaya-protos
```

This submodule provides access to shared protocol definitions that can be referenced in the documentation, ensuring consistency between the documented API and the actual protocol specifications used by the framework.

Sources: [.gitmodules:1-4]()

## Output Configuration

### HTML Output Settings

The system generates HTML documentation with the following key configurations:

- **Theme**: `sphinx_rtd_theme` for consistent Read the Docs styling
- **Static Path**: `_static` directory for custom CSS and assets
- **Build Directory**: `_build` for all generated artifacts
- **Document Root**: `index` as the entry point

### LaTeX and PDF Support

The configuration includes LaTeX output settings for PDF generation:

- **Document Class**: `manual` for comprehensive documentation format
- **Paper Size**: Configurable through `latex_elements`
- **Author Attribution**: "TFGCo" as document author

This enables generating both web-based HTML documentation and printable PDF versions from the same source files.

Sources: [docs/conf.py:76-92](), [docs/conf.py:108-108](), [docs/conf.py:113-137]()

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/demo/chat/main.go
- examples/demo/cluster/main.go
- examples/demo/cluster_grpc/main.go
- examples/demo/cluster_grpc/services/connector.go
- examples/demo/pipeline/main.go

</details>



This document provides an overview of the example applications included with the Pitaya framework. These examples demonstrate various capabilities of Pitaya and serve as reference implementations for developers building their own applications. For information about specific features like handler systems or service discovery, see the corresponding pages in this wiki.

## Overview of Example Applications

Pitaya includes several example applications that highlight different aspects of the framework:

1. **Chat Example** - A simple chat room application demonstrating basic Pitaya concepts
2. **Cluster Examples**
   - Standard Cluster Example (NATS-based communication)
   - gRPC Cluster Example (gRPC-based communication)
3. **Pipeline Example** - Demonstrates middleware processing with the pipeline system

The examples progressively increase in complexity, from a single-server chat application to a distributed system using different communication protocols.

## Chat Example

The chat example demonstrates a simple real-time chat room application built with Pitaya. It shows the basic usage of handlers, groups, and session management.

### Architecture

```mermaid
graph TD
    Client["Web Client"] <-->|WebSocket| PitayaServer["Pitaya Server (port 3250)"]
    
    subgraph "PitayaServer"
        Room["Room Component"]
        GroupService["Group Service (memory)"]
        TimerSystem["Timer System"]
    end
    
    Room --> |"Creates Group"| GroupService
    Room --> |"Schedules"| TimerSystem
    
    subgraph "Handlers"
        JoinHandler["Room.Join()"]
        MessageHandler["Room.Message()"]
    end
    
    Room --> JoinHandler
    Room --> MessageHandler
    
    subgraph "WebServer"
        HTTPServer["HTTP Server (port 3251)"]
        WebFiles["Static Web Files"]
    end
    
    HTTPServer --> WebFiles
```

Sources: [examples/demo/chat/main.go:22-103]()

### Key Features

The chat example implements the following key features:

- **Room Component**: Handles joining and messaging in the chat room
- **Group Management**: Uses Pitaya's group system to manage users in a room
- **User Messages**: Allows users to send messages that are broadcast to all room members
- **Auto-Cleanup**: Automatically removes users from the room when they disconnect

### Main Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Room | Manages chat room logic | [examples/demo/chat/main.go:22-103]() |
| UserMessage | Message format | [examples/demo/chat/main.go:32-35]() |
| JoinResponse | Response when joining room | [examples/demo/chat/main.go:48-51]() |
| AllMembers | Contains list of room members | [examples/demo/chat/main.go:42-45]() |

### Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant Room as "Room Component"
    participant GroupService as "Group Service"
    
    Client->>Room: "room.room.join"
    Note over Room: Bind session to user ID
    Room->>GroupService: Get current members
    Room->>Client: Push "onMembers" event
    Room->>GroupService: Broadcast "onNewUser"
    Room->>GroupService: Add member to "room" group
    Room->>Client: Return JoinResponse
    
    Client->>Room: "room.room.message"
    Room->>GroupService: Broadcast "onMessage" to "room" group
    GroupService->>Client: Push message to all members
```

Sources: [examples/demo/chat/main.go:70-103]()

### Running the Example

The chat example runs a single Pitaya server with WebSocket support on port 3250 and serves a web interface on port 3251.

Sources: [examples/demo/chat/main.go:107-144]()

## Cluster Examples

The cluster examples demonstrate how to build a distributed Pitaya application with frontend and backend servers. Two implementations are provided: one using NATS for RPC (default) and another using gRPC.

### Standard Cluster Example

This example shows how to set up a Pitaya cluster with frontend and backend servers communicating via NATS.

```mermaid
graph TD
    Client["Client"] <-->|TCP| FrontendServer["Frontend Server (connector)"]
    FrontendServer <-->|NATS RPC| BackendServer["Backend Server (room)"]
    
    subgraph "Frontend Server"
        ConnectorComponent["Connector Component"]
        ConnectorRemote["ConnectorRemote Component"]
        CustomRouter["Custom Room Router"]
        Dictionary["Message Dictionary"]
    end
    
    subgraph "Backend Server"
        RoomComponent["Room Component"]
        RoomRemote["Room Remote Component"]
    end
    
    FrontendServer --> |"Registers"| ConnectorComponent
    FrontendServer --> |"Registers Remote"| ConnectorRemote
    FrontendServer --> |"Configures"| CustomRouter
    FrontendServer --> |"Sets"| Dictionary
    
    BackendServer --> |"Registers"| RoomComponent
    BackendServer --> |"Registers Remote"| RoomRemote
    
    ETCD[(ETCD)] <--> FrontendServer
    ETCD <--> BackendServer
```

Sources: [examples/demo/cluster/main.go:24-76]() [examples/demo/cluster/main.go:94-110]()

### Key Features of Cluster Example

- **Server Type Separation**: Divides functionality between frontend and backend servers
- **RPC Communication**: Uses NATS for communication between servers
- **Custom Routing**: Implements custom routing logic to direct requests to appropriate servers
- **Message Dictionary**: Optimizes message size with a predefined route dictionary
- **OpenTelemetry Integration**: Demonstrates distributed tracing

### gRPC Cluster Example

The gRPC cluster example is similar to the standard cluster example but uses gRPC for inter-server communication instead of NATS.

```mermaid
graph TD
    Client["Client"] <-->|TCP| FrontendServer["Frontend Server (connector)"]
    FrontendServer <-->|gRPC| BackendServer["Backend Server (room)"]
    
    subgraph "Frontend Server Configuration"
        GRPCClient["gRPC Client"]
        GRPCServer["gRPC Server"]
        ETCDBindingStorage["ETCD Binding Storage"]
    end
    
    subgraph "Backend Server Configuration"
        BackendGRPCClient["gRPC Client"]
        BackendGRPCServer["gRPC Server"]
        BackendETCDStorage["ETCD Binding Storage"]
    end
    
    FrontendServer --> GRPCClient
    FrontendServer --> GRPCServer
    FrontendServer --> ETCDBindingStorage
    
    BackendServer --> BackendGRPCClient
    BackendServer --> BackendGRPCServer
    BackendServer --> BackendETCDStorage
    
    ETCD[(ETCD)] <--> ETCDBindingStorage
    ETCD <--> BackendETCDStorage
```

Sources: [examples/demo/cluster_grpc/main.go:78-137]()

### Key Differences in gRPC Example

The gRPC cluster example differs from the standard cluster example in the following ways:

1. **RPC Protocol**: Uses gRPC instead of NATS for RPC
2. **Server Configuration**: Requires explicit configuration of gRPC server ports
3. **Binding Storage**: Uses ETCD for session binding storage
4. **Client Creation**: Creates a custom gRPC client for inter-server communication

Sources: [examples/demo/cluster_grpc/main.go:105-137]()

## Pipeline Example

The pipeline example demonstrates the middleware capabilities of Pitaya through the pipeline system. It shows how to validate request parameters and execute code before and after handlers.

```mermaid
graph TD
    Request["Client Request"] --> BeforePipeline["Before Pipeline"]
    BeforePipeline --> StructValidation["Struct Validation"]
    StructValidation --> Handler["Handler Function"]
    Handler --> AfterPipeline["After Pipeline"]
    AfterPipeline --> Response["Client Response"]
    
    subgraph "Pipeline Flow"
        BeforePipeline
        StructValidation
        Handler
        AfterPipeline
    end
    
    subgraph "MetagameServer Component"
        CreatePlayerCheat["CreatePlayerCheat Handler"]
        HandlerNoArg["HandlerNoArg Handler"]
        SimpleBefore["simpleBefore Pipeline"]
        SimpleAfter["simpleAfter Pipeline"]
    end
    
    SimpleBefore --> |"Registered as"| BeforePipeline
    SimpleAfter --> |"Registered as"| AfterPipeline
    CreatePlayerCheat --> |"Validated by"| StructValidation
```

Sources: [examples/demo/pipeline/main.go:14-88]() [examples/demo/pipeline/main.go:98-117]()

### Key Features of Pipeline Example

- **Request Validation**: Demonstrates struct validation using the `validate` tag
- **Before Pipeline**: Executes before handler processing to examine or modify input
- **After Pipeline**: Executes after handler processing to examine or modify output
- **Context Passing**: Shows how context is passed between pipeline stages
- **Logging**: Demonstrates how to add logging to the request processing pipeline

### Pipeline Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| MetagameServer | Main component with handlers | [examples/demo/pipeline/main.go:14-22]() |
| CreatePlayerCheatArgs | Validated request struct | [examples/demo/pipeline/main.go:28-33]() |
| simpleBefore | Before pipeline function | [examples/demo/pipeline/main.go:67-80]() |
| simpleAfter | After pipeline function | [examples/demo/pipeline/main.go:83-88]() |

### Pipeline Configuration

The pipeline example shows how to:

1. Create and register pipeline functions
2. Enable the built-in structure validation pipeline
3. Access the request context and parameters
4. Log information during request processing

Sources: [examples/demo/pipeline/main.go:100-107]()

## Running the Examples

All examples can be run directly from the Pitaya repository. The standard commands for running each example are:

### Chat Example
```
go run examples/demo/chat/main.go
```

### Cluster Example
Frontend server:
```
go run examples/demo/cluster/main.go --frontend=true --type=connector --port=3250
```

Backend server:
```
go run examples/demo/cluster/main.go --frontend=false --type=room
```

### gRPC Cluster Example
Frontend server:
```
go run examples/demo/cluster_grpc/main.go --frontend=true --type=connector --port=3250 --rpcsvport=3434
```

Backend server:
```
go run examples/demo/cluster_grpc/main.go --frontend=false --type=room --rpcsvport=3435
```

### Pipeline Example
```
go run examples/demo/pipeline/main.go
```

For detailed walkthroughs of specific examples, see [Chat Example](#9.1), [Cluster Examples](#9.2), and [Pipeline Example](#9.3).

Sources: [examples/demo/cluster/main.go:85-111]() [examples/demo/cluster_grpc/main.go:78-103]() [examples/demo/pipeline/main.go:92-117]() [examples/demo/chat/main.go:107-144]()

---

# Page: Chat Example

# Chat Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/demo/chat/main.go
- examples/demo/cluster/main.go
- examples/demo/cluster/services/connector.go
- examples/demo/cluster/services/room.go
- examples/demo/cluster_grpc/main.go
- examples/demo/cluster_grpc/services/connector.go

</details>



This document covers the simple chat application example that demonstrates fundamental Pitaya framework concepts including component registration, session management, group broadcasting, and WebSocket communication. The chat example serves as an entry point for understanding how to build real-time multiplayer applications with Pitaya.

For information about distributed cluster deployments, see [Cluster Examples](#9.2). For advanced request processing patterns, see [Pipeline Example](#9.3).

## Application Architecture

The chat example implements a standalone server that handles client connections via WebSocket and manages a single chat room where users can join and exchange messages.

**Chat Application Architecture**

```mermaid
graph TB
    subgraph "Client Layer"
        WEB["Web Browser"]
        CLIENT["Game Client"]
    end
    
    subgraph "Chat Server"
        WS["WebSocket Acceptor<br/>Port 3250"]
        HTTP["HTTP Server<br/>Port 3251<br/>Static Files"]
        APP["Pitaya Application<br/>pitaya.Pitaya"]
    end
    
    subgraph "Core Components"
        ROOM["Room Component<br/>Chat Logic"]
        SESSION["Session Manager<br/>User State"]
        GROUPS["Memory Group Service<br/>room group"]
    end
    
    subgraph "Infrastructure"
        TIMER["Timer Service<br/>User Count Stats"]
        CONFIG["Configuration<br/>Heartbeat & Buffers"]
    end
    
    WEB -->|"WebSocket"| WS
    CLIENT -->|"WebSocket"| WS
    WEB -->|"HTTP"| HTTP
    
    WS --> APP
    HTTP --> APP
    
    APP --> ROOM
    APP --> SESSION
    APP --> GROUPS
    
    ROOM --> TIMER
    APP --> CONFIG
    
    ROOM -.->|"GroupBroadcast"| GROUPS
    ROOM -.->|"Session Binding"| SESSION
```

Sources: [examples/demo/chat/main.go:107-135]()

## Component Structure

The chat example centers around the `Room` component which implements the core chat functionality through handlers and lifecycle methods.

**Room Component Structure**

```mermaid
graph TB
    subgraph "Room Component"
        ROOM_STRUCT["Room struct<br/>{Base, timer, app}"]
        
        subgraph "Lifecycle Methods"
            AFTER_INIT["AfterInit()<br/>Timer Setup"]
        end
        
        subgraph "Handler Methods"
            JOIN["Join(ctx, msg)<br/>→ JoinResponse"]
            MESSAGE["Message(ctx, msg)<br/>Broadcast"]
        end
        
        subgraph "Data Structures"
            USER_MSG["UserMessage<br/>{Name, Content}"]
            JOIN_RESP["JoinResponse<br/>{Code, Result}"]
            NEW_USER["NewUser<br/>{Content}"]
            ALL_MEMBERS["AllMembers<br/>{Members[]}"]
        end
    end
    
    subgraph "Pitaya Framework"
        APP_INSTANCE["app pitaya.Pitaya"]
        GROUP_SERVICE["GroupService<br/>room management"]
        SESSION_SERVICE["SessionService<br/>user binding"]
    end
    
    ROOM_STRUCT --> AFTER_INIT
    ROOM_STRUCT --> JOIN
    ROOM_STRUCT --> MESSAGE
    
    JOIN --> JOIN_RESP
    MESSAGE --> USER_MSG
    
    JOIN -.->|"GroupAddMember"| GROUP_SERVICE
    MESSAGE -.->|"GroupBroadcast"| GROUP_SERVICE
    JOIN -.->|"Bind(uid)"| SESSION_SERVICE
    
    ROOM_STRUCT --> APP_INSTANCE
```

Sources: [examples/demo/chat/main.go:22-52](), [examples/demo/chat/main.go:54-103]()

## Message Flow

The chat application follows a simple request-response pattern for joining and a broadcast pattern for messaging.

**Chat Message Flow**

```mermaid
sequenceDiagram
    participant C as "Client"
    participant WS as "WebSocket Acceptor"
    participant R as "Room Component"
    participant GS as "Group Service"
    participant SS as "Session Service"
    participant OC as "Other Clients"
    
    Note over C,OC: Join Flow
    C->>WS: "room.join" request
    WS->>R: Join(ctx, msg)
    R->>SS: s.Bind(ctx, fakeUID)
    R->>GS: GroupMembers(ctx, "room")
    GS-->>R: current members[]
    R->>C: Push("onMembers", AllMembers)
    R->>GS: GroupBroadcast("onNewUser")
    GS->>OC: "onNewUser" notification
    R->>GS: GroupAddMember(ctx, "room", uid)
    R-->>C: JoinResponse{Result: "success"}
    
    Note over C,OC: Message Flow
    C->>WS: "room.message" request
    WS->>R: Message(ctx, UserMessage)
    R->>GS: GroupBroadcast("onMessage", msg)
    GS->>C: "onMessage" push
    GS->>OC: "onMessage" push
```

Sources: [examples/demo/chat/main.go:70-95](), [examples/demo/chat/main.go:98-103]()

## Session and Group Management

The chat example demonstrates key Pitaya concepts for managing user state and group communications.

### Session Binding

```mermaid
graph LR
    CLIENT["Client Connection"] --> SESSION["Session s.ID()"]
    SESSION --> BIND["s.Bind(ctx, fakeUID)"]
    BIND --> UID["User ID String"]
    UID --> GROUP_MEMBER["Group Membership"]
    
    SESSION -.->|"OnClose callback"| CLEANUP["GroupRemoveMember"]
```

The session binding process uses the session ID as a fake UID for simplicity in the demo at [examples/demo/chat/main.go:72-73](). Production applications would use proper user authentication.

### Group Operations

| Operation | Method Call | Purpose |
|-----------|-------------|---------|
| Create Group | `app.GroupCreate(ctx, "room")` | Initialize chat room |
| Add Member | `app.GroupAddMember(ctx, "room", uid)` | User joins room |
| Remove Member | `app.GroupRemoveMember(ctx, "room", uid)` | User leaves room |
| List Members | `app.GroupMembers(ctx, "room")` | Get current users |
| Broadcast | `app.GroupBroadcast(ctx, "chat", "room", route, msg)` | Send to all |
| Count Members | `app.GroupCountMembers(ctx, "room")` | Statistics |

Sources: [examples/demo/chat/main.go:116-119](), [examples/demo/chat/main.go:79-92](), [examples/demo/chat/main.go:99-102]()

## Configuration and Setup

The chat example demonstrates basic Pitaya application configuration and component registration.

**Application Setup Flow**

```mermaid
graph TB
    subgraph "Initialization"
        CONFIG["configApp()<br/>PitayaConfig"]
        BUILDER["pitaya.NewDefaultBuilder<br/>Frontend, 'chat', Cluster"]
        ACCEPTOR["acceptor.NewWSAcceptor<br/>:3250"]
        GROUPS_SVC["groups.NewMemoryGroupService"]
    end
    
    subgraph "Component Registration"
        NEW_ROOM["NewRoom(app)"]
        REGISTER["app.Register(room)<br/>WithName('room')"]
        GROUP_CREATE["app.GroupCreate('room')"]
    end
    
    subgraph "Server Startup"
        HTTP_SERVER["http.ListenAndServe<br/>:3251 static files"]
        APP_START["app.Start()"]
    end
    
    CONFIG --> BUILDER
    BUILDER --> ACCEPTOR
    BUILDER --> GROUPS_SVC
    BUILDER --> NEW_ROOM
    
    NEW_ROOM --> REGISTER
    REGISTER --> GROUP_CREATE
    GROUP_CREATE --> HTTP_SERVER
    HTTP_SERVER --> APP_START
```

### Key Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `conf.Buffer.Handler.LocalProcess` | 15 | Handler message buffer |
| `conf.Heartbeat.Interval` | 15 seconds | Client keepalive |
| `conf.Buffer.Agent.Messages` | 32 | Agent message buffer |
| `conf.Handler.Messages.Compression` | false | Disable compression |

Sources: [examples/demo/chat/main.go:137-144](), [examples/demo/chat/main.go:107-135]()

## Static File Serving

The chat example includes a simple HTTP server for serving web client files, demonstrating how to integrate web-based clients with Pitaya servers.

```go
http.Handle("/web/", http.StripPrefix("/web/", http.FileServer(http.Dir("web"))))
go http.ListenAndServe(":3251", nil)
```

This allows serving HTML/JavaScript clients from the `web/` directory on port 3251 while the WebSocket server runs on port 3250.

Sources: [examples/demo/chat/main.go:130-132]()

---

# Page: Cluster Examples

# Cluster Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- e2e/e2e_test.go
- examples/demo/chat/main.go
- examples/demo/cluster/main.go
- examples/demo/cluster_grpc/main.go
- examples/demo/cluster_grpc/services/connector.go
- examples/testing/main.go

</details>



This page demonstrates distributed cluster deployment examples that show how to build multi-server Pitaya applications with separate frontend and backend servers. These examples illustrate service discovery, inter-server routing, and RPC communication patterns using both NATS and gRPC protocols.

For basic single-server concepts, see [Chat Example](#9.1). For request processing pipeline examples, see [Pipeline Example](#9.3). For cluster architecture concepts, see [Cluster Mode](#4).

## Overview

Pitaya's cluster examples demonstrate a distributed architecture where frontend servers handle client connections while backend servers process game logic. The examples show two communication protocols: NATS-based RPC (default) and gRPC-based RPC with enhanced features like binding storage.

## Basic Cluster Architecture

The cluster examples implement a typical game server pattern with distinct server roles:

```mermaid
graph TB
    subgraph "Frontend Servers"
        FE1["Frontend Server<br/>Type: connector<br/>Port: 3250<br/>TCP Acceptor"]
        FE2["Frontend Server<br/>Type: connector<br/>Port: 3251<br/>TCP Acceptor"]
    end
    
    subgraph "Backend Servers"
        BE1["Backend Server<br/>Type: room<br/>No Acceptor<br/>Room Service"]
        BE2["Backend Server<br/>Type: room<br/>No Acceptor<br/>Room Service"]
    end
    
    subgraph "Infrastructure"
        ETCD["etcd<br/>Service Discovery"]
        NATS_SRV["NATS Server<br/>RPC Communication"]
    end
    
    subgraph "Clients"
        CLIENT1["Game Client"]
        CLIENT2["Game Client"]
    end
    
    CLIENT1 --> FE1
    CLIENT2 --> FE2
    
    FE1 -.->|"RPC: room.*"| BE1
    FE2 -.->|"RPC: room.*"| BE2
    
    FE1 --> ETCD
    FE2 --> ETCD
    BE1 --> ETCD
    BE2 --> ETCD
    
    FE1 --> NATS_SRV
    FE2 --> NATS_SRV
    BE1 --> NATS_SRV
    BE2 --> NATS_SRV
```

Sources: [examples/demo/cluster/main.go:85-111](), [examples/demo/cluster/main.go:37-76](), [examples/demo/cluster/main.go:24-35]()

## Main Cluster Example

The primary cluster example demonstrates NATS-based RPC communication between server types.

### Server Configuration

The main application supports both frontend and backend server modes through command-line flags:

```mermaid
graph TD
    START["main()"]
    PARSE["Parse Flags<br/>port, type, frontend"]
    BUILD["Create Builder<br/>pitaya.NewDefaultBuilder()"]
    
    FRONTEND_CHECK{"isFrontend?"}
    ADD_ACCEPTOR["Add TCP Acceptor<br/>Port: 3250"]
    SKIP_ACCEPTOR["No Acceptor<br/>Backend Only"]
    
    CONFIG_CHECK{"isFrontend?"}
    CONFIG_FRONTEND["configureFrontend()<br/>Connector + Routes"]
    CONFIG_BACKEND["configureBackend()<br/>Room Service"]
    
    START_APP["app.Start()"]
    
    START --> PARSE
    PARSE --> BUILD
    BUILD --> FRONTEND_CHECK
    FRONTEND_CHECK -->|true| ADD_ACCEPTOR
    FRONTEND_CHECK -->|false| SKIP_ACCEPTOR
    ADD_ACCEPTOR --> CONFIG_CHECK
    SKIP_ACCEPTOR --> CONFIG_CHECK
    CONFIG_CHECK -->|true| CONFIG_FRONTEND
    CONFIG_CHECK -->|false| CONFIG_BACKEND
    CONFIG_FRONTEND --> START_APP
    CONFIG_BACKEND --> START_APP
```

Sources: [examples/demo/cluster/main.go:85-111]()

### Frontend Server Setup

Frontend servers register connector services and establish routing to backend servers:

| Component | Purpose | Registration |
|-----------|---------|--------------|
| `services.NewConnector()` | Handle client sessions | `component.WithName("connector")` |
| `services.NewConnectorRemote()` | Handle RPC calls | `component.WithName("connectorremote")` |
| Route Handler | Direct requests to backend | `app.AddRoute("room", routeFunc)` |
| Dictionary | Compress route names | `app.SetDictionary()` |

Sources: [examples/demo/cluster/main.go:37-76]()

### Backend Server Setup

Backend servers register room services for game logic processing:

```mermaid
graph LR
    ROOM_SERVICE["services.NewRoom(app)"]
    REGISTER["app.Register()<br/>component.WithName('room')"]
    REGISTER_REMOTE["app.RegisterRemote()<br/>component.WithName('room')"]
    
    ROOM_SERVICE --> REGISTER
    ROOM_SERVICE --> REGISTER_REMOTE
```

Sources: [examples/demo/cluster/main.go:24-35]()

### Message Routing Flow

The cluster demonstrates request routing from frontend to backend servers:

```mermaid
sequenceDiagram
    participant C as "Client"
    participant FE as "Frontend Server<br/>(connector)"
    participant NATS as "NATS RPC"
    participant BE as "Backend Server<br/>(room)"
    
    C->>FE: "room.room.getsessiondata"
    FE->>FE: "Route Lookup<br/>AddRoute('room', func)"
    FE->>NATS: "RPC Call to room.*"
    NATS->>BE: "Forward Request"
    BE->>BE: "services.Room.GetSessionData()"
    BE->>NATS: "Response"
    NATS->>FE: "Response"
    FE->>C: "Final Response"
```

Sources: [examples/demo/cluster/main.go:48-59](), [examples/demo/cluster/main.go:65-75]()

## gRPC Cluster Example

The gRPC variant provides enhanced features including binding storage for session persistence across server restarts.

### Key Differences from NATS Example

| Feature | NATS Example | gRPC Example |
|---------|-------------|--------------|
| RPC Protocol | NATS messaging | gRPC with protocol buffers |
| Binding Storage | Memory only | ETCD-backed persistence |
| Configuration | Simple builder | Custom gRPC server/client setup |
| Module Registration | None | `ETCDBindingStorage` module |

### gRPC Server Setup

The gRPC example creates specialized RPC components:

```mermaid
graph TB
    CONFIG["grpcServerConfig<br/>Port: 3434"]
    GRPC_SERVER["cluster.NewGRPCServer()"]
    BINDING_STORAGE["modules.NewETCDBindingStorage()"]
    GRPC_CLIENT["cluster.NewGRPCClient()"]
    BUILDER["builder.RPCServer<br/>builder.RPCClient"]
    
    CONFIG --> GRPC_SERVER
    BINDING_STORAGE --> GRPC_CLIENT
    GRPC_SERVER --> BUILDER
    GRPC_CLIENT --> BUILDER
```

Sources: [examples/demo/cluster_grpc/main.go:105-137]()

## Service Components

Both cluster examples utilize similar service components with different communication layers.

### Connector Service

The connector service handles client session management:

| Method | Purpose | Returns |
|--------|---------|---------|
| `GetSessionData()` | Retrieve session data | `*SessionData` |
| `SetSessionData()` | Update session data | `*Response` |
| `NotifySessionData()` | Async session update | void |
| `SendPushToUser()` | Push to specific user | `*Response` |

Sources: [examples/demo/cluster_grpc/services/connector.go:47-85]()

### Room Service

Backend room services implement game logic processing and session management across the cluster.

## Testing and Deployment

The cluster examples are extensively tested through end-to-end tests that verify distributed functionality:

### Test Scenarios

| Test Type | Purpose | Components |
|-----------|---------|------------|
| `TestForwardToBackend` | Frontend→Backend routing | connector, game servers |
| `TestGroupBack` | Backend group broadcasting | Multiple connectors, game server |
| `TestUserRPC` | Inter-server RPC calls | connector⟷game RPC |
| `TestPushToUsers` | Cross-server user messaging | Multiple connectors, backend |

Sources: [e2e/e2e_test.go:370-407](), [e2e/e2e_test.go:409-464](), [e2e/e2e_test.go:466-506](), [e2e/e2e_test.go:308-368]()

### Deployment Commands

Start frontend server:
```bash
go run main.go -type=connector -frontend=true -port=3250
```

Start backend server:
```bash
go run main.go -type=room -frontend=false
```

Sources: [examples/demo/cluster/main.go:86-88]()

---

# Page: Pipeline Example

# Pipeline Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/demo/cluster_grpc/services/room.go
- examples/demo/pipeline/main.go

</details>



This document demonstrates Pitaya's request processing pipeline system through a practical example. It covers validation pipelines, before/after handler hooks, and how to configure pipeline components for request processing and validation. For general information about the pipeline system architecture, see [Pipeline System](#3.2).

## Purpose and Pipeline Overview

The pipeline example showcases how Pitaya processes incoming requests through a series of configurable pipeline stages. This includes input validation, pre-processing hooks, handler execution, and post-processing hooks.

```mermaid
flowchart TD
    REQ[Client Request] --> VAL["Validation Pipeline"]
    VAL --> BEFORE["Before Handler Hook"]
    BEFORE --> HANDLER["Handler Execution"]
    HANDLER --> AFTER["After Handler Hook"]
    AFTER --> RESP[Response to Client]
    
    VAL --> |"validation fails"| ERR[Error Response]
    BEFORE --> |"hook fails"| ERR
    HANDLER --> |"handler fails"| AFTER
    AFTER --> |"hook fails"| ERR2[Modified Error Response]
```

**Pipeline Request Flow**

Sources: [examples/demo/pipeline/main.go:1-117]()

## Validation Pipeline

The validation pipeline automatically validates incoming request parameters using struct tags. The example demonstrates field-level validation rules for a player creation endpoint.

### Validation Configuration

The validation pipeline is enabled through configuration:

```mermaid
graph LR
    CONFIG["config.DefaultPipelines.StructValidation.Enabled = true"] --> BUILDER["pitaya.NewDefaultBuilder()"]
    BUILDER --> APP["Pitaya Application"]
    APP --> VALIDATE["Automatic Request Validation"]
```

**Validation Configuration Flow**

### Request Structure with Validation Tags

The `CreatePlayerCheatArgs` struct demonstrates validation rules:

| Field | Type | Validation Rule | Purpose |
|-------|------|----------------|---------|
| `Name` | `string` | None | Player name (no validation) |
| `Email` | `string` | `validate:"email"` | Must be valid email format |
| `SoftCurrency` | `int` | `validate:"gte=0,lte=1000"` | Range validation (0-1000) |
| `HardCurrency` | `int` | `validate:"gte=0,lte=200"` | Range validation (0-200) |

The validation uses the `github.com/go-playground/validator` library for rule enforcement.

Sources: [examples/demo/pipeline/main.go:24-33](), [examples/demo/pipeline/main.go:100-101]()

## Before and After Handler Hooks

The pipeline system allows registration of hooks that execute before and after handler methods.

### Before Handler Hook

The `simpleBefore` method demonstrates pre-processing logic:

```mermaid
sequenceDiagram
    participant C as Client
    participant P as Pipeline
    participant B as simpleBefore
    participant H as CreatePlayerCheat Handler
    
    C->>P: Request with CreatePlayerCheatArgs
    P->>B: Execute before hook
    B->>B: Log request parameters
    B->>B: Type assertion and processing
    B->>P: Return modified context/args
    P->>H: Execute handler
    H->>P: Return response
    P->>C: Send response
```

**Before Hook Execution Flow**

The before hook performs:
- Request parameter logging
- Type assertion to `CreatePlayerCheatArgs`
- Parameter inspection and logging
- Context and argument passthrough

### After Handler Hook

The `simpleAfter` method demonstrates post-processing logic:

```mermaid
graph TD
    HANDLER["Handler Execution"] --> AFTER["simpleAfter Hook"]
    AFTER --> LOG["Log Response and Error"]
    AFTER --> PASSTHROUGH["Return Unmodified Response"]
    PASSTHROUGH --> CLIENT["Response to Client"]
```

**After Hook Processing**

The after hook receives both the handler response and any error, allowing for response modification or error handling.

Sources: [examples/demo/pipeline/main.go:62-88](), [examples/demo/pipeline/main.go:106-107]()

## Component Registration and Configuration

The pipeline example demonstrates the complete setup process for a Pitaya application with pipeline hooks.

### Application Builder Configuration

```mermaid
graph TD
    CONFIG["config.NewDefaultPitayaConfig()"] --> VALIDATION["Enable StructValidation"]
    BUILDER["pitaya.NewDefaultBuilder()"] --> ACCEPTOR["Add TCP Acceptor"]
    BUILDER --> HOOKS["Register Handler Hooks"]
    HOOKS --> BEFORE["BeforeHandler.PushBack()"]
    HOOKS --> AFTER["AfterHandler.PushBack()"]
    BUILDER --> BUILD["builder.Build()"]
    BUILD --> REGISTER["app.Register()"]
    REGISTER --> START["app.Start()"]
```

**Application Setup Flow**

### Handler Registration

The `MetagameServer` component provides two handlers:

| Handler | Purpose | Parameters | Validation |
|---------|---------|------------|------------|
| `CreatePlayerCheat` | Player creation with validation | `CreatePlayerCheatArgs` | Email and currency validation |
| `HandlerNoArg` | Simple handler without parameters | None | None |

Sources: [examples/demo/pipeline/main.go:92-117]()

## Complete Request Processing Flow

This diagram shows the complete flow from client request to response, including all pipeline stages:

```mermaid
sequenceDiagram
    participant Client
    participant TCPAcceptor as "TCP Acceptor (:3251)"
    participant ValidationPipeline as "Validation Pipeline"
    participant BeforeHook as "simpleBefore Hook"
    participant Handler as "CreatePlayerCheat Handler"
    participant AfterHook as "simpleAfter Hook"
    participant Logger as "Default Logger"
    
    Client->>TCPAcceptor: POST CreatePlayerCheat request
    TCPAcceptor->>ValidationPipeline: Validate CreatePlayerCheatArgs
    ValidationPipeline->>ValidationPipeline: Check email format
    ValidationPipeline->>ValidationPipeline: Validate currency ranges
    
    alt Validation Success
        ValidationPipeline->>BeforeHook: Execute before hook
        BeforeHook->>Logger: Log "Simple Before exec"
        BeforeHook->>Logger: Log request parameters
        BeforeHook->>Handler: Execute handler
        Handler->>Logger: Log "CreatePlayerChest called"
        Handler->>AfterHook: Execute after hook
        AfterHook->>Logger: Log response and error
        AfterHook->>Client: Return response
    else Validation Failure
        ValidationPipeline->>Client: Return validation error
    end
```

**Complete Pipeline Request Processing**

Sources: [examples/demo/pipeline/main.go:1-117]()

## Running the Pipeline Example

The example creates a standalone server that can be tested with the pipeline functionality:

- **Server Type**: `metagameDemo`
- **Port**: `3251` (TCP)
- **Mode**: Frontend server in cluster mode
- **Validation**: Enabled for struct field validation
- **Hooks**: Before and after handler hooks registered

The server demonstrates how pipelines integrate seamlessly into the Pitaya request processing flow, providing validation and logging capabilities without modifying handler logic.

Sources: [examples/demo/pipeline/main.go:92-117]()