<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/polytracker · page 7 Architecture Deep Dive · fetched 2026-11-16 -->

# Architecture Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [polytracker/custom_abi/dfsan_abilist.txt](polytracker/custom_abi/dfsan_abilist.txt)
- [polytracker/custom_abi/polytracker_abilist.txt](polytracker/custom_abi/polytracker_abilist.txt)
- [polytracker/include/polytracker/polytracker.h](polytracker/include/polytracker/polytracker.h)
- [polytracker/include/taintdag/polytracker.h](polytracker/include/taintdag/polytracker.h)
- [polytracker/src/polytracker/main.cpp](polytracker/src/polytracker/main.cpp)
- [polytracker/src/polytracker/polytracker.cpp](polytracker/src/polytracker/polytracker.cpp)
- [polytracker/src/taint_sources/taint_sources.cpp](polytracker/src/taint_sources/taint_sources.cpp)
- [polytracker/src/taint_sources/write_taints.cpp](polytracker/src/taint_sources/write_taints.cpp)
- [polytracker/src/taintdag/polytracker.cpp](polytracker/src/taintdag/polytracker.cpp)
- [polytracker/src/taintdag/util.cpp](polytracker/src/taintdag/util.cpp)

</details>



This document provides technical details of PolyTracker's internal architecture for developers and advanced users who need to understand the implementation details, modify the system, or debug instrumentation issues. It covers the C++ instrumentation runtime, TDAG file format internals, and the interaction between LLVM passes and the runtime system.

For information about using PolyTracker's analysis capabilities, see [Analysis Capabilities](#5). For details about the build system and development workflows, see [Development and Testing](#8).

## System Architecture Overview

PolyTracker's architecture consists of three main layers that work together to provide comprehensive taint tracking and program analysis capabilities.

### Core Architecture Components

```mermaid
graph TB
    subgraph "LLVM Instrumentation Layer"
        PASSES["LLVM Passes"]
        DFSAN["DataFlowSanitizer"]
        ABI["ABI Lists"]
        RUNTIME["Runtime Libraries"]
    end
    
    subgraph "Runtime Execution Layer" 
        PTDAG["taintdag::PolyTracker"]
        TSOURCES["Taint Sources"]
        TSINKS["Taint Sinks"]
        FNTRACE["Function Tracing"]
    end
    
    subgraph "Data Persistence Layer"
        SOURCES["Sources Section"]
        LABELS["Labels Section"] 
        SINKS["TaintSink Section"]
        FUNCTIONS["Functions Section"]
        EVENTS["Events Section"]
        STRINGS["StringTable Section"]
    end
    
    PASSES --> PTDAG
    DFSAN --> PTDAG
    ABI --> DFSAN
    RUNTIME --> PTDAG
    
    PTDAG --> TSOURCES
    PTDAG --> TSINKS
    PTDAG --> FNTRACE
    
    TSOURCES --> SOURCES
    TSINKS --> SINKS
    FNTRACE --> FUNCTIONS
    FNTRACE --> EVENTS
    PTDAG --> LABELS
    PTDAG --> STRINGS
    
    style PTDAG fill:#f9f,stroke:#333,stroke-width:3px
    style DFSAN fill:#e1f5fe,stroke:#333,stroke-width:2px
```

**Sources:** [polytracker/src/polytracker/main.cpp:1-159](), [polytracker/src/taintdag/polytracker.cpp:1-206](), [polytracker/include/taintdag/polytracker.h:1-109]()

### Instrumentation and Runtime Integration

The instrumentation system operates through a coordinated interaction between LLVM passes, DFSan, and the PolyTracker runtime. The following diagram shows the key function call relationships:

```mermaid
graph TB
    subgraph "Instrumentation Entry Points"
        MAIN["__taint_start()"]
        UNION["__polytracker_union_table()"]
        ENTRY["__polytracker_log_func_entry()"]
        EXIT["__polytracker_log_func_exit()"]
        BRANCH["__polytracker_log_conditional_branch()"]
    end
    
    subgraph "Runtime Core Functions"
        TSTART["taint_start()"]
        PTINIT["PolyTracker constructor"]
        ULABELS["union_labels()"]
        FENTRY["function_entry()"]
        FEXIT["function_exit()"]
        AFFECTS["affects_control_flow()"]
    end
    
    subgraph "TDAG File Operations"
        LABELS_SEC["Labels::union_taint()"]
        FUNCTIONS_SEC["Functions::add_mapping()"]
        EVENTS_SEC["Events::log_fn_event()"]
        SOURCES_SEC["Sources::add_source()"]
    end
    
    MAIN --> TSTART
    UNION --> ULABELS
    ENTRY --> FENTRY
    EXIT --> FEXIT
    BRANCH --> AFFECTS
    
    TSTART --> PTINIT
    ULABELS --> LABELS_SEC
    FENTRY --> FUNCTIONS_SEC
    FENTRY --> EVENTS_SEC
    FEXIT --> EVENTS_SEC
    AFFECTS --> LABELS_SEC
    
    style PTINIT fill:#f9f,stroke:#333,stroke-width:3px
    style TSTART fill:#e1f5fe,stroke:#333,stroke-width:2px
```

