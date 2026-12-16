<!-- source: DeepWiki mcp.deepwiki.com · repo name5566/leaf · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- leaf.go

</details>



## Purpose and Scope

The Leaf framework is a pragmatic game server framework written in Go (golang) designed to provide a foundation for building modular, reliable, and efficient game servers with multicore support. This document introduces the overall architecture, core components, and design philosophy of Leaf.

For detailed implementation instructions, see [Getting Started](#1.1) or the [Architecture Overview](#1.2).

## Key Features

```
- Simple and intuitive APIs for game server development
- Self-healing design to recover from runtime errors
- Efficient multicore utilization through modular architecture
- Clean separation of concerns with well-defined interfaces
- Support for both TCP and WebSocket protocols
- Flexible message processing with JSON and Protobuf support
```

Sources: [README.md:7-11](), [TUTORIAL_EN.md:8-12](), [TUTORIAL_ZH.md:6-10]()

## Framework Architecture

### System Architecture Diagram

```mermaid
graph TD
    A["Game Application"] --> B["Leaf Framework"]
    
    subgraph "Leaf Core Components"
        B --> C["Module System"]
        B --> D["Channel RPC"]
        B --> E["Network Layer"]
        B --> F["Data Management"]
        B --> G["Utilities"]
    end
    
    subgraph "Module System Details"
        C --> C1["Module Interface"]
        C --> C2["Skeleton Implementation"]
        C --> C3["Module Registration"]
    end
    
    subgraph "Channel RPC Details"
        D --> D1["ChanRPC Server"]
        D --> D2["ChanRPC Client"]
        D --> D3["Call/AsynCall/Go Methods"]
    end
    
    subgraph "Network Layer Details"
        E --> E1["TCP Server/Client"]
        E --> E2["WebSocket Server/Client"]
        E --> E3["Message Processors"]
        E --> E4["Gate Module"]
    end
    
    subgraph "Data Management Details"
        F --> F1["RecordFile System"]
    end
    
    subgraph "Utilities Details"
        G --> G1["Timer"]
        G --> G2["Logging System"]
        G --> G3["Console"]
        G --> G4["Go Utilities"]
    end
```

Sources: [leaf.go:13-46](), [TUTORIAL_ZH.md:45-56](), [TUTORIAL_EN.md:50-61]()

### Module Communication Flow

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant Gate as "Gate Module"
    participant Game as "Game Module"
    participant Login as "Login Module"
    
    Client->>Gate: Connect via TCP/WebSocket
    Gate->>Game: NewAgent (ChanRPC.Go)
    
    Client->>Gate: Send message
    Gate->>Game: Route message (Processor.SetRouter)
    Game->>Game: Handle message (skeleton.RegisterChanRPC)
    Game-->>Gate: Response message
    Gate-->>Client: Write response
    
    Client->>Gate: Disconnect
    Gate->>Game: CloseAgent (ChanRPC.Go)
```

Sources: [TUTORIAL_ZH.md:136-188](), [TUTORIAL_EN.md:141-194]()

## Core Components

### Module System

The module system is the foundation of Leaf's architecture. Each module runs in its own goroutine and follows a defined lifecycle:

```mermaid
flowchart LR
    A["module.Register()"] --> B["module.Init()"] 
    B --> C["module.Run()"]
    C --> D["module.Destroy()"]
    
    subgraph "Module Lifecycle"
        E["OnInit()"] --> F["Run(closeSig)"] --> G["OnDestroy()"]
    end
```

| Module Interface Method | Description | Called By |
|-------------------------|-------------|-----------|
| `OnInit()` | Initialization logic for a module | `module.Init()` in main goroutine |
| `Run(closeSig chan bool)` | Main logic loop of a module | `leaf.Run()` in separate goroutine |
| `OnDestroy()` | Cleanup logic for a module | `module.Destroy()` in main goroutine |

The `Module` interface is implemented by each module:

```go
type Module interface {
    OnInit()
    OnDestroy()
    Run(closeSig chan bool)
}
```

A common pattern is to use the `Skeleton` implementation which provides standard functionality for modules.

Sources: [leaf.go:26-31](), [TUTORIAL_ZH.md:33-43](), [TUTORIAL_EN.md:36-48]()

### Channel RPC System (chanrpc)

The Channel RPC system enables inter-module communication through a lightweight RPC mechanism:

```mermaid
graph TD
    A["Module A"] -- "ChanRPC.Go()" --> B["ChanRPC Server"]
    A -- "ChanRPC.Call()" --> B
    A -- "ChanRPC.AsynCall()" --> B
    B -- "Execute RPC" --> C["Handler Function"]
    B -- "Return Result" --> A
```

| Call Mode | Method | Description |
|-----------|--------|-------------|
| Synchronous | `Call0/1/N()` | Call and wait for return |
| Asynchronous | `AsynCall()` | Call with callback function |
| Go | `Go()` | Call and return immediately |

RPC handlers are registered using:

```go
skeleton.RegisterChanRPC("RPCName", handlerFunc)
```

Sources: [TUTORIAL_ZH.md:350-389](), [TUTORIAL_EN.md:355-394]()

### Network Layer

The network layer handles client connections and message routing:

```mermaid
flowchart TD
    A["Client"] <-->|"TCP/WebSocket"| B["Gate Module"]
    B --> C["Agent Management"]
    B --> D["Message Routing"]
    
    D --> E["Message Processor"]
    E --> F["JSON Processor"]
    E --> G["Protobuf Processor"]
    
    D --> H["Route to Modules"]
    H --> I["Game Module"]
    H --> J["Login Module"]
```

Messages in Leaf follow this structure:

| Component | Description |
|-----------|-------------|
| Length (len) | Size of data in bytes (default: 2 bytes) |
| Data | Message body encoded with JSON or Protobuf |

The network layer supports both TCP and WebSocket protocols for client connections.

Sources: [TUTORIAL_ZH.md:193-205](), [TUTORIAL_EN.md:199-210](), [TUTORIAL_ZH.md:251-282](), [TUTORIAL_EN.md:257-288]()

### Data Management

The RecordFile system manages game configuration data in CSV format:

```mermaid
flowchart LR
    A["CSV File"] -->|"readRf()"| B["RecordFile Object"]
    B -->|"Index()"| C["Row Data"]
    B -->|"Record()"| C
```

The system provides methods for:
- Loading CSV data into strongly-typed structures
- Indexing and efficient retrieval of data
- Type-safe access to configuration values

Sources: [TUTORIAL_ZH.md:478-517](), [TUTORIAL_EN.md:484-523]()

### Utilities

Leaf provides several utility components:

| Component | Description | Key Features |
|-----------|-------------|--------------|
| Timer | Task scheduling | `AfterFunc()`, cron expressions |
| Log | Logging system | Multiple log levels (Debug, Release, Error, Fatal) |
| Console | Remote management | Command execution interface |
| Go | Goroutine management | Error recovery, result handling, execution ordering |

Sources: [TUTORIAL_ZH.md:391-475](), [TUTORIAL_EN.md:396-481]()

## Initialization and Lifecycle

The main entry point of Leaf is the `Run()` function in [leaf.go:13-46]():

```go
func Run(mods ...module.Module) {
    // Initialize logger
    // Register and initialize modules
    // Initialize cluster
    // Initialize console
    // Handle signals for graceful shutdown
    // Destroy modules, cluster, console
}
```

The initialization process follows this sequence:

1. Initialize logger based on configuration
2. Register modules in the order they're provided
3. Initialize modules by calling their `OnInit()` methods in registration order
4. Start modules by running their `Run()` methods in separate goroutines
5. Wait for shutdown signal
6. Destroy modules by calling their `OnDestroy()` methods in reverse registration order

Sources: [leaf.go:13-46](), [TUTORIAL_ZH.md:23-43](), [TUTORIAL_EN.md:24-48]()

## Typical Usage Pattern

A typical Leaf application consists of several modules:

```mermaid
graph TD
    A["main.go"] --> B["leaf.Run()"]
    B --> C["gate.Module"]
    B --> D["game.Module"]
    B --> E["login.Module"]
    
    C --> F["gate/internal/module.go"]
    D --> G["game/internal/module.go"]
    E --> H["login/internal/module.go"]
```

Each module typically has:
1. An `external.go` file exposing the module and its ChanRPC
2. An `internal` package containing the implementation
3. A `module.go` file implementing the `Module` interface
4. A `handler.go` file containing message handlers

Sources: [TUTORIAL_ZH.md:284-347](), [TUTORIAL_EN.md:290-354]()

## Conclusion

The Leaf framework provides a comprehensive set of tools for building game servers. Its modular design, efficient communication mechanisms, and utilities make it well-suited for developing high-performance game servers in Go. The framework emphasizes simplicity, reliability, and efficiency, allowing developers to focus on game logic while leveraging Leaf's infrastructure for the underlying systems.

For more detailed information on specific components, refer to the other pages in this wiki.

---

