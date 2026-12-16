<!-- source: DeepWiki mcp.deepwiki.com · repo tinygo-org/tinygo · page 3 Runtime System · fetched 2026-11-17 -->

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/asserts.go](compiler/asserts.go)
- [compiler/map.go](compiler/map.go)
- [src/internal/gclayout/gclayout.go](src/internal/gclayout/gclayout.go)
- [src/internal/task/task.go](src/internal/task/task.go)
- [src/internal/task/task_asyncify.go](src/internal/task/task_asyncify.go)
- [src/internal/task/task_stack.go](src/internal/task/task_stack.go)
- [src/runtime/hashmap.go](src/runtime/hashmap.go)
- [src/runtime/panic.go](src/runtime/panic.go)
- [src/runtime/runtime.go](src/runtime/runtime.go)
- [src/runtime/runtime_arm7tdmi.go](src/runtime/runtime_arm7tdmi.go)
- [src/runtime/runtime_atsamd21.go](src/runtime/runtime_atsamd21.go)
- [src/runtime/runtime_atsamd51.go](src/runtime/runtime_atsamd51.go)
- [src/runtime/runtime_cortexm.go](src/runtime/runtime_cortexm.go)
- [src/runtime/runtime_cortexm_qemu.go](src/runtime/runtime_cortexm_qemu.go)
- [src/runtime/runtime_fe310.go](src/runtime/runtime_fe310.go)
- [src/runtime/runtime_fe310_baremetal.go](src/runtime/runtime_fe310_baremetal.go)
- [src/runtime/runtime_fe310_qemu.go](src/runtime/runtime_fe310_qemu.go)
- [src/runtime/runtime_nrf.go](src/runtime/runtime_nrf.go)
- [src/runtime/runtime_stm32.go](src/runtime/runtime_stm32.go)
- [src/runtime/runtime_unix.go](src/runtime/runtime_unix.go)
- [src/runtime/scheduler.go](src/runtime/scheduler.go)
- [src/runtime/scheduler_cooperative.go](src/runtime/scheduler_cooperative.go)
- [src/runtime/scheduler_none.go](src/runtime/scheduler_none.go)
- [src/runtime/slice.go](src/runtime/slice.go)
- [src/runtime/time.go](src/runtime/time.go)
- [testdata/map.go](testdata/map.go)
- [testdata/map.txt](testdata/map.txt)
- [testdata/slice.go](testdata/slice.go)
- [testdata/slice.txt](testdata/slice.txt)

</details>



The TinyGo Runtime System provides the core runtime functionality needed to execute Go programs on constrained environments. It manages memory, handles errors, schedules goroutines, and interacts with platform-specific hardware. Unlike the standard Go runtime, TinyGo's runtime is optimized for small memory footprints and efficient operation on embedded systems and WebAssembly targets. For more information about memory management and garbage collection specifically, see [Memory Management and Garbage Collection](#3.1).

## Runtime System Architecture

```mermaid
graph TD
    subgraph "TinyGo Runtime System"
        Runtime["Core Runtime"]
        Memory["Memory Management"]
        ErrorHandling["Error Handling"]
        Scheduler["Scheduler"]
        PlatformRT["Platform-specific Runtime"]
        
        Runtime --- Memory
        Runtime --- ErrorHandling
        Runtime --- Scheduler
        Runtime --- PlatformRT
        
        Memory --> HashMap["HashMap Implementation"]
        Memory --> MemOps["Memory Operations"]
        
        ErrorHandling --> Panic["Panic Mechanism"]
        ErrorHandling --> Defer["Defer/Recover"]
        
        Scheduler --> TaskMgmt["Task Management"]
        Scheduler --> Goroutines["Goroutine Implementation"]
        
        PlatformRT --> TimeManagement["Time Management"]
        PlatformRT --> HardwareInit["Hardware Initialization"]
    end
    
    Runtime -.-> Hardware["Hardware"]
    PlatformRT -.-> Hardware
```

Sources: [src/runtime/runtime.go](), [src/runtime/panic.go](), [src/runtime/scheduler.go](), [src/runtime/hashmap.go]()

## Core Runtime Functions

The core TinyGo runtime implements essential low-level functionality needed by all Go programs, regardless of target platform:

```mermaid
graph LR
    subgraph "Core Runtime Functions"
        direction LR
        MemCpy["memcpy()"]
        MemMove["memmove()"]
        MemZero["memzero()"]
        MemEqual["memequal()"]
        SystemInfo["GOMAXPROCS/GOROOT"]
        Time["Time Functions"]
    end
```

### Memory Operations

The runtime provides fundamental memory operations required for Go programs:

- **memcpy**: Copies memory from src to dst (non-overlapping regions)
- **memmove**: Moves memory from src to dst (handles overlapping regions)
- **memzero**: Sets memory to zero
- **memequal**: Compares memory regions for equality

