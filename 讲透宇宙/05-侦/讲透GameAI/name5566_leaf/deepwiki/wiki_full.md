# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- leaf.go

</details>



This guide provides a step-by-step introduction to the Leaf game server framework, helping you install, set up, and create your first Leaf application. For more advanced topics, see [Architecture Overview](#1.2) and [Core Module System](#2).

## What is Leaf?

Leaf is a pragmatic game server framework written in Go (golang) designed for developing efficient and reliable multiplayer game servers. The framework emphasizes:

- Simple, easy-to-use APIs
- High reliability with self-healing capabilities
- Efficient multicore utilization
- Modular architecture for better code organization

Sources: [README.md:1-11]()

## Prerequisites

Before getting started with Leaf, you need:

- Go (golang) installed on your system
- Basic understanding of Go programming language
- Git for downloading the source code

## Installation

### Installing Leaf

1. Use Go's package manager to install Leaf:

```bash
go get github.com/name5566/leaf
```

2. Clone the LeafServer repository as a starting point (optional):

```bash
git clone https://github.com/name5566/leafserver
```

Sources: [TUTORIAL_EN.md:64-78](), [TUTORIAL_ZH.md:64-72]()

## Creating Your First Leaf Application

### Project Structure

A basic Leaf application typically follows this structure:

```
myproject/
├── bin/
│   └── conf/                   # Configuration files
│       └── server.json         # Server configuration
├── game/                       # Game module
│   ├── internal/
│   │   ├── handler.go          # Message handlers
│   │   └── module.go           # Module implementation
│   └── external.go             # Module interfaces
├── gate/                       # Gate module (manages connections)
│   ├── internal/
│   │   └── module.go
│   ├── router.go               # Message routing
│   └── external.go
├── login/                      # Login module
│   ├── internal/
│   │   └── module.go
│   └── external.go
├── msg/                        # Message definitions
│   └── msg.go
└── main.go                     # Entry point
```

Sources: [TUTORIAL_EN.md:291-302](), [TUTORIAL_ZH.md:286-297]()

### Basic Application Setup

Here's a diagram illustrating the basic components of a Leaf application:

**Core Components of a Leaf Application**

```mermaid
graph TD
    A["main.go"] --> B["leaf.Run()"]
    B --> C["Module Registration"]
    
    subgraph "Modules"
        M1["Game Module"]
        M2["Gate Module"]
        M3["Login Module"]
    end
    
    C --> M1
    C --> M2
    C --> M3
    
    M1 --> S1["Skeleton"]
    M2 --> S2["Skeleton"]
    M3 --> S3["Skeleton"]
    
    subgraph "Message Flow"
        CL["Client"] <--> M2
        M2 <--> M1
        M2 <--> M3
    end
```

Sources: [leaf.go:13-46](), [TUTORIAL_EN.md:23-42](), [TUTORIAL_ZH.md:23-43]()

### Setting Up the Main File

In your application's main file, you need to register your modules and start the Leaf framework:

1. Create a `main.go` file:

```go
package main

import (
    "github.com/name5566/leaf"
    "myproject/game"
    "myproject/gate"
    "myproject/login"
)

func main() {
    leaf.Run(
        game.Module,
        gate.Module,
        login.Module,
    )
}
```

This starts Leaf with your registered modules. Each module must implement the `Module` interface:

```go
type Module interface {
    OnInit()
    OnDestroy()
    Run(closeSig chan bool)
}
```

Sources: [leaf.go:13-46](), [TUTORIAL_EN.md:23-41](), [TUTORIAL_ZH.md:23-42]()

## Module System

The module system is the foundation of Leaf's architecture. Understanding it is essential for building applications with Leaf.

**Module Lifecycle Diagram**

```mermaid
sequenceDiagram
    participant A as "Main Process"
    participant B as "Game Module"
    participant C as "Gate Module"
    participant D as "Login Module"
    
    A->>B: OnInit()
    A->>C: OnInit()
    A->>D: OnInit()
    
    par Run Modules
        A->>B: Run() in goroutine
        A->>C: Run() in goroutine
        A->>D: Run() in goroutine
    end
    
    Note over A: Wait for signal (e.g., Ctrl+C)
    
    A->>D: OnDestroy() (reverse order)
    A->>C: OnDestroy() (reverse order)
    A->>B: OnDestroy() (reverse order)
```

Sources: [TUTORIAL_EN.md:43-48](), [TUTORIAL_ZH.md:43-46]()

### Creating a Module

Each module should implement the `Module` interface. Typically, you would use the `Skeleton` implementation provided by Leaf:

1. Create a module.go file in your module's internal package:

```go
package internal

import (
    "github.com/name5566/leaf/module"
    "myproject/base" // Contains NewSkeleton()
)

var (
    skeleton = base.NewSkeleton()
    ChanRPC  = skeleton.ChanRPCServer
)

type Module struct {
    *module.Skeleton
}

func (m *Module) OnInit() {
    m.Skeleton = skeleton
}

func (m *Module) OnDestroy() {
    // Clean up code
}
```

2. Create an external.go file to expose the module's interface:

```go
package game // or gate, login, etc.

import (
    "myproject/game/internal" // Import internal package
)

var (
    Module  = new(internal.Module)
    ChanRPC = internal.ChanRPC
)
```

Sources: [TUTORIAL_EN.md:304-347](), [TUTORIAL_ZH.md:299-341]()

## Communication Between Modules

Modules communicate through a Channel RPC (chanrpc) mechanism. Here's how it works:

**Inter-Module Communication**

```mermaid
graph TD
    subgraph "Module A"
        CRA["ChanRPC Client"]
    end
    
    subgraph "Module B"
        CRB["ChanRPC Server"]
        H1["Handler 1"]
        H2["Handler 2"]
        CRB --> H1
        CRB --> H2
    end
    
    CRA -->|"Call/Go/AsynCall"| CRB
```

Sources: [TUTORIAL_EN.md:355-394](), [TUTORIAL_ZH.md:350-389]()

### Registering and Using ChanRPC

1. Register ChanRPC handlers in a module:

```go
// In module's internal package, typically in handler.go
func init() {
    skeleton.RegisterChanRPC("HandlerName", handlerFunction)
}

func handlerFunction(args []interface{}) {
    // Handle the RPC call
    // args contains the parameters passed from the caller
}
```

2. Call a handler from another module:

```go
// Synchronous call, waiting for result
ret, err := moduleB.ChanRPC.Call("HandlerName", param1, param2)

// Asynchronous call with callback
moduleB.ChanRPC.AsynCall("HandlerName", callback, param1, param2)

// Go mode - fire and forget
moduleB.ChanRPC.Go("HandlerName", param1, param2)
```

Sources: [TUTORIAL_EN.md:355-394](), [TUTORIAL_ZH.md:350-389]()

## Handling Messages

To handle client messages, you need to define message structures, register them with a processor, and route them to the appropriate module.

**Message Processing Flow**

```mermaid
flowchart TD
    Client["Client"] -->|"Send Message"| Gate["Gate Module"]
    Gate -->|"Route Message"| Processor["Processor"]
    Processor -->|"Unmarshal"| MsgObject["Message Object"]
    MsgObject -->|"Forward via ChanRPC"| Handler["Handler in Target Module"]
    Handler -->|"Process & Create Response"| Response["Response Message"]
    Response -->|"Marshal"| Gate
    Gate -->|"Send Response"| Client
```

Sources: [TUTORIAL_EN.md:98-194](), [TUTORIAL_ZH.md:93-189]()

### Define Message Structures

In your `msg/msg.go` file:

```go
package msg

import (
    "github.com/name5566/leaf/network/json"
)

// Use JSON message processor (Protobuf is also supported)
var Processor = json.NewProcessor()

func init() {
    // Register message structures
    Processor.Register(&Hello{})
}

// Message structure
type Hello struct {
    Name string
}
```

Sources: [TUTORIAL_EN.md:105-140](), [TUTORIAL_ZH.md:99-134]()

### Route Messages

In your `gate/router.go` file:

```go
package gate

import (
    "myproject/game"
    "myproject/msg"
)

func init() {
    // Route Hello message to game module
    msg.Processor.SetRouter(&msg.Hello{}, game.ChanRPC)
}
```

Sources: [TUTORIAL_EN.md:142-158](), [TUTORIAL_ZH.md:137-152]()

### Handle Messages

In your `game/internal/handler.go` file:

```go
package internal

import (
    "github.com/name5566/leaf/gate"
    "github.com/name5566/leaf/log"
    "reflect"
    "myproject/msg"
)

func init() {
    // Register handler for Hello message
    handler(&msg.Hello{}, handleHello)
}

func handler(m interface{}, h interface{}) {
    skeleton.RegisterChanRPC(reflect.TypeOf(m), h)
}

func handleHello(args []interface{}) {
    // Extract message from args
    m := args[0].(*msg.Hello)
    // Extract sender agent
    a := args[1].(gate.Agent)
    
    log.Debug("Received hello from: %v", m.Name)
    
    // Send response
    a.WriteMsg(&msg.Hello{
        Name: "server",
    })
}
```

Sources: [TUTORIAL_EN.md:160-194](), [TUTORIAL_ZH.md:154-188]()

## Configuration

Leaf applications are typically configured using JSON files located in the `bin/conf` directory.

### Server Configuration

The main server configuration file (`server.json`):

```json
{
    "LogLevel": "debug",
    "LogPath": "",
    "TCPAddr": "127.0.0.1:3563",
    "WSAddr": "127.0.0.1:3653",
    "MaxConnNum": 20000
}
```

- `LogLevel`: Sets the logging level (debug, release, error, fatal)
- `LogPath`: Path for log files (empty for console output)
- `TCPAddr`: TCP listening address and port
- `WSAddr`: WebSocket listening address and port
- `MaxConnNum`: Maximum number of connections

Sources: [TUTORIAL_EN.md:266-280](), [TUTORIAL_ZH.md:265-279]()

## Running Your Application

To run your Leaf application:

1. Compile your application:
```bash
go build -o server
```

2. Run the server:
```bash
./server
```

You should see output similar to:
```
2023/01/01 12:00:00 [release] Leaf starting up
```

To gracefully shut down the server, press Ctrl+C.

Sources: [TUTORIAL_EN.md:79-96](), [TUTORIAL_ZH.md:73-91]()

## Next Steps

Now that you have a basic understanding of Leaf and have set up your first application, you can explore more advanced topics:

- [Architecture Overview](#1.2) - For a deeper understanding of Leaf's architecture
- [Core Module System](#2) - To learn more about modules and their lifecycle
- [Communication System](#3) - For more details on inter-module communication
- [Network Layer](#4) - To understand network communication with clients
- [Gate System](#5) - To learn about connection management

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- leaf.go
- module/module.go

</details>



This document provides a comprehensive overview of the Leaf framework's architecture, explaining the core components, design principles, and how these components interact to create a modular, efficient game server framework. For more detailed information about installing and creating your first application, see [Getting Started](#1.1).

## Purpose and Design Philosophy

Leaf is designed as a modular game server framework with a focus on:

- Clean separation of concerns through independent modules
- Efficient inter-module communication
- Multicore support through managed goroutines
- Strong reliability with error recovery mechanisms
- Flexibility in network protocols (TCP and WebSocket)

Sources: [TUTORIAL_EN.md:4-10](), [TUTORIAL_ZH.md:4-11]()

## High-Level Architecture

Leaf's architecture consists of several core systems that work together to provide a complete framework for game server development:

```mermaid
graph TD
    subgraph "Leaf Framework"
        A["leaf.Run()"] --> B["Module System"]
        A --> C["Channel RPC"]
        A --> D["Network Layer"]
        A --> E["Data Management"]
        A --> F["Utilities"]
        
        subgraph "Module System"
            B --> B1["Module Interface"]
            B --> B2["Module Registration"]
            B --> B3["Module Lifecycle"]
        end
        
        subgraph "Channel RPC"
            C --> C1["ChanRPC Server"]
            C --> C2["ChanRPC Client"]
            C --> C3["RPC Call Types"]
        end
        
        subgraph "Network Layer"
            D --> D1["TCP/WebSocket"]
            D --> D2["Processor Interface"]
            D --> D3["Message Handling"]
        end
        
        subgraph "Data Management"
            E --> E1["RecordFile System"]
        end
        
        subgraph "Utilities"
            F --> F1["Timer"]
            F --> F2["Logging"]
            F --> F3["Console"]
            F --> F4["Go Utilities"]
        end
    end
```

Sources: [leaf.go:13-46](), [TUTORIAL_ZH.md:45-56]()

## Module System

The module system is the foundation of Leaf's architecture. It provides a way to organize game server functionality into independent, reusable components that run in their own goroutines.

### Module Interface and Lifecycle

Each module in Leaf must implement the `Module` interface:

```mermaid
classDiagram
    class "Module Interface" {
        OnInit()
        OnDestroy()
        Run(closeSig chan bool)
    }
    note for "Module Interface" "Core interface that all modules must implement"
    
    class "module struct" {
        mi Module
        closeSig chan bool
        wg sync.WaitGroup
    }
    
    "module struct" --> "Module Interface" : contains
```

When the server starts with `leaf.Run()`, modules go through the following lifecycle:

1. Registration via `module.Register()`
2. Initialization via `OnInit()` for all modules sequentially
3. Execution via `Run()` with each module running in its own goroutine
4. Destruction via `OnDestroy()` when the server is shutting down (in reverse order of registration)

Sources: [module/module.go:10-72](), [leaf.go:13-46](), [TUTORIAL_ZH.md:13-43]()

## Module Communication Architecture

Modules in Leaf communicate with each other through a channel-based RPC system (`chanrpc`). This allows modules to call functions in other modules without direct dependencies.

```mermaid
sequenceDiagram
    participant ModuleA as "Module A"
    participant ChanRPCA as "Module A's ChanRPC"
    participant ChanRPCB as "Module B's ChanRPC"
    participant ModuleB as "Module B"
    
    Note over ModuleA, ModuleB: Registration Phase
    ModuleB->>ChanRPCB: RegisterChanRPC("FuncName", handler)
    
    Note over ModuleA, ModuleB: Runtime Communication
    ModuleA->>ChanRPCA: Client.Call("FuncName", args) [Synchronous]
    ChanRPCA->>ChanRPCB: Send call request
    ChanRPCB->>ModuleB: Execute handler(args)
    ModuleB->>ChanRPCB: Return result
    ChanRPCB->>ChanRPCA: Send result back
    ChanRPCA->>ModuleA: Return result
    
    ModuleA->>ChanRPCA: Client.AsynCall("FuncName", args, callback) [Asynchronous]
    ChanRPCA->>ChanRPCB: Send call request
    ChanRPCB->>ModuleB: Execute handler(args)
    ModuleB->>ChanRPCB: Return result
    ChanRPCB->>ChanRPCA: Send result back
    ChanRPCA->>ModuleA: Execute callback(result)
    
    ModuleA->>ChanRPCA: Client.Go("FuncName", args) [Go mode]
    ChanRPCA->>ChanRPCB: Send call request
    ChanRPCB->>ModuleB: Execute handler(args)
    Note right of ModuleB: No result returned
```

Sources: [TUTORIAL_ZH.md:350-389](), [TUTORIAL_EN.md:355-394]()

## Network and Message Processing

Leaf supports both TCP and WebSocket protocols for communication with clients. The network layer handles connection establishment, message parsing, and routing.

### Network Architecture

```mermaid
graph TD
    subgraph "Client Side"
        Client["Game Client"]
    end
    
    subgraph "Leaf Server"
        TCP["TCP Server"]
        WS["WebSocket Server"]
        
        subgraph "Gate Module"
            Agent["Agent Interface"]
        end
        
        subgraph "Message Processing"
            Processor["Processor Interface"]
            JSONProc["JSON Processor"]
            ProtoProc["Protobuf Processor"]
            
            Processor --> JSONProc
            Processor --> ProtoProc
        end
        
        subgraph "Message Routing"
            Router["Router"]
        end
        
        subgraph "Module Handlers"
            GameHandler["Game Module Handler"]
            LoginHandler["Login Module Handler"]
        end
    end
    
    Client <-->|"TCP Protocol"| TCP
    Client <-->|"WebSocket Protocol"| WS
    
    TCP --> Agent
    WS --> Agent
    
    Agent -->|"Read"| Processor
    Processor -->|"Unmarshal"| Router
    Router -->|"Route to Module"| GameHandler
    Router -->|"Route to Module"| LoginHandler
    
    GameHandler -->|"Response"| Processor
    LoginHandler -->|"Response"| Processor
    Processor -->|"Marshal"| Agent
    Agent -->|"Write"| TCP
    Agent -->|"Write"| WS
```

Sources: [TUTORIAL_ZH.md:136-152](), [TUTORIAL_ZH.md:193-206](), [TUTORIAL_EN.md:142-157]()

### Message Format and Processing

Messages in Leaf are formatted according to the chosen processor (JSON or Protobuf by default). When using TCP, messages are framed with a length prefix:

```
--------------
| len | data |
--------------
```

The workflow for processing messages is:

1. Gate module receives raw data from client connection
2. Processor (JSON/Protobuf) unmarshals the data into a message object
3. Router determines which module should handle the message
4. The appropriate module processes the message via ChanRPC
5. Response is marshaled and sent back to the client

Sources: [TUTORIAL_ZH.md:193-206](), [TUTORIAL_EN.md:199-211]()

## Module Integration

A typical Leaf server consists of multiple modules working together. The most common modules in a Leaf application are:

| Module | Responsibility | Key Components |
|--------|----------------|----------------|
| Gate   | Manages client connections | Agent interface, connection management, message routing |
| Game   | Core game logic | Game state, business logic, player actions |
| Login  | User authentication | Authentication logic, session management |
| DB     | Database operations | Database access, data persistence |

```mermaid
graph TD
    subgraph "Leaf Application"
        leaf["leaf.Run()"]
        
        subgraph "Module Registration"
            leaf --> gate["Gate Module"]
            leaf --> game["Game Module"]
            leaf --> login["Login Module"]
            leaf --> db["DB Module"]
        end
        
        subgraph "ChanRPC Communication"
            gate <-->|"ChanRPC"| game
            gate <-->|"ChanRPC"| login
            game <-->|"ChanRPC"| login
            game <-->|"ChanRPC"| db
            login <-->|"ChanRPC"| db
        end
        
        subgraph "External Communication"
            client["Game Client"]
            client <-->|"TCP/WebSocket"| gate
        end
    end
```

Sources: [TUTORIAL_ZH.md:286-290](), [TUTORIAL_EN.md:292-296]()

## Component Deep Dive

### Skeleton Structure

The Skeleton structure provides common functionality for modules, including:

```mermaid
classDiagram
    class "Skeleton" {
        ChanRPCServer *chanrpc.Server
        g *g.Go
        dispatcher *timer.Dispatcher
        server *chanrpc.Server
        client *chanrpc.Client
        commandServer *console.CommandServer
    }
    
    class "Module Implementation" {
        *module.Skeleton
        OnInit()
        OnDestroy()
    }
    
    "Module Implementation" --> "Skeleton" : contains
```

The Skeleton provides:
- ChanRPC server and client for inter-module communication
- Go utility for safe goroutine management
- Timer for scheduling tasks
- Console for remote management

Sources: [TUTORIAL_ZH.md:344-349](), [TUTORIAL_EN.md:349-354]()

### Managed Goroutines

Leaf provides utilities to safely manage goroutines with its `Go()` mechanism:

```mermaid
sequenceDiagram
    participant M as "Module"
    participant S as "Skeleton"
    participant G as "leaf/go"
    
    M->>S: skeleton.Go(f, cb)
    S->>G: g.Go(f, cb)
    G->>G: Create goroutine for f
    Note over G: Execute f() safely with panic recovery
    G->>G: When f completes, execute cb in original goroutine
    G->>S: Execute callback
    S->>M: Callback execution complete
```

This pattern allows for safe concurrent execution while keeping callback execution in the original goroutine, preventing the need for explicit synchronization.

Sources: [TUTORIAL_ZH.md:392-429](), [TUTORIAL_EN.md:398-435]()

### Timer System

Leaf provides a timer system for scheduling tasks:

```mermaid
graph TD
    subgraph "Timer System"
        AfterFunc["skeleton.AfterFunc()"]
        Cron["skeleton.CronFunc()"]
        Dispatcher["timer.Dispatcher"]
        
        AfterFunc -->|"Schedule one-time task"| Dispatcher
        Cron -->|"Schedule recurring task"| Dispatcher
        Dispatcher -->|"Execute when time comes"| Handler["Task Handler"]
    end
```

The timer system supports:
- One-time scheduled tasks with `AfterFunc()`
- Recurring tasks with cron expressions via `CronFunc()`

Sources: [TUTORIAL_ZH.md:433-450](), [TUTORIAL_EN.md:438-454]()

## Conclusion

Leaf's architecture provides a solid foundation for developing game servers with its modular design, efficient communication patterns, and flexible networking capabilities. The key strengths of the architecture are:

1. Clear separation of concerns through the module system
2. Efficient inter-module communication via ChanRPC
3. Safe concurrency with managed goroutines
4. Flexible network protocol support (TCP and WebSocket)
5. Comprehensive utility systems for common game server tasks

By understanding these core architectural components and their interactions, developers can effectively leverage Leaf to build scalable and maintainable game servers.

Sources: [TUTORIAL_ZH.md:4-11](), [TUTORIAL_EN.md:4-10](), [leaf.go:13-46]()

---

# Page: Core Module System

# Core Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- module/module.go
- module/skeleton.go

</details>



The Core Module System is the foundation of the Leaf framework, providing a standardized way to organize game server functionality into independent, concurrent modules. This system enables clean separation of concerns while maintaining efficient communication channels between modules. The Core Module System defines how modules are structured, registered, initialized, executed, and destroyed within the Leaf framework.

For information about module communication specifics, see [Communication System](#3).

## System Overview

The Core Module System consists of three key components:

1. **Module Interface** - The contract that all modules must implement
2. **Skeleton Implementation** - A reusable structure that provides common module functionality
3. **Module Registration & Management** - The mechanism for registering, initializing, and controlling modules

```mermaid
graph TD
    A["Leaf Application"] --> B["Core Module System"]
    
    subgraph "Module Lifecycle Management"
        B --> C["Register"]
        B --> D["Init"]
        B --> E["Run"]
        B --> F["Destroy"]
    end
    
    subgraph "Module Components"
        B --> G["Module Interface"]
        B --> H["Skeleton Implementation"]
        
        G --> I["OnInit()"]
        G --> J["OnDestroy()"]
        G --> K["Run(closeSig chan bool)"]
        
        H --> L["ChanRPC"]
        H --> M["Go Utilities"]
        H --> N["Timer System"]
    end
    
    subgraph "Application Modules"
        O["Gate Module"] --> G
        P["Game Module"] --> G
        Q["Login Module"] --> G
    end
```

Sources: [module/module.go:10-14](), [TUTORIAL_ZH.md:31-41]()

## Module Interface

The Module interface is the cornerstone of the Core Module System. Every module must implement this interface to be properly managed by the Leaf framework.

```go
type Module interface {
    OnInit()
    OnDestroy()
    Run(closeSig chan bool)
}
```

The interface consists of three methods:

| Method | Description |
|--------|-------------|
| `OnInit()` | Called when initializing the module. Used to set up resources, register handlers, etc. |
| `OnDestroy()` | Called when shutting down the module. Used to clean up resources. |
| `Run(closeSig chan bool)` | The main execution function of the module. Runs in its own goroutine and should monitor the closeSig channel to gracefully exit. |

Sources: [module/module.go:10-14](), [TUTORIAL_ZH.md:33-43]()

## Module Lifecycle

The lifecycle of a module in Leaf follows a well-defined sequence:

```mermaid
sequenceDiagram
    participant Main as "Main Application"
    participant ModSys as "Module System"
    participant Mod1 as "Module 1"
    participant Mod2 as "Module 2"
    
    Main->>ModSys: Register Module 1
    Main->>ModSys: Register Module 2
    Main->>ModSys: Init()
    ModSys->>Mod1: OnInit()
    ModSys->>Mod2: OnInit()
    Note over ModSys,Mod2: All modules initialized in registration order
    
    par Concurrent Execution
        ModSys->>+Mod1: Run(closeSig) in new goroutine
        ModSys->>+Mod2: Run(closeSig) in new goroutine
    end
    
    Note over Mod1,Mod2: Modules running independently
    
    Main->>ModSys: Destroy()
    ModSys->>Mod2: Signal closeSig channel
    ModSys->>Mod1: Signal closeSig channel
    
    Mod2-->>-ModSys: Exit Run method
    Mod1-->>-ModSys: Exit Run method
    
    ModSys->>Mod2: OnDestroy()
    ModSys->>Mod1: OnDestroy()
    Note over ModSys,Mod1: OnDestroy called in reverse registration order
```

Important aspects of the lifecycle:

1. **Registration**: Modules are registered with the framework using `module.Register()`
2. **Initialization**: All modules' `OnInit()` methods are called in the same goroutine in registration order
3. **Execution**: Each module's `Run()` method is executed in a separate goroutine
4. **Destruction**: When shutting down, modules' `OnDestroy()` methods are called in reverse registration order

Sources: [module/module.go:24-72](), [TUTORIAL_ZH.md:43-43]()

## Module Registration and Management

Module registration and management is handled by the functions in the `module` package:

| Function | Description |
|----------|-------------|
| `Register(mi Module)` | Registers a module instance with the framework |
| `Init()` | Initializes all registered modules and starts their execution |
| `Destroy()` | Signals all modules to stop and calls their destruction methods |

The management process ensures that:

1. All modules are properly initialized before any of them start running
2. Each module runs concurrently in its own goroutine
3. The framework waits for all modules to gracefully shut down before exiting
4. Errors during module destruction are caught and logged

Sources: [module/module.go:24-72]()

## Skeleton Implementation

The Skeleton is a helper structure that implements common functionality needed by most modules. It's designed to be embedded in concrete module implementations, providing:

1. ChanRPC support for inter-module communication
2. Managed goroutine creation and execution
3. Timer functionality
4. Console command registration

```mermaid
classDiagram
    class Module {
        <<interface>>
        +OnInit()
        +OnDestroy()
        +Run(closeSig chan bool)
    }
    
    class Skeleton {
        +GoLen int
        +TimerDispatcherLen int
        +AsynCallLen int
        +ChanRPCServer *chanrpc.Server
        +Init()
        +Run(closeSig chan bool)
        +AfterFunc(d time.Duration, cb func())
        +CronFunc(cronExpr, cb func())
        +Go(f func(), cb func())
        +RegisterChanRPC(id, f interface{})
        +RegisterCommand(name, help string, f interface{})
        ... and more
    }
    
    class ConcreteModule {
        +Skeleton *module.Skeleton
        +OnInit()
        +OnDestroy()
    }
    
    Module <|.. ConcreteModule
    ConcreteModule *-- Skeleton : embeds
```

The Skeleton's `Run` method implements a select loop that handles:

1. Channel RPC requests and responses
2. Timer events
3. Goroutine callbacks
4. Console commands
5. Monitoring the close signal

Sources: [module/skeleton.go:11-121](), [TUTORIAL_ZH.md:344-350]()

### Key Components of Skeleton

| Component | Description |
|-----------|-------------|
| `ChanRPCServer` | Handles RPC calls from other modules |
| `g` (Go) | Manages goroutines created within the module |
| `dispatcher` | Manages timers and scheduled functions |
| `client` | Client for making RPC calls to other modules |
| `commandServer` | Processes console commands |

Sources: [module/skeleton.go:11-21]()

### Key Methods of Skeleton

| Method | Description |
|--------|-------------|
| `Init()` | Initializes the skeleton's components |
| `Run(closeSig chan bool)` | Main execution loop, processes various events |
| `Go(f func(), cb func())` | Runs a function in a managed goroutine with a callback |
| `AfterFunc(d time.Duration, cb func())` | Schedules a function to run after a delay |
| `CronFunc(cronExpr, cb func())` | Schedules a function using a cron expression |
| `RegisterChanRPC(id, f interface{})` | Registers a function to be called via RPC |
| `RegisterCommand(name, help string, f interface{})` | Registers a console command |

Sources: [module/skeleton.go:23-121](), [TUTORIAL_ZH.md:397-429]()

## Practical Usage Example

Here's how a typical module is structured and used within the Leaf framework:

1. **Define a module package with internal implementation**:

```
game/
    ├── external.go       # Exports module and ChanRPC
    └── internal/
        ├── module.go     # Module implementation
        ├── handler.go    # Message handlers
        └── other files
```

2. **Implement the Module interface using Skeleton**:

```go
// in game/internal/module.go
package internal

import (
    "github.com/name5566/leaf/module"
    "server/base"
)

var (
    skeleton = base.NewSkeleton()
    ChanRPC  = skeleton.ChanRPCServer
)

type Module struct {
    *module.Skeleton
}

func (m *Module) OnInit() {
    m.Skeleton = skeleton
    // Additional initialization
}

func (m *Module) OnDestroy() {
    // Cleanup resources
}
```

3. **Export the module for registration**:

```go
// in game/external.go
package game

import (
    "server/game/internal"
)

var (
    Module  = new(internal.Module)
    ChanRPC = internal.ChanRPC
)
```

4. **Register and run the module**:

```go
// in main.go or equivalent
import (
    "github.com/name5566/leaf"
    "server/game"
    "server/gate"
    "server/login"
)

func main() {
    leaf.Run(
        game.Module,
        gate.Module,
        login.Module,
    )
}
```

Sources: [TUTORIAL_ZH.md:297-314](), [TUTORIAL_ZH.md:319-342]()

## Best Practices

1. **Modular Design**: Each module should encapsulate a distinct aspect of the game server (e.g., gate, login, game logic)
2. **Resource Management**: Initialize resources in `OnInit()` and clean them up in `OnDestroy()`
3. **Concurrency**: Use the Skeleton's `Go()` method instead of direct goroutines for better manageability
4. **Communication**: Use ChanRPC for inter-module communication rather than shared state
5. **Module Count**: Keep the number of modules reasonable - too many modules can lead to complex communication patterns

Sources: [TUTORIAL_ZH.md:16-21](), [TUTORIAL_ZH.md:389-391]()

## Error Handling

The Module System includes built-in error handling:

1. Panics in a module's `OnDestroy()` method are caught and logged
2. The framework ensures all modules are properly destroyed, even if some encounter errors
3. Stack traces are captured for errors when configured in the framework

Sources: [module/module.go:58-72]()

---

# Page: Module Interface & Lifecycle

# Module Interface & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- module/module.go

</details>



This document explains the Module interface in the Leaf framework, which serves as the foundation for creating modular game servers. It covers the interface definition, lifecycle phases of modules (initialization, running, destruction), and how these modules interact with the Leaf framework. This documentation is essential for understanding how to create and manage modules in a Leaf-based game server.

For information about the Skeleton implementation that provides common functionality for modules, see [Skeleton Implementation](#2.2).

## The Module Interface

The Module interface is defined in `module.go` and represents the contract that all modules must implement:

```go
type Module interface {
    OnInit()
    OnDestroy()
    Run(closeSig chan bool)
}
```

- **OnInit()**: Called when initializing the module, before its goroutine starts
- **OnDestroy()**: Called when the module is being destroyed during server shutdown
- **Run(closeSig chan bool)**: The main execution function for the module, runs in a dedicated goroutine

Sources: [module/module.go:10-14]()

### Module Interface and Implementation

```mermaid
classDiagram
    class Module {
        <<interface>>
        +OnInit()
        +OnDestroy()
        +Run(closeSig chan bool)
    }
    
    class GameModule["Game Module"] {
        +OnInit()
        +OnDestroy()
        +Run(closeSig chan bool)
        -skeleton *module.Skeleton
    }
    
    class GateModule["Gate Module"] {
        +OnInit()
        +OnDestroy()
        +Run(closeSig chan bool)
        -skeleton *module.Skeleton
    }
    
    class LoginModule["Login Module"] {
        +OnInit()
        +OnDestroy()
        +Run(closeSig chan bool)
        -skeleton *module.Skeleton
    }
    
    Module <|-- GameModule
    Module <|-- GateModule
    Module <|-- LoginModule
```

Sources: [module/module.go:10-14](), [TUTORIAL_ZH.md:35-41](), [TUTORIAL_EN.md:37-42]()

## Module Registration

Before modules can participate in the lifecycle, they must be registered with the Leaf framework. This is typically done in the main function of the application:

```go
leaf.Run(
    game.Module,
    gate.Module,
    login.Module,
)
```

Internally, `leaf.Run()` calls `module.Register()` for each module:

```go
func Register(mi Module) {
    m := new(module)
    m.mi = mi
    m.closeSig = make(chan bool, 1)

    mods = append(mods, m)
}
```

Each registered module is added to a global slice and given a channel for shutdown signaling.

Sources: [module/module.go:24-30](), [TUTORIAL_ZH.md:25-31](), [TUTORIAL_EN.md:26-32]()

### Module Registration Process

```mermaid
flowchart TD
    MainFunc["main()"] --> LeafRun["leaf.Run(game.Module, gate.Module, login.Module)"]
    LeafRun --> Register["module.Register()"]
    Register --> ModulesSlice["mods slice"]
    ModulesSlice --> Init["module.Init()"]
```

Sources: [module/module.go:24-30]()

## Module Lifecycle

The lifecycle of a module consists of three main phases: initialization, running, and destruction.

### Module Lifecycle Flow

```mermaid
sequenceDiagram
    participant LeafFramework["leaf.Run()"]
    participant ModuleSystem["module package"]
    participant GameModule["game.Module"]
    participant GateModule["gate.Module"]
    
    LeafFramework->>ModuleSystem: "Register modules"
    ModuleSystem->>GameModule: "OnInit()"
    GameModule-->>ModuleSystem: "Return"
    ModuleSystem->>GateModule: "OnInit()"
    GateModule-->>ModuleSystem: "Return"
    
    ModuleSystem->>GameModule: "go Run(closeSig)"
    Note over GameModule: "Running in separate goroutine"
    ModuleSystem->>GateModule: "go Run(closeSig)"
    Note over GateModule: "Running in separate goroutine"
    
    Note over LeafFramework: "Server running..."
    
    LeafFramework->>ModuleSystem: "Signal shutdown"
    ModuleSystem->>GateModule: "closeSig <- true"
    GateModule-->>ModuleSystem: "Run() returns"
    ModuleSystem->>GateModule: "OnDestroy()"
    GateModule-->>ModuleSystem: "Return"
    
    ModuleSystem->>GameModule: "closeSig <- true"
    GameModule-->>ModuleSystem: "Run() returns"
    ModuleSystem->>GameModule: "OnDestroy()"
    GameModule-->>ModuleSystem: "Return"
```

Sources: [module/module.go:32-72]()

### 1. Initialization Phase

During initialization:

1. The `OnInit()` method of each registered module is called sequentially
2. Modules are initialized in the same order they were registered
3. All initialization happens in the same goroutine

```go
func Init() {
    for i := 0; i < len(mods); i++ {
        mods[i].mi.OnInit()
    }

    for i := 0; i < len(mods); i++ {
        m := mods[i]
        m.wg.Add(1)
        go run(m)
    }
}
```

This is the phase where modules should:
- Set up their internal state
- Register handlers
- Prepare resources
- Initialize data structures

Sources: [module/module.go:32-42](), [TUTORIAL_ZH.md:43](), [TUTORIAL_EN.md:46-48]()

### 2. Running Phase

After initialization is complete:

1. Each module gets its own goroutine
2. The `Run(closeSig chan bool)` method is executed in this goroutine
3. The `closeSig` channel will eventually signal when to stop

```go
func run(m *module) {
    m.mi.Run(m.closeSig)
    m.wg.Done()
}
```

During this phase, modules:
- Execute their main logic
- Process messages
- Handle events
- Respond to RPC calls

In most implementations, the `Run()` method is provided by the Skeleton, which contains a loop that handles ChanRPC calls and other tasks.

Sources: [module/module.go:53-56](), [TUTORIAL_ZH.md:43](), [TUTORIAL_EN.md:47]()

### 3. Destruction Phase

When the server is shutting down:

1. Modules are destroyed in the reverse order of registration
2. A signal is sent through the `closeSig` channel to each module's `Run()` method
3. The framework waits for each module's goroutine to exit
4. Then the `OnDestroy()` method is called

```go
func Destroy() {
    for i := len(mods) - 1; i >= 0; i-- {
        m := mods[i]
        m.closeSig <- true
        m.wg.Wait()
        destroy(m)
    }
}

func destroy(m *module) {
    defer func() {
        if r := recover(); r != nil {
            // Error handling...
        }
    }()

    m.mi.OnDestroy()
}
```

This phase is used for:
- Resource cleanup
- Saving state
- Disconnecting clients
- Final data persistence

The reverse destruction order ensures proper dependency handling (e.g., if module A depends on module B, B will be destroyed after A).

Sources: [module/module.go:44-72](), [TUTORIAL_ZH.md:43](), [TUTORIAL_EN.md:48]()

## Module Implementation Pattern

The typical pattern for implementing a module in Leaf consists of:

1. An internal implementation package
2. An external.go file that exposes the module and its ChanRPC

### Internal Package Structure

```mermaid
flowchart TD
    Module["module.go: Contains struct implementing Module interface"] --> Handlers["handler.go: Contains message and RPC handlers"]
    Module --> ChanRPC["ChanRPC variable: Exposes RPC functionality"]
    Module --> Skeleton["skeleton: Provides common functionality"]
```

Sources: [TUTORIAL_ZH.md:296-314](), [TUTORIAL_EN.md:298-317]()

### Example Implementation

A typical module implementation looks like this:

Internal implementation (e.g., `game/internal/module.go`):

```go
package internal

import (
    "github.com/name5566/leaf/module"
    "server/base"
)

var (
    skeleton = base.NewSkeleton()
    ChanRPC  = skeleton.ChanRPCServer
)

type Module struct {
    *module.Skeleton
}

func (m *Module) OnInit() {
    m.Skeleton = skeleton
    // Initialize resources, register handlers...
}

func (m *Module) OnDestroy() {
    // Clean up resources...
}

// Run method is provided by the Skeleton
```

External interface (e.g., `game/external.go`):

```go
package game

import (
    "server/game/internal"
)

var (
    Module  = new(internal.Module)
    ChanRPC = internal.ChanRPC
)
```

This pattern:
- Encapsulates implementation details in the internal package
- Exposes only what's needed through external.go
- Provides a clean interface for other modules to interact with

Sources: [TUTORIAL_ZH.md:296-314](), [TUTORIAL_EN.md:298-317]()

## Best Practices

When implementing modules in Leaf:

1. **Keep focused**: Each module should have a clear, specific responsibility
2. **Mind dependencies**: Initialize modules in the correct order (dependent modules after dependencies)
3. **Graceful shutdown**: Properly clean up resources in `OnDestroy()`
4. **Error handling**: Use `defer` and `recover()` for robust error handling
5. **Optimize communication**: Minimize cross-module calls for better performance
6. **Resource management**: Allocate resources in `OnInit()` and free them in `OnDestroy()`

Sources: [module/module.go:58-72](), [TUTORIAL_ZH.md:16-22](), [TUTORIAL_EN.md:17-22]()

## Module System Summary

| Lifecycle Phase | Method Called | Execution Context | Order | Purpose |
|-----------------|---------------|-------------------|-------|---------|
| Registration | N/A | Main goroutine | Registration order | Register modules with framework |
| Initialization | OnInit() | Main goroutine | Registration order | Set up resources and state |
| Running | Run(closeSig) | Dedicated goroutine | Concurrent | Execute main module logic |
| Destruction | OnDestroy() | Main goroutine | Reverse registration | Clean up resources |

Sources: [module/module.go:32-72](), [TUTORIAL_ZH.md:43](), [TUTORIAL_EN.md:46-48]()

The module system provides the foundation for building modular, maintainable game servers with Leaf, allowing clean separation of concerns and efficient utilization of multi-core processors.

---

# Page: Skeleton Implementation

# Skeleton Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- module/skeleton.go

</details>



## Introduction

The Skeleton implementation provides the core infrastructure for modules in the Leaf framework. It serves as a foundation that encapsulates common functionality required by all modules, allowing module developers to focus on business logic rather than boilerplate code. The Skeleton handles critical tasks including inter-module communication via channel RPC, goroutine management, timer scheduling, and console command registration.

This document details the implementation, structure, and usage of the Skeleton component within Leaf's module system. For information about the Module interface and lifecycle, see [Module Interface & Lifecycle](#2.1).

Sources: [module/skeleton.go:11-21](), [TUTORIAL_ZH.md:344-349](), [TUTORIAL_EN.md:348-353]()

## Skeleton Structure

The Skeleton is defined as a struct with several components that provide essential functionality to modules:

```mermaid
classDiagram
    class Skeleton {
        +GoLen: int
        +TimerDispatcherLen: int
        +AsynCallLen: int
        +ChanRPCServer: *chanrpc.Server
        +g: *g.Go
        +dispatcher: *timer.Dispatcher
        +client: *chanrpc.Client
        +server: *chanrpc.Server
        +commandServer: *chanrpc.Server
        +Init()
        +Run(closeSig chan bool)
        +AfterFunc(d time.Duration, cb func()) *timer.Timer
        +CronFunc(cronExpr *timer.CronExpr, cb func()) *timer.Cron
        +Go(f func(), cb func())
        +NewLinearContext() *g.LinearContext
        +AsynCall(server *chanrpc.Server, id interface{}, args ...interface{})
        +RegisterChanRPC(id interface{}, f interface{})
        +RegisterCommand(name string, help string, f interface{})
    }
```

### Key Components

| Component | Description |
|-----------|-------------|
| `GoLen` | Buffer size for the goroutine management channel |
| `TimerDispatcherLen` | Buffer size for the timer dispatcher channel |
| `AsynCallLen` | Buffer size for asynchronous RPC calls channel |
| `ChanRPCServer` | Server object for receiving RPC calls from other modules |
| `g` | Goroutine manager for controlled concurrent execution |
| `dispatcher` | Timer dispatcher for scheduling timed tasks |
| `client` | Client for making RPC calls to other modules |
| `server` | Local reference to ChanRPCServer |
| `commandServer` | Server for console commands |

Sources: [module/skeleton.go:11-21]()

## Initialization

The Skeleton's `Init()` method initializes all components with appropriate default values if none are specified:

```mermaid
flowchart TD
    A["Skeleton.Init()"] --> B["Set default values\nfor channel lengths"]
    B --> C["Create g.Go instance"]
    B --> D["Create timer.Dispatcher"]
    B --> E["Create chanrpc.Client"]
    B --> F["Set server reference"]
    F --> G{{"Is ChanRPCServer\nprovided?"}}
    G -- "Yes" --> H["Use provided server"]
    G -- "No" --> I["Create new server"]
    F --> J["Create command server"]
```

The initialization process sets up all necessary components for the Skeleton to function properly. Channel sizes default to 0 if not explicitly set.

Sources: [module/skeleton.go:23-43]()

## Main Run Loop

The `Run()` method implements the core loop that processes messages from various channels:

```mermaid
flowchart TD
    A["Skeleton.Run(closeSig)"] --> B["Enter main loop"]
    B --> C{{"Select channel"}}
    C -- "closeSig" --> D["Close all servers\nand goroutines"]
    C -- "client.ChanAsynRet" --> E["Process async\nRPC return"]
    C -- "server.ChanCall" --> F["Execute RPC call"]
    C -- "commandServer.ChanCall" --> G["Execute command"]
    C -- "g.ChanCb" --> H["Execute goroutine\ncallback"]
    C -- "dispatcher.ChanTimer" --> I["Execute timer\ncallback"]
    D --> J["Return"]
    E --> B
    F --> B
    G --> B
    H --> B
    I --> B
```

This select-based loop continues until it receives a close signal, processing different types of events as they arrive on their respective channels.

Sources: [module/skeleton.go:45-68]()

## Core Functionalities

### Timer Management

The Skeleton provides two primary timer functions:

1. `AfterFunc(duration, callback)`: Executes a callback after a specified duration
2. `CronFunc(cronExpr, callback)`: Executes a callback according to a cron schedule

These methods delegate to the internal timer dispatcher, allowing modules to schedule tasks without managing timer logic themselves.

Sources: [module/skeleton.go:70-84]()

### Goroutine Management

The Skeleton's goroutine management capabilities include:

1. `Go(f, cb)`: Runs a function `f` in a new goroutine and executes callback `cb` upon completion
2. `NewLinearContext()`: Creates a context for linear execution of goroutines

These functions provide safe concurrent execution with error recovery, ensuring that the module remains stable even if goroutines panic.

Sources: [module/skeleton.go:86-100](), [TUTORIAL_ZH.md:398-429](), [TUTORIAL_EN.md:397-435]()

### Channel RPC

The Skeleton facilitates inter-module communication through:

1. `AsynCall(server, id, args...)`: Makes an asynchronous RPC call to another module
2. `RegisterChanRPC(id, f)`: Registers a function to handle incoming RPC calls

This RPC system allows modules to communicate without direct dependencies, maintaining clear separation of concerns.

Sources: [module/skeleton.go:102-117](), [TUTORIAL_ZH.md:352-388](), [TUTORIAL_EN.md:356-394]()

### Console Commands

The `RegisterCommand(name, help, f)` method registers console commands that can be invoked remotely, providing administrative capabilities to modules.

Sources: [module/skeleton.go:119-121]()

## Module Integration

Modules typically embed the Skeleton structure and configure it during initialization:

```mermaid
classDiagram
    class Module {
        +OnInit()
        +OnDestroy()
        +Run(closeSig chan bool)
    }
    class Skeleton {
        +GoLen: int
        +TimerDispatcherLen: int
        +AsynCallLen: int
        +ChanRPCServer: *chanrpc.Server
        +Run(closeSig chan bool)
        +Init()
        +Other methods...
    }
    class GameModule {
        +Skeleton: *module.Skeleton
        +OnInit()
        +OnDestroy()
    }
    Module <|-- GameModule
    Skeleton "1" --* "1" GameModule: embeds
```

In a typical module implementation:

1. The module struct embeds the Skeleton pointer
2. During `OnInit()`, the module initializes and assigns the Skeleton
3. The Skeleton's `Run()` method satisfies the Module interface requirement

Sources: [TUTORIAL_ZH.md:330-342](), [TUTORIAL_EN.md:323-346]()

## Usage Example

A typical pattern for creating a module with a Skeleton looks like:

```
package internal

import (
    "github.com/name5566/leaf/module"
    "base" // Package with NewSkeleton function
)

var (
    skeleton = base.NewSkeleton() // Create a skeleton instance
    ChanRPC = skeleton.ChanRPCServer // Expose ChanRPC for external access
)

type Module struct {
    *module.Skeleton // Embed Skeleton
}

func (m *Module) OnInit() {
    m.Skeleton = skeleton // Assign the skeleton
    
    // Additional initialization
}

func (m *Module) OnDestroy() {
    // Cleanup resources
}
```

The external.go file then exposes the module and its ChanRPC:

```
package mymodule

import (
    "mymodule/internal"
)

var (
    Module = new(internal.Module)
    ChanRPC = internal.ChanRPC
)
```

Sources: [TUTORIAL_ZH.md:298-342](), [TUTORIAL_EN.md:298-346]()

## Skeleton Within Leaf's Architecture

The Skeleton plays a central role in Leaf's module system, providing infrastructure for all key operations:

```mermaid
flowchart TD
    subgraph "Module System"
        M1["Game Module"] --> S1["Skeleton"]
        M2["Gate Module"] --> S2["Skeleton"]
        M3["Login Module"] --> S3["Skeleton"]
        
        subgraph "Skeleton Components"
            S1 --> CRS1["ChanRPC Server"]
            S1 --> TMR1["Timer Dispatcher"]
            S1 --> GO1["Go Manager"]
            S1 --> CRC1["ChanRPC Client"]
            
            S2 --> CRS2["ChanRPC Server"]
            S2 --> TMR2["Timer Dispatcher"]
            S2 --> GO2["Go Manager"]
            S2 --> CRC2["ChanRPC Client"]
            
            S3 --> CRS3["ChanRPC Server"]
            S3 --> TMR3["Timer Dispatcher"]
            S3 --> GO3["Go Manager"]
            S3 --> CRC3["ChanRPC Client"]
        end
    end
    
    CRC1 -->|"AsynCall"| CRS2
    CRC1 -->|"AsynCall"| CRS3
    CRC2 -->|"AsynCall"| CRS1
    CRC2 -->|"AsynCall"| CRS3
    CRC3 -->|"AsynCall"| CRS1
    CRC3 -->|"AsynCall"| CRS2
```

Each module in the Leaf framework contains a Skeleton that serves as its operational backbone, managing communication, concurrency, and scheduling.

Sources: [TUTORIAL_ZH.md:16-20](), [TUTORIAL_EN.md:16-20](), [module/skeleton.go:11-21]()

## Conclusion

The Skeleton implementation is a fundamental part of the Leaf framework that provides essential infrastructure for modules. By encapsulating common functionality like channel RPC, goroutine management, and timer scheduling, it allows module developers to focus on implementing game logic rather than dealing with infrastructure concerns.

The design follows Leaf's philosophy of providing a simple, reliable, and multi-core friendly foundation for game server development. It maintains clear separation between modules while enabling efficient communication when needed.

Sources: [module/skeleton.go](), [TUTORIAL_ZH.md:398-429](), [TUTORIAL_EN.md:397-435]()

---

# Page: Module Registration & Management

# Module Registration & Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- leaf.go
- module/module.go

</details>



## Purpose and Scope

This document describes the module registration and management system in the Leaf framework, which forms the foundation of the framework's modular architecture. The system handles the registration, initialization, execution, and graceful shutdown of modules, ensuring proper lifecycle management and inter-module coordination.

This page focuses on the core mechanisms of module management rather than the inner workings of individual modules. For information about module implementation details, see [Module Interface & Lifecycle](#2.1) and [Skeleton Implementation](#2.2).

## Overview of Module System

The Leaf framework employs a modular design where each component operates as an independent module running in its own goroutine. The module system provides:

1. A standardized interface for all modules
2. A registration mechanism for module discovery
3. Orderly initialization and shutdown of all modules
4. Safe concurrent execution of module logic

```mermaid
flowchart TD
    subgraph "Module System Architecture"
        A["Application Entry Point<br>leaf.Run()"] -->|"Registers"| B["Module Registry"]
        B -->|"Initializes"| C["Module Initialization<br>OnInit()"]
        C -->|"Starts"| D["Module Execution<br>Run()"]
        E["System Shutdown<br>Signal"] -->|"Triggers"| F["Module Destruction<br>OnDestroy()"]
    end
```

Sources: [leaf.go:13-46](), [module/module.go:10-72]()

## Module Interface

Every module in the Leaf framework must implement the `Module` interface, which defines the lifecycle methods:

```mermaid
classDiagram
    class Module {
        <<interface>>
        OnInit()
        OnDestroy()
        Run(closeSig chan bool)
    }
```

| Method | Purpose |
|--------|---------|
| `OnInit()` | Called during system startup to initialize the module |
| `OnDestroy()` | Called during system shutdown to clean up resources |
| `Run(closeSig chan bool)` | Main execution method that runs in its own goroutine |

Sources: [module/module.go:10-14]()

## Module Registration Process

### Registration Flow

The module registration process begins with the application's entry point, where modules are registered in the desired order:

```mermaid
sequenceDiagram
    participant App as "Main Application"
    participant Leaf as "leaf.Run()"
    participant ModRegistry as "Module Registry"
    
    App->>Leaf: leaf.Run(module1, module2, ...)
    Leaf->>ModRegistry: Register modules in sequence
    ModRegistry->>ModRegistry: Create internal module structures
    ModRegistry->>ModRegistry: Store modules in registration order
```

Sources: [leaf.go:13-29](), [module/module.go:24-30]()

### Registration Implementation

Modules are registered through the `Register` function, which creates an internal module structure and appends it to the global module registry:

```mermaid
flowchart TD
    A["Register(mi Module)"] -->|"Creates"| B["new module{<br>mi: Module,<br>closeSig: chan bool<br>}"]
    B -->|"Appends to"| C["Global modules slice"]
```

The internal module structure includes:
- The actual module instance
- A channel for signaling shutdown
- A wait group for synchronization

This information is maintained in a global slice that preserves the registration order.

Sources: [module/module.go:24-30]()

## Module Initialization

### Initialization Process

When the Leaf framework starts, it initializes all registered modules by calling their `OnInit()` methods in the registration order:

```mermaid
sequenceDiagram
    participant Leaf as "leaf.Run()"
    participant ModInit as "module.Init()"
    participant Mod1 as "Module 1"
    participant Mod2 as "Module 2"
    participant Mod3 as "Module 3"
    
    Leaf->>ModInit: Init()
    ModInit->>Mod1: OnInit()
    Note over Mod1: Initialize module 1
    ModInit->>Mod2: OnInit()
    Note over Mod2: Initialize module 2
    ModInit->>Mod3: OnInit()
    Note over Mod3: Initialize module 3
    
    ModInit->>Mod1: Start goroutine: Run(closeSig)
    ModInit->>Mod2: Start goroutine: Run(closeSig)
    ModInit->>Mod3: Start goroutine: Run(closeSig)
```

This sequential initialization ensures that modules are initialized in a deterministic order, allowing modules registered later to depend on modules registered earlier.

Sources: [module/module.go:32-42](), [leaf.go:30]()

### Initialization Implementation

The initialization happens in two phases:
1. First phase calls `OnInit()` on all modules in registration order
2. Second phase starts goroutines to run each module's `Run()` method

```mermaid
flowchart TD
    A["Init()"] -->|"Phase 1"| B["Call mi.OnInit() for all modules"]
    A -->|"Phase 2"| C["For each module m"]
    C -->|"Add to wait group"| D["m.wg.Add(1)"]
    D -->|"Start goroutine"| E["go run(m)"]
    E -->|"Runs"| F["m.mi.Run(m.closeSig)"]
    F -->|"When complete"| G["m.wg.Done()"]
```

This design allows modules to perform their initialization in a synchronized manner before they start their independent execution.

Sources: [module/module.go:32-56]()

## Module Execution

Once initialized, each module runs independently in its own goroutine. The `Run` method receives a `closeSig` channel, which is used to signal when the module should shut down:

```mermaid
flowchart LR
    A["Main Thread"] -->|"Creates"| B["Module Goroutines"]
    
    subgraph "Module 1 Goroutine"
        C1["Run(closeSig)"]
    end
    
    subgraph "Module 2 Goroutine"
        C2["Run(closeSig)"]
    end
    
    subgraph "Module 3 Goroutine"
        C3["Run(closeSig)"]
    end
    
    B --> C1
    B --> C2
    B --> C3
    
    D["System Shutdown Signal"] -->|"Sends to"| E["closeSig channels"]
    E -->|"Signals"| C1
    E -->|"Signals"| C2
    E -->|"Signals"| C3
```

Each module is responsible for:
1. Implementing its main logic in the `Run` method
2. Monitoring the `closeSig` channel for shutdown signals
3. Performing a clean exit when signaled

Sources: [module/module.go:53-56](), [TUTORIAL_ZH.md:43]()

## Module Destruction

### Destruction Process

When the Leaf framework receives a shutdown signal (e.g., SIGINT), it initiates an orderly shutdown of all modules by:

1. Sending shutdown signals to each module's `closeSig` channel
2. Waiting for each module's goroutine to complete
3. Calling `OnDestroy()` on each module in reverse registration order

```mermaid
sequenceDiagram
    participant Leaf as "leaf.Run()"
    participant ModDestroy as "module.Destroy()"
    participant Mod3 as "Module 3"
    participant Mod2 as "Module 2"
    participant Mod1 as "Module 1"
    
    Note over Leaf: Receives shutdown signal
    Leaf->>ModDestroy: Destroy()
    
    ModDestroy->>Mod3: Send signal to closeSig
    ModDestroy->>Mod3: Wait for goroutine completion
    ModDestroy->>Mod3: OnDestroy()
    
    ModDestroy->>Mod2: Send signal to closeSig
    ModDestroy->>Mod2: Wait for goroutine completion
    ModDestroy->>Mod2: OnDestroy()
    
    ModDestroy->>Mod1: Send signal to closeSig
    ModDestroy->>Mod1: Wait for goroutine completion
    ModDestroy->>Mod1: OnDestroy()
```

The reverse order destruction ensures that dependencies are handled properly (modules that depend on other modules are destroyed first).

Sources: [module/module.go:44-51](), [leaf.go:38-45](), [TUTORIAL_ZH.md:43]()

### Error Handling During Destruction

The module system includes error recovery during the destruction phase. If a module's `OnDestroy()` method panics, the framework will catch the panic, log the error, and continue with the destruction of other modules:

```mermaid
flowchart TD
    A["destroy(m *module)"] -->|"Using defer/recover"| B{"Panic in OnDestroy()?"}
    B -->|"Yes"| C["Log error with stack trace"]
    B -->|"No"| D["Continue destruction"]
```

This ensures that a failing module doesn't prevent other modules from cleaning up properly.

Sources: [module/module.go:58-72]()

## Practical Application

### Registering Modules in an Application

In a typical Leaf application, modules are registered in the main function like this:

```mermaid
flowchart LR
    A["main()"] -->|"leaf.Run()"| B["Registers Modules"]
    B --> C["game.Module"]
    B --> D["gate.Module"]
    B --> E["login.Module"]
```

The order of registration is important as it determines:
1. The initialization order (first to last)
2. The destruction order (last to first)

Sources: [TUTORIAL_ZH.md:23-31](), [TUTORIAL_EN.md:24-32]()

### Module Communication Architecture

Modules communicate with each other through a channel-based RPC system (ChanRPC), which allows them to call functions in other modules:

```mermaid
flowchart TD
    subgraph "Module Communication"
        A["Game Module"] -->|"ChanRPC.Call/Go"| B["Gate Module"]
        B -->|"ChanRPC.Call/Go"| A
        A -->|"ChanRPC.Call/Go"| C["Login Module"]
        C -->|"ChanRPC.Call/Go"| A
        B -->|"ChanRPC.Call/Go"| C
        C -->|"ChanRPC.Call/Go"| B
    end
```

This communication system allows modules to interact while maintaining their independence and separation of concerns.

Sources: [TUTORIAL_ZH.md:15-20](), [TUTORIAL_EN.md:14-22]()

## Best Practices

### Module Organization

The recommended structure for modules in a Leaf application is:

| Component | Purpose |
|-----------|---------|
| Module directory (e.g., `game/`) | Contains all module-related code |
| Internal package (`internal/`) | Contains implementation details |
| `external.go` file | Exposes module interfaces to other modules |

### Module Registration Order

Consider these principles when determining module registration order:

1. Register foundational modules first (modules that provide services to other modules)
2. Register modules with fewer dependencies before modules with more dependencies
3. Register the gate module after business logic modules to ensure they're ready to handle connections

Sources: [TUTORIAL_ZH.md:292-314](), [TUTORIAL_EN.md:291-317]()

## Conclusion

The module registration and management system in Leaf provides a structured approach to organizing game server functionality. By handling the registration, initialization, execution, and destruction of modules in a consistent way, it ensures proper dependency management and clean resource handling throughout the application lifecycle.

The system's design emphasizes separation of concerns, with each module running in its own goroutine and communicating through well-defined channels. This promotes code maintainability and scalability while making efficient use of system resources.

---

# Page: Communication System

# Communication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- chanrpc/chanrpc.go

</details>



The Communication System in Leaf provides a lightweight, channel-based Remote Procedure Call (RPC) mechanism that enables inter-module communication in a safe and efficient manner. This system allows modules running in separate goroutines to communicate without dealing with complex synchronization issues or race conditions.

For information about message processing and network handling, see [Network Layer](#4). For information about module lifecycle management, see [Core Module System](#2).

## Overview

Leaf's communication system is based on the Channel RPC (`chanrpc`) package, which implements an RPC mechanism using Go's channels. This design enables:

- Modules to register functions that can be called by other modules
- Synchronous calls that wait for function execution and return results
- Asynchronous calls with callbacks for handling responses
- "Go" calls that execute without waiting for results

The system is designed to be goroutine-safe, making it ideal for the module-based architecture of Leaf.

Sources: [chanrpc/chanrpc.go:1-42](), [TUTORIAL_ZH.md:19-20]()

## Key Components

### Component Structure

```mermaid
classDiagram
    class Server {
        +functions map[interface{}]interface{}
        +ChanCall chan *CallInfo
        +Register(id interface{}, f interface{})
        +Go(id interface{}, args ...interface{})
        +Call0(id interface{}, args ...interface{}) error
        +Call1(id interface{}, args ...interface{}) (interface{}, error)
        +CallN(id interface{}, args ...interface{}) ([]interface{}, error)
    }
    
    class Client {
        +s *Server
        +chanSyncRet chan *RetInfo
        +ChanAsynRet chan *RetInfo
        +pendingAsynCall int
        +Call0(id interface{}, args ...interface{}) error
        +Call1(id interface{}, args ...interface{}) (interface{}, error)
        +CallN(id interface{}, args ...interface{}) ([]interface{}, error)
        +AsynCall(id interface{}, args ...interface{})
    }
    
    class CallInfo {
        +f interface{}
        +args []interface{}
        +chanRet chan *RetInfo
        +cb interface{}
    }
    
    class RetInfo {
        +ret interface{}
        +err error
        +cb interface{}
    }
    
    Server -- CallInfo : processes
    Client -- RetInfo : receives
    Client --> Server : attaches to
```

Sources: [chanrpc/chanrpc.go:13-42]()

### Server Component

The Server component is responsible for:
- Registering functions that can be called remotely
- Processing incoming calls through its `ChanCall` channel
- Executing functions and returning results

As noted in the code comments, one server should run per goroutine as it is not goroutine-safe.

Sources: [chanrpc/chanrpc.go:13-22](), [chanrpc/chanrpc.go:11-12]()

### Client Component

The Client component is responsible for:
- Making calls to functions registered on a server
- Handling return values from synchronous calls
- Managing callbacks for asynchronous calls

Like the Server, one client should run per goroutine as it is not goroutine-safe.

Sources: [chanrpc/chanrpc.go:44-49](), [chanrpc/chanrpc.go:12]()

### Communication Flow Between Modules

```mermaid
graph TD
    subgraph "Module A"
        A["Module A"] --> A_Skel["Skeleton"]
        A_Skel --> A_ChanRPCServer["ChanRPC Server"]
        A_Skel --> A_ChanRPCClient["ChanRPC Client"]
    end
    
    subgraph "Module B"
        B["Module B"] --> B_Skel["Skeleton"]
        B_Skel --> B_ChanRPCServer["ChanRPC Server"]
        B_Skel --> B_ChanRPCClient["ChanRPC Client"]
    end
    
    A_ChanRPCClient -->|"Call0/Call1/CallN/AsynCall/Go"| B_ChanRPCServer
    B_ChanRPCClient -->|"Call0/Call1/CallN/AsynCall/Go"| A_ChanRPCServer
```

Sources: [TUTORIAL_ZH.md:346-350](), [TUTORIAL_ZH.md:362-373]()

## Call Types

The Channel RPC system supports three types of calls:

| Call Type | Method | Description | Behavior |
|-----------|--------|-------------|----------|
| Synchronous | `Call0`, `Call1`, `CallN` | Blocks until function completes | Waits for return values and errors |
| Asynchronous | `AsynCall` | Non-blocking with callback | Provides callback for handling results |
| Go | `Go` | Fire-and-forget | Doesn't wait for execution or handle returns |

Sources: [chanrpc/chanrpc.go:155-167](), [chanrpc/chanrpc.go:246-301](), [chanrpc/chanrpc.go:322-349](), [chanrpc/chanrpc.go:138-152]()

### Synchronous Call Flow

```mermaid
sequenceDiagram
    participant Caller as "Caller Module"
    participant Client as "ChanRPC Client"
    participant Server as "ChanRPC Server"
    participant Function as "Target Function"
    
    Caller->>Client: Call1("functionName", args)
    Client->>Client: Create CallInfo
    Client->>Server: Send CallInfo to ChanCall
    Client->>Client: Wait on chanSyncRet
    Server->>Server: Receive from ChanCall
    Server->>Function: Execute function with args
    Function-->>Server: Return result
    Server->>Server: Create RetInfo
    Server->>Client: Send RetInfo to chanSyncRet
    Client-->>Caller: Return result and error
```

Sources: [chanrpc/chanrpc.go:246-301](), [chanrpc/chanrpc.go:99-128]()

## Server API

### Creating a Server

```go
// Create a server with a channel buffer of size 10
server := chanrpc.NewServer(10)
```

Sources: [chanrpc/chanrpc.go:51-56]()

### Registering Functions

Functions must be registered before they can be called. The system supports three types of function signatures:

```go
// No return value
server.Register("noReturn", func(args []interface{}) {
    // Implementation
})

// Single return value
server.Register("singleReturn", func(args []interface{}) interface{} {
    // Implementation
    return result
})

// Multiple return values
server.Register("multipleReturns", func(args []interface{}) []interface{} {
    // Implementation
    return []interface{}{result1, result2}
})
```

Sources: [chanrpc/chanrpc.go:67-81](), [chanrpc/chanrpc.go:16-20]()

### Processing Calls

The server processes calls through its `ChanCall` channel:

```go
// In the module's Run method
for {
    select {
    case ci := <-server.ChanCall:
        server.Exec(ci)
    case <-closeSig:
        return
    }
}
```

Sources: [chanrpc/chanrpc.go:130-135](), [chanrpc/chanrpc.go:99-128]()

## Client API

### Creating and Attaching a Client

```go
// Create a client with a buffer of size 10 for async call returns
client := chanrpc.NewClient(10)

// Attach to a server
client.Attach(server)
```

Sources: [chanrpc/chanrpc.go:186-195]()

### Making Synchronous Calls

```go
// Call with no return
err := client.Call0("functionID", arg1, arg2)

// Call with single return value
ret, err := client.Call1("functionID", arg1, arg2)

// Call with multiple return values
rets, err := client.CallN("functionID", arg1, arg2)
// Access returns: rets[0], rets[1], etc.
```

Sources: [chanrpc/chanrpc.go:246-301]()

### Making Asynchronous Calls

```go
// Async call with callback for error only
client.AsynCall("functionID", arg1, arg2, func(err error) {
    // Handle error
})

// Async call with callback for single return value
client.AsynCall("functionID", arg1, arg2, func(ret interface{}, err error) {
    // Handle return value and error
})

// Async call with callback for multiple return values
client.AsynCall("functionID", arg1, arg2, func(rets []interface{}, err error) {
    // Handle multiple return values and error
})
```

Sources: [chanrpc/chanrpc.go:322-349](), [chanrpc/chanrpc.go:303-320](), [chanrpc/chanrpc.go:352-377]()

### Making Go Calls

```go
// Go call (fire and forget)
server.Go("functionID", arg1, arg2)
```

Sources: [chanrpc/chanrpc.go:138-152]()

## Common Use Cases

### Module-to-Module Communication

In Leaf, modules typically expose their ChanRPC server to other modules:

```go
// In game/external.go
var (
    Module  = new(internal.Module)
    ChanRPC = internal.ChanRPC
)

// In game/internal/module.go
var (
    skeleton = base.NewSkeleton()
    ChanRPC  = skeleton.ChanRPCServer
)
```

This allows other modules to make calls to the module's registered functions:

```go
// Call from gate module to game module
game.ChanRPC.Go("NewAgent", agent)
```

Sources: [TUTORIAL_ZH.md:299-314](), [TUTORIAL_ZH.md:362-363]()

### Message Routing

The gate module uses ChanRPC to route messages to the appropriate module:

```go
// Register a message router in gate module
msg.Processor.SetRouter(&msg.Hello{}, game.ChanRPC)
```

Sources: [TUTORIAL_ZH.md:147-151]()

### Handler Registration

Modules register handlers for specific message types:

```go
// Register a handler for Hello message
skeleton.RegisterChanRPC(reflect.TypeOf(&msg.Hello{}), handleHello)

// Implement the handler
func handleHello(args []interface{}) {
    m := args[0].(*msg.Hello)
    a := args[1].(gate.Agent)
    
    // Process message...
}
```

Sources: [TUTORIAL_ZH.md:167-188]()

## Real-World Workflows

### Connection Handling

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant Gate as "Gate Module"
    participant Game as "Game Module"
    
    Client->>Gate: Connect to server
    Gate->>Game: Go("NewAgent", agent)
    Game->>Game: Register new player
    
    Client->>Gate: Disconnect
    Gate->>Game: Go("CloseAgent", agent)
    Game->>Game: Clean up player data
```

Sources: [TUTORIAL_ZH.md:362-373]()

### Message Processing

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant Gate as "Gate Module"
    participant Game as "Game Module"
    
    Client->>Gate: Send Hello message
    Gate->>Gate: Determine message type
    Gate->>Game: Route Hello message
    Game->>Game: Process Hello message
    Game-->>Client: Send response
```

Sources: [TUTORIAL_ZH.md:137-188]()

## Best Practices

1. **Use the appropriate call type**:
   - Use `Go` for fire-and-forget operations
   - Use synchronous calls when you need the result immediately
   - Use asynchronous calls for non-blocking operations where you still need the result

2. **Register handlers in init()**:
   ```go
   func init() {
       skeleton.RegisterChanRPC("HandlerName", handlerFunc)
   }
   ```

3. **Type-assert arguments carefully**:
   ```go
   func handlerFunc(args []interface{}) {
       // Safely type-assert arguments
       arg1, ok := args[0].(SpecificType)
       if !ok {
           // Handle type assertion error
       }
   }
   ```

4. **Avoid too many cross-module calls**:
   From the tutorial: "no matter how delicate the encapsulation is, calling functions across goroutines cannot be that straight. Try not to create too many modules and interactions."

Sources: [TUTORIAL_ZH.md:388-389](), [TUTORIAL_EN.md:394-395]()

## Error Handling

The chanrpc system includes built-in error handling for panics that occur during function execution:

```go
// In Server.exec:
defer func() {
    if r := recover(); r != nil {
        // Create stack trace and error info
        err = fmt.Errorf("%v: %s", r, buf[:l])
        s.ret(ci, &RetInfo{err: fmt.Errorf("%v", r)})
    }
}()
```

When making calls, always check for errors:

```go
ret, err := client.Call1("functionName", args...)
if err != nil {
    // Handle error
}
```

Sources: [chanrpc/chanrpc.go:100-110](), [chanrpc/chanrpc.go:352-362]()

## Conclusion

The Communication System in Leaf provides a robust mechanism for inter-module communication using channel-based RPC. By understanding the different call types and usage patterns, developers can create well-structured game servers with modules that communicate efficiently and safely.

This system is essential for Leaf's architecture, where each module runs in its own goroutine and needs to communicate with other modules without complex synchronization mechanisms.

---

# Page: Channel RPC Overview

# Channel RPC Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- chanrpc/chanrpc.go
- chanrpc/example_test.go

</details>



Channel RPC (chanrpc) is a lightweight RPC (Remote Procedure Call) mechanism in the Leaf framework that enables communication between modules. Each module in Leaf runs in its own goroutine, and chanrpc provides a way for these modules to call functions in other modules without directly dealing with concurrency issues.

## Purpose and Scope

This page explains the design, components, and usage of the Channel RPC system in the Leaf framework. It covers:

- The architecture and key components of chanrpc
- The three call types: synchronous, asynchronous, and Go mode
- How to register and call functions
- Error handling and best practices
- Performance considerations and limitations

For information about the broader module system, see [Core Module System](#2).

## Architecture

Channel RPC is built on Go's channels and provides a structured way to handle cross-goroutine function calls. It consists of two main components:

1. **Server**: Registers functions and handles incoming calls
2. **Client**: Connects to a Server and provides methods to call those functions

Each module typically has its own ChanRPC Server that other modules can connect to through a Client.

```mermaid
graph TD
    subgraph "Module A"
        A_Skeleton["Skeleton"]
        A_ChanRPC["ChanRPC Server"]
        A_Skeleton --> A_ChanRPC
    end
    
    subgraph "Module B"
        B_Skeleton["Skeleton"]
        B_ChanRPC["ChanRPC Server"]
        B_Skeleton --> B_ChanRPC
    end
    
    subgraph "Module C"
        C_Skeleton["Skeleton"]
        C_ChanRPC["ChanRPC Server"]
        C_Skeleton --> C_ChanRPC
    end
    
    A_Skeleton -->|"Client"| B_ChanRPC
    A_Skeleton -->|"Client"| C_ChanRPC
    B_Skeleton -->|"Client"| A_ChanRPC
    B_Skeleton -->|"Client"| C_ChanRPC
    C_Skeleton -->|"Client"| A_ChanRPC
    C_Skeleton -->|"Client"| B_ChanRPC
```

Sources: [chanrpc/chanrpc.go:13-49](), [TUTORIAL_ZH.md:15-43](), [TUTORIAL_EN.md:14-42]()

## Server Component

The Server component is responsible for:
- Registering functions with specific IDs
- Receiving call requests through a channel
- Executing the registered functions
- Returning results to clients

```go
type Server struct {
    functions map[interface{}]interface{}
    ChanCall  chan *CallInfo
}
```

Functions registered with the Server can have one of three signatures:
- `func([]interface{})` - No return value
- `func([]interface{}) interface{}` - Single return value
- `func([]interface{}) []interface{}` - Multiple return values

The Server is instantiated using the `NewServer` function, which creates a new Server with a channel of specified capacity:

```go
func NewServer(l int) *Server {
    s := new(Server)
    s.functions = make(map[interface{}]interface{})
    s.ChanCall = make(chan *CallInfo, l)
    return s
}
```

Sources: [chanrpc/chanrpc.go:13-22](), [chanrpc/chanrpc.go:51-56](), [chanrpc/chanrpc.go:67-81]()

## Client Component

The Client component connects to a Server and provides methods to call functions registered on that Server. It handles:
- Connecting to a Server
- Sending call requests
- Receiving and processing results
- Managing callbacks for asynchronous calls

```go
type Client struct {
    s               *Server
    chanSyncRet     chan *RetInfo
    ChanAsynRet     chan *RetInfo
    pendingAsynCall int
}
```

The Client is created either directly using `NewClient` or through the Server's `Open` method. When a Client is created, it establishes channels for receiving synchronous and asynchronous call results.

Sources: [chanrpc/chanrpc.go:44-49](), [chanrpc/chanrpc.go:186-191](), [chanrpc/chanrpc.go:180-184]()

## Call Types

The chanrpc system supports three types of calls, each with different behavior and use cases:

### Synchronous Calls

Synchronous calls block until the function executes and returns a result:
- `Call0`: For functions with no return value
- `Call1`: For functions with a single return value
- `CallN`: For functions with multiple return values

### Asynchronous Calls

Asynchronous calls don't block; instead, they provide a callback that's executed when the function completes:
- `AsynCall`: Takes a function and a callback

The callback must have one of these signatures:
- `func(error)`: For functions with no return value
- `func(interface{}, error)`: For functions with a single return value
- `func([]interface{}, error)`: For functions with multiple return values

### Go Mode

Go mode is a fire-and-forget approach where the call is made but no result is expected:
- `Go`: Makes a call without waiting for or expecting a result

```mermaid
sequenceDiagram
    participant ModuleA as "Module A"
    participant ClientA as "Client (A)"
    participant ServerB as "Server (B)"
    participant ModuleB as "Module B"
    
    %% Synchronous call
    ModuleA->>ClientA: Call1("functionName", args...)
    ClientA->>ServerB: Send CallInfo
    Note over ClientA: Blocks waiting for result
    ServerB->>ModuleB: Execute registered function
    ModuleB-->>ServerB: Return result
    ServerB-->>ClientA: Send RetInfo
    ClientA-->>ModuleA: Return result
    
    %% Asynchronous call
    ModuleA->>ClientA: AsynCall("functionName", args..., callback)
    ClientA->>ServerB: Send CallInfo
    Note over ClientA: Continues execution
    ServerB->>ModuleB: Execute registered function
    ModuleB-->>ServerB: Return result
    ServerB-->>ClientA: Send RetInfo to ChanAsynRet
    Note over ModuleA: Later...
    ModuleA->>ClientA: Process ChanAsynRet
    ClientA->>ModuleA: Execute callback
    
    %% Go mode
    ModuleA->>ClientA: Go("functionName", args...)
    ClientA->>ServerB: Send CallInfo
    Note over ClientA: Returns immediately
    ServerB->>ModuleB: Execute registered function
    Note over ModuleB: No result handling
```

Sources: [chanrpc/chanrpc.go:246-301](), [chanrpc/chanrpc.go:322-350](), [chanrpc/chanrpc.go:138-152]()

## Internal Message Structure

The internal structure of the chanrpc system involves several key types that work together to enable RPC functionality:

### CallInfo

`CallInfo` represents a function call request:

```go
type CallInfo struct {
    f       interface{}
    args    []interface{}
    chanRet chan *RetInfo
    cb      interface{}
}
```

- `f`: The function to call
- `args`: Arguments to pass to the function
- `chanRet`: Channel to send the result through
- `cb`: Callback for asynchronous calls

### RetInfo

`RetInfo` represents the result of a function call:

```go
type RetInfo struct {
    ret interface{}
    err error
    cb  interface{}
}
```

- `ret`: Return value(s) from the function
- `err`: Error that occurred during execution
- `cb`: Callback to execute with the result

```mermaid
graph TD
    subgraph "Server"
        F["functions map[interface{}]interface{}"]
        CC["ChanCall chan *CallInfo"]
    end
    
    subgraph "Client"
        S["s *Server"]
        CSR["chanSyncRet chan *RetInfo"]
        CAR["ChanAsynRet chan *RetInfo"]
        PAC["pendingAsynCall int"]
    end
    
    subgraph "CallInfo"
        F1["f interface{}"]
        A["args []interface{}"]
        CR["chanRet chan *RetInfo"]
        CB["cb interface{}"]
    end
    
    subgraph "RetInfo"
        R["ret interface{}"]
        E["err error"]
        CB1["cb interface{}"]
    end
    
    Client -->|"reference"| S
    S -->|"points to"| Server
    Client -->|"creates"| CallInfo
    CallInfo -->|"sent to"| CC
    Server -->|"processes"| CallInfo
    Server -->|"creates"| RetInfo
    RetInfo -->|"sent to"| CR
    CR -->|"points to"| CSR
    CR -->|"points to"| CAR
```

Sources: [chanrpc/chanrpc.go:24-29](), [chanrpc/chanrpc.go:31-42]()

## Function Registration and Execution

Functions are registered with the Server using the `Register` method:

```go
func (s *Server) Register(id interface{}, f interface{}) {
    // Check function type and register it
}
```

When a function is called, the Server executes it using the `Exec` method, which:
1. Handles panic recovery
2. Checks the function type
3. Executes the function with the provided arguments
4. Returns the result through the appropriate channel

Here's a simple table showing the relationship between function types and call methods:

| Function Type | Return Type | Call Method |
|---------------|-------------|------------|
| `func([]interface{})` | None | Call0 |
| `func([]interface{}) interface{}` | Single value | Call1 |
| `func([]interface{}) []interface{}` | Multiple values | CallN |

Sources: [chanrpc/chanrpc.go:67-81](), [chanrpc/chanrpc.go:99-135]()

## Usage in Leaf Framework

The chanrpc system is a core component of the Leaf framework and is used extensively for module communication:

### In the Module System

Each module in Leaf typically contains a Skeleton, which includes a ChanRPC Server:

```go
type Module struct {
    *module.Skeleton
}

var (
    skeleton = base.NewSkeleton()
    ChanRPC  = skeleton.ChanRPCServer
)

func (m *Module) OnInit() {
    m.Skeleton = skeleton
}
```

### Common Communication Patterns

Modules use ChanRPC to communicate with each other for various purposes:

1. **Module initialization and cleanup**:
   ```go
   // Register initialization handler
   skeleton.RegisterChanRPC("Init", handleInit)
   
   // Call initialization function in another module
   otherModule.ChanRPC.Call0("Init")
   ```

2. **Event notification**:
   ```go
   // Notify another module about an event
   otherModule.ChanRPC.Go("OnEvent", eventData)
   ```

3. **Data requests**:
   ```go
   // Request data from another module
   data, err := otherModule.ChanRPC.Call1("GetData", dataID)
   ```

Sources: [TUTORIAL_ZH.md:346-389](), [TUTORIAL_EN.md:355-394]()

## Error Handling

The chanrpc system includes robust error handling mechanisms:

1. **Panic Recovery**: Panics in function execution are caught and returned as errors
2. **Server Errors**: Errors such as server not attached or function not found
3. **Channel Errors**: Errors when a channel is full or closed
4. **Type Errors**: Errors when return types don't match expectations

Errors are returned directly for synchronous calls and through callbacks for asynchronous calls:

```go
// Synchronous call with error handling
result, err := moduleA.ChanRPC.Call1("FunctionName", arg)
if err != nil {
    log.Error("Error: %v", err)
    return
}

// Asynchronous call with error handling in callback
moduleA.ChanRPC.AsynCall("FunctionName", arg, func(ret interface{}, err error) {
    if err != nil {
        log.Error("Error: %v", err)
        return
    }
    // Process result
})
```

Sources: [chanrpc/chanrpc.go:100-112](), [chanrpc/chanrpc.go:217-226](), [chanrpc/chanrpc.go:207-211]()

## Performance Considerations

When using the chanrpc system, consider the following performance implications:

1. **Channel Operations**: Each call involves channel operations, which can be more expensive than direct function calls.
2. **Goroutine Switching**: Synchronous calls may involve goroutine switching, which can impact performance.
3. **Buffer Sizes**: Undersized buffers can lead to blocking, while oversized buffers can waste memory.

The performance characteristics of the different call types are summarized in this table:

| Call Type | Blocking | Return Value | Use Case |
|-----------|----------|--------------|----------|
| Go | No | None | High throughput, non-critical operations |
| AsynCall | No | Via callback | Operations that continue in background |
| Call0/1/N | Yes | Immediate | Operations that must complete before continuing |

For high-performance scenarios, consider:
- Using larger buffer sizes for high-throughput calls
- Using Go mode for non-critical operations
- Batching related operations when possible

Sources: [TUTORIAL_ZH.md:389](), [TUTORIAL_EN.md:394]()

## Best Practices

When using the chanrpc system, consider the following best practices:

1. **Choose the Right Call Type**:
   - Use synchronous calls when you need the result before continuing
   - Use asynchronous calls when you want to continue execution and handle the result later
   - Use Go mode when you don't need a result

2. **Buffer Sizes**: Choose appropriate buffer sizes for channels to avoid blocking:
   ```go
   // Create a Server with a buffer size of 100
   server := chanrpc.NewServer(100)
   
   // Create a Client with a buffer size of 20 for asynchronous results
   client := chanrpc.NewClient(20)
   ```

3. **Error Handling**: Always handle errors from synchronous calls and provide proper error handling in callbacks.

4. **Callback Management**: Always process asynchronous results:
   ```go
   // Process all pending asynchronous results
   for !client.Idle() {
       client.Cb(<-client.ChanAsynRet)
   }
   ```

5. **Clean Shutdown**: Use `Close` on both Server and Client to ensure proper cleanup:
   ```go
   // Close the Server, which will notify any waiting Clients
   server.Close()
   
   // Close the Client, which will process any pending asynchronous calls
   client.Close()
   ```

Sources: [chanrpc/chanrpc.go:169-177](), [chanrpc/chanrpc.go:383-388]()

## Example Usage

Here's a complete example of how to use the chanrpc system:

```go
// Server side
s := chanrpc.NewServer(10)

go func() {
    // Register functions
    s.Register("add", func(args []interface{}) interface{} {
        n1 := args[0].(int)
        n2 := args[1].(int)
        return n1 + n2
    })

    // Process calls
    for {
        s.Exec(<-s.ChanCall)
    }
}()

// Client side
c := s.Open(10)

// Synchronous call
result, err := c.Call1("add", 1, 2)
if err != nil {
    log.Error("Error calling add: %v", err)
} else {
    log.Debug("Result: %v", result) // 3
}

// Asynchronous call
c.AsynCall("add", 3, 4, func(ret interface{}, err error) {
    if err != nil {
        log.Error("Error calling add: %v", err)
    } else {
        log.Debug("Result: %v", ret) // 7
    }
})

// Process asynchronous results
c.Cb(<-c.ChanAsynRet)
```

Sources: [chanrpc/example_test.go:9-127]()

## Limitations and Considerations

When using chanrpc in production, be aware of these limitations:

1. **Not Network-Based**: Unlike traditional RPC systems, chanrpc is designed for local inter-goroutine communication, not network communication.

2. **No Built-in Timeout**: Synchronous calls don't have built-in timeouts, so they can potentially block indefinitely.

3. **Type Safety**: The use of `interface{}` and type assertions can lead to runtime panics if not handled carefully.

4. **Channel Capacity**: If a Server's ChanCall channel becomes full, new Go mode calls may be dropped, and new synchronous or asynchronous calls may return an error.

For large-scale or high-performance applications, consider these mitigations:
- Implement timeouts at the application level for critical calls
- Use structured data types to minimize type assertion errors
- Monitor channel capacities and adjust as needed
- Ensure robust processing of asynchronous results

Sources: [chanrpc/chanrpc.go:343-347](), [chanrpc/chanrpc.go:206-212]()

## Summary

The Channel RPC system is a fundamental part of the Leaf framework that enables modules to communicate with each other in a structured and safe manner. It provides:

1. A Server component for registering functions and handling calls
2. A Client component for making calls to functions on the Server
3. Three call types (synchronous, asynchronous, and Go mode) for different use cases
4. Robust error handling and recovery mechanisms

By understanding the different components, call types, and best practices, developers can effectively leverage chanrpc for building modular game servers.

---

# Page: Server & Client Implementation

# Server & Client Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- chanrpc/chanrpc.go
- chanrpc/example_test.go

</details>



This document details the implementation of the RPC server and client components within the Leaf framework's Channel RPC system. It explains how the server and client structures are designed, how they interact, and how they facilitate communication between different modules in the Leaf framework. For information about the high-level overview of the Channel RPC system, see [Channel RPC Overview](#3.1). For details about the different types of RPC calls and usage patterns, see [Call Types & Patterns](#3.3).

## Core Components

The Channel RPC system consists of two primary components: the Server and the Client, along with supporting structures for managing call and return information.

```mermaid
classDiagram
    class Server {
        +functions: map[interface{}]interface{}
        +ChanCall: chan *CallInfo
        +NewServer(l)
        +Register(id, f)
        +exec(ci)
        +Go(id, args)
        +Call0(id, args)
        +Call1(id, args)
        +CallN(id, args)
        +Open(l)
    }
    
    class Client {
        +s: *Server
        +chanSyncRet: chan *RetInfo
        +ChanAsynRet: chan *RetInfo
        +pendingAsynCall: int
        +NewClient(l)
        +Attach(s)
        +Call0(id, args)
        +Call1(id, args)
        +CallN(id, args)
        +AsynCall(id, _args)
        +Cb(ri)
    }
    
    class CallInfo {
        +f: interface{}
        +args: []interface{}
        +chanRet: chan *RetInfo
        +cb: interface{}
    }
    
    class RetInfo {
        +ret: interface{}
        +err: error
        +cb: interface{}
    }
    
    Server -- Client : "creates/attaches"
    Client -- CallInfo : "sends"
    Server -- CallInfo : "processes"
    Server -- RetInfo : "generates"
    Client -- RetInfo : "receives"
```

Sources: [chanrpc/chanrpc.go:13-49]()

## Server Implementation

The Server is responsible for registering functions and executing calls made by clients. Each server should run in its own goroutine, as it is not goroutine-safe.

### Server Structure

```go
type Server struct {
    functions map[interface{}]interface{}
    ChanCall  chan *CallInfo
}
```

- `functions`: A map that associates function IDs with their implementations
- `ChanCall`: A channel for receiving call requests from clients

Sources: [chanrpc/chanrpc.go:13-22]()

### Creating a Server

A new server is created using the `NewServer` function:

```go
func NewServer(l int) *Server
```

The parameter `l` specifies the buffer size of the `ChanCall` channel.

Sources: [chanrpc/chanrpc.go:51-56]()

### Registering Functions

Functions are registered with the server using the `Register` method:

```go
func (s *Server) Register(id interface{}, f interface{})
```

The registered function must have one of the following signatures:
- `func([]interface{})`
- `func([]interface{}) interface{}`
- `func([]interface{}) []interface{}`

Sources: [chanrpc/chanrpc.go:67-81]()

### Function Execution

The server executes functions when it receives call requests through the `ChanCall` channel:

```go
// The main execution loop in your application
for {
    s.Exec(<-s.ChanCall)
}
```

The `Exec` method handles the execution of the function and returns the result:

```go
func (s *Server) Exec(ci *CallInfo)
```

Sources: [chanrpc/chanrpc.go:99-135]()

## Client Implementation

The Client is used to make calls to a server. Like the server, each client should run in its own goroutine.

### Client Structure

```go
type Client struct {
    s               *Server
    chanSyncRet     chan *RetInfo
    ChanAsynRet     chan *RetInfo
    pendingAsynCall int
}
```

- `s`: The server that this client is attached to
- `chanSyncRet`: A channel for receiving synchronous call returns
- `ChanAsynRet`: A channel for receiving asynchronous call returns
- `pendingAsynCall`: A counter for pending asynchronous calls

Sources: [chanrpc/chanrpc.go:44-49]()

### Creating a Client

A new client is created using the `NewClient` function:

```go
func NewClient(l int) *Client
```

The parameter `l` specifies the buffer size of the `ChanAsynRet` channel.

A client can also be created directly from a server using the `Open` method:

```go
func (s *Server) Open(l int) *Client
```

Sources: [chanrpc/chanrpc.go:186-191](), [chanrpc/chanrpc.go:180-184]()

### Attaching to a Server

A client must be attached to a server before it can make calls:

```go
func (c *Client) Attach(s *Server)
```

Sources: [chanrpc/chanrpc.go:193-195]()

## Call Types

The Channel RPC system supports three main types of calls:

### Synchronous Calls

Synchronous calls block until a response is received:

```go
func (c *Client) Call0(id interface{}, args ...interface{}) error
func (c *Client) Call1(id interface{}, args ...interface{}) (interface{}, error)
func (c *Client) CallN(id interface{}, args ...interface{}) ([]interface{}, error)
```

- `Call0`: Makes a call to a function that doesn't return a value
- `Call1`: Makes a call to a function that returns a single value
- `CallN`: Makes a call to a function that returns multiple values

Sources: [chanrpc/chanrpc.go:246-301]()

### Asynchronous Calls

Asynchronous calls do not block and execute a callback when the response is received:

```go
func (c *Client) AsynCall(id interface{}, _args ...interface{})
```

The last argument to `AsynCall` must be a callback function with one of these signatures:
- `func(error)`
- `func(interface{}, error)`
- `func([]interface{}, error)`

To handle the callback, the client needs to process the return info:

```go
func (c *Client) Cb(ri *RetInfo)
```

Sources: [chanrpc/chanrpc.go:322-382]()

### Go Calls

Go calls are fire-and-forget calls that don't wait for a response and don't have a callback:

```go
func (s *Server) Go(id interface{}, args ...interface{})
```

Sources: [chanrpc/chanrpc.go:138-152]()

## Communication Flow

The following diagram illustrates the communication flow between the client and server components:

```mermaid
sequenceDiagram
    participant Client
    participant Server
    participant Function
    
    Client->>Server: Call0/Call1/CallN
    Server->>Server: Find function
    Server->>Function: Execute
    Function-->>Server: Return result
    Server-->>Client: Return to chanSyncRet
    
    Client->>Server: AsynCall
    Server->>Server: Find function
    Server->>Function: Execute
    Function-->>Server: Return result
    Server-->>Client: Return to ChanAsynRet
    Client->>Client: Execute callback
    
    Client->>Server: Go
    Server->>Function: Execute (no return)
```

Sources: [chanrpc/chanrpc.go:197-214]()

## Data Flow Architecture

The following diagram shows the overall data flow in the Channel RPC system:

```mermaid
graph TD
    A["Client"] -->|"CallInfo"| B["Server.ChanCall"]
    B --> C["Server.exec()"]
    C --> D["Registered Function"]
    D --> E["RetInfo"]
    
    E -->|"Synchronous Call"| F["Client.chanSyncRet"]
    E -->|"Asynchronous Call"| G["Client.ChanAsynRet"]
    
    F --> H["Client.Call0/Call1/CallN Return"]
    G --> I["Client.Cb()"]
    I --> J["Callback Function"]
```

Sources: [chanrpc/chanrpc.go:197-214](), [chanrpc/chanrpc.go:99-135]()

## Usage Example

Here's a basic example of how to use the Server and Client components:

1. Create and set up a server in one goroutine:
```go
s := chanrpc.NewServer(10)
s.Register("add", func(args []interface{}) interface{} {
    n1 := args[0].(int)
    n2 := args[1].(int)
    return n1 + n2
})

// Main server loop
for {
    s.Exec(<-s.ChanCall)
}
```

2. Create a client and make calls in another goroutine:
```go
c := s.Open(10)

// Synchronous call
result, err := c.Call1("add", 1, 2)
// result = 3

// Asynchronous call
c.AsynCall("add", 1, 2, func(ret interface{}, err error) {
    // ret = 3
})
c.Cb(<-c.ChanAsynRet)

// Go call (fire and forget)
s.Go("add", 1, 2)
```

Sources: [chanrpc/example_test.go:9-127]()

## Error Handling

The Channel RPC system includes comprehensive error handling:

1. When a function is not registered:
```go
err = fmt.Errorf("function id %v: function not registered", id)
```

2. When a call fails due to a full channel:
```go
err = errors.New("chanrpc channel full")
```

3. When a server is closed during a call:
```go
err = errors.New("chanrpc server closed")
```

4. When a panic occurs during function execution, the stack trace is captured (if configured) and returned as an error.

Sources: [chanrpc/chanrpc.go:99-110](), [chanrpc/chanrpc.go:207-211](), [chanrpc/chanrpc.go:173-176]()

## Thread Safety Considerations

It's important to note that neither the Server nor the Client is goroutine-safe. Each should be used within a single goroutine. However, the `Go`, `Call0`, `Call1`, `CallN`, and `AsynCall` methods are designed to be called safely from any goroutine.

The Channel RPC system ensures thread safety through the use of Go channels for all communication between components.

Sources: [chanrpc/chanrpc.go:11-12](), [chanrpc/chanrpc.go:138](), [chanrpc/chanrpc.go:155]()

## Conclusion

The Server and Client implementation in the Leaf framework's Channel RPC system provides a robust mechanism for inter-module communication. By using Go's channel mechanism, it ensures safe communication between components running in different goroutines. The system supports various call patterns to accommodate different communication needs, from simple fire-and-forget calls to complex calls with multiple return values and asynchronous execution.

---

# Page: Call Types & Patterns

# Call Types & Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- chanrpc/chanrpc.go
- chanrpc/example_test.go

</details>



This document provides a comprehensive overview of the different call types and communication patterns used in Leaf's Channel RPC (chanrpc) system. The Channel RPC mechanism enables safe and efficient inter-module communication in Leaf applications, where each module runs in its own goroutine.

For more information about the underlying Channel RPC implementation, see [Channel RPC Overview](#3.1) and [Server & Client Implementation](#3.2).

## Overview of Channel RPC

Leaf's Channel RPC system allows modules to invoke functions in other modules through three distinct call types, each serving different communication needs:

```mermaid
graph TD
    subgraph "Call Types in Channel RPC"
        A["Synchronous Calls<br>(Call0/Call1/CallN)"] --> D["Wait for response"]
        B["Asynchronous Calls<br>(AsynCall)"] --> E["Continue execution<br>Callback when done"]
        C["Go Mode<br>(Go)"] --> F["Fire and forget"]
    end
```

Sources: [chanrpc/chanrpc.go:154-167](), [chanrpc/chanrpc.go:246-301](), [chanrpc/chanrpc.go:138-152]()

## Communication Flow

The Channel RPC mechanism facilitates communication between modules through a well-defined flow:

```mermaid
sequenceDiagram
    participant Module1 as "Module 1"
    participant ChanRPC1 as "ChanRPC Client"
    participant ChanRPC2 as "ChanRPC Server"
    participant Module2 as "Module 2"

    Note over Module1,Module2: Module 1 wants to call a function in Module 2
    Module1->>ChanRPC1: Invoke call method
    ChanRPC1->>ChanRPC2: Send CallInfo via channel
    ChanRPC2->>Module2: Execute registered function
    
    alt Synchronous Call
        ChanRPC2-->>ChanRPC1: Return result via chanSyncRet
        ChanRPC1-->>Module1: Return result to caller
    else Asynchronous Call
        ChanRPC2-->>ChanRPC1: Return result via ChanAsynRet
        ChanRPC1-->>Module1: Execute callback with result
    else Go Mode
        Note over ChanRPC2,Module2: No response sent back
    end
```

Sources: [chanrpc/chanrpc.go:197-214](), [chanrpc/chanrpc.go:303-349](), [chanrpc/chanrpc.go:138-152]()

## Call Types in Detail

### Synchronous Calls

Synchronous calls block the calling goroutine until the function completes execution and returns. Leaf provides three variants:

1. **Call0**: For functions with no return value
2. **Call1**: For functions returning a single value
3. **CallN**: For functions returning multiple values (as a slice)

```mermaid
flowchart TD
    A["Client.Call0/1/N"] --> B["Check if function exists"]
    B --> C["Create CallInfo"]
    C --> D["Send to Server.ChanCall"]
    D --> E["Wait for response on chanSyncRet"]
    E --> F["Return result/error to caller"]
```

Example usage:

```go
// No return value
err := client.Call0("functionName", arg1, arg2)

// Single return value
result, err := client.Call1("functionName", arg1, arg2)

// Multiple return values
results, err := client.CallN("functionName", arg1, arg2)
```

Sources: [chanrpc/chanrpc.go:246-301](), [chanrpc/example_test.go:50-74]()

### Asynchronous Calls

Asynchronous calls don't block the calling goroutine. Instead, they register a callback function that will be called when the RPC function completes execution.

```mermaid
flowchart TD
    A["Client.AsynCall"] --> B["Check if function exists"]
    B --> C["Create CallInfo with callback"]
    C --> D["Send to Server.ChanCall"]
    D --> E["Continue execution immediately"]
    F["Later: Result arrives on ChanAsynRet"] --> G["Execute callback with result"]
```

The callback function must match one of these signatures based on the return type:

- `func(error)` - For functions with no return value
- `func(interface{}, error)` - For functions with a single return value
- `func([]interface{}, error)` - For functions with multiple return values

Example usage:

```go
// With callback for result
client.AsynCall("functionName", arg1, arg2, func(ret interface{}, err error) {
    if err != nil {
        // Handle error
        return
    }
    // Process result
})
```

Sources: [chanrpc/chanrpc.go:303-349](), [chanrpc/chanrpc.go:352-382](), [chanrpc/example_test.go:77-105]()

### Go Mode

Go mode is the simplest call type, operating as "fire and forget". It calls the function without waiting for completion and without expecting any return value or error information.

```mermaid
flowchart TD
    A["Server.Go"] --> B["Get function from id"]
    B -->|"Function not found"| C["Return silently"]
    B -->|"Function found"| D["Create CallInfo without chanRet"]
    D --> E["Send to Server.ChanCall"]
    E --> F["Return immediately"]
```

Example usage:

```go
// Fire and forget
server.Go("functionName", arg1, arg2)
```

Sources: [chanrpc/chanrpc.go:138-152](), [chanrpc/example_test.go:113]()

## Call Type Selection Guide

| Call Type | When to Use | Pros | Cons |
|-----------|-------------|------|------|
| **Synchronous** | - Need result before proceeding<br>- Order of operations is critical<br>- Immediate error handling required | - Simple error handling<br>- Predictable execution flow<br>- Easy to reason about | - Blocks calling goroutine<br>- Potential for deadlocks<br>- Performance impact |
| **Asynchronous** | - Non-blocking operations<br>- Result needed later<br>- Deferred response handling | - Non-blocking<br>- Efficient for slow operations<br>- Maintains responsiveness | - Complex error handling<br>- Callback management overhead<br>- Potential for callback hell |
| **Go Mode** | - "Fire and forget" operations<br>- No result needed<br>- Non-critical operations (logging, etc.) | - Simplest to use<br>- Minimal overhead<br>- Maximum performance | - No error information<br>- No confirmation of execution<br>- Limited use cases |

Sources: [chanrpc/chanrpc.go](), [TUTORIAL_ZH.md:375-387](), [TUTORIAL_EN.md:380-394]()

## Function Registration

Before a function can be called through the Channel RPC system, it must be registered with a server. Functions can have three signature types:

```mermaid
graph TD
    subgraph "Function Registration"
        A["Server.Register(id, function)"] --> B["Check function signature"]
        B --> C{"Valid signature?"}
        C -->|"Yes"| D["Store in functions map"]
        C -->|"No"| E["Panic with error"]
        
        subgraph "Valid Function Signatures"
            F["func([]interface{})"]
            G["func([]interface{}) interface{}"]
            H["func([]interface{}) []interface{}"]
        end
    end
```

Example of function registration:

```go
server.Register("add", func(args []interface{}) interface{} {
    n1 := args[0].(int)
    n2 := args[1].(int)
    return n1 + n2
})
```

Sources: [chanrpc/chanrpc.go:67-81](), [chanrpc/example_test.go:17-33]()

## Error Handling

Error handling differs across the different call types:

### Synchronous Error Handling

Errors are returned directly to the caller:

```go
result, err := client.Call1("functionName", args...)
if err != nil {
    // Handle error immediately
}
```

### Asynchronous Error Handling

Errors are passed to the callback function:

```go
client.AsynCall("functionName", args..., func(ret interface{}, err error) {
    if err != nil {
        // Handle error in callback
    }
})
```

### Go Mode Error Handling

Go mode doesn't provide error information. Any panics in the called function are recovered by the server, but the caller has no way to know about them.

Sources: [chanrpc/chanrpc.go:99-128](), [chanrpc/chanrpc.go:352-382]()

## Real-World Usage Example

In a typical Leaf application, modules communicate using Channel RPC. For example, when a new client connects to the gate module, it notifies the game module:

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant Gate as "Gate Module"
    participant Game as "Game Module"
    
    Client->>Gate: Connect to server
    Note over Gate: NewAgent created
    Gate->>Game: game.ChanRPC.Go("NewAgent", agent)
    Note over Game: Agent handled without response
    
    Client->>Gate: Send game action request
    Gate->>Game: Route message to handler
    Game->>Game: Process game logic
    Game->>Gate: game.ChanRPC.Call0("SendMessage", agent, response)
    Gate->>Client: Send response to client
```

Sources: [TUTORIAL_ZH.md:352-387](), [TUTORIAL_EN.md:356-394]()

## Best Practices

1. **Choose the Right Call Type**: Consider whether you need to block, need a result, or need error information.

2. **Avoid Deadlocks**: Be careful with synchronous calls between modules that might call each other synchronously.

3. **Register Functions Early**: Register all RPC functions during initialization to avoid race conditions.

4. **Handle Callbacks Properly**: When using asynchronous calls, ensure all callbacks are properly executed using the `Cb` method:

   ```go
   // Process asynchronous call results
   client.Cb(<-client.ChanAsynRet)
   ```

5. **Check Server Attachment**: Before making calls, ensure the client is attached to a server:

   ```go
   if c.s == nil {
       return errors.New("server not attached")
   }
   ```

6. **Limit Pending Asynchronous Calls**: The `pendingAsynCall` counter tracks pending asynchronous calls to prevent overflow:

   ```go
   if c.pendingAsynCall >= cap(c.ChanAsynRet) {
       execCb(&RetInfo{err: errors.New("too many calls"), cb: cb})
       return
   }
   ```

Sources: [chanrpc/chanrpc.go:193-244](), [chanrpc/chanrpc.go:342-349](), [chanrpc/chanrpc.go:379-391]()

## Conclusion

Leaf's Channel RPC system provides a flexible and efficient mechanism for inter-module communication. By understanding the different call types and their appropriate use cases, developers can build well-structured and maintainable applications with clear communication patterns between modules.

Sources: [chanrpc/chanrpc.go](), [TUTORIAL_ZH.md:351-389](), [TUTORIAL_EN.md:355-394]()

---

# Page: Network Layer

# Network Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- network/agent.go
- network/tcp_client.go
- network/tcp_server.go
- network/ws_client.go
- network/ws_conn.go
- network/ws_server.go

</details>



The Network Layer in Leaf provides the foundation for client-server communication, supporting both TCP and WebSocket protocols for versatile connectivity options. This layer handles connection management, message encoding/decoding, and provides a clean abstraction through the Agent interface. The Network Layer is designed to be protocol-agnostic to application logic, allowing game servers to process client messages uniformly regardless of the connection type.

## Architecture Overview

The Network Layer consists of server components, client components, connection handlers, and message processors that work together to facilitate communication between game clients and the server.

```mermaid
classDiagram
    class Agent {
        <<interface>>
        +Run()
        +OnClose()
    }
    
    class TCPServer {
        +Addr string
        +MaxConnNum int
        +PendingWriteNum int
        +NewAgent func(*TCPConn) Agent
        +Start()
        +Close()
    }
    
    class WSServer {
        +Addr string
        +MaxConnNum int
        +PendingWriteNum int
        +MaxMsgLen uint32
        +HTTPTimeout time.Duration
        +NewAgent func(*WSConn) Agent
        +Start()
        +Close()
    }
    
    class TCPClient {
        +Addr string
        +ConnNum int
        +PendingWriteNum int
        +AutoReconnect bool
        +NewAgent func(*TCPConn) Agent
        +Start()
        +Close()
    }
    
    class WSClient {
        +Addr string
        +ConnNum int
        +PendingWriteNum int
        +AutoReconnect bool
        +NewAgent func(*WSConn) Agent
        +Start()
        +Close()
    }
    
    class TCPConn {
        +ReadMsg() ([]byte, error)
        +WriteMsg(...[]byte) error
        +LocalAddr() net.Addr
        +RemoteAddr() net.Addr
        +Close()
        +Destroy()
    }
    
    class WSConn {
        +ReadMsg() ([]byte, error)
        +WriteMsg(...[]byte) error
        +LocalAddr() net.Addr
        +RemoteAddr() net.Addr
        +Close()
        +Destroy()
    }
    
    class MsgParser {
        +SetMsgLen(lenMsgLen int, minMsgLen uint32, maxMsgLen uint32)
        +SetByteOrder(littleEndian bool)
        +Read(conn net.Conn) ([]byte, error)
        +Write(conn net.Conn, args ...[]byte) error
    }
    
    TCPServer --> TCPConn : creates
    WSServer --> WSConn : creates
    TCPClient --> TCPConn : creates
    WSClient --> WSConn : creates
    
    TCPConn --> Agent : utilized by
    WSConn --> Agent : utilized by
    
    TCPServer --> MsgParser : uses
    TCPClient --> MsgParser : uses
    TCPConn --> MsgParser : uses
```

Sources: [network/agent.go](), [network/tcp_server.go](), [network/tcp_client.go](), [network/ws_server.go](), [network/ws_client.go](), [network/ws_conn.go]()

## Protocol Support

Leaf's Network Layer supports two primary protocols:

1. **TCP**: Traditional TCP connections for game clients
2. **WebSocket**: Web-based connections, ideal for HTML5 games and browser clients

Both protocols can be used simultaneously in a single Leaf server application, providing flexibility in client implementation choices.

```mermaid
flowchart LR
    Client1["Game Client\n(Native)"] <-->|"TCP\n(Binary Messages)"| TCPServer
    Client2["Web Client\n(Browser)"] <-->|"WebSocket\n(Binary Messages)"| WSServer
    
    subgraph "Leaf Server"
        TCPServer["TCPServer"]
        WSServer["WSServer"]
        ModuleSystem["Module System\n(Gate, Game, etc)"]
    end
    
    TCPServer --> ModuleSystem
    WSServer --> ModuleSystem
```

Sources: [TUTORIAL_ZH.md:251-282](), [TUTORIAL_EN.md:257-288]()

## TCP Implementation

The TCP implementation consists of server and client components:

### TCP Server

The `TCPServer` handles incoming TCP connections and manages active connections. 

Key features:
- Connection limiting
- Configurable pending write buffer size
- Customizable message format
- Graceful connection handling with exponential backoff for temporary errors

```mermaid
sequenceDiagram
    participant Client as Game Client
    participant Server as TCPServer
    participant Agent as Agent Implementation
    
    Client->>Server: Connect
    Server->>Server: Accept Connection
    Server->>Agent: Create Agent
    activate Agent
    
    loop Message Exchange
        Client->>Server: Send Message
        Server->>Agent: Forward Message
        Agent->>Agent: Process Message
        Agent->>Server: Send Response
        Server->>Client: Forward Response
    end
    
    Client->>Server: Disconnect
    Server->>Agent: Signal Closure
    Agent->>Agent: Cleanup
    deactivate Agent
```

Sources: [network/tcp_server.go]()

### TCP Client

The `TCPClient` establishes and maintains TCP connections to a remote server.

Key features:
- Multiple connection support
- Automatic reconnection
- Configurable connection parameters
- Connection pooling

Sources: [network/tcp_client.go]()

## WebSocket Implementation

The WebSocket implementation provides similar functionality to the TCP implementation but uses the WebSocket protocol:

### WebSocket Server

The `WSServer` handles incoming WebSocket connections through HTTP protocol upgrade.

Key features:
- HTTP-based handshake
- TLS/SSL support
- Connection limiting
- Configurable timeouts and message size limits

Sources: [network/ws_server.go]()

### WebSocket Client

The `WSClient` establishes and maintains WebSocket connections to a remote server.

Key features:
- Multiple connection support
- Automatic reconnection
- Configurable handshake timeout
- Connection pooling

Sources: [network/ws_client.go]()

## Connection Handling

### Connection Objects

Both `TCPConn` and `WSConn` provide a common interface for interacting with connections:

- `ReadMsg()`: Read a message from the connection
- `WriteMsg()`: Write one or more messages to the connection
- `Close()`: Gracefully close the connection
- `Destroy()`: Forcefully close the connection
- `LocalAddr()` and `RemoteAddr()`: Get connection addresses

### Agent Interface

The `Agent` interface defines the behavior for connection handlers:

```go
type Agent interface {
    Run()
    OnClose()
}
```

Game-specific code implements this interface to:
1. Process incoming messages
2. Manage session state
3. Handle cleanup when connections close

The Agent implementation is responsible for the application logic associated with a client connection.

Sources: [network/agent.go]()

## Message Processing

### Message Format

Messages in Leaf use a simple binary format with a length-prefixed structure:

```
--------------
| len | data |
--------------
```

- `len`: Length of the message data (typically 2 bytes)
- `data`: The actual message content, encoded using JSON or protobuf

### Message Parser

The `MsgParser` handles the serialization and deserialization of messages:

1. Configurable length field size
2. Minimum and maximum message size limits
3. Byte order selection (big-endian or little-endian)
4. Automatic message fragmentation and combination

This component ensures that messages are correctly framed and parsed regardless of the underlying protocol.

```mermaid
flowchart TD
    ReadOperation["Read Operation"] --> ReadLength["Read Message Length"]
    ReadLength --> ValidateLength["Validate Length"]
    ValidateLength --> ReadData["Read Message Data"]
    ReadData --> ReturnData["Return Complete Message"]
    
    WriteOperation["Write Operation"] --> CalculateLength["Calculate Total Length"]
    CalculateLength --> ValidateWriteLength["Validate Length"]
    ValidateWriteLength --> WriteLength["Write Length Field"]
    WriteLength --> WriteData["Write Message Data"]
```

Sources: [TUTORIAL_ZH.md:193-206](), [TUTORIAL_EN.md:199-212]()

## Connection Lifecycle

### Initialization and Startup

1. Server components (`TCPServer`/`WSServer`) are configured with connection parameters and an `Agent` factory function
2. `Start()` is called to begin listening for connections
3. When a client connects, a connection object (`TCPConn`/`WSConn`) is created
4. An `Agent` is created for the connection using the factory function
5. The `Agent.Run()` method is executed in a new goroutine

### Running State

1. The connection object reads incoming messages
2. Messages are parsed using the `MsgParser`
3. Parsed messages are processed by the `Agent`
4. The `Agent` may send responses using the connection's `WriteMsg()` method

### Termination

1. When a client disconnects or an error occurs, the connection is closed
2. Cleanup operations are performed on the connection
3. The `Agent.OnClose()` method is called for application-level cleanup
4. Connection resources are released

## Configuration Options

The Network Layer provides numerous configuration options to fine-tune behavior:

### Server Configuration

| Option | Description | Default | File Reference |
|--------|-------------|---------|----------------|
| `Addr` | Address to listen on (e.g., "127.0.0.1:3563") | Required | tcp_server.go, ws_server.go |
| `MaxConnNum` | Maximum number of concurrent connections | 100 | tcp_server.go:41-44, ws_server.go:85-88 |
| `PendingWriteNum` | Size of the write buffer for each connection | 100 | tcp_server.go:44-47, ws_server.go:89-92 |
| `LenMsgLen` | Number of bytes for the message length field | Variable | tcp_server.go:57 |
| `MinMsgLen` | Minimum allowed message length | Variable | tcp_server.go:57 |
| `MaxMsgLen` | Maximum allowed message length | 4096 (WS) | tcp_server.go:57, ws_server.go:93-96 |
| `LittleEndian` | Use little-endian byte order for message length | false | tcp_server.go:58 |
| `HTTPTimeout` | Timeout for HTTP operations (WebSocket only) | 10s | ws_server.go:97-100 |
| `CertFile` | TLS certificate file path (WebSocket only) | "" | ws_server.go:105-117 |
| `KeyFile` | TLS key file path (WebSocket only) | "" | ws_server.go:105-117 |

### Client Configuration

| Option | Description | Default | File Reference |
|--------|-------------|---------|----------------|
| `Addr` | Address to connect to | Required | tcp_client.go, ws_client.go |
| `ConnNum` | Number of connections to establish | 1 | tcp_client.go:43-46, ws_client.go:39-42 |
| `ConnectInterval` | Interval between reconnection attempts | 3s | tcp_client.go:47-50, ws_client.go:43-46 |
| `PendingWriteNum` | Size of the write buffer for each connection | 100 | tcp_client.go:51-54, ws_client.go:47-50 |
| `AutoReconnect` | Whether to automatically reconnect | Variable | tcp_client.go:114-117, ws_client.go:116-119 |
| `HandshakeTimeout` | Timeout for WebSocket handshake | 10s | ws_client.go:55-58 |

Sources: [network/tcp_server.go](), [network/tcp_client.go](), [network/ws_server.go](), [network/ws_client.go]()

## Integration with Gate Module

The Network Layer is typically used in conjunction with the Gate module, which serves as a bridge between network connections and game logic:

```mermaid
flowchart TD
    TCPServer["TCPServer"] --> GateAgent["Gate Agent"]
    WSServer["WSServer"] --> GateAgent
    
    subgraph "Gate Module"
        GateAgent --> MessageRouter["Message Router"]
    end
    
    subgraph "Game Modules"
        GameModule["Game Module"]
        LoginModule["Login Module"]
        OtherModules["Other Modules"]
    end
    
    MessageRouter --> GameModule
    MessageRouter --> LoginModule
    MessageRouter --> OtherModules
    
    GameModule --> MessageRouter
    LoginModule --> MessageRouter
    OtherModules --> MessageRouter
```

For more information about the Gate module and how it integrates with the Network Layer, see [Gate System](#5).

Sources: [TUTORIAL_ZH.md:284-290](), [TUTORIAL_EN.md:290-296]()

## Message Processor Interface

The Network Layer works with message processors that handle message serialization and deserialization. Leaf provides implementations for JSON and protobuf formats, but custom processors can be implemented as needed.

For more information about message processors, see [Message Processing System](#4.4).

Sources: [TUTORIAL_ZH.md:97-135](), [TUTORIAL_EN.md:103-141]()

---

# Page: Protocols & Connections

# Protocols & Connections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- network/agent.go
- network/tcp_client.go
- network/ws_client.go
- network/ws_conn.go
- network/ws_server.go

</details>



This page documents the network protocols and connection handling approaches supported by the Leaf framework. It covers the protocol implementations, message formats, connection configurations, and the interfaces that tie them together.

For information about specific TCP or WebSocket component implementations, see [TCP Components](#4.2) and [WebSocket Components](#4.3). For details on message processing, see [Message Processing System](#4.4).

## Supported Protocols

Leaf supports two primary network protocols for client-server communication:

```mermaid
flowchart TD
    Client["Game Client"]
    Server["Leaf Server"]
    
    subgraph "Supported Protocols"
        TCP["TCP Protocol"]
        WS["WebSocket Protocol"]
    end
    
    Client --- TCP --> Server
    Client --- WS --> Server
```

Sources: [network/tcp_client.go](), [network/ws_client.go](), [TUTORIAL_ZH.md:243-282]()

### TCP Protocol

TCP connections are used for traditional game clients. The framework provides both client and server-side implementations for managing TCP connections.

### WebSocket Protocol

WebSocket connections are particularly useful for HTML5 games and web-based clients. Like TCP, Leaf provides both client and server-side WebSocket connection management.

Leaf can use TCP and WebSocket protocols separately or simultaneously. The server can accept both types of connections concurrently, and the message handling is transparent to the developer.

> **Note**: When using WebSocket, Leaf always sends binary messages rather than text messages.

## Message Format

### TCP Message Format

When using the TCP protocol, Leaf transmits messages with a specific format:

```mermaid
graph LR
    subgraph "TCP Message Structure"
        LEN["Length Field"] --> DATA["Message Data"]
    end
```

The message structure consists of:
- **Length Field**: Indicates the size of the data part in bytes. The length field itself occupies a configurable number of bytes (default is 2).
- **Message Data**: Contains the actual message payload, encoded using JSON, Protobuf, or other custom encoders.

Sources: [TUTORIAL_ZH.md:193-204](), [TUTORIAL_EN.md:199-210]()

### WebSocket Message Format

For WebSocket connections, Leaf uses the WebSocket binary message format. Messages are sent as binary data rather than text messages, regardless of whether the content is JSON or Protobuf encoded.

Sources: [TUTORIAL_ZH.md:282-284](), [TUTORIAL_EN.md:288-290](), [network/ws_conn.go:33-36]()

## Connection Components

The Leaf framework implements network connections through several core components:

```mermaid
classDiagram
    class Agent {
        <<interface>>
        +Run()
        +OnClose()
    }
    
    class TCPConn {
        -conn *net.TCPConn
        -writeChan chan []byte
        -closeFlag bool
        +ReadMsg() ([]byte, error)
        +WriteMsg(...[]byte) error
        +LocalAddr() net.Addr
        +RemoteAddr() net.Addr
        +Close()
        +Destroy()
    }
    
    class WSConn {
        -conn *websocket.Conn
        -writeChan chan []byte
        -maxMsgLen uint32
        -closeFlag bool
        +ReadMsg() ([]byte, error)
        +WriteMsg(...[]byte) error
        +LocalAddr() net.Addr
        +RemoteAddr() net.Addr
        +Close()
        +Destroy()
    }
    
    class TCPClient {
        +Addr string
        +ConnNum int
        +ConnectInterval time.Duration
        +PendingWriteNum int
        +AutoReconnect bool
        +NewAgent func(*TCPConn) Agent
        +Start()
        +Close()
    }
    
    class TCPServer {
        +Addr string
        +MaxConnNum int
        +PendingWriteNum int
        +NewAgent func(*TCPConn) Agent
        +Start()
        +Close()
    }
    
    class WSClient {
        +Addr string
        +ConnNum int
        +ConnectInterval time.Duration
        +PendingWriteNum int
        +MaxMsgLen uint32
        +HandshakeTimeout time.Duration
        +AutoReconnect bool
        +NewAgent func(*WSConn) Agent
        +Start()
        +Close()
    }
    
    class WSServer {
        +Addr string
        +MaxConnNum int
        +PendingWriteNum int
        +MaxMsgLen uint32
        +HTTPTimeout time.Duration
        +CertFile string
        +KeyFile string
        +NewAgent func(*WSConn) Agent
        +Start()
        +Close()
    }
    
    TCPConn ..|> Agent
    WSConn ..|> Agent
    TCPClient --> TCPConn : creates
    TCPServer --> TCPConn : creates
    WSClient --> WSConn : creates  
    WSServer --> WSConn : creates
```

Sources: [network/agent.go](), [network/tcp_client.go](), [network/ws_client.go](), [network/ws_server.go](), [network/ws_conn.go]()

### Agent Interface

The Agent interface is a core abstraction that represents a connection handler. Both TCP and WebSocket connections implement this interface. It has two methods:

- `Run()`: Executes the connection's main process
- `OnClose()`: Called when the connection is closed

The Agent interface allows the framework to handle both TCP and WebSocket connections in a unified way.

Sources: [network/agent.go]()

## Connection Lifecycle

The following diagram illustrates the lifecycle of a connection in Leaf:

```mermaid
sequenceDiagram
    participant Client as Game Client
    participant Server as Server (TCP/WS)
    participant Conn as Connection (TCPConn/WSConn)
    participant Agent as Agent
    participant Game as Game Module
    
    Client->>Server: Connect
    Server->>Conn: Create new connection
    Conn->>Agent: Create new agent via NewAgent
    Agent->>Game: NewAgent ChanRPC
    
    activate Agent
    Note over Agent: Agent.Run() executes
    
    loop Message Processing
        Client->>Agent: Send message
        Agent->>Game: Route message
        Game-->>Agent: Process and respond
        Agent-->>Client: Send response
    end
    
    Client->>Agent: Disconnect
    Agent->>Conn: Close connection
    Conn->>Agent: Agent.OnClose()
    Agent->>Game: CloseAgent ChanRPC
    deactivate Agent
```

Sources: [network/tcp_client.go:85-118](), [network/ws_client.go:86-120](), [network/ws_server.go:37-77]()

## Connection Configuration

Both TCP and WebSocket connections have configurable parameters that control their behavior:

### TCP Configuration Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| Addr | string | Server address to connect to or listen on | Required |
| ConnNum | int | Number of connections to create (client) | 1 |
| MaxConnNum | int | Maximum number of connections allowed (server) | 100 |
| ConnectInterval | time.Duration | Interval between connection attempts | 3s |
| PendingWriteNum | int | Size of the write channel buffer | 100 |
| AutoReconnect | bool | Whether to automatically reconnect | - |
| LenMsgLen | int | Length of the message length field | - |
| MinMsgLen | uint32 | Minimum message length | - |
| MaxMsgLen | uint32 | Maximum message length | - |
| LittleEndian | bool | Whether to use little endian byte order | - |

Sources: [network/tcp_client.go:10-27]()

### WebSocket Configuration Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| Addr | string | Server address to connect to or listen on | Required |
| ConnNum | int | Number of connections to create (client) | 1 |
| MaxConnNum | int | Maximum number of connections allowed (server) | 100 |
| ConnectInterval | time.Duration | Interval between connection attempts | 3s |
| PendingWriteNum | int | Size of the write channel buffer | 100 |
| MaxMsgLen | uint32 | Maximum message length | 4096 |
| HandshakeTimeout | time.Duration | WebSocket handshake timeout | 10s |
| HTTPTimeout | time.Duration | HTTP read/write timeout (server) | 10s |
| AutoReconnect | bool | Whether to automatically reconnect | - |
| CertFile | string | TLS certificate file path | - |
| KeyFile | string | TLS key file path | - |

Sources: [network/ws_client.go:10-24](), [network/ws_server.go:13-24]()

## Connection Management

### Client Connection Management

Both `TCPClient` and `WSClient` provide similar functionality for managing outgoing connections:

- `Start()`: Initializes the client and establishes connections
- `Close()`: Closes all connections

When starting, clients validate their configuration parameters and set defaults if necessary. They create the specified number of connections (ConnNum) and automatically reconnect if configured to do so.

Sources: [network/tcp_client.go:30-130](), [network/ws_client.go:26-132]()

### Server Connection Management

Similarly, `TCPServer` and `WSServer` manage incoming connections:

- `Start()`: Initializes the server and starts listening for connections
- `Close()`: Stops the server and closes all existing connections

Servers validate their configuration parameters, set defaults if necessary, and enforce connection limits (MaxConnNum). When a new connection is established, the server creates a corresponding connection object (`TCPConn` or `WSConn`) and passes it to the `NewAgent` function.

Sources: [network/ws_server.go:79-154]()

## Message Handling

Both TCP and WebSocket connections provide methods for reading and writing messages:

- `ReadMsg()`: Reads a message from the connection
- `WriteMsg(...[]byte)`: Writes one or more message parts to the connection

Messages are processed asynchronously. Incoming messages are read in the connection's `Run()` method and dispatched to the appropriate handler. Outgoing messages are sent through a channel to avoid blocking.

The actual message encoding/decoding is handled by the message processor system. For more details, see [Message Processing System](#4.4).

Sources: [network/ws_conn.go:95-138]()

---

# Page: TCP Components

# TCP Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- network/tcp_client.go
- network/tcp_conn.go
- network/tcp_server.go

</details>



## Purpose and Scope

This document describes the TCP networking components in the Leaf framework that provide TCP communication capabilities for both server and client applications. The TCP components handle connection establishment, data transmission, and connection management with thread-safety and efficient resource utilization.

For information about WebSocket components, see [WebSocket Components](#4.3). For message processing details, see [Message Processing System](#4.4).

## Component Overview

The TCP networking system in Leaf consists of three primary components:

```mermaid
classDiagram
    class TCPServer {
        +Addr string
        +MaxConnNum int
        +PendingWriteNum int
        +NewAgent func(*TCPConn) Agent
        +LenMsgLen int
        +MinMsgLen uint32
        +MaxMsgLen uint32
        +LittleEndian bool
        +Start()
        +Close()
    }
    
    class TCPClient {
        +Addr string
        +ConnNum int
        +ConnectInterval time.Duration
        +PendingWriteNum int
        +AutoReconnect bool
        +NewAgent func(*TCPConn) Agent
        +LenMsgLen int
        +MinMsgLen uint32
        +MaxMsgLen uint32
        +LittleEndian bool
        +Start()
        +Close()
    }
    
    class TCPConn {
        +conn net.Conn
        +writeChan chan []byte
        +msgParser *MsgParser
        +ReadMsg() ([]byte, error)
        +WriteMsg(...[]byte) error
        +Close()
        +Destroy()
    }
    
    TCPServer --> TCPConn : creates
    TCPClient --> TCPConn : creates
    TCPConn --> "Agent" : used by
```

Sources: [network/tcp_server.go:10-27](), [network/tcp_client.go:10-28](), [network/tcp_conn.go:11-17]()

## Communication Flow

The following diagram illustrates the communication flow between components:

```mermaid
sequenceDiagram
    participant ClientApp as "Client Application"
    participant TCPClient as "TCPClient"
    participant Network as "Network"
    participant TCPServer as "TCPServer"
    participant ServerAgent as "Server Agent"

    ClientApp->>TCPClient: Start()
    TCPClient->>Network: Dial TCP connection
    Network->>TCPServer: Accept connection
    TCPServer->>ServerAgent: Create Agent
    
    Note over TCPClient,ServerAgent: Communication loop
    
    ClientApp->>TCPClient: WriteMsg(data)
    TCPClient->>Network: Send data
    Network->>ServerAgent: Receive data
    ServerAgent->>ClientApp: Process & respond

    Note over TCPClient,ServerAgent: Connection termination

    ClientApp->>TCPClient: Close()
    TCPClient->>Network: Close connection
    Network->>ServerAgent: Connection closed
    ServerAgent->>TCPServer: OnClose() cleanup
```

Sources: [network/tcp_server.go:62-114](), [network/tcp_client.go:30-118]()

## TCPServer Component

### Structure and Configuration

The `TCPServer` is responsible for accepting TCP connections and managing their lifecycle.

Key fields:
- `Addr`: The address to listen on (e.g., "localhost:8888")
- `MaxConnNum`: Maximum number of simultaneous connections (defaults to 100)
- `PendingWriteNum`: Size of the write buffer channel for each connection (defaults to 100)
- `NewAgent`: Function that creates an Agent from a TCPConn (required)
- Message parser configuration:
  - `LenMsgLen`: Number of bytes for the message length field
  - `MinMsgLen`, `MaxMsgLen`: Message size constraints
  - `LittleEndian`: Boolean indicating byte order

Sources: [network/tcp_server.go:10-27](), [network/tcp_server.go:34-60]()

### Server Lifecycle

```mermaid
flowchart TD
    A["Start()"] --> B["init()"]
    B --> C["Create Listener"]
    B --> D["Set Default Values"]
    B --> E["Create MsgParser"]
    A --> F["run()"]
    F --> G["Accept Connections Loop"]
    G --> H["Check MaxConnNum"]
    H --> I["Create TCPConn"]
    I --> J["Create Agent"]
    J --> K["Run Agent"]
    L["Close()"] --> M["Close Listener"]
    L --> N["Close All Connections"]
    L --> O["Wait for Cleanup"]
```

Sources: [network/tcp_server.go:29-32](), [network/tcp_server.go:62-114](), [network/tcp_server.go:116-127]()

### Connection Handling

The server handles connections with the following process:

1. Accept a new connection via `ln.Accept()`
2. Check if the maximum connection limit has been reached
3. Add the connection to the managed connection set
4. Create a new `TCPConn` with the specified message parser
5. Create a new Agent using the user-defined `NewAgent` function
6. Run the Agent in a separate goroutine
7. When the Agent terminates, close the connection and clean up resources

The server implements exponential backoff when encountering temporary network errors, starting with 5ms and doubling up to a maximum of 1 second between retries.

Sources: [network/tcp_server.go:62-114]()

## TCPClient Component

### Structure and Configuration

The `TCPClient` establishes and maintains TCP connections to a remote server.

Key fields:
- `Addr`: The address to connect to
- `ConnNum`: Number of connections to establish (defaults to 1)
- `ConnectInterval`: Time between reconnection attempts (defaults to 3 seconds)
- `PendingWriteNum`: Size of the write buffer channel for each connection (defaults to 100)
- `AutoReconnect`: Whether to automatically reconnect when a connection is lost
- `NewAgent`: Function that creates an Agent from a TCPConn (required)
- Message parser configuration (same as TCPServer)

Sources: [network/tcp_client.go:10-28](), [network/tcp_client.go:39-70]()

### Client Lifecycle

```mermaid
flowchart TD
    A["Start()"] --> B["init()"]
    B --> C["Set Default Values"]
    B --> D["Create MsgParser"]
    A --> E["Launch Connection Goroutines"]
    E --> F["connect()"]
    F --> G["dial()"]
    G --> H["Create TCPConn"]
    H --> I["Create Agent"]
    I --> J["Run Agent"]
    K["Connection Lost"] --> L["Check AutoReconnect"]
    L --> |"true"| M["Wait ConnectInterval"]
    M --> G
    N["Close()"] --> O["Set closeFlag"]
    N --> P["Close All Connections"]
    N --> Q["Wait for Cleanup"]
```

Sources: [network/tcp_client.go:30-37](), [network/tcp_client.go:72-83](), [network/tcp_client.go:85-118](), [network/tcp_client.go:120-130]()

### Reconnection Mechanism

The TCPClient provides automatic reconnection when the `AutoReconnect` field is set to true:

1. When a connection is lost, the Agent's `Run()` method returns
2. The client performs cleanup by closing the TCPConn and removing it from the connection set
3. If `AutoReconnect` is true, it waits for the `ConnectInterval` duration
4. A new connection attempt is made using the `dial()` method
5. This process repeats indefinitely until the client is closed or a connection is successfully established

Sources: [network/tcp_client.go:85-118]()

## TCPConn Component

### Structure and Purpose

The `TCPConn` represents a single TCP connection with message parsing capabilities and asynchronous writing.

```mermaid
flowchart LR
    A["Agent"] --> |"WriteMsg()"| B["TCPConn"]
    B --> |"msgParser.Write()"| C["writeChan"]
    C --> |"Write Goroutine"| D["net.Conn"]
    D --> |"Read()"| E["TCPConn"]
    E --> |"msgParser.Read()"| F["ReadMsg()"]
    F --> A
```

Sources: [network/tcp_conn.go:11-17](), [network/tcp_conn.go:19-44]()

### Initialization and Writing Mechanism

When a new `TCPConn` is created:

1. A write channel with the specified buffer size is created
2. A dedicated goroutine is launched to read from this channel and write to the actual connection
3. This allows for non-blocking writes from the Agent's perspective
4. If the write channel becomes full, indicating that the consumer can't keep up, the connection is closed

The writing mechanism handles both data writing and connection closure:
- Regular data is written to the connection in the order it was sent
- A nil value on the write channel signals a graceful shutdown
- The write goroutine ensures all pending data is sent before closing the connection

Sources: [network/tcp_conn.go:19-44](), [network/tcp_conn.go:74-93]()

### Connection Management

The `TCPConn` provides several methods for managing the connection lifecycle:

- `Close()`: Gracefully closes the connection by sending a nil message to the write goroutine
- `Destroy()`: Immediately closes the connection and the write channel
- `doDestroy()`: Internal method that performs the actual destruction by setting TCP linger to 0 and closing the connection

These methods ensure proper cleanup of resources and prevent goroutine leaks.

Sources: [network/tcp_conn.go:46-72]()

### Message Reading and Writing

The `TCPConn` integrates with a `MsgParser` to provide higher-level message reading and writing:

- `ReadMsg()`: Reads a complete message from the connection using the message parser
- `WriteMsg()`: Encodes and writes one or more messages to the connection using the message parser

This abstracts away the low-level details of message framing and serialization.

Sources: [network/tcp_conn.go:107-113]()

## Integration with Leaf Framework

```mermaid
flowchart TD
    A["Game Application"] --> B["Leaf Framework"]
    B --> C["Network Layer"]
    C --> D["TCP Components"]
    D --> E["TCPServer"]
    D --> F["TCPClient"] 
    D --> G["TCPConn"]
    
    H["Gate Module"] --> E
    H --> F
    
    E --> G
    F --> G
    
    G --> I["Message Processors"]
    I --> J["JSON Processor"]
    I --> K["Protobuf Processor"]
    
    L["Agent Interface"] --> G
```

Sources: [network/tcp_server.go:14](), [network/tcp_client.go:17]()

## Agent Implementation

The TCP components use the Agent interface to delegate connection handling logic. Both `TCPServer` and `TCPClient` require a `NewAgent` function that creates an Agent from a `TCPConn`.

The Agent interface is expected to implement:
- `Run()`: Contains the main logic for handling the connection
- `OnClose()`: Called when the connection is closed for cleanup

A typical Agent implementation would:
1. Read messages from the TCPConn using `ReadMsg()`
2. Process the messages according to application logic
3. Send responses using `WriteMsg()`
4. Handle connection errors and termination

Sources: [network/tcp_server.go:14](), [network/tcp_client.go:17](), [network/tcp_server.go:99-112](), [network/tcp_client.go:104-112]()

## Configuration Examples

### Server Configuration Example

```go
server := &network.TCPServer{
    Addr:            "localhost:8888",     // Listen address
    MaxConnNum:      1000,                 // Maximum connections
    PendingWriteNum: 100,                  // Write buffer size
    LenMsgLen:       2,                    // Length field size (2 bytes)
    MinMsgLen:       1,                    // Minimum message size
    MaxMsgLen:       4096,                 // Maximum message size
    LittleEndian:    true,                 // Use little endian byte order
    NewAgent:        func(conn *network.TCPConn) network.Agent {
                        return NewGameAgent(conn)  // Custom agent creation
                     },
}
server.Start()
```

### Client Configuration Example

```go
client := &network.TCPClient{
    Addr:            "gameserver.example.com:8888", // Server address
    ConnNum:         1,                             // Number of connections
    ConnectInterval: 3 * time.Second,               // Reconnect interval
    PendingWriteNum: 100,                           // Write buffer size
    AutoReconnect:   true,                          // Enable auto reconnection
    LenMsgLen:       2,                             // Length field size (2 bytes)
    MinMsgLen:       1,                             // Minimum message size
    MaxMsgLen:       4096,                          // Maximum message size
    LittleEndian:    true,                          // Use little endian byte order
    NewAgent:        func(conn *network.TCPConn) network.Agent {
                        return NewClientAgent(conn)  // Custom agent creation
                     },
}
client.Start()
```

Sources: [network/tcp_server.go:10-27](), [network/tcp_client.go:10-28]()

---

# Page: WebSocket Components

# WebSocket Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- network/agent.go
- network/ws_client.go
- network/ws_conn.go
- network/ws_server.go

</details>



This page documents the WebSocket components in the Leaf framework, focusing on how WebSocket connections are established, managed, and used for communication between game clients and the server. For information about TCP components, see [TCP Components](#4.2). For details on message processing, see [Message Processing System](#4.4).

## Overview

The Leaf framework provides robust WebSocket support through three main components: WSServer, WSClient, and WSConn. These components leverage the gorilla/websocket package to implement WebSocket protocol handling while providing additional features like connection management, automatic reconnection, and message queue handling.

```mermaid
graph TB
    subgraph "WebSocket Components"
        WS["WebSocket Protocol"]
        WS --> WSS["WSServer"]
        WS --> WSC["WSClient"]
        WSS --> WSCONN["WSConn"]
        WSC --> WSCONN
        WSCONN --> AGENT["Agent Interface"]
    end
    
    subgraph "External Components"
        AGENT --> MP["Message Processor"]
        AGENT --> MOD["Game Modules"]
    end
```

Sources: [network/ws_server.go](), [network/ws_client.go](), [network/ws_conn.go](), [network/agent.go]()

## WebSocket Connection (WSConn)

The `WSConn` type serves as the foundation for both WebSocket server and client implementations. It wraps the gorilla/websocket connection with additional features.

### WSConn Structure and Features

```mermaid
classDiagram
    class WSConn {
        conn *websocket.Conn
        writeChan chan []byte
        maxMsgLen uint32
        closeFlag bool
        +ReadMsg() []byte, error
        +WriteMsg(...[]byte) error
        +Close()
        +Destroy()
        +LocalAddr() net.Addr
        +RemoteAddr() net.Addr
    }
```

Key features of `WSConn`:
- Thread-safe message writing with mutex protection
- Non-blocking write operations using a channel queue
- Message length validation
- Graceful connection closing
- Automatic resource cleanup

WSConn is initialized with:
- A gorilla/websocket connection
- A pending write queue size
- A maximum message length

Sources: [network/ws_conn.go:13-46]()

### Message Reading and Writing

WSConn provides two primary methods for communication:

1. **ReadMsg**: Reads a binary message from the connection
   ```go
   func (wsConn *WSConn) ReadMsg() ([]byte, error)
   ```

2. **WriteMsg**: Writes one or more binary messages to the connection
   ```go
   func (wsConn *WSConn) WriteMsg(args ...[]byte) error
   ```
   
The `WriteMsg` method includes:
- Message length validation
- Message concatenation for multiple arguments
- Non-blocking write operation using the write channel

Sources: [network/ws_conn.go:95-138]()

## WebSocket Server (WSServer)

The `WSServer` type implements a WebSocket server that listens for incoming connections, upgrades HTTP connections to WebSocket, and manages the lifecycle of these connections.

### WSServer Structure and Configuration

```mermaid
classDiagram
    class WSServer {
        Addr string
        MaxConnNum int
        PendingWriteNum int
        MaxMsgLen uint32
        HTTPTimeout time.Duration
        CertFile string
        KeyFile string
        NewAgent func(*WSConn) Agent
        ln net.Listener
        handler *WSHandler
        +Start()
        +Close()
    }
    
    class WSHandler {
        maxConnNum int
        pendingWriteNum int
        maxMsgLen uint32
        newAgent func(*WSConn) Agent
        upgrader websocket.Upgrader
        conns WebsocketConnSet
        +ServeHTTP(w http.ResponseWriter, r *http.Request)
    }
    
    WSServer --> WSHandler
```

Key configuration parameters:
- `Addr`: Address to listen on (e.g., ":8080")
- `MaxConnNum`: Maximum number of concurrent connections
- `PendingWriteNum`: Size of the write queue per connection
- `MaxMsgLen`: Maximum message length
- `HTTPTimeout`: Timeout for HTTP requests and WebSocket handshake
- `CertFile` and `KeyFile`: Optional TLS certificate and key files
- `NewAgent`: Function to create a new agent for each connection

Sources: [network/ws_server.go:13-24](), [network/ws_server.go:26-35]()

### WebSocket Server Lifecycle

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant Server as "WSServer"
    participant Handler as "WSHandler"
    participant Conn as "WSConn"
    participant Agent as "Agent"
    
    Server->>Server: Start()
    Server->>Server: Configure defaults
    Server->>Server: Listen on TCP address
    Server->>Handler: Create WSHandler
    Server->>Server: Start HTTP server
    
    Client->>Handler: HTTP Request
    Handler->>Handler: Validate request (GET method)
    Handler->>Handler: Upgrade to WebSocket
    Handler->>Handler: Check connection limits
    Handler->>Conn: Create WSConn
    Handler->>Agent: Create Agent(wsConn)
    Handler->>Agent: Run()
    
    loop Until Connection Closed
        Client->>Conn: SendMessage
        Conn->>Agent: ReadMsg()
        Agent->>Agent: Process message
        Agent->>Conn: WriteMsg()
        Conn->>Client: SendMessage
    end
    
    Client->>Conn: Close connection
    Conn->>Agent: OnClose()
    Handler->>Handler: Remove connection
```

The server's lifecycle includes:
1. Server initialization with configuration validation
2. TCP listener creation
3. Optional TLS configuration
4. HTTP server setup with WebSocket handler
5. Connection acceptance and upgrading
6. Agent creation and management for each connection
7. Connection cleanup on close

Sources: [network/ws_server.go:79-141](), [network/ws_server.go:37-77]()

### TLS Support

WSServer includes support for secure WebSocket connections (wss://) through TLS:

```go
if server.CertFile != "" || server.KeyFile != "" {
    config := &tls.Config{}
    config.NextProtos = []string{"http/1.1"}
    
    config.Certificates = make([]tls.Certificate, 1)
    config.Certificates[0], err = tls.LoadX509KeyPair(server.CertFile, server.KeyFile)
    
    ln = tls.NewListener(ln, config)
}
```

Sources: [network/ws_server.go:105-117]()

## WebSocket Client (WSClient)

The `WSClient` type implements a WebSocket client that can establish and maintain connections to a WebSocket server.

### WSClient Structure and Configuration

```mermaid
classDiagram
    class WSClient {
        Addr string
        ConnNum int
        ConnectInterval time.Duration
        PendingWriteNum int
        MaxMsgLen uint32
        HandshakeTimeout time.Duration
        AutoReconnect bool
        NewAgent func(*WSConn) Agent
        dialer websocket.Dialer
        conns WebsocketConnSet
        closeFlag bool
        +Start()
        +Close()
    }
```

Key configuration parameters:
- `Addr`: Server address to connect to (e.g., "ws://example.com:8080")
- `ConnNum`: Number of connections to maintain
- `ConnectInterval`: Interval between reconnection attempts
- `PendingWriteNum`: Size of the write queue per connection
- `MaxMsgLen`: Maximum message length
- `HandshakeTimeout`: WebSocket handshake timeout
- `AutoReconnect`: Whether to automatically reconnect
- `NewAgent`: Function to create a new agent for each connection

Sources: [network/ws_client.go:10-24]()

### WebSocket Client Lifecycle

```mermaid
sequenceDiagram
    participant Client as "WSClient"
    participant Server as "Remote WSServer"
    participant Conn as "WSConn"
    participant Agent as "Agent"
    
    Client->>Client: Start()
    Client->>Client: Initialize defaults
    
    loop For each ConnNum
        Client->>Client: dial()
        Client->>Server: WebSocket handshake
        alt Connection Success
            Server->>Client: Connection established
            Client->>Client: Store connection
            Client->>Conn: Create WSConn
            Client->>Agent: Create Agent(wsConn)
            Client->>Agent: Run()
            
            loop Until Connection Closed
                Client->>Server: SendMessage
                Server->>Client: SendMessage
                Conn->>Agent: Process messages
            end
            
            Server->>Client: Connection closed
            Client->>Client: Remove connection
            Client->>Agent: OnClose()
            
            alt AutoReconnect enabled
                Client->>Client: Wait ConnectInterval
                Client->>Client: Reconnect
            end
        else Connection Failed
            Client->>Client: Wait ConnectInterval
            Client->>Client: Retry connection
        end
    end
```

The client's lifecycle includes:
1. Client initialization with configuration validation
2. Connection establishment (up to ConnNum connections)
3. Retry mechanism for failed connections
4. Agent creation and management for each connection
5. Automatic reconnection based on the AutoReconnect flag
6. Connection cleanup on close

Sources: [network/ws_client.go:26-120]()

## Connection Management

Both WSServer and WSClient use a `WebsocketConnSet` to track active connections:

```go
type WebsocketConnSet map[*websocket.Conn]struct{}
```

This allows for efficient lookup, addition, and removal of connections.

Sources: [network/ws_conn.go:11]()

## Agent Interface

The WSServer and WSClient both use the `Agent` interface to handle connection logic:

```go
type Agent interface {
    Run()
    OnClose()
}
```

For each WebSocket connection:
1. The `Run` method is called when a connection is established
2. The `OnClose` method is called when a connection is closed

Applications implementing Leaf must provide a custom Agent implementation through the `NewAgent` function to handle connection-specific logic.

Sources: [network/agent.go:3-6]()

## Usage Pattern

The typical usage pattern for WebSocket components in a Leaf application:

1. **For Server:**
   ```go
   wsServer := &network.WSServer{
       Addr:            ":8080",
       MaxConnNum:      1000,
       PendingWriteNum: 100,
       MaxMsgLen:       4096,
       HTTPTimeout:     10 * time.Second,
       NewAgent:        func(conn *network.WSConn) network.Agent {
           return &MyAgent{conn: conn}
       },
   }
   wsServer.Start()
   ```

2. **For Client:**
   ```go
   wsClient := &network.WSClient{
       Addr:            "ws://example.com:8080",
       ConnNum:         1,
       ConnectInterval: 3 * time.Second,
       PendingWriteNum: 100,
       MaxMsgLen:       4096,
       HandshakeTimeout: 10 * time.Second,
       AutoReconnect:   true,
       NewAgent:        func(conn *network.WSConn) network.Agent {
           return &MyAgent{conn: conn}
       },
   }
   wsClient.Start()
   ```

3. **Agent Implementation:**
   ```go
   type MyAgent struct {
       conn *network.WSConn
   }
   
   func (a *MyAgent) Run() {
       for {
           data, err := a.conn.ReadMsg()
           if err != nil {
               break
           }
           // Process message
           a.conn.WriteMsg(responseData)
       }
   }
   
   func (a *MyAgent) OnClose() {
       // Cleanup
   }
   ```

## Integration with Message Processing

WebSocket components work seamlessly with the message processors (see [Message Processing System](#4.4)) to handle serialization and deserialization of messages. The Agent implementation typically uses a Processor to encode and decode messages between the raw binary format and structured data.

## Performance Considerations

- **Write Queue**: The `PendingWriteNum` parameter controls the size of the write queue per connection. If this queue fills up, the connection will be closed.
- **Message Size**: The `MaxMsgLen` parameter limits the maximum size of a message to prevent memory exhaustion attacks.
- **Connection Limits**: The `MaxConnNum` parameter in WSServer limits the number of concurrent connections to prevent resource exhaustion.
- **Reconnection**: The `AutoReconnect` and `ConnectInterval` parameters in WSClient control the reconnection behavior for robust client connections.

---

# Page: Message Processing System

# Message Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- network/json/json.go
- network/processor.go
- network/protobuf/protobuf.go

</details>



## Overview

The Message Processing System is a core component of the Leaf framework's network layer that handles the serialization, deserialization, and routing of messages between clients and the game server. This system enables communication using well-defined message formats and provides a mechanism to direct messages to appropriate handlers within the server.

This document describes the architecture and components of the message processing system, including the Processor interface, specific processor implementations (JSON and Protobuf), and how messages are registered, marshalled, and routed within the framework. For information about network connections, see [TCP Components](#4.2) and [WebSocket Components](#4.3).

## Processor Interface

At the heart of the message processing system is the `Processor` interface, which defines the contract that all message processors must implement:

```go
type Processor interface {
    // Routes messages to appropriate handlers
    Route(msg interface{}, userData interface{}) error
    
    // Converts raw bytes into message objects
    Unmarshal(data []byte) (interface{}, error)
    
    // Converts message objects into raw bytes
    Marshal(msg interface{}) ([][]byte, error)
}
```

All methods must be goroutine-safe, meaning they can be safely called concurrently from multiple goroutines.

Sources: [network/processor.go:3-10]()

## Message Processing Flow

The message processing system follows a consistent flow for both incoming and outgoing messages:

```mermaid
flowchart TD
    subgraph "Client-Server Communication"
        Client["Client"]
        Server["Server"]
        
        Client <-->|"Raw Network Data"| Server
    end
    
    subgraph "Server Message Processing"
        Server -->|"1. Receive Data"| RawData["Raw Bytes"]
        RawData -->|"2. Unmarshal"| Processor["Processor (JSON/Protobuf)"]
        Processor -->|"3. Create Message Object"| MsgObj["Message Object"]
        MsgObj -->|"4. Route Message"| Router["Message Router"]
        Router -->|"5. Dispatch"| Handler["Message Handler"]
        
        Handler -->|"6. Process Business Logic"| Response["Response Message"]
        Response -->|"7. Marshal"| Processor
        Processor -->|"8. Create Raw Bytes"| OutData["Raw Bytes"]
        OutData -->|"9. Send Data"| Server
    end
```

Sources: [network/processor.go:3-10](), [network/json/json.go:96-173](), [network/protobuf/protobuf.go:101-179]()

## Message Format

When using TCP protocol, messages follow a specific format in the network:

```mermaid
graph TD
    subgraph "Message Structure"
        A["Message Length (2 bytes)"] --> B["Message Data (Variable Length)"]
    end
```

The message length indicates the size of the message data in bytes. The message data itself is encoded according to the chosen processor (JSON or Protobuf).

### JSON Message Format

For JSON processors, the message data is structured as a JSON object with a single property, where:
- The property name is the message ID (message struct name)
- The property value is the actual message content

Example:
```json
{
    "Hello": {
        "Name": "leaf"
    }
}
```

### Protobuf Message Format

For Protobuf processors, the message data is structured as:
```
-------------------------
| message ID | protobuf message |
-------------------------
```

Where:
- message ID is a 2-byte identifier (uint16)
- protobuf message is the Protocol Buffer encoded message data

Sources: [TUTORIAL_EN.md:193-205](), [TUTORIAL_ZH.md:193-205](), [network/protobuf/protobuf.go:14-16]()

## Processor Implementations

Leaf provides two built-in processor implementations:

```mermaid
classDiagram
    class Processor {
        <<interface>>
        +Route(msg interface{}, userData interface{}) error
        +Unmarshal(data []byte) (interface{}, error)
        +Marshal(msg interface{}) ([][]byte, error)
    }
    
    class JSONProcessor {
        -msgInfo map[string]*MsgInfo
        +NewProcessor() *Processor
        +Register(msg interface{}) string
        +SetRouter(msg interface{}, msgRouter *chanrpc.Server)
        +SetHandler(msg interface{}, msgHandler MsgHandler)
        +SetRawHandler(msgID string, msgRawHandler MsgHandler)
    }
    
    class ProtobufProcessor {
        -littleEndian bool
        -msgInfo []*MsgInfo
        -msgID map[reflect.Type]uint16
        +NewProcessor() *Processor
        +Register(msg proto.Message) uint16
        +SetRouter(msg proto.Message, msgRouter *chanrpc.Server)
        +SetHandler(msg proto.Message, msgHandler MsgHandler)
        +SetRawHandler(id uint16, msgRawHandler MsgHandler)
        +SetByteOrder(littleEndian bool)
    }
    
    Processor <|.. JSONProcessor
    Processor <|.. ProtobufProcessor
```

Sources: [network/json/json.go:12-34](), [network/protobuf/protobuf.go:17-42]()

### JSON Processor

The JSON Processor handles messages encoded in JSON format. It maintains a map of message information indexed by message ID (the name of the message struct).

Key components:
- `MsgInfo`: Contains information about registered messages (type, router, handlers)
- `MsgHandler`: Function type for message handlers
- `MsgRaw`: Structure for raw message data before processing

Key methods:
- `Register`: Registers a message type with the processor
- `SetRouter`: Associates a message type with a chanrpc server for routing
- `SetHandler`: Sets a direct handler function for a message type
- `SetRawHandler`: Sets a handler for processing raw message data

Sources: [network/json/json.go:12-94]()

### Protobuf Processor

The Protobuf Processor handles messages encoded using Protocol Buffers. It maintains an array of message information and a map of message IDs indexed by message type.

Key components (similar to JSON Processor):
- `MsgInfo`: Contains information about registered messages
- `MsgHandler`: Function type for message handlers
- `MsgRaw`: Structure for raw message data

Notable differences:
- Uses numeric IDs instead of string IDs for messages
- Has configuration for byte order (little endian vs big endian)
- Specifically requires protobuf.Message types

Sources: [network/protobuf/protobuf.go:17-99]()

## Message Registration and Routing

### Registration Process

Before a message can be processed, it must be registered with the processor:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Proc as "Processor"
    participant Router as "ChanRPC Router"
    
    App->>Proc: Register(msgType)
    Note over Proc: Stores message type information
    
    App->>Proc: SetRouter(msgType, router)
    Proc->>Router: Associate message with router
    
    App->>Proc: SetHandler(msgType, handler)
    Note over Proc: Associate message with direct handler
```

Example (JSON):
```go
// Create a processor
var Processor = json.NewProcessor()

// Register a message
Processor.Register(&Hello{})

// Set router for the message
Processor.SetRouter(&Hello{}, game.ChanRPC)
```

Sources: [TUTORIAL_EN.md:122-157](), [network/json/json.go:36-94](), [network/protobuf/protobuf.go:49-99]()

### Message Routing

When a message is received and unmarshalled, it's routed to the appropriate handler:

```mermaid
flowchart TD
    Message["Message Object"] --> Route["Processor.Route()"]
    
    Route --> IsRaw{"Is Raw Message?"}
    
    IsRaw -->|"Yes"| RawHandler["Raw Message Handler"]
    IsRaw -->|"No"| DirectHandler{"Has Direct Handler?"}
    
    DirectHandler -->|"Yes"| Handler["Message Handler"]
    DirectHandler -->|"No"| RouterCheck{"Has Router?"}
    
    RouterCheck -->|"Yes"| ChanRPC["ChanRPC Router"]
    RouterCheck -->|"No"| End["End (No Handler)"]
    
    RawHandler --> End
    Handler --> End
    ChanRPC --> End
```

The routing process supports three types of handlers:
1. Raw handlers - Process raw message data
2. Direct handlers - Handle messages directly with a callback function
3. ChanRPC routers - Route messages to modules via the chanrpc system

Sources: [network/json/json.go:96-127](), [network/protobuf/protobuf.go:101-129]()

## Marshal and Unmarshal Process

### Unmarshaling (Deserialization)

The unmarshaling process converts raw bytes into message objects:

```mermaid
flowchart TD
    RawData["Raw Bytes"] --> Unmarshal["Processor.Unmarshal()"]
    
    subgraph "JSON Processor"
        Unmarshal -->|"JSON Processor"| ParseJSON["Parse JSON to map"]
        ParseJSON --> ExtractMsgID["Extract Message ID"]
        ExtractMsgID --> FindHandler["Find Message Info"]
        FindHandler --> CreateMsg["Create Message Object"]
        CreateMsg --> UnmarshalData["Unmarshal Data to Object"]
    end
    
    subgraph "Protobuf Processor"
        Unmarshal -->|"Protobuf Processor"| ExtractID["Extract 2-byte ID"]
        ExtractID --> FindInfo["Find Message Info"]
        FindInfo --> CreateProtoMsg["Create Protobuf Message"]
        CreateProtoMsg --> UnmarshalProto["Unmarshal Protobuf Data"]
    end
    
    UnmarshalData --> MsgObject["Message Object"]
    UnmarshalProto --> MsgObject
```

Sources: [network/json/json.go:129-156](), [network/protobuf/protobuf.go:131-156]()

### Marshaling (Serialization)

The marshaling process converts message objects into raw bytes:

```mermaid
flowchart TD
    MsgObject["Message Object"] --> Marshal["Processor.Marshal()"]
    
    subgraph "JSON Processor"
        Marshal -->|"JSON Processor"| GetMsgID["Get Message ID (Type Name)"]
        GetMsgID --> CreateMap["Create Map with ID as Key"]
        CreateMap --> MarshalJSON["Marshal to JSON"]
    end
    
    subgraph "Protobuf Processor"
        Marshal -->|"Protobuf Processor"| GetID["Get Message ID (Numeric)"]
        GetID --> CreateIDBytes["Create ID Bytes"]
        CreateIDBytes --> MarshalProto["Marshal Message to Protobuf"]
        MarshalProto --> CombineData["Combine ID and Data"]
    end
    
    MarshalJSON --> RawBytes["Raw Bytes"]
    CombineData --> RawBytes
```

Sources: [network/json/json.go:158-173](), [network/protobuf/protobuf.go:158-179]()

## Usage Example

The following example demonstrates how to use the message processing system:

1. Define a message structure:
```go
// Define a message structure
type Hello struct {
    Name string
}
```

2. Create and configure a processor:
```go
// Create a JSON processor
var Processor = json.NewProcessor()

// Register the message
Processor.Register(&Hello{})

// Set router to game module
Processor.SetRouter(&Hello{}, game.ChanRPC)
```

3. Implement a handler in the game module:
```go
// Register message handler
skeleton.RegisterChanRPC(reflect.TypeOf(&msg.Hello{}), handleHello)

// Handle the message
func handleHello(args []interface{}) {
    // Get the message
    m := args[0].(*msg.Hello)
    // Get the client agent
    a := args[1].(gate.Agent)
    
    // Process the message
    log.Debug("hello %v", m.Name)
    
    // Send a response
    a.WriteMsg(&msg.Hello{
        Name: "server",
    })
}
```

Sources: [TUTORIAL_EN.md:133-194](), [TUTORIAL_ZH.md:126-188]()

## Security and Performance Considerations

When using the message processing system, consider the following:

1. **Message Registration**: Register messages during initialization, as registration is not thread-safe.

2. **Message Size**: Be mindful of message size, especially when using TCP with a 2-byte length prefix, limiting individual messages to 65,535 bytes.

3. **Message Validation**: Always validate incoming messages as they could be malformed or malicious.

4. **Processor Selection**: Choose the appropriate processor based on your requirements:
   - JSON: Human-readable, easier to debug, larger message size
   - Protobuf: More efficient, smaller message size, requires schema definition

5. **Handler Performance**: Message handlers should be efficient as they can impact overall server performance.

Sources: [network/json/json.go:36-37](), [network/protobuf/protobuf.go:44-45]()

## Conclusion

The Message Processing System in Leaf provides a flexible and efficient way to handle communication between clients and servers. By supporting both JSON and Protocol Buffers, it offers options for different use cases, whether prioritizing readability or performance. The system's modular design allows for easy extension and customization while maintaining a consistent interface across different message formats.

---

# Page: Processor Interface

# Processor Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- network/json/json.go
- network/processor.go
- network/protobuf/protobuf.go

</details>



## Purpose and Scope

The Processor Interface is a core component of Leaf's message processing system within the network layer. It defines a contract for encoding and decoding network messages and routing them to appropriate handlers. This page covers the interface definition, its role in the architecture, and how different implementations handle message processing. 

For detailed information about specific processor implementations, see [JSON Processor](#4.4.2) and [Protobuf Processor](#4.4.3).

Sources: [network/processor.go:1-10]()

## Interface Definition

The Processor interface is defined in the `network` package and consists of three essential methods that all processor implementations must provide:

```go
type Processor interface {
    // must goroutine safe
    Route(msg interface{}, userData interface{}) error
    // must goroutine safe
    Unmarshal(data []byte) (interface{}, error)
    // must goroutine safe
    Marshal(msg interface{}) ([][]byte, error)
}
```

Each method serves a specific purpose:

1. **Unmarshal**: Converts raw network bytes into structured message objects that can be processed by the application
2. **Route**: Directs decoded messages to the appropriate handler or module based on message type or ID
3. **Marshal**: Transforms structured message objects into byte slices ready for network transmission

All methods must be goroutine-safe to support concurrent processing of messages.

Sources: [network/processor.go:3-10]()

## Role in the Architecture

The Processor interface sits at a critical junction in the message handling pipeline of the Leaf framework.

```mermaid
flowchart TD
    Client["Game Client"] <--> Network["Network Connection"]
    
    subgraph "Leaf Framework"
        Network <--> Agent["Agent (Gate Module)"]
        Agent -->|"Raw bytes"| Process["Processor.Unmarshal()"]
        Process -->|"Structured message"| Route["Processor.Route()"]
        Route -->|"Handler invocation"| Handler["Message Handlers"]
        
        Application["Application Code"] -->|"Creates message"| Marshal["Processor.Marshal()"]
        Marshal -->|"Encoded bytes"| Agent1["Agent (for sending)"]
        Agent1 --> Network1["Network Connection"]
    end
```

Title: Message Processing Flow Through Processor Interface

Sources: [network/processor.go:1-10](), [network/json/json.go:96-173](), [network/protobuf/protobuf.go:101-179]()

## Processor Components

Typical implementations of the Processor interface include several common components to manage message registration, routing, and handling.

```mermaid
classDiagram
    class "Processor Interface" {
        <<interface>>
        Route(msg, userData) error
        Unmarshal(data) (interface{}, error)
        Marshal(msg) ([][]byte, error)
    }
    
    class "Concrete Processor" {
        msgInfo map
        Register(msg)
        SetRouter(msg, router)
        SetHandler(msg, handler)
        SetRawHandler(id, handler)
    }
    
    class "MsgInfo" {
        msgType
        msgRouter
        msgHandler
        msgRawHandler
    }
    
    class "MsgHandler" {
        <<function>>
        func([]interface{})
    }
    
    "Processor Interface" <|-- "Concrete Processor" : implements
    "Concrete Processor" *-- "MsgInfo" : contains
    "MsgInfo" --> "MsgHandler" : references
```

Title: Common Processor Implementation Structure

Sources: [network/json/json.go:12-28](), [network/protobuf/protobuf.go:17-30]()

## Message Registration and Routing

Processor implementations maintain information about message types through a registration system. Each message type is assigned an identifier (either string-based or numeric) and associated with handlers and routers.

### Registration Process

```mermaid
sequenceDiagram
    participant App as Application
    participant Processor as Message Processor
    participant Router as ChanRPC Router
    
    App->>Processor: Register(messageType)
    Note over Processor: Store message type info
    
    App->>Processor: SetRouter(messageType, router)
    Processor->>Processor: Associate message with router
    
    App->>Processor: SetHandler(messageType, handler)
    Processor->>Processor: Associate message with handler
```

Title: Message Registration Process

Sources: [network/json/json.go:36-94](), [network/protobuf/protobuf.go:49-99]()

### Message Processing Flow

```mermaid
sequenceDiagram
    participant Client as Game Client
    participant Network as Network Connection
    participant Processor as Message Processor
    participant Handler as Message Handler
    participant Module as Game Module
    
    Client->>Network: Send data
    Network->>Processor: Raw data bytes
    
    Processor->>Processor: Unmarshal(data)
    Note over Processor: Decode data to message object
    
    Processor->>Processor: Route(msg, userData)
    
    alt Direct Handler
        Processor->>Handler: Invoke msgHandler
    else ChanRPC Router
        Processor->>Module: Go(msgType, msg, userData)
    else Raw Handler
        Processor->>Handler: Invoke msgRawHandler
    end
    
    Module-->>Network: Response message
    Network-->>Client: Send response
```

Title: Message Processing Flow

Sources: [network/json/json.go:96-156](), [network/protobuf/protobuf.go:101-156]()

## Available Implementations

The Leaf framework provides two standard processor implementations:

| Processor | Identifier Type | Message Format | Package |
|-----------|----------------|----------------|---------|
| JSON      | String (type name) | JSON objects with type as key | network/json |
| Protobuf  | Numeric (uint16) | Binary with 2-byte ID prefix | network/protobuf |

### Key Differences

1. **Message Identification**:
   - JSON: Uses the message struct name as the identifier
   - Protobuf: Uses a numeric ID assigned during registration

2. **Message Format**:
   - JSON: `{"MessageName": {"field1": value1, "field2": value2, ...}}`
   - Protobuf: `[2-byte ID][serialized protobuf data]`

3. **Performance**:
   - Protobuf typically offers better performance and smaller message size
   - JSON provides better human readability and easier debugging

Sources: [network/json/json.go:1-173](), [network/protobuf/protobuf.go:1-187]()

## Implementation Details

Both processor implementations follow a similar pattern but with format-specific differences:

### Message Information Storage

```mermaid
flowchart LR
    subgraph "JSON Processor"
        JSONProc["Processor"] --> JSONMap["msgInfo map[string]*MsgInfo"]
        JSONMap --> JSONInfo["MsgInfo"]
    end
    
    subgraph "Protobuf Processor"
        PBProc["Processor"] --> PBSlice["msgInfo []*MsgInfo"]
        PBProc --> PBMap["msgID map[reflect.Type]uint16"]
        PBSlice --> PBInfo["MsgInfo"]
    end
    
    JSONInfo --> H1["msgType\nmsgRouter\nmsgHandler\nmsgRawHandler"]
    PBInfo --> H2["msgType\nmsgRouter\nmsgHandler\nmsgRawHandler"]
```

Title: Message Information Storage in Processor Implementations

Sources: [network/json/json.go:12-21](), [network/protobuf/protobuf.go:17-28]()

### Handler Types

Both processors support three types of message handling mechanisms:

1. **Direct Handler**: A function directly invoked when a message is received
2. **Router**: A `chanrpc.Server` that routes messages to modules
3. **Raw Handler**: A function for handling raw message data before standard processing

Sources: [network/json/json.go:96-127](), [network/protobuf/protobuf.go:101-129]()

## Usage Example

To use a processor in your Leaf application:

1. Create a new processor instance
2. Register your message types
3. Set up handlers and/or routers for each message type
4. Connect the processor to your network components

For JSON:
```go
// Create processor
jsonProcessor := json.NewProcessor()

// Register message type
jsonProcessor.Register(&MyMessage{})

// Set router or handler
jsonProcessor.SetRouter(&MyMessage{}, myModule.ChanRPC)
jsonProcessor.SetHandler(&MyMessage{}, func(args []interface{}) {
    // Handle message
})
```

For Protobuf:
```go
// Create processor
pbProcessor := protobuf.NewProcessor()

// Register message type
msgID := pbProcessor.Register(&pb.MyMessage{})

// Set router or handler
pbProcessor.SetRouter(&pb.MyMessage{}, myModule.ChanRPC)
pbProcessor.SetHandler(&pb.MyMessage{}, func(args []interface{}) {
    // Handle message
})
```

Sources: [network/json/json.go:30-94](), [network/protobuf/protobuf.go:37-99]()

## Best Practices

1. **Thread Safety**: 
   - The processor interface methods must be goroutine-safe
   - Avoid modifying registration information after initialization

2. **Message Design**:
   - Create clear message type definitions
   - Use appropriate field types based on your chosen processor
   - Consider performance implications when choosing between JSON and Protobuf

3. **Handler Implementation**:
   - Keep handlers focused on a single responsibility
   - Use the appropriate handler type based on your needs
   - For complex logic, prefer router-based handlers to direct handlers

Sources: [network/processor.go:3-10](), [network/json/json.go:36-94](), [network/protobuf/protobuf.go:44-99]()

## Summary

The Processor interface is a critical component in Leaf's network layer that provides a standardized way to handle message serialization and routing. The framework provides two implementations (JSON and Protobuf) that offer different tradeoffs in terms of performance, human readability, and ease of use. Understanding the Processor interface is essential for building effective network communication in Leaf applications.

---

# Page: JSON Processor

# JSON Processor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- network/json/json.go
- network/processor.go
- network/protobuf/protobuf.go

</details>



## Purpose and Scope

This document describes the JSON Processor component of Leaf Framework's message processing system. The JSON Processor is responsible for serializing and deserializing JSON messages, handling message routing, and managing message handlers. For information about other message processors like the Protobuf Processor, see [Protobuf Processor](#4.4.3).

Sources: [network/json/json.go:1-10]()

## Architecture Overview

The JSON Processor implements the core `Processor` interface defined in the Network Layer, providing JSON-specific message handling capabilities. It registers, routes, marshals, and unmarshals messages in JSON format.

```mermaid
flowchart TB
    subgraph "Network Layer"
        NetworkConn["Network Connection"]
        ProcessorInterface["Processor Interface"]
        
        subgraph "Message Processors"
            JsonProcessor["JSON Processor"]
            ProtobufProcessor["Protobuf Processor"]
        end
    end
    
    NetworkConn --> ProcessorInterface
    ProcessorInterface --> JsonProcessor
    ProcessorInterface --> ProtobufProcessor
    
    JsonProcessor --> |"Implements"| ProcessorInterface
```

Sources: [network/processor.go:1-10](), [network/json/json.go:1-173]()

## Core Components

The JSON Processor consists of several key structures that work together to process JSON messages:

```mermaid
classDiagram
    class Processor {
        msgInfo map[string]*MsgInfo
        +NewProcessor()
        +Register(msg interface{}) string
        +SetRouter(msg interface{}, msgRouter *chanrpc.Server)
        +SetHandler(msg interface{}, msgHandler MsgHandler)
        +SetRawHandler(msgID string, msgRawHandler MsgHandler)
        +Route(msg interface{}, userData interface{}) error
        +Unmarshal(data []byte) (interface{}, error)
        +Marshal(msg interface{}) ([][]byte, error)
    }
    
    class MsgInfo {
        msgType reflect.Type
        msgRouter *chanrpc.Server
        msgHandler MsgHandler
        msgRawHandler MsgHandler
    }
    
    class MsgRaw {
        msgID string
        msgRawData json.RawMessage
    }
    
    class MsgHandler {
        <<function>>
        func([]interface{})
    }
    
    Processor --> "many" MsgInfo : contains
    MsgInfo --> MsgHandler : uses
```

### Key Structures

| Structure | Description |
|-----------|-------------|
| `Processor` | The main processor structure that manages message information and processing |
| `MsgInfo` | Stores information about registered message types, including type, router, and handlers |
| `MsgHandler` | Function type for message handlers |
| `MsgRaw` | Structure for handling raw JSON messages |

Sources: [network/json/json.go:12-28]()

## Message Registration and Routing

### Registration Process

Before messages can be processed, they must be registered with the JSON Processor. The registration process involves:

1. Creating a message type (struct) with a proper name
2. Registering the message type with the processor
3. Optionally setting up handlers and routers for the message

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Processor as "JSON Processor"
    participant MsgInfo as "MsgInfo"
    
    App->>Processor: "NewProcessor()"
    Note over Processor: Creates processor
    
    App->>Processor: "Register(msgStruct)"
    Processor->>Processor: "Extract msgID from struct name"
    Processor->>MsgInfo: "Create new MsgInfo"
    Processor->>Processor: "Store MsgInfo in msgInfo map"
    Processor-->>App: "Return msgID"
    
    App->>Processor: "SetRouter(msgStruct, router)"
    Processor->>Processor: "Extract msgID from struct name"
    Processor->>Processor: "Find MsgInfo for msgID"
    Processor->>MsgInfo: "Set msgRouter"
    
    App->>Processor: "SetHandler(msgStruct, handler)"
    Processor->>Processor: "Extract msgID from struct name"
    Processor->>Processor: "Find MsgInfo for msgID"
    Processor->>MsgInfo: "Set msgHandler"
```

Sources: [network/json/json.go:30-94]()

## Message Processing Flow

When a message is received or sent, the JSON Processor handles the serialization/deserialization process:

```mermaid
flowchart TB
    subgraph "Incoming Message Flow"
        direction TB
        RawData["Raw JSON Data"] --> Unmarshal["Processor.Unmarshal()"]
        Unmarshal --> JsonMap["JSON Map with msgID"]
        JsonMap --> MsgObject["Message Object"]
        MsgObject --> Route["Processor.Route()"]
        Route --> Handler["Message Handler/Router"]
    end
    
    subgraph "Outgoing Message Flow"
        direction TB
        MsgStruct["Message Struct"] --> Marshal["Processor.Marshal()"]
        Marshal --> JsonBytes["JSON Bytes with msgID wrapper"]
        JsonBytes --> Network["Network Layer"]
    end
```

Sources: [network/json/json.go:97-173]()

## Core Functionality

### Unmarshaling (Receiving Messages)

The unmarshaling process converts raw JSON data to message structures:

1. JSON data is decoded into a map with message ID as the key
2. The processor finds the registered message type for the ID
3. If a raw handler exists, the raw data is returned
4. Otherwise, the data is unmarshaled into the appropriate message struct

The expected JSON format is:

```json
{
  "MessageName": {
    "field1": "value1",
    "field2": "value2"
  }
}
```

Where `"MessageName"` is the registered message ID (struct name).

Sources: [network/json/json.go:130-156]()

### Marshaling (Sending Messages)

The marshaling process converts message structures to JSON data:

1. The processor extracts the message ID from the struct name
2. The message is wrapped in a map with the message ID as the key
3. The map is marshaled to JSON

Sources: [network/json/json.go:159-173]()

### Message Routing

After a message is unmarshaled, it can be routed to the appropriate handler:

1. For raw messages, the raw handler is called if it exists
2. For regular messages, the handler is called if it exists
3. If a router is set, the message is sent to the router

Sources: [network/json/json.go:97-127]()

## Usage Examples

### Creating and Configuring a JSON Processor

```go
// Create a new JSON processor
jsonProcessor := json.NewProcessor()

// Define a message structure
type HelloMsg struct {
    Content string
}

// Register the message
msgID := jsonProcessor.Register(&HelloMsg{})

// Set a handler for the message
jsonProcessor.SetHandler(&HelloMsg{}, func(args []interface{}) {
    msg := args[0].(*HelloMsg)
    userData := args[1]
    // Process message...
})

// Or set a router for the message
jsonProcessor.SetRouter(&HelloMsg{}, chanRPCServer)
```

### Processing Messages

```go
// Unmarshal incoming data
data := []byte(`{"HelloMsg":{"Content":"Hello, world!"}}`)
msg, err := jsonProcessor.Unmarshal(data)
if err != nil {
    // Handle error
}

// Route the message
err = jsonProcessor.Route(msg, userData)
if err != nil {
    // Handle error
}

// Marshal a message for sending
outMsg := &HelloMsg{Content: "Response"}
bytes, err := jsonProcessor.Marshal(outMsg)
if err != nil {
    // Handle error
}
```

## Best Practices and Considerations

1. **Thread Safety**: All public methods of the JSON Processor are designed to be goroutine-safe, allowing concurrent access from multiple goroutines.

2. **Message Naming**: Message types must have proper names, as the struct name is used as the message ID.

3. **Modification Safety**: Avoid modifying the processor (registering new messages, setting handlers/routers) after it's in use for routing or marshaling.

4. **Performance**: JSON processing can be less efficient than binary formats like Protobuf for high-performance applications. Consider your performance requirements when choosing a message format.

5. **Memory Usage**: Be aware that the JSON format tends to use more memory than binary formats due to its text-based nature.

Sources: [network/json/json.go:1-173]()

## Integration with Leaf Framework

The JSON Processor is designed to integrate with other Leaf Framework components:

1. **Network Layer**: The processor implements the `Processor` interface required by the network layer.
2. **Channel RPC**: Message handlers can interact with the Channel RPC system for inter-module communication.
3. **Gate Module**: The JSON Processor can be used in conjunction with the Gate module to process client messages.

Sources: [network/processor.go:1-10](), [network/json/json.go:7-8]()

## Message Format Specification

The JSON Processor expects a specific message format for unmarshaling:

```
{
  "MessageType": {
    // message fields
  }
}
```

And produces the same format when marshaling. This wrapper format allows the processor to identify the message type without additional metadata.

Sources: [network/json/json.go:130-156](), [network/json/json.go:159-173]()

---

# Page: Protobuf Processor

# Protobuf Processor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- network/json/json.go
- network/processor.go
- network/protobuf/protobuf.go

</details>



## Introduction

The Protobuf Processor is a message processing component in the Leaf framework that handles Protocol Buffer (protobuf) message serialization, deserialization, and routing. It implements the Processor interface defined in the network package, providing an efficient binary encoding mechanism for network messages.

For information about the general Processor interface, see [Processor Interface](#4.4.1). For the JSON-based alternative, see [JSON Processor](#4.4.2).

Sources: [network/protobuf/protobuf.go:1-187]()

## Structure and Components

The Protobuf Processor consists of several key components that work together to handle message processing:

```mermaid
classDiagram
    class Processor {
        littleEndian bool
        msgInfo []*MsgInfo
        msgID map[reflect.Type]uint16
        NewProcessor()
        SetByteOrder(littleEndian bool)
        Register(msg proto.Message) uint16
        SetRouter(msg proto.Message, msgRouter *chanrpc.Server)
        SetHandler(msg proto.Message, msgHandler MsgHandler)
        SetRawHandler(id uint16, msgRawHandler MsgHandler)
        Route(msg interface{}, userData interface{}) error
        Unmarshal(data []byte) (interface{}, error)
        Marshal(msg interface{}) ([][]byte, error)
        Range(f func(id uint16, t reflect.Type))
    }
    
    class MsgInfo {
        msgType reflect.Type
        msgRouter *chanrpc.Server
        msgHandler MsgHandler
        msgRawHandler MsgHandler
    }
    
    class MsgRaw {
        msgID uint16
        msgRawData []byte
    }
    
    class MsgHandler {
        <<typedef>>
        func([]interface{})
    }
    
    Processor --> "*" MsgInfo : contains
    Processor --> MsgRaw : processes
    MsgInfo --> MsgHandler : uses
```

**Main Components:**
- **Processor**: The main structure responsible for message registration, routing, marshaling, and unmarshaling.
- **MsgInfo**: Stores metadata about registered message types including handlers and routers.
- **MsgRaw**: Represents a raw binary message with an ID.
- **MsgHandler**: A function type for handling processed messages.

Sources: [network/protobuf/protobuf.go:17-35]()

## Message Format

Protobuf messages in the Leaf framework follow a specific binary format:

```mermaid
graph TD
    subgraph "Message Structure"
        A["Message ID (2 bytes)"] --> B["Protobuf Message Data"]
    end
```

- **Message ID**: A 2-byte identifier that maps to a specific message type
- **Protobuf Message Data**: The serialized Protocol Buffer message

The byte order (little-endian or big-endian) for the message ID can be configured using the `SetByteOrder` method.

Sources: [network/protobuf/protobuf.go:14-16](), [network/protobuf/protobuf.go:45-47]()

## Registration and Configuration

Before using the Protobuf Processor, you need to register message types and optionally configure handlers and routers.

### Creating a Processor

```go
processor := protobuf.NewProcessor()
```

### Message Registration

Each Protocol Buffer message type must be registered with the processor to assign it a unique ID:

```go
messageID := processor.Register(&MyProtobufMessage{})
```

### Handler Configuration

There are three ways to handle messages:

1. **Router**: Route the message to a ChanRPC server
   ```go
   processor.SetRouter(&MyProtobufMessage{}, chanRPCServer)
   ```

2. **Handler Function**: Process the message with a custom handler function
   ```go
   processor.SetHandler(&MyProtobufMessage{}, myHandlerFunc)
   ```

3. **Raw Handler**: Process raw binary messages without unmarshaling
   ```go
   processor.SetRawHandler(messageID, myRawHandlerFunc)
   ```

Sources: [network/protobuf/protobuf.go:37-99]()

## Message Processing Flow

The Protobuf Processor handles messages in the following sequence:

```mermaid
flowchart TD
    subgraph "Unmarshal (Inbound)"
        A["Binary Data"] --> B["Extract Message ID"]
        B --> C{"Raw Handler?"}
        C -->|"Yes"| D["Return as MsgRaw"]
        C -->|"No"| E["Unmarshal Protobuf Data"]
        E --> F["Return Message Object"]
    end
    
    subgraph "Route (Processing)"
        G["Message Object"] --> H{"Is MsgRaw?"}
        H -->|"Yes"| I["Call Raw Handler"]
        H -->|"No"| J["Get Message Type/ID"]
        J --> K{"Handler Exists?"}
        K -->|"Yes"| L["Call Handler"]
        J --> M{"Router Exists?"}
        M -->|"Yes"| N["Call Router.Go()"]
    end
    
    subgraph "Marshal (Outbound)"
        O["Message Object"] --> P["Get Message ID"]
        P --> Q["Generate ID Bytes"]
        Q --> R["Marshal Message to Protobuf"]
        R --> S["Return ID + Data"]
    end
```

Sources: [network/protobuf/protobuf.go:101-186]()

## API Reference

### Core Methods

| Method | Description | Thread-Safety |
|--------|-------------|---------------|
| `NewProcessor()` | Creates a new Protobuf Processor | N/A |
| `SetByteOrder(littleEndian bool)` | Sets the byte order for message IDs | Not thread-safe |
| `Register(msg proto.Message) uint16` | Registers a message type and returns its ID | Not thread-safe |
| `SetRouter(msg proto.Message, msgRouter *chanrpc.Server)` | Sets a ChanRPC router for a message type | Not thread-safe |
| `SetHandler(msg proto.Message, msgHandler MsgHandler)` | Sets a handler function for a message type | Not thread-safe |
| `SetRawHandler(id uint16, msgRawHandler MsgHandler)` | Sets a raw handler for a message ID | Not thread-safe |
| `Route(msg interface{}, userData interface{}) error` | Routes a message to its handler | Thread-safe |
| `Unmarshal(data []byte) (interface{}, error)` | Deserializes binary data to a message | Thread-safe |
| `Marshal(msg interface{}) ([][]byte, error)` | Serializes a message to binary data | Thread-safe |
| `Range(f func(id uint16, t reflect.Type))` | Iterates over all registered message types | Thread-safe |

Sources: [network/protobuf/protobuf.go:37-186]()

## Integration with Network Layer

The Protobuf Processor implements the Processor interface defined in `network/processor.go`, allowing it to be used with the network components of the Leaf framework:

```mermaid
flowchart TB
    subgraph "Network Layer"
        A["TCP/WebSocket Connection"]
        B["Agent"]
    end
    
    subgraph "Processor Interface"
        C["Route()"]
        D["Unmarshal()"]
        E["Marshal()"]
    end
    
    subgraph "Protobuf Processor"
        F["protobuf.Processor"]
    end
    
    A --> B
    B -->|"Read Data"| D
    D -->|"Message Object"| C
    C -->|"Handler/Router"| G["Message Handling Logic"]
    B -->|"Write Message"| E
    F -.->|"implements"| C
    F -.->|"implements"| D
    F -.->|"implements"| E
```

Sources: [network/processor.go:3-10](), [network/protobuf/protobuf.go:101-179]()

## Implementation Details

### Message Registration and Lookup

The Processor maintains two data structures for message management:
- `msgInfo`: A slice of `MsgInfo` structures, indexed by message ID
- `msgID`: A map from message type to message ID for quick lookup

When a message is registered, it's assigned an auto-incremented ID (the index in the `msgInfo` slice), and this mapping is stored in the `msgID` map.

Sources: [network/protobuf/protobuf.go:17-21](), [network/protobuf/protobuf.go:50-68]()

### Message Unmarshaling

During unmarshaling, the Processor:
1. Extracts the 2-byte message ID from the beginning of the data
2. Looks up the corresponding `MsgInfo` for that ID
3. If a raw handler is registered, returns a `MsgRaw` structure
4. Otherwise, creates a new instance of the message type and unmarshals the data into it

Sources: [network/protobuf/protobuf.go:132-156]()

### Message Marshaling

During marshaling, the Processor:
1. Looks up the message ID for the given message type
2. Creates a 2-byte ID header with the appropriate byte order
3. Marshals the message data using Protocol Buffers
4. Returns the ID header and message data as separate byte slices

Sources: [network/protobuf/protobuf.go:159-179]()

## Usage Considerations

### Performance

Protocol Buffers offer several advantages compared to JSON:
- Smaller message size
- Faster serialization and deserialization
- Strongly typed messages

### Limitations

- Requires message schema definition (`.proto` files)
- Less human-readable binary format
- Message types must be registered before use

### Thread Safety

Most configuration methods are not thread-safe and should only be called during initialization:
- `SetByteOrder`
- `Register`
- `SetRouter`
- `SetHandler`
- `SetRawHandler`

The operational methods are thread-safe and can be called from any goroutine:
- `Route`
- `Unmarshal`
- `Marshal`
- `Range`

Sources: [network/protobuf/protobuf.go:44-99](), [network/protobuf/protobuf.go:101-186]()

## Related Components

The Protobuf Processor is part of Leaf's network message processing system and works alongside other components:

| Component | Relationship |
|-----------|--------------|
| [Processor Interface](#4.4.1) | Interface implemented by the Protobuf Processor |
| [JSON Processor](#4.4.2) | Alternative processor using JSON encoding |
| [Network Layer](#4) | Uses processors for message handling |
| [Gate System](#5) | Configures and uses processors for client communication |

Sources: [network/processor.go:3-10]()

---

# Page: Gate System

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

# Page: Gate Module

# Gate Module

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

The Gate Module is a core component of the Leaf framework that manages client connections and message routing. It serves as the entry point for all client communications, supporting both TCP and WebSocket protocols simultaneously. This page covers the Gate Module's configuration, connection handling mechanism, agent system, and message processing flow. For information about agents specifically, see the Agent Interface page [Agent Interface](#5.2).

## Overview

The Gate Module acts as a bridge between external clients and internal game logic modules. It handles network connections, message encoding/decoding, and routes messages to the appropriate modules for processing. The module is designed to be flexible and configurable, allowing developers to customize behavior according to specific game requirements.

Sources: [gate/gate.go:12-29](), [TUTORIAL_ZH.md:45-51]()

## Architecture

### Gate Module Position in Leaf Framework

```mermaid
flowchart TD
    Client["Game Client"] <-->|"TCP/WebSocket"| GM["Gate Module"]
    
    subgraph "Leaf Framework"
        GM <-->|"ChanRPC"| LoginM["Login Module"]
        GM <-->|"ChanRPC"| GameM["Game Module"]
        GM <-->|"ChanRPC"| OtherM["Other Modules"]
        
        subgraph "Gate Module Components"
            GS["Gate Structure"]
            Agent["Agent"]
            Processor["Message Processor"]
            
            GS --> Agent
            GS --> Processor
        end
    end
```

Sources: [gate/gate.go:12-29](), [TUTORIAL_ZH.md:286-293]()

## Configuration

The Gate Module can be extensively configured to meet specific game server requirements. The main configuration options are defined in the `Gate` struct:

| Parameter | Type | Description |
|-----------|------|-------------|
| MaxConnNum | int | Maximum number of simultaneous connections |
| PendingWriteNum | int | Size of the pending message queue for each connection |
| MaxMsgLen | uint32 | Maximum allowed message length in bytes |
| Processor | network.Processor | Message processor (JSON, Protobuf, etc.) |
| AgentChanRPC | *chanrpc.Server | Channel RPC server for agent operations |
| WSAddr | string | WebSocket server listening address |
| HTTPTimeout | time.Duration | HTTP timeout for WebSocket connections |
| CertFile | string | SSL certificate file for secure WebSocket |
| KeyFile | string | SSL key file for secure WebSocket |
| TCPAddr | string | TCP server listening address |
| LenMsgLen | int | Number of bytes used to represent message length |
| LittleEndian | bool | Whether to use little endian byte order |

Sources: [gate/gate.go:12-29]()

## Connection Handling

The Gate Module can simultaneously handle both TCP and WebSocket connections. When initialized, it starts two server types if their respective addresses are configured:

### Connection Flow

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant Gate as "Gate Module"
    participant Module as "Game/Login Module"
    
    Client->>Gate: Connect (TCP/WebSocket)
    Gate->>Gate: Create Agent
    Gate->>Module: NewAgent (ChanRPC.Go)
    
    loop Message Exchange
        Client->>Gate: Send Message
        Gate->>Gate: Unmarshal Message
        Gate->>Module: Route Message
        Module->>Gate: Process & Response
        Gate->>Client: Send Response
    end
    
    Client->>Gate: Disconnect
    Gate->>Module: CloseAgent (ChanRPC.Call0)
    Gate->>Gate: Cleanup Resources
```

Sources: [gate/gate.go:31-84](), [gate/gate.go:92-122]()

## Agent System

For each client connection, the Gate Module creates an agent that manages the communication with that client. The agent is responsible for:

1. Reading messages from the client
2. Unmarshaling messages using the configured processor
3. Routing messages to the appropriate module
4. Writing responses back to the client
5. Handling connection closure

The Agent interface is defined as follows:

```
Agent {
  WriteMsg(msg interface{})
  LocalAddr() net.Addr
  RemoteAddr() net.Addr
  Close()
  Destroy()
  UserData() interface{}
  SetUserData(data interface{})
}
```

Sources: [gate/agent.go:7-15](), [gate/gate.go:86-160]()

## Message Processing Architecture

```mermaid
flowchart TD
    Client["Client Connection"] --> Agent["Agent"]
    
    subgraph "Gate Module Message Flow"
        Agent -->|"ReadMsg()"| RawData["Raw Data"]
        RawData -->|"Processor.Unmarshal()"| Msg["Message Object"]
        Msg -->|"Processor.Route()"| ModuleHandler["Module Handler"]
        ModuleHandler -->|"Process Logic"| Response["Response Data"]
        Response -->|"Processor.Marshal()"| EncodedMsg["Encoded Message"]
        EncodedMsg -->|"WriteMsg()"| Agent
    end
    
    Agent --> Client
```

Sources: [gate/gate.go:92-136]()

## Message Processing Flow

The Gate Module handles message processing through the following steps:

1. **Reading:** The agent reads the raw message data from the connection
2. **Unmarshaling:** The configured processor (JSON/Protobuf) unmarshals the raw data into a structured message
3. **Routing:** The processor routes the message to the appropriate module handler
4. **Processing:** The target module processes the message and generates a response
5. **Marshaling:** The response is marshaled back into raw data
6. **Writing:** The agent writes the response back to the client

Example flow for a simple connection:

```
1. Client connects to server
2. Gate creates an agent and calls NewAgent
3. Client sends a message
4. Gate unmarshals the message and routes it
5. Target module processes the message
6. Module sends a response
7. Gate marshals and sends the response
8. Client disconnects
9. Gate calls CloseAgent
```

Sources: [gate/gate.go:92-136](), [TUTORIAL_ZH.md:137-152]()

## Integration with Other Modules

The Gate Module integrates with other modules through the Channel RPC (chanrpc) mechanism:

1. **NewAgent:** When a client connects, the Gate Module calls the `NewAgent` ChanRPC on the registered module
2. **CloseAgent:** When a client disconnects, the Gate Module calls the `CloseAgent` ChanRPC
3. **Message Routing:** Messages are routed to specific modules based on the processor's routing configuration

### Module Communication

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant Gate as "Gate Module"
    participant Game as "Game Module"
    participant Login as "Login Module"
    
    Client->>Gate: Connect
    Gate->>Game: NewAgent (Go Mode)
    Note over Gate,Game: Go Mode - Fire and Forget
    
    Client->>Gate: Login Request
    Gate->>Login: Route Message
    Login->>Gate: Login Response
    Gate->>Client: Send Response
    
    Client->>Gate: Game Action
    Gate->>Game: Route Message
    Game->>Gate: Action Result
    Gate->>Client: Send Result
    
    Client->>Gate: Disconnect
    Gate->>Game: CloseAgent (Call0 Mode)
    Note over Gate,Game: Call0 Mode - Synchronous Call
```

Sources: [gate/gate.go:42-46](), [gate/gate.go:61-65](), [gate/gate.go:115-122](), [TUTORIAL_ZH.md:353-389]()

## Implementation Details

### Gate Module Initialization

The Gate Module is initialized with a configuration and registered in the Leaf framework. During initialization, it sets up TCP and/or WebSocket servers based on the provided configuration.

### Agent Implementation

The agent implementation in the Gate Module:
- Manages a connection (TCP or WebSocket)
- Reads and writes messages
- Processes messages using the configured processor
- Handles connection closure
- Maintains user data associated with the connection

The agent's `Run` method continuously reads messages from the connection, processes them, and routes them to the appropriate module handlers.

Sources: [gate/gate.go:86-160]()

## Usage Example

To use the Gate Module, you need to:

1. Create a Gate instance with appropriate configuration
2. Register message processors and routes
3. Register the Gate Module with the Leaf framework

A typical setup might look like:

```
// Configure message processor
msg.Processor = json.NewProcessor()
msg.Processor.Register(&msg.Login{})
msg.Processor.SetRouter(&msg.Login{}, login.ChanRPC)

// Configure and register Gate module
gate.Module = new(Gate)
gate.Module.MaxConnNum = 20000
gate.Module.PendingWriteNum = 100
gate.Module.MaxMsgLen = 4096
gate.Module.WSAddr = "127.0.0.1:3653"
gate.Module.TCPAddr = "127.0.0.1:3563"
gate.Module.LittleEndian = false
gate.Module.Processor = msg.Processor
gate.Module.AgentChanRPC = game.ChanRPC

// Register modules
leaf.Run(
    game.Module,
    gate.Module,
    login.Module,
)
```

Sources: [TUTORIAL_ZH.md:25-31](), [TUTORIAL_ZH.md:137-152]()

## Conclusion

The Gate Module is a central component of the Leaf framework that manages client connections, message processing, and routing. It provides a flexible and configurable interface for handling different connection types and message formats. By understanding the Gate Module's architecture and functionality, developers can effectively manage client communications in their game servers.

---

# Page: Agent Interface

# Agent Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- gate/gate.go
- network/conn.go

</details>



## Purpose and Scope

The Agent interface in Leaf is a critical component of the Gate system that manages client connections to the game server. It provides an abstraction layer over network connections (TCP or WebSocket), handling message reading, writing, routing, and connection lifecycle management. This document explains the Agent interface, its implementation, and how it interacts with other components in the Leaf framework.

For information about the overall Gate system, see [Gate Module](#5.1).

## Agent Interface Overview

The Agent interface serves as a bridge between external clients and the internal game server modules. It manages the full lifecycle of a client connection, from establishment to termination, while providing methods to exchange messages between clients and the server.

```mermaid
flowchart TB
    subgraph "External"
        Client["Client"]
    end
    
    subgraph "Gate Module"
        Connection["Network Connection\n(TCP/WebSocket)"]
        AgentImpl["Agent Implementation"]
    end
    
    subgraph "Server Modules"
        ModuleA["Game Module"]
        ModuleB["Login Module"]
        ModuleC["Other Modules"]
    end
    
    Client <--> Connection
    Connection <--> AgentImpl
    AgentImpl <--> ModuleA
    AgentImpl <--> ModuleB
    AgentImpl <--> ModuleC
```

Sources: [gate/gate.go:86-160](), [network/conn.go:7-14]()

## Agent Implementation

In Leaf, the Agent is implemented as the `agent` struct in the Gate module. This struct maintains a reference to the underlying network connection and provides methods for interacting with that connection.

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
        +WriteMsg(msg interface{})
        +LocalAddr() net.Addr
        +RemoteAddr() net.Addr
        +Close()
        +Destroy()
        +UserData() interface{}
        +SetUserData(data interface{})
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
    
    Agent <|.. agent
    agent --> Conn : uses
```

Sources: [gate/gate.go:86-160](), [network/conn.go:7-14]()

### Agent Structure

The agent implementation consists of the following components:

| Field | Type | Description |
|-------|------|-------------|
| conn | network.Conn | The underlying network connection (TCP or WebSocket) |
| gate | *Gate | Reference to the parent Gate module |
| userData | interface{} | User-defined data associated with this connection |

Sources: [gate/gate.go:86-90]()

### Agent Lifecycle

When a new client connects to the server, the following sequence occurs:

1. The server accepts the connection (TCP or WebSocket)
2. A new agent instance is created and associated with the connection
3. The Gate module's `NewAgent` ChanRPC is called with the agent as an argument
4. The agent's `Run` method is called in a separate goroutine
5. The agent reads and processes messages until the connection is closed
6. When the connection closes, the agent's `OnClose` method is called
7. The Gate module's `CloseAgent` ChanRPC is called with the agent as an argument

```mermaid
sequenceDiagram
    participant Client
    participant Server as "Server (TCP/WebSocket)"
    participant GateModule as "Gate Module"
    participant Agent
    participant GameModule as "Game Module"
    
    Client->>Server: Connect
    Server->>GateModule: Accept connection
    GateModule->>Agent: Create agent
    GateModule->>GameModule: NewAgent ChanRPC
    Agent->>Agent: Run()
    
    loop Message Processing
        Client->>Agent: Send message
        Agent->>Agent: Process message
        Agent->>GameModule: Route message
        GameModule->>Agent: Response
        Agent->>Client: Send response
    end
    
    Client->>Agent: Disconnect
    Agent->>Agent: OnClose()
    Agent->>GameModule: CloseAgent ChanRPC
```

Sources: [gate/gate.go:42-48](), [gate/gate.go:60-66](), [gate/gate.go:92-113](), [gate/gate.go:115-122]()

## Agent Methods

The agent implementation provides several methods for managing connections and exchanging messages.

### Run

The `Run` method is the main loop of the agent, continuously reading messages from the client, processing them, and routing them to the appropriate module.

```go
func (a *agent) Run() {
    // Read messages in a loop
    // Unmarshal and route messages to appropriate handlers
}
```

This method:
1. Reads raw message data from the connection
2. Uses the Gate's Processor to unmarshal the data into a message object
3. Routes the message to the appropriate handler using the Processor's Route method
4. Continues until an error occurs (typically when the connection is closed)

Sources: [gate/gate.go:92-113]()

### OnClose

The `OnClose` method is called when the connection is closed. It notifies the Gate module by calling the `CloseAgent` ChanRPC.

```go
func (a *agent) OnClose() {
    // Notify gate module that agent is closing
}
```

Sources: [gate/gate.go:115-122]()

### WriteMsg

The `WriteMsg` method sends a message to the client. It uses the Gate's Processor to marshal the message into a format suitable for transmission.

```go
func (a *agent) WriteMsg(msg interface{}) {
    // Marshal message using processor
    // Write marshaled data to connection
}
```

Sources: [gate/gate.go:124-136]()

### Other Methods

The agent implementation also provides methods for:
- Getting connection addresses (`LocalAddr`, `RemoteAddr`)
- Closing the connection (`Close`, `Destroy`)
- Accessing and setting user data (`UserData`, `SetUserData`)

Sources: [gate/gate.go:138-160]()

## Message Processing Flow

The Agent plays a central role in the message processing flow of the Leaf framework:

```mermaid
flowchart TD
    Client["Client"] <-->|"TCP/WebSocket"| Agent["Agent"]
    
    subgraph "Message Processing"
        Agent -->|"ReadMsg()"| RawData["Raw Data"]
        RawData -->|"Processor.Unmarshal()"| Message["Message Object"]
        Message -->|"Processor.Route()"| Handler["Message Handler"]
        Handler -->|"Process Message"| Response["Response"]
        Response -->|"WriteMsg()"| Agent
    end
    
    subgraph "Handler Types"
        Handler --- ModuleHandler["Module Handler\n(via ChanRPC)"]
        Handler --- DirectHandler["Direct Handler"]
    end
    
    ModuleHandler -->|"Call/Go"| GameLogic["Game Logic"]
```

Sources: [gate/gate.go:92-113](), [gate/gate.go:124-136]()

## Agent Creation and Management

Agents are created and managed by the Gate module. There are two pathways for agent creation, depending on whether the client is connecting via TCP or WebSocket:

```mermaid
flowchart TD
    subgraph "Client Connections"
        TCP["TCP Client"]
        WS["WebSocket Client"]
    end
    
    subgraph "Gate Module"
        TCPServer["TCPServer"]
        WSServer["WSServer"]
        
        TCPServer -->|"NewAgent"| AgentTCP["Agent (TCP)"]
        WSServer -->|"NewAgent"| AgentWS["Agent (WebSocket)"]
    end
    
    TCP --> TCPServer
    WS --> WSServer
    
    subgraph "Agent Lifecycle"
        AgentTCP --> Run["Run()"]
        AgentWS --> Run
        Run -->|"Connection Closed"| OnClose["OnClose()"]
        OnClose --> Notify["Notify CloseAgent"]
    end
```

The Gate module creates a new agent when a client connects, using a function passed to the `NewAgent` field of the TCPServer or WSServer. This function creates an agent instance and notifies the appropriate module using ChanRPC.

Sources: [gate/gate.go:42-48](), [gate/gate.go:60-66]()

## Using the Agent Interface

The Agent interface is primarily used in two contexts:

1. In message handlers, where it's used to send responses back to clients
2. In module ChanRPC handlers, where it's used to manage agent lifecycle events

### In Message Handlers

When a message is routed to a handler, the agent that received the message is passed as an argument, allowing the handler to send responses back to the client:

```go
func handleMessage(args []interface{}) {
    m := args[0].(*msg.SomeMessage)  // The received message
    a := args[1].(gate.Agent)        // The agent that received the message
    
    // Process message
    
    // Send response back to client
    a.WriteMsg(&msg.ResponseMessage{...})
}
```

### In ChanRPC Handlers

Modules can register handlers for agent lifecycle events, such as when a new agent is created or an existing agent is closed:

```go
func rpcNewAgent(args []interface{}) {
    a := args[0].(gate.Agent)
    // Initialize agent-specific data
    a.SetUserData(...)
}

func rpcCloseAgent(args []interface{}) {
    a := args[0].(gate.Agent)
    // Clean up agent-specific data
    userData := a.UserData()
    // ...
}
```

## Conclusion

The Agent interface is a fundamental component of the Leaf framework that abstracts client connections and provides a clean API for message exchange between clients and the server. By understanding the Agent interface and its implementation, developers can effectively manage client connections and implement robust message handling in their Leaf-based game servers.

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- recordfile/example_test.go
- recordfile/recordfile.go
- recordfile/test.txt

</details>



The Leaf framework provides a data management system designed for efficiently loading, indexing, and accessing game configuration data. This page details the data management components, focusing primarily on the RecordFile system, which enables developers to load structured data from CSV files with support for various data types and indexing capabilities.

For information about database access, see [DB System](#4) which handles persistent storage.

## Overview

The Data Management system provides a solution for managing static game data that needs to be loaded into memory at startup. This includes configuration data, game parameters, item properties, character stats, and other reference data that rarely changes during runtime.

```mermaid
graph TD
    A["Game Application"] --> B["Leaf Framework"]
    B --> C["Data Management"]
    C --> D["RecordFile System"]
    D --> E["CSV Files"]
    D --> F["In-Memory Indexed Data"]
    F --> G["Game Logic Access"]
```

Sources: [TUTORIAL_ZH.md:54-54](), [TUTORIAL_EN.md:59-59]()

## RecordFile System

The RecordFile system is the primary component of Leaf's data management, designed to load and index data from CSV-formatted files. It provides a type-safe and efficient way to access structured game data through indexes.

### File Format

RecordFile uses CSV (Comma-Separated Values) format with the following characteristics:

- Default delimiter is a tab character (`\t`), configurable via `Comma` variable
- Default comment character is `#`, configurable via `Comment` variable
- First row contains column headers (field names)
- Each subsequent row represents one record
- Complex data types (arrays, structs, maps) are encoded as JSON strings within the CSV cells

```mermaid
flowchart TD
    A["CSV File"] -->|"Read"| B["Parse CSV"]
    B -->|"For each row"| C["Create Record Instance"]
    C -->|"For each field"| D["Parse Field Value"]
    D -->|"Basic types"| E["Direct Conversion"]
    D -->|"Complex types"| F["JSON Unmarshal"]
    C --> G["Build Indexes"]
    G --> H["In-Memory RecordFile"]
```

Sources: [recordfile/recordfile.go:76-201](), [recordfile/test.txt:1-5]()

### Record Definition

Records are defined as Go structs where each field corresponds to a column in the CSV file. Each struct must match the structure of the CSV data. Field tags can be used to specify that a field should be indexed.

Example record definition:

```go
type Item struct {
    ID       int    "index"  // First column, indexed for quick lookup
    Name     string         // Second column
    Cost     int            // Third column
    Stats    [3]int         // Fourth column, array of integers
    Metadata struct {       // Fifth column, struct encoded as JSON
        Source string
        Rarity int
    }
}
```

### Supported Data Types

The RecordFile system supports various data types for fields:

| Type Category | Supported Types | Description |
|---------------|-----------------|-------------|
| Boolean | bool | True/false values |
| Integer | int, int8, int16, int32, int64, uint, uint8, uint16, uint32, uint64 | Various integer sizes |
| Float | float32, float64 | Floating point numbers |
| String | string | Text values |
| Composite | [N]T, []T, struct{...}, map[K]V | Complex data types (JSON encoded) |

Sources: [recordfile/recordfile.go:35-55](), [recordfile/recordfile.go:136-177]()

## Loading RecordFiles

The RecordFile system provides methods to create and load data from files:

1. Create a new RecordFile instance with `recordfile.New(structInstance)`
2. Load data from a file with `recordfile.Read(fileName)`

During the loading process:
- Each row in the CSV is parsed into a struct instance
- Fields are converted to their appropriate types
- Indexes are built for fields marked with "index" tag
- Errors are returned for type mismatches or duplicate index values

```mermaid
sequenceDiagram
    participant A as "Game Module"
    participant B as "RecordFile"
    participant C as "File System"
    
    A->>B: "New(structType)"
    B-->>A: "RecordFile instance"
    A->>B: "Read(fileName)"
    B->>C: "Open file"
    C-->>B: "File content"
    B->>B: "Parse CSV"
    B->>B: "Create records"
    B->>B: "Build indexes"
    B-->>A: "Success/Error"
    A->>B: "Index(key)"
    B-->>A: "Record"
```

Sources: [recordfile/recordfile.go:26-74](), [recordfile/recordfile.go:76-201]()

## Accessing Data

Once a RecordFile is loaded, data can be accessed in several ways:

### Access by Position

Retrieve a record by its position (row number) in the file:

```go
record := rf.Record(i)                // Get record at position i
typedRecord := record.(*YourStruct)   // Type assertion to access fields
```

### Access by Index

Retrieve a record by an indexed field value:

```go
// For the first index field
record := rf.Index(key)               // Get record where first indexed field == key
typedRecord := record.(*YourStruct)   // Type assertion

// For a specific index field (by position)
index := rf.Indexes(indexPosition)    // Get the index at position
record := index[key]                  // Get record with matching index value
```

### Iteration

Iterate through all records:

```go
for i := 0; i < rf.NumRecord(); i++ {
    record := rf.Record(i).(*YourStruct)
    // Process record
}
```

Sources: [recordfile/recordfile.go:203-224](), [recordfile/example_test.go:36-53]()

## Usage Example

A complete example of using the RecordFile system:

```go
// Define a structure that matches your CSV format
type ItemConfig struct {
    ID        int    "index"  // Indexed field
    Name      string "index"  // Another indexed field
    Value     int
    Attributes [2]int
    Properties map[string]int
}

// Create a new RecordFile
rf, err := recordfile.New(ItemConfig{})
if err != nil {
    log.Fatal("Failed to create RecordFile:", err)
}

// Read the data from a file
err = rf.Read("gamedata/items.csv")
if err != nil {
    log.Fatal("Failed to read items data:", err)
}

// Access by index
item := rf.Index(101).(*ItemConfig)  // Get item with ID 101
log.Debug("Found item: %s", item.Name)

// Access by name index (second index)
item = rf.Indexes(1)["Sword"].(*ItemConfig)
log.Debug("Sword value: %d", item.Value)

// Iterate all items
for i := 0; i < rf.NumRecord(); i++ {
    item := rf.Record(i).(*ItemConfig)
    log.Debug("Item %d: %s", item.ID, item.Name)
}
```

Sources: [recordfile/example_test.go:8-67]()

## Integration with Game Modules

The RecordFile system is typically used during the initialization phase of a game server. In a Leaf-based application, it's common practice to:

1. Put CSV files in the `bin/gamedata` directory
2. Load them during module initialization (in the `OnInit` method)
3. Store the loaded RecordFiles as package-level variables for easy access

```mermaid
graph TD
    A["Game Server Startup"] --> B["Module OnInit()"]
    B --> C["Load RecordFiles"]
    C --> D["Read CSV Files"]
    D --> E["Build In-Memory Records"]
    E --> F["Build Indexes"]
    
    G["Game Logic"] --> H["Access RecordFile Data"]
    H --> I["Direct Index Lookup"]
    H --> J["Iterate Records"]
    
    E --> H
    F --> I
```

Sources: [TUTORIAL_ZH.md:486-487](), [TUTORIAL_EN.md:490-491]()

## Performance Considerations

The RecordFile system is designed for efficient data lookup:

- Data is loaded into memory once at startup
- Indexes provide O(1) lookup time for indexed fields
- Type conversion is done during loading, not during access
- Complex data types (JSON encoded) are parsed once during loading

For very large datasets with complex query needs, consider using a database system instead of RecordFiles, as described in the [DB System](#4) wiki page.

Sources: [recordfile/recordfile.go:135-194]()

---

# Page: RecordFile System

# RecordFile System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- recordfile/example_test.go
- recordfile/recordfile.go
- recordfile/test.txt

</details>



## Overview

The RecordFile system is a data management component of the Leaf framework designed to efficiently load, parse, and access structured data from CSV files. It provides a type-safe way to access game configuration data through Go structs with indexing capabilities for fast lookups.

The system serves as a bridge between static game data stored in CSV format and in-memory Go structures, making it ideal for loading game configurations, item definitions, level data, and other static game assets.

Sources: [recordfile/recordfile.go:1-225](), [TUTORIAL_ZH.md:54-55](), [TUTORIAL_EN.md:59-60]()

## Core Concepts

### File Format
The RecordFile system uses CSV (Comma-Separated Values) files with customizable delimiters (tab is the default). Each row represents a record, and the first row defines column headers. Complex data types such as arrays, structs, and maps are encoded as JSON strings within cells.

### Data Mapping
Each CSV file maps to a corresponding Go struct type. Each field in the struct maps to a column in the CSV file, with field types determining how the data is parsed.

### Indexing
Fields can be marked with the `"index"` tag to create indices for efficient lookups. This allows for O(1) access to records based on the values of indexed fields.

Sources: [recordfile/recordfile.go:16-24](), [recordfile/recordfile.go:110-116]()

## System Architecture

```mermaid
flowchart TB
    subgraph "RecordFile System"
        CSV["CSV File"] --> Parser["CSV Parser"]
        Parser --> TypeConversion["Type Conversion"]
        TypeConversion --> RecordFile["RecordFile Object"]
        
        subgraph "RecordFile Object"
            Records["Records Array"]
            Indexes["Index Maps"]
        end
        
        TypeConversion --> Records
        TypeConversion --> Indexes
    end
    
    User["Game Code"] --> |"Read()"| RecordFile
    User --> |"Index(value)"| Indexes
    User --> |"Record(i)"| Records
    Records --> |"Return"| User
    Indexes --> |"Return"| User
```

Sources: [recordfile/recordfile.go:18-24](), [recordfile/recordfile.go:76-201]()

## Data Structure

The RecordFile system is built around two primary structures:

### RecordFile
The main container that holds all the records and indexes.

```mermaid
classDiagram
    class RecordFile {
        +rune Comma
        +rune Comment
        -reflect.Type typeRecord
        -[]interface{} records
        -[]Index indexes
        +New(interface{}) *RecordFile
        +Read(string) error
        +Record(int) interface{}
        +NumRecord() int
        +Indexes(int) Index
        +Index(interface{}) interface{}
    }
    
    class Index {
        map[interface{}]interface{}
    }
    
    RecordFile --> Index : contains
```

Sources: [recordfile/recordfile.go:18-24](), [recordfile/recordfile.go:16]()

## Supported Data Types

The RecordFile system supports a wide range of Go data types:

| Category | Supported Types | Notes |
|----------|----------------|-------|
| Basic Types | bool, int/int8/int16/int32/int64, uint/uint8/uint16/uint32/uint64, float32/float64, string | Directly parsed from string representation |
| Composite Types | arrays, slices, structs, maps | Parsed from JSON-encoded strings |
| Special Handling | - | Fields with `"index"` tag are used to build lookups |

Sources: [recordfile/recordfile.go:35-57](), [recordfile/recordfile.go:137-177]()

## Usage Examples

### Defining a Record Structure

To use the RecordFile system, first define a Go struct that maps to your CSV file structure:

```go
type Item struct {
    Id    int    "index"  // First column, indexed for fast lookups
    Name  string         // Second column
    Stats [3]int         // Third column, array of 3 integers
    Price int            // Fourth column
}
```

### Loading Data

```go
// Create a new RecordFile based on the Item struct
rf, err := recordfile.New(Item{})
if err != nil {
    // Handle error
}

// Read the CSV file
err = rf.Read("gamedata/items.txt")
if err != nil {
    // Handle error
}
```

### Accessing Records

```go
// Get total number of records
count := rf.NumRecord()

// Access a record by its position
item := rf.Record(0).(*Item)

// Access a record by an indexed field
swordItem := rf.Index(10).(*Item)  // Get item with Id = 10

// Access using a specific index (if multiple fields are indexed)
rareItems := rf.Indexes(1)["Rare"]  // If a second field is indexed
```

Sources: [recordfile/example_test.go:8-67]()

## CSV File Format

### Basic Format
- Default delimiter is tab (`\t`)
- Default comment character is `#`
- First row contains headers (column names)
- Subsequent rows contain data

### Complex Data Encoding
Complex data types are encoded as JSON strings within cells:

| Data Type | Example Format |
|-----------|---------------|
| Arrays | `"[1, 2, 3]"` |
| Nested Arrays | `"[[1, 2], [3, 4]]"` |
| Structs | `"{\"name\": \"sword\", \"damage\": 10}"` |
| Maps | `"{\"key1\": 1, \"key2\": 2}"` |

Sources: [recordfile/test.txt:1-5]()

## Data Flow

```mermaid
sequenceDiagram
    participant Game as "Game Logic"
    participant RF as "RecordFile System"
    participant FS as "File System"
    
    Game->>RF: Create RF with struct definition
    RF-->>Game: Return RecordFile instance
    
    Game->>RF: Read("data.txt")
    RF->>FS: Open file
    FS-->>RF: Return file handle
    
    RF->>RF: Parse CSV
    RF->>RF: Convert types
    RF->>RF: Build indexes
    
    RF-->>Game: Ready to use
    
    Game->>RF: Index(value)
    RF-->>Game: Return matching record
    
    Game->>RF: Record(i)
    RF-->>Game: Return record at position i
```

Sources: [recordfile/recordfile.go:76-201](), [recordfile/recordfile.go:203-224]()

## Configuration Options

The RecordFile system provides several configuration options:

1. **Delimiter Character**: By default, tab (`\t`) is used, but can be changed by setting `Comma`.
   ```go
   rf.Comma = ','  // Use comma instead of tab
   ```

2. **Comment Character**: Lines starting with this character (default `#`) are ignored.
   ```go
   rf.Comment = ';'  // Use semicolon for comments
   ```

3. **Field Tags**: The `"index"` tag marks fields for indexing.

Sources: [recordfile/recordfile.go:13-14](), [recordfile/recordfile.go:83-88]()

## Implementation Details

### Record Creation Process

1. The CSV file is opened and parsed using Go's `encoding/csv` package
2. For each row (after the header):
   - A new instance of the record struct is created
   - Each field is parsed and converted to the appropriate type
   - If a field is marked as an index, it's added to the index map
3. The records and indexes are stored in the RecordFile structure

### Type Conversion Logic

The system uses Go's reflection to determine field types and apply appropriate parsing:
- Basic types use Go's standard parsing functions (e.g., `strconv.ParseInt`)
- Complex types (arrays, structs, maps) use JSON unmarshaling

Sources: [recordfile/recordfile.go:111-195]()

## Best Practices

1. **Define Clear Structures**: Design your struct to exactly match your CSV format
2. **Use Indexes Wisely**: Index fields that will be frequently used for lookups
3. **Handle Complex Types**: For complex types, ensure proper JSON formatting in CSV cells
4. **Error Handling**: Always check for errors when creating and reading RecordFiles
5. **File Organization**: Keep data files in a dedicated directory (e.g., `gamedata/`)

## Common Use Cases

- Game configuration data (items, skills, character classes)
- Level designs and parameters
- NPC definitions and dialog trees
- Economy balancing parameters
- Quest and mission definitions

Sources: [TUTORIAL_ZH.md:478-517](), [TUTORIAL_EN.md:483-522]()

## Conclusion

The RecordFile system provides a robust and type-safe way to manage game configuration data in the Leaf framework. By mapping CSV files to Go structs with automatic type conversion and indexing capabilities, it allows developers to efficiently access game data without complex parsing logic or manual index management.

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- log/example_test.go
- log/log.go
- timer/example_test.go
- timer/timer.go
- util/example_test.go
- util/map.go
- util/rand.go

</details>



The Utilities section of the Leaf framework provides a collection of essential supporting components that enhance the core functionality. These utilities include logging capabilities, timing mechanisms, thread-safe data structures, and various helper functions designed to simplify common tasks in game server development.

## Overview

Leaf's utility components are designed to be used by both the framework itself and game servers built with Leaf. They provide infrastructure for non-domain-specific functionality like logging, scheduling, and data management, allowing developers to focus on game logic rather than infrastructure concerns.

For information about the core module system that forms the foundation of Leaf, see [Core Module System](#2).

## Logging System

The logging system provides a hierarchical logging capability with configurable severity levels, allowing developers to control the verbosity of logs and direct output to console or file.

### Diagram: Logging System Components

```mermaid
graph TD
    A["Application Code"] -->|"Debug(...)"| L["Logger"]
    A -->|"Release(...)"| L
    A -->|"Error(...)"| L
    A -->|"Fatal(...)"| L
    L -->|"Filter by level"| O["Output"]
    O --> C["Console Output"]
    O --> F["File Output"]
```

### Log Levels

Leaf supports four logging levels in ascending order of severity:

| Level | Constant | Purpose | Behavior |
|-------|----------|---------|----------|
| Debug | debugLevel | Detailed debugging information | Non-critical logs |
| Release | releaseLevel | Important operational information | Critical operational logs |
| Error | errorLevel | Error conditions | Error reporting |
| Fatal | fatalLevel | Critical errors | Terminates application after logging |

The framework filters log messages based on the configured minimum level, suppressing any messages below that threshold.

### Usage Examples

```go
// Using the global logger
log.Debug("Player %d connected from %s", playerID, ipAddress)
log.Release("Server started on port %d", port)
log.Error("Failed to load resource: %v", err)
log.Fatal("Database connection failed: %v", err)  // Terminates the application

// Creating a custom logger
logger, err := log.New("release", "/path/to/logs", log.LstdFlags)
if err != nil {
    panic(err)
}
defer logger.Close()

// Setting the global logger to a custom logger
log.Export(logger)
```

The logging level can be configured in server configuration files, typically in JSON format:

```json
{
    "LogLevel": "debug",
    "LogPath": "/path/to/logs",
    "LogFlag": "log.Lshortfile"
}
```

Sources: log/log.go, log/example_test.go

## Timer System

The timer system provides mechanisms for scheduling tasks to be executed after a delay or at specific times according to cron expressions.

### Diagram: Timer System Architecture

```mermaid
graph TD
    A["Application"] --> D["Dispatcher"]
    D --> T["Timer (one-time)"]
    D --> C["Cron (recurring)"]
    
    T --> AF["AfterFunc(duration, callback)"]
    C --> CF["CronFunc(expression, callback)"]
    
    subgraph "Execution Flow"
        AF --> CH["ChanTimer"]
        CF --> CH
        CH --> CB["Callback Execution"]
    end
```

### Key Components

1. **Dispatcher**: Creates and manages timers, sending them to a channel when ready
2. **Timer**: Represents a one-time scheduled task
3. **Cron**: Represents a recurring scheduled task using cron expressions

The timer system's design ensures callbacks are executed in the context of the reading goroutine, avoiding the need for synchronization mechanisms when accessing shared resources.

### Error Recovery

The timer system includes built-in error recovery to prevent panics in callbacks from crashing the application:

```go
func (t *Timer) Cb() {
    defer func() {
        t.cb = nil
        if r := recover(); r != nil {
            if conf.LenStackBuf > 0 {
                buf := make([]byte, conf.LenStackBuf)
                l := runtime.Stack(buf, false)
                log.Error("%v: %s", r, buf[:l])
            } else {
                log.Error("%v", r)
            }
        }
    }()

    if t.cb != nil {
        t.cb()
    }
}
```

### Usage Examples

```go
// Create a dispatcher with a buffer size of 10
disp := timer.NewDispatcher(10)

// Schedule a one-time task
t := disp.AfterFunc(5*time.Second, func() {
    log.Debug("Task executed after 5 seconds")
})

// Schedule a recurring task with cron expression (every hour)
cronExpr, err := timer.NewCronExpr("0 * * * *")
if err != nil {
    log.Error("Invalid cron expression: %v", err)
}

c := disp.CronFunc(cronExpr, func() {
    log.Debug("Task executed at the start of an hour")
})

// Process timers in the current goroutine
for {
    select {
    case t := <-disp.ChanTimer:
        t.Cb()  // Execute the callback
    }
}
```

Sources: timer/timer.go, timer/example_test.go

## Thread-safe Map

Leaf provides a thread-safe map implementation that allows for concurrent access without external synchronization.

### Diagram: Thread-safe Map Operations

```mermaid
graph TD
    A["Application"] --> M["util.Map"]
    
    M --> R["Read Operations"]
    M --> W["Write Operations"]
    
    R --> G["Get(key)"]
    R --> L["Len()"]
    R --> RR["RLockRange(func)"]
    
    W --> S["Set(key, value)"]
    W --> D["Del(key)"]
    W --> TS["TestAndSet(key, value)"]
    W --> LR["LockRange(func)"]
```

The `util.Map` implementation uses a read-write mutex to ensure thread safety, providing methods for both synchronized and unsynchronized access:

| Method | Thread-safe | Purpose |
|--------|-------------|---------|
| `Get(key)` | Yes | Retrieve a value |
| `UnsafeGet(key)` | No | Retrieve without locking |
| `Set(key, value)` | Yes | Store a value |
| `UnsafeSet(key, value)` | No | Store without locking |
| `Del(key)` | Yes | Remove a value |
| `UnsafeDel(key)` | No | Remove without locking |
| `Len()` | Yes | Get number of entries |
| `UnsafeLen()` | No | Count without locking |
| `RLockRange(func)` | Yes | Iterate with read lock |
| `LockRange(func)` | Yes | Iterate with write lock |
| `UnsafeRange(func)` | No | Iterate without locking |

### Usage Example

```go
// Create a thread-safe map
m := new(util.Map)

// Store values
m.Set("playerID", 12345)
m.Set("items", []string{"sword", "shield"})

// Retrieve values
id := m.Get("playerID")
if id != nil {
    log.Debug("Player ID: %v", id)
}

// Remove values
m.Del("playerID")

// Iterate over map contents
m.RLockRange(func(key, value interface{}) {
    log.Debug("Key: %v, Value: %v", key, value)
})
```

Sources: util/map.go, util/example_test.go:8-28

## Random Utilities

The framework includes several utilities for generating random values, useful for game mechanics like item drops, damage calculation, and NPC behavior.

### Random Functions

| Function | Purpose |
|----------|---------|
| `RandGroup(weights...)` | Select an index based on weight distribution |
| `RandInterval(min, max)` | Generate a random number in range |
| `RandIntervalN(min, max, count)` | Generate multiple unique random numbers |

### Usage Examples

```go
// Weighted random selection (10% chance for 0, 20% for 1, etc.)
itemRarity := util.RandGroup(10, 20, 30, 40)

// Random number in a range
damage := util.RandInterval(minDamage, maxDamage)

// Multiple unique random numbers (e.g., selecting unique items)
rewardItemIndices := util.RandIntervalN(0, totalItems-1, 5)
```

Sources: util/rand.go, util/example_test.go:30-61

## Deep Copy Utilities

Leaf provides utilities for creating deep copies of objects, which is useful when working with complex data structures that need to be duplicated rather than referenced.

### Deep Copy Functions

| Function | Purpose |
|----------|---------|
| `DeepCopy(dst, src)` | Copy from source to destination |
| `DeepClone(src)` | Create and return a clone |

### Usage Examples

```go
// Deep copy from source to destination
src := []int{1, 2, 3}
var dst []int
util.DeepCopy(&dst, &src)

// Create a deep clone
playerData := getPlayerData()
clone := util.DeepClone(playerData)
```

Sources: util/example_test.go:63-92

## Integration with Modules

The utility components are designed to work seamlessly with the Leaf module system, particularly with the skeleton implementation that forms the foundation of each module.

### Diagram: Module Utilities Integration

```mermaid
graph TD
    M["Module"] --> S["Skeleton"]
    S --> C["ChanRPC Server/Client"]
    S --> T["Timer Dispatcher"]
    S --> L["Logger"]
    S --> G["Go Functions"]
    
    subgraph "Utility Integration"
        T --> TS["Schedule module tasks"]
        L --> LL["Log module events"]
        G --> GE["Safe goroutine execution"]
    end
```

The skeleton typically provides:

1. A timer dispatcher for scheduling module tasks
2. Access to the logging system
3. Safe goroutine management

Example from a module's implementation:

```go
func (m *Module) OnInit() {
    m.Skeleton = skeleton
    
    // Schedule a recurring task
    skeleton.CronFunc(cronExpr, func() {
        // Task logic
    })
    
    // Log module initialization
    log.Release("Module initialized")
    
    // Execute code in a managed goroutine
    skeleton.Go(func() {
        // Background processing
    }, func() {
        // Completion callback
    })
}
```

Sources: TUTORIAL_ZH.md:345-350, TUTORIAL_EN.md:350-355

## Console

The console utility provides a remote management interface for the game server, allowing administrators to execute commands and monitor server status without requiring a server restart.

While not directly shown in the provided source files, references in the tutorials indicate the console supports:

1. Remote command execution
2. Server status monitoring
3. Runtime configuration changes

This functionality is particularly useful for live game servers that need to maintain uptime while being administered.

Sources: TUTORIAL_ZH.md:45-56, TUTORIAL_EN.md:50-61

## Go Management Utilities

The Go management utilities provide safe ways to use goroutines within Leaf applications, addressing several challenges of raw goroutine usage:

1. Error recovery to prevent panics from crashing the server
2. Waiting for goroutines to complete before server shutdown
3. Simplified access to results from goroutine execution
4. Execution ordering when necessary

### Usage Example

```go
// Execute code in a background goroutine with callback
skeleton.Go(func() {
    // This runs in a new goroutine
    // Perform a time-consuming operation
    time.Sleep(1 * time.Second)
    result = "operation complete"
}, func() {
    // This runs in the original goroutine after completion
    log.Debug("Result: %v", result)
})
```

Sources: TUTORIAL_ZH.md:392-428, TUTORIAL_EN.md:397-435

## Conclusion

The utility components in Leaf provide a foundation of reliable, reusable functionality that supports the development of robust game servers. By handling common tasks like logging, scheduling, and data management, these utilities allow developers to focus on implementing game logic rather than rebuilding infrastructure.

The utilities are designed with performance, safety, and ease of use in mind, incorporating features like error recovery, thread safety, and integration with the module system. This comprehensive approach ensures that game servers built with Leaf can effectively utilize system resources while maintaining stability during operation.

---

# Page: Timer & Scheduling

# Timer & Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- timer/example_test.go
- timer/timer.go

</details>



## Purpose and Overview

The Timer & Scheduling system in Leaf provides functionality for executing tasks after a specified delay or at scheduled times using cron expressions. Unlike Go's standard timer, which executes callbacks in a new goroutine, Leaf's timer executes callbacks in the same goroutine as the caller, avoiding the need for synchronization mechanisms.

This page covers the timer components, usage patterns, and integration with the Leaf framework. For logging utilities, see [Logging System](#7.2), and for goroutine management, see [Go Utilities](#7.4).

Sources: [timer/timer.go:1-96](), [TUTORIAL_ZH.md:433-452](), [TUTORIAL_EN.md:438-456]()

## Components and Architecture

### Timer System Architecture

```mermaid
graph TD
    subgraph "Module"
        A["Skeleton"] -- "provides" --> B["Timer Services"]
    end

    subgraph "Timer Components"
        B --> C["Dispatcher"]
        C --> D["Timer"]
        C --> E["Cron"]
    end

    subgraph "Usage Patterns"
        F["AfterFunc"] --> D
        G["CronFunc"] --> E
    end

    H["Application Code"] -- "uses" --> F
    H -- "uses" --> G
    
    I["ChanTimer"] -- "receives fired timers" --> J["Callback Execution"]
```

Sources: [timer/timer.go:10-19](), [timer/timer.go:21-49](), [timer/timer.go:60-95]()

### Component Relationships

```mermaid
classDiagram
    class Dispatcher {
        +ChanTimer chan *Timer
        +NewDispatcher(l int) *Dispatcher
        +AfterFunc(d time.Duration, cb func()) *Timer
        +CronFunc(cronExpr *CronExpr, cb func()) *Cron
    }
    
    class Timer {
        -t *time.Timer
        -cb func()
        +Stop()
        +Cb()
    }
    
    class Cron {
        -t *Timer
        +Stop()
    }
    
    class CronExpr {
        +Next(time.Time) time.Time
    }
    
    Dispatcher --> Timer : creates
    Dispatcher --> Cron : creates
    Cron --> Timer : contains
    Cron --> CronExpr : uses
```

Sources: [timer/timer.go:10-95]()

## Dispatcher

The `Dispatcher` is the core component of the timer system, managing timer events for a single goroutine. Each module's skeleton typically has its own dispatcher.

**Key characteristics:**
- One dispatcher per goroutine (not goroutine-safe)
- Contains a channel (`ChanTimer`) for receiving fired timers
- Provides methods for creating timers and cron jobs

```go
type Dispatcher struct {
    ChanTimer chan *Timer
}
```

**Creating a Dispatcher:**
```go
dispatcher := timer.NewDispatcher(channelCapacity)
```

The channel capacity determines how many timer events can be queued before blocking.

Sources: [timer/timer.go:10-19](), [timer/timer.go:51-58]()

## Timer

The `Timer` represents a single scheduled task that will execute after a specified delay.

**Key characteristics:**
- Wraps Go's standard `time.Timer`
- Contains a callback function to execute when the timer fires
- Provides methods to stop the timer and execute the callback

```go
type Timer struct {
    t  *time.Timer
    cb func()
}
```

**Timer lifecycle:**

```mermaid
sequenceDiagram
    participant App as Application
    participant Disp as Dispatcher
    participant Timer as Timer
    participant Chan as ChanTimer
    
    App->>Disp: AfterFunc(duration, callback)
    Disp->>Timer: Create new Timer
    Disp->>Timer: Setup time.AfterFunc
    Disp-->>App: Return Timer
    
    Note over Timer: Wait for duration
    
    Timer->>Chan: Send Timer
    App->>Chan: Receive Timer
    App->>Timer: Call Cb()
    Timer->>App: Execute callback
```

Sources: [timer/timer.go:21-49](), [timer/example_test.go:9-28]()

## Using Basic Timers

To create and use a basic timer:

1. Create a dispatcher
2. Call `AfterFunc` to schedule a task
3. Receive the timer from the `ChanTimer` channel
4. Call the timer's `Cb()` method to execute the callback

**Example:**

```go
// Create a dispatcher with channel capacity of 10
dispatcher := timer.NewDispatcher(10)

// Schedule a function to execute after 1 second
dispatcher.AfterFunc(time.Second, func() {
    fmt.Println("Task executed")
})

// Wait for the timer and execute the callback
(<-dispatcher.ChanTimer).Cb()
```

You can also stop a timer before it fires:

```go
t := dispatcher.AfterFunc(time.Second, func() {
    fmt.Println("This will not be executed")
})
t.Stop()
```

Sources: [timer/example_test.go:9-28](), [timer/timer.go:27-49]()

## Cron Expressions

Leaf's timer system supports cron expressions for scheduling tasks at specific times or intervals. Cron expressions follow the standard format:

```
* * * * * *
| | | | | |
| | | | | +-- Day of Week (0-6, where 0 is Sunday)
| | | | +---- Month (1-12)
| | | +------ Day of Month (1-31)
| | +-------- Hour (0-23)
| +---------- Minute (0-59)
+------------ Second (0-59, optional)
```

**Creating a cron expression:**

```go
cronExpr, err := timer.NewCronExpr("0 * * * *") // Every hour at minute 0
if err != nil {
    // Handle error
}

// Get the next time this expression will trigger
nextTime := cronExpr.Next(time.Now())
```

Sources: [timer/example_test.go:30-44]()

## Cron Jobs

The `Cron` type provides functionality for executing tasks on a recurring schedule based on cron expressions.

**Key characteristics:**
- Uses a timer internally
- Automatically reschedules itself after each execution
- Can be stopped at any time

**Creating and using a cron job:**

```go
// Create a cron expression (every second)
cronExpr, err := timer.NewCronExpr("* * * * * *")
if err != nil {
    // Handle error
}

// Create a cron job
cron := dispatcher.CronFunc(cronExpr, func() {
    fmt.Println("Recurring task executed")
})

// Later, stop the cron job
cron.Stop()
```

Sources: [timer/timer.go:60-95](), [timer/example_test.go:46-67]()

## Integration with Leaf Modules

Each module in Leaf has a skeleton that provides a timer dispatcher. This allows modules to schedule tasks without worrying about goroutine synchronization.

```mermaid
graph TD
    subgraph "Module System"
        A["Module"] --> B["Skeleton"]
        B --> C["Timer Dispatcher"]
    end
    
    subgraph "Module Initialization"
        D["OnInit()"] --> E["Setup recurring tasks"]
    end
    
    subgraph "Module Main Loop"
        F["Run()"] --> G["Process timer events"]
    end
    
    C --> G
    E -- "creates" --> H["Timers/Crons"]
    H -- "fire events" --> C
```

**Using timers in a module:**

```go
// In module initialization
func (m *Module) OnInit() {
    // Schedule a one-time task
    m.skeleton.AfterFunc(5*time.Second, func() {
        // Task code
    })
    
    // Schedule a recurring task
    cronExpr, _ := timer.NewCronExpr("0 0 * * *") // Daily at midnight
    m.skeleton.CronFunc(cronExpr, func() {
        // Daily task code
    })
}
```

Sources: [TUTORIAL_ZH.md:433-452](), [TUTORIAL_EN.md:438-456]()

## Error Handling

The timer system includes built-in error recovery to prevent panics in timer callbacks from crashing the application.

When a timer callback executes, any panic is recovered and logged:

```go
func (t *Timer) Cb() {
    defer func() {
        t.cb = nil
        if r := recover(); r != nil {
            // Log the panic and stack trace
            log.Error("%v: %s", r, buf[:l])
        }
    }()

    if t.cb != nil {
        t.cb()
    }
}
```

This ensures that a single problematic timer won't bring down the entire application.

Sources: [timer/timer.go:32-49]()

## Advantages Over Go's Standard Timer

1. **Same-goroutine execution**: Callbacks run in the same goroutine that processes the timers, eliminating race conditions and synchronization needs.

2. **Centralized processing**: All timer events are processed through the dispatcher's channel, allowing for orderly execution.

3. **Built-in error recovery**: Automatically recovers from panics in timer callbacks.

4. **Cron support**: Native support for cron expressions provides powerful scheduling capabilities.

5. **Module integration**: Seamlessly integrates with Leaf's module system.

Sources: [TUTORIAL_ZH.md:433-452](), [TUTORIAL_EN.md:438-456]()

## Best Practices

1. **Use the module's skeleton for timers**: Rather than creating your own dispatcher, use the one provided by your module's skeleton.

2. **Keep callbacks lightweight**: Timer callbacks should be quick to execute. For long-running tasks, consider using [Go Utilities](#7.4).

3. **Handle errors within callbacks**: While the timer system catches panics, properly handling errors within callbacks leads to more reliable code.

4. **Be mindful of callback closures**: Callbacks may capture variables from their surrounding scope, which can lead to unexpected behavior if those variables change before the callback executes.

5. **Consider timing precision**: Leaf timers, like Go's standard timers, are not guaranteed to execute exactly at the scheduled time, especially under heavy load.

Sources: [timer/timer.go:32-49](), [TUTORIAL_ZH.md:433-452](), [TUTORIAL_EN.md:438-456]()

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- log/example_test.go
- log/log.go

</details>



The Leaf framework provides a hierarchical logging system for recording application events at various severity levels. This document covers the logging implementation in Leaf, including its configuration, usage patterns, and integration with other components. The logging system enables developers to output diagnostic information and track the execution flow of their game server implementations.

## Overview

Leaf's logging system is implemented in the `log` package and provides a straightforward interface for outputting messages with different severity levels. The system supports writing logs to both standard output and files, with configurable formatting options.

```mermaid
graph TD
    A["Application Code"] -->|"Uses"| B["Leaf Logging System"]
    B -->|"Outputs to"| C["Console/stdout"]
    B -->|"Outputs to"| D["Log Files"]
    B -->|"Configurable via"| E["LogLevel Setting"]
    B -->|"Supports"| F["Multiple Severity Levels"]
    
    subgraph "Logging Components"
        B
        E
        F
    end
    
    subgraph "Output Destinations"
        C
        D
    end
```

Sources: [log/log.go:1-154]()

## Logger Structure

The core of the logging system is the `Logger` struct which encapsulates the logging functionality. Each logger maintains its own level threshold, determining which messages should be output.

```mermaid
classDiagram
    class Logger {
        -level: int
        -baseLogger: *log.Logger
        -baseFile: *os.File
        +New(strLevel string, pathname string, flag int): *Logger, error
        +Close()
        -doPrintf(level int, printLevel string, format string, a ...interface{})
        +Debug(format string, a ...interface{})
        +Release(format string, a ...interface{})
        +Error(format string, a ...interface{})
        +Fatal(format string, a ...interface{})
    }
    
    class "Global Functions" {
        +Debug(format string, a ...interface{})
        +Release(format string, a ...interface{})
        +Error(format string, a ...interface{})
        +Fatal(format string, a ...interface{})
        +Export(logger *Logger)
        +Close()
    }
    
    "Global Functions" --> Logger : Uses gLogger
```

Sources: [log/log.go:28-91](), [log/log.go:126-153]()

## Logging Levels

Leaf implements a hierarchical logging system with four severity levels. Messages below the configured level threshold will not be output.

| Level | Constant Value | Purpose | Prefix |
|-------|---------------|---------|--------|
| Debug | 0 | Non-critical information for debugging | [debug  ] |
| Release | 1 | Important production information | [release] |
| Error | 2 | Error conditions | [error  ] |
| Fatal | 3 | Critical errors that terminate the server | [fatal  ] |

When a message is logged at the Fatal level, the application will exit with status code 1 after outputting the message.

```mermaid
graph TD
    subgraph "Logger"
        A["Incoming Log Message"]
        B{"Message Level >= Logger Level?"}
        C["Format Message with Level Prefix"]
        D["Output to Log"]
        E{"Is Level Fatal?"}
        F["Exit Application"]
    end
    
    A --> B
    B -->|"Yes"| C
    B -->|"No"| G["Discard Message"]
    C --> D
    D --> E
    E -->|"Yes"| F
    E -->|"No"| H["Continue Execution"]
```

Sources: [log/log.go:13-26](), [log/log.go:94-108]()

## Logger Configuration

### Creating a Logger

A new logger can be created with the `New` function, which takes three parameters:

- `strLevel`: The minimum log level to output ("debug", "release", "error", or "fatal")
- `pathname`: The directory where log files will be created (empty string for console output only)
- `flag`: Format flags from the standard `log` package (e.g., `log.LstdFlags`)

```go
logger, err := log.New("release", "/path/to/logs", log.LstdFlags)
if err != nil {
    // Handle error
}
defer logger.Close()
```

When a pathname is provided, a timestamped log file is created in the specified directory.

Sources: [log/log.go:34-82]()

### Global Logger

The package provides a global logger instance and wrapper functions for convenience:

```go
log.Debug("Player %s joined the game", playerName)
log.Release("Server started on port %d", port)
log.Error("Failed to connect to database: %v", err)
log.Fatal("Critical configuration error: %v", err)
```

The global logger can be replaced with a custom logger using the `Export` function:

```go
customLogger, _ := log.New("release", "/custom/path", log.LstdFlags)
log.Export(customLogger)
```

Sources: [log/log.go:126-153](), [log/example_test.go:16-28]()

## Usage Patterns

### Basic Logging

The simplest usage is to call the global logging functions with a format string and arguments:

```go
log.Debug("Processing request: %v", request)
log.Release("Player count: %d", playerCount)
log.Error("Error handling message: %v", err)
```

Sources: [log/example_test.go:9-14]()

### File-Based Logging

To log to files rather than standard output, create a logger with a pathname:

```mermaid
flowchart TD
    A["Application Start"] --> B["Create Logger with Pathname"]
    B --> C["Generate Timestamped Filename"]
    C --> D["Create Log File"]
    D --> E["Initialize Logger"]
    E --> F["Log Messages"]
    G["Application Shutdown"] --> H["Close Logger"]
    H --> I["Close Log File"]
```

The log filename format is `YYYYMMDD_HH_MM_SS.log`, containing the date and time when the logger was created.

Sources: [log/log.go:53-73]()

### Custom Logger Instances

For more fine-grained control, create custom logger instances for different components:

```go
gameLogger, _ := log.New("debug", "logs/game", log.LstdFlags)
networkLogger, _ := log.New("release", "logs/network", log.LstdFlags)

gameLogger.Debug("Game state updated")
networkLogger.Release("Connection established")
```

Sources: [log/example_test.go:16-24]()

## Integration with Leaf Framework

The logging system is used throughout the Leaf framework to provide information about the server's operation:

1. **Server Startup/Shutdown**: Outputs information when the server starts or shuts down
2. **Module Lifecycle**: Logs information about module initialization and destruction
3. **Network Events**: Records connection and disconnection events
4. **Error Handling**: Reports errors occurring during server operation

### Configuration in LeafServer

In the LeafServer example, logging is configured through the `bin/conf/server.json` file:

```json
{
    "LogLevel": "debug",
    "LogPath": "",
    "TCPAddr": "127.0.0.1:3563",
    "WSAddr": "127.0.0.1:3653",
    "MaxConnNum": 20000
}
```

- `LogLevel`: Sets the minimum log level to output ("debug", "release", "error", or "fatal")
- `LogPath`: Specifies the directory for log files (empty string for console output only)

Sources: [TUTORIAL_ZH.md:461-474](), [TUTORIAL_EN.md:458-471]()

## Best Practices

Here are some recommended practices for effective logging in Leaf applications:

1. **Choose Appropriate Levels**:
   - Use `Debug` for detailed information useful during development
   - Use `Release` for important production information
   - Use `Error` for error conditions that allow recovery
   - Use `Fatal` only for critical errors requiring server shutdown

2. **Include Contextual Information**:
   - Log user IDs, request IDs, and other contextual data
   - Include enough information to understand the state when an error occurs

3. **Structured Logging**:
   - Use a consistent format for log messages
   - Consider implementing structured logging patterns

4. **Performance Considerations**:
   - Be mindful of logging in high-frequency code paths
   - Use conditional logging for verbose debug information

## Conclusion

The Leaf logging system provides a simple yet powerful way to record application events at different severity levels. By understanding and properly configuring the logging system, developers can gain valuable insights into their application's behavior and more easily diagnose issues when they occur.

---

# Page: Console & Commands

# Console & Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- console/command.go
- console/console.go

</details>



The Console & Commands system in Leaf provides a remote management interface for monitoring and controlling the game server at runtime. It enables administrators to connect to the server via TCP and execute commands for tasks such as performance profiling, server monitoring, and custom administrative operations without requiring server restarts.

## Architecture Overview

The console system in Leaf consists of a TCP server that accepts connections from administrators and processes text commands. Commands can be built-in (provided by Leaf) or custom (registered by the application).

### Console Components

```mermaid
graph TD
    A["Administrator"] -->|"TCP Connection"| B["TCP Server"]
    B -->|"Creates"| C["Agent"]
    C -->|"Reads commands"| D["Command Processor"]
    D -->|"Looks up"| E["Command Registry"]
    E -->|"Returns Command"| D
    D -->|"Executes"| F["Command.run()"]
    F -->|"Returns output"| D
    D -->|"Writes output"| A
    
    E -->|"Contains"| G["Built-in Commands"]
    E -->|"Contains"| H["External Commands"]
    H -->|"Calls"| I["Module's ChanRPC Server"]
```

Sources: [console/console.go:1-84](), [console/command.go:1-216]()

### Command Processing Flow

```mermaid
sequenceDiagram
    participant Admin as Administrator
    participant Server as Console TCP Server
    participant Agent as Console Agent
    participant Registry as Command Registry
    participant Cmd as Command Implementation
    participant Module as Game Module

    Admin->>Server: Connect to console port
    Server->>Agent: Create new agent
    
    loop Command Processing
        Agent->>Admin: Send prompt (if configured)
        Admin->>Agent: Send command text
        Agent->>Agent: Parse command and arguments
        Agent->>Registry: Look up command by name
        Registry->>Agent: Return Command interface
        
        alt Built-in Command
            Agent->>Cmd: run(args)
            Cmd->>Agent: Return result string
        else External Command
            Agent->>Cmd: run(args)
            Cmd->>Module: Call ChanRPC method
            Module->>Cmd: Return result
            Cmd->>Agent: Return formatted output
        end
        
        Agent->>Admin: Send command output
    end
    
    Admin->>Agent: Send "quit"
    Agent->>Server: Close connection
```

Sources: [console/console.go:39-83](), [console/command.go:43-59]()

## Configuration and Initialization

The console system is disabled by default. To enable it, you need to set the `ConsolePort` value in your configuration.

```go
// In your configuration file
ConsolePort = 8888  // Set to 0 to disable
ConsolePrompt = ">>> "  // Optional command prompt
```

To initialize the console system:

```go
import "github.com/name5566/leaf/console"

func main() {
    // Initialize the console
    console.Init()
    defer console.Destroy()
    
    // Rest of your application...
}
```

Sources: [console/console.go:14-26](), [console/console.go:28-32]()

## Built-in Commands

Leaf provides several built-in commands for common administrative tasks:

### help

Displays help information for all registered commands.

```
help
```

Example output:
```
Commands:
help - this help text
cpuprof - CPU profiling for the current process
prof - writes a pprof-formatted snapshot
quit - exit console
```

Sources: [console/command.go:80-98]()

### cpuprof

Controls CPU profiling for the current process.

```
cpuprof start|stop
```

Options:
- `start` - Starts CPU profiling and writes data to a file
- `stop` - Stops the current CPU profile

The generated profile file can be analyzed using Go's pprof tool.

Sources: [console/command.go:100-143]()

### prof

Creates different types of profiles for performance analysis.

```
prof goroutine|heap|thread|block
```

Options:
- `goroutine` - Stack traces of all current goroutines
- `heap` - A sampling of all heap allocations
- `thread` - Stack traces that led to the creation of new OS threads
- `block` - Stack traces that led to blocking on synchronization primitives

Sources: [console/command.go:158-215]()

## Custom Commands

You can extend the console with your own commands by registering them before initializing the console system. This is particularly useful for adding game-specific administrative functions.

### Registering Custom Commands

Custom commands are registered using the `console.Register` function:

```go
import (
    "github.com/name5566/leaf/chanrpc"
    "github.com/name5566/leaf/console"
)

func init() {
    // Create a ChanRPC server if you don't already have one
    server := chanrpc.NewServer(10)
    
    // Register the command handler function
    server.Register("myCommandHandler", func(args []interface{}) (interface{}, error) {
        // Process the command
        // args contains the command arguments as strings
        
        // Return a string result
        return "Command executed successfully", nil
    })
    
    // Register the command to the console
    console.Register(
        "mycommand",                      // Command name
        "performs a custom operation",    // Help text
        "myCommandHandler",               // Handler function name
        server                            // ChanRPC server
    )
}
```

When `mycommand` is executed in the console, the `myCommandHandler` function will be called via the ChanRPC server.

Sources: [console/command.go:29-59](), [console/command.go:62-77]()

## Implementation Details

### Command Interface

All commands in the console system implement the `Command` interface:

```go
type Command interface {
    // Returns the command name
    name() string
    
    // Returns the help text
    help() string
    
    // Executes the command with the given arguments
    run(args []string) string
}
```

The `run` method takes arguments as strings and returns a string result that is sent back to the console client.

Sources: [console/command.go:20-27]()

### Console Agent

For each connection to the console, an agent is created to handle command input and output:

```go
type Agent struct {
    conn   *network.TCPConn
    reader *bufio.Reader
}
```

The agent reads commands from the connection, processes them using the command registry, and writes results back to the connection.

Sources: [console/console.go:34-83]()

## Example Usage

Here's how to connect to and use the console:

1. Connect to the console using a TCP client (like telnet):
   ```
   telnet localhost 8888
   ```

2. Get help:
   ```
   help
   ```

3. Start CPU profiling:
   ```
   cpuprof start
   ```

4. Create a heap profile:
   ```
   prof heap
   ```

5. Run custom commands:
   ```
   mycommand arg1 arg2
   ```

6. Exit the console:
   ```
   quit
   ```

## Security Considerations

The console system binds to localhost by default, which means it can only be accessed from the machine running the server. This is intentional for security reasons. If remote access is needed, consider using SSH tunneling rather than changing the binding address.

Sources: [console/console.go:20]()

## Profile Output

All profiling data is written to files in the directory specified by `conf.ProfilePath`. The file names include a timestamp to avoid overwriting previous profiles.

Sources: [console/command.go:145-155](), [console/command.go:190-200]()

---

# Page: Go Utilities

# Go Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- go/example_test.go
- go/go.go
- util/example_test.go
- util/map.go
- util/rand.go

</details>



This page documents the Go utilities component of the Leaf framework, which provides specialized mechanisms for managing goroutines safely and efficiently. These utilities solve common problems when working with goroutines such as error recovery, structured concurrency, and sequential execution guarantees.

For general utility functions like random number generation and map operations, see [Utilities](#7).

## Overview

The Go utilities in Leaf framework address several challenges of working with native Go goroutines:

1. Error recovery - capturing and logging panics in goroutines
2. Structured concurrency - waiting for all goroutines to complete before server shutdown
3. Result handling - easily accessing results from goroutine execution
4. Execution ordering - enforcing sequential execution when needed

```mermaid
flowchart TD
    A["Go Module"] --> B["Core Components"]
    B --> C["Go Structure"]
    B --> D["LinearContext"]
    
    C --> E["Error Recovery"]
    C --> F["Callback System"]
    C --> G["Resource Management"]
    
    D --> H["Sequential Execution"]
    D --> I["Thread Safety"]
</flowchart>

Sources: [go/go.go:12-21](), [TUTORIAL_ZH.md:390-399](), [TUTORIAL_EN.md:396-404]()

## Core Components

The Go utilities are primarily implemented in two main structures:

```mermaid
classDiagram
    class Go {
        +chan func() ChanCb
        -int pendingGo
        +New(int l) *Go
        +Go(func() f, func() cb)
        +Cb(func() cb)
        +Close()
        +Idle() bool
        +NewLinearContext() *LinearContext
    }
    
    class LinearContext {
        -Go* g
        -list.List* linearGo
        -sync.Mutex mutexLinearGo
        -sync.Mutex mutexExecution
        +Go(func() f, func() cb)
    }
    
    Go --> LinearContext : creates
</flowchart>

Sources: [go/go.go:12-21](), [go/go.go:29-122]()

### Go Structure

The `Go` structure is the primary component that manages the safe execution of goroutines:

```go
type Go struct {
    ChanCb    chan func()
    pendingGo int
}
```

Key features of the `Go` structure:
- `ChanCb`: Channel for callback functions that execute after goroutine completion
- `pendingGo`: Counter to track the number of active goroutines
- Error recovery through deferred panic handling

Sources: [go/go.go:12-15]()

### LinearContext Structure

The `LinearContext` structure ensures goroutines execute in a sequential order:

```go
type LinearContext struct {
    g              *Go
    linearGo       *list.List
    mutexLinearGo  sync.Mutex
    mutexExecution sync.Mutex
}
```

Key components:
- Reference to parent `Go` instance
- Linked list to maintain order of goroutines
- Mutexes to ensure thread safety and sequential execution

Sources: [go/go.go:17-27]()

## Basic Usage

### Creating a Go Instance

To use the Go utilities, first create a `Go` instance:

```go
import "github.com/name5566/leaf/go"

// Create a new Go instance with buffer for 10 callbacks
g := g.New(10)
```

The parameter to `New()` specifies the buffer size for the callback channel.

Sources: [go/go.go:29-33](), [go/example_test.go:10]()

### Running Goroutines

The `Go` method executes a function in a new goroutine and handles its callback:

```go
var result int

// First function runs in a separate goroutine
g.Go(func() {
    // Perform calculation
    result = 1 + 1
}, func() {
    // Callback function runs in the original goroutine
    fmt.Println(result) // Prints "2"
})
```

The first function is executed in a new goroutine, and the second function (callback) is queued to be executed after the goroutine completes.

Sources: [go/go.go:35-54](), [go/example_test.go:13-19]()

### Handling Callbacks

Callbacks are placed in the `ChanCb` channel and need to be processed:

```go
// Process a single callback
g.Cb(<-g.ChanCb)
```

The `Cb` method executes the callback and decrements the `pendingGo` counter.

Sources: [go/go.go:56-73](), [go/example_test.go:21]()

### Closing the Go Instance

When shutting down, use the `Close` method to ensure all pending callbacks are processed:

```go
// Process all pending callbacks and clean up
g.Close()
```

This method waits for all goroutines to complete their callbacks before returning.

Sources: [go/go.go:75-79](), [go/example_test.go:30]()

## Error Recovery

One of the key benefits of the Go utilities is automatic error recovery. If a panic occurs within a goroutine, it is captured, logged, and doesn't crash the entire server:

```mermaid
sequenceDiagram
    participant M as "Main Goroutine"
    participant G as "Go Structure"
    participant W as "Worker Goroutine"
    
    M->>G: Go(workFunc, callbackFunc)
    G->>W: Create and start
    Note over W: defer error recovery
    
    alt No Error
        W->>W: Execute workFunc
        W->>G: Queue callback
        G->>M: <-ChanCb
        M->>G: Cb(callback)
        G->>M: Execute callback
    else Panic Occurs
        W->>W: Panic in workFunc
        W->>W: Recover panic
        W->>G: Log error
        W->>G: Still queue callback
        G->>M: <-ChanCb
        M->>G: Cb(callback)
        G->>M: Execute callback
    end
</flowchart>

Sources: [go/go.go:38-50](), [TUTORIAL_ZH.md:395-398](), [TUTORIAL_EN.md:399-403]()

## Linear Execution

The `LinearContext` ensures goroutines execute in the order they were created:

```mermaid
sequenceDiagram
    participant M as "Main Goroutine"
    participant L as "LinearContext"
    participant G1 as "Goroutine 1"
    participant G2 as "Goroutine 2"
    
    M->>L: Go(func1, callback1)
    L->>L: Add to linearGo list
    L->>G1: Create and start
    G1->>G1: Acquire mutexExecution
    G1->>G1: Execute func1
    
    M->>L: Go(func2, callback2)
    L->>L: Add to linearGo list
    L->>G2: Create and start
    G2->>G2: Wait for mutexExecution
    
    G1->>G1: Complete func1
    G1->>G1: Release mutexExecution
    G2->>G2: Acquire mutexExecution
    G2->>G2: Execute func2
    G2->>G2: Complete func2
    G2->>G2: Release mutexExecution
</flowchart>

Sources: [go/go.go:85-122](), [go/example_test.go:38-70]()

### Using LinearContext

Create a `LinearContext` from a `Go` instance:

```go
// Create a linear context
c := g.NewLinearContext()

// Functions will execute sequentially
c.Go(func() {
    // First function executes completely
    time.Sleep(time.Second / 2)
    fmt.Println("1")
}, nil)

c.Go(func() {
    // Second function waits for first to complete
    fmt.Println("2")
}, nil)

// Output will be:
// 1
// 2
```

In contrast, when using regular `Go()` calls, the functions may execute in parallel:

```go
// These might execute in any order
g.Go(func() {
    time.Sleep(time.Second / 2)
    fmt.Println("1")
}, nil)

g.Go(func() {
    fmt.Println("2")
}, nil)

// Output might be:
// 2
// 1
```

Sources: [go/example_test.go:38-70]()

## Practical Applications

### Resource-Safe Goroutines

The Go utilities ensure resources are properly released and errors are logged:

```go
// Safe database operation
g.Go(func() {
    // Connect to database
    // If this panics, it will be recovered
    result = dbQuery()
}, func() {
    // This will run even if the goroutine panics
    processResult(result)
})
```

### Sequential Operations

LinearContext is useful for operations that must happen in a specific order:

```go
c := g.NewLinearContext()

// User data processing pipeline
c.Go(func() {
    // Step 1: Load user data
}, nil)

c.Go(func() {
    // Step 2: Process data
}, nil)

c.Go(func() {
    // Step 3: Save results
}, nil)
```

### Inter-Module Communication

In the Leaf framework, Go utilities are often used with ChanRPC for safe inter-module communication:

```mermaid
flowchart TD
    A["Module A"] -->|"Go()"| B["Safe Goroutine"]
    B -->|"Process"| C["Data"]
    B -->|"ChanRPC.Call()"| D["Module B"]
    D -->|"Result"| E["Callback"]
</flowchart>

Sources: [TUTORIAL_ZH.md:400-431](), [TUTORIAL_EN.md:406-436]()

## Comparison with Native Go

| Feature | Native Goroutines | Leaf Go Utilities |
|---------|-------------------|-------------------|
| Error Handling | Panics crash the server | Panics are recovered and logged |
| Resource Cleanup | Manual implementation needed | Automatic through callback system |
| Sequential Execution | Manual coordination required | Built-in with LinearContext |
| Result Retrieval | Channels or shared memory | Callback function with captured variables |
| Shutdown Handling | Manual coordination | Automatic with Close() |

Sources: [TUTORIAL_ZH.md:390-399](), [TUTORIAL_EN.md:396-404]()

## Best Practices

1. **Always process callbacks**: Either call `Cb(<-g.ChanCb)` for each goroutine or use `Close()` to process all pending callbacks.

2. **Avoid shared state**: Use the callback function to safely access results from the goroutine instead of sharing variables across goroutines.

3. **Use LinearContext only when necessary**: LinearContext provides sequential execution but limits concurrency. Only use it when operations must occur in a specific order.

4. **Proper buffer size**: When creating a Go instance with `New(bufferSize)`, choose an appropriate buffer size based on the expected number of concurrent goroutines.

5. **Check for idle state**: Use the `Idle()` method to check if all goroutines have completed.

Sources: [go/go.go:81-83](), [go/example_test.go:9-36]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- cluster/cluster.go
- conf/conf.go

</details>



The Configuration system in Leaf provides a centralized way to manage application settings across different modules. This page documents how configuration is defined, loaded, and used within the Leaf framework.

## Overview

Leaf's configuration system is designed to be simple yet flexible. It primarily consists of:

1. Global configuration variables defined in the `conf` package
2. JSON configuration files for runtime configuration
3. Integration points where configuration settings are applied throughout the framework

Configuration settings cover various aspects of the framework including logging, networking, console management, and cluster coordination.

Sources: [conf/conf.go:1-20]()

## Configuration Components

```mermaid
flowchart TD
    A["Configuration System"]
    A --> B["Global Variables"]
    A --> C["JSON Config Files"]
    A --> D["Module-specific Config"]
    
    B --> B1["Logging Settings"]
    B --> B2["Console Settings"]
    B --> B3["Cluster Settings"]
    B --> B4["Network Settings"]
    
    C --> C1["server.json"]
    
    D --> D1["Module Initialization"]
    D --> D2["Runtime Configuration"]
```

Sources: [conf/conf.go:1-20](), [cluster/cluster.go:1-66]()

## Global Configuration Variables

Leaf defines a set of global variables in the `conf` package that store configuration values used throughout the framework.

```mermaid
classDiagram
    class "conf package" {
        +LenStackBuf int
        +LogLevel string
        +LogPath string
        +LogFlag int
        +ConsolePort int
        +ConsolePrompt string
        +ProfilePath string
        +ListenAddr string
        +ConnAddrs []string
        +PendingWriteNum int
    }
```

### Logging Configuration

The following variables control the logging behavior:

| Variable    | Type   | Description                                                  |
|-------------|--------|--------------------------------------------------------------|
| `LogLevel`  | string | Determines which log messages are output (debug, release, error, fatal) |
| `LogPath`   | string | Directory where log files will be stored                     |
| `LogFlag`   | int    | Controls log format (e.g., including file name and line number) |

The `LogLevel` setting filters log messages based on their severity:
- Debug: Non-critical detailed information
- Release: Important operational information
- Error: Error conditions
- Fatal: Critical errors that cause the application to terminate

Setting `LogFlag` to `log.Lshortfile` will include the file name and line number in log entries.

Sources: [conf/conf.go:6-9](), [TUTORIAL_ZH.md:452-476](), [TUTORIAL_EN.md:458-479]()

### Console Configuration

The console system provides a remote command interface for managing the server:

| Variable        | Type   | Default | Description                                 |
|-----------------|--------|---------|---------------------------------------------|
| `ConsolePort`   | int    |         | Port number for console connections         |
| `ConsolePrompt` | string | "Leaf# "| Command prompt displayed in console         |
| `ProfilePath`   | string |         | Path for saving profiling information       |

Sources: [conf/conf.go:11-14]()

### Cluster Configuration

Cluster configuration coordinates communication between multiple Leaf servers:

| Variable           | Type     | Description                                          |
|--------------------|----------|------------------------------------------------------|
| `ListenAddr`       | string   | Address the server listens on for cluster connections |
| `ConnAddrs`        | []string | Addresses of other servers to connect to             |
| `PendingWriteNum`  | int      | Size of the pending write queue for connections      |

Sources: [conf/conf.go:16-19](), [cluster/cluster.go:10-41]()

## Configuration Files

Leaf typically loads configuration from JSON files located in the `bin/conf` directory. The main configuration file is usually named `server.json`.

### Example Configuration File

A typical `server.json` file might look like:

```json
{
    "LogLevel": "debug",
    "LogPath": "",
    "TCPAddr": "127.0.0.1:3563",
    "WSAddr": "127.0.0.1:3653",
    "MaxConnNum": 20000
}
```

This configuration:
- Sets the log level to "debug"
- Doesn't specify a log path (logs will be output to console)
- Sets up a TCP server at 127.0.0.1:3563
- Sets up a WebSocket server at 127.0.0.1:3653
- Limits the maximum number of connections to 20,000

Sources: [TUTORIAL_ZH.md:265-279](), [TUTORIAL_EN.md:272-279]()

## Configuration Loading Process

The following diagram illustrates how configuration is loaded and applied in a Leaf application:

```mermaid
sequenceDiagram
    participant ConfigFiles as "Config Files"
    participant AppInit as "Application Initialization"
    participant ConfModule as "conf Package"
    participant Modules as "Framework Modules"
    
    AppInit->>ConfigFiles: Read server.json
    ConfigFiles-->>AppInit: Configuration data
    AppInit->>ConfModule: Set global variables
    
    AppInit->>Modules: Initialize with config
    
    Modules->>ConfModule: Read configuration values
    ConfModule-->>Modules: Current settings
```

Sources: [cluster/cluster.go:15-41]()

## Using Configuration In Modules

Modules in the Leaf framework access configuration through the global variables defined in the `conf` package. Here's an example of how the cluster module uses configuration values:

```mermaid
flowchart TD
    A["cluster.Init()"]
    B["conf.ListenAddr"]
    C["conf.ConnAddrs"]
    D["conf.PendingWriteNum"]
    E["network.TCPServer"]
    F["network.TCPClient"]
    
    A --> B
    A --> C
    A --> D
    
    B -- "If not empty" --> E
    C -- "For each address" --> F
    D --> E
    D --> F
```

When the `cluster.Init()` function is called:
1. It checks if `conf.ListenAddr` is set
2. If so, it creates and starts a TCP server with that address
3. For each address in `conf.ConnAddrs`, it creates and starts a TCP client
4. The `conf.PendingWriteNum` value is used to configure both the server and clients

Sources: [cluster/cluster.go:15-41]()

## Best Practices

1. **Centralized Configuration**: Keep all configuration in the designated JSON files rather than hardcoding values throughout your code.

2. **Environment-Specific Configuration**: Create different configuration files for development, testing, and production environments.

3. **Consistent Access**: Always access configuration through the `conf` package rather than maintaining separate configuration values in individual modules.

4. **Validation**: Validate configuration values during application startup to catch errors early.

5. **Documentation**: Document all configuration options to ensure team members understand available settings.

6. **Minimal Defaults**: Provide sensible defaults for all configuration options to make getting started easier.

7. **Secure Sensitive Values**: For production deployments, consider keeping sensitive configuration values (like database credentials) in environment variables or secure storage solutions.

Sources: [conf/conf.go:1-20](), [cluster/cluster.go:15-41]()

## Related Pages

For information about the logging system that uses these configuration settings, see [Logging System](#7.2).

For information about the console system that uses these configuration settings, see [Console & Commands](#7.3).