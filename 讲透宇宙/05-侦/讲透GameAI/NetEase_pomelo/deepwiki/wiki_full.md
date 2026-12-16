# Page: Overview of Pomelo

# Overview of Pomelo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- History.md
- LICENSE
- README.md
- lib/pomelo.js
- package.json

</details>



Pomelo is a fast, scalable game server framework for Node.js designed for multiplayer games and real-time applications. This document provides a high-level overview of the Pomelo framework, its architecture, and key features to help developers understand its purpose and functionality.

## Introduction

Pomelo provides the basic development framework and many related components, including libraries and tools for building game servers. While specifically optimized for game development, Pomelo's distributed architecture also makes it suitable for other real-time web applications that require scalability, such as chat systems and message push services.

Sources: [README.md:1-5](), [package.json:19-26]()

## Core Features

Pomelo offers several key features that make it valuable for game development:

| Feature | Description |
|---------|-------------|
| **Scalable Architecture** | Multi-process, distributed design that can easily scale horizontally |
| **Real-time Support** | Optimized for low-latency communication and high concurrency |
| **Simple API** | Easy-to-use request, response, and broadcast interfaces |
| **Lightweight Development** | Convention over configuration approach with minimal setup |
| **Multiple Client Support** | Support for JavaScript, Flash, Android, iOS, Cocos2d-x, and C clients |
| **Extensibility** | Plugin architecture that allows easy addition of new features |
| **Development Tools** | Command-line tools, admin console, and performance testing utilities |

Sources: [README.md:17-46](), [package.json:19-26]()

## System Architecture

Pomelo implements a distributed architecture that separates frontend servers from backend servers to improve scalability.

```mermaid
graph TD
    subgraph "Client Layer"
        Client["Client Applications"]
    end
    
    subgraph "Server Layer"
        Client -->|"Connect"| FE["Frontend Servers"]
        FE -->|"RPC"| BE["Backend Servers"]
        
        subgraph "Master Server"
            MS["Master"] -->|"Manages"| FE
            MS -->|"Manages"| BE
            MS -->|"Monitors"| Admin["Admin Console"]
        end
    end
    
    subgraph "Pomelo Core"
        App["Application"] -->|"Uses"| Components
        Components -->|"Include"| Connector["Connector System"]
        Components -->|"Include"| Channel["Channel System"]
        Components -->|"Include"| Session["Session System"]
        Components -->|"Include"| Monitor["Monitor System"]
        Components -->|"Include"| RPC["RPC System"]
        Components -->|"Include"| Proto["Protobuf System"]
    end
    
    CLI["Pomelo CLI"] -->|"Manages"| MS
```

Sources: [lib/pomelo.js:1-131](), [README.md:24-29]()

## Component Structure

Pomelo is built around a component-based architecture where each component handles a specific aspect of the system's functionality:

```mermaid
graph TD
    App["Application"] -->|"Loads"| Components
    
    subgraph "Connection Layer"
        Components -->|"Includes"| Connector["ConnectorComponent"]
        Connector -->|"Uses"| HybridConnector["HybridConnector"]
        Connector -->|"Uses"| SioConnector["SocketIOConnector"]
        Connector -->|"Uses"| MqttConnector["MqttConnector"]
        Connector -->|"Uses"| UdpConnector["UdpConnector"]
    end
    
    subgraph "Communication Layer"
        Components -->|"Includes"| ChannelService["ChannelService"]
        Components -->|"Includes"| SessionService["SessionService"]
        Components -->|"Includes"| BackendSessionService["BackendSessionService"]
    end
    
    subgraph "Routing Layer"
        Components -->|"Includes"| HandlerService["HandlerService"]
        Components -->|"Includes"| FilterService["FilterService"]
        Components -->|"Includes"| ServerComponent["ServerComponent"]
    end
    
    subgraph "RPC Layer"
        Components -->|"Includes"| ProxyComponent["ProxyComponent"]
        Components -->|"Includes"| RemoteComponent["RemoteComponent"]
    end
    
    subgraph "Protocol Layer"
        Components -->|"Includes"| ProtobufComponent["ProtobufComponent"]
        Components -->|"Includes"| DictionaryComponent["DictionaryComponent"]
    end
```

Sources: [lib/pomelo.js:93-102](), [lib/pomelo.js:52-56]()

## Request Processing Flow

The following sequence diagram illustrates how client requests are processed through the Pomelo framework:

```mermaid
sequenceDiagram
    participant Client
    participant Connector as "Connector"
    participant FilterService as "FilterService"
    participant HandlerService as "HandlerService"
    participant BackendServer as "BackendServer"
    
    Client->>Connector: Send Request
    Connector->>Connector: Decode Message
    Connector->>FilterService: Run Global Before Filters
    FilterService->>FilterService: Run Before Filters
    
    alt Frontend Handler
        FilterService->>HandlerService: Process with local handler
    else Backend Handler
        FilterService->>BackendServer: Forward via RPC
        BackendServer->>HandlerService: Process with backend handler
        HandlerService-->>BackendServer: Response
        BackendServer-->>FilterService: Response
    end
    
    FilterService->>FilterService: Run After Filters
    FilterService->>FilterService: Run Global After Filters
    FilterService-->>Connector: Response
    Connector->>Connector: Encode Message
    Connector-->>Client: Send Response
```

Sources: [lib/pomelo.js:104-113]()

## Server Types

Pomelo uses different server types to handle different aspects of application functionality:

| Server Type | Purpose |
|-------------|---------|
| **Frontend Servers** | Handle client connections, including WebSocket, Socket.IO, MQTT, or UDP |
| **Backend Servers** | Handle game/application logic, such as areas, chat, or authentication |
| **Master Server** | Manages and monitors all other servers in the system |

Sources: [README.md:51-53]()

## Creating a Pomelo Application

Pomelo provides a simple API to create and initialize applications:

```javascript
const pomelo = require('pomelo');
const app = pomelo.createApp();

app.configure('production', 'connector', function() {
    // Configuration for connector servers in production environment
});

app.configure('production', 'area', function() {
    // Configuration for area servers in production environment
});

app.start();
```

The application object serves as the central entry point, providing methods to configure components, define routes, and manage the application lifecycle.

Sources: [lib/pomelo.js:74-79]()

## Connectors

Pomelo supports multiple connector types to handle different client connection protocols:

- **HybridConnector**: Supports both WebSocket and TCP connections
- **SocketIOConnector**: Uses Socket.IO for real-time communication
- **MqttConnector**: Uses MQTT protocol for lightweight messaging
- **UdpConnector**: Uses UDP for fast, connectionless communication

Sources: [lib/pomelo.js:52-56]()

## Component Auto-Loading

Pomelo automatically loads components, filters, and RPC filters from predefined directories:

```mermaid
graph TD
    Pomelo["Pomelo"] -->|"Auto-loads"| Components["Components Directory"]
    Pomelo -->|"Auto-loads"| HandlerFilters["Handler Filters Directory"]
    Pomelo -->|"Auto-loads"| RPCFilters["RPC Filters Directory"]
    
    Components -->|"Creates"| ComponentObjects["Component Objects"]
    HandlerFilters -->|"Creates"| FilterObjects["Filter Objects"]
    RPCFilters -->|"Creates"| RPCFilterObjects["RPC Filter Objects"]
    
    ComponentObjects -->|"Registered as"| PomeloComponents["pomelo.components.*"]
    FilterObjects -->|"Registered as"| PomeloFilters["pomelo.filters.*"]
    RPCFilterObjects -->|"Registered as"| PomeloRPCFilters["pomelo.rpcFilters.*"]
```

Sources: [lib/pomelo.js:93-123]()

## Where to Go Next

For more detailed information about specific aspects of Pomelo, refer to the following wiki pages:

