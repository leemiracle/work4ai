<!-- source: DeepWiki mcp.deepwiki.com · repo scala-native/scala-native · page 4 Runtime System · fetched 2026-11-17 -->

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [javalib/src/main/scala/java/lang/Math.scala](javalib/src/main/scala/java/lang/Math.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala](nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala.gyb](nativelib/src/main/scala/scala/scalanative/runtime/Arrays.scala.gyb)
- [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala](nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala)
- [nativelib/src/main/scala/scala/scalanative/runtime/package.scala](nativelib/src/main/scala/scala/scalanative/runtime/package.scala)
- [nir/src/main/scala/scala/scalanative/nir/Rt.scala](nir/src/main/scala/scala/scalanative/nir/Rt.scala)
- [unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/MathTestOnJDK15.scala](unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/MathTestOnJDK15.scala)
- [unit-tests/shared/src/test/require-jdk18/org/scalanative/testsuite/javalib/lang/MathTestOnJDK18.scala](unit-tests/shared/src/test/require-jdk18/org/scalanative/testsuite/javalib/lang/MathTestOnJDK18.scala)
- [unit-tests/shared/src/test/require-jdk21/org/scalanative/testsuite/javalib/lang/MathTestOnJDK21.scala](unit-tests/shared/src/test/require-jdk21/org/scalanative/testsuite/javalib/lang/MathTestOnJDK21.scala)
- [unit-tests/shared/src/test/require-jdk25/org/scalanative/testsuite/javalib/lang/MathTestOnJDK25.scala](unit-tests/shared/src/test/require-jdk25/org/scalanative/testsuite/javalib/lang/MathTestOnJDK25.scala)
- [unit-tests/shared/src/test/require-jdk9/org/scalanative/testsuite/javalib/lang/MathTestOnJDK9.scala](unit-tests/shared/src/test/require-jdk9/org/scalanative/testsuite/javalib/lang/MathTestOnJDK9.scala)

</details>



The Scala Native Runtime System provides the core infrastructure necessary for running compiled Scala code as native binaries. It manages essential operations such as memory allocation and garbage collection, threading, exception handling, and runtime type information. 

For information about how the runtime system integrates with the compilation process, see [Compiler Pipeline](#3).

## Architecture Overview

The runtime system serves as the foundation for all Scala Native applications, bridging compiled code and the underlying operating system.

```mermaid
classDiagram
    class Runtime {
        +getRuntime()
        +addShutdownHook()
        +exit()
    }
    
    class GC {
        +alloc()
        +collect()
        +init()
        +getInitHeapSize()
        +getMaxHeapSize()
        +getUsedHeapSize()
    }
    
    class Thread {
        +start()
        +run()
        +join()
        +interrupt()
    }
    
    class Throwable {
        +getMessage()
        +getStackTrace()
        +printStackTrace()
    }
    
    class Backtrace {
        +decodePosition()
    }
    
    Runtime --> GC
    Runtime --> Thread
    Throwable --> Backtrace
```

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/GC.scala](), [javalib/src/main/scala/java/lang/Throwables.scala]()

## Garbage Collection

Scala Native implements several garbage collectors that share a common interface. The garbage collector handles memory allocation, tracks object references, and reclaims memory when objects are no longer needed.

### GC Interface

All garbage collectors implement a common interface defined in the runtime system:

```mermaid
graph TD
    subgraph "GC Interface"
        init["scalanative_GC_init()"]
        alloc["scalanative_GC_alloc()"]
        collect["scalanative_GC_collect()"]
        heap["scalanative_GC_get_used_heapsize()"]
        roots["scalanative_GC_add_roots()"]
    end
    
    subgraph "GC Implementations"
        CommixGC["CommixGC"]
        ImmixGC["ImmixGC"]
        BoehmGC["BoehmGC"]
        NoneGC["NoneGC"]
    end
    
    init --> CommixGC
    init --> ImmixGC
    init --> BoehmGC
    init --> NoneGC
    
    alloc --> CommixGC
    alloc --> ImmixGC
    alloc --> BoehmGC
    alloc --> NoneGC
    
    collect --> CommixGC
    collect --> ImmixGC
    collect --> BoehmGC
    collect --> NoneGC
```

Sources: [nativelib/src/main/resources/scala-native/gc/shared/ScalaNativeGC.h](), [nativelib/src/main/scala/scala/scalanative/runtime/GC.scala]()

### Available Garbage Collectors

Scala Native provides four garbage collectors:

1. **Commix GC**: A concurrent mark-region garbage collector that supports multithreading.
2. **Immix GC**: A mark-region garbage collector optimized for single-threaded applications.
3. **Boehm GC**: A conservative garbage collector based on the Boehm-Demers-Weiser implementation.
4. **None GC**: A simple memory allocator that never frees memory (useful for short-lived programs).

