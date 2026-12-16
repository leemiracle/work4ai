<!-- source: DeepWiki mcp.deepwiki.com · repo topfreegames/pitaya · page 2 Architecture · fetched 2026-11-12 -->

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

