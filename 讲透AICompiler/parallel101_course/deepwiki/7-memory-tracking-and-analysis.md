<!-- source: DeepWiki mcp.deepwiki.com · repo parallel101/course · page 7 Memory Tracking and Analysis · fetched 2026-11-17 -->

# Memory Tracking and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [slides/mallochook/CMakeLists.txt](slides/mallochook/CMakeLists.txt)
- [slides/mallochook/alloc_action.hpp](slides/mallochook/alloc_action.hpp)
- [slides/mallochook/check.cpp](slides/mallochook/check.cpp)
- [slides/mallochook/hook.cpp](slides/mallochook/hook.cpp)
- [slides/mallochook/main.cpp](slides/mallochook/main.cpp)
- [slides/mallochook/plot.cpp](slides/mallochook/plot.cpp)

</details>



## Purpose and Scope

The Memory Tracking and Analysis system provides tools for monitoring, visualizing, and debugging memory allocations in C++ applications. It enables developers to track memory usage patterns, detect memory leaks, and analyze allocation behavior across different data structures. The system works by hooking into the standard memory allocation functions and recording detailed information about each allocation and deallocation event.

This page documents the memory tracking framework implementation, its components, and how they work together to provide insights into memory behavior. For information about specific memory optimization techniques, see [Memory Alignment and Cache Effects](#6.1).

Sources: [slides/mallochook/CMakeLists.txt:1-23](), [slides/mallochook/hook.cpp:1-442]()

## System Architecture

The memory tracking system consists of three main components:

1. **Memory Hooking Library** - Intercepts memory allocation/deallocation calls
2. **Memory Visualization Tool** - Generates visual representations of memory usage over time
3. **Memory Leak Detection** - Identifies and reports memory leaks and usage errors

```mermaid
flowchart TB
    subgraph "Application"
        AppCode["Application Code"]
    end

    subgraph "Memory Tracking System"
        MallocHook["Memory Hooking Library\n(mallochook)"]
        MemViz["Memory Visualization\n(plot_alloc_actions)"]
        LeakCheck["Memory Leak Detection\n(leakcheck)"]
    end

    AppCode -- "malloc/free\nnew/delete" --> MallocHook
    MallocHook -- "Records\nAllocActions" --> MemViz
    MallocHook -- "Alternative\nImplementation" --> LeakCheck
    
    subgraph "Output"
        SVG["SVG/HTML Visualization"]
        ErrorReports["Leak & Error Reports"]
    end
    
    MemViz --> SVG
    LeakCheck --> ErrorReports
```

Each component serves a specific role in the system:
- The Memory Hooking Library overrides standard memory functions to track allocations
- The Visualization Tool converts allocation data into timeline-based graphics
- The Leak Detection component identifies memory errors and leaks

Sources: [slides/mallochook/CMakeLists.txt:13-15](), [slides/mallochook/hook.cpp:13-14](), [slides/mallochook/check.cpp:36-52](), [slides/mallochook/plot.cpp:226-316]()

## Memory Allocation Tracking

### Core Data Structures

The system captures memory operations using the following data structures:

```mermaid
classDiagram
    class "AllocOp" {
        <<enum>>
        New
        Delete
        NewArray
        DeleteArray
        Malloc
        Free
    }
    
    class "AllocAction" {
        AllocOp op
        uint32_t tid
        void* ptr
        size_t size
        size_t align
        void* caller
        uint64_t time
    }
    
    class "GlobalData" {
        bool enable
        std::deque<AllocAction> actions
        std::mutex lock
        on(AllocOp, void*, size_t, size_t, void*)
    }
    
    AllocAction --> AllocOp
    GlobalData --> AllocAction: records
```

The system records each memory operation with:
- The operation type (allocation or deallocation)
- Thread ID
- Memory address
- Size
- Alignment requirements
- Caller address (for stack trace)
- Timestamp

Sources: [slides/mallochook/alloc_action.hpp:1-53](), [slides/mallochook/hook.cpp:16-31]()

### Memory Function Hooking

The system intercepts memory operations by overriding standard C and C++ memory functions:

| C Functions | C++ Operators | Aligned Memory |
|-------------|---------------|----------------|
| malloc      | operator new  | aligned_alloc  |
| free        | operator delete | posix_memalign |
| calloc      | operator new[] | memalign      |
| realloc     | operator delete[] | valloc     |
| reallocarray |              |                |

For each operation, the system:
1. Temporarily disables tracking to prevent recursive tracking
2. Calls the original allocation function
3. Records the allocation event with metadata
4. Returns the result to the caller

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Hook as "Memory Hook"
    participant Libc as "Original libc/C++ function"
    participant Tracker as "GlobalData tracker"
    
    App->>Hook: "malloc(size)"
    Hook->>Hook: "EnableGuard (prevents recursion)"
    Hook->>Libc: "REAL_LIBC(malloc)(size)"
    Libc-->>Hook: "Return pointer"
    Hook->>Tracker: "global.on(AllocOp::Malloc, ptr, size...)"
    Tracker->>Tracker: "Record allocation"
    Hook-->>App: "Return pointer"
```

Sources: [slides/mallochook/hook.cpp:117-441]()

## Memory Usage Visualization

### Data Collection and Processing

The memory hooking system collects allocation events during program execution and generates a visualization when the program terminates. The visualization process:

1. Collects `AllocAction` records in a deque during execution
2. At program exit, processes the records to build a timeline of memory blocks
3. Calculates the time range and visual dimensions
4. Generates an SVG/HTML visualization

```mermaid
flowchart LR
    subgraph "Runtime Collection"
        Memory["Memory Operations"] --> Actions["AllocAction Records"]
    end
    
    subgraph "Visualization Processing"
        Actions --> LifeBlocks["LifeBlock Creation"]
        LifeBlocks --> SVGGeneration["SVG/HTML Generation"]
    end
    
    SVGGeneration --> Output["Interactive Visualization"]
```

The `LifeBlock` structure used for visualization represents the complete lifecycle of a memory block:

```mermaid
classDiagram
    class "LifeBlock" {
        AllocOp start_op
        AllocOp end_op
        uint32_t start_tid
        uint32_t end_tid
        size_t size
        void* start_caller
        void* end_caller
        uint64_t start_time
        uint64_t end_time
    }
```

Sources: [slides/mallochook/plot.cpp:15-25](), [slides/mallochook/plot.cpp:226-269]()

### Visual Representation

The visualization presents memory blocks as rectangles on a timeline, where:

- X-axis represents time
- Y-axis stacks memory blocks
- Block width corresponds to lifetime (allocation to deallocation)
- Block height corresponds to memory size
- Block colors indicate the allocation site

The generated visualization is an interactive HTML/SVG document that allows panning and zooming to explore memory patterns in detail.

```mermaid
flowchart TB
    subgraph "Visualization Process"
        direction LR
        A[Calculate Block Dimensions] --> B[Generate SVG Elements]
        B --> C[Add Interactive Features]
    end
    
    subgraph "Memory Block Layout"
        direction TB
        T[Time] --> |X-axis| Layout
        S[Size] --> |Height| Layout
        Layout[Memory Block Visualization]
    end
```

Sources: [slides/mallochook/plot.cpp:270-316](), [slides/mallochook/plot.cpp:56-224]()

## Memory Leak Detection

The memory leak detection system provides an alternative implementation that focuses on finding common memory errors:

### Detected Issues

1. **Memory Leaks** - Memory that is allocated but never freed
2. **Double Allocations** - Attempting to allocate memory at an already allocated address
3. **Invalid Frees** - Attempting to free memory that wasn't allocated
4. **Mismatched Allocation/Deallocation** - Using incorrect function pairs (e.g., `new`/`free`)
5. **Size/Alignment Errors** - Specifying incorrect size or alignment during deallocation

```mermaid
flowchart TD
    subgraph "Allocation Tracking"
        direction LR
        Allocate["Allocation Operation"] --> Record["Record in allocated map"]
        Deallocate["Deallocation Operation"] --> Check["Check against allocated map"]
    end
    
    subgraph "Error Detection"
        direction TB
        Check --> Leak["Memory Leak"]
        Check --> Double["Double Allocation"]
        Check --> Invalid["Invalid Free"]
        Check --> Mismatch["Mismatched Alloc/Dealloc"]
        Check --> SizeAlign["Size/Alignment Error"]
    end
    
    Record --> SymbolLookup["addr2sym()"]
    Check --> SymbolLookup
    SymbolLookup --> ErrorReport["Human-readable Error Reports"]
```

The system uses stack trace information to provide human-readable error reports that include the function names of the code that caused the error, making it easier to pinpoint the source of memory issues.

Sources: [slides/mallochook/check.cpp:14-35](), [slides/mallochook/check.cpp:36-90]()

## Usage Example

The memory tracking system can be used to analyze different container allocation patterns as demonstrated in the example application:

```mermaid
gantt
    title "Memory Allocation Patterns of Containers"
    dateFormat X
    axisFormat %s
    
    section "std::vector"
    Initial allocation       :a1, 0, 10
    Growth (doubling)        :a2, 10, 20
    Growth (doubling)        :a3, 30, 40
    
    section "std::deque"
    Block allocations        :b1, 50, 55
    Block allocations        :b2, 60, 65
    
    section "std::list"
    Node allocations         :c1, 70, 100
    
    section "std::set"
    Tree node allocations    :d1, 110, 140
```

The example application demonstrates the unique allocation patterns of different container types:
- `std::vector` shows exponential growth with reallocation
- `std::deque` shows block-based allocations
- `std::list` and associative containers show per-node allocations

Sources: [slides/mallochook/main.cpp:1-71]()

## Implementation Details

### Platform Support

The system includes platform-specific code to ensure compatibility with different operating systems:

| Feature | Unix | Windows |
|---------|------|---------|
| Thread ID | `gettid()` | `GetCurrentThreadId()` |
| Libc functions | Direct libc access | Heap API wrappers |
| Aligned memory | Supported | Limited support |
| Page size | `sysconf(_SC_PAGESIZE)` | `GetSystemInfo()` |

### Preventing Recursion

To prevent infinite recursion when the tracking system itself allocates memory, an `EnableGuard` class is used:

```mermaid
sequenceDiagram
    participant Hook as "Memory Hook Function"
    participant Guard as "EnableGuard"
    participant Global as "GlobalData"
    participant Libc as "Original libc function"
    
    Hook->>Guard: "Create EnableGuard"
    Guard->>Global: "Disable tracking"
    Hook->>Libc: "Call original function"
    Hook->>Guard: "Check if was_enable"
    alt was enabled
        Hook->>Global: "Record operation"
    end
    Guard->>Global: "Restore previous state"
```

This guard pattern temporarily disables tracking during the hook's execution, preventing the hook from tracking its own memory operations.

Sources: [slides/mallochook/hook.cpp:53-68](), [slides/mallochook/check.cpp:92-107]()

## Building and Integration

The Memory Tracking system is built as shared libraries that can be integrated into applications:

1. `mallochook` - For memory tracking and visualization
2. `leakcheck` - For memory leak detection

An application can be linked against one of these libraries to enable memory tracking. The system uses dynamic symbol interposition to replace standard memory functions at runtime.

```mermaid
flowchart LR
    subgraph "Build System"
        CMake["CMakeLists.txt"]
        HookLib["libmallochook.so"]
        LeakLib["libleakcheck.so"]
        App["Application"]
    end
    
    CMake --> HookLib
    CMake --> LeakLib
    CMake --> App
    HookLib --> |link| App
    LeakLib --> |alternative link| App
```

Sources: [slides/mallochook/CMakeLists.txt:1-23]()

## Limitations and Considerations

- **Performance Impact**: The tracking system adds overhead to every memory operation
- **Visualization Size**: For applications with many allocations, the visualization can become very large
- **Platform Specifics**: Some features are platform-dependent
- **Thread Safety**: The system uses mutexes to ensure thread-safe operation
- **Memory Overhead**: The system itself uses memory to track allocations

The system is primarily designed as a debugging and analysis tool, not for production environments where performance is critical.

Sources: [slides/mallochook/hook.cpp:16-31](), [slides/mallochook/plot.cpp:226-269]()

---