The Commix and Immix collectors share similar design principles but Commix adds support for concurrent collection and multithreading.

Sources: [nativelib/src/main/resources/scala-native/gc/commix/CommixGC.c](), [nativelib/src/main/resources/scala-native/gc/immix/ImmixGC.c](), [nativelib/src/main/resources/scala-native/gc/boehm/gc.c](), [nativelib/src/main/resources/scala-native/gc/none/gc.c]()

### Memory Management

Each garbage collector implementation provides mechanisms for memory management:

```mermaid
graph TD
    subgraph "Memory Management"
        Heap["Heap"]
        Alloc["Allocator"]
        LargeAlloc["LargeAllocator"]
        MemMap["Memory Mapping"]
    end
    
    Heap --> Alloc
    Heap --> LargeAlloc
    Heap --> MemMap
    
    subgraph "Heap Operations"
        Init["Heap_Init()"]
        Collect["Heap_Collect()"]
        Grow["Heap_Grow()"]
        GetSize["Heap_getMemoryUsed()"]
    end
    
    Init --> Heap
    Collect --> Heap
    Grow --> Heap
    GetSize --> Heap
```

Sources: [nativelib/src/main/resources/scala-native/gc/commix/Heap.c](), [nativelib/src/main/resources/scala-native/gc/immix/Heap.c](), [nativelib/src/main/resources/scala-native/gc/shared/MemoryMap.c]()

Key memory management features:

- **Heap initialization**: Set up memory regions for allocation
- **Object allocation**: Allocate memory for objects, arrays, and other data structures
- **Collection**: Identify and reclaim memory from unreachable objects
- **Heap growth**: Expand heap size when needed (up to configurable limits)
- **Memory mapping**: Interact with the operating system to request memory

### Configuration

Garbage collector behavior can be configured through environment variables:

- `GC_INITIAL_HEAP_SIZE`: Sets the initial heap size
- `GC_MAXIMUM_HEAP_SIZE`: Sets the maximum heap size
- `GC_THREAD_HEAP_BLOCK_SIZE`: Sets the block size for thread-local allocations

Sources: [nativelib/src/main/resources/scala-native/gc/shared/Parsing.h](), [nativelib/src/main/resources/scala-native/gc/commix/Heap.c:94-135]()

## Threading Model

Scala Native supports multithreading with a cooperative model for garbage collection. This allows for efficient concurrent execution while ensuring memory safety.

```mermaid
graph TD
    subgraph "Thread Management"
        Create["Thread Creation"]
        State["Thread State"]
        Yield["Yield Points"]
        Sync["Synchronization"]
    end
    
    Create --> POSIX["pthread_create"]
    Create --> Windows["CreateThread"]
    
    State --> Managed["Managed State"]
    State --> Unmanaged["Unmanaged State"]
    
    Yield --> Check["Check for GC"]
    Yield --> Wait["Wait if needed"]
    
    Sync --> Mutex["Mutexes"]
    Sync --> Atomic["Atomic Operations"]
```

Sources: [nativelib/src/main/resources/scala-native/gc/shared/ScalaNativeGC.h:69-84](), [nativelib/src/main/scala/scala/scalanative/runtime/ffi.scala]()

### Thread States

Threads in Scala Native can operate in two states:

1. **Managed State**: The thread executes Scala Native code, periodically checking for garbage collection events.
2. **Unmanaged State**: The thread executes external code (C functions, system calls) that cannot modify the GC state.

When threads transition between states, they notify the garbage collector via `scalanative_GC_set_mutator_thread_state()`.

Sources: [nativelib/src/main/resources/scala-native/gc/shared/ScalaNativeGC.h:82-83]()

### Thread Creation

Thread creation is managed through GC-aware wrappers:

- For POSIX systems: `scalanative_GC_pthread_create()`
- For Windows: `scalanative_GC_CreateThread()`

These functions register the new thread with the garbage collector to ensure proper memory management.

Sources: [nativelib/src/main/resources/scala-native/gc/commix/CommixGC.c:136-184](), [nativelib/src/main/resources/scala-native/gc/immix/ImmixGC.c:127-170]()

### GC Threads

The garbage collector uses dedicated threads for collection tasks:

```mermaid
graph TD
    subgraph "GC Threads"
        Master["Master GC Thread"]
        Workers["Worker GC Threads"]
    end
    
    subgraph "Collection Phases"
        Mark["Mark Phase"]
        Nullify["Nullify Phase"]
        Sweep["Sweep Phase"]
    end
    
    Master --> Mark
    Master --> Nullify
    Master --> Sweep
    
    Workers --> Mark
    Workers --> Nullify
    Workers --> Sweep
```