These operations serve as the building blocks for higher-level memory management functions used throughout the compiler.

Sources: [src/runtime/runtime.go:29-64]()

### System Information

The runtime provides basic system information functions:

- `GOMAXPROCS`: Returns the maximum number of processors (always 1 in TinyGo)
- `GOROOT`: Returns the Go root directory
- `nanotime`: Returns the current time in nanoseconds

Sources: [src/runtime/runtime.go:18-26](), [src/runtime/runtime.go:67-69]()

## Memory Management

### Hash Map Implementation

TinyGo implements its own hash map type to support Go's `map` type. The implementation is optimized for small memory footprints and efficiency.

```mermaid
classDiagram
    class hashmap {
        +unsafe.Pointer buckets
        +uintptr seed
        +uintptr count
        +uintptr keySize
        +uintptr valueSize
        +uint8 bucketBits
        +func keyEqual
        +func keyHash
    }
    
    class hashmapBucket {
        +[8]uint8 tophash
        +*hashmapBucket next
        +// followed by keys and values
    }
    
    class hashmapIterator {
        +unsafe.Pointer buckets
        +uintptr numBuckets
        +uintptr bucketNumber
        +uintptr startBucket
        +*hashmapBucket bucket
        +uint8 bucketIndex
        +uint8 startIndex
        +bool wrapped
    }
    
    hashmap --> hashmapBucket : contains
    hashmap --> hashmapIterator : iterates
```

The hash map supports different key types with specialized implementations:

1. **Binary keys**: For simple comparable types (integers, pointers)
2. **String keys**: Optimized for string keys (common case)
3. **Interface keys**: For complex or non-comparable types

Key operations include:
- **Set**: Add or update a key-value pair
- **Get**: Retrieve a value by key
- **Delete**: Remove a key-value pair
- **Next**: Iterate over map entries

Sources: [src/runtime/hashmap.go:15-653](), [compiler/map.go:12-337]()

## Error Handling System

TinyGo's error handling system implements Go's panic, defer, and recover mechanisms with optimizations for constrained environments.

```mermaid
sequenceDiagram
    participant App as "Go Code"
    participant Panic as "Panic System"
    participant DeferFrame as "Defer Frame"
    participant Runtime as "Runtime System"
    
    Note over App: Error occurs
    App->>Panic: panic(value)
    
    alt supports recover
        Panic->>DeferFrame: Check for defer frame
        alt defer frame exists
            Panic->>DeferFrame: Store panic value
            Panic->>DeferFrame: Set Panicking=true
            Panic->>DeferFrame: Jump to defer frame
            DeferFrame->>App: Execute deferred functions
            
            opt recover called
                App->>DeferFrame: _recover()
                DeferFrame->>App: Return panic value
                DeferFrame->>App: Resume normal execution
            end
        else no defer frame
            Panic->>Runtime: Print panic message
            Runtime->>Runtime: abort()
        end
    else no recover support
        Panic->>Runtime: Print panic message
        Runtime->>Runtime: abort()
    end
```

### Panic Mechanism

The panic system (`_panic`) handles runtime errors and explicit panics:

1. When a panic occurs, it checks if recover is supported and not in an interrupt
2. If a defer frame exists, it stores the panic value and jumps to the defer frame
3. Otherwise, it prints the panic message and aborts

Different panic strategies are supported based on compilation flags:
- **Print**: Default strategy that prints the error and aborts
- **Trap**: Generates a trap instruction for debugging

Sources: [src/runtime/panic.go:53-82](), [src/runtime/panic.go:179-228]()

### Defer and Recover

The defer/recover system uses a linked list of defer frames:

- **Defer frames**: Stack-allocated structures containing information about deferred calls
- **setupDeferFrame**: Called at the start of functions with defers
- **destroyDeferFrame**: Called before returning from functions with defers
- **_recover**: Implements the recover() builtin to catch panics

Sources: [src/runtime/panic.go:36-176]()

## Scheduler System

TinyGo supports different scheduler implementations based on target requirements:

```mermaid
graph TD
    subgraph "Scheduler System"
        SchConfig["Scheduler Configuration"]
        SchConfig -->|"-scheduler=none"| NoScheduler["No Scheduler"]
        SchConfig -->|"-scheduler=tasks"| TaskScheduler["Cooperative Task Scheduler"]
        SchConfig -->|"-scheduler=asyncify"| AsyncifyScheduler["Asyncify Scheduler"]
        
        TaskScheduler --> RunQueue["Run Queue"]
        TaskScheduler --> SleepQueue["Sleep Queue"]
        TaskScheduler --> TimerQueue["Timer Queue"]
        
        AsyncifyScheduler --> AsyncifyStack["Asyncify Stack Management"]
    end
```

### No Scheduler

The simplest configuration is no scheduler (`scheduler.none`), which runs the program directly without goroutine support:

- Calls `initAll()` and `main()` directly
- No concurrency support
- Minimal runtime overhead

