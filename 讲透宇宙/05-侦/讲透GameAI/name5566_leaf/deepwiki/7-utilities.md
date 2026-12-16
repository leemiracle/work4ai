<!-- source: DeepWiki mcp.deepwiki.com · repo name5566/leaf · page 7 Utilities · fetched 2026-11-12 -->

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