Sources: [nativelib/src/main/resources/scala-native/gc/commix/GCThread.c](), [nativelib/src/main/resources/scala-native/gc/commix/Phase.c]()

## Exception Handling

Scala Native implements a Java-compatible exception model with full stack trace support.

### Exception Hierarchy

The exception system follows the Java standard hierarchy:

```mermaid
graph TD
    Throwable["Throwable"]
    
    Throwable --> Error["Error"]
    Throwable --> Exception["Exception"]
    
    Error --> VirtualMachineError["VirtualMachineError"]
    Error --> LinkageError["LinkageError"]
    Error --> ThreadDeath["ThreadDeath"]
    
    VirtualMachineError --> OutOfMemoryError["OutOfMemoryError"]
    VirtualMachineError --> StackOverflowError["StackOverflowError"]
    
    Exception --> RuntimeException["RuntimeException"]
    Exception --> IOException["IOException"]
    
    RuntimeException --> NullPointerException["NullPointerException"]
    RuntimeException --> IllegalArgumentException["IllegalArgumentException"]
```

Sources: [javalib/src/main/scala/java/lang/Throwables.scala]()

### Stack Trace Generation

The runtime provides detailed stack traces using debug information when available:

```mermaid
graph TD
    subgraph "Stack Trace Generation"
        Throw["Exception thrown"]
        Capture["Capture stack trace"]
        Decode["Decode positions"]
        Format["Format for display"]
    end
    
    Throw --> Capture
    Capture --> Decode
    Decode --> Format
    
    subgraph "Debug Information"
        DWARF["DWARF Debug Info"]
        ELF["ELF Parser (Linux)"]
        MachO["MachO Parser (macOS)"]
    end
    
    Decode --> DWARF
    DWARF --> ELF
    DWARF --> MachO
```

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Backtrace.scala](), [javalib/src/main/scala/java/lang/StackTraceElement.scala]()

The stack trace generation process works as follows:

1. When an exception is thrown, the runtime captures the current execution stack.
2. The `Backtrace` class decodes memory addresses to source locations using debug information.
3. For each stack frame, it extracts class name, method name, file name, and line number.
4. This information is formatted into `StackTraceElement` objects and made available through the exception's `getStackTrace()` method.

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/unwind.scala]()

### Debug Information Support

The quality of stack traces depends on the available debug information:

- On Linux and macOS with debug symbols enabled, file names and line numbers are available.
- Without debug symbols, only method names are shown with "Unknown Source" as the location.

The runtime can read DWARF debug information from both ELF (Linux) and MachO (macOS) binary formats.

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/dwarf/DWARF.scala](), [nativelib/src/main/scala/scala/scalanative/runtime/dwarf/ELF.scala](), [nativelib/src/main/scala/scala/scalanative/runtime/dwarf/macho.scala]()

## Module Initialization

Scala Native implements safe singleton initialization for modules (Scala objects). This ensures proper initialization order and handles errors during initialization.

```mermaid
graph TD
    subgraph "Module Loading"
        Check["Check if loaded"]
        Initialize["Initialize module"]
        Store["Store instance"]
        Error["Handle errors"]
    end
    
    Check -->|"Not loaded"| Initialize
    Check -->|"Already loaded"| Return["Return instance"]
    Initialize --> Store
    Initialize -->|"Exception thrown"| Error
    Store --> Return
    Error --> PropagateError["Propagate Error"]
```

Sources: [nativelib/src/main/resources/scala-native/module_load.c]()

The module initialization system:

1. Checks if the module is already initialized
2. If not, allocates memory for the instance
3. Calls the module constructor
4. Handles any exceptions during initialization
5. Makes the initialized module available to other code

This system ensures thread safety when multiple threads attempt to access a module simultaneously.

Sources: [scripted-tests/run/module-init-exception/src/main/scala/Test.scala]()

## Signal Handling

The runtime system implements signal handlers to provide useful diagnostics when fatal errors occur (segmentation faults, illegal instructions, etc.).

When a fatal signal is received, the runtime:

1. Captures the current stack trace
2. Formats the trace information
3. Outputs it to stderr
4. Exits with appropriate status code

Sources: [test-interface/src/main/scala/scala/scalanative/runtime/testinterface/signalhandling/SignalConfig.scala]()

## Summary

The Scala Native Runtime System provides essential services for executing Scala code natively:

1. **Garbage Collection**: Multiple GC implementations with a common interface
2. **Threading**: Support for multithreaded execution with GC integration
3. **Exception Handling**: Java-compatible exceptions with stack traces
4. **Module Initialization**: Thread-safe singleton initialization
5. **Signal Handling**: Useful diagnostics for fatal errors

These components work together to deliver a robust runtime environment for Scala Native applications, balancing performance with developer-friendly features like memory safety and detailed error information.

---

