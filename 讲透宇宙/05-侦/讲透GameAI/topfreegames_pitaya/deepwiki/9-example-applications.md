<!-- source: DeepWiki mcp.deepwiki.com · repo topfreegames/pitaya · page 9 Example Applications · fetched 2026-11-12 -->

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

