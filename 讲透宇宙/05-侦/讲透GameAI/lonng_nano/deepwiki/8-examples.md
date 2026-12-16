<!-- source: DeepWiki mcp.deepwiki.com · repo lonng/nano · page 8 Examples · fetched 2026-11-12 -->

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