**Sources:** [polytracker/src/polytracker/polytracker.cpp:24-102](), [polytracker/src/polytracker/main.cpp:150-159](), [polytracker/src/taintdag/polytracker.cpp:25-204]()

## Runtime Initialization and Configuration

The PolyTracker runtime system initializes through a carefully orchestrated sequence that sets up taint tracking, file monitoring, and TDAG file generation.

### Initialization Sequence

| Phase | Function | Purpose | Configuration Source |
|-------|----------|---------|---------------------|
| 1 | `polytracker_get_settings()` | Parse environment variables | Environment variables |
| 2 | `taintdag::PolyTracker` constructor | Initialize TDAG file | `POLYDB` or default |
| 3 | `sink_streams()` | Set up stdout/stderr sinks | `POLYTRACKER_STDOUT_SINK`, `POLYTRACKER_STDERR_SINK` |
| 4 | `stdin_source()` | Set up stdin source | `POLYTRACKER_STDIN_SOURCE` |
| 5 | `atexit(polytracker_end)` | Register cleanup handler | Automatic |

**Key Configuration Variables:**

- `POLYDB`: Output TDAG file path (default: "polytracker.tdag")
- `POLYTRACKER_STDOUT_SINK`: Enable stdout as taint sink ("1" to enable)
- `POLYTRACKER_STDERR_SINK`: Enable stderr as taint sink ("1" to enable) 
- `POLYTRACKER_STDIN_SOURCE`: Enable stdin as taint source ("1" to enable)
- `POLYTRACKER_TAINT_ARGV`: Enable command-line arguments as taint source ("1" to enable)

**Sources:** [polytracker/src/polytracker/main.cpp:58-96](), [polytracker/src/polytracker/main.cpp:132-148]()

## Taint Tracking Architecture

The taint tracking system operates through DFSan integration with custom label management and source/sink tracking.

### Taint Source and Sink Flow

```mermaid
graph LR
    subgraph "Taint Sources"
        FILES["File I/O"]
        SOCKETS["Network Sockets"] 
        ARGV["Command Args"]
        STDIN["Standard Input"]
    end
    
    subgraph "DFSan Integration"
        LABELS["dfsan_label"]
        SHADOW["Shadow Memory"]
        CUSTOM["Custom Functions"]
    end
    
    subgraph "PolyTracker Runtime"
        SOURCE_TAINT["source_taint()"]
        UNION_LABELS["union_labels()"]
        TAINT_SINK["taint_sink()"]
        CREATE_SOURCE["create_source_taint()"]
    end
    
    subgraph "TDAG Storage"
        SOURCES_TBL["Sources Table"]
        LABELS_TBL["Labels Table"]
        SINKS_TBL["TaintSink Table"]
        SOURCE_IDX["SourceLabelIndex"]
    end
    
    FILES --> SOURCE_TAINT
    SOCKETS --> SOURCE_TAINT
    ARGV --> CREATE_SOURCE
    STDIN --> SOURCE_TAINT
    
    SOURCE_TAINT --> LABELS
    UNION_LABELS --> LABELS
    LABELS --> SHADOW
    CUSTOM --> TAINT_SINK
    
    SOURCE_TAINT --> SOURCES_TBL
    UNION_LABELS --> LABELS_TBL
    TAINT_SINK --> SINKS_TBL
    CREATE_SOURCE --> SOURCE_IDX
    
    style SOURCE_TAINT fill:#f9f,stroke:#333,stroke-width:2px
    style UNION_LABELS fill:#e1f5fe,stroke:#333,stroke-width:2px
```

**Sources:** [polytracker/src/taint_sources/taint_sources.cpp:78-154](), [polytracker/src/taintdag/polytracker.cpp:76-108](), [polytracker/src/taint_sources/write_taints.cpp:35-40]()

### Custom Function Wrappers

PolyTracker uses an extensive ABI list system to intercept and instrument key system functions. The custom function wrappers are categorized as follows:

| Wrapper Type | Purpose | Example Functions |
|-------------|---------|------------------|
| `custom` | Taint propagation or special handling | `read`, `write`, `fread`, `memcpy` |
| `uninstrumented` | Skip instrumentation | `malloc`, `free`, `printf` |
| `discard` | Zero taint labels | `getpid`, `time`, `rand` |
| `functional` | Preserve taint relationships | `strlen`, `strcmp`, `isalpha` |

**Key Custom Wrapper Implementations:**

