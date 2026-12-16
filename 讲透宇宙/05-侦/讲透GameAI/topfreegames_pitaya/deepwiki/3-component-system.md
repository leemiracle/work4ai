<!-- source: DeepWiki mcp.deepwiki.com · repo topfreegames/pitaya · page 3 Component System · fetched 2026-11-12 -->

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