- For a deeper understanding of Pomelo's architecture, see [Architecture](#1.1)
- To learn about the major components, see [Key Components](#1.2)
- For details on application lifecycle, see [Application Lifecycle](#2)
- To understand server management, see [Server Management](#3)
- For information about handling client connections, see [Connection Management](#4)

## Conclusion

Pomelo provides a robust framework for developing scalable game servers and real-time applications. Its distributed architecture, component-based design, and support for multiple protocols make it a powerful tool for handling the demands of modern multiplayer games and real-time applications.

Sources: [README.md:47-54](), [package.json:19-26]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- History.md
- LICENSE
- README.md
- lib/application.js
- lib/pomelo.js
- lib/util/constants.js
- package.json

</details>



This document provides an overview of Pomelo's distributed architecture, explaining how frontend and backend servers work together to create scalable game server applications. For information about specific components within this architecture, see [Key Components](#1.2).

## 1. Distributed Server Architecture

Pomelo uses a distributed architecture that separates frontend servers from backend servers. This design enables scalability by allowing servers to be added as demand increases while maintaining a clean separation of concerns.

```mermaid
graph TD
    subgraph "Clients"
        C1["Client"]
        C2["Client"]
        C3["Client"]
    end

    subgraph "Frontend Servers"
        FS1["Connector Server"]
        FS2["Gate Server"]
    end

    subgraph "Backend Servers"
        BS1["Game Server"]
        BS2["Chat Server"]
        BS3["Auth Server"]
    end

    subgraph "Master Server"
        MS["Master"]
    end

    C1 --> FS1
    C2 --> FS1
    C3 --> FS2

    FS1 -->|"RPC"| BS1
    FS1 -->|"RPC"| BS2
    FS2 -->|"RPC"| BS1
    FS2 -->|"RPC"| BS3

    MS -->|"Manages"| FS1
    MS -->|"Manages"| FS2
    MS -->|"Manages"| BS1
    MS -->|"Manages"| BS2
    MS -->|"Manages"| BS3
```

Sources: [lib/application.js:816-842](), [lib/pomelo.js:74-79](), [README.md:1-54]()

### 1.1 Server Types

Pomelo's architecture revolves around three main server types:

| Server Type | Purpose | Is Frontend? |
|-------------|---------|--------------|
| Frontend Servers | Handle client connections and protocol encoding/decoding | Yes |
| Backend Servers | Implement game logic and business rules | No |
| Master Server | Coordinate and monitor all other servers | N/A |

The distinction between frontend and backend servers is fundamental to Pomelo's design and can be checked using the application's `isFrontend()` and `isBackend()` methods.

Sources: [lib/application.js:816-831]()

### 1.2 Master Server

The master server is a special server that manages and monitors all other servers. It:

- Coordinates server startup and shutdown
- Monitors server status
- Provides administrative functions

A server can determine if it's the master server by using the `isMaster()` method.

Sources: [lib/application.js:840-842]()

## 2. Component-Based System Architecture

Pomelo uses a component-based architecture where functionality is modularized into components that are loaded by the application.

```mermaid
graph TD
    App["Application"]
    
    subgraph "Core Components"
        Conn["Connector Component"]
        Channel["Channel Component"]
        Session["Session Component"]
        Proxy["Proxy Component"]
        Remote["Remote Component"]
        Server["Server Component"]
        Monitor["Monitor Component"]
        Protobuf["Protobuf Component"]
    end
    
    App -->|"load()"| Conn
    App -->|"load()"| Channel
    App -->|"load()"| Session
    App -->|"load()"| Proxy
    App -->|"load()"| Remote
    App -->|"load()"| Server
    App -->|"load()"| Monitor
    App -->|"load()"| Protobuf
    
    Conn -->|"handles"| ClientConnection["Client Connections"]
    Channel -->|"manages"| PubSub["Message Broadcasting"]
    Session -->|"manages"| UserSessions["User Sessions"]
    
    Proxy -->|"communicates with"| Remote
    Proxy -->|"enables"| RPC["Remote Procedure Calls"]
    
    Server -->|"processes"| Requests["Client Requests"]
    Monitor -->|"provides"| SystemStatus["System Monitoring"]
    Protobuf -->|"handles"| MessageSerialization["Message Serialization"]
```

Sources: [lib/application.js:223-254](), [lib/pomelo.js:93-102]()

### 2.1 Component Loading

Components are loaded using the application's `load()` method. The framework auto-loads default components and allows custom components to be loaded as well.

```javascript
// Example of how components are loaded
app.load(pomelo.connector);
app.load('sessionService', sessionService, options);
```

Each component can have its own lifecycle methods like `start()`, `afterStart()`, and `stop()`.

Sources: [lib/application.js:223-254](), [lib/application.js:361-389]()

## 3. Request Processing Architecture

Pomelo uses a structured request processing flow that includes filter chains and handlers.

```mermaid
sequenceDiagram
    participant Client
    participant Connector as "Connector Component"
    participant Filters as "Filter Chain"
    participant Handler as "Handler (Frontend/Backend)"
    participant RPC as "RPC System (if needed)"

    Client->>Connector: Send Request
    Connector->>Filters: Process Global Before Filters
    Filters->>Filters: Process Before Filters
    
    alt Frontend Handler
        Filters->>Handler: Process Locally
        Handler-->>Filters: Response
    else Backend Handler
        Filters->>RPC: Forward Request
        RPC->>Handler: Process on Backend
        Handler-->>RPC: Response
        RPC-->>Filters: Forward Response
    end
    
    Filters->>Filters: Process After Filters
    Filters->>Filters: Process Global After Filters
    Filters-->>Connector: Final Response
    Connector-->>Client: Send Response
```

Sources: [lib/application.js:125-212]()

### 3.1 Filter Mechanism

Pomelo provides several types of filters:

| Filter Type | Method | Purpose |
|-------------|--------|---------|
| Before Filter | `before()` | Executes before handling a request |
| After Filter | `after()` | Executes after handling a request |
| Global Before Filter | `globalBefore()` | Executes before all requests |
| Global After Filter | `globalAfter()` | Executes after all requests |
| RPC Before Filter | `rpcBefore()` | Executes before RPC calls |
| RPC After Filter | `rpcAfter()` | Executes after RPC calls |

Multiple filters can be added to each type, creating a filter chain.

Sources: [lib/application.js:125-212]()

### 3.2 Route Mechanism

Routes determine which server handles a particular request. The application can define custom routing functions for each server type:

```javascript
// Example of defining a route
app.route('gameServer', function(session, msg, app, cb) {
  // Routing logic
  cb(null, serverId);
});
```

Sources: [lib/application.js:313-339]()

## 4. Application Lifecycle

The Pomelo application follows a defined lifecycle from initialization to shutdown.

```mermaid
stateDiagram-v2
    [*] --> STATE_INITED: "init(opts)"
    STATE_INITED --> STATE_START: "start()"
    STATE_START --> STATE_STARTED: "afterStart()"
    STATE_STARTED --> STATE_STOPED: "stop()"
    STATE_STOPED --> [*]

    note right of STATE_INITED
        App initialized
        Components not started
    end note

    note right of STATE_START
        Components starting
        Lifecycle callbacks running
    end note

    note right of STATE_STARTED
        Application fully running
        All components started
    end note

    note right of STATE_STOPED
        Components stopping
        Resources being released
    end note
```

Sources: [lib/application.js:30-33](), [lib/application.js:40-67](), [lib/application.js:361-422](), [lib/application.js:429-463]()

### 4.1 Initialization

The application is initialized using the `init()` method, which:
- Sets up default configuration
- Initializes internal data structures
- Prepares the application to load components

Sources: [lib/application.js:40-67](), [lib/pomelo.js:74-79]()

### 4.2 Starting

The application is started using the `start()` method, which:
- Loads default components
- Calls the `start()` method on all loaded components
- Executes lifecycle callback for `BEFORE_STARTUP`

Sources: [lib/application.js:361-389]()

### 4.3 After Starting

After starting, the application calls the `afterStart()` method, which:
- Calls the `afterStart()` method on all loaded components
- Executes lifecycle callback for `AFTER_STARTUP`
- Emits the `START_SERVER` event

Sources: [lib/application.js:397-422]()

### 4.4 Stopping

The application is stopped using the `stop()` method, which:
- Executes lifecycle callback for `BEFORE_SHUTDOWN`
- Calls the `stop()` method on all loaded components
- Optionally forces shutdown if required

Sources: [lib/application.js:429-463]()

## 5. Communication Architecture

Pomelo uses multiple communication patterns to handle different aspects of server interaction.

### 5.1 RPC Mechanism

Remote Procedure Call (RPC) is the primary communication mechanism between servers. It enables:
- Frontend to Backend communication
- Backend to Backend communication
- Remote method invocation

The RPC system consists of two main components:
- **Proxy Component**: Sends RPC requests to remote servers
- **Remote Component**: Receives and processes RPC requests

Sources: [lib/pomelo.js:119-123]()

### 5.2 Channel System

Channels enable message broadcasting to groups of users. They are particularly useful for:
- Chat systems
- Game area notifications
- Team/group communication

Sources: [lib/pomelo.js:93-102]()

### 5.3 Session Management

Sessions maintain the state of connected clients and allow:
- Authentication tracking
- Client information storage
- Connection management

Sources: [lib/pomelo.js:93-102]()

## 6. Connectors

Connectors handle client-server communication and protocol implementation. Pomelo provides several connector types:

| Connector | Description |
|-----------|-------------|
| `sioconnector` | Socket.IO based connector (WebSocket with fallbacks) |
| `hybridconnector` | Supports both WebSocket and TCP connections |
| `udpconnector` | UDP-based connector for faster but unreliable communication |
| `mqttconnector` | MQTT protocol-based connector |

Connectors handle:
- Connection establishment
- Protocol encoding/decoding
- Heartbeat and connection maintenance

Sources: [lib/pomelo.js:52-56]()

## 7. Scalability Model

Pomelo's architecture enables horizontal scalability through:

```mermaid
graph TD
    Client["Client Pool"] -->|"Connect"| FES["Frontend Server Cluster"]
    FES -->|"RPC"| BES["Backend Server Cluster"]
    
    subgraph "Load Balancing"
        LB["Route Functions"]
    end
    
    Client -->|"Request"| LB
    LB -->|"Direct To"| FES
    
    subgraph "Dynamic Scaling"
        MS["Master Server"]
        MS -->|"Add/Remove"| FES
        MS -->|"Add/Remove"| BES
        
        AddServer["addServers()"]
        RemoveServer["removeServers()"]
        
        MS -->|"Uses"| AddServer
        MS -->|"Uses"| RemoveServer
    end
```

Sources: [lib/application.js:850-903]()

### 7.1 Server Management

Servers can be dynamically added or removed at runtime:
- `addServers()`: Adds new servers to the cluster
- `removeServers()`: Removes servers from the cluster
- `replaceServers()`: Replaces the entire server configuration

This enables auto-scaling and maintenance without complete system shutdown.

Sources: [lib/application.js:850-935]()

### 7.2 Load Distribution

Load is distributed across servers using:
- Routing functions that determine which server handles a request
- Session distribution mechanisms
- Channel-based message broadcasting

Sources: [lib/application.js:313-339]()

## Conclusion

Pomelo's architecture is designed for scalability, flexibility, and performance. The separation of frontend and backend servers, component-based design, and comprehensive communication mechanisms make it well-suited for multiplayer games and real-time applications.

---

# Page: Key Components

# Key Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- History.md
- lib/application.js
- lib/pomelo.js
- lib/util/appUtil.js
- lib/util/constants.js
- package.json

</details>



This page introduces the major components of Pomelo and explains how they fit together within the framework. Pomelo uses a component-based architecture where different functional modules are loaded and managed by the application. This document outlines these key components, their responsibilities, and their interactions.

For information about the overall architecture, see [Architecture](#1.1). For details about how components are loaded and managed, see [Component System](#2.2).

## Component System Overview

Pomelo's component system allows modular development and organization of server functionality. Each component handles a specific aspect of the framework, such as client connections, session management, or remote procedure calls.

```mermaid
graph TD
    subgraph "Application"
        App["Application"] -->|"Loads"| Components["Components"]
        Components -->|"Has Lifecycle"| Lifecycle["start() / afterStart() / stop()"]
    end
    
    subgraph "Component Types"
        Components -->|"Server Types"| ServerComps["Server Components"]
        ServerComps -->|"Master"| Master["Master Component"]
        ServerComps -->|"Frontend"| Frontend["Frontend Components"]
        ServerComps -->|"Backend"| Backend["Backend Components"]
        ServerComps -->|"All"| All["Common Components"]
        
        Frontend -->|"Handles"| Connections["Connection Management"]
        Backend -->|"Handles"| Logic["Business Logic"]
        All -->|"Handles"| Common["Monitoring, RPC, etc."]
    end
    
    subgraph "Component Loading"
        App -->|"1. Default Components"| Default["Default Components"]
        App -->|"2. Custom Components"| Custom["Custom Components"]
        App -->|"3. Plugin Components"| Plugins["Plugin Components"]
    end
```

Sources: [lib/application.js:223-254](), [lib/util/appUtil.js:45-71](), [lib/pomelo.js:93-102]()

## Core Components

Pomelo consists of several core components that work together to provide a complete game server framework:

```mermaid
graph TB
    subgraph "Frontend Server Components"
        Connector["Connector Component"] -->|"Uses"| Connection["Connection Component"]
        Connector -->|"Creates"| Session["Session Component"]
        Session -->|"Uses"| Channel["Channel Component"]
        PushScheduler["Push Scheduler"]
    end
    
    subgraph "Backend Server Components"
        BackendSession["Backend Session Component"]
        BackendSession -->|"Uses"| Channel
    end
    
    subgraph "Common Components"
        Server["Server Component"] -->|"Handles"| Routes["Routes & Handlers"]
        Proxy["Proxy Component"] -->|"Sends RPC"| Remote["Remote Component"]
        Monitor["Monitor Component"]
    end
    
    subgraph "Master Server Components"
        Master["Master Component"] -->|"Manages"| Servers["Server Management"]
    end
```

Sources: [lib/util/appUtil.js:45-71](), [lib/pomelo.js:36-56]()

### Connector Component

The connector component handles client connections and message processing. Pomelo supports multiple connector implementations:

1. **Hybrid Connector**: Supports both WebSocket and TCP connections
2. **Socket.IO Connector**: Uses Socket.IO for client communication
3. **UDP Connector**: Provides UDP-based communication
4. **MQTT Connector**: Implements MQTT protocol for messaging

The connector handles message encoding/decoding, handshaking, and heartbeat mechanisms.

Sources: [lib/pomelo.js:52-56]()

### Session Component

The session component manages user sessions across the system:

```mermaid
flowchart LR
    subgraph "Frontend Server"
        SC["SessionComponent"]
        SC -->|"Creates"| FES["Frontend Sessions"]
        SC -->|"Binds"| UID["User IDs"]
    end
    
    subgraph "Backend Server"
        BSC["BackendSessionComponent"]
        BSC -->|"Creates"| BES["Backend Sessions"]
        BSC -->|"References"| FES
    end
    
    FES -->|"State Management"| SessionData["Session Data"]
    BES -->|"Remote Access"| SessionData
```

The Session component manages client session information, including:
- Unique session identifiers
- User binding (associating users with sessions)
- Session properties and storage
- Session closing and cleanup

Sources: [lib/util/appUtil.js:58](), [lib/util/appUtil.js:66]()

### Channel Component

The channel component provides message broadcasting capabilities:

```mermaid
flowchart TD
    subgraph "ChannelService"
        CS["ChannelService"]
        CS -->|"Creates"| Channels["Channels"]
        Channels -->|"Contains"| Groups["Channel Groups"]
        Groups -->|"Contains"| Sessions["User Sessions"]
    end
    
    CS -->|"push()"| SingleUser["Single User Message"]
    CS -->|"pushMessage()"| ChannelUsers["Channel Users Message"]
    CS -->|"broadcast()"| AllUsers["All Users Message"]
```

Channels are used for message broadcasting to groups of users. They provide methods for:
- Creating channels
- Adding users to channels
- Removing users from channels
- Pushing messages to channels
- Broadcasting messages to all users

Sources: [lib/util/appUtil.js:67]()

### RPC Components

The RPC components facilitate communication between servers:

```mermaid
flowchart LR
    subgraph "Server A"
        PC["ProxyComponent"]
        PC -->|"Forward Request"| Filters["RPC Filters"]
    end
    
    subgraph "Server B"
        RC["RemoteComponent"]
        RC -->|"Process Request"| Handlers["Remote Handlers"]
    end
    
    Filters -->|"RPC Call"| RC
    Handlers -->|"Return Result"| PC
```

The RPC system includes:
- **Proxy Component**: Client-side of RPC, making requests to remote servers
- **Remote Component**: Server-side of RPC, handling incoming requests
- **RPC Filters**: Pre/post-processing for RPC calls

Sources: [lib/util/appUtil.js:51-53](), [lib/pomelo.js:115-123]()

### Server Component

The server component manages request handling and routing:

```mermaid
flowchart TD
    SC["ServerComponent"]
    SC -->|"Loads"| Handlers["Handlers"]
    SC -->|"Applies"| Filters["Filters"]
    SC -->|"Routes"| Routes["Routes"]
    
    subgraph "Request Flow"
        Request["Client Request"] -->|"1. Before Filter"| BeforeFilter["Before Filters"]
        BeforeFilter -->|"2. Handler"| Handler["Handler Process"]
        Handler -->|"3. After Filter"| AfterFilter["After Filters"]
        AfterFilter -->|"4. Response"| Response["Client Response"]
    end
```

The server component:
- Loads handlers from app/servers/{serverType}/handler directory
- Applies filters to requests
- Processes client requests through appropriate handlers
- Returns responses to clients

Sources: [lib/util/appUtil.js:68]()

### Monitor Component

The monitor component provides monitoring and administration capabilities:

```mermaid
flowchart TD
    MC["MonitorComponent"]
    MC -->|"Collects"| ServerInfo["Server Information"]
    MC -->|"Reports to"| Admin["Admin Console"]
    MC -->|"Monitors"| Performance["Performance Metrics"]
    MC -->|"Logs"| Events["Server Events"]
```

The monitor component:
- Collects server performance metrics
- Provides server status information
- Integrates with the admin console
- Enables remote administration

Sources: [lib/util/appUtil.js:70]()

## Component Relationships and Flow

The following diagram shows how components interact during request processing:

```mermaid
sequenceDiagram
    participant Client
    participant Connector as "Connector Component"
    participant SessionService as "Session Component"
    participant ServerComponent as "Server Component"
    participant ChannelService as "Channel Component"
    participant ProxyComponent as "Proxy Component"
    participant RemoteComponent as "Remote Component (Backend)"
    
    Client->>Connector: Connect
    Connector->>SessionService: Create Session
    
    Client->>Connector: Send Request
    Connector->>ServerComponent: Process Request
    
    alt Local Processing
        ServerComponent->>ServerComponent: Handle Request
    else Remote Processing
        ServerComponent->>ProxyComponent: Forward to Backend
        ProxyComponent->>RemoteComponent: RPC Call
        RemoteComponent->>RemoteComponent: Process Request
        RemoteComponent-->>ProxyComponent: Return Result
        ProxyComponent-->>ServerComponent: Return Result
    end
    
    ServerComponent-->>Connector: Return Response
    
    alt Broadcast Response
        ServerComponent->>ChannelService: Push to Channel
        ChannelService->>Connector: Push Messages
        Connector->>Client: Send to Multiple Clients
    else Direct Response
        Connector->>Client: Send Response
    end
```

Sources: [lib/pomelo.js:35-56](), [lib/util/appUtil.js:45-71]()

## Component Lifecycle

Components in Pomelo follow a standard lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Loaded: app.load()
    Loaded --> Started: start()
    Started --> AfterStarted: afterStart()
    AfterStarted --> Running
    Running --> Stopping: stop()
    Stopping --> [*]
    
    note right of Loaded
        Component registered in app.components
    end note
    
    note right of Started
        Component initialized and started
    end note
    
    note right of AfterStarted
        Post-start operations completed
    end note
```

When an application starts, it:
1. Loads default components based on server type
2. Calls `start()` on each component
3. Calls `afterStart()` on each component
4. When stopping, calls `stop()` on each component

Sources: [lib/application.js:361-422](), [lib/util/appUtil.js:106-125]()

## Default Component Loading Logic

Pomelo automatically loads different components based on the server type:

| Server Type | Components Loaded |
|-------------|-------------------|
| Master      | Master, Monitor |
| Frontend    | Proxy, Remote, Connection, Connector, Session, PushScheduler, BackendSession, Channel, Server, Monitor |
| Backend     | Proxy, Remote, BackendSession, Channel, Server, Monitor |

Sources: [lib/util/appUtil.js:45-71]()

## Component Communication

Components communicate through various mechanisms:

1. **Direct Method Calls**: Components can directly call methods on other components
2. **Event System**: Components can emit and listen for application events
3. **RPC System**: Components on different servers communicate via the RPC system
4. **Channel System**: Components broadcast messages to groups of users via channels

This modular design allows Pomelo to be highly extensible while maintaining separation of concerns.

Sources: [lib/application.js:47](), [lib/pomelo.js:32]()

---

# Page: Application Lifecycle

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- History.md
- lib/application.js
- lib/pomelo.js
- lib/util/appUtil.js
- lib/util/constants.js
- package.json

</details>



This page documents the lifecycle of a Pomelo application, focusing on how an application is created, initialized, configured, started, and stopped. It explains the various states an application goes through and the operations that occur at each stage.

For information about configuration specifics, see [Configuration](#2.1). For details about the component system, see [Component System](#2.2).

## Overview

The Pomelo application lifecycle defines the sequence of states and operations that occur during an application's existence. Understanding this lifecycle is essential for proper application initialization, configuration, and graceful shutdown.

```mermaid
stateDiagram-v2
    [*] --> "Created": "new Application()"
    "Created" --> "Initialized": "init(opts)"
    "Initialized" --> "Starting": "start()"
    "Starting" --> "Started": "afterStart()"
    "Started" --> "Running"
    
    "Running" --> "Stopping": "stop()"
    "Stopping" --> "Stopped": "Components stopped"
    "Stopped" --> [*]
    
    note right of "Initialized"
        - Load configurations
        - Set up environment
    end note
    
    note right of "Starting"
        - Load components
        - Start components
    end note
    
    note right of "Started"
        - Execute afterStart callbacks
        - Emit start events
    end note
```

Sources: [lib/application.js:29-33](), [lib/application.js:361-389](), [lib/application.js:397-422](), [lib/application.js:429-463]()

## Application Creation

Creating a Pomelo application is the first step in the lifecycle. This is done using the `createApp()` method.

```javascript
const pomelo = require('pomelo');
const app = pomelo.createApp();
```

Internally, the `createApp()` method initializes the application by calling the `init()` method on the application object.

Sources: [lib/pomelo.js:74-79]()

## Application Initialization

When an application is initialized, the following operations occur:

1. Initialize data structures for components and settings
2. Set up the event emitter for application events
3. Initialize server information
4. Apply default configuration

After initialization, the application enters the `STATE_INITED` state.

```mermaid
graph TD
    A["createApp(opts)"] --> B["app.init(opts)"]
    B --> C["Initialize data structures"]
    C --> D["Set up event emitter"]
    D --> E["Initialize server info"]
    E --> F["appUtil.defaultConfiguration()"]
    F --> G["app.state = STATE_INITED"]
    
    subgraph "defaultConfiguration"
        F1["Parse command line args"] --> F2["Setup environment"]
        F2 --> F3["Load master config"]
        F3 --> F4["Load servers config"]
        F4 --> F5["Process command args"]
        F5 --> F6["Configure logger"]
        F6 --> F7["Load lifecycle callbacks"]
    end
    
    F --> F1
```

Sources: [lib/application.js:40-67](), [lib/util/appUtil.js:13-21]()

## Application Configuration

After initialization, the application can be configured using various methods:

- `app.set(key, value)` - Set a configuration value
- `app.get(key)` - Get a configuration value
- `app.configure(env, type, callback)` - Configure for specific environments and server types
- `app.loadConfig(key, path)` - Load configuration from a file
- `app.loadConfigBaseApp(key, path, reload)` - Load configuration with environment support

The `configure()` method is particularly useful for setting up environment-specific configuration:

```javascript
app.configure('development', function() {
  // Configuration for development environment
});

app.configure('production', 'connector', function() {
  // Configuration for connector servers in production
});
```

Sources: [lib/application.js:484-493](), [lib/application.js:502-504](), [lib/application.js:576-594](), [lib/application.js:304-311](), [lib/application.js:265-294]()

## Starting the Application

Starting a Pomelo application is done by calling the `start()` method, which triggers a series of operations:

1. Record the start time
2. Start servers by type (if needed)
3. Load default components
4. Execute the `beforeStartup` lifecycle callback (if defined)
5. Start all loaded components
6. Change state to `STATE_START`
7. Call `afterStart()` method

```mermaid
sequenceDiagram
    participant App as "Application"
    participant AppUtil as "appUtil"
    participant Components as "Components"
    participant Lifecycle as "Lifecycle Callbacks"
    
    App->>App: "start(cb)"
    App->>App: "this.startTime = Date.now()"
    App->>AppUtil: "startByType(app, function)"
    AppUtil-->>App: "Servers started if needed"
    App->>AppUtil: "loadDefaultComponents(app)"
    AppUtil-->>App: "Default components loaded"
    
    opt beforeStartup callback exists
        App->>Lifecycle: "beforeStartup(app, startUp)"
        Lifecycle-->>App: "Execute callback"
    end
    
    App->>AppUtil: "optComponents(loaded, 'start', function)"
    AppUtil->>Components: "Execute start() on each component"
    Components-->>AppUtil: "Components started"
    AppUtil-->>App: "All components started"
    
    App->>App: "state = STATE_START"
    App->>App: "afterStart(cb)"
```

Sources: [lib/application.js:361-389](), [lib/util/appUtil.js:26-40](), [lib/util/appUtil.js:45-71]()

## After Start

The `afterStart()` method completes the startup process:

1. Execute `afterStart()` on all loaded components
2. Change state to `STATE_STARTED`
3. Execute the `afterStartup` lifecycle callback (if defined)
4. Calculate and log the startup time
5. Emit the `START_SERVER` event

Sources: [lib/application.js:397-422]()

## Component Loading

Components are loaded using the `app.load()` method. Pomelo automatically loads default components based on the server type:

- Master server: `master` component
- All other servers: `proxy`, `remote` (if port exists), `backendSession`, `channel`, `server`, `monitor`
- Frontend servers additionally: `connection`, `connector`, `session`, `pushScheduler`

```mermaid
graph TD
    subgraph "Application"
        App["app.load(component, opts)"] --> Loaded["this.loaded.push(component)"]
        App --> Named["this.components[name] = component"]
    end
    
    subgraph "Component Types"
        Master["Master Component"] 
        Proxy["Proxy Component"]
        Remote["Remote Component"]
        Connection["Connection Component"]
        Connector["Connector Component"]
        Session["Session Component"]
        PushScheduler["Push Scheduler Component"]
        BackendSession["Backend Session Component"]
        Channel["Channel Component"]
        Server["Server Component"]
        Monitor["Monitor Component"]
    end
    
    subgraph "Component Loading Logic"
        LoadDefault["appUtil.loadDefaultComponents()"]
        IsMaster{"if serverType === 'master'"}
        HasPort{"if server has port"}
        IsFrontend{"if app.isFrontend()"}
        
        LoadDefault --> IsMaster
        IsMaster -- "Yes" --> Master
        IsMaster -- "No" --> Proxy
        IsMaster -- "No" --> HasPort
        HasPort -- "Yes" --> Remote
        IsMaster -- "No" --> IsFrontend
        IsFrontend -- "Yes" --> Connection
        IsFrontend -- "Yes" --> Connector
        IsFrontend -- "Yes" --> Session
        IsFrontend -- "Yes" --> PushScheduler
        IsMaster -- "No" --> BackendSession
        IsMaster -- "No" --> Channel
        IsMaster -- "No" --> Server
        LoadDefault --> Monitor
    end
```

Sources: [lib/application.js:223-254](), [lib/util/appUtil.js:45-71]()

## Stopping the Application

Stopping a Pomelo application is done by calling the `stop()` method, which:

1. Changes state to `STATE_STOPED`
2. Sets a timer to force exit if graceful shutdown takes too long
3. Executes the `beforeShutdown` lifecycle callback (if defined)
4. Stops all loaded components in reverse order
5. Clears the shutdown timer
6. Forces exit if required

```mermaid
sequenceDiagram
    participant App as "Application"
    participant AppUtil as "appUtil"
    participant Components as "Components"
    participant Lifecycle as "Lifecycle Callbacks"
    
    App->>App: "stop(force)"
    App->>App: "state = STATE_STOPED"
    App->>App: "Set stopTimer (3 seconds)"
    
    opt beforeShutdown callback exists
        App->>Lifecycle: "beforeShutdown(app, shutDown, cancelTimer)"
        Lifecycle-->>App: "Execute callback"
    else if beforeStopHook exists
        App->>App: "Execute beforeStopHook"
    else 
        App->>App: "Execute shutDown()"
    end
    
    App->>AppUtil: "stopComps(loaded, 0, force, function)"
    AppUtil->>Components: "Execute stop() on each component"
    Components-->>AppUtil: "Components stopped"
    AppUtil-->>App: "All components stopped"
    
    App->>App: "cancelShutDownTimer()"
    
    opt force is true
        App->>App: "process.exit(0)"
    end
```

Sources: [lib/application.js:429-463](), [lib/util/appUtil.js:81-95]()

## Lifecycle Callbacks

Pomelo provides a mechanism for executing custom code at specific points in the application lifecycle. These callbacks are defined in a `lifecycle.js` file in the server directory.

```javascript
// app/servers/[serverType]/lifecycle.js
module.exports = {
  beforeStartup: function(app, cb) {
    // Called before components are started
    // Do initialization work here
    cb();
  },
  afterStartup: function(app, cb) {
    // Called after components are started
    // Setup is complete, app is ready to serve
    cb();
  },
  beforeShutdown: function(app, shutDown, cancelShutDownTimer) {
    // Called before components are stopped
    // Do cleanup work here
    shutDown();
  }
};
```

These callbacks are loaded during application initialization and stored in the `lifecycleCbs` object of the application.

Sources: [lib/util/constants.js:87-92](), [lib/util/appUtil.js:249-262](), [lib/application.js:382-387](), [lib/application.js:403-417](), [lib/application.js:455-457]()

## Component Lifecycle Methods

Components in Pomelo have their own lifecycle methods that are called during the application lifecycle:

- `start(cb)` - Called when the application starts
- `afterStart(cb)` - Called after all components have started
- `stop(force, cb)` - Called when the application stops

When implementing a custom component, you should provide these methods to ensure proper initialization and cleanup:

```javascript
module.exports = function(app, opts) {
  return new MyComponent(app, opts);
};

var MyComponent = function(app, opts) {
  this.app = app;
  this.opts = opts;
};

MyComponent.prototype.start = function(cb) {
  // Initialize component
  cb();
};

MyComponent.prototype.afterStart = function(cb) {
  // Do post-initialization work
  cb();
};

MyComponent.prototype.stop = function(force, cb) {
  // Clean up resources
  cb();
};
```

Sources: [lib/util/appUtil.js:106-125](), [lib/util/appUtil.js:81-95]()

## Application Lifecycle State Transitions

The application state transitions through clearly defined states:

| State | Value | Description |
|-------|-------|-------------|
| `STATE_INITED` | 1 | Application has been initialized |
| `STATE_START` | 2 | Application has started components |
| `STATE_STARTED` | 3 | Application has completed afterStart |
| `STATE_STOPED` | 4 | Application has been stopped |

These states help ensure that operations occur in the correct sequence and prevent operations from being performed when the application is in an inappropriate state.

Sources: [lib/application.js:29-33]()

## Error Handling During Lifecycle

Errors during the lifecycle are properly propagated to callbacks:

- Errors during `start()` prevent calling `afterStart()`
- Errors during component operations are logged and passed to callbacks
- During shutdown, errors from components are ignored to ensure all components are stopped

Sources: [lib/application.js:372-378](), [lib/util/appUtil.js:115-122](), [lib/util/appUtil.js:90]()

## Example: Complete Application Lifecycle

Below is an example illustrating a complete Pomelo application lifecycle:

```javascript
// Create and configure application
const pomelo = require('pomelo');
const app = pomelo.createApp();

app.configure('development', function() {
  // Configuration for development
});

// Start the application
app.start(function(err) {
  if (err) {
    console.error('Failed to start application:', err);
    return;
  }
  console.log('Application started successfully');
  
  // Application is now running...
  
  // Later, gracefully stop the application
  process.on('SIGINT', function() {
    app.stop();
  });
});
```

## Conclusion

The Pomelo application lifecycle provides a structured approach to application initialization, configuration, startup, and shutdown. By understanding this lifecycle, developers can properly set up their applications, handle resources correctly, and ensure graceful shutdown when needed.

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .jshintrc
- coverage/blanket.js
- index.js
- lib/application.js
- lib/util/appUtil.js
- lib/util/constants.js

</details>



This page documents the configuration system in Pomelo, covering how to configure a Pomelo application through various methods and files. Configuration in Pomelo is flexible and supports different environments, server types, and component settings.

## Overview of Pomelo Configuration

Pomelo provides multiple ways to configure your application:

1. **Settings API** - Direct manipulation through code using set/get methods
2. **Configuration Files** - JSON files for various aspects of the system
3. **Environment-based Configuration** - Different settings for development, production, etc.
4. **Command-line Arguments** - Runtime configuration through command-line parameters

The configuration system is initialized during application startup and provides the foundation for all components and servers in the Pomelo ecosystem.

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        Files["Configuration Files"]
        Settings["Settings API"]
        Env["Environment Variables"]
        CmdArgs["Command-line Arguments"]
    end

    subgraph "Application"
        App["Application Instance"]
        Settings --> App
        Files --> App
        Env --> App
        CmdArgs --> App
        
        App --> Components["Load Components"]
        App --> Servers["Configure Servers"]
        App --> Logger["Setup Logger"]
    end
```

Sources: [lib/application.js:40-67](), [lib/util/appUtil.js:13-21]()

## Configuration Methods

### Settings API

Pomelo's core configuration is managed through a simple key-value store accessible via the `set` and `get` methods:

```javascript
// Set a configuration value
app.set('key', 'value');

// Get a configuration value
app.get('key');  // returns 'value'

// Attach the setting to the application instance
app.set('key', 'value', true);  // Now app.key is also 'value'
```

The settings API also provides convenience methods for boolean settings:

| Method | Description |
|--------|-------------|
| `app.enable(setting)` | Sets the setting to `true` |
| `app.disable(setting)` | Sets the setting to `false` |
| `app.enabled(setting)` | Checks if setting is `true` |
| `app.disabled(setting)` | Checks if setting is `false` |

Sources: [lib/application.js:484-547]()

### Loading Configuration Files

Pomelo provides methods to load configuration from JSON files:

```mermaid
flowchart LR
    subgraph "Configuration Files"
        Master["master.json"]
        Servers["servers.json"]
        Protos["clientProtos.json\nserverProtos.json"]
        Log["log4js.json"]
        Crons["crons.json"]
    end
    
    subgraph "Loading Methods"
        LoadConfig["loadConfig()"]
        LoadConfigBaseApp["loadConfigBaseApp()"]
    end
    
    subgraph "Application Settings"
        Settings["app.settings"]
    end
    
    Master --> LoadConfigBaseApp
    Servers --> LoadConfigBaseApp
    Protos --> LoadConfig
    Log --> LoadConfig
    Crons --> LoadConfig
    
    LoadConfigBaseApp --> Settings
    LoadConfig --> Settings
```

The two main methods for loading configuration files are:

1. **loadConfigBaseApp** - Loads configuration from either:
   - A path relative to the application base directory
   - An environment-specific path (e.g., `/config/development/servers.json`)

2. **loadConfig** - Simpler method that loads configuration directly from a path

The `loadConfigBaseApp` method supports automatic reloading of configuration when files change by setting the reload parameter to `true`.

Sources: [lib/application.js:255-311]()

### Environment-specific Configuration

The `configure` method allows you to specify configurations for specific environments and server types:

```javascript
// Configuration for all environments and server types
app.configure(function() {
  app.set('some-setting', 'default-value');
});

// Configuration only for development environment
app.configure('development', function() {
  app.set('some-setting', 'development-value');
});

// Configuration for connector servers in production
app.configure('production', 'connector', function() {
  app.set('some-setting', 'production-connector-value');
});
```

Sources: [lib/application.js:576-594]()

## Configuration File Structure

Pomelo expects configuration files to be located in the `/config` directory of your application:

```mermaid
graph TD
    subgraph "Application Directory"
        Config["config/"]
        Dev["config/development/"]
        Prod["config/production/"]
        
        Config --> Master["master.json"]
        Config --> Servers["servers.json"]
        Config --> LogConfig["log4js.json"]
        Config --> ClientProtos["clientProtos.json"]
        Config --> ServerProtos["serverProtos.json"]
        Config --> Crons["crons.json"]
        
        Config --> Dev
        Config --> Prod
        
        Dev --> DevServers["servers.json"]
        Dev --> DevLog["log4js.json"]
        Prod --> ProdServers["servers.json"]
        Prod --> ProdLog["log4js.json"]
    end
```

The environment-specific configurations in subdirectories (development, production) override the default ones when that environment is active.

Sources: [lib/util/constants.js:17-28](), [lib/application.js:255-294]()

### Key Configuration Files

#### servers.json

Defines all server instances in your Pomelo application:

```javascript
{
  "connector": [
    {"id": "connector-1", "host": "127.0.0.1", "port": 3150, "clientPort": 3010, "frontend": true},
    {"id": "connector-2", "host": "127.0.0.1", "port": 3151, "clientPort": 3011, "frontend": true}
  ],
  "chat": [
    {"id": "chat-1", "host": "127.0.0.1", "port": 4150, "frontend": false},
    {"id": "chat-2", "host": "127.0.0.1", "port": 4151, "frontend": false}
  ]
}
```

This file is loaded during initialization and the servers are accessible via `app.getServers()`, `app.getServersByType()`, etc.

Sources: [lib/util/appUtil.js:130-150](), [lib/application.js:749-805]()

#### master.json

Configures the master server:

```javascript
{
  "id": "master-server-1",
  "host": "127.0.0.1",
  "port": 3005
}
```

Sources: [lib/util/appUtil.js:155-158]()

#### log4js.json

Configures the logging system:

```javascript
{
  "appenders": [
    {"type": "console"},
    {"type": "file", "filename": "./logs/pomelo.log"}
  ]
}
```

Sources: [lib/application.js:102-116](), [lib/util/appUtil.js:199-213]()

## Default Configuration

When a Pomelo application is initialized, it applies a series of default configurations through the `defaultConfiguration` function:

```mermaid
flowchart TD
    Init["Application Initialization"] --> ParseArgs["Parse Command Line Arguments"]
    ParseArgs --> SetupEnv["Setup Environment"]
    SetupEnv --> LoadMaster["Load Master Configuration"]
    LoadMaster --> LoadServers["Load Servers Configuration"]
    LoadServers --> ProcessArgs["Process Command Line Arguments"]
    ProcessArgs --> ConfigLogger["Configure Logger"]
    ConfigLogger --> LoadLifecycle["Load Lifecycle Scripts"]
```

The default configuration process:

1. **Parse command line arguments** - Extract parameters passed when starting the application
2. **Setup environment** - Set development/production based on NODE_ENV or arguments
3. **Load master configuration** - From master.json
4. **Load servers configuration** - From servers.json
5. **Process command line arguments** - Overrides for server ID, type, etc.
6. **Configure logger** - Set up logging based on log4js.json
7. **Load lifecycle scripts** - For custom application lifecycle hooks

Sources: [lib/util/appUtil.js:13-262]()

## Component Configuration

Pomelo components can also be configured through settings. When loading default components, Pomelo looks for specific configuration keys:

| Component | Configuration Key |
|-----------|------------------|
| master | masterConfig |
| proxy | proxyConfig |
| remote | remoteConfig |
| connection | connectionConfig |
| connector | connectorConfig |
| session | sessionConfig |
| pushScheduler | pushSchedulerConfig |
| backendSession | backendSessionConfig |
| channel | channelConfig |
| server | serverConfig |
| monitor | monitorConfig |

These configurations are passed to components when they're loaded:

```javascript
app.load(pomelo.connector, app.get('connectorConfig'));
```

Sources: [lib/util/appUtil.js:45-71]()

## Configuration Best Practices

1. **Use environment-specific configurations** for settings that vary between development and production
2. **Leverage the automatic reloading feature** for configuration files during development:
   ```javascript
   app.loadConfigBaseApp('servers', 'config/servers.json', true);
   ```
3. **Keep sensitive information in environment variables** rather than configuration files
4. **Use environment-specific directories** for cleaner configuration organization

## Example: Complete Configuration Setup

Here's a typical configuration setup for a Pomelo application:

```javascript
module.exports.configure = function(app, opts) {
  // Basic settings
  app.set('name', 'MyGameServer');
  
  // Load configuration files
  app.loadConfigBaseApp('servers', 'config/servers.json');
  app.loadConfigBaseApp('master', 'config/master.json');
  app.loadConfig('serverProtos', 'config/serverProtos.json');
  app.loadConfig('clientProtos', 'config/clientProtos.json');
  
  // Environment-specific configuration
  app.configure('development', function() {
    app.set('connectorConfig', {
      connector: pomelo.connectors.hybridconnector,
      heartbeat: 30,
      useDict: true,
      useProtobuf: true
    });
  });
  
  app.configure('production', function() {
    app.set('connectorConfig', {
      connector: pomelo.connectors.hybridconnector,
      heartbeat: 15,
      useDict: true,
      useProtobuf: true
    });
    
    // Production-only logging configuration
    app.set('logLevel', 'ERROR');
  });
  
  // Server type specific configuration
  app.configure('development', 'connector', function() {
    app.set('connectionConfig', {
      maxConnections: 1000
    });
  });
};
```

Sources: [lib/application.js:550-594](), [lib/util/appUtil.js:45-71]()

## Related Topics

For more information about components that use configuration, see:
- [Component System](#2.2) - Details on how components are loaded and configured
- [Server Management](#3) - How server configurations affect server behavior
- [Application Lifecycle](#2) - How configuration affects the application lifecycle phases

---

# Page: Component System

# Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/application.js
- lib/master/watchdog.js
- lib/modules/masterwatcher.js
- lib/modules/monitorwatcher.js
- lib/util/appUtil.js
- lib/util/constants.js
- lib/util/moduleUtil.js

</details>



The Component System is a core architectural feature of Pomelo that enables modularity, extensibility, and separation of concerns. This page documents how components are loaded, managed, and integrated into a Pomelo application's lifecycle.

For information about the overall application lifecycle, see [Application Lifecycle](#2).

## Overview

Pomelo's Component System allows the framework to dynamically load and manage functional modules that implement specific aspects of server functionality. Components follow a consistent lifecycle pattern and can be either built-in or custom-developed.

```mermaid
graph TD
    subgraph "Application"
        A["Application"] -->|"loads"| C["Components Collection"]
        C -->|"contains"| DC["Default Components"]
        C -->|"contains"| CC["Custom Components"]
        C -->|"contains"| PC["Plugin Components"]
        
        DC -->|"examples"| D1["connector"]
        DC -->|"examples"| D2["session"]
        DC -->|"examples"| D3["server"]
        DC -->|"examples"| D4["channel"]
        
        A -->|"manages lifecycle"| LC["Component Lifecycle"]
        LC -->|"calls"| L1["start()"]
        LC -->|"calls"| L2["afterStart()"]
        LC -->|"calls"| L3["stop()"]
    end
```

Sources: [lib/application.js:40-67]()(initialization), [lib/application.js:213-254]()(loading components), [lib/util/appUtil.js:45-71]()(default components)

## Component Structure

A component in Pomelo is an object or a factory function that returns an object. Each component:

- May have a name for identification and retrieval
- Should implement specific lifecycle methods
- Can access the application instance
- May provide services to other components

Components are stored in two data structures within the Application object:
- `loaded`: An array containing all loaded components
- `components`: An object mapping component names to their instances

```mermaid
classDiagram
    class Application {
        -Array loaded
        -Object components
        +load(name, component, opts)
        +get(name)
    }
    
    class Component {
        +start(cb)
        +afterStart(cb)
        +stop(force, cb)
    }
    
    Application "1" --> "*" Component: loads
```

Sources: [lib/application.js:213-254]()(load method), [lib/application.js:40-67]()(initialization of collections)

## Component Loading

Components can be loaded using the `app.load()` method. There are multiple ways to load components:

### Direct Loading

```javascript
// Load by providing name and component
app.load('myComponent', componentObject);

// Load by providing component with name property
app.load(componentObject);

// Load using factory function
app.load('myComponent', function(app, opts) {
  return componentObject;
}, options);
```

### Plugin Loading

Plugins provide a way to package multiple components together:

```javascript
app.use(plugin, opts);
```

This method scans the plugin's components directory and loads each component automatically.

Sources: [lib/application.js:213-254]()(load method), [lib/application.js:631-686]()(use method for plugins)

## Component Lifecycle

Components in Pomelo follow a specific lifecycle managed by the application:

```mermaid
sequenceDiagram
    participant App as Application
    participant Comp as Component
    
    Note over App,Comp: Application Start Phase
    App->>Comp: start(callback)
    Comp-->>App: callback()
    
    Note over App,Comp: After Start Phase  
    App->>Comp: afterStart(callback)
    Comp-->>App: callback()
    
    Note over App,Comp: Running Phase
    
    Note over App,Comp: Shutdown Phase
    App->>Comp: stop(force, callback)
    Comp-->>App: callback()
```

The lifecycle methods are:

1. **start(callback)** - Called when the application starts, used for initialization
2. **afterStart(callback)** - Called after all components have been started
3. **stop(force, callback)** - Called when the application is shutting down

Components are started and stopped in sequence. If any component returns an error during startup, the process is halted.

Sources: [lib/application.js:361-389]()(application start), [lib/application.js:396-422]()(afterStart), [lib/application.js:429-463]()(stop), [lib/util/appUtil.js:81-95]()(stopping components), [lib/util/appUtil.js:106-125]()(executing component operations)

## Default Components

Pomelo automatically loads different sets of default components based on the server type:

### Master Server Components
- master
- monitor

### Frontend Server Components
- proxy
- remote (if port is defined)
- connection
- connector
- session
- pushScheduler
- backendSession
- channel
- server
- monitor

### Backend Server Components
- proxy
- remote (if port is defined)
- backendSession
- channel
- server
- monitor

This table summarizes which components are loaded for each server type:

| Component | Master | Frontend | Backend |
|-----------|--------|----------|---------|
| master | ✓ | | |
| proxy | | ✓ | ✓ |
| remote | | ✓* | ✓* |
| connection | | ✓ | |
| connector | | ✓ | |
| session | | ✓ | |
| pushScheduler | | ✓ | |
| backendSession | | ✓ | ✓ |
| channel | | ✓ | ✓ |
| server | | ✓ | ✓ |
| monitor | ✓ | ✓ | ✓ |

*Loaded only if server has port defined

Sources: [lib/util/appUtil.js:45-71]()(loadDefaultComponents)

## Creating Custom Components

To create a custom component, implement an object with the appropriate lifecycle methods:

```javascript
// Example custom component
var MyComponent = function(app, opts) {
  this.app = app;
  this.options = opts;
};

MyComponent.prototype.name = 'myComponent';  // Optional name

MyComponent.prototype.start = function(cb) {
  // Initialization logic
  cb();
};

MyComponent.prototype.afterStart = function(cb) {
  // Post-initialization logic
  cb();
};

MyComponent.prototype.stop = function(force, cb) {
  // Cleanup logic
  cb();
};

// Load component into application
app.load(MyComponent, {/* options */});
```

Components can be loaded individually or packaged as plugins.

Sources: [lib/application.js:213-254]()(load method)

## Plugin System

Plugins provide a way to package multiple components together and load them as a unit. A plugin is an object with:

- `components`: Path to the directory containing component files
- `events` (optional): Path to the directory containing event handlers

```mermaid
graph TD
    subgraph "Plugin Structure"
        P["Plugin"] -->|"defines path to"| CD["components/"]
        P -->|"optional path to"| ED["events/"]
        
        CD -->|"contains"| C1["component1.js"]
        CD -->|"contains"| C2["component2.js"]
        CD -->|"contains"| C3["component3.js"]
        
        ED -->|"contains"| E1["event1.js"]
        ED -->|"contains"| E2["event2.js"]
    end
    
    A["Application"] -->|"app.use()"| P
```

When a plugin is loaded with `app.use()`, Pomelo:
1. Iterates through each .js file in the components directory
2. Loads each as a component
3. Optionally loads event handlers from the events directory

Plugins can be used to distribute reusable functionality across multiple Pomelo applications.

Sources: [lib/application.js:631-686]()(use method)

## Component Execution Flow

When an application starts, components are processed in the following order:

```mermaid
flowchart TD
    A["app.start()"] --> B["Load default components"]
    B --> C["Execute beforeStartup lifecycle callback (if defined)"]
    C --> D["Start all components in sequence"]
    D --> E["Execute afterStart for application"]
    E --> F["Execute afterStart for all components in sequence"]
    F --> G["Execute afterStartup lifecycle callback (if defined)"]
    G --> H["Emit START_SERVER event"]
```

During shutdown, the reverse happens:

```mermaid
flowchart TD
    A["app.stop()"] --> B["Execute beforeShutdown lifecycle callback (if defined)"]
    B --> C["Stop all components in sequence"]
```

Sources: [lib/application.js:361-389]()(start), [lib/application.js:396-422]()(afterStart), [lib/application.js:429-463]()(stop), [lib/util/appUtil.js:106-125]()(component operations)

## Component Access and Communication

Components can be accessed through the application instance:

```javascript
// Get component by name
var component = app.components['componentName'];

// Access in another component
var MyComponent = function(app) {
  this.app = app;
  var otherComponent = app.components['otherComponent'];
  // interact with otherComponent
};
```

This approach enables components to collaborate and provide services to each other.

Sources: [lib/application.js:213-254]()(load method)

## Admin Modules vs Components

It's important to distinguish between components and admin modules:

| Feature | Components | Admin Modules |
|---------|------------|--------------|
| Purpose | Core server functionality | Monitoring and administration |
| Loading | `app.load()` | `app.registerAdmin()` |
| Storage | `app.loaded`, `app.components` | `app.get(Constants.KEYWORDS.MODULE)` |
| Usage | Server operations | Admin console functionality |

Admin modules are a specific type of extension point focused on monitoring and administration features.

Sources: [lib/application.js:595-628]()(registerAdmin), [lib/util/moduleUtil.js:13-45]()(loadModules)

## Conclusion

The Component System is one of Pomelo's core architectural features, enabling modularity and extensibility. By understanding how components are loaded, managed, and how they interact with the application lifecycle, developers can effectively extend and customize Pomelo for their specific needs.

For more information about specific built-in components, see [Key Components](#1.2).

---

# Page: Server Management

# Server Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bin/pomelo
- lib/components/monitor.js
- lib/master/master.js
- lib/master/starter.js
- lib/modules/console.js
- lib/monitor/monitor.js

</details>



This page provides an overview of how servers are managed within a Pomelo application. It covers the architecture of the server management system, the roles of different components, and how they interact to manage server processes. For more detailed information on specific topics, see the related pages:

- For details on the master server, see [Master Server](#3.1)
- For information about server lifecycle, see [Server Lifecycle](#3.2)
- For usage of the command-line interface, see [CLI Tool](#3.3)

## Overview

The server management system in Pomelo is responsible for controlling, coordinating, and monitoring server processes that make up a Pomelo application. It handles server initialization, startup, monitoring, stopping, and automatic recovery after failures.

```mermaid
graph TD
    subgraph "Server Management System"
        Master["Master Server"] -->|"Manages/Controls"| Servers["Server Processes"]
        CLI["Command Line Tool"] -->|"Commands"| Master
        Master -->|"Uses"| Starter["Server Starter"]
        Starter -->|"Starts/Stops"| Servers
        Servers -->|"Report to"| Master
        Monitor["Monitor Component"] -->|"Monitors"| Servers
    end
```

Sources: [lib/master/master.js](), [lib/master/starter.js](), [bin/pomelo]()

## Key Components

### Master Server

The master server is the central controller in the Pomelo architecture. It manages all other servers, processes administrative commands, and handles server registration and disconnection events. The master server is implemented in [lib/master/master.js]().

### Server Starter

The server starter is responsible for the actual process of starting and stopping server processes, both locally and remotely via SSH. It's implemented in [lib/master/starter.js]().

### CLI Tool

Pomelo provides a command-line interface for managing servers through commands like `start`, `stop`, `kill`, `list`, `add`, and `restart`. The CLI is implemented in [bin/pomelo]().

### Monitor Component

Each server in a Pomelo application has a monitor component that reports status to the master server and receives administrative commands. The monitor system is implemented in [lib/monitor/monitor.js]() and [lib/components/monitor.js]().

## Component Relationships

The following diagram shows the relationships between the code components that implement server management:

```mermaid
graph LR
    Master["Master Server<br>(lib/master/master.js)"] -->|"Uses"| Starter["Server Starter<br>(lib/master/starter.js)"]
    Master -->|"Creates"| MasterConsole["Master Console<br>(pomelo-admin)"]
    
    CLI["CLI Tool<br>(bin/pomelo)"] -->|"Commands"| Console["Console Module<br>(lib/modules/console.js)"]
    Console -->|"Uses"| Starter
    
    Monitor["Monitor Component<br>(lib/components/monitor.js)"] -->|"Creates"| MonitorClient["Monitor Client<br>(lib/monitor/monitor.js)"]
    MonitorClient -->|"Connects to"| MasterConsole
```

Sources: [lib/master/master.js](), [lib/modules/console.js](), [lib/master/starter.js](), [lib/monitor/monitor.js]()

## Server Management Workflow

The following sequence diagram illustrates the workflow of starting and managing servers in Pomelo:

```mermaid
sequenceDiagram
    participant CLI as "CLI Tool"
    participant Master as "Master Server"
    participant Starter as "Server Starter"
    participant Server as "Server Process"
    participant Monitor as "Monitor"
    
    CLI->>Master: "start" command
    Master->>Starter: runServers()
    Starter->>Server: Spawn Process
    Server->>Monitor: Create Monitor
    Monitor->>Master: Register with Master
    Master->>Starter: bindCpu()
    
    Note over Master,Monitor: Server Running
    
    CLI->>Master: "stop" command
    Master->>Server: Send stop signal
    Server->>Master: Unregister
    
    Note over Master,Server: Server Stopped
```

Sources: [lib/master/master.js:26-47](), [lib/master/starter.js:18-87](), [lib/modules/console.js:148-175]()

## Server Start Process

When a Pomelo application is started, the following process takes place:

1. The CLI or application code initiates the start command
2. The master server is started first
3. The master server loads its components and starts the master console
4. The master server uses the server starter to run other configured servers
5. Servers register with the master when they start

```mermaid
graph TD
    Start["Start Command"] -->|"Initiates"| MasterStart["Start Master Server"]
    MasterStart -->|"Creates"| MasterConsole["Master Console"]
    MasterStart -->|"Loads"| Modules["Admin Modules"]
    MasterStart -->|"Calls"| RunServers["starter.runServers()"]
    
    RunServers -->|"For Each Server"| Run["starter.run()"]
    Run -->|"Local Server"| LocalRun["starter.localrun()"]
    Run -->|"Remote Server"| SSHRun["starter.sshrun()"]
    
    LocalRun -->|"Creates"| ServerProcess["Server Process"]
    SSHRun -->|"Creates"| RemoteProcess["Remote Server Process"]
    
    ServerProcess -->|"Registers with"| MasterConsole
    RemoteProcess -->|"Registers with"| MasterConsole
```

Sources: [lib/master/master.js:26-47](), [lib/master/starter.js:18-87]()

## Server Stop Process

When servers are stopped, the following process takes place:

1. The CLI or application code initiates the stop command
2. The master server receives the stop command
3. The master server sends stop signals to the specified servers
4. Servers shut down gracefully
5. If stopping all servers, the master server also stops

This process can be seen in [lib/modules/console.js:148-175]().

## Local vs Remote Management

Pomelo supports both local and remote server management:

| Management Type | Description | Implementation |
|----------------|-------------|----------------|
| Local | Servers run on the same machine as the master | Uses `childProcess.spawn()` to start processes |
| Remote | Servers run on remote machines | Uses SSH to execute commands on remote servers |

The server starter determines whether to use local or remote management based on the server's host configuration:

```mermaid
flowchart TD
    Start["starter.run()"] -->|"Check Server Host"| Decision["Is Local Host?"]
    Decision -->|"Yes"| Local["Use localrun()"]
    Decision -->|"No"| Remote["Use sshrun()"]
    Local -->|"Spawn Process"| LocalProcess["Start Local Process"]
    Remote -->|"SSH Command"| RemoteProcess["Start Remote Process"]
```

Sources: [lib/master/starter.js:50-87](), [lib/master/starter.js:154-178]()

## Auto-Restart Mechanism

Pomelo implements an auto-restart mechanism for servers that crash or disconnect unexpectedly. This mechanism is controlled by server configuration properties:

| Property | Description |
|----------|-------------|
| `auto-restart` | When set to "true", the server will be automatically restarted if it disconnects |
| `restart-force` | When set to "true", the server will be forcibly restarted even if its port is occupied |

The auto-restart process:

1. Server disconnects from master
2. Master checks if auto-restart is enabled
3. Master pings the server host to check if it's reachable
4. Master checks if the server's port is available
5. Master starts a new server process

This mechanism is implemented in [lib/master/master.js:61-107]().

## Command-Line Interface

The Pomelo CLI provides commands for managing servers:

| Command | Description |
|---------|-------------|
| `start` | Start the application or specific servers |
| `stop` | Stop servers (specific servers or all) |
| `kill` | Kill the application forcibly |
| `list` | List all running servers and their status |
| `add` | Add a new server |
| `restart` | Restart servers |

For detailed usage of the CLI, see [CLI Tool](#3.3).

Sources: [bin/pomelo:51-142]()

## Summary

The server management system in Pomelo provides a comprehensive solution for controlling and monitoring server processes in a distributed application. The master server and server starter handle the mechanics of starting and stopping processes, while the monitor component provides status reporting and command handling. The CLI tool provides a convenient interface for managing servers from the command line.

This architecture supports both local and remote server management, enabling the creation of distributed applications that span multiple machines, all managed from a single control point.

---

# Page: Master Server

# Master Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/components/monitor.js
- lib/master/master.js
- lib/master/starter.js
- lib/monitor/monitor.js

</details>



The Master Server is a central component in the Pomelo framework responsible for managing and coordinating all other servers in a Pomelo application. It serves as the control center that starts, monitors, and manages the lifecycle of all frontend and backend servers.

For information about individual server instances and their lifecycle, see [Server Lifecycle](#3.2). For details on how to control servers using the command-line interface, see [CLI Tool](#3.3).

## 1. Role and Responsibilities

The Master Server serves as the central coordinator in a Pomelo application with the following key responsibilities:

- Starting and stopping other servers
- Monitoring server health and status
- Handling server registration and disconnection
- Managing server recovery and auto-restart
- Providing administration capabilities

Sources: [lib/master/master.js:11-25](), [lib/master/master.js:26-48]()

## 2. Architecture

The Master Server sits at the top of Pomelo's server hierarchy, managing both frontend and backend servers.

```mermaid
graph TD
    subgraph "Master Server"
        MS["Master Server"]
        MC["Master Console"]
        ST["Starter"]
    end

    subgraph "Frontend Servers"
        FE1["Frontend Server 1"]
        FE2["Frontend Server 2"]
        FEN["Frontend Server N"]
    end

    subgraph "Backend Servers"
        BE1["Backend Server 1"]
        BE2["Backend Server 2"]
        BEN["Backend Server N"]
    end

    MS --> MC
    MS --> ST
    
    MS -->|"Manages"| FE1
    MS -->|"Manages"| FE2
    MS -->|"Manages"| FEN
    
    MS -->|"Manages"| BE1
    MS -->|"Manages"| BE2
    MS -->|"Manages"| BEN
    
    FE1 -->|"Monitors via MonitorConsole"| MC
    FE2 -->|"Monitors via MonitorConsole"| MC
    FEN -->|"Monitors via MonitorConsole"| MC
    
    BE1 -->|"Monitors via MonitorConsole"| MC
    BE2 -->|"Monitors via MonitorConsole"| MC
    BEN -->|"Monitors via MonitorConsole"| MC
```

Sources: [lib/master/master.js:11-25](), [lib/monitor/monitor.js:11-28]()

## 3. Implementation

The Master Server is implemented in the `Server` class in `master.js`, which creates and manages a master console for administration and monitoring.

```mermaid
classDiagram
    class Server {
        +app
        +masterInfo
        +registered
        +modules
        +closeWatcher
        +masterConsole
        +start(cb)
        +stop(cb)
    }
    
    class Starter {
        +runServers(app)
        +run(app, server, cb)
        +bindCpu(sid, pid, host)
        +kill(pids, servers)
        +sshrun(cmd, host, cb)
        +localrun(cmd, host, options, callback)
    }
    
    Server --> Starter: uses
```

### 3.1 Key Components

| Component | Description |
|-----------|-------------|
| `Server` | Main class implementing the Master Server functionality |
| `masterConsole` | Admin console created by `pomelo-admin` module for monitoring and managing servers |
| `starter` | Utility for starting, running, and stopping server processes |
| `modules` | Pluggable modules that extend the Master Server functionality |

Sources: [lib/master/master.js:11-25](), [lib/master/starter.js:3-7]()

## 4. Server Initialization and Start

The Master Server initializes and starts as follows:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Master as "Master Server"
    participant MasterConsole as "Master Console"
    participant Starter as "Starter"
    
    App->>Master: create(app, opts)
    Master->>MasterConsole: createMasterConsole(opts)
    App->>Master: start(cb)
    Master->>Master: registerDefaultModules()
    Master->>Master: loadModules()
    Master->>MasterConsole: start()
    MasterConsole-->>Master: started
    Master->>Master: startModules()
    
    alt Not standalone mode
        Master->>Starter: runServers(app)
        Starter->>Starter: run(app, server)
    end
    
    Master-->>App: callback()
```

The Master Server's `start` method performs these key operations:

1. Registers default administration modules
2. Loads all configured modules
3. Starts the master console
4. Starts all modules
5. If not in standalone mode, runs all configured servers

Sources: [lib/master/master.js:26-48](), [lib/master/starter.js:18-41]()

## 5. Server Management

### 5.1 Starting Servers

The Master Server uses the `starter` module to start other servers. The starter can run servers locally or remotely via SSH.

```javascript
// Local server startup process
starter.run(app, server, callback)
```

The starter builds the appropriate command line options for each server and then spawns a new process for each server.

Sources: [lib/master/starter.js:50-87](), [lib/master/starter.js:175-178]()

### 5.2 Server Monitoring

The Master Server monitors all registered servers through the master console. Each server runs a monitor component that connects back to the master console.

```mermaid
graph TD
    subgraph "Master Server"
        MS["Master Server"]
        MC["Master Console"]
    end

    subgraph "Server Instance"
        SI["Server Process"]
        MON["Monitor Component"]
        MC2["Monitor Console"]
    end

    MS --> MC
    SI --> MON
    MON --> MC2
    MC2 -->|"Connects to"| MC
    
    MC -->|"register event"| MS
    MC -->|"disconnect event"| MS
    MC -->|"error event"| MS
    MC -->|"admin-log event"| MS
```

Sources: [lib/master/master.js:49-120](), [lib/monitor/monitor.js:32-58]()

### 5.3 Server Auto-Restart

The Master Server implements an auto-restart feature for servers that disconnect unexpectedly.

When a server disconnects, the Master Server:

1. Logs the disconnection with timestamp and reason
2. Checks if the server is configured for auto-restart
3. Pings the server host to verify connectivity
4. Checks if the server's port is available
5. Kills any remaining processes if forced restart is enabled
6. Starts a new server process

Sources: [lib/master/master.js:60-107]()

## 6. Event Handling

The Master Server handles several key events from the master console:

| Event | Description | Action |
|-------|-------------|--------|
| `error` | Console error | Logs the error |
| `reconnect` | Server reconnection | Adds server to application |
| `disconnect` | Server disconnection | Logs the event, potentially restarts the server |
| `register` | Server registration | Binds server to CPU if configured |
| `admin-log` | Admin console log | Logs the message to admin logger |

Sources: [lib/master/master.js:49-120]()

## 7. CPU Binding

The Master Server can bind server processes to specific CPU cores for performance optimization on Linux systems.

```javascript
// Bind a server process to a specific CPU core
starter.bindCpu(serverId, processId, host)
```

This is done using the `taskset` command on Linux to set the CPU affinity of a process.

Sources: [lib/master/starter.js:97-111](), [lib/master/master.js:109-112]()

## 8. Server Shutdown

The Master Server can gracefully stop itself or kill other server processes:

```javascript
// Stop the Master Server
server.stop(callback)

// Kill other server processes
starter.kill(processIds, servers)
```

The `kill` function uses `taskkill` on Windows or `kill -9` on Linux/Unix to terminate processes.

Sources: [lib/master/master.js:123-126](), [lib/master/starter.js:119-144]()

## 9. Interaction with Monitor Component

Each server in a Pomelo application runs a Monitor component that connects back to the Master Server's console.

```mermaid
sequenceDiagram
    participant MS as "Master Server"
    participant MC as "Master Console"
    participant S as "Server Process"
    participant Mon as "Monitor Component"
    participant MonC as "Monitor Console"
    
    MS->>S: start()
    S->>Mon: start()
    Mon->>MonC: createMonitorConsole()
    MonC->>MC: connect()
    MC->>MS: emit("register", serverInfo)
    MS->>MS: bindCpu()
    
    Note over MonC,MC: Continuous heartbeat and monitoring
    
    alt Server Crash
        MonC->>MC: disconnect
        MC->>MS: emit("disconnect", serverId)
        MS->>MS: handleServerDisconnect()
        MS->>S: restart()
    end
```

Sources: [lib/monitor/monitor.js:32-58](), [lib/components/monitor.js:27-33]()

## 10. Configuration Options

The Master Server accepts several configuration options:

| Option | Description |
|--------|-------------|
| `port` | Port number for the master console |
| `env` | Environment (development, production) |
| `closeWatcher` | Function to monitor server process close |
| `authServer` | Authentication function for admin console |

Sources: [lib/master/master.js:11-25](), [lib/monitor/monitor.js:11-28]()

## 11. Summary

The Master Server is the central management component of a Pomelo application. It coordinates all other servers, handles their lifecycle, monitors their health, and provides an administration interface. Through its various components, it ensures that a Pomelo application remains available and performant.

---

# Page: Server Lifecycle

# Server Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/master/master.js
- lib/master/starter.js
- lib/master/watchdog.js
- lib/modules/masterwatcher.js
- lib/modules/monitorwatcher.js
- lib/util/moduleUtil.js

</details>



This document describes the lifecycle of individual servers within a Pomelo application, covering how servers are started, monitored, and stopped. For information about the overall application lifecycle, see [Application Lifecycle](#2).

## 1. Overview

Pomelo's architecture consists of multiple server instances that work together to form a distributed application. The server lifecycle management is primarily handled by the Master server, which controls the creation, monitoring, and termination of all other server instances.

```mermaid
stateDiagram-v2
    [*] --> "Server Configured" 
    "Server Configured" --> "Starting" : starter.run()
    "Starting" --> "Running" : process launched
    "Running" --> "Registered" : monitor module registers
    "Registered" --> "Monitored" : added to watchdog
    "Monitored" --> "Stopping" : master stops server
    "Stopping" --> "Terminated" : kill command
    "Monitored" --> "Disconnected" : unexpected disconnect
    "Disconnected" --> "Reconnecting" : reconnection attempt
    "Reconnecting" --> "Monitored" : reconnection success
    "Reconnecting" --> "Restarting" : reconnection failed
    "Restarting" --> "Starting" : auto-restart
    "Terminated" --> [*]
```

Sources: [lib/master/starter.js:50-87](), [lib/master/master.js:26-48](), [lib/master/master.js:60-107]()

## 2. Server Startup Process

### 2.1 Initialization and Configuration

The server startup process begins when the Master server initializes the application and starts its components. After the Master server has started, it initiates the startup of other servers based on the application configuration.

```mermaid
sequenceDiagram
    participant "Application" as app
    participant "Master Server" as master
    participant "Starter" as starter
    participant "Child Process" as child

    app->>master: start()
    master->>master: start masterConsole
    master->>starter: runServers(app)
    starter->>starter: determine servers to start
    
    loop for each server
        starter->>starter: run(app, server)
        alt Local Server
            starter->>child: localrun(cmd, options)
        else Remote Server
            starter->>child: sshrun(cmd, host)
        end
    end
```

Sources: [lib/master/master.js:26-48](), [lib/master/starter.js:18-41](), [lib/master/starter.js:50-87]()

### 2.2 Server Process Creation

The `starter` module is responsible for creating actual server processes. It supports starting servers both locally and remotely:

1. **Local servers**: Started using Node.js child processes
2. **Remote servers**: Started via SSH commands

The server startup command includes:
- Node.js executable path
- Main application file
- Environment configuration
- Server-specific parameters (ID, type, host, port)

```mermaid
flowchart TD
    A["starter.run()"] --> B{"Is server local?"}
    B -->|Yes| C["Prepare local options"]
    B -->|No| D["Prepare remote command"]
    C --> E["localrun() via child_process.spawn()"]
    D --> F["sshrun() via SSH command"]
    E --> G["Process started"]
    F --> G
    G --> H["bindCpu() if specified"]
```

Sources: [lib/master/starter.js:50-87](), [lib/master/starter.js:175-220](), [lib/master/starter.js:97-111]()

## 3. Server Registration and Monitoring

### 3.1 Registration Process

After a server starts, it registers with the Master server through the admin console. This registration establishes the communication channel between the server and the Master.

```mermaid
sequenceDiagram
    participant "Server" as server
    participant "MonitorWatcher" as mw
    participant "MasterConsole" as mc
    participant "MasterWatcher" as mastw
    participant "Watchdog" as wd

    server->>mw: start()
    mw->>mc: agent.request("subscribe")
    mc->>mastw: masterHandler("subscribe")
    mastw->>wd: subscribe(serverId)
    wd->>mastw: return server list
    mastw->>mc: return response
    mc->>mw: servers data
    mw->>server: addServers()
    
    server->>server: emit "start-server" event
    server->>mw: finishStart()
    mw->>mc: notify("record")
    mc->>mastw: masterHandler("record")
    mastw->>wd: record(serverId)
```

Sources: [lib/modules/monitorwatcher.js:21-53](), [lib/modules/masterwatcher.js:6-21](), [lib/master/watchdog.js:23-29](), [lib/master/watchdog.js:67-75]()

### 3.2 Monitoring Mechanism

The Master server employs a Watchdog mechanism to monitor the status of all servers. The Watchdog keeps track of active servers and handles notifications when server status changes.

1. The Master server's `masterWatcher` module initializes the Watchdog
2. Servers subscribe to the Watchdog through the `monitorWatcher` module
3. The Watchdog manages server additions, removals, and updates
4. The Watchdog notifies all registered servers of any changes

```mermaid
flowchart TD
    A["Master Server"] -->|contains| B["MasterWatcher"]
    B -->|creates| C["Watchdog"]
    D["Server Instance"] -->|contains| E["MonitorWatcher"]
    E -->|subscribes to| C
    C -->|notifies| E
    C -->|monitors| D
    C -->|"tracks events (add/remove/replace)"| F["Server Registry"]
```

Sources: [lib/master/watchdog.js:8-21](), [lib/modules/masterwatcher.js:16-17](), [lib/modules/masterwatcher.js:73-110]()

## 4. Server Disconnection and Recovery

### 4.1 Handling Disconnections

When a server disconnects unexpectedly, the Master server detects this through the admin console. The Master's response depends on the server's configuration:

```mermaid
flowchart TD
    A["Server disconnects"] --> B["MasterConsole emits 'disconnect' event"]
    B --> C["Master server handles disconnect"]
    C --> D{"Is auto-restart enabled?"}
    D -->|Yes| E["Begin recovery process"]
    D -->|No| F["Remove server from registry"]
    E --> G["Check server host availability (ping)"]
    G -->|Host unavailable| H["Wait and retry ping"]
    G -->|Host available| I["Check server port status"]
    I -->|Port free| J["Restart server via starter.run()"]
    I -->|Port busy| K{"Is force restart enabled?"}
    K -->|Yes| L["Kill existing process & restart"]
    K -->|No| M["Log error, don't restart"]
```

Sources: [lib/master/master.js:60-107]()

### 4.2 Server Reconnection

When a server reconnects after a temporary disconnection, the following process occurs:

1. The Master server receives a reconnection event
2. The Watchdog updates its server registry
3. The Watchdog notifies all servers to update their server lists
4. The reconnected server subscribes to the Watchdog

Sources: [lib/master/watchdog.js:40-54](), [lib/modules/masterwatcher.js:33-40](), [lib/master/master.js:56-58]()

## 5. Server Shutdown

### 5.1 Normal Shutdown

Servers can be shut down gracefully through the Master server or directly:

```mermaid
sequenceDiagram
    participant "Master" as master
    participant "Starter" as starter
    participant "Server" as server
    
    master->>starter: kill(pids, servers)
    alt Windows Platform
        starter->>server: taskkill /pid <pid> /f
    else Unix Platform
        starter->>server: kill -9 <pid>
    end
```

Sources: [lib/master/starter.js:119-144]()

### 5.2 Automatic Shutdown

When the entire application is stopped, the Master server terminates all server processes. The admin console's disconnect event handler may also trigger server shutdown under certain conditions.

Sources: [lib/master/starter.js:119-144](), [lib/master/master.js:123-126]()

## 6. Implementation Details

### 6.1 CPU Binding

Pomelo provides the ability to bind server processes to specific CPU cores on Linux platforms. This feature optimizes performance by reducing CPU cache misses and context switches.

```javascript
// CPU binding configuration example
{
  "id": "connector-server-1",
  "host": "127.0.0.1",
  "port": 3150,
  "cpu": "0,1"  // Binds to CPU cores 0 and 1
}
```

The binding occurs after the server process starts and registers with the Master:

Sources: [lib/master/starter.js:97-111](), [lib/master/master.js:110-112]()

### 6.2 Server Types and Modes

Pomelo supports different server types (frontend/backend) and startup modes:

| Server Type | Description | Examples |
|-------------|-------------|----------|
| Frontend    | Handle client connections | Connector, Gate |
| Backend     | Process game logic | Game, Chat, Auth |

| Startup Mode | Description |
|--------------|-------------|
| All          | Start all servers defined in configuration |
| Type         | Start servers of a specific type |
| ID           | Start a specific server by ID |

Sources: [lib/master/starter.js:18-41]()

## 7. Summary

The server lifecycle in Pomelo consists of:

1. **Configuration**: Servers are defined in the application configuration
2. **Startup**: The Master server initiates server startup via the starter module
3. **Registration**: Servers register with the Master and are added to the Watchdog
4. **Monitoring**: The Watchdog continuously monitors server status
5. **Recovery**: Auto-restart mechanism handles unexpected disconnections
6. **Shutdown**: Servers can be gracefully terminated

This architecture provides a robust framework for managing distributed server instances, with automatic monitoring and recovery capabilities.

Sources: [lib/master/starter.js](), [lib/master/master.js](), [lib/master/watchdog.js](), [lib/modules/masterwatcher.js](), [lib/modules/monitorwatcher.js]()

---

# Page: CLI Tool

# CLI Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bin/pomelo
- lib/modules/console.js

</details>



The Pomelo CLI Tool is a command-line interface utility that provides essential commands for managing Pomelo applications. It allows developers to create, start, stop, monitor, and manage Pomelo server instances throughout their lifecycle. This document covers the CLI commands and their usage patterns.

## Overview

The Pomelo CLI acts as the primary interface for controlling Pomelo applications from the terminal. It communicates with the master server through the admin client to execute commands across the distributed server environment.

```mermaid
graph TD
    subgraph "Command Interface"
        CLI["Pomelo CLI"]
    end
    
    subgraph "Server Management"
        MS["Master Server"]
        FS["Frontend Servers"]
        BS["Backend Servers"]
    end
    
    CLI -->|"admin client"| MS
    MS -->|"manages"| FS
    MS -->|"manages"| BS
    
    subgraph "CLI Operations"
        CLI --> Initialize["Initialize App"]
        CLI --> Start["Start Servers"]
        CLI --> Monitor["Monitor Servers"]
        CLI --> Manage["Manage Servers"]
        CLI --> Stop["Stop/Kill Servers"]
    end
```

Sources: [bin/pomelo:1-142]()

## Available Commands

The Pomelo CLI provides the following core commands:

| Command | Description | Key Options |
|---------|-------------|-------------|
| `init [path]` | Create a new application | - |
| `start` | Start the application | `-e, --env`, `-D, --daemon`, `-d, --directory`, `-t, --type`, `-i, --id` |
| `list` | List running servers | `-u, --username`, `-p, --password`, `-h, --host`, `-P, --port` |
| `add` | Add a new server | `-u, --username`, `-p, --password`, `-h, --host`, `-P, --port` |
| `stop [server-ids]` | Stop specific servers | `-u, --username`, `-p, --password`, `-h, --host`, `-P, --port` |
| `kill` | Kill the entire application | `-u, --username`, `-p, --password`, `-h, --host`, `-P, --port`, `-f, --force` |
| `restart` | Restart servers | `-u, --username`, `-p, --password`, `-h, --host`, `-P, --port`, `-t, --type`, `-i, --id` |
| `masterha` | Start master high availability slaves | `-d, --directory` |

Sources: [bin/pomelo:49-142]()

## Command Execution Flow

The following sequence diagram illustrates how CLI commands are processed and executed:

```mermaid
sequenceDiagram
    participant "User" as U
    participant "CLI" as C
    participant "Admin Client" as AC
    participant "Master Server" as MS
    participant "Target Servers" as TS
    
    U->>C: Execute command
    C->>C: Parse command arguments
    C->>AC: Connect to master
    AC->>MS: Send command request
    
    alt Command affects specific servers
        MS->>TS: Forward command
        TS-->>MS: Send response
    end
    
    MS-->>AC: Return results
    AC-->>C: Process response
    C-->>U: Display output
```

Sources: [bin/pomelo:495-505](), [lib/modules/console.js:25-114]()

## Command Details

### init

Creates a new Pomelo application with the standard directory structure.

```
pomelo init [path]
```

The command performs the following actions:
1. Creates the application directory structure
2. Copies template files
3. Prompts for connector type selection
4. Configures the application based on the selected connector

Sources: [bin/pomelo:149-331]()

### start

Starts the Pomelo application servers.

```
pomelo start [options]
```

Options:
- `-e, --env <env>`: Specify the environment (default: "development")
- `-D, --daemon`: Run the application as a daemon process
- `-d, --directory <directory>`: Specify the code directory
- `-t, --type <server-type>`: Start only servers of a specific type
- `-i, --id <server-id>`: Start a server with specific ID

The command launches the application by executing the `app.js` script with the appropriate parameters.

Sources: [bin/pomelo:339-370]()

### list

Lists all running Pomelo servers with their status information.

```
pomelo list [options]
```

Options:
- `-u, --username <username>`: Admin username (default: "admin")
- `-p, --password <password>`: Admin password (default: "admin") 
- `-h, --host <master-host>`: Master server host (default: "127.0.0.1")
- `-P, --port <master-port>`: Master server port (default: 3005)

The command connects to the master server and requests information about all running servers, displaying details such as:
- Server ID
- Server Type
- Process ID
- Memory usage (RSS, Heap Total, Heap Used)
- Uptime

Sources: [bin/pomelo:377-411](), [lib/modules/console.js:234-250]()

### add

Adds a new server to a running Pomelo application.

```
pomelo add [options] host=127.0.0.1 port=3150 serverType=connector id=connector-1
```

Options:
- `-u, --username <username>`: Admin username (default: "admin")
- `-p, --password <password>`: Admin password (default: "admin") 
- `-h, --host <master-host>`: Master server host (default: "127.0.0.1")
- `-P, --port <master-port>`: Master server port (default: 3005)

Server parameters are specified as key-value pairs in the command arguments.

Sources: [bin/pomelo:418-431](), [lib/modules/console.js:252-258]()

### stop

Stops specific servers or all servers in the application.

```
pomelo stop [server-id-1 server-id-2 ...] [options]
```

Options:
- `-u, --username <username>`: Admin username (default: "admin")
- `-p, --password <password>`: Admin password (default: "admin") 
- `-h, --host <master-host>`: Master server host (default: "127.0.0.1")
- `-P, --port <master-port>`: Master server port (default: 3005)

If no server IDs are specified, the command stops all servers.

Sources: [bin/pomelo:91-102](), [lib/modules/console.js:148-175]()

### kill

Terminates the entire Pomelo application.

```
pomelo kill [options]
```

Options:
- `-u, --username <username>`: Admin username (default: "admin")
- `-p, --password <password>`: Admin password (default: "admin") 
- `-h, --host <master-host>`: Master server host (default: "127.0.0.1")
- `-P, --port <master-port>`: Master server port (default: 3005)
- `-f, --force`: Force kill all Node.js processes (use with caution)

The command sends a kill signal to all servers and then terminates the master server.

Sources: [bin/pomelo:104-116](), [lib/modules/console.js:116-146]()

### restart

Restarts specific servers or all servers in the application.

```
pomelo restart [options]
```

Options:
- `-u, --username <username>`: Admin username (default: "admin")
- `-p, --password <password>`: Admin password (default: "admin") 
- `-h, --host <master-host>`: Master server host (default: "127.0.0.1")
- `-P, --port <master-port>`: Master server port (default: 3005)
- `-t, --type <server-type>`: Restart only servers of a specific type
- `-i, --id <server-id>`: Restart a server with specific ID

The command stops the specified servers and then starts them again.

Sources: [bin/pomelo:471-493](), [lib/modules/console.js:177-232]()

### masterha

Starts all the slaves of the master server for high availability.

```
pomelo masterha [options]
```

Options:
- `-d, --directory <directory>`: Specify the code directory

The command reads the master high availability configuration file and starts the slave servers.

Sources: [bin/pomelo:512-525]()

## CLI Architecture

```mermaid
graph TD
    subgraph "CLI Tool Structure"
        CLI["bin/pomelo script"]
        Commands["Command definitions"]
        Handlers["Command handlers"]
        Utils["Utility functions"]
    end
    
    subgraph "Command Handlers"
        Init["init()"]
        Start["start()"]
        List["list()"]
        Add["add()"]
        Terminal["terminal()"]
        Restart["restart()"]
        StartMasterHA["startMasterha()"]
    end
    
    subgraph "Admin Communication"
        Connect["connectToMaster()"]
        AdminClient["adminClient"]
    end
    
    subgraph "Server Execution"
        RunServer["runServer()"]
        Starter["starter module"]
    end
    
    CLI --> Commands
    Commands --> Handlers
    
    Handlers --> Init
    Handlers --> Start
    Handlers --> List
    Handlers --> Add
    Handlers --> Terminal
    Handlers --> Restart
    Handlers --> StartMasterHA
    
    List --> Connect
    Add --> Connect
    Terminal --> Connect
    Restart --> Connect
    
    Connect --> AdminClient
    
    Add --> RunServer
    Restart --> RunServer
    StartMasterHA --> RunServer
    
    RunServer --> Starter
```

Sources: [bin/pomelo:1-681]()

## Console Module Integration

The CLI tool interfaces with the console module to perform server management operations. The console module provides handlers for both monitor and client requests:

```mermaid
graph TD
    subgraph "CLI Tool"
        CLI["Pomelo CLI"]
        AC["Admin Client"]
    end
    
    subgraph "Console Module"
        ConModule["Console Module"]
        ClientHandler["clientHandler()"]
        MonitorHandler["monitorHandler()"]
        
        Handlers["Command Handlers"]
        Kill["kill()"]
        Stop["stop()"]
        List["list()"]
        Add["add()"]
        Restart["restart()"]
        AddCron["addCron()"]
        RemoveCron["removeCron()"]
        Blacklist["blacklist()"]
    end
    
    CLI -->|"uses"| AC
    AC -->|"sends requests to"| ConModule
    
    ConModule --> ClientHandler
    ConModule --> MonitorHandler
    
    ClientHandler --> Handlers
    
    Handlers --> Kill
    Handlers --> Stop
    Handlers --> List
    Handlers --> Add
    Handlers --> Restart
    Handlers --> AddCron
    Handlers --> RemoveCron
    Handlers --> Blacklist
```

Sources: [lib/modules/console.js:13-114]()

## Common Usage Examples

### Create a New Application

```bash
pomelo init ./my-game
```

This command initializes a new Pomelo application in the `./my-game` directory with the standard structure.

### Start an Application

```bash
pomelo start -e production -D
```

Starts the application in production environment as a daemon process.

### List Running Servers

```bash
pomelo list -h 192.168.1.10 -P 3005 -u admin -p mypassword
```

Connects to a master server at `192.168.1.10:3005` with specified credentials and lists all running servers.

### Add a Server

```bash
pomelo add host=127.0.0.1 port=3150 serverType=connector id=connector-2
```

Adds a new connector server with the specified configuration.

### Stop Specific Servers

```bash
pomelo stop connector-1 area-server-1
```

Stops the specified servers identified by their server IDs.

### Restart Servers by Type

```bash
pomelo restart -t chat
```

Restarts all servers of type "chat".

### Kill the Application

```bash
pomelo kill
```

Terminates the entire Pomelo application gracefully.

Sources: [bin/pomelo:49-142]()

---

# Page: Connection Management

# Connection Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gruntfile.js
- lib/common/service/connectionService.js
- lib/components/connection.js
- lib/components/connector.js
- lib/components/session.js
- lib/server/server.js
- test/modules/console.js
- test/util/utils.js

</details>



Connection Management in Pomelo is responsible for handling client connections to frontend servers, processing messages, and managing the lifecycle of these connections. This document explains how Pomelo establishes, maintains, tracks, and terminates client connections.

For information about session-specific functionality, see [Session Management](#5). For details about message routing, see [Request Processing](#6.2).

## Key Components

Connection management in Pomelo is handled by several interconnected components:

```mermaid
graph TD
    Client["Client"] -->|"Connect"| Connector["Connector Component"]
    Connector -->|"Creates"| Session["Session"]
    Connector -->|"Records stats"| ConnectionService["Connection Service"]
    
    Connector -->|"Process Messages"| Server["Server Component"]
    Server -->|"Handle Requests"| HandlerService["Handler Service"]
    
    subgraph "Connection Management"
        Connector
        ConnectionService
        Session
    end
    
    subgraph "Request Processing"
        Server
        HandlerService
    end
```

Sources: [lib/components/connector.js:12-44](), [lib/components/session.js:9-15](), [lib/components/connection.js:3-8]()

### Connector Component

The Connector component is the central piece of connection management in Pomelo. It accepts client connections, establishes sessions, processes messages, and manages disconnections.

```mermaid
classDiagram
    class Connector {
        +connector
        +encode
        +decode
        +useCrypto
        +useHostFilter
        +blacklistFun
        +keys
        +blacklist
        +start()
        +afterStart()
        +stop()
        +send()
        +setPubKey()
        +getPubKey()
    }
    
    Connector --> Socket: "handles"
    Connector --> Session: "creates"
    Socket --> Message: "receives"
    
    class Socket {
        +id
        +on("message")
        +on("disconnect")
        +on("error")
    }
    
    class Session {
        +id
        +bind()
        +unbind()
        +closed()
    }
    
    class Message {
        +id
        +route
        +body
    }
```

Sources: [lib/components/connector.js:12-44](), [lib/components/connector.js:74-86](), [lib/components/connector.js:221-286]()

### Connection Service

The Connection Service maintains statistics about client connections:

```mermaid
classDiagram
    class ConnectionService {
        +serverId
        +connCount
        +loginedCount
        +logined
        +addLoginedUser()
        +updateUserInfo()
        +increaseConnectionCount()
        +removeLoginedUser()
        +decreaseConnectionCount()
        +getStatisticsInfo()
    }
```

Sources: [lib/common/service/connectionService.js:5-13](), [lib/common/service/connectionService.js:87-94]()

## Connection Lifecycle

### Establishing Connections

When a client connects to a Pomelo server, the following sequence occurs:

```mermaid
sequenceDiagram
    participant Client
    participant Connector as "Connector Component"
    participant SessionService as "Session Service"
    participant ConnService as "Connection Service"
    
    Client->>Connector: Connect to server
    Connector->>Connector: hostFilter() check IP blacklist
    Connector->>SessionService: Create session
    Connector->>ConnService: increaseConnectionCount()
    Connector->>Client: Connection established
    
    Note over Client,ConnService: Connection is now ready for communication
```

Sources: [lib/components/connector.js:73-76](), [lib/components/connector.js:175-218](), [lib/components/connector.js:221-236]()

The connection establishment process involves:

1. Client connects to a frontend server
2. Connector component accepts the connection and performs host filtering if enabled
3. A session is created for the connection with a unique ID (socket.id)
4. The connection count is increased
5. Event listeners are attached to the socket for messages, disconnections, and errors

### Message Processing

Once a connection is established, the Connector handles incoming messages:

```mermaid
sequenceDiagram
    participant Client
    participant Connector as "Connector Component"
    participant Server as "Server Component"
    
    Client->>Connector: Send message
    Connector->>Connector: Decode message
    
    alt useCrypto enabled
        Connector->>Connector: Verify message signature
    end
    
    Connector->>Server: globalHandle(msg, session)
    
    Server->>Server: Parse route, process message
    Server-->>Connector: Response
    
    Connector->>Connector: Encode response
    Connector-->>Client: Send response
```

Sources: [lib/components/connector.js:258-285](), [lib/components/connector.js:374-401](), [lib/server/server.js:80-117]()

The message processing flow:

1. Client sends a message to the server
2. Connector decodes the message (using custom decoder or connector's default decoder)
3. If crypto is enabled, the message signature is verified
4. The message is forwarded to the Server component's `globalHandle` method
5. The Server component processes the message and generates a response
6. The response is encoded and sent back to the client

### Connection Termination

Pomelo handles connection termination when clients disconnect:

```mermaid
sequenceDiagram
    participant Client
    participant Socket
    participant Session
    participant ConnService as "Connection Service"
    
    Client->>Socket: Disconnect
    Socket->>Session: trigger disconnect event
    Session->>Session: closed() method
    Session->>ConnService: decreaseConnectionCount()
    
    alt User was logged in
        Session->>ConnService: removeLoginedUser()
    end
    
    Session->>App: Emit CLOSE_SESSION event
```

Sources: [lib/components/connector.js:238-255](), [lib/common/service/connectionService.js:52-80]()

When a connection is terminated:

1. Socket triggers 'disconnect' or 'error' event
2. Session's closed method is called
3. Connection count is decreased
4. If the session was bound to a user ID, the user is removed from logged-in users
5. The application emits a CLOSE_SESSION event

## Configuration Options

The Connector component offers several configuration options:

| Option | Description | Default Value |
|--------|-------------|---------------|
| connector | Custom connector implementation | SocketIO connector |
| encode | Custom message encoder | null |
| decode | Custom message decoder | null |
| useCrypto | Enable message encryption | false |
| useHostFilter | Enable IP address filtering | false |
| useAsyncCoder | Use asynchronous encoder/decoder | false |
| blacklistFun | Function to retrieve blacklist | null |
| useDict | Enable route dictionary for message compression | false |
| useProtobuf | Enable protobuf for message serialization | false |

Sources: [lib/components/connector.js:19-44]()

## Security Features

### Host Filtering

Pomelo provides IP-based blacklisting to prevent connections from specific addresses:

```mermaid
flowchart TD
    Start["Client Connection"] -->|"IP Check"| Decision{"Is IP in Blacklist?"}
    Decision -->|"Yes"| Reject["Disconnect Client"]
    Decision -->|"No"| Accept["Accept Connection"]
    
    subgraph "hostFilter"
        StaticList["Static Blacklist Check"]
        DynamicList["Dynamic Blacklist Function"]
    end
    
    Decision --> StaticList
    StaticList -->|"Fail"| Reject
    StaticList -->|"Pass"| DynamicList
    DynamicList -->|"Fail"| Reject
    DynamicList -->|"Pass"| Accept
```

Sources: [lib/components/connector.js:175-219]()

Host filtering works in two ways:
1. Static blacklist - An array of IP patterns stored in the connector component
2. Dynamic blacklist - A function that asynchronously provides a list of blocked IPs

### Message Encryption

For secure communication, Pomelo supports RSA encryption:

```mermaid
sequenceDiagram
    participant Client
    participant Connector
    
    Note over Client,Connector: Setup phase
    Client->>Connector: Public key exchange
    Connector->>Connector: setPubKey(id, key)
    
    Note over Client,Connector: Message verification
    Client->>Connector: Send signed message
    Connector->>Connector: verifyMessage(session, msg)
    
    alt Signature valid
        Connector->>Connector: Process message
    else Signature invalid
        Connector->>Connector: Discard message
    end
```

Sources: [lib/components/connector.js:144-152](), [lib/components/connector.js:417-456]()

## Connection Limits

Pomelo allows setting a maximum number of connections per server to prevent overload:

```mermaid
flowchart TD
    Start["New Connection"] --> Count{"Check Connection Count"}
    Count -->|"< max-connections"| Accept["Accept Connection"]
    Count -->|"> max-connections"| Reject["Reject Connection"]
    
    Accept --> Increment["Increase Connection Count"]
    Reject --> Disconnect["Disconnect Socket"]
```

Sources: [lib/components/connector.js:222-232]()

The maximum connection limit is configured in the server configuration with the `max-connections` property. When a server reaches its connection limit, new connections are rejected.

## Integration with Other Systems

Connection management interacts closely with other Pomelo systems:

| System | Integration Point |
|--------|-------------------|
| Session System | Each connection creates and manages a session |
| Channel System | Sessions are used to identify channels for message broadcasting |
| Server Component | Processes messages from connections |
| Filter System | Applies filters to messages before processing |
| RPC System | Used to forward messages between servers |

Sources: [lib/components/connector.js:50-54](), [lib/server/server.js:80-117]()

When a frontend server receives a message for a backend server, it forwards the message using the RPC system. The connection management handles this by maintaining the client's session across server boundaries.

## Practical Usage Example

Here's how the connection flow works in a typical Pomelo application:

1. Client connects to a gateway or connector server
2. Connection is established and session created
3. Client sends a login message
4. Session is bound to user ID after authentication
5. Client can send and receive messages
6. When client disconnects, the session is cleaned up

During this process, the connection management system tracks all connections, provides statistics, and ensures proper resource cleanup when connections are terminated.

Sources: [lib/components/connector.js:346-364]()

---

# Page: Connector System

# Connector System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gruntfile.js
- lib/common/service/connectionService.js
- lib/components/connection.js
- lib/components/connector.js
- lib/components/session.js
- lib/server/server.js
- test/modules/console.js
- test/util/utils.js

</details>



The Connector System is a fundamental component in Pomelo that manages client connections and facilitates communication between clients and servers. It handles connection establishment, message encoding/decoding, and request routing to the appropriate handlers. This page documents the connector component's architecture, lifecycle, and integration with other Pomelo components.

For information about specific connector implementations like the Hybrid Connector, see [Hybrid Connector](#4.2), and for Socket.IO Connector, see [Socket.IO Connector](#4.3).

## Architecture Overview

The Connector System sits between client applications and the server's request processing pipeline, serving as the entry point for all client communications.

```mermaid
graph TD
    Client["Client"] -->|"Connect"| Connector["Connector Component"]
    
    subgraph "Pomelo Server"
        Connector -->|"Creates"| Session["Session"]
        Connector -->|"Decodes Messages"| Server["Server Component"]
        Server -->|"Routes Messages"| Handler["Handler Service"]
        Connector -->|"Encodes Responses"| Client
        
        Session -->|"Used by"| Server
        Connector -.->|"Monitors"| Connection["Connection Service"]
    end
    
    subgraph "Component Dependencies"
        Connector -->|"Requires"| ServerDep["Server Component"]
        Connector -->|"Requires"| SessionDep["Session Component"]
        Connector -->|"Optional"| ConnectionDep["Connection Component"]
    end
```

Sources: [lib/components/connector.js:12-44](), [lib/components/connector.js:50-71]()

## Connector Component

The Connector component is implemented as a standard Pomelo component with lifecycle methods (`start`, `afterStart`, `stop`). It wraps an underlying connector implementation that handles the low-level network communications.

```mermaid
classDiagram
    class ConnectorComponent {
        +connector: Object
        +encode: Function
        +decode: Function
        +useCrypto: Boolean
        +useHostFilter: Boolean
        +useAsyncCoder: Boolean
        +start()
        +afterStart()
        +stop()
        +send()
        +setPubKey()
        +getPubKey()
    }
    
    class Connector {
        +start()
        +stop()
        +encode()
        +decode()
        +on("connection", callback)
        +on("message", callback)
    }
    
    ConnectorComponent --> Connector : uses
    
    class SioConnector {
    }
    
    class HybridConnector {
    }
    
    Connector <|-- SioConnector : implements
    Connector <|-- HybridConnector : implements
```

Sources: [lib/components/connector.js:19-44](), [lib/components/connector.js:155-173]()

### Component Initialization

When the Connector component is initialized, it:

1. Configures the underlying connector implementation
2. Registers encoding/decoding functions
3. Sets up security features (crypto, host filtering)
4. Optionally loads dictionary and protobuf components for message optimization

```javascript
// Component initialization with configuration options
var component = new Component(app, {
    connector: connectorImpl,  // The underlying connector implementation
    encode: encodeFn,          // Message encoding function
    decode: decodeFn,          // Message decoding function
    useCrypto: true,           // Enable RSA encryption
    useHostFilter: true,       // Enable IP-based filtering
    useAsyncCoder: false,      // Use async encoding/decoding
    useDict: true,             // Use route compression dictionary
    useProtobuf: true          // Use Protocol Buffers for serialization
});
```

Sources: [lib/components/connector.js:19-44]()

## Connection Lifecycle

The connection lifecycle in the Connector System involves several key stages:

```mermaid
sequenceDiagram
    participant Client
    participant Connector as "Connector Component"
    participant Session as "Session Service"
    participant Server as "Server Component"
    
    Client->>Connector: Connect
    Connector->>Connector: Apply host filter
    Connector->>Session: Create session
    Connector->>Client: Connection established
    
    Client->>Connector: Send message
    Connector->>Connector: Decode message
    Connector->>Connector: Verify message (if crypto enabled)
    Connector->>Server: Handle message
    Server->>Server: Process request
    Server->>Connector: Response
    Connector->>Connector: Encode response
    Connector->>Client: Send response
    
    Client->>Connector: Disconnect
    Connector->>Session: Close session
    Connector->>Connector: Cleanup resources
```

Sources: [lib/components/connector.js:221-246](), [lib/components/connector.js:258-286](), [lib/components/connector.js:331-367]()

### Session Management

When a client connects, the Connector creates a session to track the connection state:

1. Each connection gets a unique session ID (typically the socket ID)
2. The session is registered with the Session Service
3. Event listeners are bound to the socket for disconnect and error events
4. Session events like 'bind', 'unbind', and 'closed' are handled

Sources: [lib/components/connector.js:331-367]()

### Connection Statistics

The Connector component can optionally track connection statistics through the Connection Service:

- Total connection count
- Logged-in user count
- User login/logout tracking

If the `max-connections` setting is defined for a server, the Connector will reject new connections when this limit is reached.

Sources: [lib/components/connector.js:222-232](), [lib/common/service/connectionService.js:1-94]()

## Message Handling Flow

The message handling process follows these steps:

```mermaid
graph TD
    RM["Receive Message"] -->|"1. Decode"| DM["Decode Message"]
    DM -->|"2. Verify"| VM["Verify Crypto (if enabled)"]
    VM -->|"3. Parse Route"| PR["Parse Route"]
    PR -->|"4. Apply Filters"| GF["Apply Global Filters"]
    GF -->|"5. Route"| RT["Route to Handler"]
    
    subgraph "Server Handling"
        RT -->|"Local Handler"| LH["Process with local handler"]
        RT -->|"Remote Handler"| RH["Forward to appropriate server"]
        RH --> BH["Process with backend handler"]
        BH --> RR["Return response"]
    end
    
    LH -->|"6. Apply Filters"| AF["Apply After Filters"]
    RR -->|"6. Apply Filters"| AF
    AF -->|"7. Encode"| EM["Encode Message"]
    EM -->|"8. Send"| SR["Send Response"]
```

Sources: [lib/components/connector.js:258-285](), [lib/components/connector.js:374-401](), [lib/server/server.js:80-117]()

### Message Decoding

The Connector supports both synchronous and asynchronous message decoding:

- If `useAsyncCoder` is false, messages are decoded synchronously
- If `useAsyncCoder` is true, messages are decoded asynchronously with callbacks

Sources: [lib/components/connector.js:265-269](), [lib/components/connector.js:288-307]()

### Request Routing

Once a message is decoded, its route is checked to determine:

1. The target server type (parsed from the route's prefix)
2. Whether to handle the request locally or forward it to another server
3. The handler and method to invoke

The route format follows the pattern: `serverType.handlerName.methodName`

Sources: [lib/components/connector.js:374-401](), [lib/components/connector.js:406-415](), [lib/server/server.js:317-332]()

## Security Features

The Connector System provides several security mechanisms:

### Host Filtering

The host filtering feature allows blocking connections from specific IP addresses:

- Static blacklist defined in configuration
- Dynamic blacklist that can be updated at runtime
- Support for regex patterns to match IPs

Sources: [lib/components/connector.js:175-219]()

### RSA Encryption

The Connector supports RSA encryption for secure communication:

1. Client and server exchange public keys
2. Messages are signed with private keys
3. Signatures are verified using public keys

Sources: [lib/components/connector.js:144-153](), [lib/components/connector.js:417-456]()

## Integration with Other Components

The Connector component integrates with several other Pomelo components:

### Component Dependencies

```mermaid
graph TD
    C["__connector__"] -->|"Requires"| S["__server__"]
    C -->|"Requires"| SS["__session__"]
    C -->|"Optional"| CS["__connection__"]
    
    C -->|"May Load"| D["dictionary"]
    C -->|"May Load"| P["protobuf"]
    
    S -->|"Uses"| HS["HandlerService"]
    S -->|"Uses"| FS["FilterService"]
    
    subgraph "Request Flow"
        C -->|"Messages"| S
        S -->|"Responses"| C
    end
```

Sources: [lib/components/connector.js:50-69](), [lib/components/connector.js:32-38]()

### Event Integration

The Connector fires and listens for various events:

| Event | Description |
| ----- | ----------- |
| `connection` | Fired when a new client connects |
| `message` | Fired when a message is received from client |
| `disconnect` | Fired when a client disconnects |
| `error` | Fired when a connection error occurs |
| `bind` | Fired when a session is bound to a user ID |
| `unbind` | Fired when a session is unbound from a user ID |
| `closed` | Fired when a session is closed |

Sources: [lib/components/connector.js:74-75](), [lib/components/connector.js:238-255](), [lib/components/connector.js:346-364]()

## Configuration Options

The Connector component supports various configuration options:

| Option | Type | Description |
| ------ | ---- | ----------- |
| `connector` | Object/Function | The connector implementation or factory function |
| `encode` | Function | Custom message encoding function |
| `decode` | Function | Custom message decoding function |
| `useCrypto` | Boolean | Enable/disable RSA encryption |
| `useHostFilter` | Boolean | Enable/disable IP-based filtering |
| `useAsyncCoder` | Boolean | Use asynchronous encoding/decoding |
| `blacklistFun` | Function | Function to dynamically get blacklist |
| `useDict` | Boolean | Use dictionary for route compression |
| `useProtobuf` | Boolean | Use Protocol Buffers for serialization |

Sources: [lib/components/connector.js:19-43]()

## DefaultConnector Selection

If no connector is specified in the configuration, the system will use a default Socket.IO connector:

```javascript
// Default connector selection logic
var getDefaultConnector = function(app, opts) {
  var DefaultConnector = require('../connectors/sioconnector');
  var curServer = app.getCurServer();
  return new DefaultConnector(curServer.clientPort, curServer.host, opts);
};
```

The connector can also be specified as a constructor function that will be called with the current server's client port, host, and options.

Sources: [lib/components/connector.js:155-173]()

## Summary

The Connector System in Pomelo provides a flexible and powerful mechanism for handling client connections and messages. It integrates with multiple components and supports various features including message encoding/decoding, security, and connection monitoring. Understanding the Connector System is essential for developing and deploying Pomelo applications effectively.

---

# Page: Hybrid Connector

# Hybrid Connector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/connectors/hybrid/switcher.js
- lib/connectors/hybrid/tcpprocessor.js
- lib/connectors/hybrid/tcpsocket.js
- lib/connectors/hybrid/wsprocessor.js
- lib/connectors/hybridconnector.js
- lib/connectors/hybridsocket.js

</details>



## Purpose and Scope

The Hybrid Connector is a specialized connector component in Pomelo that enables simultaneous support for both WebSocket and TCP protocols through a single port. It provides protocol detection and automatic switching to handle different types of client connections, allowing game developers to support both web browser clients (via WebSocket) and native clients (via TCP) with a single server implementation.

For information about the Socket.IO-based connector implementation, see [Socket.IO Connector](#4.3).

Sources: [lib/connectors/hybridconnector.js:15-18]()

## Architecture Overview

The Hybrid Connector uses a detection mechanism to distinguish between WebSocket and TCP connections, directing each to the appropriate protocol handler while providing a unified interface for the application layer.

```mermaid
graph TD
    subgraph "Client Connections"
        WebClient["Web Client"]
        NativeClient["Native Client"]
    end

    subgraph "HybridConnector"
        Connector["Connector"]
        Switcher["Switcher"]
        
        subgraph "Protocol Processors"
            WSProcessor["WSProcessor"]
            TCPProcessor["TCPProcessor"]
        end
        
        subgraph "Socket Wrappers"
            WebSocket["WebSocket"]
            TCPSocket["TCPSocket"]
            HybridSocket["HybridSocket"]
        end
    end

    WebClient -->|"WebSocket/HTTP"| Connector
    NativeClient -->|"TCP"| Connector
    
    Connector --> Switcher
    Switcher --> WSProcessor
    Switcher --> TCPProcessor
    
    WSProcessor --> WebSocket
    TCPProcessor --> TCPSocket
    
    WebSocket --> HybridSocket
    TCPSocket --> HybridSocket
    
    HybridSocket --> Application["Pomelo Application"]
```

Sources: 
- [lib/connectors/hybridconnector.js:19-39]()
- [lib/connectors/hybrid/switcher.js:16-44]()

## Connection Flow

The Hybrid Connector handles new connections through a protocol detection and switching mechanism:

```mermaid
sequenceDiagram
    participant Client
    participant Connector["HybridConnector"]
    participant Switcher
    participant WSProcessor["WSProcessor"]
    participant TCPProcessor["TCPProcessor"]
    participant Socket["HybridSocket"]
    
    Client->>Connector: Connect to server
    Connector->>Switcher: Create Switcher
    Switcher->>Switcher: Listen for connections
    Client->>Switcher: Send first data packet
    
    Switcher->>Switcher: Examine first data
    
    alt HTTP Methods detected
        Switcher->>WSProcessor: Process as WebSocket
        WSProcessor->>Socket: Create HybridSocket
    else Binary data
        Switcher->>TCPProcessor: Process as TCP
        TCPProcessor->>Socket: Create HybridSocket
    end
    
    Socket->>Socket: Setup command handlers
    Socket->>Connector: Emit 'connection' event
    Connector->>Client: Continue protocol-specific communication
```

When a client connects to the server, the Switcher waits for the first data packet to determine the protocol. If the data starts with HTTP methods (GET, POST, etc.), it's processed as a WebSocket connection. Otherwise, it's handled as a TCP connection.

Sources:
- [lib/connectors/hybridconnector.js:46-82]()
- [lib/connectors/hybrid/switcher.js:49-95]()

## Key Components

### Connector

The main `Connector` class initializes and manages all components. It:
- Creates TCP/TLS server
- Initializes the protocol switcher
- Registers command handlers (handshake, heartbeat, kick)
- Provides encoding/decoding functionality

Sources: [lib/connectors/hybridconnector.js:19-39]()

### Switcher

The `Switcher` is responsible for determining whether an incoming connection is WebSocket or TCP:

- Listens to connections from the underlying TCP/TLS server
- Examines the first data packet from each connection
- Routes the connection to either WSProcessor or TCPProcessor
- Handles connection timeouts

```mermaid
flowchart TD
    Server["TCP/TLS Server"] -->|"New Connection"| Switcher
    Switcher -->|"First Data Packet"| DataCheck{"HTTP Method?"}
    DataCheck -->|"Yes (GET, POST, etc.)"| WSProcessor["WSProcessor"]
    DataCheck -->|"No (Binary Data)"| TCPProcessor["TCPProcessor"]
    WSProcessor --> WebSocket["WebSocket Connection"]
    TCPProcessor --> TCPSocket["TCP Connection"]
```

Sources: 
- [lib/connectors/hybrid/switcher.js:21-95]()

### Socket Implementations

#### HybridSocket

`HybridSocket` provides a uniform interface for both WebSocket and TCP connections. It:
- Wraps both types of socket connections
- Handles message encoding/decoding
- Manages connection states
- Processes message packages
- Emits events for handshake, heartbeat, etc.

Sources: [lib/connectors/hybridsocket.js:13-140]()

#### TCPSocket

`TCPSocket` provides additional functionality specific to TCP connections:
- Handles package framing and parsing
- Implements a state machine for reading package headers and bodies
- Ensures packets are properly assembled before processing
- Follows the Pomelo protocol package format

Sources: [lib/connectors/hybrid/tcpsocket.js:10-200]()

## Protocol Detection

The protocol detection mechanism in the Switcher examines the first bytes of data from a connection:

```mermaid
flowchart LR
    Connection["New Connection"] --> FirstData["First Data Packet"]
    FirstData --> Examine["Examine First 4 Bytes"]
    Examine --> IsHttp{"Starts with HTTP Method?"}
    IsHttp -->|"Yes (GET, POST, etc.)"| WS["WebSocket Path"]
    IsHttp -->|"No"| TCP["TCP Path"]
    
    subgraph "WebSocket Processing"
        WS --> WSProcessor
        WSProcessor --> Upgrade["HTTP Upgrade"]
        Upgrade --> WSConnection["WebSocket Connection"]
    end
    
    subgraph "TCP Processing"
        TCP --> TCPProcessor
        TCPProcessor --> TCPSocket
        TCPSocket --> PackageReassembly["Package Reassembly"]
    end
```

HTTP methods detected include: GET, POST, DELETE, PUT, HEAD.

Sources: 
- [lib/connectors/hybrid/switcher.js:85-95]()
- [lib/connectors/hybrid/switcher.js:7-9]()

## Configuration Options

The Hybrid Connector supports several configuration options:

| Option | Type | Description |
|--------|------|-------------|
| `useDict` | Boolean | Enable route compression using dictionaries |
| `useProtobuf` | Boolean | Enable Protocol Buffers for message serialization |
| `distinctHost` | Boolean | Bind to a specific host instead of all interfaces |
| `ssl` | Object | SSL/TLS options for secure connections |
| `timeout` | Number | Connection timeout in seconds (default: 90) |
| `setNoDelay` | Boolean | Set TCP_NODELAY socket option for TCP connections |
| `closeMethod` | String | Method used to close socket ('end' or 'destroy') |

Sources: 
- [lib/connectors/hybridconnector.js:19-39]()
- [lib/connectors/hybrid/switcher.js:16-28]()

## Usage and Integration

The Hybrid Connector is automatically initialized by the Pomelo framework when specified in the app configuration. The connector handles the following key processes:

### Initialization

The connector is started with:
```javascript
connector.start(callback)
```

This creates the TCP/TLS server, initializes the switcher, and begins listening on the specified port.

### Message Processing

Messages follow this flow:
1. Client sends data to server
2. Switcher directs to appropriate processor
3. Processor creates socket and emits 'connection' event
4. Socket decodes message using Pomelo protocol
5. Message is handled by appropriate command handler or passed to the application

### Protocol Commands

The connector handles several protocol-specific commands:

| Command | Purpose |
|---------|---------|
| Handshake | Initial connection setup and protocol negotiation |
| Heartbeat | Connection keepalive and detection of disconnections |
| Kick | Force disconnection of clients |

Sources: 
- [lib/connectors/hybridconnector.js:8-10]()
- [lib/connectors/hybridconnector.js:46-82]()

## Common Operations

### Starting the Connector

```javascript
var connector = new Connector(port, host, opts);
connector.start(function() {
  // connector started
});
```

### Stopping the Connector

```javascript
connector.stop(force, function() {
  // connector stopped
});
```

Sources: [lib/connectors/hybridconnector.js:84-89]()

## Thread Safety and Performance Considerations

The Hybrid Connector uses Node.js's single-threaded event loop model. Connections are managed asynchronously, which allows the connector to handle thousands of concurrent connections efficiently. For TCP connections, the `setNoDelay` option can be used to improve performance for real-time applications by disabling Nagle's algorithm.

Sources: 
- [lib/connectors/hybrid/switcher.js:27-28]()
- [lib/connectors/hybrid/switcher.js:67-70]()

---

# Page: Socket.IO Connector

# Socket.IO Connector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/connectors/sioconnector.js
- template/game-server/app.js.sio
- template/web-server/public/index.html.sio
- template/web-server/public/js/lib/pomeloclient.js
- template/web-server/public/js/lib/socket.io.js

</details>



The Socket.IO Connector is a component in the Pomelo framework that manages low-level connections and protocol communications between server and client using Socket.IO. This connector implementation enables Pomelo applications to leverage Socket.IO's features including real-time bidirectional event-based communication, automatic reconnection, and support for various transport methods.

For information about other connector implementations, see [Connector System](#4.1) and [Hybrid Connector](#4.2).

## 1. Overview

The Socket.IO Connector serves as a bridge between Socket.IO clients and the Pomelo server framework. It manages WebSocket connections using the Socket.IO library, enabling real-time communication with browser-based clients.

```mermaid
graph TD
    subgraph "Connection Layer"
        Client["Client Browser"] -->|"WebSocket/Polling"| SIO["Socket.IO"]
        SIO -->|"Events"| SIOC["SioConnector"]
        SIOC -->|"Abstracts"| PCON["Pomelo Connection"]
    end
    
    subgraph "Pomelo Framework"
        PCON -->|"Creates"| Session["Session"]
        PCON -->|"Routes to"| Handler["Request Handler"]
    end
```

Sources: [lib/connectors/sioconnector.js:1-142](), [template/game-server/app.js.sio:1-29]()

## 2. Implementation Details

The Socket.IO Connector is implemented as a JavaScript class that extends EventEmitter. It follows Pomelo's connector interface pattern, providing methods for starting, stopping, and message encoding/decoding.

### 2.1 Class Structure

```mermaid
classDiagram
    EventEmitter <|-- SioConnector
    SioConnector --> SioSocket
    SioConnector --> "socket.io"
    
    class SioConnector {
        -port: Number
        -host: String
        -opts: Object
        -heartbeats: Boolean
        -closeTimeout: Number
        -heartbeatTimeout: Number
        -heartbeatInterval: Number
        +constructor(port, host, opts)
        +start(cb)
        +stop(force, cb)
        +encode(reqId, route, msg)
        +decode(msg)
    }
    
    class SioSocket {
        -id: Number
        -socket: Socket.IO_Socket
        +send(msg)
        +disconnect()
        +emit(event, data)
    }
    
    class EventEmitter {
        +on(event, listener)
        +emit(event, ...args)
    }
```

Sources: [lib/connectors/sioconnector.js:1-33]()

### 2.2 Connection Flow

When a client connects to a Pomelo server using Socket.IO:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant SIO as "Socket.IO Server"
    participant SioConnector as "SioConnector"
    participant SioSocket as "SioSocket"
    participant PomeloApp as "Pomelo Application"
    
    Client->>SIO: Connect()
    SIO->>SioConnector: "connection" event
    SioConnector->>SioSocket: Create new SioSocket(id, socket)
    SioConnector->>PomeloApp: Emit "connection" with SioSocket
    PomeloApp->>PomeloApp: Create session for connection
    Client->>SIO: Send message
    SIO->>SioSocket: Data event
    SioSocket->>PomeloApp: Process message
    PomeloApp->>SioSocket: Send response
    SioSocket->>Client: Deliver response
```

Sources: [lib/connectors/sioconnector.js:38-73]()

## 3. Configuration

The Socket.IO Connector can be configured with various options to customize its behavior. These settings are passed to the connector when it's configured in the Pomelo application.

### 3.1 Configuration Options

| Option | Description | Default Value |
|--------|-------------|---------------|
| connector | The connector type | pomelo.connectors.sioconnector |
| transports | Transport methods to allow | ['websocket', 'polling'] |
| heartbeats | Enable heartbeat mechanism | true |
| closeTimeout | Time to wait before closing connection (ms) | 60 * 1000 |
| heartbeatTimeout | Time to wait for heartbeat response (ms) | 60 * 1000 |
| heartbeatInterval | Interval between heartbeats (ms) | 25 * 1000 |

### 3.2 Example Configuration

```javascript
app.configure('production|development', 'connector', function(){
  app.set('connectorConfig', {
    connector: pomelo.connectors.sioconnector,
    transports: ['websocket', 'polling'],
    heartbeats: true,
    closeTimeout: 60 * 1000,
    heartbeatTimeout: 60 * 1000,
    heartbeatInterval: 25 * 1000
  });
});
```

Sources: [template/game-server/app.js.sio:9-21]()

## 4. Message Handling

The Socket.IO Connector implements custom protocols for encoding and decoding messages between clients and the server. This ensures consistent message formatting and handling across the system.

### 4.1 Message Format

The message protocol format is as follows:

```mermaid
graph TD
    subgraph "Package Format"
        ID["Message ID<br>(4 bytes)"] -->|"Followed by"| RL["Route Length<br>(1 byte)"]
        RL -->|"Followed by"| Route["Route<br>(Route Length bytes)"]
        Route -->|"Followed by"| Body["Message Body<br>(Remaining bytes)"]
    end
```

Sources: [lib/connectors/sioconnector.js:83-119]()

### 4.2 Encoding and Decoding

The Socket.IO Connector provides methods for encoding and decoding messages:

- `encode(reqId, route, msg)` - Composes request/response messages
- `decode(msg)` - Parses incoming messages into structured objects

For requests with an ID (typically client-to-server), the connector composes a response with the ID. For push messages (server-to-client), it composes a message without an ID.

Sources: [lib/connectors/sioconnector.js:83-142]()

## 5. Client Integration

To connect to a Pomelo server using the Socket.IO Connector, clients must use Socket.IO and the Pomelo client library.

### 5.1 Browser Client Example

```javascript
// Initialize Pomelo client
pomelo.init({
  host: host,
  port: port,
  log: true
}, function() {
  // Send request to server
  pomelo.request("connector.entryHandler.entry", "hello pomelo", function(data) {
    console.log(data.msg);
  });
});
```

The Pomelo client library handles establishing the Socket.IO connection and provides a simplified API for requesting and receiving data from the server.

Sources: [template/web-server/public/index.html.sio:19-33](), [template/web-server/public/js/lib/pomeloclient.js:325-368]()

## 6. Implementation Details

### 6.1 Starting the Connector

When the Socket.IO Connector is started, it initializes a Socket.IO server attached to an HTTP server. It configures transport options, heartbeat settings, and sets up event listeners for new connections.

```mermaid
flowchart TD
    A["start()"] --> B["Create HTTP Server"]
    B --> C["Initialize Socket.IO with server"]
    C --> D["Configure Socket.IO settings"]
    D --> E["Listen for connections"]
    E --> F["Create SioSocket for each connection"]
    F --> G["Emit 'connection' event"]
```

Each new connection results in a new `SioSocket` instance, which is passed to the Pomelo application to manage that client connection.

Sources: [lib/connectors/sioconnector.js:38-73]()

### 6.2 Message Processing

The message processing flow illustrates how data moves through the Socket.IO Connector:

```mermaid
flowchart TD
    A["Client sends message"] --> B["Socket.IO receives data"]
    B --> C["SioSocket processes data"]
    C --> D["Connector.decode() parses message"]
    D --> E["Extract message ID, route, and body"]
    E --> F["Deliver to Pomelo handlers"]
    F --> G["Generate response"]
    G --> H["Connector.encode() formats response"]
    H --> I["SioSocket sends to client"]
```

Sources: [lib/connectors/sioconnector.js:83-142]()

## 7. Heartbeat Management

The Socket.IO Connector includes heartbeat functionality to maintain and monitor active connections. This helps detect when clients disconnect unexpectedly.

| Setting | Purpose | Configuration |
|---------|---------|--------------|
| heartbeats | Enable/disable heartbeat | Boolean value |
| heartbeatTimeout | Maximum time to wait for heartbeat response | Milliseconds |
| heartbeatInterval | Time between heartbeat checks | Milliseconds |

The heartbeat mechanism helps ensure that disconnected clients are properly cleaned up, preventing resource leaks and maintaining an accurate picture of connected users.

Sources: [lib/connectors/sioconnector.js:22-28](), [template/game-server/app.js.sio:16-19]()

## 8. Comparison with Other Connectors

| Feature | Socket.IO Connector | Hybrid Connector |
|---------|---------------------|------------------|
| Protocol | Socket.IO | WebSocket/TCP |
| Browser Support | Excellent (with fallbacks) | Limited to WebSocket-capable browsers |
| Fallback Transports | WebSocket, polling, JSONP | None |
| Automatic Reconnection | Yes | Requires implementation |
| Connection Overhead | Higher | Lower |
| Use Case | Browser clients with varying capabilities | High-performance requirements |

For high-performance game servers or applications where WebSocket is guaranteed to be available, the [Hybrid Connector](#4.2) may provide better performance. The Socket.IO Connector is ideal for web applications where broad browser support is required.

Sources: [lib/connectors/sioconnector.js:1-142]()

---

# Page: Heartbeat and Connection Maintenance

# Heartbeat and Connection Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/connectors/commands/heartbeat.js
- lib/connectors/commands/kick.js
- lib/connectors/siosocket.js

</details>



## Purpose and Scope

This document describes Pomelo's heartbeat mechanism and connection maintenance system, which ensures reliable communication between clients and servers and properly handles disconnections. Heartbeats detect failed connections when clients become unresponsive, allowing the server to free resources and maintain system stability.

For information about connectors that establish initial connections, see [Connector System](#4.1), [Hybrid Connector](#4.2), and [Socket.IO Connector](#4.3). For session management details after connections are established, see [Session Management](#5).

## Heartbeat Mechanism Overview

The heartbeat system periodically sends messages between client and server to verify the connection is alive. Pomelo implements a server-side heartbeat command handler that responds to client heartbeats and monitors for timeouts.

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "Socket" as S
    participant "HeartbeatCommand" as HC
    
    Note over C, HC: Heartbeat cycle
    C->>S: Send heartbeat packet
    S->>HC: handle(socket)
    HC->>HC: Clear previous timeout
    HC->>S: sendRaw(HEARTBEAT packet)
    HC->>HC: Set timeout timer
    
    Note over C, HC: If client responds...
    C->>S: Send next heartbeat
    S->>HC: handle(socket) again
    HC->>HC: Clear previous timeout
    HC->>S: sendRaw(HEARTBEAT packet)
    HC->>HC: Reset timeout timer
    
    Note over C, HC: If client fails to respond...
    HC->>HC: Timeout expires
    HC->>S: socket.disconnect()
    S->>C: Connection closed
```

Sources: [lib/connectors/commands/heartbeat.js:28-56]()

## Heartbeat Command Implementation

The heartbeat command is implemented in the `Command` class, which is initialized with configuration options and maintains the state of client connections.

### Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| heartbeat | Heartbeat interval in seconds (converted to milliseconds) | No default, must be specified |
| timeout | Maximum time to wait for heartbeat response (milliseconds) | 2 × heartbeat interval |
| disconnectOnTimeout | Whether to disconnect clients on timeout | true |

The command maintains two internal collections:
- `timeouts`: Maps socket IDs to their timeout timers
- `clients`: Tracks connected client sockets

Sources: [lib/connectors/commands/heartbeat.js:4-24]()

### Heartbeat Handling Process

When a heartbeat message is received from a client, the command:

1. Registers the socket for cleanup on disconnect/error events (if first heartbeat)
2. Clears any existing timeout timer for the socket
3. Sends a heartbeat response packet
4. Sets a new timeout timer to detect if the client becomes unresponsive

```mermaid
flowchart TD
    A["handle(socket)"] --> B{"Is heartbeat\nenabled?"}
    B -->|"No"| C["Return (do nothing)"]
    B -->|"Yes"| D{"First heartbeat\nfrom this client?"}
    D -->|"Yes"| E["Register disconnect/error\nhandlers for cleanup"]
    D -->|"No"| F{"disconnectOnTimeout\nenabled?"}
    E --> F
    F -->|"Yes"| G["Clear existing timeout"]
    F -->|"No"| H["Send heartbeat response"]
    G --> H
    H --> I{"disconnectOnTimeout\nenabled?"}
    I -->|"Yes"| J["Set timeout timer\nfor disconnection"]
    I -->|"No"| K["Done"]
    J --> K
```

Sources: [lib/connectors/commands/heartbeat.js:28-56]()

## Timeout and Disconnection Handling

When a client fails to respond within the configured timeout period, the server can automatically disconnect it:

1. A timeout timer is set when responding to each heartbeat
2. If no new heartbeat is received before the timer expires, the socket is disconnected
3. The timer ID is stored in the `timeouts` map, keyed by socket ID
4. When a new heartbeat arrives, the previous timer is cleared using the `clear` method

```mermaid
flowchart TD
    A["Client heartbeat received"] --> B["Server responds"]
    B --> C["Set timeout timer"]
    C --> D{"New heartbeat\nreceived before\ntimeout?"}
    D -->|"Yes"| E["Clear timeout timer"]
    E --> B
    D -->|"No"| F["Timeout triggered"]
    F --> G["Log timeout event"]
    G --> H["Disconnect socket"]
    H --> I["Clean up resources"]
```

Sources: [lib/connectors/commands/heartbeat.js:50-64]()

### Resource Cleanup

The heartbeat command ensures proper cleanup of resources when connections terminate:

- The `clear` method removes a specific timeout timer
- The `clearTimers` function is registered as a handler for both 'disconnect' and 'error' socket events
- When triggered, it removes both the client entry and any associated timeout

Sources: [lib/connectors/commands/heartbeat.js:58-73]()

## Client Disconnection and Kick Mechanism

Besides detecting client disconnections through heartbeat timeouts, Pomelo also provides a mechanism to actively disconnect clients:

### Socket Disconnection

The Socket implementation (shown here for Socket.IO) provides a `disconnect` method that closes the connection after checking if it's already closed.

```mermaid
stateDiagram-v2
    [*] --> ST_INITED: Socket created
    ST_INITED --> ST_CLOSED: disconnect() called
    ST_CLOSED --> [*]: Resources released
    
    note right of ST_INITED
        State where normal communication
        can occur, including heartbeats
    end note
    
    note right of ST_CLOSED
        Socket closed, no further
        communication possible
    end note
```

Sources: [lib/connectors/siosocket.js:48-55]()

### Kick Command

The kick command allows the server to forcibly disconnect a client while providing a reason:

1. It encodes a kick packet with a reason message
2. Sends the packet to the client
3. Client receives the kick reason before disconnection

This is useful for administrative actions or when server-side validation detects issues with a client's behavior.

Sources: [lib/connectors/commands/kick.js:3-11]()

## Integrating Heartbeats in a Pomelo Application

When configuring connectors in your Pomelo application, you can specify heartbeat settings:

```javascript
// Example connector configuration
app.set('connectorConfig', {
  connector: pomelo.connectors.hybridconnector,
  heartbeat: 30,        // Check every 30 seconds
  timeout: 70,          // Disconnect if no response for 70 seconds
  disconnectOnTimeout: true
});
```

The heartbeat component will be automatically initialized with these settings when the connector is created.

## Best Practices

1. **Balanced Timing**: Set heartbeat intervals that balance between quick detection of disconnections and minimizing network traffic
2. **Proper Timeout**: Configure timeout values longer than heartbeat intervals (typically 2-3x) to account for network latency
3. **Client Implementation**: Ensure clients properly implement heartbeat responses
4. **Monitoring**: Log and monitor heartbeat failures to identify potential network issues
5. **Resource Management**: Consider the memory impact of tracking heartbeats for many connections

Sources: [lib/connectors/commands/heartbeat.js]()

## Connection Maintenance Workflow

The complete connection maintenance lifecycle includes:

```mermaid
flowchart TD
    A["Client connects"] --> B["Connection established"]
    B --> C["Heartbeat mechanism activated"]
    
    C --> D{"Regular heartbeat\nexchanges"}
    D -->|"Successful"| D
    
    D -->|"Timeout"| E["Server detects\nnon-responsive client"]
    E --> F["Automatic disconnection"]
    
    D -->|"Server decision"| G["Server initiates kick"]
    G --> H["Kick reason sent to client"]
    H --> I["Client disconnected"]
    
    D -->|"Client decision"| J["Client initiates disconnect"]
    J --> K["Socket disconnect event triggered"]
    
    F --> L["Cleanup resources"]
    I --> L
    K --> L
    
    L --> M["Connection terminated"]
```

This workflow ensures that connections are properly maintained while active and properly cleaned up when terminated, whether by timeout, server decision, or client action.

Sources: [lib/connectors/commands/heartbeat.js](), [lib/connectors/commands/kick.js](), [lib/connectors/siosocket.js]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/common/remote/frontend/sessionRemote.js
- lib/common/service/backendSessionService.js
- lib/common/service/sessionService.js
- lib/components/backendSession.js
- test/service/sessionService.js

</details>



## Purpose and Scope

This document explains how user sessions are managed in the Pomelo framework. Sessions represent the state of connected clients and allow servers to track user information and communicate with specific clients. This page covers the session lifecycle, how sessions are maintained across frontend and backend servers, and the key APIs for working with sessions.

For information about client connections, see [Connection Management](#4). For details on how messages are sent between clients and servers using channels, see [Messaging and Channels](#6).

## Overview of Session Architecture

Sessions in Pomelo follow a distributed model aligned with the framework's frontend/backend architecture:

- **Frontend Sessions**: Actual session objects created and maintained on frontend servers
- **Backend Sessions**: Proxy objects that allow backend servers to interact with sessions

```mermaid
graph TD
    subgraph "Client Side"
        Client["Client"]
    end
    
    subgraph "Frontend Server"
        SS["SessionService"] -->|"creates/manages"| Session["Session"]
        Session -->|"exposes as"| FS["FrontendSession"]
        SR["SessionRemote"] -->|"provides RPC access"| Session
    end
    
    subgraph "Backend Server"
        BSS["BackendSessionService"] -->|"creates/manages"| BS["BackendSession"]
    end
    
    Client <-->|"socket connection"| Session
    BS <-->|"RPC calls"| SR
```

Sources: [lib/common/service/sessionService.js:23-30](), [lib/common/service/sessionService.js:431-452](), [lib/common/service/backendSessionService.js:22-33]()

## Session Classes

Pomelo provides three distinct session classes, each serving a specific purpose in the architecture:

### 1. Session

The internal session class created on frontend servers that maintains the actual connection to clients.

Key properties:
- `id`: Unique session identifier
- `frontendId`: ID of the frontend server hosting the session
- `uid`: User ID (set after binding)
- `settings`: Custom key-value pairs
- `__socket__`: The actual socket connection to the client

### 2. FrontendSession

A wrapper around the internal Session object exposed to application code on frontend servers.

```mermaid
classDiagram
    class Session {
        +id
        +frontendId
        +uid
        +settings
        -__socket__
        -__sessionService__
        -__state__
        +bind(uid)
        +unbind(uid)
        +set(key, value)
        +get(key)
        +send(msg)
        +closed(reason)
        +toFrontendSession()
    }
    
    class FrontendSession {
        +id
        +frontendId
        +uid
        +settings
        -__session__
        +bind(uid, cb)
        +unbind(uid, cb)
        +set(key, value)
        +get(key)
        +push(key, cb)
        +pushAll(cb)
        +export()
    }
    
    class BackendSession {
        +id
        +frontendId
        +uid
        +settings
        -__sessionService__
        +bind(uid, cb)
        +unbind(uid, cb)
        +set(key, value)
        +get(key)
        +push(key, cb)
        +pushAll(cb)
    }
    
    Session --> FrontendSession : creates
    BackendSession ..> FrontendSession : proxies
```

Sources: [lib/common/service/sessionService.js:431-452](), [lib/common/service/sessionService.js:557-617](), [lib/common/service/backendSessionService.js:216-311]()

## SessionService

The `SessionService` is a core component that manages client sessions on frontend servers. It is responsible for creating, storing, retrieving, and removing sessions.

### Key Data Structures

```mermaid
graph TD
    SS["SessionService"] -->|"stores"| Sessions["sessions: Map(sid → Session)"]
    SS -->|"stores"| UidMap["uidMap: Map(uid → Session[])"]
    
    Sessions -->|"contains"| S1["Session(id=1)"]
    Sessions -->|"contains"| S2["Session(id=2)"]
    Sessions -->|"contains"| S3["Session(id=3)"]
    
    UidMap -->|"contains"| U1["uid1: [Session]"]
    UidMap -->|"contains"| U2["uid2: [Session]"]
    
    U1 -->|"references"| S1
    U2 -->|"references"| S2
    U2 -->|"references"| S3
```

Sources: [lib/common/service/sessionService.js:23-30]()

### Core Operations

#### Session Creation

```javascript
// Create a new session when a client connects
var session = sessionService.create(sid, frontendId, socket);
```

The created session is stored in the `sessions` map using its ID as the key.

Sources: [lib/common/service/sessionService.js:44-49]()

#### Binding to User ID

When a user authenticates, their session is bound to their user ID:

```javascript
sessionService.bind(sid, uid, function(err) {
  if (err) {
    // Handle error
  }
  // User successfully bound to session
});
```

This operation:
1. Links the session with the user ID
2. Adds the session to the `uidMap` under the user ID
3. Sets the session's `uid` property

Sources: [lib/common/service/sessionService.js:57-108]()

#### Session Lookup

Sessions can be retrieved by session ID or user ID:

```javascript
// Get by session ID
var session = sessionService.get(sid);

// Get by user ID
var sessions = sessionService.getByUid(uid);
```

Sources: [lib/common/service/sessionService.js:163-178]()

#### Sending Messages

Messages can be sent to specific sessions or to all sessions of a user:

```javascript
// Send to specific session
sessionService.sendMessage(sid, message);

// Send to all sessions of a user
sessionService.sendMessageByUid(uid, message);
```

Sources: [lib/common/service/sessionService.js:339-373]()

#### Kicking Users

Users can be kicked by user ID or session ID:

```javascript
// Kick all sessions of a user
sessionService.kick(uid, reason, function(err) {
  // Sessions kicked
});

// Kick specific session
sessionService.kickBySessionId(sid, reason, function(err) {
  // Session kicked
});
```

Kicking a session:
1. Closes the session
2. Removes it from the `sessions` map and `uidMap`
3. Disconnects the underlying socket

Sources: [lib/common/service/sessionService.js:253-310]()

## Session Lifecycle

The lifecycle of a session in Pomelo follows these stages:

```mermaid
stateDiagram-v2
    [*] --> Created: "new Session(sid, frontendId, socket)"
    Created --> Bound: "session.bind(uid)"
    Bound --> DataAdded: "session.set(key, value)"
    DataAdded --> DataAdded: "More data operations"
    DataAdded --> Closed: "session.closed(reason)"
    Bound --> Closed: "session.closed(reason)"
    Created --> Closed: "session.closed(reason)"
    Closed --> [*]: "socket.disconnect()"
```

Sources: [lib/common/service/sessionService.js:431-552]()

## Backend Session Management

Backend servers interact with sessions through the `BackendSessionService` and `BackendSession` classes. These provide a way for backend game logic to access and modify session data that is physically stored on frontend servers.

### BackendSessionService

The `BackendSessionService` provides methods to:
- Get sessions from frontend servers by ID or user ID
- Bind or unbind users to sessions
- Push data changes to frontend sessions
- Kick users from frontend servers

All operations are performed through RPC calls to the `sessionRemote` service on frontend servers.

Sources: [lib/common/service/backendSessionService.js:22-194](), [lib/common/remote/frontend/sessionRemote.js:7-86]()

### BackendSession

The `BackendSession` class is a proxy object that represents a frontend session on a backend server. Key characteristics:

1. Changes to `settings` are local only (not automatically sent to frontend)
2. Changes must be explicitly pushed using `push()` or `pushAll()` methods
3. The session provides the same interface as `FrontendSession` but works through RPC

```javascript
// Example: Updating a session from a backend server
backendSession.set('gold', 100);  // Local change only
backendSession.push('gold', function(err) {
  // Change has been pushed to frontend session
});

// Or push all changes at once
backendSession.pushAll(function(err) {
  // All changes pushed to frontend
});
```

Sources: [lib/common/service/backendSessionService.js:216-298]()

## Session Communication Flow

This diagram illustrates how a typical session interaction works between frontend and backend servers:

```mermaid
sequenceDiagram
    participant Client
    participant FrontendServer
    participant BackendServer
    
    Client->>FrontendServer: Connect
    FrontendServer->>FrontendServer: sessionService.create(sid, frontendId, socket)
    
    Client->>FrontendServer: Login with uid
    FrontendServer->>FrontendServer: sessionService.bind(sid, uid)
    
    Client->>FrontendServer: Request (route)
    FrontendServer->>BackendServer: RPC to backend handler
    
    BackendServer->>FrontendServer: backendSessionService.get(frontendId, sid)
    FrontendServer-->>BackendServer: Session data
    
    BackendServer->>BackendServer: backendSession.set('score', 1000)
    BackendServer->>FrontendServer: backendSession.push('score')
    
    BackendServer-->>FrontendServer: Response
    FrontendServer-->>Client: Response
    
    FrontendServer->>Client: session.send(notification)
```

Sources: [lib/common/service/sessionService.js:339-373](), [lib/common/service/backendSessionService.js:44-193]()

## Single Session Mode

Pomelo supports a "single session" mode where each user ID can only be bound to one session at a time. This is configured when creating the `SessionService`:

```javascript
var sessionService = new SessionService({singleSession: true});
```

When enabled, attempts to bind a user ID to a session will fail if the user ID is already bound to another active session.

Sources: [lib/common/service/sessionService.js:23-28](), [lib/common/service/sessionService.js:83-88]()

## Best Practices

1. **Separate session attributes based on persistence needs**:
   - Store temporary data in sessions
   - Store permanent data in databases

2. **Push selectively from backend sessions**:
   - Use `push()` for individual keys when possible
   - Use `pushAll()` only when necessary

3. **Handle session closed events**:
   - Listen for `closed` events to clean up resources
   - Clear any cached references to closed sessions

4. **Use sessions for message routing**:
   - Sessions provide a direct communication channel to clients
   - Use `session.send()` for targeted messages

5. **Be cautious with session.uid**:
   - Always verify a session is bound before using the uid
   - Check for null uid when needed

Sources: [lib/common/service/sessionService.js:432-552](), [lib/common/service/backendSessionService.js:216-298]()

## Session Data Management Table

| Operation | Frontend Session | Backend Session | Notes |
|-----------|------------------|----------------|-------|
| Create | `sessionService.create()` | `backendSessionService.create()` | Frontend creates real sessions, backend creates proxies |
| Get | `sessionService.get(sid)` | `backendSessionService.get(frontendId, sid, cb)` | Backend uses async callbacks due to RPC |
| Get by UID | `sessionService.getByUid(uid)` | `backendSessionService.getByUid(frontendId, uid, cb)` | Returns array of sessions |
| Set data | `session.set(key, value)` | `backendSession.set(key, value)` | Backend changes are local only |
| Get data | `session.get(key)` | `backendSession.get(key)` | Retrieves from settings object |
| Push changes | `frontendSession.push(key)` | `backendSession.push(key)` | Synchronizes with real session |
| Bind user | `session.bind(uid)` | `backendSession.bind(uid, cb)` | Associates session with user ID |
| Kick | `sessionService.kick(uid)` | `backendSessionService.kickByUid(frontendId, uid)` | Disconnects user sessions |

Sources: [lib/common/service/sessionService.js:44-409](), [lib/common/service/backendSessionService.js:44-193]()

---

# Page: Session Service

# Session Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/common/remote/frontend/sessionRemote.js
- lib/common/service/sessionService.js

</details>



The Session Service is a core component of the Pomelo framework that manages client sessions in frontend servers. It maintains the relationship between client connections and user information, providing mechanisms for creating, retrieving, and managing sessions, as well as sending messages to clients and handling user authentication through session binding. For information about backend session management, see [Backend Session](#5.2).

## Overview

The Session Service is exclusively available in frontend servers and can be accessed through `app.get('sessionService')` or `app.sessionService`. It manages internal sessions, each associated with a client connection, and provides a mapping between session IDs, user IDs, and socket connections.

```mermaid
graph TD
    subgraph "Frontend Server"
        SS["SessionService"]
        S["Session"] -- "transforms to" --> FS["FrontendSession"]
        SS -- "manages" --> S
        Socket -- "associated with" --> S
    end

    subgraph "Backend Server"
        BS["BackendSession"] -- "represents" --> FS
    end

    Client -- "connects to" --> Socket
    FS -- "exported to" --> BS
```

Sources: [lib/common/service/sessionService.js:12-29](). [lib/common/service/sessionService.js:422-434]().

## Key Components

### SessionService

The `SessionService` class manages the collection of all active sessions in a frontend server. It maintains two primary data structures:

- `sessions`: A map of session IDs to session objects
- `uidMap`: A map of user IDs to arrays of session objects (allowing multiple sessions per user)

```mermaid
classDiagram
    class SessionService {
        -sessions: Object
        -uidMap: Object
        -singleSession: Boolean
        +create(sid, frontendId, socket)
        +bind(sid, uid, cb)
        +unbind(sid, uid, cb)
        +get(sid)
        +getByUid(uid)
        +remove(sid)
        +kick(uid, reason, cb)
        +kickBySessionId(sid, reason, cb)
        +sendMessage(sid, msg)
        +sendMessageByUid(uid, msg)
    }

    class Session {
        -id: String
        -frontendId: String
        -uid: String
        -settings: Object
        -__socket__: Socket
        -__sessionService__: SessionService
        -__state__: Number
        +bind(uid)
        +unbind(uid)
        +set(key, value)
        +get(key)
        +send(msg)
        +closed(reason)
        +toFrontendSession()
    }

    class FrontendSession {
        -id: String
        -frontendId: String
        -uid: String
        -settings: Object
        -__session__: Session
        +bind(uid, cb)
        +unbind(uid, cb)
        +set(key, value)
        +get(key)
        +push(key, cb)
        +pushAll(cb)
        +export()
    }

    SessionService --> "0..*" Session : manages
    Session --> "1" FrontendSession : creates
```

Sources: [lib/common/service/sessionService.js:23-30](). [lib/common/service/sessionService.js:431-444](). [lib/common/service/sessionService.js:557-567]().

### Session

The `Session` class represents an internal session for a client connection. It maintains:

- Basic identifiers: `id`, `frontendId`, `uid`
- Custom key-value data in `settings`
- Reference to the underlying socket connection
- Current state of the session

Sessions should not be accessed directly in handlers; instead, they are accessed through proxy classes (`FrontendSession` in frontend servers and `BackendSession` in backend servers).

Sources: [lib/common/service/sessionService.js:422-443]().

### FrontendSession

The `FrontendSession` class serves as a proxy for the `Session` class in frontend servers. It provides a limited and controlled interface to manipulate session data, allowing for:

- Binding/unbinding user IDs
- Getting/setting session attributes
- Pushing session data to backend servers

The `FrontendSession` can be exported for transmission to backend servers, containing only essential fields to minimize data transfer.

Sources: [lib/common/service/sessionService.js:557-617]().

## Session Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: create(sid, frontendId, socket)
    Created --> Bound: bind(sid, uid)
    Created --> Closed: closed(reason)
    Bound --> Unbound: unbind(sid, uid)
    Bound --> Closed: closed(reason)
    Unbound --> Bound: bind(sid, uid)
    Unbound --> Closed: closed(reason)
    Closed --> [*]: disconnect socket

    note right of Created
        State: ST_INITED
        Session created but not bound to any user
    end note

    note right of Bound
        Session bound to specific user ID
        Available in uidMap
    end note

    note right of Closed
        State: ST_CLOSED
        Removed from SessionService
        Socket disconnect scheduled
    end note
```

Sources: [lib/common/service/sessionService.js:9-10](). [lib/common/service/sessionService.js:44-49](). [lib/common/service/sessionService.js:57-108](). [lib/common/service/sessionService.js:116-152](). [lib/common/service/sessionService.js:536-552]().

## Key Operations

### Creating and Accessing Sessions

Sessions are created when clients connect to a frontend server:

```javascript
// Create a new session
sessionService.create(sid, frontendId, socket);

// Get a session by session ID
const session = sessionService.get(sid);

// Get sessions by user ID
const sessions = sessionService.getByUid(uid);
```

Sources: [lib/common/service/sessionService.js:44-49](). [lib/common/service/sessionService.js:163-165](). [lib/common/service/sessionService.js:176-178]().

### Binding and Unbinding Users

Binding associates a session with a user ID, enabling user-specific operations:

```javascript
// In frontend servers
frontendSession.bind(uid, callback);
frontendSession.unbind(uid, callback);

// In SessionService
sessionService.bind(sid, uid, callback);
sessionService.unbind(sid, uid, callback);
```

When using the `singleSession` option, the service enforces a single session per user, automatically kicking previous sessions when a new one is bound.

Sources: [lib/common/service/sessionService.js:57-108](). [lib/common/service/sessionService.js:116-152](). [lib/common/service/sessionService.js:567-584]().

### Session Data Management

Sessions can store custom data as key-value pairs:

```javascript
// Set session data
session.set('key', value);
// or
session.set({key1: value1, key2: value2});

// Get session data
const value = session.get('key');
```

Frontend sessions can push their data to backend servers:

```javascript
// Push specific key
frontendSession.push('key', callback);

// Push all settings
frontendSession.pushAll(callback);
```

Sources: [lib/common/service/sessionService.js:482-490](). [lib/common/service/sessionService.js:509-511](). [lib/common/service/sessionService.js:595-601]().

### Messaging

The Session Service provides methods to send messages to clients:

```javascript
// Send to specific session
sessionService.sendMessage(sid, message);

// Send to all sessions of a user
sessionService.sendMessageByUid(uid, message);
```

Sources: [lib/common/service/sessionService.js:339-348](). [lib/common/service/sessionService.js:359-373]().

### Kicking Users

The service can forcibly disconnect users:

```javascript
// Kick all sessions for a user
sessionService.kick(uid, reason, callback);

// Kick specific session
sessionService.kickBySessionId(sid, reason, callback);
```

Sources: [lib/common/service/sessionService.js:253-281](). [lib/common/service/sessionService.js:291-310]().

## Remote Access to Session Service

Backend servers can access the Session Service through remote procedures defined in `sessionRemote.js`:

```mermaid
graph LR
    subgraph "Backend Server"
        BC["BackendServer"] -->|"RPC call"| SR["sessionRemote"]
    end

    subgraph "Frontend Server"
        SR -->|"uses"| SS["sessionService"]
    end
```

The remote interface provides methods for:
- Binding/unbinding sessions
- Pushing session data
- Retrieving session information
- Kicking users

| Remote Method | Description |
|---------------|-------------|
| `bind` | Binds a session to a user ID |
| `unbind` | Unbinds a session from a user ID |
| `push` | Pushes a specific key-value pair to the session |
| `pushAll` | Pushes all settings to the session |
| `getBackendSessionBySid` | Gets session info by session ID |
| `getBackendSessionsByUid` | Gets all sessions for a user ID |
| `kickBySid` | Kicks a specific session |
| `kickByUid` | Kicks all sessions for a user ID |

Sources: [lib/common/remote/frontend/sessionRemote.js:11-86]().

## Integration with Pomelo Framework

The Session Service integrates with other Pomelo components to provide a complete session management solution:

```mermaid
graph TD
    subgraph "Pomelo Framework"
        App["Application"] -->|"creates"| SS["SessionService"]
        SS -->|"uses"| CS["ChannelService"]
        
        subgraph "Connection Layer"
            Connector -->|"creates sessions via"| SS
        end
        
        subgraph "Communication Layer"
            CS -->|"sends messages through"| SS
        end
        
        subgraph "RPC Layer"
            Remote -->|"accesses"| SS
        end
    end
```

- **Connector Integration**: When clients connect through the connector, new sessions are created via the Session Service
- **Channel Integration**: The Channel Service uses sessions to track channel membership and send broadcast messages
- **RPC Integration**: Backend servers access session data and operations through RPC calls

Sources: [lib/common/service/sessionService.js:12-22](). [lib/common/remote/frontend/sessionRemote.js:1-9]().

## Performance Considerations

- The Session Service maintains all sessions in memory, so memory usage scales with the number of concurrent connections
- The `singleSession` option can be used to limit users to a single session, reducing resource consumption
- Heavy usage of session data should be carefully managed, as this data is copied when exported to backend servers

Sources: [lib/common/service/sessionService.js:25-27](). [lib/common/service/sessionService.js:83-88]().

---

# Page: Backend Session

# Backend Session

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/common/service/backendSessionService.js
- lib/components/backendSession.js
- test/service/sessionService.js

</details>



The Backend Session system in Pomelo enables backend servers to interact with user sessions that are maintained on frontend servers. It provides a way to access, manipulate, and manage user session data across the distributed server architecture of Pomelo. For information about frontend session management, see [Session Service](#5.1).

## Overview

Backend sessions act as proxies for frontend sessions, allowing backend servers to read session data, make local changes, and selectively push those changes back to the frontend when needed. This separation enables efficient session management in Pomelo's distributed architecture.

```mermaid
graph TB
    subgraph "Frontend Server"
        FS["Frontend Session"] -->|"maintains"| SD["Session Data"]
    end
    
    subgraph "Backend Server"
        BS["Backend Session"] -->|"proxies"| FS
        BSS["BackendSessionService"] -->|"creates/manages"| BS
    end
    
    Client -->|"connects to"| FS
    RPC[("RPC System")] -->|"connects"| BS
    RPC -->|"connects"| FS
```

Sources: [lib/common/service/backendSessionService.js:8-21](), [lib/components/backendSession.js:1-13]()

## BackendSessionService

The `BackendSessionService` manages backend sessions and handles communication with frontend servers. It is created in each server process and is accessible via `app.get('backendSessionService')` or directly as `app.backendSessionService`.

```mermaid
classDiagram
    class BackendSessionService {
        +create(opts)
        +get(frontendId, sid, cb)
        +getByUid(frontendId, uid, cb)
        +kickBySid(frontendId, sid, reason, cb)
        +kickByUid(frontendId, uid, reason, cb)
        +bind(frontendId, sid, uid, cb)
        +unbind(frontendId, sid, uid, cb)
        +push(frontendId, sid, key, value, cb)
        +pushAll(frontendId, sid, settings, cb)
    }
    
    class BackendSession {
        +bind(uid, cb)
        +unbind(uid, cb)
        +set(key, value)
        +get(key)
        +push(key, cb)
        +pushAll(cb)
        +export()
    }
    
    BackendSessionService --> BackendSession : creates
```

Sources: [lib/common/service/backendSessionService.js:22-27](), [lib/common/service/backendSessionService.js:28-194]()

### Key Methods

| Method | Description |
|--------|-------------|
| `create(opts)` | Creates a new BackendSession instance |
| `get(frontendId, sid, cb)` | Gets a backend session by frontend server ID and session ID |
| `getByUid(frontendId, uid, cb)` | Gets backend sessions by frontend server ID and user ID |
| `kickBySid(frontendId, sid, reason, cb)` | Kicks a session by session ID |
| `kickByUid(frontendId, uid, reason, cb)` | Kicks sessions by user ID |
| `bind(frontendId, sid, uid, cb)` | Binds a session with a user ID |
| `unbind(frontendId, sid, uid, cb)` | Unbinds a session from a user ID |
| `push(frontendId, sid, key, value, cb)` | Pushes a custom change to the frontend session |
| `pushAll(frontendId, sid, settings, cb)` | Pushes all custom changes to the frontend session |

Sources: [lib/common/service/backendSessionService.js:44-194]()

## BackendSession

A `BackendSession` instance serves as a proxy for a frontend session. It maintains local copies of session data that can be manipulated on the backend server. Changes made to a backend session are kept locally and not automatically synchronized with the frontend session - they must be explicitly pushed to persist.

```mermaid
sequenceDiagram
    participant BS as "BackendSession"
    participant BSS as "BackendSessionService"
    participant FE as "Frontend Server"
    participant FS as "Frontend Session"
    
    Note over BS,FS: Session Creation
    BS->>BSS: created via BackendSessionService.create()
    BSS->>FE: get(frontendId, sid, cb)
    FE->>FS: retrieves session data
    FE-->>BSS: session info
    BSS-->>BS: initializes with session data
    
    Note over BS,FS: Local Modification
    BS->>BS: set(key, value)
    
    Note over BS,FS: Synchronization
    BS->>BSS: push(key, cb)
    BSS->>FE: push(frontendId, sid, key, value, cb)
    FE->>FS: updates session
    FE-->>BSS: success
    BSS-->>BS: callback
```

Sources: [lib/common/service/backendSessionService.js:200-311]()

### Key Methods

| Method | Description |
|--------|-------------|
| `bind(uid, cb)` | Binds the session with a user ID |
| `unbind(uid, cb)` | Unbinds the session from a user ID |
| `set(key, value)` | Sets a key/value pair in the backend session (local only) |
| `get(key)` | Gets a value from the backend session by key |
| `push(key, cb)` | Pushes a key/value pair to the frontend session |
| `pushAll(cb)` | Pushes all key/value pairs to the frontend session |
| `export()` | Exports key/values for serialization |

Sources: [lib/common/service/backendSessionService.js:232-311]()

### Session Data Management

A critical aspect of the `BackendSession` is that changes remain local by default:

1. When you call `set(key, value)`, the change is only applied to the local `BackendSession` object
2. To persist changes to the frontend session, you must explicitly call `push(key, cb)` or `pushAll(cb)`
3. Only specified fields are exported and serialized across the network:
   - `id` - Session ID
   - `frontendId` - Frontend server ID
   - `uid` - User ID
   - `settings` - Custom session data

Sources: [lib/common/service/backendSessionService.js:267-298](), [lib/common/service/backendSessionService.js:305-311]()

## Integration with Pomelo

The `BackendSessionService` is integrated as a component in the Pomelo application. When loaded, it creates a service instance and registers it in the application context.

```mermaid
graph TB
    subgraph "Pomelo Application"
        App["Application"]
        Components["Components System"]
        BSComp["BackendSession Component"]
        BSS["BackendSessionService Instance"]
    end
    
    App -->|"loads"| Components
    Components -->|"includes"| BSComp
    BSComp -->|"creates"| BSS
    BSS -->|"registers as"| AppCtx1["app.backendSessionService"]
    BSS -->|"registers as"| AppCtx2["app.localSessionService (legacy)"]
```

Sources: [lib/components/backendSession.js:3-12]()

## Usage Examples

### Creating and Using a Backend Session

```javascript
// In a backend handler:
var backendSessionService = app.backendSessionService;

// Get a session from a frontend server
backendSessionService.get(frontendId, sessionId, function(err, session) {
  if (err) {
    // Handle error
    return;
  }
  
  // Use the session
  var userData = session.get('userData');
  
  // Make local changes
  session.set('lastAccess', Date.now());
  
  // Push changes to the frontend
  session.push('lastAccess', function(err) {
    if (err) {
      // Handle error
    }
  });
});
```

### Working with User Binding

```javascript
// Binding a user ID to a session
backendSession.bind(userId, function(err) {
  if (!err) {
    // Successfully bound
  }
});

// Getting sessions by user ID
backendSessionService.getByUid(frontendId, userId, function(err, sessions) {
  if (err) {
    // Handle error
    return;
  }
  
  // Multiple sessions might be associated with one user
  sessions.forEach(function(session) {
    // Process each session
  });
});
```

## Important Considerations

1. **Local vs. Pushed Changes**: Remember that changes made with `set()` are only local. To persist changes to the frontend session, you must call `push()` or `pushAll()`.

2. **RPC Communication**: All interactions between the backend session and frontend session occur via RPC calls, which are asynchronous.

3. **Exported Fields**: Only a limited set of fields (`id`, `frontendId`, `uid`, `settings`) are serialized when sessions are transferred between servers.

4. **Legacy Support**: The service is also registered as `localSessionService` for backward compatibility with older code.

Sources: [lib/common/service/backendSessionService.js:6](), [lib/components/backendSession.js:9-10]()

---

# Page: Messaging and Channels

# Messaging and Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/common/remote/frontend/channelRemote.js
- lib/common/service/channelService.js
- test/application.js
- test/manager/mockChannelManager.js
- test/pomelo.js
- test/remote/channelRemote.js
- test/service/channel.js
- test/service/channelService.js
- test/util/pathUtil.js

</details>



This page documents the messaging and channel system in Pomelo, which provides mechanisms for grouping users and broadcasting messages to them. The channel system enables efficient message delivery patterns and facilitates communication between frontend and backend servers. For information about session management, see [Session Management](#5).

## Purpose and Core Concepts

The messaging and channel system in Pomelo serves the following purposes:

- Group users (identified by unique IDs) into named collections called channels
- Enable targeted message broadcasting to specific user groups
- Manage the routing of messages across distributed servers
- Provide an abstraction for efficient server-to-client communication

Sources: [lib/common/service/channelService.js:6-21](), [lib/common/service/channelService.js:198-211]()

## Architecture Overview

The messaging and channel system consists of two primary components:

1. **ChannelService**: Creates and manages channels, handles message routing
2. **Channel**: Represents a group of users with operations for membership management and message delivery

These components work with the frontend servers through the **ChannelRemote** interface, which handles the actual pushing of messages to connected clients.

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Application"
        App["Application"] --> CS["ChannelService"]
    end
    
    subgraph "Channel System"
        CS --> Ch["Channels"]
        CS --> CR["ChannelRemote"]
        Ch --> Groups["User Groups"]
    end
    
    subgraph "Servers"
        FE["Frontend Servers"] --> CR
        BE["Backend Servers"] -- "RPC" --> CS
    end
    
    Ch -- "Message Pushing" --> Groups
    Groups -- "Grouped by" --> SID["Server ID"]
    
    Client["Clients"] <-- "Receive Messages" --> FE
```

Sources: [lib/common/service/channelService.js:21-31](), [lib/common/remote/frontend/channelRemote.js:8-14]()

## Channel Service

The `ChannelService` is the main entry point for the messaging system. It's responsible for creating and managing channels, as well as broadcasting messages to users.

### Initialization

The ChannelService is created by the channel component, which is a default loaded component in Pomelo. It can be accessed through:

```javascript
var channelService = app.get('channelService');
```

The service maintains a collection of channels and can be configured with options like:
- `prefix`: A string prefix for channel keys when using persistent storage
- `store`: An optional storage adapter for persisting channel data
- `broadcastFilter`: A function to filter broadcast targets

Sources: [lib/common/service/channelService.js:21-31]()

### Core Functions

The ChannelService provides these primary methods:

| Method | Description |
|--------|-------------|
| `createChannel(name)` | Creates and returns a new channel with the given name |
| `getChannel(name, create)` | Retrieves an existing channel or optionally creates it if not found |
| `destroyChannel(name)` | Removes a channel and its data |
| `pushMessageByUids(route, msg, uids, opts, cb)` | Sends a message to specific users across servers |
| `broadcast(stype, route, msg, opts, cb)` | Broadcasts a message to all users on servers of a given type |

Sources: [lib/common/service/channelService.js:45-196]()

### Message Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant CS as "ChannelService"
    participant CR as "ChannelRemote"
    participant SS as "SessionService"
    participant Client

    App->>CS: pushMessageByUids(route, msg, uids, opts, cb)
    CS->>CS: Group UIDs by server ID
    
    loop For each server ID
        CS->>CR: RPC to push message
        CR->>SS: Get sessions by UID
        CR->>Client: Send message to sessions
        CR-->>CS: Return success/failures
    end
    
    CS-->>App: Return with failed UIDs
```

Sources: [lib/common/service/channelService.js:97-123](), [lib/common/service/channelService.js:373-449](), [lib/common/remote/frontend/channelRemote.js:25-51]()

## Channels

A Channel represents a group of users (identified by their UIDs) that can receive messages as a collective. Channels provide an efficient way to manage user groups and deliver messages to them.

### Channel Structure

```mermaid
classDiagram
    class Channel {
        +name: String
        +groups: Object
        +records: Object
        +state: Number
        +userAmount: Number
        +add(uid, sid): Boolean
        +leave(uid, sid): Boolean
        +getUserAmount(): Number
        +getMembers(): Array
        +getMember(uid): Object
        +destroy(): void
        +pushMessage(route, msg, opts, cb): void
    }
```

The `groups` object is a map from server IDs to arrays of user IDs, organizing users by the frontend server they're connected to. The `records` object maps user IDs to their member information (containing both UID and SID).

Sources: [lib/common/service/channelService.js:198-211](), [lib/common/service/channelService.js:212-331]()

### Channel States

Channels exist in one of two states:
- `ST_INITED` (0): The initial state, channel is operational
- `ST_DESTROYED` (1): Channel has been destroyed and operations will fail

Sources: [lib/common/service/channelService.js:6-11]()

### Channel Operations

#### Adding Users

To add a user to a channel:

```javascript
channel.add(uid, sid);
```

This associates a user (identified by `uid`) with a specific frontend server (identified by `sid`). The operation returns true if successful, false otherwise (e.g., if the channel is destroyed or sid is not specified).

Sources: [lib/common/service/channelService.js:220-232]()

#### Removing Users

To remove a user from a channel:

```javascript
channel.leave(uid, sid);
```

This operation returns true if the user was successfully removed, false otherwise.

Sources: [lib/common/service/channelService.js:240-256]()

#### Getting Channel Information

Channels provide methods to access their metadata:

```javascript
// Get the number of users in the channel
var count = channel.getUserAmount();

// Get all member user IDs (expensive operation)
var members = channel.getMembers();

// Get specific member info
var memberInfo = channel.getMember(uid);
```

Sources: [lib/common/service/channelService.js:258-294]()

#### Pushing Messages

To send a message to all members of a channel:

```javascript
channel.pushMessage(route, msg, opts, callback);
```

This distributes the message to all users in the channel, grouped by their server connections.

Sources: [lib/common/service/channelService.js:312-331]()

## Message Broadcasting

The ChannelService provides two primary methods for sending messages to users:

### Push to Specific Users

The `pushMessageByUids` method sends a message to a specific set of users:

```javascript
channelService.pushMessageByUids(route, msg, uids, opts, function(err, fails) {
    // Handle results
});
```

Where:
- `route`: The message route string
- `msg`: The message object to send
- `uids`: Array of user IDs with their server IDs, e.g., `[{uid: 'user1', sid: 'server1'}]`
- `opts`: Optional parameters like push options
- `callback`: Function called with error or list of failed UIDs

This groups users by server ID to minimize the number of RPC calls needed.

Sources: [lib/common/service/channelService.js:97-123]()

### Broadcasting to Server Types

The `broadcast` method sends a message to all users connected to a specific type of server:

```javascript
channelService.broadcast('connector', route, msg, opts, function(err) {
    // Handle result
});
```

Where:
- `stype`: Server type to broadcast to (e.g., 'connector')
- `route`: Message route string
- `msg`: Message object to send
- `opts`: Optional broadcast options, including:
  - `binded`: If true, sends only to users that have been bound to a session
  - `filterParam`: Parameters for the broadcast filter function

Sources: [lib/common/service/channelService.js:136-196]()

## Channel Remote Service

The `ChannelRemote` service handles the actual delivery of messages to clients connected to frontend servers. It's invoked via RPC by the ChannelService.

### Remote Interface

```mermaid
classDiagram
    class ChannelRemote {
        +pushMessage(route, msg, uids, opts, cb)
        +broadcast(route, msg, opts, cb)
    }
```

Sources: [lib/common/remote/frontend/channelRemote.js:12-65]()

### Push Message Implementation

The `pushMessage` method:
1. Retrieves the sessions associated with the given user IDs
2. Collects any UIDs that don't have valid sessions (failures)
3. Uses the connector component to send the message to the valid sessions
4. Returns the list of failed UIDs to the caller

Sources: [lib/common/remote/frontend/channelRemote.js:25-51]()

### Broadcast Implementation

The `broadcast` method simply delegates to the connector component to send the message to all connected clients, with the provided options.

Sources: [lib/common/remote/frontend/channelRemote.js:61-65]()

## Common Usage Patterns

### Creating and Using Channels

```javascript
// Get the channel service
var channelService = app.get('channelService');

// Create a channel
var channel = channelService.createChannel('roomName');

// Add a user when they join the room
channel.add(uid, sid);

// Push a message to all users in the channel
channel.pushMessage('chat.message', {
    content: 'Hello everyone!',
    from: 'username',
    timestamp: Date.now()
}, {}, function(err) {
    // Handle errors
});

// Remove a user when they leave
channel.leave(uid, sid);
```

### Direct Message to Multiple Users

```javascript
// Send a message to several specific users
var uids = [
    {uid: 'user1', sid: 'frontend-server-1'},
    {uid: 'user2', sid: 'frontend-server-1'},
    {uid: 'user3', sid: 'frontend-server-2'}
];

channelService.pushMessageByUids('chat.message', {
    content: 'Hello selected users!',
    from: 'system',
    timestamp: Date.now()
}, uids, {}, function(err, fails) {
    if (fails && fails.length > 0) {
        console.log('Failed to send to:', fails);
    }
});
```

### System-wide Broadcast

```javascript
// Broadcast to all users connected to connector servers
channelService.broadcast('connector', 'system.message', {
    content: 'Server maintenance in 5 minutes',
    type: 'alert'
}, {}, function(err) {
    // Handle errors
});
```

Sources: [test/service/channelService.js:9-190](), [test/service/channel.js:9-159]()

---

# Page: Channel Service

# Channel Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/common/remote/frontend/channelRemote.js
- lib/common/service/channelService.js
- test/application.js
- test/pomelo.js
- test/service/channel.js
- test/service/channelService.js
- test/util/pathUtil.js

</details>



The Channel Service is a core component in Pomelo that enables efficient message broadcasting to groups of users. It provides a mechanism to organize users into logical groups called "channels" and facilitates message distribution to these groups. This service is particularly important for implementing features like chat rooms, area-based notifications, and team communications in multiplayer games.

For information about the Session Management that handles individual user connections, see [Session Service](#5.1).

## Overview

The Channel Service creates and maintains channels for server-local operation. A channel is a container for user IDs that can be used as a target for broadcasting messages. The service is automatically loaded as a default component in Pomelo and can be accessed using `app.get('channelService')`.

```mermaid
graph TD
    subgraph "Pomelo Framework"
        ChannelService["ChannelService"] 
        Channel["Channel"]
        ChannelRemote["ChannelRemote"]
        
        ChannelService -->|"creates"| Channel
        ChannelService -->|"uses"| ChannelRemote
        
        Channel -->|"contains"| Groups["Groups by Server ID"]
        Groups -->|"contains"| Users["User IDs"]
    end
    
    subgraph "External Components"
        FrontendServer["Frontend Server"]
        SessionService["SessionService"]
        
        ChannelRemote -->|"sends messages to"| FrontendServer
        FrontendServer -->|"uses"| SessionService
        SessionService -->|"sends to"| Clients["Client Connections"]
    end
```

Sources: [lib/common/service/channelService.js:13-29](), [lib/common/remote/frontend/channelRemote.js:8-14]()

## Channel Architecture

The Channel Service is built around two main classes:

1. **ChannelService**: Creates and manages channels, handles message routing
2. **Channel**: Represents a single communication channel, manages group memberships

Each channel organizes users by server ID (sid), which allows the system to efficiently route messages to the correct frontend servers. When a message is pushed to a channel, it's routed to the appropriate frontend servers where the channel members are connected.

```mermaid
classDiagram
    class ChannelService {
        -app
        -channels
        -prefix
        -store
        -broadcastFilter
        -channelRemote
        +createChannel(name)
        +getChannel(name, create)
        +destroyChannel(name)
        +pushMessageByUids(route, msg, uids, opts, cb)
        +broadcast(stype, route, msg, opts, cb)
    }
    
    class Channel {
        -name
        -groups
        -records
        -userAmount
        +add(uid, sid)
        +leave(uid, sid)
        +getMembers()
        +getMember(uid)
        +getUserAmount()
        +pushMessage(route, msg, opts, cb)
        +destroy()
    }
    
    class ChannelRemote {
        -app
        +pushMessage(route, msg, uids, opts, cb)
        +broadcast(route, msg, opts, cb)
    }
    
    ChannelService --> Channel : creates
    ChannelService --> ChannelRemote : uses
```

Sources: [lib/common/service/channelService.js:21-29](), [lib/common/service/channelService.js:205-214](), [lib/common/remote/frontend/channelRemote.js:12-14]()

## Creating and Managing Channels

### Creating a Channel

Channels are created using the `createChannel` method on the Channel Service. If a channel with the specified name already exists, it returns the existing channel.

```javascript
// Create a new channel named 'world'
var channel = channelService.createChannel('world');
```

Sources: [lib/common/service/channelService.js:46-55]()

### Getting a Channel

You can retrieve an existing channel using the `getChannel` method. If the second parameter is `true`, it will create the channel if it doesn't exist.

```javascript
// Get an existing channel
var channel = channelService.getChannel('world');

// Get or create a channel
var channel = channelService.getChannel('world', true);
```

Sources: [lib/common/service/channelService.js:65-72]()

### Destroying a Channel

When a channel is no longer needed, it can be destroyed using the `destroyChannel` method.

```javascript
// Destroy a channel
channelService.destroyChannel('world');
```

Sources: [lib/common/service/channelService.js:80-84]()

## Working with Channel Members

### Adding Users to a Channel

Users can be added to a channel by their user ID (uid) and server ID (sid). The sid is essential as it identifies the frontend server that the user is connected to.

```javascript
// Add a user to a channel
channel.add('user1', 'connector-server-1');
```

Sources: [lib/common/service/channelService.js:220-232]()

### Removing Users from a Channel

Users can be removed from a channel using the `leave` method.

```javascript
// Remove a user from a channel
channel.leave('user1', 'connector-server-1');
```

Sources: [lib/common/service/channelService.js:241-256]()

### Getting Channel Members

You can retrieve all members in a channel using the `getMembers` method, or get specific member information using `getMember`.

```javascript
// Get all members in the channel
var members = channel.getMembers();

// Get information about a specific member
var memberInfo = channel.getMember('user1');
```

Sources: [lib/common/service/channelService.js:274-294]()

## Message Distribution

### Pushing Messages to a Channel

Messages can be pushed to all users in a channel using the `pushMessage` method on a channel instance.

```mermaid
sequenceDiagram
    participant Application
    participant Channel
    participant ChannelService
    participant FrontendServer1
    participant FrontendServer2
    participant Client1
    participant Client2
    participant Client3
    
    Application->>Channel: pushMessage(route, msg, opts, cb)
    Channel->>ChannelService: sendMessageByGroup(route, msg, groups, opts, cb)
    
    Note over ChannelService: Groups users by frontend server ID
    
    ChannelService->>FrontendServer1: RPC to channelRemote.pushMessage for server1 users
    ChannelService->>FrontendServer2: RPC to channelRemote.pushMessage for server2 users
    
    FrontendServer1->>Client1: Send message
    FrontendServer2->>Client2: Send message
    FrontendServer2->>Client3: Send message
    
    FrontendServer1-->>ChannelService: Response (success/fail)
    FrontendServer2-->>ChannelService: Response (success/fail)
    
    ChannelService-->>Channel: Response with any failed UIDs
    Channel-->>Application: Callback with results
```

Sources: [lib/common/service/channelService.js:312-331](), [lib/common/service/channelService.js:385-448]()

### Pushing Messages by UIDs

The Channel Service also provides a method to push messages directly to specific users by their UIDs, without requiring them to be in a channel.

```javascript
// Push a message to specific users
channelService.pushMessageByUids('chat.message', {content: 'Hello'}, [
    {uid: 'user1', sid: 'connector-server-1'},
    {uid: 'user2', sid: 'connector-server-2'}
]);
```

Sources: [lib/common/service/channelService.js:97-122]()

### Broadcasting to All Users

For system-wide announcements, the Channel Service provides a broadcast method that sends a message to all users connected to servers of a specific type.

```javascript
// Broadcast to all users on connector servers
channelService.broadcast('connector', 'announcement', {
    content: 'Server maintenance in 10 minutes'
});
```

Sources: [lib/common/service/channelService.js:136-196](), [lib/common/remote/frontend/channelRemote.js:61-65]()

## Channel Persistence

The Channel Service can optionally use a storage system to persist channel information. This allows channels to be restored after a server restart.

```mermaid
graph TD
    subgraph "Channel Persistence Flow"
        A["Application Start"] -->|"1. Initialize"| B["ChannelService.start()"]
        B -->|"2. If store exists"| C["restoreChannel()"]
        C -->|"3. Load channel names"| D["loadAllFromStore(key)"]
        D -->|"4. For each channel"| E["Create Channel Object"]
        E -->|"5. Load members"| F["loadAllFromStore(channelKey)"]
        F -->|"6. Restore members"| G["Add members to channel"]
    end
    
    subgraph "Runtime Storage Operations"
        Add["channel.add()"] -->|"Store member"| AddStore["addToStore()"]
        Leave["channel.leave()"] -->|"Remove member"| RemoveStore["removeFromStore()"]
        DestroyChannel["destroyChannel()"] -->|"Remove all"| RemoveAll["removeAllFromStore()"]
    end
```

Sources: [lib/common/service/channelService.js:451-491](), [lib/common/service/channelService.js:493-534]()

## Example Usage

Here's an example of how the Channel Service might be used in a chat application:

```javascript
// Get the channel service
var channelService = app.get('channelService');

// Create a chat room channel
var roomChannel = channelService.createChannel('chatRoom1');

// When a user joins the room
function joinRoom(uid, sid) {
    roomChannel.add(uid, sid);
}

// When a user leaves the room
function leaveRoom(uid, sid) {
    roomChannel.leave(uid, sid);
}

// Send a message to the room
function sendMessage(content, from) {
    var msg = {
        content: content,
        from: from,
        timestamp: Date.now()
    };
    
    roomChannel.pushMessage('chat.message', msg);
}

// Send a broadcast announcement to all users
function sendAnnouncement(content) {
    channelService.broadcast('connector', 'announcement', {
        content: content
    });
}
```

## Implementation Details

### Channel Structure

A channel maintains two key data structures:
- `groups`: A map where keys are server IDs (sid) and values are arrays of user IDs
- `records`: A map of user records keyed by user ID

This structure allows the system to efficiently organize users by their frontend server, which is crucial for message routing.

```
Channel {
    name: 'chatRoom1',
    groups: {
        'connector-server-1': ['user1', 'user3'],
        'connector-server-2': ['user2', 'user4']
    },
    records: {
        'user1': {uid: 'user1', sid: 'connector-server-1'},
        'user2': {uid: 'user2', sid: 'connector-server-2'},
        'user3': {uid: 'user3', sid: 'connector-server-1'},
        'user4': {uid: 'user4', sid: 'connector-server-2'}
    }
}
```

Sources: [lib/common/service/channelService.js:205-214]()

### Message Routing

When a message is pushed to a channel, the Channel Service:

1. Groups users by their server ID
2. For each server, sends an RPC call to the channelRemote.pushMessage method on that server
3. The frontend server then delivers the message to each client
4. Any failed deliveries are tracked and reported back 

This approach minimizes network overhead by batching messages to each frontend server.

Sources: [lib/common/service/channelService.js:385-448](), [lib/common/remote/frontend/channelRemote.js:25-51]()

## Performance Considerations

- Retrieving all members of a channel using `getMembers()` is marked as a heavy operation in the code comments and should be used carefully with large channels
- The Channel Service efficiently groups users by server ID to minimize the number of RPC calls required for message distribution
- Consider using broadcast filters (via the `broadcastFilter` option) to selectively filter broadcast messages at the server level

Sources: [lib/common/service/channelService.js:274-275](), [lib/common/service/channelService.js:27]()

---

# Page: Request Processing

# Request Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/common/remote/backend/msgRemote.js
- lib/common/service/filterService.js
- lib/common/service/handlerService.js
- lib/components/server.js
- lib/filters/handler/serial.js
- lib/filters/handler/time.js
- lib/filters/handler/timeout.js

</details>



This document explains how incoming client requests are processed within the Pomelo framework. It covers the request handling flow, filtering, routing, and handler dispatching mechanisms. For information about session management, see [Session Management](#5) and for details on message channels, see [Channel Service](#6.1).

## 1. Request Processing Overview

The request processing system in Pomelo is responsible for routing client requests to appropriate handlers and applying processing filters. This system ensures that each request follows a consistent path from reception to response, with appropriate hooks for customization at various stages.

```mermaid
flowchart TD
    A["Client Request"] --> B["Server Component"]
    B --> C["Before Filters"]
    C --> D["Handler Service"]
    D --> E["Handler Method"]
    E --> F["After Filters"]
    F --> G["Response to Client"]
    
    subgraph "Request Processing Flow"
        B
        C
        D
        E
        F
    end
```

Sources: [lib/components/server.js:66-68](), [lib/common/service/filterService.js:46-66](), [lib/common/service/handlerService.js:30-66](), [lib/common/service/filterService.js:79-100]()

## 2. The Server Component

The server component is the entry point for all request processing. It receives requests and coordinates the processing through the filter system and handler service.

```mermaid
classDiagram
    class ServerComponent {
        server
        name: "__server__"
        handle(msg, session, cb)
        globalHandle(msg, session, cb)
    }
    
    class Server {
        handle(msg, session, cb)
        globalHandle(msg, session, cb)
    }
    
    ServerComponent --> Server : creates
```

Sources: [lib/components/server.js:12-75]()

The server component is initialized during application startup and provides two key methods for request handling:

- `handle(msg, session, cb)`: Processes a regular request
- `globalHandle(msg, session, cb)`: Processes a global request (applied to all servers)

## 3. Filter System

The filter system provides a way to intercept and modify requests and responses at various points in the processing pipeline. Filters are organized into "before" and "after" chains.

### 3.1 Filter Service

```mermaid
classDiagram
    class FilterService {
        befores[]
        afters[]
        before(filter)
        after(filter)
        beforeFilter(msg, session, cb)
        afterFilter(err, msg, session, resp, cb)
    }
```

Sources: [lib/common/service/filterService.js:7-100]()

The FilterService maintains two arrays:
- `befores`: Filters applied before handler processing
- `afters`: Filters applied after handler processing

### 3.2 Filter Flow

```mermaid
sequenceDiagram
    participant Client
    participant Server as Server Component
    participant BF as Before Filters
    participant Handler as Handler Service
    participant AF as After Filters
    
    Client->>Server: Request
    Server->>BF: beforeFilter(msg, session, cb)
    
    loop Each Before Filter
        BF->>BF: Apply filter
    end
    
    BF->>Handler: handle(routeRecord, msg, session, cb)
    Handler->>Handler: Find & execute handler
    Handler-->>AF: Response
    
    loop Each After Filter (in reverse)
        AF->>AF: Apply filter
    end
    
    AF-->>Server: Filtered response
    Server-->>Client: Response
```

Sources: [lib/common/service/filterService.js:46-66](), [lib/common/service/filterService.js:79-100](), [lib/common/service/handlerService.js:30-66]()

### 3.3 Standard Filters

Pomelo includes several built-in filters for common tasks:

| Filter | Purpose | Description |
|--------|---------|-------------|
| Serial | Sequencing | Ensures requests from the same session are processed in sequence |
| Timeout | Error detection | Logs warnings when requests exceed a time threshold |
| Time | Performance monitoring | Records and logs the time taken by each request |

Sources: [lib/filters/handler/serial.js:7-38](), [lib/filters/handler/timeout.js:11-44](), [lib/filters/handler/time.js:8-33]()

## 4. Handler Service

The Handler Service is responsible for dispatching requests to the appropriate handler methods based on the route information.

```mermaid
classDiagram
    class HandlerService {
        app
        handlerMap
        name: "handler"
        handle(routeRecord, msg, session, cb)
        getHandler(routeRecord)
    }
```

Sources: [lib/common/service/handlerService.js:13-91]()

### 4.1 Handler Resolution Process

```mermaid
flowchart TD
    A["handle(routeRecord, msg, session, cb)"] --> B{"Handler exists?"}
    B -->|No| C["Log error & invoke callback with error"]
    B -->|Yes| D["Record start time"]
    D --> E{"Is msg an array?"}
    E -->|No| F["handler[method](msg, session, callback)"]
    E -->|Yes| G["handler[method].apply(handler, msg)"]
    F --> H["Invoke callback with response"]
    G --> H
```

Sources: [lib/common/service/handlerService.js:30-66]()

### 4.2 Handler Loading

Handlers are loaded lazily when they're first needed. The system uses the following pattern to locate and load handlers:

1. Check if handlers for the server type are already loaded
2. If not, load handlers from the application's handler path
3. Cache the loaded handlers for future use

```mermaid
flowchart TD
    A["getHandler(routeRecord)"] --> B{"handlerMap[serverType] exists?"}
    B -->|No| C["loadHandlers(app, serverType, handlerMap)"]
    C --> D["handlerMap[serverType] = Loader.load(path, app)"]
    D --> E
    B -->|Yes| E["Get handler from map"]
    E --> F{"handler exists?"}
    F -->|No| G["Log warning & return null"]
    F -->|Yes| H{"handler[method] is function?"}
    H -->|No| I["Log warning & return null"]
    H -->|Yes| J["Return handler"]
```

Sources: [lib/common/service/handlerService.js:75-101]()

## 5. Request Forwarding

When a frontend server receives a request that should be processed by a backend server, it forwards the request using the remote messaging system.

```mermaid
sequenceDiagram
    participant Client
    participant Frontend as Frontend Server
    participant MsgRemote as msgRemote
    participant Backend as Backend Server
    
    Client->>Frontend: Request
    Frontend->>MsgRemote: forwardMessage(msg, session, cb)
    MsgRemote->>MsgRemote: Create backend session
    MsgRemote->>Backend: handle(msg, backendSession, cb)
    Backend->>Backend: Process request
    Backend-->>MsgRemote: Response
    MsgRemote-->>Frontend: Forward response
    Frontend-->>Client: Response
```

Sources: [lib/common/remote/backend/msgRemote.js:22-49]()

The message forwarding process:

1. Frontend server determines that a request needs to be processed by a backend server
2. It calls the `forwardMessage` method on the appropriate backend server
3. The backend server creates a backend session for the request
4. The backend server processes the request using its own handler service
5. The response is sent back to the frontend server, which forwards it to the client

## 6. Practical Request Flow Example

To illustrate a complete request flow, let's follow a typical request through the system:

```mermaid
sequenceDiagram
    participant Client
    participant Frontend as Frontend Server
    participant Filters as Filter Chain
    participant Handler as Handler Service
    participant Backend as Backend Server
    
    Client->>Frontend: Request with route "chat.messageHandler.send"
    Frontend->>Frontend: Parse route to routeRecord
    
    alt Local Handler
        Frontend->>Filters: beforeFilter(msg, session, cb)
        Filters->>Handler: handle(routeRecord, msg, session, cb)
        Handler->>Handler: Find local handler
        Handler->>Handler: Execute handler method
        Handler-->>Filters: Response
        Filters->>Filters: afterFilter(err, msg, session, resp, cb)
        Filters-->>Frontend: Filtered response
    else Remote Handler
        Frontend->>Backend: forwardMessage(msg, session, cb)
        Backend->>Filters: beforeFilter(msg, backendSession, cb)
        Filters->>Handler: handle(routeRecord, msg, backendSession, cb)
        Handler->>Handler: Find backend handler
        Handler->>Handler: Execute handler method
        Handler-->>Filters: Response
        Filters->>Filters: afterFilter(err, msg, backendSession, resp, cb)
        Filters-->>Backend: Filtered response
        Backend-->>Frontend: Response
    end
    
    Frontend-->>Client: Response
```

Sources: [lib/common/service/handlerService.js:30-66](), [lib/common/service/filterService.js:46-66](), [lib/common/service/filterService.js:79-100](), [lib/common/remote/backend/msgRemote.js:22-49]()

## 7. Performance Monitoring

The request processing system includes built-in performance monitoring capabilities through the time filter. This filter records the processing time for each request and logs it for analysis.

Example time filter log output:
```
{
  "route": "chat.messageHandler.send",
  "args": { "content": "Hello", "target": "all" },
  "time": "2023-06-01 14:23:45",
  "timeUsed": 12
}
```

Sources: [lib/filters/handler/time.js:8-33]()

## 8. Error Handling

Errors that occur during request processing are caught and passed through the filter chain, allowing for centralized error handling. If an error occurs in a before filter or handler, the after filters will still be executed with the error object, enabling consistent error logging and response formatting.

```mermaid
flowchart TD
    A["Request Processing"] --> B{"Error in before filter?"}
    B -->|Yes| D["Skip handler, pass error to after filters"]
    B -->|No| C["Execute handler"]
    C --> E{"Error in handler?"}
    E -->|Yes| F["Pass error to after filters"]
    E -->|No| F
    F --> G["Apply after filters with error or response"]
    G --> H["Return error or response to client"]
```

Sources: [lib/common/service/filterService.js:46-66](), [lib/common/service/filterService.js:79-100](), [lib/common/service/handlerService.js:30-66]()

## 9. Summary

The request processing system in Pomelo provides a structured, pipeline-based approach to handling client requests. It uses a combination of server components, filters, and handlers to ensure that requests are processed efficiently and consistently. The system is designed to be extensible, allowing for custom filters and handlers to be added as needed.

---

# Page: RPC System

# RPC System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/components/master.js
- lib/components/proxy.js
- lib/components/remote.js
- lib/util/events.js
- lib/util/pathUtil.js

</details>



The RPC (Remote Procedure Call) System is a core component of Pomelo that enables communication between distributed servers. It provides the foundation for frontend servers to communicate with backend servers and for different backend servers to communicate with each other. This document describes the architecture, components, and usage of the RPC system in Pomelo.

For information about request processing through handlers and filters, see [Request Processing](#6.2).

## Architecture Overview

The RPC system in Pomelo consists of two primary components:

1. **Proxy Component**: Runs on the client side of an RPC call, generating proxies for remote services and routing requests
2. **Remote Component**: Runs on the server side of an RPC call, exposing local services to be called remotely

These components work together to enable transparent communication between different servers in a Pomelo application.

```mermaid
graph LR
    subgraph "Server A"
        AppA["Application"] -->|"Uses"| ProxyA["Proxy Component"]
        ProxyA -->|"Creates"| RpcClientA["RPC Client"]
    end
    
    subgraph "Server B"
        AppB["Application"] -->|"Uses"| RemoteB["Remote Component"]
        RemoteB -->|"Creates"| RpcServerB["RPC Server"]
        RpcServerB -->|"Loads"| RemoteServicesB["Remote Services"]
    end
    
    RpcClientA -->|"RPC Requests"| RpcServerB
    RpcServerB -->|"RPC Responses"| RpcClientA
```

Sources: [lib/components/proxy.js:1-262](), [lib/components/remote.js:1-116]()

## RPC Communication Flow

The following diagram illustrates the typical flow of an RPC call between servers in Pomelo:

```mermaid
sequenceDiagram
    participant ClientServer as "Client Server"
    participant ProxyComponent as "Proxy Component"
    participant RemoteComponent as "Remote Component"
    participant TargetServer as "Target Server"
    
    ClientServer->>ProxyComponent: app.rpc.serverType.service.method(...)
    Note over ProxyComponent: Apply RPC before filters
    ProxyComponent->>ProxyComponent: Route selection
    ProxyComponent->>RemoteComponent: Send RPC request
    RemoteComponent->>TargetServer: Invoke method on service
    TargetServer-->>RemoteComponent: Return result
    RemoteComponent-->>ProxyComponent: Send RPC response
    Note over ProxyComponent: Apply RPC after filters
    ProxyComponent-->>ClientServer: Return result
```

Sources: [lib/components/proxy.js:45-151](), [lib/components/remote.js:36-68]()

## Proxy Component

The Proxy component is responsible for sending RPC requests to remote servers. It generates proxies for remote services and provides a convenient API for making RPC calls.

### Initialization and Lifecycle

The Proxy component follows Pomelo's component lifecycle:

1. **Creation**: The component is created during application startup
2. **Start**: Initializes RPC filters and error handlers
3. **AfterStart**: Exposes RPC interfaces via `app.rpc` and `app.sysrpc`
4. **Server Events**: Listens for server add/remove/replace events to update available servers

Sources: [lib/components/proxy.js:64-100](), [lib/components/proxy.js:107-140]()

### Proxy Generation

The Proxy component dynamically generates proxy objects based on the available remote servers. It creates proxies for both system (`sys`) and user-defined remote services.

```mermaid
graph TD
    ProxyComponent["Proxy Component"] -->|"Listens to"| Events["Server Events"]
    Events -->|"ADD_SERVERS"| AddServers["addServers()"]
    Events -->|"REMOVE_SERVERS"| RemoveServers["removeServers()"]
    Events -->|"REPLACE_SERVERS"| ReplaceServers["replaceServers()"]
    
    AddServers -->|"Calls"| GenProxies["genProxies()"]
    ReplaceServers -->|"Calls"| GenProxies
    
    GenProxies -->|"For each server"| GetProxyRecords["getProxyRecords()"]
    GetProxyRecords -->|"Gets"| SysRemote["System Remote Path"]
    GetProxyRecords -->|"Gets"| UserRemote["User Remote Path"]
    
    SysRemote -->|"Creates"| SysProxy["System Proxies (app.sysrpc)"]
    UserRemote -->|"Creates"| UserProxy["User Proxies (app.rpc)"]
```

Sources: [lib/components/proxy.js:107-140](), [lib/components/proxy.js:177-229](), [lib/util/pathUtil.js:12-70]()

### RPC Routing

The Proxy component includes a routing mechanism to determine which server of a specific type should receive an RPC request. By default, it uses a CRC-based algorithm on the session UID to ensure that requests from the same client are consistently routed to the same server (providing session stickiness).

Custom routing strategies can be configured through the application's `__routes__` configuration.

Sources: [lib/components/proxy.js:231-261]()

## Remote Component

The Remote component exposes local services to be called remotely by other servers. It creates an RPC server that listens for incoming RPC requests and routes them to the appropriate local service.

### Initialization and Lifecycle

The Remote component follows Pomelo's component lifecycle:

1. **Creation**: The component is created during application startup
2. **Start**: Creates an RPC server and loads remote service modules
3. **Stop**: Stops the RPC server when the application shuts down

Sources: [lib/components/remote.js:51-68]()

### Remote Service Path Resolution

Remote services are loaded from specific directories based on server type and role:

1. **System Remote Services**: Core services provided by the Pomelo framework
2. **User Remote Services**: Custom services defined by the application

```mermaid
graph TD
    RemoteComponent["Remote Component"] -->|"Calls"| GenRemote["genRemote()"]
    GenRemote -->|"Calls"| GetRemotePaths["getRemotePaths()"]
    
    GetRemotePaths -->|"If frontend"| SysFrontend["System Frontend Path: lib/common/remote/frontend"]
    GetRemotePaths -->|"If backend"| SysBackend["System Backend Path: lib/common/remote/backend"]
    
    GetRemotePaths -->|"User path"| UserPath["User Path: app/servers/[serverType]/remote"]
    
    SysFrontend -->|"Creates record"| RemotePathRecord1["remotePathRecord('sys', serverType, path)"]
    SysBackend -->|"Creates record"| RemotePathRecord2["remotePathRecord('sys', serverType, path)"]
    UserPath -->|"Creates record"| RemotePathRecord3["remotePathRecord('user', serverType, path)"]
    
    RemotePathRecord1 -->|"Loads"| RemoteServer["RPC Server"]
    RemotePathRecord2 -->|"Loads"| RemoteServer
    RemotePathRecord3 -->|"Loads"| RemoteServer
```

Sources: [lib/components/remote.js:77-98](), [lib/util/pathUtil.js:12-70]()

## RPC Filters

The RPC system supports filters for pre and post-processing of RPC requests. These filters can be used for logging, authentication, error handling, and other cross-cutting concerns.

### Adding RPC Filters

Filters can be added to the Pomelo application using:

```javascript
// Before filters (executed before RPC requests)
app.rpcBefore(filter);

// After filters (executed after RPC responses)
app.rpcAfter(filter);

// Error handler (executed when RPC calls fail)
app.rpcErrorHandler(handler);
```

When the Proxy component starts, it loads these filters and attaches them to the RPC client.

Sources: [lib/components/proxy.js:64-82]()

## Using the RPC System

The RPC system provides two interfaces for making remote calls:

1. **User RPC (app.rpc)**: For application-defined remote services
2. **System RPC (app.sysrpc)**: For Pomelo framework remote services

### Making RPC Calls

RPC calls can be made using the following syntax:

```javascript
// User RPC call
app.rpc.serverType.service.method(sid, msg, cb);

// System RPC call
app.sysrpc.serverType.service.method(sid, msg, cb);
```

Where:
- `serverType`: The type of server to call (e.g., "chat", "game", "connector")
- `service`: The name of the remote service
- `method`: The method to call on the service
- `sid`: The target server ID (or null to use routing)
- `msg`: The parameters to pass to the method
- `cb`: Callback function for the result

For lower-level control, you can also use:

```javascript
app.rpcInvoke(serverId, msg, cb);
```

Sources: [lib/components/proxy.js:92-99](), [lib/components/proxy.js:149-151]()

## Directory Structure for Remote Services

Remote services follow a specific directory structure within a Pomelo application:

```
pomelo-app/
├── app/
│   └── servers/
│       ├── chat/
│       │   └── remote/
│       │       └── chatRemote.js  // User remote service for chat servers
│       └── game/
│           └── remote/
│               └── gameRemote.js  // User remote service for game servers
└── node_modules/
    └── pomelo/
        └── lib/
            └── common/
                └── remote/
                    ├── frontend/  // System remote services for frontend servers
                    └── backend/   // System remote services for backend servers
```

Sources: [lib/util/pathUtil.js:12-27]()

## Example: Creating and Using Remote Services

Here's a typical workflow for using the RPC system:

1. **Define a remote service** in the appropriate directory
2. **Access the service** from another server using `app.rpc`
3. **Process the result** in the callback

The RPC system handles all the underlying communication, service discovery, and error handling.

---

# Page: Proxy and Remote Components

# Proxy and Remote Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/components/master.js
- lib/components/proxy.js
- lib/components/remote.js
- lib/util/events.js
- lib/util/pathUtil.js

</details>



## Purpose and Scope

The Proxy and Remote components are the foundation of Pomelo's Remote Procedure Call (RPC) system. They enable inter-server communication within a Pomelo application by providing mechanisms for servers to call functions on other servers. This page documents the architecture, functionality, and usage of these components.

For information about filters that can be applied to RPC requests, see [RPC Filters](#7.2).

## Overview

Pomelo's RPC system consists of two complementary components:

1. **Proxy Component**: Acts as an RPC client, allowing a server to invoke methods on remote servers
2. **Remote Component**: Acts as an RPC server, exposing local service methods for remote invocation

Together, these components create a complete RPC framework that enables the distributed architecture of Pomelo applications.

```mermaid
flowchart TB
    subgraph "Server A"
        direction TB
        A["ProxyComponent"] --> |"1. Invokes remote method"|B["RPC Client"]
    end

    subgraph "Server B"
        direction TB
        C["RemoteComponent"] --> |"3. Forwards request"|D["Remote Service Implementation"]
        D --> |"4. Returns result"|C
    end

    B --> |"2. RPC request"|C
    C --> |"5. RPC response"|B
```

Sources: [lib/components/proxy.js:1-13](). [lib/components/remote.js:1-10]()

## Component Architecture

The relationship between Proxy and Remote components in the context of the overall Pomelo architecture:

```mermaid
flowchart TB
    subgraph "Pomelo Application"
        direction TB
        App["Application"] --> |"loads"|Components["Components"]
        Components --> |"includes"|ProxyComp["Proxy Component"]
        Components --> |"includes"|RemoteComp["Remote Component"]
        
        subgraph "RPC Layer"
            ProxyComp --> |"creates"|RpcClient["RPC Client"]
            ProxyComp --> |"generates"|Proxies["Proxies (sys/user)"]
            RemoteComp --> |"creates"|RpcServer["RPC Server"]
            RemoteComp --> |"loads"|RemoteServices["Remote Services"]
        end
        
        ProxyComp -.-> |"listens to"|Events["Events (ADD_SERVERS, REMOVE_SERVERS, REPLACE_SERVERS)"]
    end
```

Sources: [lib/components/proxy.js:45-52](). [lib/components/remote.js:36-42](). [lib/util/events.js:1-12]()

## Proxy Component

The Proxy component generates proxies for RPC clients, allowing a server to invoke methods on remote servers. It provides a clean abstraction for making remote calls that appear like local function calls.

### Initialization

The Proxy component is created when the application loads its components. It accepts configuration options including:

- `bufferMsg`: Whether to buffer messages (default: false)
- `interval`: Heartbeat interval in seconds (default: 30)
- `router`: Function for routing RPC messages
- Custom RPC client implementation (optional)

```mermaid
sequenceDiagram
    participant App as "Pomelo Application"
    participant PC as "Proxy Component Factory"
    participant P as "Proxy Component Instance"
    participant RC as "RPC Client"
    
    App->>PC: "module.exports(app, opts)"
    PC->>PC: "Process options"
    PC->>P: "new Component(app, opts)"
    P->>RC: "genRpcClient(app, opts)"
    P->>P: "Register event handlers"
    P-->>App: "Return component instance"
```

Sources: [lib/components/proxy.js:22-37](). [lib/components/proxy.js:45-52]()

### Lifecycle

The Proxy component follows Pomelo's component lifecycle:

1. **start**: Sets up RPC filters and error handlers
2. **afterStart**: Exposes RPC proxies as `app.rpc` and `app.sysrpc`

When started, the component:
- Applies any configured RPC before/after filters
- Sets up error handlers for RPC calls
- Makes RPC proxies available via application getters
- Makes the `rpcInvoke` method available via `app.set('rpcInvoke')`

Sources: [lib/components/proxy.js:64-100]()

### Server Management

The Proxy component dynamically manages connections to remote servers through three event handlers:

- **addServers**: Adds new servers to the RPC client and generates proxies for them
- **removeServers**: Removes servers from the RPC client
- **replaceServers**: Replaces the current set of servers with a new set

```mermaid
sequenceDiagram
    participant App as "Pomelo Application"
    participant PC as "Proxy Component"
    participant Client as "RPC Client"
    
    App->>PC: "event: ADD_SERVERS"
    PC->>PC: "genProxies(client, app, servers)"
    PC->>Client: "client.addServers(servers)"
    
    App->>PC: "event: REMOVE_SERVERS"
    PC->>Client: "client.removeServers(ids)"
    
    App->>PC: "event: REPLACE_SERVERS"
    PC->>PC: "Reset client.proxies"
    PC->>PC: "genProxies(client, app, servers)"
    PC->>Client: "client.replaceServers(servers)"
```

Sources: [lib/components/proxy.js:107-151](). [lib/util/events.js:1-5]()

### Proxy Generation

The component generates proxies for both system and user-defined remote services:

1. **System Services**: Located in the Pomelo framework (`lib/common/remote/frontend` or `lib/common/remote/backend`)
2. **User Services**: Located in the application directory (`app/servers/{serverType}/remote`)

The proxy generation process:

```mermaid
flowchart TD
    A["genProxies()"] --> B{"For each server info"}
    B --> C{"Has proxy already?"}
    C -->|"Yes"| B
    C -->|"No"| D["getProxyRecords()"]
    D --> E{"Is frontend?"}
    E -->|"Yes"| F["Get frontend sys path"]
    E -->|"No"| G["Get backend sys path"]
    F --> H["Create sys record"]
    G --> H
    H --> I["Get user remote path"]
    I --> J["Create user record"]
    J --> K["client.addProxies()"]
    K --> B
```

Sources: [lib/components/proxy.js:177-229](). [lib/util/pathUtil.js:12-70]()

## Remote Component

The Remote component exposes local service methods that can be invoked by other servers. It acts as an RPC server that receives requests and routes them to the appropriate service implementations.

### Initialization

The Remote component is created when the application loads its components. It accepts configuration options including:

- `bufferMsg`: Whether to buffer messages (default: false)
- `interval`: Heartbeat interval in seconds (default: 30)
- Custom RPC server implementation (optional)

Sources: [lib/components/remote.js:17-28](). [lib/components/remote.js:36-42]()

### Lifecycle

The Remote component follows Pomelo's component lifecycle:

1. **start**: Creates and starts the RPC server
2. **stop**: Stops the RPC server

When started, the component:
- Sets the server port based on the current server configuration
- Generates a remote server instance
- Starts the server to accept RPC requests

Sources: [lib/components/remote.js:51-68]()

### Remote Path Resolution

The Remote component locates service implementations in both system and user paths:

```mermaid
flowchart TD
    A["getRemotePaths()"] --> B{"Is frontend?"}
    B -->|"Yes"| C["role = 'frontend'"]
    B -->|"No"| D["role = 'backend'"]
    C --> E["Get sys remote path"]
    D --> E
    E --> F{"Path exists?"}
    F -->|"Yes"| G["Add sys record"]
    F -->|"No"| H["Skip sys record"]
    G --> I["Get user remote path"]
    H --> I
    I --> J{"Path exists?"}
    J -->|"Yes"| K["Add user record"]
    J -->|"No"| L["Skip user record"]
    K --> M["Return path records"]
    L --> M
```

Sources: [lib/components/remote.js:77-98](). [lib/util/pathUtil.js:12-70]()

## RPC Mechanism

The RPC system connects remote service providers with consumers through a client-server architecture:

```mermaid
sequenceDiagram
    participant ClientApp as "Client App"
    participant Proxy as "Proxy Component"
    participant RPCClient as "RPC Client"
    participant RPCServer as "RPC Server"
    participant Remote as "Remote Component"
    participant Service as "Remote Service"
    
    ClientApp->>Proxy: "app.rpc.serverType.service.method(...)"
    Proxy->>RPCClient: "rpcInvoke(serverId, msg, cb)"
    
    RPCClient->>RPCClient: "Apply RPC before filters"
    RPCClient->>RPCServer: "Send RPC request"
    
    RPCServer->>Remote: "Route request to service"
    Remote->>Service: "Invoke method"
    Service-->>Remote: "Return result"
    
    Remote-->>RPCServer: "Send response"
    RPCServer-->>RPCClient: "Return RPC response"
    RPCClient->>RPCClient: "Apply RPC after filters"
    
    RPCClient-->>Proxy: "Return result via callback"
    Proxy-->>ClientApp: "Return result"
```

Sources: [lib/components/proxy.js:149-151](). [lib/components/remote.js:107-115]()

## Usage Examples

### Invoking Remote Methods

After the Proxy component is loaded, you can invoke remote methods using:

1. The `app.rpc` object for user-defined services:
   ```javascript
   app.rpc.chat.chatRemote.pushMessage(session, msg, cb);
   ```

2. The `app.sysrpc` object for system services:
   ```javascript
   app.sysrpc.connector.connectorRemote.forwardMessage(session, msg, cb);
   ```

3. The `rpcInvoke` method for more control:
   ```javascript
   app.rpcInvoke(serverId, {
     namespace: 'user',
     serverType: 'chat',
     service: 'chatRemote',
     method: 'pushMessage',
     args: [session, msg]
   }, function(err, result) {
     // Handle response
   });
   ```

Sources: [lib/components/proxy.js:92-99]()

### Implementing Remote Services

To create a remote service that can be invoked by other servers:

1. Create a JavaScript file in the appropriate remote directory:
   - For user services: `app/servers/{serverType}/remote/`
   - For system services: Inside the Pomelo framework

2. Export service methods:
   ```javascript
   module.exports = function(app) {
     return {
       methodName: function(arg1, arg2, cb) {
         // Implementation
         cb(null, result);
       }
     };
   };
   ```

Sources: [lib/components/remote.js:77-98](). [lib/util/pathUtil.js:24-27]()

## Configuration Options

### Proxy Component Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `bufferMsg` | Boolean | `false` | Whether to buffer messages |
| `interval` | Number | `30` | Heartbeat interval in seconds |
| `router` | Function | Default router | Custom routing function |
| `rpcClient` | Object | `pomelo-rpc.client` | Custom RPC client implementation |
| `rpcDebugLog` | Boolean | `false` | Enable RPC debug logging |

Sources: [lib/components/proxy.js:22-36]()

### Remote Component Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `bufferMsg` | Boolean | `false` | Whether to buffer messages |
| `interval` | Number | `30` | Heartbeat interval in seconds |
| `rpcServer` | Object | `pomelo-rpc.server` | Custom RPC server implementation |
| `rpcDebugLog` | Boolean | `false` | Enable RPC debug logging |

Sources: [lib/components/remote.js:17-28]()

## RPC Filters

The Proxy component supports before and after filters for RPC requests. These filters are applied to all RPC calls made through the component.

To add filters:

```javascript
// Add a before filter
app.before(pomelo.filters.timeout());

// Add an after filter
app.after(pomelo.filters.timeout());
```

The filters are applied during the component's start phase.

Sources: [lib/components/proxy.js:64-82]()

## Conclusion

The Proxy and Remote components form the backbone of Pomelo's RPC system, enabling seamless communication between different servers in a distributed application. The Proxy component acts as a client, generating proxies that make remote function calls appear local, while the Remote component exposes service methods for remote invocation. Together, they provide a powerful and flexible mechanism for building distributed game servers.

---

# Page: RPC Filters

# RPC Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/filters/handler/toobusy.js
- lib/filters/rpc/rpcLog.js
- lib/filters/rpc/toobusy.js
- test/filters/handler/toobusy.js
- test/filters/rpc/toobusy.js

</details>



## Overview

RPC Filters provide a middleware mechanism for processing Remote Procedure Call (RPC) requests between servers in the Pomelo framework. They allow developers to intercept, modify, log, or even reject RPC messages before they reach their destination server or after the response is generated.

For information about the overall RPC system and how servers communicate, see [RPC System](#7). For details on the core components that facilitate RPC communications, see [Proxy and Remote Components](#7.1).

Unlike regular request filters that process client-to-server communications (covered in [Request Processing](#6.2)), RPC filters specifically handle server-to-server communications.

## Filter Chain Architecture

RPC filters in Pomelo form a chain where each filter can process the RPC message before passing it to the next filter. This chain has two phases: "before" (pre-processing) and "after" (post-processing). The before phase executes filters in sequence before the RPC is processed, while the after phase runs filters in reverse sequence after receiving the response.

```mermaid
sequenceDiagram
    participant "Source Server" as source
    participant "Before Filters" as before
    participant "RPC Handler" as handler
    participant "After Filters" as after
    participant "Target Server" as target
    
    source->>before: RPC request
    note over before: Execute filters in order
    
    before->>handler: Filtered request
    handler->>target: Process request
    target-->>handler: Response
    
    handler->>after: Raw response
    note over after: Execute filters in reverse order
    
    after-->>source: Filtered response
```

Sources: [lib/filters/rpc/toobusy.js:29-39](), [lib/filters/rpc/rpcLog.js:21-44]()

## RPC Filter Structure

All RPC filters in Pomelo follow a common interface with specific methods that are called during the filter chain execution.

```mermaid
classDiagram
    class "RPC Filter" {
        +name: String
        +before(serverId, msg, opts, next): void
        +after(serverId, msg, opts, next): void
    }
    
    class "ToobusynFilter" {
        +name: "toobusy"
        +maxLag: Number
        +before(serverId, msg, opts, next): void
    }
    
    class "RpcLogFilter" {
        +name: "rpcLog"
        +before(serverId, msg, opts, next): void
        +after(serverId, msg, opts, next): void
    }
    
    "RPC Filter" <|-- "ToobusynFilter"
    "RPC Filter" <|-- "RpcLogFilter"
```

Sources: [lib/filters/rpc/toobusy.js:14-39](), [lib/filters/rpc/rpcLog.js:12-44]()

### Filter Method Parameters

Each filter method receives the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| serverId | String | ID of the target server for the RPC call |
| msg | Object | The RPC message containing service and arguments |
| opts | Object | Optional parameters for the RPC call (can be used to store filter context) |
| next | Function | Callback to invoke the next filter or handler |

The `next` function can be called with an error to reject the RPC request, or without arguments to continue the filter chain.

Sources: [lib/filters/rpc/toobusy.js:29-39](), [lib/filters/rpc/rpcLog.js:21-25]()

## Built-in RPC Filters

Pomelo provides two built-in RPC filters that address common requirements:

### Toobusy Filter

The toobusy filter rejects RPC requests when the server is under high load, preventing system overload and maintaining responsiveness.

```mermaid
flowchart TD
    A["RPC Request"] --> B{"Is Server\nToo Busy?"}
    B -->|"Yes"| C["Reject with Error\n(Code 500)"]
    B -->|"No"| D["Continue to\nNext Filter"]
```

The toobusy filter uses the `toobusy-js` module to measure event loop lag. If the lag exceeds a configurable threshold (default: 70ms), the filter rejects new RPC requests with a 500 error.

Sources: [lib/filters/rpc/toobusy.js:1-39]()

### RPC Log Filter

The RPC log filter records timing information for RPC calls, useful for performance monitoring and debugging.

```mermaid
flowchart TD
    subgraph "Before Phase"
        A["RPC Request"] --> B["Record Start Time"]
        B --> C["Continue to Next Filter"]
    end
    
    subgraph "After Phase"
        D["RPC Response"] --> E["Calculate Time Used"]
        E --> F["Log RPC Info with Timing"]
        F --> G["Continue to Next Filter"]
    end
```

This filter adds a timestamp to the request in the `before` phase and then calculates and logs the execution time in the `after` phase.

Sources: [lib/filters/rpc/rpcLog.js:1-44]()

## Implementing Custom RPC Filters

You can create custom RPC filters by implementing the filter interface. A typical pattern for creating a filter is:

```javascript
module.exports = function(options) {
  return new CustomFilter(options);
};

var CustomFilter = function(options) {
  // Initialize filter with options
};

CustomFilter.prototype.name = 'customFilter';

CustomFilter.prototype.before = function(serverId, msg, opts, next) {
  // Pre-processing logic
  next();
};

CustomFilter.prototype.after = function(serverId, msg, opts, next) {
  // Post-processing logic
  next();
};
```

The `before` method is required for all filters, while the `after` method is optional and only needed if your filter needs to process the response.

Sources: [lib/filters/rpc/toobusy.js:10-39](), [lib/filters/rpc/rpcLog.js:8-44]()

## Configuring RPC Filters

RPC filters are configured through the Pomelo application's component system. The following example shows how to add the built-in filters:

```javascript
app.configure('production', function() {
  // Add toobusy filter with custom max lag
  app.rpcFilter(pomelo.rpcFilters.toobusy(100));
  
  // Add RPC logging
  app.rpcFilter(pomelo.rpcFilters.rpcLog());
  
  // Add custom filter
  app.rpcFilter(require('./filters/customRpcFilter')());
});
```

When multiple filters are configured, they form a chain in the order they were added. The `before` methods will execute in this order, while the `after` methods will execute in reverse order.

### Comparison with Handler Filters

While RPC filters and handler filters share a similar concept, they operate at different levels:

| Feature | RPC Filters | Handler Filters |
|---------|------------|----------------|
| Target | Server-to-server communication | Client-to-server communication |
| Method Signatures | `before(serverId, msg, opts, next)` | `before(msg, session, next)` |
| Configuration | `app.rpcFilter()` | `app.filter()` |
| Usage Context | Cross-server services | Frontend message processing |

Sources: [lib/filters/rpc/toobusy.js:1-39](), [lib/filters/handler/toobusy.js:1-33]()

## Example: RPC Filter in Action

The following example demonstrates how the toobusy filter prevents RPC processing during high server load:

```mermaid
sequenceDiagram
    participant "Frontend Server" as frontend
    participant "Toobusy Filter" as filter
    participant "Backend Server" as backend
    
    frontend->>filter: RPC Request
    
    alt Server not busy
        filter->>backend: Forward request
        backend-->>frontend: Process and return response
    else Server too busy
        filter-->>frontend: Error: "Backend server is too busy now!"
        note over frontend, filter: Request rejected with error code 500
    end
```

This automatic rejection mechanism provides a simple but effective way to implement load shedding in a Pomelo application, protecting servers from becoming unresponsive during traffic spikes.

Sources: [lib/filters/rpc/toobusy.js:29-39]()

## Conclusion

RPC filters are a powerful mechanism in Pomelo for enhancing server-to-server communications. They provide a flexible way to implement cross-cutting concerns such as logging, performance monitoring, security checks, and load management across distributed server instances.

By understanding and utilizing RPC filters effectively, developers can create more robust and maintainable Pomelo applications, especially in distributed environments with multiple server instances communicating with each other.

---

# Page: Protocol and Serialization

# Protocol and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/components/dictionary.js
- lib/components/protobuf.js
- lib/connectors/commands/handshake.js

</details>



This document describes the protocol and serialization system used in Pomelo for efficient communication between clients and servers. It covers the message format, serialization methods, route compression, and the initial handshake process. For information about the RPC system used for server-to-server communication, see [RPC System](#7).

## 1. Overview

Pomelo uses a custom binary protocol for client-server communication that optimizes for both performance and bandwidth efficiency. The system consists of three main components:

1. **Protocol Buffers** - For efficient message serialization
2. **Dictionary-based Route Compression** - To minimize bandwidth usage by encoding route strings as short numeric IDs
3. **Handshake Process** - For protocol negotiation and feature discovery

```mermaid
graph TD
    subgraph "Client"
        CM["Client Message"]
    end
    
    subgraph "Protocol & Serialization Layer"
        dict["Dictionary Component"] --> |"Route compression"| route
        proto["Protobuf Component"] --> |"Message serialization"| msg
        handshake["Handshake Command"] --> |"Protocol negotiation"| nego
        
        route["Route Encoding/Decoding"]
        msg["Message Encoding/Decoding"]
        nego["Feature Negotiation"]
    end
    
    subgraph "Server"
        SM["Server Message"]
    end
    
    CM --> |"1. Encode route"| route
    route --> |"2. Serialize data"| msg
    msg --> SM
    
    SM --> |"1. Deserialize data"| msg
    msg --> |"2. Decode route"| route
    route --> CM
    
    handshake --> |"Provides"| dict
    handshake --> |"Provides"| proto
```

Sources:
- [lib/components/protobuf.js:1-121]()
- [lib/components/dictionary.js:1-96]()
- [lib/connectors/commands/handshake.js:1-132]()

## 2. Protocol Buffers Integration

Pomelo uses Protocol Buffers (protobuf) for efficient message serialization. This provides a structured, compact binary format with significant performance and bandwidth advantages over JSON.

### 2.1 Protobuf Component

The Protobuf component manages the serialization and deserialization of messages using Protocol Buffers.

```mermaid
classDiagram
    class "ProtobufComponent" {
        - app
        - serverProtos
        - clientProtos
        - version
        - watchers
        + encode(key, msg)
        + decode(key, msg)
        + setProtos(type, path)
        + getProtos()
        + getVersion()
        + onUpdate(type, path, event)
    }
```

Sources:
- [lib/components/protobuf.js:12-120]()

### 2.2 Configuration and File Structure

The Protobuf component loads protocol definitions from two main files:

- **Server Protos** (`config/serverProtos.json`): Defines message formats for server-to-client communication
- **Client Protos** (`config/clientProtos.json`): Defines message formats for client-to-server communication

The component automatically watches these files for changes and updates the protocol definitions dynamically.

### 2.3 Encoding and Decoding Process

```mermaid
sequenceDiagram
    participant A as "Application"
    participant P as "Protobuf Component"
    participant PP as "pomelo-protobuf"
    
    A->>P: "encode(key, msg)"
    P->>PP: "encode(key, msg)"
    PP-->>P: "Binary data"
    P-->>A: "Binary data"
    
    A->>P: "decode(key, msg)"
    P->>PP: "decode(key, msg)"
    PP-->>P: "JavaScript object"
    P-->>A: "JavaScript object"
```

Sources:
- [lib/components/protobuf.js:39-49]()

## 3. Dictionary-based Route Compression

Pomelo uses a dictionary-based compression system for message routes to reduce bandwidth usage. Instead of sending full route strings (e.g., `chat.messageHandler.send`), it sends short numeric IDs.

### 3.1 Dictionary Component

The Dictionary component creates a mapping between route strings and numeric IDs.

```mermaid
classDiagram
    class "DictionaryComponent" {
        - app
        - dict
        - abbrs
        - userDicPath
        - version
        + start(cb)
        + getDict()
        + getAbbrs()
        + getVersion()
    }
```

Sources:
- [lib/components/dictionary.js:12-95]()

### 3.2 Dictionary Generation Process

The Dictionary component automatically generates route mappings by:

1. Scanning all handler files in each server type
2. Extracting valid route strings from handler methods
3. Sorting routes alphabetically to ensure consistent IDs across server instances
4. Assigning sequential numeric IDs to each route
5. Optionally loading additional routes from a user-defined dictionary file

```mermaid
flowchart TD
    A["start()"] --> B["Load server configurations"]
    B --> C["Extract route paths from handlers"]
    C --> D["Sort routes alphabetically"]
    D --> E["Assign numeric IDs to routes"]
    E --> F["Load user dictionary if exists"]
    F --> G["Generate version hash"]
```

Sources:
- [lib/components/dictionary.js:33-83]()

## 4. Handshake Process

The handshake process establishes the initial connection between client and server, negotiating protocol features and exchanging necessary configuration.

### 4.1 Handshake Flow

```mermaid
sequenceDiagram
    participant C as "Client"
    participant HS as "Handshake Command"
    participant PC as "Protobuf Component"
    participant DC as "Dictionary Component"
    
    C->>HS: "Handshake request with client info"
    
    alt Check client version if enabled
        HS->>HS: "Check client version compatibility"
    end
    
    HS->>HS: "Setup heartbeat interval"
    
    alt If dictionary enabled
        HS->>DC: "getVersion()"
        DC-->>HS: "Dictionary version"
        
        alt If client needs dictionary update
            HS->>DC: "getDict() & getAbbrs()"
            DC-->>HS: "Dictionary mappings"
        end
    end
    
    alt If protobuf enabled
        HS->>PC: "getVersion()"
        PC-->>HS: "Protobuf version"
        
        alt If client needs protobuf update
            HS->>PC: "getProtos()"
            PC-->>HS: "Protobuf definitions"
        end
    end
    
    alt If crypto enabled
        HS->>HS: "Set public key for encryption"
    end
    
    alt If user handshake function provided
        HS->>HS: "Call user handshake function"
    end
    
    HS-->>C: "Handshake response with configuration"
```

Sources:
- [lib/connectors/commands/handshake.js:34-106]()

### 4.2 Handshake Configuration Options

The handshake process supports multiple configuration options:

| Option | Description |
|--------|-------------|
| `useDict` | Enable dictionary-based route compression |
| `useProto` | Enable Protocol Buffers for message serialization |
| `useCrypto` | Enable RSA encryption for secure communication |
| `heartbeat` | Configure heartbeat interval (in seconds) |
| `checkClient` | Function to verify client version compatibility |

Sources:
- [lib/connectors/commands/handshake.js:16-30]()

## 5. Response Format

When responding to a handshake request, the server provides the client with necessary information to establish the communication protocol:

```javascript
{
  code: 200,  // Status code (200 = success)
  sys: {
    heartbeat: 30,  // Heartbeat interval in seconds
    useDict: true,  // Dictionary-based route compression enabled
    useProto: true, // Protocol Buffers enabled
    
    // Provided if client dictionary needs update
    routeToCode: { "chat.messageHandler.send": 1, ... },
    codeToRoute: { "1": "chat.messageHandler.send", ... },
    dictVersion: "abc123",
    
    // Provided if client protobuf needs update
    protos: {
      server: { /* Server protocol definitions */ },
      client: { /* Client protocol definitions */ },
      version: "def456"
    }
  },
  user: { /* Optional custom user data */ }
}
```

Sources:
- [lib/connectors/commands/handshake.js:112-121]()

## 6. Version Management

Both the Protobuf and Dictionary components generate version hashes based on their current configuration. These versions are used during the handshake process to determine if clients need updated configurations.

### 6.1 Protobuf Versioning

The Protobuf component generates an MD5 hash of the combined server and client protocol definitions:

```mermaid
flowchart TD
    A["setProtos()"] --> B["Load protocol definitions"]
    B --> C["Parse protocol files"]
    C --> D["Generate combined string of client + server protos"]
    D --> E["Calculate MD5 hash"]
    E --> F["Store as version"]
```

Sources:
- [lib/components/protobuf.js:63-84]()

### 6.2 Dictionary Versioning

The Dictionary component generates an MD5 hash of its route-to-ID mappings:

```mermaid
flowchart TD
    A["start()"] --> B["Generate route mappings"]
    B --> C["JSON.stringify(dict)"]
    C --> D["Calculate MD5 hash"]
    D --> E["Store as version"]
```

Sources:
- [lib/components/dictionary.js:79-81]()

## 7. Dynamic Updates

Both protocol and dictionary components support dynamic updates without server restart:

### 7.1 Protobuf Updates

The Protobuf component watches protocol definition files for changes and automatically reloads them when updated:

```javascript
// Watch file for changes
var watcher = fs.watch(path, this.onUpdate.bind(this, type, path));
```

When a protocol file changes, the component:
1. Reads the updated file
2. Parses the new protocol definitions
3. Updates the appropriate protocol set (server or client)
4. Regenerates the version hash

Sources:
- [lib/components/protobuf.js:80-111]()

## 8. Integration with Connection Layer

The protocol and serialization systems integrate with the connection layer through the handshake command. This allows clients to receive necessary configuration during connection establishment.

The handshake process automatically provides clients with:
- Dictionary mappings (if enabled and needed)
- Protocol Buffer definitions (if enabled and needed)
- Heartbeat configuration
- Security options

Sources:
- [lib/connectors/commands/handshake.js:34-106]()

## 9. Performance Considerations

The protocol and serialization system provides several performance benefits:

1. **Reduced Bandwidth Usage**: Dictionary-based route compression significantly reduces message size by replacing long route strings with short numeric IDs.

2. **Efficient Serialization**: Protocol Buffers provide a compact binary format that is faster to serialize/deserialize than JSON.

3. **Dynamic Updates**: Both dictionary and protocol definitions can be updated at runtime without server restart.

4. **Lazy Updates**: Clients only receive updated configurations when needed, based on version comparison.

These optimizations are particularly important for mobile games and applications where bandwidth and processing power may be limited.

---

# Page: Protobuf

# Protobuf

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/components/dictionary.js
- lib/components/protobuf.js
- lib/connectors/commands/handshake.js

</details>



## Purpose and Scope

This document explains the Protobuf component in Pomelo, which provides efficient binary serialization for messages transmitted between clients and servers. This component implements Protocol Buffers (protobuf) support in Pomelo for optimizing network traffic by reducing message sizes and improving serialization/deserialization performance.

For information about route compression using dictionaries, see [Dictionary](#8.2). For information about the handshake process that initializes protobuf communication, see [Handshake](#8.3).

## Overview

The Protobuf component in Pomelo is responsible for:
- Loading and parsing protocol definition files
- Encoding/decoding messages between JSON and binary formats
- Maintaining separate protocol definitions for client-to-server and server-to-client communication
- Tracking proto definition versions to detect changes
- Watching proto files for dynamic updates during runtime

```mermaid
graph TD
    subgraph "Pomelo Framework"
        App["Application"] -->|loads| PBComponent["Protobuf Component"]
        PBComponent -->|reads| ServerProtos["Server Proto Definitions"]
        PBComponent -->|reads| ClientProtos["Client Proto Definitions"]
        PBComponent -->|uses| ProtoLib["pomelo-protobuf library"]
        
        PBComponent -->|provides| PBEncode["encode()"]
        PBComponent -->|provides| PBDecode["decode()"]
        PBComponent -->|provides| PBGetProtos["getProtos()"]
        
        Handshake["Handshake Component"] -->|queries| PBComponent
        Connector["Connector"] -->|uses| PBComponent
    end
```

Sources: [lib/components/protobuf.js:8-33](), [lib/connectors/commands/handshake.js:65-71]()

## Component Architecture

The Protobuf component is instantiated during Pomelo application startup and manages both server and client protocol definitions.

```mermaid
classDiagram
    class ProtoComponent {
        +app
        +serverProtos
        +clientProtos
        +version
        +watchers
        +serverProtosPath
        +clientProtosPath
        +name = "__protobuf__"
        +encode(key, msg)
        +decode(key, msg)
        +getProtos()
        +getVersion()
        +setProtos(type, path)
        +onUpdate(type, path, event)
        +stop(force, cb)
    }
```

Sources: [lib/components/protobuf.js:12-120]()

## Protocol Definition Files

Pomelo uses two separate protocol definition files:

1. **Server Protos**: Define message formats for server-to-client communication (encoding)
2. **Client Protos**: Define message formats for client-to-server communication (decoding)

These files are located by default at:
- `game-server/config/serverProtos.json`
- `game-server/config/clientProtos.json`

The component also supports environment-specific proto files:
- `game-server/config/[env]/serverProtos.json`
- `game-server/config/[env]/clientProtos.json`

Sources: [lib/components/protobuf.js:20-27]()

## Initialization Process

When the Protobuf component initializes:

1. It determines the paths to the proto definition files
2. Loads and parses the proto definitions 
3. Initializes the underlying protobuf library
4. Calculates a version hash based on the proto contents
5. Sets up file watchers to detect changes in the proto files

```mermaid
sequenceDiagram
    participant App as "Pomelo App"
    participant PBComp as "Protobuf Component"
    participant FS as "File System"
    participant PBLib as "pomelo-protobuf"
    
    App->>PBComp: create(app, opts)
    PBComp->>FS: Check proto file paths
    FS-->>PBComp: Return file paths
    PBComp->>FS: Read serverProtos.json
    FS-->>PBComp: Server proto definitions
    PBComp->>FS: Read clientProtos.json  
    FS-->>PBComp: Client proto definitions
    PBComp->>PBLib: parse(serverProtos)
    PBComp->>PBLib: parse(clientProtos)
    PBComp->>PBComp: Calculate version hash
    PBComp->>FS: Set up file watchers
    PBComp->>PBLib: init({encoderProtos, decoderProtos})
```

Sources: [lib/components/protobuf.js:12-33](), [lib/components/protobuf.js:63-85]()

## Encoding and Decoding

The component provides methods for encoding and decoding messages:

- `encode(key, msg)`: Encodes a JSON message to binary format based on the server proto definition
- `decode(key, msg)`: Decodes a binary message to JSON format based on the client proto definition
- `encode2Bytes(key, msg)`: Similar to encode but ensures byte array output

```mermaid
graph LR
    subgraph "Server"
        ServerMsg["JSON Message"] -->|"encode(key, msg)"| EncodedMsg["Binary Message"]
    end
    
    subgraph "Client"
        ClientMsg["Binary Message"] -->|"decode(key, msg)"| DecodedMsg["JSON Message"]
    end
```

Sources: [lib/components/protobuf.js:39-49]()

## Dynamic Protocol Updates

The Protobuf component watches proto definition files for changes and automatically updates the protocol definitions without requiring server restart:

1. File system watcher detects changes to proto files
2. Updated proto file is read and parsed
3. New proto definitions are set in the protobuf library
4. Version hash is recalculated
5. Subsequent messages use the updated protocol definition

This enables runtime updates to message formats, which is particularly useful during development.

```mermaid
sequenceDiagram
    participant FS as "File System"
    participant PBComp as "Protobuf Component"
    participant PBLib as "pomelo-protobuf library"
    
    FS->>PBComp: File change event
    PBComp->>FS: Read updated proto file
    FS-->>PBComp: Updated proto definition
    PBComp->>PBLib: Update encoder/decoder protos
    PBComp->>PBComp: Recalculate version hash
```

Sources: [lib/components/protobuf.js:80-112]()

## Version Management

The Protobuf component maintains a version hash based on the MD5 digest of both client and server proto definitions. This version is used during the handshake process to determine if clients need to receive updated proto definitions.

```javascript
var protoStr = JSON.stringify(self.clientProtos) + JSON.stringify(self.serverProtos);
self.version = crypto.createHash('md5').update(protoStr).digest('base64');
```

When a client connects:
1. Client sends its current proto version (if any)
2. Server compares with its current version
3. If versions differ, server sends complete proto definitions to client
4. Client updates its proto definitions for future communication

Sources: [lib/components/protobuf.js:76-77](), [lib/components/protobuf.js:104-105](), [lib/connectors/commands/handshake.js:65-71]()

## Integration with Handshake

During the handshake process between client and server, the Protobuf component provides proto definitions to the client when necessary:

```mermaid
sequenceDiagram
    participant Client
    participant Handshake as "Handshake Component"
    participant Protobuf as "Protobuf Component"
    
    Client->>Handshake: Handshake request (protoVersion)
    Handshake->>Protobuf: getVersion()
    Protobuf-->>Handshake: Current version
    
    alt Version mismatch
        Handshake->>Protobuf: getProtos()
        Protobuf-->>Handshake: Proto definitions
        Handshake-->>Client: Response with proto definitions
    else Version match
        Handshake-->>Client: Response without proto definitions
    end
```

Sources: [lib/connectors/commands/handshake.js:65-71]()

## Protobuf Component Lifecycle

The component registers a `stop` method to clean up resources when the application shuts down, particularly to close file watchers:

```javascript
pro.stop = function(force, cb) {
  for (var type in this.watchers) {
    this.watchers[type].close();
  }
  this.watchers = {};
  process.nextTick(cb);
};
```

Sources: [lib/components/protobuf.js:114-120]()

## Example Protocol Definition

Here's an example of what a protocol definition file might look like:

```json
{
  "onChat": {
    "required string msg": 1,
    "required string from": 2,
    "required string target": 3
  },
  "onUserJoin": {
    "required string user": 1
  }
}
```

Each key in the file represents a message type, with nested fields defining the structure of that message. The numbers represent field IDs in the Protocol Buffers format.

## Best Practices

1. **Keep schemas synchronized**: Ensure client and server protocol definitions remain compatible
2. **Backward compatibility**: Be careful when updating message formats to maintain backward compatibility
3. **Optimize field IDs**: Frequently used fields should have lower field IDs (1-15) for optimal encoding
4. **Consider message size**: Protobuf works best for medium to large messages where the serialization benefits outweigh overhead

## Relation to Other Components

The Protobuf component works closely with:

1. **Dictionary Component**: While Protobuf handles message body serialization, Dictionary handles route compression
2. **Connector**: Uses Protobuf for encoding/decoding messages during transmission
3. **Handshake**: Delivers Protobuf definitions to clients during connection setup

```mermaid
graph TD
    Client["Client"] -->|"Transmits binary data"| Connector["Connector"]
    
    subgraph "Message Processing"
        Connector -->|"Decode message body"| Protobuf["Protobuf Component"]
        Connector -->|"Decode route"| Dictionary["Dictionary Component"]
        
        Protobuf -->|"JSON message body"| Handler["Message Handler"]
        Dictionary -->|"Route string"| Handler
    end
    
    Handler -->|"Response data"| Protobuf
    Protobuf -->|"Encoded response"| Connector
    Connector -->|"Binary data"| Client
```

Sources: [lib/components/protobuf.js:8-33](), [lib/connectors/commands/handshake.js:65-71](), [lib/components/dictionary.js:8-95]()

---

# Page: Dictionary

# Dictionary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/components/dictionary.js
- lib/components/protobuf.js
- lib/connectors/commands/handshake.js

</details>



## Purpose and Scope

The Dictionary component in Pomelo is responsible for route compression, a critical optimization that reduces message size between clients and servers. By mapping verbose route strings to compact numeric identifiers, Dictionary significantly improves network efficiency without losing semantic meaning.

This document explains how the Dictionary component builds its mappings, performs route compression, synchronizes with clients, and integrates with the rest of the Pomelo framework. For information about other protocol and serialization components, see [Protobuf](#8.1) and [Handshake](#8.3).

Sources: [lib/components/dictionary.js]()

## Component Overview

The Dictionary component creates a bidirectional mapping between:
1. **Route Strings** - Human-readable route paths (e.g., "connector.entryHandler.entry")
2. **Numeric IDs** - Compact numeric identifiers (e.g., 1, 2, 3)

This mapping enables the following optimization flow:

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "Server" as S
    
    Note over C,S: Initial Dictionary Synchronization
    S->>C: Send dictionary during handshake
    
    Note over C,S: Subsequent Communication
    C->>S: Request using numeric ID (e.g., 3) instead of "chat.messageHandler.send"
    S->>C: Response with numeric ID
```

This compression is particularly valuable in game and real-time applications where message volume is high and bandwidth efficiency is critical.

Sources: [lib/components/dictionary.js](), [lib/connectors/commands/handshake.js:51-63]()

## Dictionary Structure and Creation

The Dictionary component maintains two key data structures:

```mermaid
classDiagram
    class "Dictionary Component" {
        -dict: Object
        -abbrs: Object
        -version: String
        +start()
        +getDict()
        +getAbbrs()
        +getVersion()
    }
    
    note for "Dictionary Component" "dict maps routes to IDs\nabbrs maps IDs to routes\nversion is MD5 hash of dict"
```

The dictionary is automatically built during component initialization by scanning all handler files in the application:

```mermaid
flowchart TD
    A["Component Start"] --> B["Load Server Configurations"]
    B --> C["Scan Handler Files\nfor Each Server Type"]
    C --> D["Extract Handler Methods\nas Routes"]
    D --> E["Sort Routes\nAlphabetically"]
    E --> F["Assign Sequential\nNumeric IDs"]
    F --> G["Load User Dictionary\n(if exists)"]
    G --> H["Generate Version Hash\n(MD5)"]
```

The process involves:
1. Loading handler files from each server type's handler path
2. Extracting method names to form routes (serverType.handlerName.methodName)
3. Sorting routes alphabetically to ensure consistent IDs across server instances
4. Assigning sequential numeric IDs starting from 1
5. Optionally loading additional route mappings from a user dictionary
6. Generating a version hash for synchronization purposes

Sources: [lib/components/dictionary.js:30-95]()

## Dictionary Data Structures

The Dictionary component maintains two primary data structures:

1. **dict (Route-to-ID)**: Maps route strings to numeric identifiers
   ```javascript
   {
     "connector.entryHandler.enter": 1,
     "game.playerHandler.move": 2,
     "chat.messageHandler.send": 3
     // etc.
   }
   ```

2. **abbrs (ID-to-Route)**: Maps numeric identifiers to route strings
   ```javascript
   {
     "1": "connector.entryHandler.enter",
     "2": "game.playerHandler.move",
     "3": "chat.messageHandler.send"
     // etc.
   }
   ```

These bidirectional mappings allow efficient encoding and decoding of route information.

Sources: [lib/components/dictionary.js:60-77]()

## Integration with Handshake

The Dictionary component integrates with the handshake process to synchronize dictionaries between client and server:

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "Handshake Handler" as H
    participant "Dictionary Component" as D
    
    C->>H: Handshake Request (with dictVersion)
    H->>D: getVersion()
    D-->>H: Current dictionary version
    
    alt Client Dictionary is Outdated
        H->>D: getDict()
        D-->>H: Route-to-ID dictionary
        H->>D: getAbbrs()
        D-->>H: ID-to-Route dictionary
        H->>C: Handshake Response (with dictionaries)
    else Client Dictionary is Current
        H->>C: Handshake Response (without dictionaries)
    end
```

During the handshake:
1. The client sends its current dictionary version (if any)
2. The server compares this with its own dictionary version
3. If versions differ, the server sends both mappings (routeToCode and codeToRoute)
4. The client updates its dictionary for future communication

This ensures clients always have the most up-to-date route mappings while minimizing unnecessary data transfer.

Sources: [lib/connectors/commands/handshake.js:51-63]()

## Versioning Mechanism

The Dictionary component uses MD5 hashing to generate a unique version identifier for the current dictionary state:

```javascript
this.version = crypto.createHash('md5').update(JSON.stringify(this.dict)).digest('base64');
```

This version string is:
1. Generated when the dictionary is built during component initialization
2. Used during handshake to determine if a client's dictionary is up-to-date
3. Helps maintain consistency across distributed server instances

The versioning system ensures that clients only receive dictionary updates when actual changes occur, minimizing unnecessary data transfer.

Sources: [lib/components/dictionary.js:80]()

## User-Defined Dictionaries

In addition to automatically generated route mappings, the Dictionary component supports user-defined dictionaries:

1. **Configuration**: The system looks for a dictionary file at either:
   - Default path: `/config/dictionary.json`
   - Custom path specified in component options

2. **Format**: The user dictionary should be a JSON array of route strings:
   ```json
   [
     "custom.handler.method1",
     "custom.handler.method2"
   ]
   ```

3. **Integration**: User-defined routes are added after auto-generated routes, ensuring they receive unique IDs without conflicting with system routes.

This feature allows developers to define custom route mappings for client-initiated requests that don't correspond directly to server handlers.

Sources: [lib/components/dictionary.js:17-26](), [lib/components/dictionary.js:66-78]()

## Dictionary API Reference

The Dictionary component exposes the following API methods:

| Method | Description | Return Value |
|--------|-------------|--------------|
| `getDict()` | Retrieves the route-to-ID mapping | Object with routes as keys and IDs as values |
| `getAbbrs()` | Retrieves the ID-to-route mapping | Object with IDs as keys and routes as values |
| `getVersion()` | Retrieves the current dictionary version | String (Base64-encoded MD5 hash) |

These methods are primarily used internally by Pomelo components (especially during handshake) but may also be useful for debugging or custom implementations.

Sources: [lib/components/dictionary.js:85-94]()

## Position in Pomelo Architecture

The Dictionary component operates within Pomelo's protocol layer, working alongside other serialization and optimization components:

```mermaid
flowchart TD
    subgraph "Protocol Layer"
        D["Dictionary Component"]
        P["Protobuf Component"]
        H["Handshake Handler"]
    end
    
    subgraph "Message Processing"
        R["Router"]
        F["Filter Service"]
        HS["Handler Service"]
    end
    
    Client --> H
    H --> D
    H --> P
    H --> Client
    
    Client --> R
    R --> D
    D --> F
    F --> HS
```

In this architecture:
1. Dictionary provides route compression for efficient message routing
2. It works closely with the Handshake process for synchronization
3. It complements other protocol mechanisms like Protobuf, which handles message body serialization

This multilayered approach to protocol optimization enables Pomelo to deliver high-performance messaging for game and real-time applications.

Sources: [lib/connectors/commands/handshake.js:51-63](), [lib/components/dictionary.js]()

---

# Page: Handshake

# Handshake

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/components/dictionary.js
- lib/components/protobuf.js
- lib/connectors/commands/handshake.js

</details>



This document explains the initial handshake process between clients and servers in Pomelo. The handshake is a critical first step in establishing connections, where clients and servers negotiate protocol versions, compression dictionaries, serialization formats, and other session parameters.

For information about the Protocol Buffer system used during handshake, see [Protobuf](#8.1). For dictionary-based route compression details, see [Dictionary](#8.2).

## 1. Handshake Overview

The handshake is the first message exchange between a client and server in Pomelo. It serves several key purposes:

1. Verify client compatibility with the server
2. Establish communication parameters (heartbeat interval, crypto settings)
3. Synchronize protocol definitions (Protocol Buffers, dictionaries)
4. Perform custom authentication or initialization logic
5. Return necessary connection configuration to the client

```mermaid
sequenceDiagram
    participant "Client" as Client
    participant "Connector" as Connector
    participant "Handshake Command" as HandshakeCmd
    participant "Protocol Components" as ProtoComponents

    Client->>Connector: Handshake Request
    Connector->>HandshakeCmd: Process Request
    HandshakeCmd->>ProtoComponents: Get Dict/Proto Versions
    ProtoComponents-->>HandshakeCmd: Return Versions & Definitions
    
    alt User-defined Handshake Logic
        HandshakeCmd->>HandshakeCmd: Execute userHandshake
    end
    
    HandshakeCmd-->>Connector: Create Response
    Connector-->>Client: Handshake Response (200 OK)
```

Sources: [lib/connectors/commands/handshake.js:33-106]()

## 2. Handshake Command Implementation

The Handshake Command is part of Pomelo's connector system and is responsible for processing handshake requests from clients.

```mermaid
classDiagram
    class "Command" {
        -userHandshake: Function
        -heartbeatSec: Number
        -heartbeat: Number
        -checkClient: Function
        -useDict: Boolean
        -useProtobuf: Boolean
        -useCrypto: Boolean
        +handle(socket, msg)
    }
    
    class "Socket" {
        +handshakeResponse()
        +sendForce()
        +disconnect()
    }
    
    class "Message" {
        +sys: Object
        +user: Object
    }
    
    Command --> Socket: processes messages from
    Command ..> Message: validates and responds to
```

The Handshake Command is initialized with several options that control its behavior:

| Option | Type | Description |
|--------|------|-------------|
| `handshake` | Function | Custom callback for processing handshake messages |
| `heartbeat` | Number | Heartbeat interval in seconds |
| `checkClient` | Function | Function to verify client version compatibility |
| `useDict` | Boolean | Whether to use dictionary-based route compression |
| `useProtobuf` | Boolean | Whether to use Protocol Buffers for serialization |
| `useCrypto` | Boolean | Whether to use encryption for communication |

Sources: [lib/connectors/commands/handshake.js:16-30]()

## 3. Handshake Protocol Flow

### 3.1 Client Request

The client initiates the handshake by sending a message to the server with system information including:

- Client type
- Client version
- Dictionary version (if using route compression)
- Protocol version (if using Protocol Buffers)
- RSA public key (if using encryption)

### 3.2 Server Processing

The server processes the handshake through the following steps:

```mermaid
flowchart TD
    A["Receive Handshake Request"] --> B{"Validate Message Format"}
    B -->|"Invalid"| C["Return Error (500)"]
    B -->|"Valid"| D{"Check Client Compatibility"}
    D -->|"Incompatible"| E["Return Error (501)"]
    D -->|"Compatible"| F["Prepare Response Options"]
    
    F --> G{"If useDict = true"}
    G -->|"Yes"| H["Check Dictionary Version"]
    H -->|"Different"| I["Include Dictionary in Response"]
    
    F --> J{"If useProtobuf = true"}
    J -->|"Yes"| K["Check Protobuf Version"]
    K -->|"Different"| L["Include Protocol Definitions in Response"]
    
    F --> M{"If useCrypto = true"}
    M -->|"Yes"| N["Set Public Key for Socket"]
    
    F --> O{"If userHandshake exists"}
    O -->|"Yes"| P["Execute Custom Handshake Logic"]
    P -->|"Success"| Q["Send Success Response (200)"]
    P -->|"Error"| R["Send Error Response (500)"]
    O -->|"No"| Q
    
    C --> S["Disconnect Client"]
    E --> S
    R --> S
```

Sources: [lib/connectors/commands/handshake.js:34-105]()

### 3.3 Server Response

On successful handshake, the server responds with:

1. Status code (`200` for success)
2. System parameters:
   - Heartbeat interval
   - Dictionary data (if needed)
   - Protocol Buffer definitions (if needed)
   - Flags for enabled features (useDict, useProto)
3. Optional user data from custom handshake logic

On failure, the server responds with an error code (`500` for general errors, `501` for incompatible client) and disconnects the client.

Sources: [lib/connectors/commands/handshake.js:112-131]()

## 4. Dictionary Integration

During handshake, if dictionary-based route compression is enabled, the server checks if the client has the latest dictionary version.

```mermaid
flowchart LR
    A["Handshake Process"] --> B{"Client Dictionary\nVersion Current?"}
    B -->|"No"| C["Include Dictionary in Response"]
    C --> D["dict: Map of routes to codes"]
    C --> E["routeToCode: Map of routes to codes"]
    C --> F["codeToRoute: Map of codes to routes"]
    C --> G["dictVersion: Current version hash"]
    B -->|"Yes"| H["Only set useDict flag"]
```

The dictionary component maintains:
- A mapping of route strings to numeric codes
- A mapping of numeric codes to route strings
- A version hash based on the dictionary content

Sources: [lib/connectors/commands/handshake.js:51-63](), [lib/components/dictionary.js:59-95]()

## 5. Protocol Buffer Integration

If Protocol Buffers are enabled, the handshake process ensures clients have the latest protocol definitions.

```mermaid
flowchart LR
    A["Handshake Process"] --> B{"Client Protobuf\nVersion Current?"}
    B -->|"No"| C["Include Protobuf Definitions in Response"]
    C --> D["protos.server: Server-side protobuf definitions"]
    C --> E["protos.client: Client-side protobuf definitions"]
    C --> F["protos.version: Current version hash"]
    B -->|"Yes"| G["Only set useProto flag"]
```

The Protobuf component:
- Maintains separate protocol definitions for client and server
- Generates a version hash based on the protocol definitions
- Watches for changes in protocol definition files

Sources: [lib/connectors/commands/handshake.js:65-82](), [lib/components/protobuf.js:51-106]()

## 6. Custom Handshake Logic

Pomelo allows developers to define custom handshake logic through the `handshake` option. This can be used for authentication, authorization, or any other custom initialization.

```javascript
// Example usage of custom handshake (pseudocode)
connector.setup({
  handshake: function(msg, cb, socket) {
    // Validate user credentials
    validateUser(msg.user, function(err, userData) {
      if (err) {
        return cb(err);
      }
      // Return user data to be included in handshake response
      cb(null, userData);
    });
  }
});
```

The custom handshake function receives:
- The handshake message from the client
- A callback to complete the handshake with success or error
- The socket object representing the client connection

Sources: [lib/connectors/commands/handshake.js:88-101]()

## 7. Error Handling

The handshake process includes error handling for various scenarios:

| Error Code | Meaning | Cause |
|------------|---------|-------|
| 200 | Success | Handshake completed successfully |
| 500 | Use Error | Invalid message format or error in custom handshake |
| 501 | Old Client | Client version is incompatible with the server |

When an error occurs, the server sends the error code to the client and disconnects the connection.

Sources: [lib/connectors/commands/handshake.js:123-131]()

## 8. Security Considerations

### 8.1 Client Version Verification

The handshake process can verify client compatibility using the `checkClient` function, which validates the client type and version.

### 8.2 Encryption Support

If `useCrypto` is enabled, the handshake process sets up encryption for the connection by storing the client's RSA public key.

Sources: [lib/connectors/commands/handshake.js:40-45](), [lib/connectors/commands/handshake.js:84-86]()

## 9. Integration with Other Pomelo Components

The handshake process integrates with several Pomelo components:

```mermaid
graph TD
    subgraph "Handshake Process"
        A["Handshake Command"]
    end
    
    subgraph "Protocol Components"
        B["Dictionary Component"]
        C["Protobuf Component"]
        D["DecodeIO Protobuf Component"]
    end
    
    subgraph "Connection Components"
        E["Connector Component"]
    end
    
    A -->|"Gets dictionary"| B
    A -->|"Gets protobuf definitions"| C
    A -->|"Gets protobuf definitions"| D
    A -->|"Sets public key"| E
    
    F["Socket"] -->|"Sends handshake"| A
    A -->|"Responds via"| F
```

Sources: [lib/connectors/commands/handshake.js:51-86]()

## 10. Summary

The handshake process in Pomelo is a flexible and extensible mechanism for establishing client-server connections. It handles protocol negotiation, version verification, and custom initialization logic. By supporting features like dictionary-based route compression, Protocol Buffer serialization, and encryption, it provides the foundation for efficient communication between clients and servers.

---

# Page: Monitoring and Administration

# Monitoring and Administration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bin/pomelo
- lib/components/monitor.js
- lib/modules/console.js
- lib/monitor/monitor.js

</details>



This document provides detailed information about Pomelo's monitoring and administration capabilities, which allow developers and operators to observe the status of game servers, gather performance metrics, and perform administrative operations on running Pomelo applications.

## Overview

The Pomelo framework includes a built-in monitoring and administration system that provides:

1. Real-time server monitoring (memory usage, CPU, connections)
2. Remote administration capabilities
3. Command-line interface for server management
4. Process and application lifecycle control

The monitoring system uses a master-agent architecture where each server reports to a master server, which provides a centralized point for monitoring and administration.

```mermaid
graph TD
    subgraph "Monitoring Architecture"
        Master["Master Server"]
        MonitorConsole["Monitor Console"]
        AdminClient["Admin Client"]
        
        subgraph "Server Processes"
            Server1["Game Server 1"]
            Server2["Game Server 2"]
            ServerN["Game Server N"]
        end
        
        Master --- MonitorConsole
        AdminClient --- Master
        Server1 --- MonitorConsole
        Server2 --- MonitorConsole
        ServerN --- MonitorConsole
    end
```

Sources: [lib/monitor/monitor.js:11-28](), [bin/pomelo:18-19]()

## Monitoring Component

The monitoring component is responsible for collecting and reporting server metrics. It's implemented as a standard Pomelo component that's loaded during the application startup process.

### Architecture

Each server in a Pomelo application has a monitor client that connects to the master server. The monitor client reports server information such as memory usage, CPU usage, and other metrics.

```mermaid
sequenceDiagram
    participant "Server Process" as Server
    participant "Monitor Component" as Monitor
    participant "Master Server" as Master
    
    Server->>Monitor: "start()"
    Monitor->>Monitor: "registerDefaultModules()"
    Monitor->>Monitor: "loadModules()"
    Monitor->>Master: "connect to master"
    Master-->>Monitor: "connection established"
    Monitor-->>Server: "monitoring started"
    
    loop Periodic Reporting
        Monitor->>Master: "report metrics"
    end
```

Sources: [lib/monitor/monitor.js:32-58](), [lib/components/monitor.js:15-29]()

### Implementation

The monitor component is implemented in two main files:

1. `lib/components/monitor.js` - The component wrapper
2. `lib/monitor/monitor.js` - The actual monitor implementation

The monitor creates a console client that connects to the master server and reports server information:

```mermaid
classDiagram
    class Monitor {
        -app
        -serverInfo
        -masterInfo
        -modules
        -monitorConsole
        +start(cb)
        +startConsole(cb)
        +stop(cb)
        +reconnect(masterInfo)
    }
    
    class Component {
        -monitor
        +start(cb)
        +stop(force, cb)
        +reconnect(masterInfo)
    }
    
    Component --> Monitor: contains
```

Sources: [lib/monitor/monitor.js:11-84](), [lib/components/monitor.js:15-37]()

## Administration Console

The administration console provides a way to manage and control Pomelo applications. It includes both server-side modules and client-side tools.

### Console Module

The console module (`__console__`) handles administrative commands sent to servers:

```mermaid
graph TD
    subgraph "Console Module"
        Client["Client Handler"]
        Monitor["Monitor Handler"]
        
        Client --> Stop["stop()"]
        Client --> Kill["kill()"]
        Client --> List["list()"]
        Client --> Add["add()"]
        Client --> Restart["restart()"]
        Client --> AddCron["addCron()"]
        Client --> RemoveCron["removeCron()"]
        Client --> Blacklist["blacklist()"]
        
        Monitor --> StopM["stop handler"]
        Monitor --> ListM["list handler"]
        Monitor --> KillM["kill handler"]
        Monitor --> RestartM["restart handler"]
        Monitor --> CronsM["cron handlers"]
        Monitor --> BlacklistM["blacklist handler"]
    end
```

Sources: [lib/modules/console.js:13-19](), [lib/modules/console.js:25-81](), [lib/modules/console.js:83-114]()

### Command Processing Flow

When an administration command is issued, it follows this flow:

```mermaid
sequenceDiagram
    participant "Admin CLI" as CLI
    participant "Admin Client" as Client
    participant "Master Server" as Master
    participant "Target Server" as Server
    
    CLI->>Client: "issue command"
    Client->>Master: "send command"
    
    alt Command for specific server
        Master->>Server: "forward command"
        Server->>Server: "process command"
        Server-->>Master: "return result"
    else Command for all servers
        Master->>Server: "broadcast command"
        Server->>Server: "process command"
        Server-->>Master: "return result"
    end
    
    Master-->>Client: "aggregate results"
    Client-->>CLI: "display results"
```

Sources: [lib/modules/console.js:115-175](), [bin/pomelo:76-116]()

## Command-Line Interface

Pomelo provides a powerful command-line interface for monitoring and administering applications. The CLI is available through the `pomelo` command.

### Available Commands

The CLI supports the following main administration commands:

| Command | Description | Options |
|---------|-------------|---------|
| `list` | List all servers and their status | `--username`, `--password`, `--host`, `--port` |
| `add` | Add a new server to the cluster | `--username`, `--password`, `--host`, `--port` |
| `stop` | Stop specific servers | `--username`, `--password`, `--host`, `--port` |
| `kill` | Kill the entire application | `--username`, `--password`, `--host`, `--port`, `--force` |
| `restart` | Restart servers | `--username`, `--password`, `--host`, `--port`, `--type`, `--id` |

Sources: [bin/pomelo:68-128]()

### Example Usage

To list all servers in a Pomelo application:

```
pomelo list
```

To stop a specific server:

```
pomelo stop connector-server-1
```

To restart all servers of a specific type:

```
pomelo restart --type connector
```

Sources: [bin/pomelo:68-102]()

## Monitoring Metrics

The monitoring system collects and reports the following metrics for each server:

| Metric | Description |
|--------|-------------|
| `serverId` | Server identifier |
| `serverType` | Type of server (connector, game, etc.) |
| `pid` | Process ID |
| `rss` | Resident Set Size (memory usage in MB) |
| `heapTotal` | Total heap size (in MB) |
| `heapUsed` | Used heap size (in MB) |
| `uptime` | Server uptime (in minutes) |

These metrics are available through the `list` command and can be used to monitor the health of your Pomelo application.

```mermaid
graph TD
    subgraph "Server Metrics Collection"
        List["list command"]
        List -->|"triggers"| Agent["monitor agent"]
        Agent -->|"collects"| ServerMetrics["server metrics"]
        ServerMetrics -->|"includes"| Memory["memory metrics"]
        ServerMetrics -->|"includes"| Process["process metrics"]
        Memory -->|"contains"| RSS["RSS (MB)"]
        Memory -->|"contains"| HeapTotal["Heap Total (MB)"]
        Memory -->|"contains"| HeapUsed["Heap Used (MB)"]
        Process -->|"contains"| PID["Process ID"]
        Process -->|"contains"| Uptime["Uptime (min)"]
    end
```

Sources: [lib/modules/console.js:34-44](), [bin/pomelo:377-411]()

## Server Management Operations

### Starting Servers

New servers can be added to a running Pomelo application using the `add` command. The command checks if the specified port is available and then starts the server:

```mermaid
flowchart TD
    A["add command"] --> B{"Check port"}
    B -->|"Port available"| C["Start server"]
    B -->|"Port occupied"| D["Return error"]
    C --> E["Server started"]
```

Sources: [lib/modules/console.js:252-258](), [lib/modules/console.js:348-373]()

### Stopping Servers

Servers can be stopped gracefully using the `stop` command:

```mermaid
flowchart TD
    A["stop command"] --> B{"Specific servers?"}
    B -->|"Yes"| C["Stop specified servers"]
    B -->|"No"| D["Stop all servers"]
    C --> E["Return status"]
    D --> F["Notify all servers"]
    F --> G["Stop application"]
    G --> E
```

Sources: [lib/modules/console.js:148-175](), [bin/pomelo:91-102]()

### Restarting Servers

The `restart` command allows restarting specific servers or all servers of a certain type:

```mermaid
flowchart TD
    A["restart command"] --> B{"Server ID specified?"}
    B -->|"Yes"| C["Restart specific server"]
    B -->|"No"| D{"Server type specified?"}
    D -->|"Yes"| E["Restart all servers of type"]
    D -->|"No"| F["Restart all servers"]
    C --> G["Return results"]
    E --> G
    F --> G
```

Sources: [lib/modules/console.js:177-232](), [bin/pomelo:118-128]()

## Security Considerations

The administration interface requires authentication using a username and password. Default credentials are:

- Username: `admin`
- Password: `admin`

It is highly recommended to change these default credentials for production deployments.

Sources: [bin/pomelo:32-33]()

## Integration with Custom Monitoring Systems

The monitor component can be extended with custom modules to integrate with external monitoring systems or to collect additional metrics. This is done by implementing a module that conforms to Pomelo's module interface and registering it with the monitor.

Sources: [lib/monitor/monitor.js:38]()

## Conclusion

Pomelo's monitoring and administration system provides a comprehensive set of tools for observing and managing your game servers. By utilizing these tools, you can ensure the stability and performance of your Pomelo application, respond quickly to issues, and perform administrative tasks without service disruption.

For more detailed information about specific components of the monitoring system, see [Monitor Component](#9.1) and [Administration Console](#9.2).

---

# Page: Monitor Component

# Monitor Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/components/monitor.js
- lib/monitor/monitor.js

</details>



## Purpose and Scope

The Monitor Component is a critical part of Pomelo's infrastructure that provides monitoring and administration capabilities for Pomelo servers. It creates and manages a monitor client that connects to the master server, enabling centralized monitoring across the distributed Pomelo application. The component is responsible for collecting, reporting, and managing monitoring data, facilitating real-time visibility into server performance and status.

This document focuses on the Monitor Component's implementation and integration within Pomelo. For information about using the administration console for monitoring, see [Administration Console](#9.2).

## Architecture Overview

The Monitor Component fits within Pomelo's broader architecture as part of the monitoring and administration layer. Each server in a Pomelo application runs its own Monitor Component instance, which reports back to the master server.

```mermaid
graph TD
    subgraph "Pomelo Server"
        A["Application"] -->|uses| MC["Monitor Component"]
        MC -->|creates| MCon["Monitor Console"]
    end
    
    subgraph "Master Server"
        MS["Master Server"] -->|manages| AC["Admin Console"]
    end
    
    MCon -->|connects to| MS
    
    subgraph "Other Servers"
        OS1["Frontend Server"] -->|runs| MC1["Monitor Component"]
        OS2["Backend Server"] -->|runs| MC2["Monitor Component"]
        MC1 -->|reports to| MS
        MC2 -->|reports to| MS
    end
```

Sources: [lib/monitor/monitor.js:11-28](), [lib/components/monitor.js:19-21]()

## Component Implementation

The Monitor Component is structured as a standard Pomelo component with the unique name `__monitor__`. It wraps the Monitor implementation, providing the standard component lifecycle methods.

```mermaid
classDiagram
    class Component {
        -monitor: Monitor
        +name: "__monitor__"
        +start(cb)
        +stop(force, cb)
        +reconnect(masterInfo)
    }
    
    class Monitor {
        -app: Application
        -serverInfo: Object
        -masterInfo: Object
        -modules: Array
        -monitorConsole: MonitorConsole
        +start(cb)
        +startConsole(cb)
        +stop(cb)
        +reconnect(masterInfo)
    }
    
    Component --> Monitor: contains
```

Sources: [lib/components/monitor.js:15-37](), [lib/monitor/monitor.js:11-66]()

### Monitor Console

At the core of the Monitor Component is the Monitor Console, which is created using the `pomelo-admin` module. This console establishes a connection to the master server, transmitting server information and status data.

When a Monitor Component initializes, it creates a Monitor Console with the following configuration:

```javascript
this.monitorConsole = admin.createMonitorConsole({
  id: this.serverInfo.id,
  type: this.app.getServerType(),
  host: this.masterInfo.host,
  port: this.masterInfo.port,
  info: this.serverInfo,
  env: this.app.get(Constants.RESERVED.ENV),
  authServer: app.get('adminAuthServerMonitor')
});
```

Sources: [lib/monitor/monitor.js:19-27]()

## Module System

The Monitor Component employs a modular approach to monitoring functionality. When started, it:

1. Registers default monitoring modules
2. Loads these modules into the monitor console
3. Starts each module in sequence

```mermaid
sequenceDiagram
    participant App as Application
    participant MC as MonitorComponent
    participant Mon as Monitor
    participant ModUtil as moduleUtil
    participant Console as MonitorConsole
    
    App->>MC: start()
    MC->>Mon: start(cb)
    Mon->>ModUtil: registerDefaultModules()
    Mon->>Mon: startConsole(cb)
    Mon->>ModUtil: loadModules(this, monitorConsole)
    Mon->>Console: start()
    Console-->>Mon: callback
    Mon->>ModUtil: startModules(modules)
    ModUtil-->>Mon: callback
    Mon-->>MC: callback
    MC-->>App: callback
```

Sources: [lib/monitor/monitor.js:32-58]()

The modules provide specific monitoring functionalities, such as server statistics, connection monitoring, and performance metrics.

## Component Lifecycle

### Initialization

The Monitor Component is initialized with the application context and options:

```javascript
var Component = function(app, opts) {
  this.monitor = new Monitor(app, opts);
};
```

Sources: [lib/components/monitor.js:19-21]()

### Starting

When the component starts, it:
1. Registers default monitoring modules
2. Loads these modules
3. Initializes the monitor console connection to the master server
4. Starts each monitoring module

```javascript
Monitor.prototype.start = function(cb) {
  moduleUtil.registerDefaultModules(false, this.app, this.closeWatcher);
  this.startConsole(cb);
};
```

Sources: [lib/monitor/monitor.js:32-35]()

### Stopping

When stopping, the component:
1. Stops the monitor console connection
2. Clears the modules array
3. Invokes the callback asynchronously

```javascript
Monitor.prototype.stop = function(cb) {
  this.monitorConsole.stop();
  this.modules = [];
  process.nextTick(function() {
    utils.invokeCallback(cb);
  });
};
```

Sources: [lib/monitor/monitor.js:60-66]()

### Reconnection

The Monitor Component provides a reconnection mechanism to handle master server changes:

```mermaid
flowchart TD
    A["reconnect(masterInfo)"] --> B["stop(callback)"]
    B --> C["create new MonitorConsole with updated masterInfo"]
    C --> D["startConsole(callback)"]
    D --> E["log reconnection completion"]
```

Sources: [lib/monitor/monitor.js:69-84]()

## Integration with Pomelo

The Monitor Component integrates with Pomelo through the standard component system. It's registered with the application and loaded like other components.

```mermaid
graph TD
    A["Application"] -->|loads component| B["MonitorComponent"]
    B -->|creates| C["Monitor"]
    C -->|creates| D["MonitorConsole"]
    D -->|connects to| E["Master Server"]
    E -->|shows data in| F["Admin Console"]
    
    C -->|registers and loads| G["Monitoring Modules"]
    G -->|monitor| H["Server Statistics"]
    G -->|monitor| I["Connections"]
    G -->|monitor| J["Performance"]
```

Sources: [lib/components/monitor.js:15-37](), [lib/monitor/monitor.js:11-84]()

## Authentication Support

The Monitor Component includes support for authentication when connecting to the master server, enhancing security for the monitoring system:

```javascript
this.monitorConsole = admin.createMonitorConsole({
  // ...other parameters
  authServer: app.get('adminAuthServerMonitor') // auth server function
});
```

Sources: [lib/monitor/monitor.js:19-27]()

## Error Handling

The Monitor Console includes error event handling to log any issues that occur during monitoring:

```javascript
this.monitorConsole.on('error', function(err) {
  if(!!err) {
    logger.error('monitorConsole encounters with error: %j', err.stack);
    return;
  }
});
```

Sources: [lib/monitor/monitor.js:52-57]()

## Summary

The Monitor Component provides essential monitoring capabilities for Pomelo applications, enabling real-time visibility into server performance and status. It creates a monitor console that connects to the master server, loads monitoring modules, and manages the lifecycle of monitoring functionality. This component is a critical part of Pomelo's administration and monitoring infrastructure, allowing for centralized monitoring of distributed Pomelo applications.

---

# Page: Administration Console

# Administration Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bin/pomelo
- lib/modules/console.js

</details>



The Pomelo Administration Console provides a way to monitor and manage Pomelo applications during runtime. It allows administrators to view server status, manage server processes, handle cron jobs, and perform various administrative tasks without restarting the entire application. The console works through a command-line interface that communicates with the master server, which then relays commands to individual server instances.

For information about the monitoring component that provides the underlying monitoring capabilities used by the administration console, see [Monitor Component](#9.1).

## Command-Line Interface

The Pomelo framework includes a built-in command-line interface for administration. The CLI is accessed through the `pomelo` command in your terminal and connects to the master server's admin port.

### Connection Parameters

When using administrative commands, you can specify the following connection parameters:

| Parameter | Option | Default | Description |
|-----------|--------|---------|-------------|
| Username | `-u, --username` | admin | Administration username |
| Password | `-p, --password` | admin | Administration password |
| Host | `-h, --host` | 127.0.0.1 | Master server host |
| Port | `-P, --port` | 3005 | Master server port |

Sources: [bin/pomelo:70-73](), [bin/pomelo:80-83](), [bin/pomelo:92-96](), [bin/pomelo:106-109](), [bin/pomelo:120-123]()

## Core Commands

### Listing Servers

The `list` command provides information about all running server instances in your Pomelo application.

```
pomelo list [-u username] [-p password] [-h host] [-P port]
```

This displays a table with information about each server, including:
- Server ID
- Server Type
- Process ID (PID)
- Memory usage (RSS, Heap Total, Heap Used)
- Uptime

Example output:
```
serverId      serverType    pid       rss(M)     heapTotal(M)  heapUsed(M)  uptime(m)
connector-1   connector     12345     75.4       50.2          35.8         120.5
connector-2   connector     12346     78.6       52.1          38.2         120.5
area-1        area          12347     65.3       45.8          30.1         120.4
chat-1        chat          12348     60.7       40.6          28.9         120.4
```

Sources: [bin/pomelo:68-76](), [lib/modules/console.js:234-250]()

### Adding Servers

The `add` command lets you dynamically add new server instances to a running Pomelo application.

```
pomelo add host=127.0.0.1 port=3150 serverId=area-server-2 serverType=area
```

This command supports two modes:
1. Adding a single server with specific parameters
2. Adding a cluster of servers using the `clusterCount` parameter

The required parameters for a single server are:
- `host` - The host name or IP address
- `port` - The port number
- `serverId` - A unique identifier for the server
- `serverType` - The type of server to add

Sources: [bin/pomelo:78-89](), [lib/modules/console.js:252-259](), [lib/modules/console.js:348-354]()

### Stopping Servers

The `stop` command stops one or more server instances:

```
pomelo stop [serverId1] [serverId2]
```

If no server IDs are provided, all servers will be stopped.

Sources: [bin/pomelo:91-102](), [lib/modules/console.js:148-175]()

### Restarting Servers

The `restart` command restarts one or more server instances:

```
pomelo restart [-t serverType] [-i serverId]
```

You can restart specific servers by:
- Server ID(s): `pomelo restart connector-1 area-1`
- Server type: `pomelo restart -t connector`
- All servers: `pomelo restart`

Sources: [bin/pomelo:118-128](), [lib/modules/console.js:177-232]()

### Killing the Application

The `kill` command terminates the entire Pomelo application:

```
pomelo kill [-f]
```

The `-f` or `--force` option forcibly kills all Node.js processes, which should be used with caution.

Sources: [bin/pomelo:104-116](), [lib/modules/console.js:116-146]()

## Additional Commands

### Managing Cron Jobs

The administration console allows you to add or remove cron jobs for scheduled tasks:

```
# Add a cron job
pomelo add id=some-task action=someAction time=0 30 10 * * * serverId=area-1

# Remove a cron job
pomelo remove id=some-task
```

When adding a cron job, you must specify:
- `id` - Unique identifier for the task
- `action` - The action to perform
- `time` - Cron expression for scheduling
- `serverId` or `serverType` - Where to run the job

Sources: [lib/modules/console.js:261-269]()

### Managing IP Blacklist

You can blacklist IP addresses to prevent connections from specific clients:

```
pomelo blacklist 192.168.0.1 10.0.0.5
```

This adds the specified IP addresses to the blacklist of all frontend servers.

Sources: [lib/modules/console.js:271-283]()

## Architecture

### Administration Console Flow

```mermaid
sequenceDiagram
    participant "CLI" as CLI
    participant "Admin Client" as AC
    participant "Master Server" as MS
    participant "Server Processes" as SP

    CLI->>AC: "Execute command (list, add, stop, etc.)"
    AC->>MS: "Connect to master server"
    MS->>MS: "Authenticate admin user"
    AC->>MS: "Send command request"
    
    alt Command targets specific servers
        MS->>SP: "Forward command to target servers"
        SP->>SP: "Execute command"
        SP->>MS: "Return result"
    else Command targets all servers
        MS->>SP: "Broadcast command to all servers"
        SP->>SP: "Execute command"
        SP->>MS: "Return results"
    end
    
    MS->>AC: "Aggregate and return results"
    AC->>CLI: "Display results to admin"
```

Sources: [bin/pomelo:495-505](), [lib/modules/console.js:84-114]()

### Console Module Integration

```mermaid
graph TD
    A["Pomelo CLI"] -->|"Uses"| B["Admin Client"]
    B -->|"Connects to"| C["Master Server"]
    
    subgraph "Master Server Process"
        C -->|"Loads"| D["Console Module"]
        D -->|"Registers"| E["clientHandler"]
        D -->|"Registers"| F["monitorHandler"]
    end
    
    subgraph "Server Processes"
        G["Monitor Component"]
    end
    
    F -->|"Communicates with"| G
    E -->|"Controls"| F
```

Sources: [bin/pomelo:12-18](), [lib/modules/console.js:13-23]()

### Command Processing Flow

```mermaid
flowchart TD
    A["CLI Command Input"] --> B["Admin Client"]
    B --> C["Master Server Console Module"]
    
    C --> D{"Command Type?"}
    
    D -->|"list"| E["Request server stats"]
    D -->|"add"| F["Add new server"]
    D -->|"stop"| G["Stop server(s)"]
    D -->|"kill"| H["Kill application"]
    D -->|"restart"| I["Restart server(s)"]
    D -->|"addCron"| J["Add cron job"]
    D -->|"removeCron"| K["Remove cron job"]
    D -->|"blacklist"| L["Add to blacklist"]
    
    E --> M["Collect server metrics"]
    F --> N["Start new server process"]
    G --> O["Send stop signal"]
    H --> P["Send kill signal to all"]
    I --> Q["Stop then restart process"]
    J --> R["Register cron job"]
    K --> S["Unregister cron job"]
    L --> T["Update connector blacklist"]
```

Sources: [lib/modules/console.js:25-81](), [lib/modules/console.js:84-114]()

## Example Usage

### Monitoring Server Status

To monitor the status of all servers in your Pomelo application:

```bash
pomelo list
```

This command connects to the master server and retrieves information about all running server instances, displaying memory usage, uptime, and other metrics in a tabular format.

### Scaling Server Instances

To dynamically scale your application by adding a new server:

```bash
pomelo add host=192.168.1.10 port=3150 serverId=connector-3 serverType=connector
```

Or to add multiple server instances at once:

```bash
pomelo add host=192.168.1.10 port=3150 serverType=connector clusterCount=2
```

### Server Maintenance

To restart a specific server for maintenance:

```bash
pomelo restart -i connector-1
```

To restart all servers of a particular type:

```bash
pomelo restart -t area
```

### Security Management

To block connections from suspected malicious IP addresses:

```bash
pomelo blacklist 192.168.1.100 10.0.0.25
```

## Troubleshooting

### Connection Issues

If you encounter connection errors when using the administration console:

1. Verify that the master server is running
2. Check that the host and port specified match the master server's configuration
3. Ensure that the username and password are correct
4. Check network connectivity and firewall settings

### Permission Issues

If commands are rejected due to permission issues:

1. Verify that you're using the correct admin credentials
2. Check the `adminUser.json` file in your project for valid admin users
3. Restart the master server if you've recently updated admin credentials

Sources: [bin/pomelo:38](), [bin/pomelo:43]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/util/appUtil.js
- lib/util/utils.js

</details>



## Overview

This document details the utility functions provided by Pomelo that support application configuration, component management, string manipulation, network operations, and other common tasks. These utilities serve as the foundational building blocks that enable Pomelo's modular architecture to function efficiently.

Pomelo provides two main utility modules:
- `appUtil.js`: Functions focused on application configuration and component lifecycle management
- `utils.js`: General-purpose utilities for common operations

Sources: [lib/util/appUtil.js:1-263](), [lib/util/utils.js:1-352]()

## Utility Functions Architecture

The utility functions in Pomelo are organized into distinct categories that support different aspects of the framework's functionality.

```mermaid
graph TD
    subgraph "Pomelo Utility Functions"
        AppUtils["Application Utilities<br>(appUtil.js)"]
        GenUtils["General Utilities<br>(utils.js)"]
    end
    
    subgraph "Application Utilities"
        AppUtils --> Config["Configuration Functions"]
        AppUtils --> CompMgmt["Component Management"]
        AppUtils --> Lifecycle["Lifecycle Functions"]
    end
    
    subgraph "General Utilities"
        GenUtils --> StringUtil["String Utilities"]
        GenUtils --> NetworkUtil["Network Utilities"]
        GenUtils --> ObjectUtil["Object Utilities"]
        GenUtils --> CallbackUtil["Callback Handling"]
    end
    
    Config --> defaultConfig["defaultConfiguration()"]
    Config --> parseArgs["parseArgs()"]
    Config --> setupEnv["setupEnv()"]
    Config --> loadServers["loadServers()"]
    Config --> loadMaster["loadMaster()"]
    
    CompMgmt --> loadDefaultComp["loadDefaultComponents()"]
    CompMgmt --> stopComps["stopComps()"]
    CompMgmt --> optComponents["optComponents()"]
    
    Lifecycle --> loadLifecycle["loadLifecycle()"]
    
    StringUtil --> endsWith["endsWith()"]
    StringUtil --> startsWith["startsWith()"] 
    StringUtil --> hasChineseChar["hasChineseChar()"]
    StringUtil --> unicodeToUtf8["unicodeToUtf8()"]
    StringUtil --> format["format()"]
    
    NetworkUtil --> ping["ping()"]
    NetworkUtil --> checkPort["checkPort()"]
    NetworkUtil --> isLocal["isLocal()"]
    
    ObjectUtil --> size["size()"]
    ObjectUtil --> extends["extends()"]
    ObjectUtil --> arrayDiff["arrayDiff()"]
    ObjectUtil --> isObject["isObject()"]
    ObjectUtil --> loadCluster["loadCluster()"]
    
    CallbackUtil --> invokeCallback["invokeCallback()"]
```

Sources: [lib/util/appUtil.js:10-262](), [lib/util/utils.js:8-351]()

## Application Utilities (appUtil.js)

The application utilities in `appUtil.js` focus on configuring and managing the Pomelo application lifecycle. These utilities handle server configuration, component loading and management, and application initialization.

### Configuration Functions

#### defaultConfiguration

The `defaultConfiguration` function initializes the application configuration by parsing command line arguments, setting up the environment, loading master and server configurations, and configuring the logger.

```javascript
module.exports.defaultConfiguration = function(app) {
  var args = parseArgs(process.argv);
  setupEnv(app, args);
  loadMaster(app);
  loadServers(app);
  processArgs(app, args);
  configLogger(app);
  loadLifecycle(app);
};
```

Sources: [lib/util/appUtil.js:13-21]()

#### parseArgs

Parses command line arguments into a structured object for application configuration.

Sources: [lib/util/appUtil.js:222-243]()

#### setupEnv

Sets up the application environment (development, production, etc.).

Sources: [lib/util/appUtil.js:193-195]()

#### loadServers

Loads server configurations from the `config/servers.json` file.

Sources: [lib/util/appUtil.js:130-150]()

#### loadMaster

Loads master server configuration from the `config/master.json` file.

Sources: [lib/util/appUtil.js:155-158]()

### Component Management Functions

#### loadDefaultComponents

Loads the default components for a Pomelo application based on its server type (master, frontend, or backend).

```javascript
module.exports.loadDefaultComponents = function(app) {
  // Different components are loaded based on server type
  if (app.serverType === Constants.RESERVED.MASTER) {
    app.load(pomelo.master, app.get('masterConfig'));
  } else {
    // Load common components
    app.load(pomelo.proxy, app.get('proxyConfig'));
    // Load frontend-specific components if needed
    if (app.isFrontend()) {
      app.load(pomelo.connection, app.get('connectionConfig'));
      app.load(pomelo.connector, app.get('connectorConfig'));
      app.load(pomelo.session, app.get('sessionConfig'));
      app.load(pomelo.pushScheduler, app.get('pushSchedulerConfig'));
    }
    // Load backend components
    app.load(pomelo.backendSession, app.get('backendSessionConfig'));
    app.load(pomelo.channel, app.get('channelConfig'));
    app.load(pomelo.server, app.get('serverConfig'));
  }
  // Common component for all server types
  app.load(pomelo.monitor, app.get('monitorConfig'));
};
```

Sources: [lib/util/appUtil.js:45-71]()

#### stopComps

Stops components recursively, calling each component's `stop` method if it exists.

Sources: [lib/util/appUtil.js:81-95]()

#### optComponents

Applies a method (like start, stop) to a list of components sequentially.

```javascript
module.exports.optComponents = function(comps, method, cb) {
  async.forEachSeries(comps, function(comp, done) {
    if (typeof comp[method] === 'function') {
      compmethod;
    } else {
      done();
    }
  }, function(err) {
    utils.invokeCallback(cb, err);
  });
};
```

Sources: [lib/util/appUtil.js:106-125]()

## General Utilities (utils.js)

The general utilities in `utils.js` provide common functionality used throughout the Pomelo framework.

### Callback Handling

#### invokeCallback

Safely invokes a callback function if it exists, with variable number of arguments.

```javascript
utils.invokeCallback = function(cb) {
  if (typeof cb === 'function') {
    var len = arguments.length;
    // Optimized for common cases (1-4 arguments)
    if(len == 1) {
      return cb();
    }
    if(len == 2) {
      return cb(arguments[1]);
    }
    // For more arguments, create an array and apply
    var args = Array(len - 1);
    for (i = 1; i < len; i++)
      args[i - 1] = arguments[i];
    cb.apply(null, args);
  }
};
```

Sources: [lib/util/utils.js:13-38]()

### String Utilities

```mermaid
flowchart LR
    Input["Input String"] --> StringOps["String Operations"]
    
    subgraph "StringOps"
        startsWith["startsWith()"]
        endsWith["endsWith()"]
        hasChineseChar["hasChineseChar()"]
        unicodeToUtf8["unicodeToUtf8()"]
    end
    
    StringOps --> Result["Processed Result"]
```

Sources: [lib/util/utils.js:56-180]()

#### startsWith / endsWith

Check if a string starts or ends with a given prefix or suffix.

Sources: [lib/util/utils.js:56-74]()

#### hasChineseChar

Checks if a string contains Chinese characters using a regular expression.

Sources: [lib/util/utils.js:125-131]()

#### unicodeToUtf8

Transforms unicode characters to UTF-8 encoding, handling various Unicode ranges.

Sources: [lib/util/utils.js:136-180]()

#### format

Formats a date into a string with custom patterns.

Sources: [lib/util/utils.js:97-120]()

### Object Utilities

#### size

Counts the non-function properties in an object.

```javascript
utils.size = function(obj) {
  var count = 0;
  for (var i in obj) {
    if (obj.hasOwnProperty(i) && typeof obj[i] !== 'function') {
      count++;
    }
  }
  return count;
};
```

Sources: [lib/util/utils.js:43-51]()

#### extends

Extends an object with properties from another object.

Sources: [lib/util/utils.js:304-313]()

#### arrayDiff

Compares two arrays and returns elements from the first array that aren't in the second.

Sources: [lib/util/utils.js:79-92]()

#### isObject

Checks if a value is an object (and not null).

Sources: [lib/util/utils.js:349-351]()

### Network Utilities

```mermaid
sequenceDiagram
    participant App as "Pomelo Application"
    participant Utils as "Network Utils"
    participant Exec as "Child Process Exec"
    participant Host as "Remote Host"
    
    App->>Utils: ping(host, callback)
    
    alt Host is local
        Utils->>App: callback(true)
    else Host is remote
        Utils->>Exec: exec("ping -w 15 " + host)
        Exec->>Host: Ping Request
        Host->>Exec: Ping Response
        Exec->>Utils: Result
        
        alt Ping successful
            Utils->>App: callback(true)
        else Ping failed
            Utils->>App: callback(false)
        end
    end
    
    App->>Utils: checkPort(server, callback)
    Utils->>Exec: Generate and execute command
    Exec->>Host: Check if port is in use
    Host->>Exec: Port status
    Exec->>Utils: Result
    
    alt Port in use
        Utils->>App: callback("busy")
    else Port free
        Utils->>App: callback("leisure")
    else Error occurred
        Utils->>App: callback("error")
    end
```

Sources: [lib/util/utils.js:186-251]()

#### ping

Pings a server to check if the network is available.

Sources: [lib/util/utils.js:186-199]()

#### checkPort

Checks if a server port is available (not in use).

Sources: [lib/util/utils.js:205-251]()

#### isLocal

Determines if a host is local based on IP address.

Sources: [lib/util/utils.js:253-260]()

### Server Utilities

#### loadCluster

Loads a cluster of servers by creating multiple server instances based on a template configuration.

Sources: [lib/util/utils.js:266-302]()

#### headHandler

Parses a network packet header to extract the payload length.

Sources: [lib/util/utils.js:315-324]()

## Application Lifecycle Utility Flow

The following diagram illustrates how utility functions participate in the Pomelo application lifecycle:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant AppUtil as "appUtil.js"
    participant Utils as "utils.js"
    participant Components as "Components"
    
    App->>AppUtil: defaultConfiguration(app)
    AppUtil->>AppUtil: parseArgs(process.argv)
    AppUtil->>AppUtil: setupEnv(app, args)
    AppUtil->>AppUtil: loadMaster(app)
    AppUtil->>AppUtil: loadServers(app)
    AppUtil->>AppUtil: processArgs(app, args)
    AppUtil->>AppUtil: configLogger(app)
    AppUtil->>AppUtil: loadLifecycle(app)
    
    App->>AppUtil: loadDefaultComponents(app)
    AppUtil->>App: app.load(components)
    
    App->>AppUtil: startByType(app)
    
    App->>AppUtil: optComponents(comps, "start")
    AppUtil->>Components: comp.start()
    AppUtil->>Utils: invokeCallback(cb)
    
    App->>AppUtil: optComponents(comps, "afterStart")
    AppUtil->>Components: comp.afterStart()
    AppUtil->>Utils: invokeCallback(cb)
    
    App->>AppUtil: stopComps(comps)
    AppUtil->>Components: comp.stop()
    AppUtil->>AppUtil: stopComps() (recursively)
    AppUtil->>Utils: invokeCallback(cb)
```

Sources: [lib/util/appUtil.js:13-125](), [lib/util/utils.js:13-38]()

## Usage Examples

### Application Configuration

```javascript
// In app.js
var pomelo = require('pomelo');
var app = pomelo.createApp();

// The appUtil.defaultConfiguration is called internally
app.configure('production', 'master', function() {
  // Master server configuration
});

app.configure('production', 'connector', function() {
  // Connector server configuration
});

app.start();
```

### Component Lifecycle Management

```javascript
// Custom component with lifecycle methods
var component = {
  start: function(cb) {
    // Initialize the component
    cb();
  },
  afterStart: function(cb) {
    // Do something after all components have started
    cb();
  },
  stop: function(force, cb) {
    // Clean up resources
    cb();
  }
};

// The following would be called internally by Pomelo
appUtil.optComponents([component], 'start', function(err) {
  if (err) {
    console.error('Failed to start component:', err);
  }
});

// When shutting down
appUtil.stopComps([component], 0, false, function() {
  console.log('Component stopped');
});
```

### Using Network Utilities

```javascript
var utils = require('./lib/util/utils');

// Check if a server is reachable
utils.ping('game-server.example.com', function(reachable) {
  if (reachable) {
    console.log('Server is reachable');
  } else {
    console.log('Server is not reachable');
  }
});

// Check if a port is available
var server = {host: 'localhost', port: 3010};
utils.checkPort(server, function(status) {
  if (status === 'leisure') {
    console.log('Port is available');
  } else if (status === 'busy') {
    console.log('Port is in use');
  } else {
    console.log('Error checking port');
  }
});
```

## Related Documentation

For information about the application component system that utilizes these utilities, see [Component System](#2.2).

For details on the server architecture that these utilities support, see [Server Management](#3).

For information about session and channel management that rely on these utilities, see [Session Management](#5) and [Messaging and Channels](#6).