Sources: [src/runtime/scheduler_none.go:12-22]()

### Cooperative Scheduler

For targets supporting lightweight concurrency, TinyGo provides a cooperative round-robin scheduler:

- **Task management**: Goroutines are represented as tasks
- **Run queue**: Tasks ready to execute
- **Sleep queue**: Tasks waiting for a specific time
- **Timer queue**: Timers waiting to execute

Tasks can:
- Be scheduled for execution
- Sleep for a duration
- Yield to other tasks
- Block on operations

Sources: [src/runtime/scheduler_cooperative.go:8-257](), [src/internal/task/task.go:7-58](), [src/internal/task/task_stack.go:12-116]()

## Platform-specific Runtime

TinyGo's runtime system includes platform-specific implementations for different hardware targets:

```mermaid
graph LR
    subgraph "Platform-specific Runtime"
        direction LR
        Time["Time Management"]
        Init["Platform Initialization"]
        IO["I/O Handling"]
    end
    
    subgraph "Platforms"
        Unix["Unix/Linux"]
        CortexM["Cortex-M"]
        NRF["Nordic nRF"]
        ATSAMD["ATSAMD21/51"]
        RISCV["RISC-V/FE310"]
    end
    
    Time --> Unix
    Time --> CortexM
    Time --> NRF
    Time --> ATSAMD
    Time --> RISCV
    
    Init --> Unix
    Init --> CortexM
    Init --> NRF
    Init --> ATSAMD
    Init --> RISCV
    
    IO --> Unix
    IO --> CortexM
    IO --> NRF
    IO --> ATSAMD
    IO --> RISCV
```

### Time Management

Each platform implements time-related functions with platform-appropriate mechanisms:

| Function | Purpose |
|----------|---------|
| `ticks()` | Returns monotonically increasing time value |
| `sleepTicks(d)` | Sleeps for the specified duration |
| `ticksToNanoseconds()` | Converts platform ticks to nanoseconds |
| `nanosecondsToTicks()` | Converts nanoseconds to platform ticks |

Sources: [src/runtime/runtime_nrf.go:69-130](), [src/runtime/runtime_atsamd51.go:251-266](), [src/runtime/runtime_unix.go:220-271](), [src/runtime/runtime_fe310.go:125-145]()

### Platform Initialization

Each platform implements initialization code that runs before the Go program:

- **Clock configuration**: Sets up system clocks
- **Memory setup**: Initializes .data and .bss sections
- **Peripheral initialization**: Configures hardware peripherals
- **Timer setup**: Initializes timing functionality

Sources: [src/runtime/runtime_nrf.go:20-47](), [src/runtime/runtime_atsamd51.go:16-38](), [src/runtime/runtime_fe310.go:19-47](), [src/runtime/runtime_cortexm.go:24-40]()

### I/O Functions

Basic I/O operations are platform-specific:

- **putchar**: Outputs a single byte (typically to UART)
- **getchar**: Reads a single byte (typically from UART)
- **buffered**: Returns the number of bytes available to read

Sources: [src/runtime/runtime_nrf.go:64-78](), [src/runtime/runtime_atsamd51.go:36-51](), [src/runtime/runtime_fe310.go:107-121]()

## Integration with TinyGo Components

The Runtime System integrates with other core components of TinyGo:

```mermaid
graph TD
    subgraph "TinyGo Architecture"
        Compiler["Compiler Pipeline"]
        Runtime["Runtime System"]
        GC["Garbage Collection"]
        HAL["Hardware Abstraction Layer"]
        BuildSystem["Build System"]
        
        Compiler --> Runtime
        Runtime --> GC
        Runtime --> HAL
        BuildSystem --> Runtime
        
        Runtime --> MapSupport["Map Support"]
        Runtime --> ErrorHandling["Error Handling"]
        Runtime --> TaskSystem["Task/Goroutine System"]
        Runtime --> TimeManagement["Time Management"]
    end
```

The runtime system provides the foundation for TinyGo programs by managing:

1. **Memory**: Allocation, deallocation, map operations
2. **Errors**: Panic, defer, recover mechanisms
3. **Concurrency**: Goroutine scheduling and synchronization
4. **Time**: Sleep, timing, and delays
5. **Platform interface**: Hardware interactions

Sources: Architecture Overview Diagrams

## Summary

The TinyGo Runtime System is a lightweight, efficient implementation of the Go runtime designed for constrained environments. It provides the essential functionality needed by Go programs while maintaining a small memory footprint and efficient execution. The runtime adapts to different platforms and scheduler configurations, enabling TinyGo to target a wide range of embedded systems, WebAssembly, and other environments where code size and resource usage are critical.

Sources: [src/runtime/runtime.go](), [src/runtime/panic.go](), [src/runtime/scheduler.go](), [src/runtime/hashmap.go](), [src/runtime/runtime_unix.go]()

---

