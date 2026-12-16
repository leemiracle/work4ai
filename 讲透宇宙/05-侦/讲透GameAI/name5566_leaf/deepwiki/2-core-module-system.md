<!-- source: DeepWiki mcp.deepwiki.com · repo name5566/leaf · page 2 Core Module System · fetched 2026-11-12 -->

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