- **File I/O**: `__dfsw_read()`, `__dfsw_fread()`, `__dfsw_write()`, `__dfsw_fwrite()`
- **Memory Management**: `__dfsw_mmap()`, `__dfsw_munmap()`
- **Network I/O**: `__dfsw_recv()`, `__dfsw_send()`, `__dfsw_accept()`

**Sources:** [polytracker/custom_abi/polytracker_abilist.txt:1-918](), [polytracker/src/taint_sources/taint_sources.cpp:159-520](), [polytracker/src/taint_sources/write_taints.cpp:60-108]()

## TDAG File Structure and Generation

The TDAG (Taint Directed Acyclic Graph) file serves as the central data artifact that bridges runtime execution with analysis tools.

### TDAG File Layout

```mermaid
graph TB
    subgraph "OutputFile Template Structure"
        HEADER["File Header"]
        SOURCES_SEC["Sources Section"]
        LABELS_SEC["Labels Section"] 
        STRINGS_SEC["StringTable Section"]
        SINKS_SEC["TaintSink Section"]
        BITMAP_SEC["SourceLabelIndex Section"]
        FUNCTIONS_SEC["Functions Section"]
        EVENTS_SEC["Events Section"]
        CFLOW_SEC["ControlFlowLog Section"]
    end
    
    subgraph "Runtime Data Flow"
        OPEN["open_file()"]
        STAINT["source_taint()"]
        UNION["union_labels()"]
        TSINK["taint_sink()"]
        FENTRY["function_entry()"]
        FEXIT["function_exit()"]
    end
    
    OPEN --> SOURCES_SEC
    STAINT --> LABELS_SEC
    STAINT --> BITMAP_SEC
    UNION --> LABELS_SEC
    TSINK --> SINKS_SEC
    FENTRY --> FUNCTIONS_SEC
    FENTRY --> EVENTS_SEC
    FEXIT --> EVENTS_SEC
    
    style LABELS_SEC fill:#f9f,stroke:#333,stroke-width:2px
    style SOURCES_SEC fill:#e1f5fe,stroke:#333,stroke-width:2px
```

**ConcreteOutputFile Type Definition:**
```cpp
using ConcreteOutputFile = OutputFile<Sources, Labels, StringTable, TaintSink,
                                    SourceLabelIndexSection, Functions, Events, ControlFlowLog>;
```

**Sources:** [polytracker/include/taintdag/polytracker.h:96-99](), [polytracker/src/taintdag/polytracker.cpp:22-153]()

## Function and Control Flow Tracking

PolyTracker provides dual mechanisms for tracking function execution and control flow events:

### Function Tracking Systems

| System | Entry Point | Storage | Purpose |
|--------|-------------|---------|---------|
| Function Events | `__polytracker_log_func_entry()` | `Functions` + `Events` sections | Function call tracing |
| Control Flow | `__polytracker_enter_function()` | `ControlFlowLog` section | Tainted control flow analysis |

**Function Entry/Exit Workflow:**
1. `__polytracker_log_func_entry()` → `function_entry()` → `Functions::add_mapping()` + `Events::log_fn_event()`
2. `__polytracker_log_func_exit()` → `function_exit()` → `Events::log_fn_event()`

**Control Flow Workflow:**
1. `__polytracker_enter_function()` → `enter_function()` → `ControlFlowLog::enter_function()`
2. `__polytracker_log_conditional_branch()` → `affects_control_flow()` → `Labels::affects_control_flow()`

**Sources:** [polytracker/src/polytracker/polytracker.cpp:24-38](), [polytracker/src/taintdag/polytracker.cpp:174-204](), [polytracker/src/polytracker/polytracker.cpp:90-102]()

## Error Handling and Resource Management

PolyTracker implements robust error handling and resource cleanup mechanisms:

### Resource Cleanup Strategy

- **Automatic cleanup**: `atexit(polytracker_end)` ensures TDAG file finalization
- **Explicit destruction**: `get_polytracker_tdag().~PolyTracker()` flushes data to disk
- **File descriptor tracking**: `open_file()` and `close_file()` maintain fd-to-source mappings
- **Stream offset management**: Separate read/write offset tracking for stream-based sources

**Critical Error Paths:**
- `__assert_fail()` wrapper calls `polytracker_end()` before assertion failure
- Shadow memory management through `dfsan_set_label()` and `dfsan_read_label()`
- Offset overflow detection in `Offset::from_off_t()` with `max_source_offset` validation

**Sources:** [polytracker/src/polytracker/main.cpp:98-107](), [polytracker/src/taint_sources/taint_sources.cpp:402-410](), [polytracker/src/taintdag/util.cpp:70-82]()

For detailed information about the LLVM instrumentation passes, see [LLVM Instrumentation System](#7.1). For runtime taint tracking implementation details, see [Runtime Taint Tracking](#7.2). For analysis framework internals, see [Analysis Framework Internals](#7.3).

---

