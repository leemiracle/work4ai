# Page: Dr. Memory Overview

# Dr. Memory Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [common/alloc.c](common/alloc.c)
- [common/alloc.h](common/alloc.h)
- [common/alloc_private.h](common/alloc_private.h)
- [common/alloc_replace.c](common/alloc_replace.c)
- [common/utils.c](common/utils.c)
- [common/utils.h](common/utils.h)
- [drheapstat/drheapstat.c](drheapstat/drheapstat.c)
- [drmemory/alloc_drmem.c](drmemory/alloc_drmem.c)
- [drmemory/alloc_drmem.h](drmemory/alloc_drmem.h)
- [drmemory/docs/release.dox](drmemory/docs/release.dox)
- [drmemory/docs/using.dox](drmemory/docs/using.dox)
- [drmemory/drmemory.c](drmemory/drmemory.c)
- [drmemory/frontend.c](drmemory/frontend.c)
- [drmemory/leak.c](drmemory/leak.c)
- [tests/app_suite/malloc_tests_win.cpp](tests/app_suite/malloc_tests_win.cpp)

</details>



## Purpose and Scope

This document provides a high-level overview of Dr. Memory's architecture, core components, and system design. Dr. Memory is a memory error detection tool built on top of the DynamoRIO dynamic binary instrumentation platform. It detects memory errors including uninitialized reads, heap corruption, memory leaks, and access to unaddressable memory.

For detailed information about specific subsystems, see:
- Memory allocation tracking implementation: [Memory Allocation Tracking](#3.1)
- Shadow memory implementation details: [Shadow Memory System](#3.2) 
- Build and compilation instructions: [Build System](#6)
- Extension framework details: [Extensions and Framework](#4)

## Dr. Memory System Architecture

Dr. Memory follows a layered architecture with clear separation between the user-facing frontend, core analysis engine, and underlying DynamoRIO platform.

```mermaid
graph TB
    subgraph "User Interface Layer"
        FRONTEND["`drmemory frontend
        frontend.c`"]
        CMAKE["`Build System
        CMakeLists.txt`"]
    end
    
    subgraph "Core Dr. Memory Engine"
        DRMEMORY["`Core Engine
        drmemory.c`"]
        REPORT["`Error Detection & Reporting
        report.c`"]
        OPTIONS["`Configuration
        options.c`"]
    end
    
    subgraph "Memory Tracking Infrastructure"
        ALLOC["`Allocation Tracking
        alloc.c`"]
        ALLOC_REPLACE["`Malloc Replacement
        alloc_replace.c`"]
        ALLOC_DRMEM["`Dr. Memory Allocation
        alloc_drmem.c`"]
        SHADOW["`Shadow Memory
        shadow.c`"]
        HEAP["`Heap Management
        heap.c`"]
    end
    
    subgraph "System Integration"
        SYSCALL["`System Call Monitor
        syscall.c`"]
        INSTRU["`Instrumentation
        instru.c`"]
        SLOWPATH["`Slowpath Analysis
        slowpath.c`"]
        FASTPATH["`Fastpath Optimization
        fastpath.c`"]
    end
    
    subgraph "DynamoRIO Platform"
        DR["`DynamoRIO Engine
        dr_api.h`"]
        DRMGR["`Manager Extension
        drmgr`"]
        DRWRAP["`Function Wrapping
        drwrap`"]
    end
    
    FRONTEND --> DRMEMORY
    CMAKE --> DRMEMORY
    
    DRMEMORY --> OPTIONS
    DRMEMORY --> ALLOC
    DRMEMORY --> SHADOW
    DRMEMORY --> SYSCALL
    DRMEMORY --> REPORT
    
    ALLOC --> ALLOC_REPLACE
    ALLOC --> ALLOC_DRMEM
    ALLOC --> HEAP
    
    REPORT --> INSTRU
    INSTRU --> SLOWPATH
    INSTRU --> FASTPATH
    
    DRMEMORY --> DR
    INSTRU --> DRMGR
    ALLOC --> DRWRAP
```

Sources: [CMakeLists.txt:1-50](), [drmemory/drmemory.c:1-100](), [drmemory/frontend.c:1-50](), [common/alloc.c:1-50](), [common/alloc_replace.c:1-50](), [drmemory/alloc_drmem.c:1-50]()

## Memory Error Detection Data Flow

Dr. Memory intercepts memory operations and routes them through its analysis pipeline to detect various classes of memory errors.

```mermaid
flowchart TD
    APP["`Target Application
    Memory Operations`"]
    
    INTERCEPT{"`DynamoRIO Interception
    dr_api.h`"}
    
    subgraph "Operation Classification"
        MALLOC_OPS["`Malloc/Free Operations
        malloc(), free(), new, delete`"]
        MEM_ACCESS["`Memory Access Operations
        reads, writes`"]
        SYSCALLS["`System Calls
        mmap, brk, VirtualAlloc`"]
    end
    
    subgraph "Tracking Systems"
        ALLOC_TRACK["`alloc.c
        Allocation Tracking`"]
        SHADOW_UPDATE["`shadow.c
        Shadow Memory Updates`"]
        SYSCALL_MONITOR["`syscall.c
        System Call Monitoring`"]
    end
    
    subgraph "Analysis Pipeline"
        FASTPATH_CHECK["`fastpath.c
        Fast Common Cases`"]
        SLOWPATH_CHECK["`slowpath.c
        Detailed Analysis`"]
        ERROR_DETECT["`Error Detection
        Logic`"]
    end
    
    subgraph "Error Reporting"
        REPORT_SYS["`report.c
        Error Classification`"]
        CALLSTACK["`callstack.c
        Stack Trace Generation`"]
        OUTPUT["`Error Reports
        results.txt`"]
    end
    
    APP --> INTERCEPT
    
    INTERCEPT --> MALLOC_OPS
    INTERCEPT --> MEM_ACCESS
    INTERCEPT --> SYSCALLS
    
    MALLOC_OPS --> ALLOC_TRACK
    MEM_ACCESS --> SHADOW_UPDATE
    SYSCALLS --> SYSCALL_MONITOR
    
    ALLOC_TRACK --> ERROR_DETECT
    SHADOW_UPDATE --> FASTPATH_CHECK
    FASTPATH_CHECK --> SLOWPATH_CHECK
    SLOWPATH_CHECK --> ERROR_DETECT
    SYSCALL_MONITOR --> ERROR_DETECT
    
    ERROR_DETECT --> REPORT_SYS
    REPORT_SYS --> CALLSTACK
    REPORT_SYS --> OUTPUT
```

Sources: [drmemory/drmemory.c:55-80](), [common/alloc.c:45-75](), [drmemory/slowpath.c:1-50](), [drmemory/fastpath.c:1-50](), [drmemory/report.c:1-50]()

## Core Memory Allocation Architecture

Dr. Memory provides comprehensive heap tracking through multiple interception strategies and a sophisticated allocation management system.

```mermaid
graph TB
    subgraph "Allocation Interception Strategies"
        WRAP["`Function Wrapping
        drwrap-based interception`"]
        REPLACE["`Malloc Replacement
        alloc_replace.c`"]
        RTL["`Windows RTL Hooks
        RtlAllocateHeap, RtlFreeHeap`"]
    end
    
    subgraph "Allocation Tracking Core"
        ROUTINE_TABLE["`alloc_routine_table
        Hashtable of intercepted functions`"]
        MALLOC_INTERFACE["`malloc_interface_t
        Pluggable malloc API`"]
        ALLOC_SET["`alloc_routine_set_t
        Per-library function sets`"]
    end
    
    subgraph "Memory Management"
        CHUNK_HEADER["`chunk_header_t
        Per-allocation metadata`"]
        REDZONE["`Redzone Management
        Overflow/underflow detection`"]
        DELAY_FREE["`delay_free_t
        Delayed free queue`"]
        ARENA["`arena_header_t
        Memory arena management`"]
    end
    
    subgraph "Tracking Features"
        CALLSTACK_CAPTURE["`packed_callstack_t
        Allocation site tracking`"]
        LEAK_DETECT["`leak.c
        Reachability analysis`"]
        SIZE_TRACK["`Size tracking
        Requested vs allocated`"]
    end
    
    WRAP --> ROUTINE_TABLE
    REPLACE --> ROUTINE_TABLE
    RTL --> ROUTINE_TABLE
    
    ROUTINE_TABLE --> MALLOC_INTERFACE
    MALLOC_INTERFACE --> ALLOC_SET
    
    ALLOC_SET --> CHUNK_HEADER
    CHUNK_HEADER --> REDZONE
    CHUNK_HEADER --> DELAY_FREE
    CHUNK_HEADER --> ARENA
    
    CHUNK_HEADER --> CALLSTACK_CAPTURE
    CALLSTACK_CAPTURE --> LEAK_DETECT
    CHUNK_HEADER --> SIZE_TRACK
```

Sources: [common/alloc.c:260-400](), [common/alloc_replace.c:110-250](), [common/alloc_private.h:35-120](), [drmemory/alloc_drmem.c:100-200](), [drmemory/leak.c:40-80]()

## Dr. Memory Framework Extensions

Dr. Memory is built using a modular framework that provides reusable components for memory analysis tools.

```mermaid
graph TD
    subgraph "DynamoRIO Platform"
        DR_CORE["`DynamoRIO Core
        libdynamorio.so`"]
        DR_EXTENSIONS["`DynamoRIO Extensions
        drmgr, drwrap, drx`"]
    end
    
    subgraph "Dr. Memory Framework (DRMF)"
        FRAMEWORK_API["`framework/public.h
        Common Framework API`"]
        
        DRSYSCALL["`drsyscall Extension
        System call monitoring`"]
        UMBRA["`umbra Extension  
        Shadow memory framework`"]
        DRSYMCACHE["`drsymcache Extension
        Symbol caching`"]
        DRFUZZ["`drfuzz Extension
        Fuzz testing framework`"]
    end
    
    subgraph "Dr. Memory Tools"
        DRMEMORY_TOOL["`Dr. Memory
        drmemory.c`"]
        DRHEAPSTAT["`Dr. Heapstat
        drheapstat.c`"]
    end
    
    subgraph "Standalone Tools"
        DRLTRACE["`drltrace
        Library call tracer`"]
        DRSTRACE["`drstrace  
        System call tracer`"]
        SYMQUERY["`symquery
        Symbol query utility`"]
    end
    
    DR_CORE --> FRAMEWORK_API
    DR_EXTENSIONS --> FRAMEWORK_API
    
    FRAMEWORK_API --> DRSYSCALL
    FRAMEWORK_API --> UMBRA
    FRAMEWORK_API --> DRSYMCACHE
    FRAMEWORK_API --> DRFUZZ
    
    DRSYSCALL --> DRMEMORY_TOOL
    UMBRA --> DRMEMORY_TOOL
    DRSYMCACHE --> DRMEMORY_TOOL
    
    DRSYSCALL --> DRHEAPSTAT
    UMBRA --> DRHEAPSTAT
    
    DRSYSCALL --> DRLTRACE
    DR_EXTENSIONS --> DRLTRACE
    
    DRSYSCALL --> DRSTRACE
    DRSYMCACHE --> DRSTRACE
```

Sources: [CMakeLists.txt:826-900](), [drheapstat/drheapstat.c:30-60](), [drmemory/frontend.c:86-92](), [framework/public.h:1-50]()

## Configuration and Option Management

Dr. Memory uses a hierarchical configuration system that processes command-line options and applies them throughout the system.

| Component | Configuration File | Key Options | Purpose |
|-----------|-------------------|-------------|---------|
| **Frontend** | `frontend.c` | `-logdir`, `-batch`, `-verbose` | Application launching and output control |
| **Core Options** | `options.c` | `-track_heap`, `-check_leaks`, `-shadowing` | Core feature enablement |
| **Allocation Options** | `alloc_ops` struct | `-replace_malloc`, `-redzone_size`, `-delay_frees` | Memory tracking configuration |
| **Reporting Options** | `report.c` | `-brief`, `-use_stderr`, `-summary` | Error output formatting |
| **Platform Options** | Platform-specific | `-ignore_kernel`, `-disable_crtdbg` | OS-specific behaviors |

**Option Processing Flow:**

```mermaid
graph LR
    CMDLINE["`Command Line Arguments
    drmemory [options] -- app`"]
    
    PARSE["`options_init()
    Option parsing`"]
    
    VALIDATE["`Option validation
    and defaults`"]
    
    DISTRIBUTE["`Option distribution
    to subsystems`"]
    
    subgraph "Subsystem Configuration"
        ALLOC_OPTS["`alloc_options_t
        alloc_ops`"]
        REPORT_OPTS["`Report options
        op_verbose_level`"]
        SHADOW_OPTS["`Shadow options
        options.shadowing`"]
    end
    
    CMDLINE --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> DISTRIBUTE
    
    DISTRIBUTE --> ALLOC_OPTS
    DISTRIBUTE --> REPORT_OPTS  
    DISTRIBUTE --> SHADOW_OPTS
```

Sources: [drmemory/frontend.c:120-150](), [common/utils.h:298-320](), [common/alloc.h:44-104](), [drmemory/drmemory.c:118-133]()

## Build System and Deployment Structure

Dr. Memory uses CMake for cross-platform building with a sophisticated structure supporting multiple tools and deployment scenarios.

| Build Target | Output Location | Description | Key Files |
|--------------|-----------------|-------------|-----------|
| **drmemory** | `bin/drmemory` | Main memory debugger tool | `drmemory/drmemory.c` |
| **drheapstat** | `bin/drheapstat` | Heap profiling tool | `drheapstat/drheapstat.c` |
| **drltrace** | `bin/drltrace` | Library call tracer | `drltrace/` |
| **drstrace** | `bin/drstrace` | System call tracer | `drstrace/` |
| **Libraries** | `bin/release/` | Runtime libraries | `libdrmemorylib.so` |
| **Extensions** | `bin/release/` | DRMF extensions | `libumbra.so`, `libdrsyscall.so` |

**Build Configuration Structure:**

```mermaid
graph TD
    CMAKE_MAIN["`CMakeLists.txt
    Main build configuration`"]
    
    subgraph "Tool Configurations"
        DRMEM_BUILD["`TOOL_DR_MEMORY
        Dr. Memory specific build`"]
        DRHEAP_BUILD["`TOOL_DR_HEAPSTAT  
        Dr. Heapstat specific build`"]
    end
    
    subgraph "Platform Detection"
        WINDOWS["`WIN32 detection
        Windows-specific paths`"]
        LINUX["`LINUX detection
        Unix-specific configuration`"]
        MACOS["`APPLE detection
        macOS-specific settings`"]
    end
    
    subgraph "Dependency Management"
        DYNAMORIO["`DynamoRIO integration
        find_package(DynamoRIO)`"]
        EXTENSIONS["`Extension building
        drsyscall, umbra, etc.`"]
        TOOLS["`Tool compilation
        Frontend and libraries`"]
    end
    
    CMAKE_MAIN --> DRMEM_BUILD
    CMAKE_MAIN --> DRHEAP_BUILD
    
    CMAKE_MAIN --> WINDOWS
    CMAKE_MAIN --> LINUX
    CMAKE_MAIN --> MACOS
    
    CMAKE_MAIN --> DYNAMORIO
    DYNAMORIO --> EXTENSIONS
    EXTENSIONS --> TOOLS
```

Sources: [CMakeLists.txt:1-100](), [CMakeLists.txt:673-710](), [CMakeLists.txt:134-155](), [CMakeLists.txt:823-860]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/alloc.c](common/alloc.c)
- [common/alloc.h](common/alloc.h)
- [common/alloc_private.h](common/alloc_private.h)
- [common/alloc_replace.c](common/alloc_replace.c)
- [common/callstack.c](common/callstack.c)
- [common/callstack.h](common/callstack.h)
- [common/utils.c](common/utils.c)
- [common/utils.h](common/utils.h)
- [drheapstat/drheapstat.c](drheapstat/drheapstat.c)
- [drmemory/alloc_drmem.c](drmemory/alloc_drmem.c)
- [drmemory/alloc_drmem.h](drmemory/alloc_drmem.h)
- [drmemory/drmemory.c](drmemory/drmemory.c)
- [drmemory/leak.c](drmemory/leak.c)
- [drmemory/options.c](drmemory/options.c)
- [drmemory/options.h](drmemory/options.h)
- [drmemory/optionsx.h](drmemory/optionsx.h)
- [drmemory/report.c](drmemory/report.c)
- [drmemory/shadow.c](drmemory/shadow.c)
- [drmemory/shadow.h](drmemory/shadow.h)
- [drmemory/stack.c](drmemory/stack.c)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/app_suite/malloc_tests_win.cpp](tests/app_suite/malloc_tests_win.cpp)

</details>



## Purpose and Scope

This document describes the overall system architecture of Dr. Memory, including its layered design, core components, and how they interact to provide memory debugging capabilities. It covers the high-level organization of the codebase, the flow of data through the system, and the relationships between major subsystems.

For information about specific memory tracking algorithms, see [Memory Allocation Tracking](#3.1). For details about error detection mechanisms, see [Error Detection and Reporting](#3.3). For information about the modular extension system, see [Extensions and Framework](#4).

## High-Level Architecture Overview

Dr. Memory is built as a layered system on top of the DynamoRIO dynamic binary instrumentation platform. The architecture follows a modular design that separates concerns into distinct layers, each with well-defined responsibilities.

### System Layer Diagram

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI["frontend.c<br/>Command Line Interface"]
        BUILD["CMakeLists.txt<br/>Build System"]
    end
    
    subgraph "Core Dr. Memory Engine"
        CORE["drmemory.c<br/>Core Logic & Initialization"]
        OPTS["options.c<br/>Configuration Management"]
        REPORT["report.c<br/>Error Detection & Reporting"]
    end
    
    subgraph "Memory Tracking Infrastructure"
        ALLOC["alloc.c<br/>Memory Allocation Tracking"]
        SHADOW["shadow.c<br/>Shadow Memory System"]
        FASTPATH["fastpath.c<br/>Optimized Instrumentation"]
        HEAP["heap.c<br/>Heap Management"]
        REPLACE["alloc_replace.c<br/>Malloc Replacement"]
    end
    
    subgraph "System Integration"
        SYSCALL["syscall.c<br/>System Call Interception"]
        CALLSTACK["callstack.c<br/>Stack Trace Management"]
        LEAK["leak.c<br/>Leak Detection"]
    end
    
    subgraph "DynamoRIO Platform"
        DR["DynamoRIO<br/>Dynamic Binary Instrumentation"]
        DRMGR["drmgr<br/>Manager Extension"]
        DRWRAP["drwrap<br/>Function Wrapping"]
    end
    
    UI --> CORE
    BUILD --> CORE
    CORE --> OPTS
    CORE --> ALLOC
    CORE --> SHADOW
    CORE --> SYSCALL
    CORE --> REPORT
    
    ALLOC --> HEAP
    ALLOC --> REPLACE
    SHADOW --> FASTPATH
    REPORT --> CALLSTACK
    REPORT --> LEAK
    
    CORE --> DR
    ALLOC --> DRMGR
    SHADOW --> DRWRAP
```

Sources: [drmemory/drmemory.c:55-80](), [common/alloc.c:24-25](), [drmemory/report.c:24-25](), [drmemory/shadow.c:23-27]()

## Core Component Initialization Flow

The system follows a specific initialization sequence managed by the `drmemory.c` core module, with each subsystem having distinct initialization responsibilities.

### Initialization Sequence Diagram

```mermaid
sequenceDiagram
    participant APP as "Target Application"
    participant CORE as "drmemory.c::dr_client_main"
    participant OPTS as "options.c::options_init"
    participant ALLOC as "alloc.c::alloc_init"
    participant SHADOW as "shadow.c::shadow_init"
    participant REPORT as "report.c::report_init"
    participant HEAP as "heap.c::heap_init"
    
    APP->>CORE: "DynamoRIO loads client"
    CORE->>OPTS: "drmem_options_init(opstr)"
    OPTS->>OPTS: "Parse command line options"
    CORE->>ALLOC: "alloc_drmem_init()"
    ALLOC->>HEAP: "heap_region_init()"
    CORE->>SHADOW: "shadow_init()"
    SHADOW->>SHADOW: "umbra_init()"
    CORE->>REPORT: "report_init()"
    REPORT->>REPORT: "hashtable_init(&error_table)"
    CORE->>CORE: "Register event callbacks"
```

Sources: [drmemory/drmemory.c:600-700](), [drmemory/options.c:120-133](), [drmemory/alloc_drmem.c:168-247]()

## Memory Tracking Infrastructure

The memory tracking infrastructure consists of several interconnected components that work together to monitor memory operations and detect errors.

### Memory Tracking Data Flow

```mermaid
flowchart TD
    APP["Target Application"] --> INTERCEPT["Interception Layer"]
    
    INTERCEPT --> MALLOC_INT["malloc/free/new/delete<br/>alloc.c::alloc_hook"]
    INTERCEPT --> MEM_ACCESS["Memory Access<br/>shadow.c::check_mem_opnd"]
    INTERCEPT --> SYS_CALL["System Calls<br/>syscall.c::handle_pre_syscall"]
    
    MALLOC_INT --> ALLOC_TRACK["alloc.c::handle_alloc_post<br/>Allocation Tracking"]
    MEM_ACCESS --> SHADOW_UPD["shadow.c::shadow_set_range<br/>Shadow Memory Updates"]
    SYS_CALL --> SYS_MON["syscall.c::handle_post_syscall<br/>System Call Monitoring"]
    
    ALLOC_TRACK --> HEAP_MGMT["heap.c::malloc_chunk_from_start<br/>Heap Management"]
    SHADOW_UPD --> FASTPATH["fastpath.c::instrument_fastpath<br/>Optimized Checks"]
    
    ALLOC_TRACK --> ERROR_DETECT["Error Detection Engine"]
    SHADOW_UPD --> ERROR_DETECT
    SYS_MON --> ERROR_DETECT
    HEAP_MGMT --> ERROR_DETECT
    
    ERROR_DETECT --> REPORT_SYS["report.c::report_error<br/>Error Reporting"]
    REPORT_SYS --> CALLSTACK_SYS["callstack.c::packed_callstack_record<br/>Stack Traces"]
    REPORT_SYS --> OUTPUT["Error Reports & Logs"]
```

Sources: [common/alloc.c:140-158](), [drmemory/shadow.c:74-100](), [drmemory/report.c:300-400](), [common/callstack.c:600-700]()

## Error Detection and Reporting Pipeline

Dr. Memory implements a sophisticated error detection and reporting system that categorizes and tracks different types of memory errors.

### Error Processing Architecture

```mermaid
graph TB
    subgraph "Error Detection"
        UNADDR["Unaddressable Access<br/>shadow.c::check_unaddressable"]
        UNINIT["Uninitialized Read<br/>shadow.c::check_undefined"]
        HEAP_ERR["Invalid Heap Args<br/>alloc.c::check_alloc_routine"]
        LEAK_DET["Memory Leaks<br/>leak.c::leak_scan"]
    end
    
    subgraph "Error Storage"
        ERR_TABLE["error_table<br/>hashtable_t"]
        ERR_HASH["stored_error_hash<br/>report.c::stored_error_hash"]
        ERR_CMP["stored_error_cmp<br/>report.c::stored_error_cmp"]
    end
    
    subgraph "Error Reporting"
        SUPPRESS["Suppression Matching<br/>report.c::suppression_matches"]
        FORMAT["Error Formatting<br/>report.c::print_error_to_buffer"]
        OUTPUT_FILES["results.txt<br/>potential_errors.txt"]
    end
    
    UNADDR --> ERR_TABLE
    UNINIT --> ERR_TABLE
    HEAP_ERR --> ERR_TABLE
    LEAK_DET --> ERR_TABLE
    
    ERR_TABLE --> ERR_HASH
    ERR_TABLE --> ERR_CMP
    
    ERR_HASH --> SUPPRESS
    ERR_CMP --> SUPPRESS
    SUPPRESS --> FORMAT
    FORMAT --> OUTPUT_FILES
```

Sources: [drmemory/report.c:260-400](), [drmemory/leak.c:50-100](), [drmemory/shadow.c:1000-1200]()

## Extension Framework Architecture

Dr. Memory is built on a modular extension framework called DRMF (Dr. Memory Framework) that allows for reusable components across different tools.

### Framework Component Relationships

```mermaid
graph TD
    subgraph "DynamoRIO Foundation"
        DR_CORE["DynamoRIO Core<br/>Dynamic Binary Instrumentation"]
        DRMGR_MGR["drmgr<br/>Extension Manager"]
        DRWRAP_WRAP["drwrap<br/>Function Wrapping API"]
    end
    
    subgraph "DRMF Extensions"
        DRSYSCALL_EXT["drsyscall<br/>System Call Framework"]
        UMBRA_EXT["umbra<br/>Shadow Memory Framework"]  
        DRSYMCACHE_EXT["drsymcache<br/>Symbol Caching"]
        DRFUZZ_EXT["drfuzz<br/>Fuzzing Framework"]
    end
    
    subgraph "Tools Built on DRMF"
        DRMEMORY_TOOL["Dr. Memory<br/>drmemory.c"]
        DRHEAPSTAT_TOOL["Dr. Heapstat<br/>drheapstat.c"]
        DRLTRACE_TOOL["drltrace<br/>Library Call Tracer"]
        DRSTRACE_TOOL["drstrace<br/>System Call Tracer"]
    end
    
    DR_CORE --> DRMGR_MGR
    DR_CORE --> DRWRAP_WRAP
    
    DRMGR_MGR --> DRSYSCALL_EXT
    DRMGR_MGR --> UMBRA_EXT
    DRMGR_MGR --> DRSYMCACHE_EXT
    DRWRAP_WRAP --> DRFUZZ_EXT
    
    DRSYSCALL_EXT --> DRMEMORY_TOOL
    UMBRA_EXT --> DRMEMORY_TOOL
    DRSYMCACHE_EXT --> DRMEMORY_TOOL
    
    DRSYSCALL_EXT --> DRHEAPSTAT_TOOL
    UMBRA_EXT --> DRHEAPSTAT_TOOL
    
    DRSYSCALL_EXT --> DRLTRACE_TOOL
    DRSYSCALL_EXT --> DRSTRACE_TOOL
```

Sources: [drheapstat/drheapstat.c:27-40](), [drmemory/drmemory.c:55-80]()

## Configuration and Options System

The system uses a centralized configuration management approach that supports both command-line options and runtime configuration changes.

### Configuration System Structure

| Component | File | Responsibility |
|-----------|------|----------------|
| Option Definitions | [drmemory/optionsx.h:44-700]() | Macro-based option declarations |
| Option Parsing | [drmemory/options.c:120-200]() | Command-line argument processing |
| Option Storage | [drmemory/options.h:33-50]() | `drmemory_options_t` structure |
| Option Validation | [drmemory/options.c:300-500]() | Cross-option dependency checking |
| Runtime Access | Global `options` variable | Thread-safe option access |

The options system uses a macro-based approach where options are defined once in `optionsx.h` and automatically generate parsing code, documentation, and validation logic.

Sources: [drmemory/optionsx.h:44-700](), [drmemory/options.c:120-500](), [drmemory/options.h:33-50]()

## Build and Testing Infrastructure

Dr. Memory employs a comprehensive build and testing system that ensures quality across multiple platforms and configurations.

### Build System Architecture

```mermaid
graph TB
    subgraph "Source Organization"
        SRC_COMMON["common/<br/>Shared Components"]
        SRC_DRMEM["drmemory/<br/>Core Memory Debugger"] 
        SRC_DRHEAP["drheapstat/<br/>Heap Profiler"]
        SRC_TESTS["tests/<br/>Test Suite"]
    end
    
    subgraph "Build Configuration"
        CMAKE_MAIN["CMakeLists.txt<br/>Main Build Script"]
        CMAKE_TESTS["tests/CMakeLists.txt<br/>Test Build Script"]
        RUNTEST["tests/runtest.cmake<br/>Test Execution"]
    end
    
    subgraph "Testing Infrastructure"
        UNIT_TESTS["Unit Tests<br/>Individual Component Testing"]
        APP_SUITE["app_suite/<br/>Application Integration Tests"]
        CI_TESTS["GitHub Actions<br/>Continuous Integration"]
    end
    
    subgraph "Output Artifacts"
        DRMEM_LIB["drmemory library"]
        DRHEAP_LIB["drheapstat library"]
        TOOLS["drltrace, drstrace tools"]
        PACKAGES["Release packages"]
    end
    
    SRC_COMMON --> CMAKE_MAIN
    SRC_DRMEM --> CMAKE_MAIN
    SRC_DRHEAP --> CMAKE_MAIN
    SRC_TESTS --> CMAKE_TESTS
    
    CMAKE_MAIN --> DRMEM_LIB
    CMAKE_MAIN --> DRHEAP_LIB
    CMAKE_MAIN --> TOOLS
    CMAKE_TESTS --> RUNTEST
    
    RUNTEST --> UNIT_TESTS
    RUNTEST --> APP_SUITE
    CI_TESTS --> PACKAGES
```

Sources: [tests/CMakeLists.txt:22-50](), [tests/CMakeLists.txt:280-400](), [tests/app_suite/malloc_tests_win.cpp:1-50]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/alloc.c](common/alloc.c)
- [common/alloc.h](common/alloc.h)
- [common/alloc_private.h](common/alloc_private.h)
- [common/alloc_replace.c](common/alloc_replace.c)
- [common/callstack.c](common/callstack.c)
- [common/callstack.h](common/callstack.h)
- [drheapstat/drheapstat.c](drheapstat/drheapstat.c)
- [drmemory/alloc_drmem.c](drmemory/alloc_drmem.c)
- [drmemory/alloc_drmem.h](drmemory/alloc_drmem.h)
- [drmemory/leak.c](drmemory/leak.c)
- [drmemory/options.c](drmemory/options.c)
- [drmemory/options.h](drmemory/options.h)
- [drmemory/optionsx.h](drmemory/optionsx.h)
- [drmemory/report.c](drmemory/report.c)
- [drmemory/shadow.c](drmemory/shadow.c)
- [drmemory/shadow.h](drmemory/shadow.h)
- [drmemory/stack.c](drmemory/stack.c)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/app_suite/malloc_tests_win.cpp](tests/app_suite/malloc_tests_win.cpp)

</details>



This document provides an overview of the main functional components that make up Dr. Memory's memory debugging capabilities. These components work together to track memory allocations, monitor memory state, detect errors, and generate reports.

For information about the overall system architecture, see [System Architecture](#2). For details about specific extensions and framework components, see [Extensions and Framework](#4).

## Component Overview

Dr. Memory's core functionality is built around five primary components that work in concert to provide comprehensive memory debugging:

### Core Component Architecture

```mermaid
graph TB
    subgraph "Memory Tracking"
        ALLOC["alloc.c<br/>Allocation Tracking"]
        REPLACE["alloc_replace.c<br/>Allocator Replacement"]
        HEAP["heap.c<br/>Heap Management"]
    end
    
    subgraph "Memory State Monitoring"
        SHADOW["shadow.c<br/>Shadow Memory System"]
        UMBRA["umbra<br/>Shadow Memory Framework"]
    end
    
    subgraph "Error Detection & Reporting"
        REPORT["report.c<br/>Error Detection & Reporting"]
        LEAK["leak.c<br/>Leak Detection"]
        CALLSTACK["callstack.c<br/>Callstack Management"]
    end
    
    subgraph "System Integration"
        SYSCALL["syscall.c<br/>System Call Monitoring"]
        REPLACE_LIB["replace.c<br/>Library Function Replacement"]
    end
    
    ALLOC --> SHADOW
    REPLACE --> ALLOC
    HEAP --> ALLOC
    SHADOW --> UMBRA
    ALLOC --> REPORT
    SHADOW --> REPORT
    REPORT --> LEAK
    REPORT --> CALLSTACK
    SYSCALL --> ALLOC
    REPLACE_LIB --> ALLOC
```

**Core Component Data Flow**
```mermaid
flowchart LR
    APP["Application<br/>Memory Operations"] --> INTERCEPT["Interception Layer"]
    
    INTERCEPT --> ALLOC_TRACK["alloc.c<br/>Track malloc/free"]
    INTERCEPT --> SYSCALL_MON["syscall.c<br/>Monitor System Calls"]
    INTERCEPT --> LIB_REPLACE["replace.c<br/>Replace Library Functions"]
    
    ALLOC_TRACK --> SHADOW_UPD["shadow.c<br/>Update Shadow Memory"]
    SYSCALL_MON --> SHADOW_UPD
    
    SHADOW_UPD --> ERROR_CHECK["Error Detection"]
    ALLOC_TRACK --> ERROR_CHECK
    
    ERROR_CHECK --> REPORT_GEN["report.c<br/>Generate Reports"]
    REPORT_GEN --> CALLSTACK_SYM["callstack.c<br/>Symbolize Callstacks"]
    
    REPORT_GEN --> USER_OUTPUT["Error Reports<br/>& Leak Information"]
```

Sources: [drmemory/drmemory.c](), [common/alloc.c:1-100](), [drmemory/shadow.c:1-50](), [drmemory/report.c:1-50]()

## Memory Allocation Tracking

The allocation tracking subsystem monitors all memory allocation and deallocation operations in the target application. This component is responsible for intercepting malloc, free, new, delete, and related operations.

### Allocation Tracking Architecture

```mermaid
graph TB
    subgraph "Allocation Interface"
        MALLOC_IF["malloc_interface_t<br/>Per-malloc API interface"]
        ALLOC_OPS["alloc_options_t<br/>Configuration options"]
    end
    
    subgraph "Routine Management"
        ROUTINE_TABLE["alloc_routine_table<br/>Hashtable of entry points"]
        ROUTINE_ENTRY["alloc_routine_entry_t<br/>Individual routine entries"]
        ROUTINE_SET["alloc_routine_set_t<br/>Sets of malloc routines"]
    end
    
    subgraph "Allocation Modes"
        WRAP_MODE["Wrapping Mode<br/>alloc.c"]
        REPLACE_MODE["Replacement Mode<br/>alloc_replace.c"]
    end
    
    subgraph "Heap Management"
        CHUNK_HEADER["chunk_header_t<br/>Allocation metadata"]
        FREE_LISTS["free_lists_t<br/>Delayed free management"]
        ARENA_HEADER["arena_header_t<br/>Memory arena headers"]
    end
    
    MALLOC_IF --> ROUTINE_TABLE
    ALLOC_OPS --> WRAP_MODE
    ALLOC_OPS --> REPLACE_MODE
    ROUTINE_TABLE --> ROUTINE_ENTRY
    ROUTINE_ENTRY --> ROUTINE_SET
    REPLACE_MODE --> CHUNK_HEADER
    REPLACE_MODE --> FREE_LISTS
    REPLACE_MODE --> ARENA_HEADER
```

### Key Data Structures

The allocation tracking system uses several key data structures:

| Structure | Purpose | Location |
|-----------|---------|----------|
| `malloc_interface_t` | API interface for malloc operations | [common/alloc.c:114]() |
| `alloc_routine_entry_t` | Individual allocation routine entry | [common/alloc.c:608-620]() |
| `alloc_routine_set_t` | Set of related allocation routines | [common/alloc.c:623-653]() |
| `chunk_header_t` | Metadata for individual allocations | [common/alloc_replace.c:172-220]() |
| `arena_header_t` | Header for memory arena management | [common/alloc_replace.c:291-336]() |

The system supports both wrapping mode (intercepting existing allocators) and replacement mode (providing its own allocator implementation).

Sources: [common/alloc.c:113-120](), [common/alloc.c:608-653](), [common/alloc_replace.c:172-336](), [common/alloc.h:44-96]()

## Shadow Memory System

The shadow memory system maintains metadata about every byte of application memory, tracking both addressability and definedness. This is the foundation for detecting unaddressable accesses and uninitialized reads.

### Shadow Memory Architecture

```mermaid
graph TB
    subgraph "Shadow Memory Framework"
        UMBRA_MAP["umbra_map_t *umbra_map<br/>Shadow memory mapping"]
        UMBRA_INFO["umbra_shadow_memory_info_t<br/>Shadow memory information"]
    end
    
    subgraph "Shadow Values"
        UNADDR["SHADOW_UNADDRESSABLE (0x1)<br/>Memory not accessible"]
        UNDEF["SHADOW_UNDEFINED (0x3)<br/>Accessible but uninitialized"]
        DEF["SHADOW_DEFINED (0x0)<br/>Accessible and initialized"]
        BITLEVEL["SHADOW_DEFINED_BITLEVEL (0x2)<br/>Bit-level definedness"]
    end
    
    subgraph "Shadow Operations"
        SHADOW_SET["shadow_set_byte()<br/>Set shadow value"]
        SHADOW_GET["shadow_get_byte()<br/>Get shadow value"]
        SHADOW_CHECK["shadow_check_range()<br/>Check memory range"]
    end
    
    subgraph "Memory Mapping"
        BITMAP["bitmap_t<br/>2 bits per app byte"]
        BYTEMAP["bytemap<br/>1 byte per 4 app bytes"]
    end
    
    UMBRA_MAP --> SHADOW_SET
    UMBRA_MAP --> SHADOW_GET
    UMBRA_MAP --> SHADOW_CHECK
    
    SHADOW_SET --> UNADDR
    SHADOW_SET --> UNDEF
    SHADOW_SET --> DEF
    SHADOW_SET --> BITLEVEL
    
    SHADOW_SET --> BITMAP
    SHADOW_SET --> BYTEMAP
```

### Shadow Value Encoding

Dr. Memory uses a 2-bit encoding per application byte to track memory state:

| Bit Pattern | Value | Meaning |
|-------------|-------|---------|
| `01` | `SHADOW_UNADDRESSABLE` | Memory not accessible |
| `11` | `SHADOW_UNDEFINED` | Accessible but uninitialized |
| `00` | `SHADOW_DEFINED` | Accessible and initialized |
| `10` | `SHADOW_DEFINED_BITLEVEL` | Bit-level definedness tracking |

The system supports both 4-to-1 byte mapping (when only checking addressability) and 2-bit-per-byte mapping (when checking both addressability and definedness).

Sources: [drmemory/shadow.c:40-162](), [drmemory/shadow.h:53-58](), [drmemory/shadow.c:160-200]()

## Error Detection and Reporting

The error detection and reporting subsystem identifies memory errors, manages error deduplication, handles suppressions, and generates user-visible error reports.

### Error Detection Architecture

```mermaid
graph TB
    subgraph "Error Storage"
        ERROR_TABLE["error_table<br/>Hashtable for deduplication"]
        STORED_ERROR["stored_error_t<br/>Stored error information"]
        ERROR_LOCK["error_lock<br/>Synchronization"]
    end
    
    subgraph "Error Types"
        UNADDR_ERR["ERROR_UNADDRESSABLE<br/>Invalid memory access"]
        UNINIT_ERR["ERROR_UNDEFINED<br/>Uninitialized read"]
        HEAP_ERR["ERROR_INVALID_HEAP_ARG<br/>Invalid heap operation"]
        LEAK_ERR["ERROR_LEAK<br/>Memory leak"]
    end
    
    subgraph "Suppression System"
        SUPP_LIST["supp_list[ERROR_MAX_VAL]<br/>Suppression lists by type"]
        SUPP_SPEC["suppress_spec_t<br/>Individual suppression"]
        SUPP_FRAME["suppress_frame_t<br/>Callstack frame pattern"]
    end
    
    subgraph "Report Generation"
        ERROR_TOPRINT["error_toprint_t<br/>Error report data"]
        ERROR_CALLSTACK["error_callstack_t<br/>Symbolized callstack"]
    end
    
    ERROR_TABLE --> STORED_ERROR
    ERROR_LOCK --> ERROR_TABLE
    
    STORED_ERROR --> UNADDR_ERR
    STORED_ERROR --> UNINIT_ERR
    STORED_ERROR --> HEAP_ERR
    STORED_ERROR --> LEAK_ERR
    
    SUPP_LIST --> SUPP_SPEC
    SUPP_SPEC --> SUPP_FRAME
    
    STORED_ERROR --> ERROR_TOPRINT
    ERROR_TOPRINT --> ERROR_CALLSTACK
```

### Error Processing Flow

```mermaid
flowchart LR
    DETECT["Error Detection"] --> DEDUP["Deduplication Check<br/>error_table lookup"]
    DEDUP --> NEW_ERR{New Error?}
    NEW_ERR -->|Yes| STORE["Store in error_table<br/>stored_error_t"]
    NEW_ERR -->|No| UPDATE["Update count<br/>stored_error_t.count++"]
    
    STORE --> SUPPRESS_CHECK["Suppression Check<br/>supp_list matching"]
    UPDATE --> SUPPRESS_CHECK
    
    SUPPRESS_CHECK --> SUPPRESSED{Suppressed?}
    SUPPRESSED -->|No| REPORT["Generate Report<br/>error_toprint_t"]
    SUPPRESSED -->|Yes| LOG_SUPP["Log Suppressed<br/>(if enabled)"]
    
    REPORT --> SYMBOLIZE["Symbolize Callstack<br/>error_callstack_t"]
    SYMBOLIZE --> OUTPUT["Output to User<br/>results.txt, stderr"]
```

Sources: [drmemory/report.c:235-297](), [drmemory/report.c:354-390](), [drmemory/report.c:181-229]()

## Callstack Management

The callstack management component records, stores, and symbolizes call stacks for error reporting and allocation site tracking. It provides both binary storage for efficiency and symbolized output for readability.

### Callstack Architecture

```mermaid
graph TB
    subgraph "Binary Callstacks"
        PACKED_CS["packed_callstack_t<br/>Compressed callstack storage"]
        PACKED_FRAME["packed_frame_t<br/>Individual frame (24-bit modoffs)"]
        FULL_FRAME["full_frame_t<br/>Full frame (when >256 modules)"]
    end
    
    subgraph "Module Management"
        MODNAME_TABLE["modname_table<br/>Module name hashtable"]
        MODNAME_INFO["modname_info_t<br/>Module information"]
        MODNAME_ARRAY["modname_array[MAX_MODNAMES_STORED]<br/>Index to name mapping"]
        MODULE_TREE["module_tree<br/>Module address ranges"]
    end
    
    subgraph "Symbolized Callstacks"
        SYM_CS["symbolized_callstack_t<br/>Human-readable callstack"]
        SYM_FRAME["symbolized_frame_t<br/>Symbolized frame info"]
    end
    
    subgraph "Callstack Options"
        CS_OPTS["callstack_options_t<br/>Configuration"]
        STYLE_FLAGS["callstack_style flags<br/>Display formatting"]
    end
    
    PACKED_CS --> PACKED_FRAME
    PACKED_CS --> FULL_FRAME
    
    PACKED_FRAME --> MODNAME_ARRAY
    MODNAME_ARRAY --> MODNAME_INFO
    MODNAME_INFO --> MODNAME_TABLE
    
    MODULE_TREE --> MODNAME_INFO
    
    PACKED_CS --> SYM_CS
    SYM_CS --> SYM_FRAME
    
    CS_OPTS --> STYLE_FLAGS
    STYLE_FLAGS --> SYM_CS
```

### Frame Storage Optimization

The callstack system uses a space-efficient encoding:

| Frame Type | Module Count | Offset Bits | Description |
|------------|--------------|-------------|-------------|
| `packed_frame_t` | ≤ 256 modules | 24 bits | Compact encoding with 8-bit module index |
| `full_frame_t` | > 256 modules | Full size_t | Full encoding with module pointer |

The system automatically switches between packed and full frames based on the number of loaded modules.

Sources: [common/callstack.c:117-200](), [common/callstack.c:144-178](), [common/callstack.c:254-283](), [common/callstack.h:156-163]()

## System Call Monitoring

The system call monitoring component intercepts and analyzes system calls that perform memory-related operations, ensuring that Dr. Memory can track memory state changes that occur at the kernel level.

### System Call Integration

```mermaid
graph TB
    subgraph "System Call Framework"
        DRSYSCALL["drsyscall extension<br/>System call monitoring"]
        SYSCALL_FILTER["System call filtering<br/>Memory-related calls"]
    end
    
    subgraph "Monitored Operations"
        MMAP_CALLS["mmap/VirtualAlloc<br/>Memory mapping"]
        BRK_CALLS["brk/sbrk<br/>Heap expansion"]
        MUNMAP_CALLS["munmap/VirtualFree<br/>Memory unmapping"]
    end
    
    subgraph "Integration Points"
        SHADOW_UPDATE["Shadow memory updates<br/>Mark new regions"]
        ALLOC_TRACK["Allocation tracking<br/>Track system allocations"]
        HEAP_REGIONS["Heap region management<br/>New/removed regions"]
    end
    
    DRSYSCALL --> SYSCALL_FILTER
    SYSCALL_FILTER --> MMAP_CALLS
    SYSCALL_FILTER --> BRK_CALLS
    SYSCALL_FILTER --> MUNMAP_CALLS
    
    MMAP_CALLS --> SHADOW_UPDATE
    BRK_CALLS --> SHADOW_UPDATE
    MUNMAP_CALLS --> SHADOW_UPDATE
    
    SHADOW_UPDATE --> ALLOC_TRACK
    SHADOW_UPDATE --> HEAP_REGIONS
```

Sources: Based on architecture diagrams and [drmemory/drmemory.c]() integration patterns

## Library Function Replacement

The library function replacement component replaces or wraps standard C library functions to avoid false positives and ensure accurate memory tracking. This includes functions like `memset`, `strcpy`, and other memory manipulation routines.

### Function Replacement Strategy

```mermaid
graph TB
    subgraph "Replacement Types"
        WRAP_FUNCS["Function Wrapping<br/>Pre/post hooks"]
        REPLACE_FUNCS["Function Replacement<br/>Complete substitution"]
    end
    
    subgraph "Target Functions"
        MEM_FUNCS["Memory functions<br/>memset, memcpy, memmove"]
        STR_FUNCS["String functions<br/>strcpy, strcat, strlen"]
        HEAP_FUNCS["Heap functions<br/>malloc, free, realloc"]
    end
    
    subgraph "Integration"
        SHADOW_AWARE["Shadow-aware implementations<br/>Update shadow memory"]
        FAST_PATH["Fastpath optimizations<br/>Bulk memory operations"]
    end
    
    WRAP_FUNCS --> MEM_FUNCS
    WRAP_FUNCS --> STR_FUNCS
    REPLACE_FUNCS --> HEAP_FUNCS
    
    MEM_FUNCS --> SHADOW_AWARE
    STR_FUNCS --> SHADOW_AWARE
    HEAP_FUNCS --> SHADOW_AWARE
    
    SHADOW_AWARE --> FAST_PATH
```

Sources: Based on architecture diagrams and replacement patterns in [common/alloc.c:26-45]()

## Component Interaction Patterns

The core components interact through well-defined interfaces and shared data structures:

### Inter-Component Communication

```mermaid
graph LR
    subgraph "Data Flow Patterns"
        ALLOC_TO_SHADOW["Allocation → Shadow<br/>Mark allocated regions"]
        SHADOW_TO_REPORT["Shadow → Report<br/>Check memory state"]
        REPORT_TO_CALLSTACK["Report → Callstack<br/>Symbolize errors"]
    end
    
    subgraph "Shared Resources"
        ERROR_LOCK_SH["error_lock<br/>Error table synchronization"]
        MALLOC_LOCK_SH["malloc locks<br/>Allocation synchronization"]
        MODNAME_LOCK_SH["modname_table lock<br/>Module info synchronization"]
    end
    
    ALLOC_TO_SHADOW --> SHADOW_TO_REPORT
    SHADOW_TO_REPORT --> REPORT_TO_CALLSTACK
    
    ERROR_LOCK_SH -.-> SHADOW_TO_REPORT
    MALLOC_LOCK_SH -.-> ALLOC_TO_SHADOW
    MODNAME_LOCK_SH -.-> REPORT_TO_CALLSTACK
```

This modular design allows each component to focus on its specific responsibilities while maintaining clear interfaces for integration with other components.

Sources: [common/alloc.c:260-270](), [drmemory/report.c:260-274](), [common/callstack.c:210-230]()

---

# Page: Memory Allocation Tracking

# Memory Allocation Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/alloc.c](common/alloc.c)
- [common/alloc.h](common/alloc.h)
- [common/alloc_private.h](common/alloc_private.h)
- [common/alloc_replace.c](common/alloc_replace.c)
- [common/heap.c](common/heap.c)
- [common/heap.h](common/heap.h)
- [drheapstat/drheapstat.c](drheapstat/drheapstat.c)
- [drmemory/alloc_drmem.c](drmemory/alloc_drmem.c)
- [drmemory/alloc_drmem.h](drmemory/alloc_drmem.h)
- [drmemory/leak.c](drmemory/leak.c)
- [tests/app_suite/malloc_tests_win.cpp](tests/app_suite/malloc_tests_win.cpp)

</details>



Dr. Memory's memory allocation tracking system provides comprehensive monitoring and instrumentation of heap allocations across different platforms and allocators. This system intercepts and tracks `malloc`, `free`, `new`, `delete`, and platform-specific allocation routines to enable memory debugging, leak detection, and heap profiling capabilities.

For information about leak detection algorithms, see [Leak Detection](#3.3). For details about shadow memory integration, see [Shadow Memory System](#3.2). For heap profiling capabilities, see [Dr. Heapstat](#5.2).

## System Architecture

The allocation tracking system is built around a modular architecture that supports both wrapping existing allocators and replacing them entirely. The core infrastructure provides a unified interface for different allocation tracking strategies.

### Core Architecture Diagram

```mermaid
graph TB
    subgraph "Client Tools"
        DRMEM["Dr. Memory<br/>(drmemory)"]
        DRHEAP["Dr. Heapstat<br/>(drheapstat)"] 
        TOOLS["Other Tools"]
    end

    subgraph "Allocation Tracking Core"
        ALLOC_INIT["alloc_init()<br/>alloc.c"]
        MALLOC_INTERFACE["malloc_interface_t<br/>Function Pointers"]
        ALLOC_OPTIONS["alloc_options_t<br/>Configuration"]
    end

    subgraph "Tracking Modes"
        WRAP_MODE["Wrapping Mode<br/>alloc.c"]
        REPLACE_MODE["Replacement Mode<br/>alloc_replace.c"]
    end

    subgraph "Platform Handlers"
        WIN_RTL["Windows RTL Heap<br/>RtlAllocateHeap"]
        LINUX_LIBC["Linux libc<br/>malloc/free"]
        MACOS_ZONES["macOS Zones<br/>malloc_zone_*"]
    end

    subgraph "Client Callbacks"
        CLIENT_PRE["client_add_malloc_pre()"]
        CLIENT_POST["client_add_malloc_post()"]
        CLIENT_HANDLE["client_handle_malloc()"]
        CLIENT_FREE["client_handle_free()"]
    end

    DRMEM --> ALLOC_INIT
    DRHEAP --> ALLOC_INIT
    TOOLS --> ALLOC_INIT

    ALLOC_INIT --> MALLOC_INTERFACE
    ALLOC_INIT --> ALLOC_OPTIONS

    MALLOC_INTERFACE --> WRAP_MODE
    MALLOC_INTERFACE --> REPLACE_MODE

    WRAP_MODE --> WIN_RTL
    WRAP_MODE --> LINUX_LIBC
    WRAP_MODE --> MACOS_ZONES

    REPLACE_MODE --> WIN_RTL
    REPLACE_MODE --> LINUX_LIBC
    REPLACE_MODE --> MACOS_ZONES

    WRAP_MODE --> CLIENT_PRE
    WRAP_MODE --> CLIENT_POST
    WRAP_MODE --> CLIENT_HANDLE
    WRAP_MODE --> CLIENT_FREE

    REPLACE_MODE --> CLIENT_PRE
    REPLACE_MODE --> CLIENT_POST
    REPLACE_MODE --> CLIENT_HANDLE
    REPLACE_MODE --> CLIENT_FREE
```

Sources: [common/alloc.c:160-165](), [common/alloc.h:44-104](), [common/alloc_private.h:311-342]()

## Core Data Structures

The allocation tracking system uses several key data structures to maintain allocation state and configuration.

### Key Data Structures

| Structure | Purpose | Location |
|-----------|---------|----------|
| `alloc_options_t` | Configuration options for allocation tracking | [common/alloc.h:44-104]() |
| `malloc_info_t` | Information about a malloc chunk | [common/alloc.h:129-140]() |
| `malloc_interface_t` | Function pointers for allocation operations | [common/alloc_private.h:311-342]() |
| `alloc_routine_entry_t` | Entry for tracked allocation routines | [common/alloc.c:608-620]() |
| `chunk_header_t` | Header for replacement allocator chunks | [common/alloc_replace.c:172-220]() |

The `alloc_options_t` structure controls key behaviors:

- **`track_allocs`** - Enable allocation tracking
- **`replace_malloc`** - Use replacement allocator vs wrapping
- **`redzone_size`** - Size of redzones around allocations
- **`delay_frees`** - Number of frees to delay for use-after-free detection
- **`external_headers`** - Store headers in hashtable vs inline

Sources: [common/alloc.h:44-104](), [common/alloc_replace.c:172-220]()

## Allocation Tracking Flow

The system intercepts allocation and deallocation operations through different mechanisms depending on the configured mode.

### Allocation Tracking Data Flow

```mermaid
flowchart TD
    APP["Application Code<br/>malloc()/free()"]
    
    INTERCEPT{Interception<br/>Layer}
    
    WRAP_PATH["Wrapping Mode<br/>drwrap"]
    REPLACE_PATH["Replacement Mode<br/>drwrap_replace_native"]
    
    PRE_HOOK["Pre-allocation Hook<br/>alloc_hook()"]
    POST_HOOK["Post-allocation Hook<br/>handle_alloc_post()"]
    
    CLIENT_PRE_CB["client_add_malloc_pre()"]
    CLIENT_POST_CB["client_add_malloc_post()"]
    CLIENT_HANDLE_CB["client_handle_malloc()"]
    
    MALLOC_ADD["malloc_add()<br/>Add to tracking table"]
    
    SHADOW_UPDATE["Shadow Memory Update<br/>shadow_set_range()"]
    PATTERN_UPDATE["Pattern Mode Update<br/>pattern_handle_malloc()"]
    LEAK_UPDATE["Leak Detection Update<br/>leak_handle_alloc()"]
    
    APP --> INTERCEPT
    
    INTERCEPT --> WRAP_PATH
    INTERCEPT --> REPLACE_PATH
    
    WRAP_PATH --> PRE_HOOK
    REPLACE_PATH --> PRE_HOOK
    
    PRE_HOOK --> CLIENT_PRE_CB
    CLIENT_PRE_CB --> POST_HOOK
    
    POST_HOOK --> CLIENT_POST_CB
    POST_HOOK --> MALLOC_ADD
    POST_HOOK --> CLIENT_HANDLE_CB
    
    CLIENT_HANDLE_CB --> SHADOW_UPDATE
    CLIENT_HANDLE_CB --> PATTERN_UPDATE
    CLIENT_HANDLE_CB --> LEAK_UPDATE
```

Sources: [common/alloc.c:140-144](), [drmemory/alloc_drmem.c:518-555](), [common/alloc.c:192-194]()

## Wrapping vs Replacement Modes

Dr. Memory supports two fundamental approaches to allocation tracking:

### Wrapping Mode

In wrapping mode, the system intercepts calls to existing allocators using DynamoRIO's `drwrap` API. The original allocator performs the actual allocation, while Dr. Memory adds tracking information and redzones.

**Key characteristics:**
- Uses original allocator (libc malloc, Windows heap, etc.)
- Adds redzones around allocations
- Stores tracking information in redzone headers
- Must ignore instrumentation of allocator internals

**Implementation:** [common/alloc.c:140-900]()

### Replacement Mode

In replacement mode, Dr. Memory completely replaces the application's allocator with its own implementation. This provides more control but requires implementing a full allocator.

**Key characteristics:**
- Custom allocator implementation with arenas and free lists  
- Built-in redzone and header management
- Configurable delay-free queues
- More predictable behavior across platforms

**Implementation:** [common/alloc_replace.c:1-4000]()

### Mode Selection Logic

```mermaid
graph TD
    START["alloc_init()"]
    CHECK_OPTIONS{"alloc_ops.replace_malloc?"}
    
    WRAP_INIT["Initialize Wrapping Mode<br/>malloc_wrap_init()"]
    REPLACE_INIT["Initialize Replacement Mode<br/>alloc_replace_init()"]
    
    WRAP_INTERFACE["Set malloc_interface<br/>to wrapping functions"]
    REPLACE_INTERFACE["Set malloc_interface<br/>to replacement functions"]
    
    START --> CHECK_OPTIONS
    CHECK_OPTIONS -->|false| WRAP_INIT
    CHECK_OPTIONS -->|true| REPLACE_INIT
    
    WRAP_INIT --> WRAP_INTERFACE
    REPLACE_INIT --> REPLACE_INTERFACE
```

Sources: [common/alloc.c:1584-1590](), [common/alloc_replace.c:4950-4980]()

## Platform-Specific Implementation

The allocation tracking system adapts to different platform allocators through a unified interface.

### Platform Allocator Support

| Platform | Primary Allocator | Secondary Allocators | Key Routines |
|----------|-------------------|---------------------|--------------|
| **Windows** | RTL Heap | libc, debug CRT | `RtlAllocateHeap`, `RtlFreeHeap` |
| **Linux** | glibc malloc | tcmalloc, jemalloc | `malloc`, `free`, `__libc_malloc` |
| **macOS** | malloc zones | libc fallback | `malloc_zone_malloc`, `malloc_zone_free` |

### Windows RTL Heap Integration

Windows allocation tracking primarily focuses on the RTL (Run-Time Library) heap routines that underlie higher-level APIs:

```mermaid
graph TD
    KERNEL32["kernel32.dll<br/>HeapAlloc/HeapFree"]
    MSVCRT["msvcrt.dll<br/>malloc/free"]
    APP_NEW["Application<br/>new/delete"]
    
    RTL_ALLOC["RtlAllocateHeap"]
    RTL_FREE["RtlFreeHeap"] 
    RTL_SIZE["RtlSizeHeap"]
    
    ALLOC_HOOK["Dr. Memory<br/>RTL_ROUTINE_MALLOC"]
    FREE_HOOK["Dr. Memory<br/>RTL_ROUTINE_FREE"]
    
    KERNEL32 --> RTL_ALLOC
    MSVCRT --> RTL_ALLOC
    APP_NEW --> RTL_ALLOC
    
    KERNEL32 --> RTL_FREE
    MSVCRT --> RTL_FREE
    APP_NEW --> RTL_FREE
    
    RTL_ALLOC --> ALLOC_HOOK
    RTL_FREE --> FREE_HOOK
    RTL_SIZE --> ALLOC_HOOK
```

Sources: [common/alloc.c:534-599](), [common/alloc_private.h:123-151]()

### Linux libc Integration

On Linux, the system tracks libc malloc routines and handles different malloc implementations:

**Tracked routines:**
- Standard: `malloc`, `free`, `realloc`, `calloc`
- Alignment: `posix_memalign`, `memalign`, `valloc`
- Internal: `__libc_malloc`, `__libc_free`
- Alternative: `tc_malloc` (tcmalloc), custom allocators

Sources: [common/alloc.c:317-403](), [common/alloc.c:359-377]()

## Client Integration Interface

The allocation tracking system provides callbacks that allow client tools to hook into allocation events.

### Client Callback Interface

```mermaid
sequenceDiagram
    participant App
    participant AllocTracker as "Alloc Tracker"
    participant Client as "Client Tool"
    participant Shadow as "Shadow Memory"

    App->>AllocTracker: malloc(size)
    AllocTracker->>Client: client_add_malloc_pre()
    Note over Client: Store callstack,<br/>prepare client data
    Client-->>AllocTracker: return client_data
    
    AllocTracker->>AllocTracker: malloc_add()<br/>Add to tracking table
    AllocTracker->>Client: client_add_malloc_post()
    AllocTracker->>Client: client_handle_malloc()
    
    Client->>Shadow: shadow_set_range()<br/>Mark as defined/undefined
    Client->>Client: leak_handle_alloc()<br/>Update leak tracking
    
    AllocTracker-->>App: return pointer
```

### Key Client Callbacks

| Callback | Purpose | When Called |
|----------|---------|-------------|
| `client_add_malloc_pre()` | Store allocation metadata | Before adding to tracking table |
| `client_add_malloc_post()` | Post-allocation processing | After adding to tracking table |
| `client_handle_malloc()` | Update client state | After allocation tracking complete |
| `client_handle_free()` | Process free operation | During free processing |
| `client_malloc_data_free()` | Clean up client data | When removing allocation |

Sources: [common/alloc.h:334-351](), [drmemory/alloc_drmem.c:448-475]()

## Routine Detection and Classification

The system automatically detects and classifies allocation routines across different libraries and platforms.

### Routine Type Classification

```mermaid
graph TD
    ROUTINE_DETECT["Routine Detection<br/>find_alloc_routines()"]
    
    LIBC_ROUTINES["LIBC Routines<br/>malloc, free, etc."]
    CPP_ROUTINES["C++ Operators<br/>new, delete, etc."]
    RTL_ROUTINES["Windows RTL<br/>RtlAllocateHeap, etc."]
    CRTDBG_ROUTINES["Debug CRT<br/>_malloc_dbg, etc."]
    
    ROUTINE_TABLE["alloc_routine_table<br/>hashtable_t"]
    ROUTINE_ENTRY["alloc_routine_entry_t<br/>{pc, type, name, set}"]
    
    ROUTINE_DETECT --> LIBC_ROUTINES
    ROUTINE_DETECT --> CPP_ROUTINES
    ROUTINE_DETECT --> RTL_ROUTINES
    ROUTINE_DETECT --> CRTDBG_ROUTINES
    
    LIBC_ROUTINES --> ROUTINE_TABLE
    CPP_ROUTINES --> ROUTINE_TABLE
    RTL_ROUTINES --> ROUTINE_TABLE
    CRTDBG_ROUTINES --> ROUTINE_TABLE
    
    ROUTINE_TABLE --> ROUTINE_ENTRY
```

The system maintains a hashtable of all detected allocation routines, indexed by program counter (PC). Each entry contains:

- **`pc`** - Address of the routine
- **`type`** - Routine type (e.g., `HEAP_ROUTINE_MALLOC`, `RTL_ROUTINE_FREE`)
- **`name`** - Symbol name of the routine
- **`set`** - Pointer to the routine set this belongs to

Sources: [common/alloc.c:260-263](), [common/alloc.c:608-620](), [common/alloc_private.h:46-155]()

## Integration with Dr. Memory Components

The allocation tracking system integrates tightly with other Dr. Memory subsystems to provide comprehensive memory debugging.

### Component Integration Map

```mermaid
graph TB
    ALLOC_TRACK["Allocation Tracking<br/>alloc.c"]
    
    SHADOW_MEM["Shadow Memory<br/>shadow.c"]
    LEAK_DETECT["Leak Detection<br/>leak.c"] 
    PATTERN_MODE["Pattern Mode<br/>pattern.c"]
    REPORT_SYS["Reporting System<br/>report.c"]
    CALLSTACK_SYS["Callstack System<br/>callstack.c"]
    
    MALLOC_TABLE["Malloc Tracking Table<br/>hashtable_t"]
    CLIENT_DATA["Client Data<br/>packed_callstack_t"]
    
    ALLOC_TRACK --> MALLOC_TABLE
    ALLOC_TRACK --> CLIENT_DATA
    
    MALLOC_TABLE --> SHADOW_MEM
    MALLOC_TABLE --> LEAK_DETECT
    MALLOC_TABLE --> PATTERN_MODE
    
    CLIENT_DATA --> CALLSTACK_SYS
    CLIENT_DATA --> REPORT_SYS
    
    SHADOW_MEM -.-> REPORT_SYS
    LEAK_DETECT -.-> REPORT_SYS
    PATTERN_MODE -.-> REPORT_SYS
```

### Integration Points

**Shadow Memory Integration:** [drmemory/alloc_drmem.c:544-547]()
- `shadow_set_range()` called to mark allocated memory as defined or undefined
- Supports both full shadow memory and pattern modes

**Leak Detection Integration:** [drmemory/alloc_drmem.c:553-554]()  
- `leak_handle_alloc()` called to register new allocations
- Maintains reachability information for leak scanning

**Callstack Integration:** [drmemory/alloc_drmem.c:403-446]()
- Allocation callstacks stored as `packed_callstack_t` in client data
- Shared callstack table reduces memory overhead

Sources: [drmemory/alloc_drmem.c:518-555](), [drmemory/alloc_drmem.c:403-446]()

---

# Page: Shadow Memory System

# Shadow Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drmemory/fastpath.c](drmemory/fastpath.c)
- [drmemory/fastpath.h](drmemory/fastpath.h)
- [drmemory/shadow.c](drmemory/shadow.c)
- [drmemory/shadow.h](drmemory/shadow.h)
- [drmemory/stack.c](drmemory/stack.c)

</details>



The Shadow Memory System is Dr. Memory's core mechanism for tracking the addressability and definedness state of every byte in the target application's memory space. This system maintains metadata about application memory to detect uninitialized reads, use-after-free errors, buffer overflows, and other memory safety violations.

For information about memory allocation tracking, see [Memory Allocation Tracking](#3.1). For error detection and reporting mechanisms, see [Error Detection and Reporting](#3.3).

## Purpose and Architecture

The shadow memory system maintains 2 bits of metadata for each byte of application memory, encoding four possible states:
- `00` = addressable, defined
- `01` = unaddressable  
- `10` = addressable, definedness tracked at bit level
- `11` = addressable, undefined

The system is built on top of the umbra extension, which provides the underlying shadow memory mapping infrastructure with optimizations for performance and memory efficiency.

## Core Shadow Memory Mapping

### Shadow Memory States and Encoding

The shadow memory uses a 4-to-1 byte mapping when only checking addressability, or a 1-byte-to-2-bits mapping when tracking both addressability and definedness.

```mermaid
graph TD
    AppMem["Application Memory Byte"] --> ShadowBits["2 Shadow Bits"]
    
    ShadowBits --> State00["00: Defined"]
    ShadowBits --> State01["01: Unaddressable"] 
    ShadowBits --> State10["10: Bit-level Tracking"]
    ShadowBits --> State11["11: Undefined"]
    
    State00 --> Safe["Memory Access Safe"]
    State01 --> Error1["Unaddressable Error"]
    State10 --> BitLevel["Check Individual Bits"]
    State11 --> Error2["Uninitialized Read Error"]
```

**Sources:** [drmemory/shadow.h:44-56]()

### Umbra Integration

The shadow memory system integrates with the umbra extension to provide efficient shadow memory management:

```mermaid
graph TB
    subgraph "Application Memory Space"
        AppAddr["app_pc addr"]
    end
    
    subgraph "Umbra Shadow Memory Framework"
        UmbraMap["umbra_map_t *umbra_map"]
        ShadowInfo["umbra_shadow_memory_info_t"]
        
        UmbraMap --> ShadowBlock["Shadow Memory Block"]
        UmbraMap --> SpecialBlock["Special Shared Block"]
    end
    
    subgraph "Dr. Memory Shadow API"
        GetByte["shadow_get_byte()"]
        SetByte["shadow_set_byte()"]
        GetDword["shadow_get_dword()"]
        SetRange["shadow_set_range()"]
    end
    
    AppAddr --> UmbraMap
    UmbraMap --> ShadowInfo
    ShadowInfo --> GetByte
    ShadowInfo --> SetByte
    GetByte --> ShadowBlock
    SetByte --> ShadowBlock
```

**Sources:** [drmemory/shadow.c:160](), [drmemory/shadow.c:254-300](), [drmemory/shadow.h:163-196]()

## Fastpath Optimization System

### Fastpath vs. Slowpath Architecture

The system implements a two-tier approach for performance optimization:

```mermaid
flowchart TD
    Instruction["Memory Instruction"] --> Analysis["instr_ok_for_instrument_fastpath()"]
    
    Analysis --> FastpathOK{"Fastpath Suitable?"}
    
    FastpathOK -->|Yes| FastpathInstr["instrument_fastpath()"]
    FastpathOK -->|No| SlowpathInstr["instrument_slowpath()"]
    
    FastpathInstr --> FastCheck["Inline Shadow Checks"]
    FastCheck --> FastOK{"Check Passes?"}
    FastOK -->|Yes| Continue["Continue Execution"]
    FastOK -->|No| SlowpathFallback["Fall back to Slowpath"]
    
    SlowpathInstr --> SlowCheck["Detailed Shadow Analysis"]
    SlowpathFallback --> SlowCheck
    SlowCheck --> ErrorReport["Error Reporting"]
```

**Sources:** [drmemory/fastpath.h:244-245](), [drmemory/fastpath.c:23-24]()

### Shadow Translation Sharing

The system optimizes performance by sharing shadow address translations across multiple instructions:

```mermaid
graph TB
    subgraph "Basic Block Analysis"
        BBInfo["bb_info_t"]
        SharedMemop["shared_memop"]
        SharedDisp["shared_disp_reg1"]
    end
    
    subgraph "Translation Sharing"
        XL8Table["xl8_sharing_table"]
        XL8Count["xl8_sharing_cnt"]
        MaxSlow["share_xl8_max_slow"]
    end
    
    subgraph "Fault Handling"
        SlowPath["slow_path_xl8_sharing()"]
        Flush["dr_unlink_flush_region()"]
    end
    
    BBInfo --> SharedMemop
    SharedMemop --> XL8Table
    XL8Table --> XL8Count
    XL8Count --> MaxSlow
    MaxSlow --> SlowPath
    SlowPath --> Flush
```

**Sources:** [drmemory/fastpath.c:49-137](), [drmemory/fastpath.h:179-182]()

## Stack Memory Management

### ESP Adjustment Tracking

The system provides specialized handling for stack pointer modifications to maintain accurate shadow memory state:

```mermaid
flowchart TD
    EspInstr["ESP Modification Instruction"] --> EspType{"ESP Adjust Type"}
    
    EspType --> Relative["ESP_ADJUST_RELATIVE"]
    EspType --> Absolute["ESP_ADJUST_ABSOLUTE"] 
    EspType --> And["ESP_ADJUST_AND"]
    EspType --> RetImmed["ESP_ADJUST_RET_IMMED"]
    
    Absolute --> SwapCheck{"Stack Swap?"}
    SwapCheck -->|Yes| NoAction["No Shadow Update"]
    SwapCheck -->|No| ShadowUpdate["Update Shadow Memory"]
    
    Relative --> ShadowUpdate
    And --> SwapCheck
    RetImmed --> ShadowUpdate
    
    ShadowUpdate --> SPAction{"sp_adjust_action_t"}
    SPAction --> Shadow["SP_ADJUST_ACTION_SHADOW"]
    SPAction --> Defined["SP_ADJUST_ACTION_DEFINED"] 
    SPAction --> Zero["SP_ADJUST_ACTION_ZERO"]
```

**Sources:** [drmemory/stack.c:287-368](), [drmemory/fastpath.h:32-42]()

### Stack Swap Detection

The system detects when applications switch between different stacks and handles the transition appropriately:

```mermaid
graph TD
    subgraph "Stack Swap Detection"
        CurXSP["byte *cur_xsp"]
        NewXSP["byte *new_xsp"]
        Delta["ptr_int_t delta"]
    end
    
    subgraph "Threshold Check"
        SwapThresh["options.stack_swap_threshold"]
        CheckSwap["check_stack_swap()"]
    end
    
    subgraph "Stack Bounds Analysis"
        GetBounds["get_stack_region_bounds()"]
        StackStart["byte *stack_start"]
        StackSize["size_t stack_size"]
    end
    
    Delta --> SwapThresh
    SwapThresh --> CheckSwap
    CheckSwap --> GetBounds
    GetBounds --> StackStart
    StackStart --> StackSize
    
    NewXSP --> InBounds{"new_xsp in bounds?"}
    InBounds -->|Yes| FalseSwap["Increase Threshold"]
    InBounds -->|No| TrueSwap["Handle Stack Swap"]
```

**Sources:** [drmemory/stack.c:117-160](), [drmemory/stack.c:72-96]()

## Fault Handling and Special Blocks

### Special Shadow Block Management

The system uses special shared shadow blocks for memory regions with uniform shadow values to save memory:

```mermaid
graph TB
    subgraph "Special Block Types"
        SpecUnaddr["special_unaddressable"] 
        SpecUndef["special_undefined"]
        SpecDef["special_defined"]  
        SpecBit["special_bitlevel"]
    end
    
    subgraph "Fault Handling"
        WriteFault["Write Fault to Special Block"]
        FaultHandler["handle_special_shadow_fault()"]
        ComputeAddr["compute_app_address_on_shadow_fault()"]
        ReplaceSpecial["shadow_replace_special()"]
    end
    
    subgraph "Signal/Exception Handling"
        UnixSignal["event_signal_instrument() (Unix)"]
        WindowsException["event_exception_instrument() (Windows)"]
    end
    
    WriteFault --> FaultHandler
    FaultHandler --> ComputeAddr
    ComputeAddr --> ReplaceSpecial
    
    UnixSignal --> FaultHandler
    WindowsException --> FaultHandler
```

**Sources:** [drmemory/shadow.c:185-299](), [drmemory/fastpath.c:154-262](), [drmemory/fastpath.c:318-445]()

## Performance Optimization Tables

### Lookup Tables for Fast Operations

The system uses pre-computed lookup tables to accelerate common shadow memory operations:

| Table Name | Purpose | Size | Usage |
|------------|---------|------|-------|
| `shadow_dword_is_addressable` | Check if 4-byte region is addressable | 256 bytes | Fast addressability checks |
| `shadow_dword_is_addr_not_bit` | Check if addressable and not bit-level | 256 bytes | Avoid bit-level analysis |
| `shadow_2_to_dword` | Expand 2-bit pattern to dword | 256 bytes | Shadow value expansion |
| `shadow_4_to_dword` | Handle 4-bit patterns for movsx | 256 bytes | Sign extension handling |
| `shadow_byte_defined` | Check if byte is defined | 4×256 bytes | Per-byte definedness |

**Sources:** [drmemory/shadow.c:1028-1172]()

### Fastpath Instruction Analysis

```mermaid
graph TD
    subgraph "Instruction Analysis"
        InstrCheck["instr_ok_for_instrument_fastpath()"]
        FastpathInfo["fastpath_info_t *mi"]
        BBInfo["bb_info_t *bi"]
    end
    
    subgraph "Operand Classification"
        SrcOpnds["src[MAX_FASTPATH_SRCS]"]
        DstOpnds["dst[MAX_FASTPATH_DSTS]"] 
        MemOp["memop"]
        ShadowIndir["shadow_indir"]
    end
    
    subgraph "Register Management"
        ScratchRegs["scratch_reg_info_t"]
        EAXReg["eax"]
        Reg1["reg1"]
        Reg2["reg2"] 
        Reg3["reg3"]
    end
    
    InstrCheck --> FastpathInfo
    FastpathInfo --> SrcOpnds
    FastpathInfo --> DstOpnds
    FastpathInfo --> ScratchRegs
    
    ScratchRegs --> EAXReg
    ScratchRegs --> Reg1
    ScratchRegs --> Reg2
    ScratchRegs --> Reg3
```

**Sources:** [drmemory/fastpath.h:74-137](), [drmemory/fastpath.h:164-217]()

## API Functions and Integration Points

### Core Shadow Memory API

The system provides several key API functions for shadow memory manipulation:

```mermaid
graph LR
    subgraph "Read Operations"
        GetByte["shadow_get_byte()"]
        GetDword["shadow_get_dword()"] 
        GetQword["shadow_get_qword()"]
        GetPtrSz["shadow_get_ptrsz()"]
    end
    
    subgraph "Write Operations"  
        SetByte["shadow_set_byte()"]
        SetRange["shadow_set_range()"]
        CopyRange["shadow_copy_range()"]
    end
    
    subgraph "Analysis Operations"
        CheckRange["shadow_check_range()"]
        NextDword["shadow_next_dword()"]
        PrevDword["shadow_prev_dword()"]
    end
    
    subgraph "Utility Operations"
        SaveRegion["shadow_save_region()"]
        RestoreRegion["shadow_restore_region()"]
        FreeBuffer["shadow_free_buffer()"]
    end
```

**Sources:** [drmemory/shadow.h:175-276](), [drmemory/shadow.c:358-957]()

The Shadow Memory System serves as the foundation for Dr. Memory's memory error detection capabilities, providing efficient tracking of memory state while maintaining high performance through careful optimization of common operations and intelligent use of shared shadow blocks.

---

# Page: Error Detection and Reporting

# Error Detection and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/callstack.c](common/callstack.c)
- [common/callstack.h](common/callstack.h)
- [drmemory/options.c](drmemory/options.c)
- [drmemory/options.h](drmemory/options.h)
- [drmemory/optionsx.h](drmemory/optionsx.h)
- [drmemory/report.c](drmemory/report.c)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)

</details>



This document covers Dr. Memory's error detection and reporting system, which identifies memory errors, categorizes them, captures diagnostic information, and presents reports to users. The system handles error deduplication, callstack symbolization, suppression filtering, and multiple output formats.

For information about memory allocation tracking, see [Memory Allocation Tracking](#3.1). For details about shadow memory used in error detection, see [Shadow Memory System](#3.2). For callstack recording details, see the callstack documentation in the Dr. Memory Framework.

## Error Types and Detection

Dr. Memory detects and categorizes several types of memory errors, each with specific detection logic and reporting requirements.

```mermaid
graph TD
    subgraph "Error Type Definitions"
        ErrorTypes["error_name[] array<br/>suppress_name[] array"]
        ErrorEnums["ERROR_UNADDRESSABLE<br/>ERROR_UNDEFINED<br/>ERROR_INVALID_HEAP_ARG<br/>ERROR_GDI_USAGE<br/>ERROR_HANDLE_LEAK<br/>ERROR_WARNING<br/>ERROR_LEAK<br/>ERROR_POSSIBLE_LEAK<br/>ERROR_REACHABLE_LEAK"]
    end
    
    subgraph "Error Detection Entry Points"
        ReportError["report_error()"]
        ReportLeak["report_leak()"]
        ReportWarning["report_warning()"]
    end
    
    subgraph "Error Storage"
        StoredError["stored_error_t"]
        ErrorTable["error_table hashtable"]
        ErrorStats["num_unique[][]/num_total[][]"]
    end
    
    ErrorEnums --> ReportError
    ErrorEnums --> ReportLeak  
    ErrorEnums --> ReportWarning
    ReportError --> StoredError
    ReportLeak --> StoredError
    ReportWarning --> StoredError
    StoredError --> ErrorTable
    StoredError --> ErrorStats
```

The system defines error types in enumeration constants and uses parallel arrays for user-facing names. Each error type has specific detection criteria and reporting behavior defined in [drmemory/report.c:84-156]().

**Sources: drmemory/report.c:84-156, drmemory/report.c:115-127, drmemory/report.c:129-141**

## Error Storage and Deduplication

Dr. Memory implements sophisticated error deduplication to avoid overwhelming users with duplicate reports while maintaining accurate error counts.

```mermaid
graph TD
    subgraph "Error Creation"
        NewError["new error detected"]
        CreateStored["stored_error_create()"]
        SetCallstack["err->pcs = callstack"]
        SetType["err->errtype = type"]
    end
    
    subgraph "Deduplication Logic"
        HashKey["stored_error_hash()<br/>combines pcs + errtype"]
        TableLookup["hashtable_lookup()<br/>on error_table"]
        Compare["stored_error_cmp()<br/>callstack + type match"]
    end
    
    subgraph "Storage Decision"
        Exists{"duplicate?"}
        IncrementCount["increment err->count"]
        AddNew["hashtable_add()<br/>new unique error"]
        UpdateStats["update num_unique/num_total"]
    end
    
    NewError --> CreateStored
    CreateStored --> SetCallstack
    SetCallstack --> SetType
    SetType --> HashKey
    HashKey --> TableLookup
    TableLookup --> Compare
    Compare --> Exists
    Exists -->|yes| IncrementCount
    Exists -->|no| AddNew
    IncrementCount --> UpdateStats
    AddNew --> UpdateStats
```

The deduplication uses both the callstack and error type as the key, implemented in `stored_error_hash()` and `stored_error_cmp()` functions at [drmemory/report.c:298-317]().

**Sources: drmemory/report.c:276-317, drmemory/report.c:260-273**

## Error Report Structure

Each error report contains comprehensive diagnostic information organized in the `error_toprint_t` structure.

| Field Category | Key Fields | Purpose |
|---|---|---|
| **Location Info** | `errtype`, `loc`, `addr`, `sz` | Basic error identification |
| **Access Details** | `access_type`, `report_instruction` | Memory access specifics |
| **Heap Context** | `on_heap`, `use_after_free`, `free_pcs` | Heap allocation context |
| **Stack Context** | `on_stack`, `stack_base`, `stack_size` | Stack boundary information |
| **Auxiliary Info** | `aux_msg`, `aux_pcs`, `fuzzer_msg` | Additional diagnostic context |
| **Leak Details** | `indirect_size`, `label` | Memory leak specifics |

```mermaid
graph LR
    subgraph "Error Report Data Flow"
        ErrorDetected["error detected"]
        GatherInfo["gather_heap_info()<br/>gather_stack_info()"]
        CreateReport["error_toprint_t populated"]
        FormatReport["print_error_to_buffer()"]
        OutputReport["final error report"]
    end
    
    ErrorDetected --> GatherInfo
    GatherInfo --> CreateReport
    CreateReport --> FormatReport
    FormatReport --> OutputReport
    
    subgraph "Report Enhancement"
        Callstack["callstack_record()"]
        Symbolize["symbolized_callstack"]
        HeapNeighbors["find heap neighbors"]
        StackBounds["check stack bounds"]
    end
    
    GatherInfo --> Callstack
    GatherInfo --> HeapNeighbors
    GatherInfo --> StackBounds
    Callstack --> Symbolize
```

**Sources: drmemory/report.c:181-229, drmemory/report.c:342-344**

## Callstack Integration

Error reports heavily rely on callstack information for both error identification and user diagnostics.

```mermaid
graph TD
    subgraph "Callstack Capture"
        ErrorOccurs["memory error occurs"]
        GetContext["dr_get_mcontext()"]
        RecordStack["packed_callstack_record()"]
        StoreFrames["store app_pc frames"]
    end
    
    subgraph "Callstack Processing"
        PackedStack["packed_callstack_t"]
        Symbolize["packed_callstack_to_symbolized()"]
        SymStack["symbolized_callstack_t"]
        FormatFrames["symbolized_callstack_print()"]
    end
    
    subgraph "Error Report Integration"
        ErrorStruct["stored_error_t->pcs"]
        ErrorHash["use in deduplication hash"]
        ErrorPrint["include in error output"]
    end
    
    ErrorOccurs --> GetContext
    GetContext --> RecordStack
    RecordStack --> StoreFrames
    StoreFrames --> PackedStack
    PackedStack --> Symbolize
    Symbolize --> SymStack
    SymStack --> FormatFrames
    PackedStack --> ErrorStruct
    ErrorStruct --> ErrorHash
    ErrorStruct --> ErrorPrint
```

The callstack integration uses the common callstack infrastructure documented in [common/callstack.c:306-354]() and [common/callstack.h:301-327]().

**Sources: common/callstack.c:306-354, common/callstack.h:301-327, drmemory/report.c:246-250**

## Suppression System

Dr. Memory includes a comprehensive suppression system to filter out known false positives and reduce noise in error reports.

```mermaid
graph TD
    subgraph "Suppression File Processing"
        SuppFile["suppression file"]
        ReadFile["read_suppression_file()"]
        ParseSpec["suppress_spec_create()"]
        ParseFrames["suppress_spec_add_frame()"]
        StoreSpec["suppress_spec_finish()"]
    end
    
    subgraph "Suppression Matching"
        ErrorReport["new error report"]
        GetCallstack["get error callstack"]
        CheckMatch["check_suppressions()"]
        FrameMatch["match frames vs patterns"]
        TypeMatch["match error type"]
    end
    
    subgraph "Suppression Decision"
        Matched{"suppression matched?"}
        MarkSuppressed["err->suppressed = true"]
        CountMatch["spec->count_used++"]
        NormalReport["normal error report"]
    end
    
    SuppFile --> ReadFile
    ReadFile --> ParseSpec
    ParseSpec --> ParseFrames
    ParseFrames --> StoreSpec
    
    ErrorReport --> GetCallstack
    GetCallstack --> CheckMatch
    CheckMatch --> FrameMatch
    FrameMatch --> TypeMatch
    TypeMatch --> Matched
    Matched -->|yes| MarkSuppressed
    MarkSuppressed --> CountMatch
    Matched -->|no| NormalReport
```

Suppression specifications support wildcards, module patterns, and function patterns as defined in [drmemory/report.c:444-583]().

**Sources: drmemory/report.c:444-583, drmemory/report.c:799-843, drmemory/report.c:354-386**

## Error Output and Formatting

The system provides flexible error output formatting controlled by various options and flags.

| Output Control | Option/Flag | Purpose |
|---|---|---|
| **Verbosity** | `options.verbose` | Control diagnostic detail level |
| **Format Style** | `options.callstack_style` | Callstack formatting flags |
| **Output Target** | `options.results_to_stderr` | Direct error output to stderr |
| **Batch Mode** | `options.batch` | Suppress interactive elements |
| **Brief Mode** | `options.brief` | Simplified error reports |

```mermaid
graph LR
    subgraph "Output Formatting Pipeline"
        ErrorData["error_toprint_t"]
        BufferPrint["print_error_to_buffer()"]
        FormatCallstack["format callstack frames"]
        FormatHeader["format error header"]
        FormatDetails["format heap/stack info"]
    end
    
    subgraph "Output Destinations"
        LogFile["results.txt logfile"]
        StderrOut["stderr output"]
        SuppressedLog["suppressed errors log"]
    end
    
    subgraph "Format Options"
        StyleFlags["callstack_style flags"]
        PrefixStyle["prefix_style setting"]
        HideOptions["modname_hide/srcfile_hide"]
    end
    
    ErrorData --> BufferPrint
    BufferPrint --> FormatCallstack
    BufferPrint --> FormatHeader
    BufferPrint --> FormatDetails
    StyleFlags --> FormatCallstack
    PrefixStyle --> FormatHeader
    HideOptions --> FormatCallstack
    
    BufferPrint --> LogFile
    BufferPrint --> StderrOut
    BufferPrint --> SuppressedLog
```

**Sources: drmemory/optionsx.h:131-164, drmemory/optionsx.h:226-245, drmemory/report.c:342-344**

## Testing Integration

The error detection and reporting system is extensively tested through the Dr. Memory test suite.

```mermaid
graph TD
    subgraph "Test Infrastructure"
        CMakeTests["tests/CMakeLists.txt"]
        TestFunction["newtest() macro"]
        TestExecution["runtest.cmake"]
        TestValidation["compare .out/.res files"]
    end
    
    subgraph "Error Detection Tests"
        MemoryTests["malloc.c, free.c, leak_indirect.c"]
        UninitTests["registers.c, patterns.c"]
        HeapTests["cs2bug.cpp, operators.cpp"]
        SuppressionTests["suppress.c with .suppress files"]
    end
    
    subgraph "Test Categories"
        BasicErrors["basic error detection"]
        OptionsTests["option flag testing"]
        SuppressTests["suppression testing"]
        FormatTests["output format testing"]
    end
    
    CMakeTests --> TestFunction
    TestFunction --> TestExecution
    TestExecution --> TestValidation
    
    MemoryTests --> BasicErrors
    UninitTests --> BasicErrors
    HeapTests --> BasicErrors
    SuppressionTests --> SuppressTests
    
    BasicErrors --> TestValidation
    OptionsTests --> TestValidation
    SuppressTests --> TestValidation
    FormatTests --> TestValidation
```

The test system validates error detection accuracy, suppression effectiveness, and output formatting through comprehensive test cases defined in [tests/CMakeLists.txt:458-894]().

**Sources: tests/CMakeLists.txt:458-894, tests/CMakeLists.txt:296-397, tests/CMakeLists.txt:739-785**

---

# Page: System Call Monitoring

# System Call Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/windefs.h](common/windefs.h)
- [drmemory/syscall.c](drmemory/syscall.c)
- [drmemory/syscall.h](drmemory/syscall.h)
- [drmemory/syscall_linux.c](drmemory/syscall_linux.c)
- [drmemory/syscall_os.h](drmemory/syscall_os.h)
- [drmemory/syscall_windows.c](drmemory/syscall_windows.c)
- [drmemory/syscall_wingdi.c](drmemory/syscall_wingdi.c)

</details>



System call monitoring in Dr. Memory provides comprehensive interception and analysis of system calls to detect memory errors, handle leaks, and track memory state changes. This component serves as a critical bridge between the target application's kernel interactions and Dr. Memory's memory debugging capabilities.

For information about memory allocation tracking through heap APIs, see [Memory Allocation Tracking](#3.1). For general error detection and reporting mechanisms, see [Error Detection and Reporting](#3.3).

## Architecture Overview

The system call monitoring infrastructure is built on top of the DynamoRIO `drsyscall` framework and provides both cross-platform and platform-specific functionality. The system intercepts all system calls, analyzes their memory parameters, and integrates with Dr. Memory's shadow memory system.

**System Call Monitor Architecture**
```mermaid
graph TD
    APP["Target Application"] --> FILTER["event_filter_syscall"]
    FILTER --> PRE["event_pre_syscall"]
    PRE --> DRSYS["drsyscall Framework"]
    
    PRE --> SHARED["os_shared_pre_syscall"]
    PRE --> SHADOW["Shadow Memory Checks"]
    PRE --> AUXLIB["Auxiliary Library Checks"]
    
    SHARED --> WIN_SHARED["Windows Specific"]
    SHARED --> LINUX_SHARED["Linux Specific"]
    
    SHADOW --> ARG_ITER["drsys_iter_arg_cb"]
    SHADOW --> MEM_ITER["drsys_iter_memarg_cb"]
    
    ARG_ITER --> CHECK_SYSMEM["check_sysmem"]
    MEM_ITER --> CHECK_SYSMEM
    
    CHECK_SYSMEM --> SHADOW_MEM["Shadow Memory System"]
    
    APP --> POST["event_post_syscall"]
    POST --> SHARED_POST["os_shared_post_syscall"]
    POST --> SHADOW_POST["Shadow Memory Updates"]
    POST --> AUXLIB_POST["Auxiliary Library Post"]
    
    WIN_SHARED --> HANDLE_CHECK["Handle Leak Detection"]
    WIN_SHARED --> GDI_CHECK["GDI Resource Tracking"]
```

Sources: [drmemory/syscall.c:424-489](), [drmemory/syscall.c:491-536](), [drmemory/syscall_os.h:55-65]()

## Core Components

### Event Handlers

The system call monitoring is implemented through DynamoRIO's syscall event system with three main entry points:

| Function | Purpose | Location |
|----------|---------|----------|
| `event_filter_syscall` | Determines which syscalls to intercept | [drmemory/syscall.c:538-542]() |
| `event_pre_syscall` | Pre-syscall processing and memory checking | [drmemory/syscall.c:424-489]() |
| `event_post_syscall` | Post-syscall cleanup and result processing | [drmemory/syscall.c:491-536]() |

### Per-Thread Context

Each thread maintains syscall state through the `cls_syscall_t` structure:

```c
typedef struct _cls_syscall_t {
    void *sysaux_params;      // Auxiliary library parameters
    HDC paintDC;              // Windows GDI painting context
    void *handle_info;        // Handle leak detection info
} cls_syscall_t;
```

**Context Management Flow**
```mermaid
graph LR
    THREAD_INIT["syscall_context_init"] --> CLS_ALLOC["Allocate cls_syscall_t"]
    CLS_ALLOC --> RESET["syscall_reset_per_thread"]
    
    SYSCALL_EVENT["Syscall Event"] --> GET_CLS["drmgr_get_cls_field"]
    GET_CLS --> USE_CONTEXT["Use Context Data"]
    
    THREAD_EXIT["syscall_context_exit"] --> CLEANUP["syscall_reset_per_thread"]
    CLEANUP --> FREE_CLS["Free cls_syscall_t"]
```

Sources: [drmemory/syscall_os.h:28-38](), [drmemory/syscall.c:551-574]()

### Memory Parameter Analysis

System call memory parameters are analyzed through iterator callbacks that check both register and memory arguments:

**Memory Parameter Checking**
```mermaid
graph TD
    SYSCALL["System Call"] --> ITER_ARGS["drsys_iterate_args"]
    SYSCALL --> ITER_MEM["drsys_iterate_memargs"]
    
    ITER_ARGS --> ARG_CB["drsys_iter_arg_cb"]
    ITER_MEM --> MEM_CB["drsys_iter_memarg_cb"]
    
    ARG_CB --> REG_CHECK["Register Definedness Check"]
    ARG_CB --> MEM_PARAM["Memory Parameter Check"]
    
    MEM_CB --> PRE_CHECK["Pre-syscall Memory Check"]
    MEM_CB --> POST_WRITE["Post-syscall Write Marking"]
    
    REG_CHECK --> CHECK_SYSMEM["check_sysmem"]
    MEM_PARAM --> CHECK_SYSMEM
    PRE_CHECK --> CHECK_SYSMEM
    POST_WRITE --> CHECK_SYSMEM
```

Sources: [drmemory/syscall.c:349-390](), [drmemory/syscall.c:392-421](), [drmemory/syscall.c:318-347]()

## Platform-Specific Handling

### Windows Implementation

The Windows implementation handles NT system calls, handle leak detection, and GDI resource tracking:

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| Handle Leak Detection | Tracks handle creation/deletion across syscalls | `handlecheck_create_handle`, `handlecheck_delete_handle` |
| GDI Resource Tracking | Monitors graphics device contexts and objects | `gdicheck_dc_alloc`, `gdicheck_dc_free` |
| Thread Creation | Handles TEB shadow memory initialization | `handle_post_CreateThread` |

**Windows Syscall Flow**
```mermaid
graph TD
    WIN_PRE["os_shared_pre_syscall (Windows)"] --> HANDLE_PRE["Handle Deletion Pre-check"]
    WIN_PRE --> GDI_PRE["GDI Resource Pre-check"]
    
    HANDLE_PRE --> DELETE_HANDLE["handlecheck_delete_handle"]
    GDI_PRE --> GDI_WINGDI["wingdi_shared_process_syscall"]
    
    WIN_POST["os_shared_post_syscall (Windows)"] --> HANDLE_POST["Handle Creation Post-check"]
    WIN_POST --> THREAD_CHECK["Thread Creation Handling"]
    
    HANDLE_POST --> CREATE_HANDLE["handlecheck_create_handle"]
    HANDLE_POST --> ITER_ARGS["post_syscall_iter_arg_cb"]
    
    THREAD_CHECK --> TEB_SHADOW["set_teb_initial_shadow"]
```

Sources: [drmemory/syscall_windows.c:499-522](), [drmemory/syscall_windows.c:524-588](), [drmemory/syscall_wingdi.c:182-240]()

### Linux Implementation

The Linux implementation focuses on process/thread management and memory region tracking:

| System Call | Handler | Purpose |
|-------------|---------|---------|
| `SYS_clone` | `handle_clone` | Stack memory management for new threads |
| `SYS_prctl` | `handle_pre_prctl` | Process name allowlisting for instrumentation |
| `SYS_execve` | `handle_pre_execve` | Process replacement handling |

Sources: [drmemory/syscall_linux.c:78-172](), [drmemory/syscall_linux.c:228-244](), [drmemory/syscall_linux.c:253-295]()

## Memory Checking Integration

System call memory checking integrates tightly with Dr. Memory's shadow memory system through the `check_sysmem` function:

**Memory Check Types**
```mermaid
graph LR
    MEMREF_CHECK_ADDRESSABLE["MEMREF_CHECK_ADDRESSABLE"] --> ADDR_CHECK["Addressability Check"]
    MEMREF_CHECK_DEFINEDNESS["MEMREF_CHECK_DEFINEDNESS"] --> DEF_CHECK["Definedness Check"] 
    MEMREF_WRITE["MEMREF_WRITE"] --> WRITE_MARK["Mark as Written"]
    
    ADDR_CHECK --> HANDLE_MEM_REF["handle_mem_ref"]
    DEF_CHECK --> HANDLE_MEM_REF
    WRITE_MARK --> HANDLE_MEM_REF
    
    HANDLE_MEM_REF --> SHADOW_SYSTEM["Shadow Memory System"]
```

The checking process validates:
- **Input Parameters**: Memory buffers read by system calls must be addressable and defined
- **Output Parameters**: Memory buffers written by system calls must be addressable
- **Return Values**: Successful system calls mark output buffers as defined

Sources: [drmemory/syscall.c:318-347](), [drmemory/syscall.c:524-535]()

## Handle Leak Detection

On Windows, the system call monitor implements comprehensive handle leak detection by tracking handle lifecycle across system calls:

**Handle Lifecycle Tracking**
```mermaid
graph TD
    SYSCALL_PRE["Pre-syscall"] --> DELETE_CHECK["syscall_deletes_handle"]
    DELETE_CHECK --> REMOVE_HANDLE["handlecheck_delete_handle"]
    
    SYSCALL_POST["Post-syscall Success"] --> CREATE_CHECK["syscall_creates_handle"]
    CREATE_CHECK --> ADD_HANDLE["handlecheck_create_handle"]
    
    SYSCALL_POST --> ITER_HANDLE["post_syscall_iter_arg_cb"]
    ITER_HANDLE --> HANDLE_ARG["DRSYS_TYPE_HANDLE argument"]
    HANDLE_ARG --> ADD_HANDLE
    
    DELETE_CHECK --> HANDLE_TYPES["Handle Type Classification"]
    CREATE_CHECK --> HANDLE_TYPES
    
    HANDLE_TYPES --> KERNEL_HANDLE["HANDLE_TYPE_KERNEL"]
    HANDLE_TYPES --> USER_HANDLE["HANDLE_TYPE_USER"] 
    HANDLE_TYPES --> GDI_HANDLE["HANDLE_TYPE_GDI"]
```

The system tracks handles across multiple system call families:
- **Kernel Objects**: File handles, process handles, thread handles
- **User Objects**: Window handles, menu handles, cursor handles
- **GDI Objects**: Device contexts, brushes, pens, bitmaps

Sources: [drmemory/syscall_windows.c:361-409](), [drmemory/syscall_windows.c:439-493](), [drmemory/syscall_windows.c:600-627]()

## Auxiliary Library Support

The system call monitor supports extensibility through auxiliary libraries that can provide additional system call knowledge:

**Auxiliary Library Integration**
```mermaid
graph TD
    AUXLIB_LOAD["syscall_load_auxlib"] --> VERSION_CHECK["Version Compatibility Check"]
    VERSION_CHECK --> BIND_FUNCS["Function Binding"]
    
    BIND_FUNCS --> AUXLIB_INIT["sysauxlib_init"]
    
    PRE_SYSCALL["Pre-syscall"] -.-> AUXLIB_KNOWN["auxlib_known_syscall"]
    AUXLIB_KNOWN --> AUXLIB_PRE["auxlib_shadow_pre_syscall"]
    
    AUXLIB_PRE --> SAVE_PARAMS["sysauxlib_save_params"]
    AUXLIB_PRE --> CHECK_REG["Register Parameter Checks"]
    AUXLIB_PRE --> CHECK_MEM["Memory Parameter Checks"]
    
    POST_SYSCALL["Post-syscall"] --> AUXLIB_POST["auxlib_shadow_post_syscall"]
    AUXLIB_POST --> FREE_PARAMS["sysauxlib_free_params"]
```

The auxiliary library interface provides:
- **System Call Recognition**: `sysauxlib_syscall_name`
- **Parameter Analysis**: `sysauxlib_reg_param_info`, `sysauxlib_mem_param_info`
- **Success Detection**: `sysauxlib_syscall_successful`

Sources: [drmemory/syscall.c:66-138](), [drmemory/syscall.c:187-284](), [drmemory/syscall.c:710-712]()

---

# Page: Library Function Replacement

# Library Function Replacement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drmemory/replace.c](drmemory/replace.c)
- [tests/app_suite/app_suite_utils.h](tests/app_suite/app_suite_utils.h)
- [tests/app_suite/malloc_tests.cpp](tests/app_suite/malloc_tests.cpp)
- [tests/app_suite/os_version_win.cpp](tests/app_suite/os_version_win.cpp)
- [tests/app_suite/os_version_win.h](tests/app_suite/os_version_win.h)
- [tests/app_suite/shell32_tests_win.cpp](tests/app_suite/shell32_tests_win.cpp)
- [tests/app_suite/strmem_tests.cpp](tests/app_suite/strmem_tests.cpp)

</details>



This document describes Dr. Memory's library function replacement system, which provides custom implementations of standard C library functions to avoid false positives during memory debugging. The system replaces optimized libc routines with instrumentation-friendly versions that work correctly with Dr. Memory's shadow memory tracking.

For information about system call interception, see [System Call Monitoring](#3.4). For details about memory allocation tracking, see [Memory Allocation Tracking](#3.1).

## Purpose and Scope

The library function replacement system addresses a fundamental challenge in dynamic memory debugging: standard C library functions like `memset`, `memcpy`, `strlen`, and others contain aggressive optimizations that can confuse memory error detection tools. These optimizations may read uninitialized memory that appears undefined to the tool but is actually safe, leading to false positive reports.

Rather than using fragile pattern matching to detect these safe optimizations, Dr. Memory replaces entire library functions with custom implementations that are designed to work correctly with memory instrumentation. While these replacements may be slower than highly optimized library versions, the performance impact is minimal compared to Dr. Memory's overall instrumentation overhead.

Sources: [drmemory/replace.c:23-31]()

## Architecture Overview

The replacement system operates as a function interception layer that sits between the target application and the system's C library. It uses DynamoRIO's `drwrap` extension to redirect function calls from library implementations to Dr. Memory's custom versions.

### System Components

```mermaid
graph TD
    APP["Target Application"] --> CALL_SITE["Function Call Site<br/>(malloc, strcpy, etc.)"]
    CALL_SITE --> INTERCEPT["drwrap Interception Layer"]
    INTERCEPT --> DETECT["Symbol Detection<br/>(replace_module_load)"]
    DETECT --> REPLACE_TABLE["Function Replacement Table<br/>(replace_routine_addr)"]
    REPLACE_TABLE --> CUSTOM_IMPL["Custom Implementation<br/>(replace_memset, replace_strcpy)"]
    CUSTOM_IMPL --> SHADOW_MEM["Shadow Memory System"]
    
    SYMBOL_ENUM["Symbol Enumeration<br/>(enumerate_syms_cb)"] --> REPLACE_TABLE
    LIBC_ADDRS["Static Address Options<br/>(-libc_addrs)"] --> REPLACE_TABLE
    
    REPLACE_SECTION[".replace Code Section<br/>(IN_REPLACE_SECTION)"] --> CUSTOM_IMPL
```

The system maintains a comprehensive mapping between library function names and their replacement implementations, automatically detecting and replacing functions as modules are loaded.

Sources: [drmemory/replace.c:879-942](), [drmemory/replace.c:854-858]()

## Function Replacement Process

### Detection and Registration

```mermaid
flowchart TD
    MODULE_LOAD["Module Load Event"] --> SYM_SEARCH["Symbol Search<br/>(find_syms_regex)"]
    SYM_SEARCH --> SYM_ENUM["Symbol Enumeration<br/>(enumerate_syms_cb)"]
    SYM_ENUM --> NAME_MATCH["Name Matching<br/>(replace_name_table)"]
    NAME_MATCH --> ADDR_VALID["Address Validation<br/>(dr_module_contains_addr)"]
    ADDR_VALID --> DRWRAP_REPLACE["Function Replacement<br/>(drwrap_replace)"]
    DRWRAP_REPLACE --> ACTIVE["Active Replacement"]
    
    STATIC_ADDRS["Static Addresses<br/>(-libc_addrs option)"] --> DRWRAP_REPLACE
    INDIRECT_DETECT["Indirect Function Detection<br/>(replace_all_indirect)"] --> DRWRAP_REPLACE
```

The replacement process begins when a new module is loaded. Dr. Memory searches for target function symbols, validates their addresses, and uses DynamoRIO's wrapping mechanism to redirect calls to custom implementations.

Sources: [drmemory/replace.c:1131-1186](), [drmemory/replace.c:944-993]()

### Supported Function Categories

The system replaces functions across several categories:

| Category | Functions | Purpose |
|----------|-----------|---------|
| **Memory Operations** | `memset`, `memcpy`, `memmove`, `memcmp`, `memchr` | Byte-level memory manipulation |
| **String Operations** | `strlen`, `strcpy`, `strcmp`, `strcat`, `strchr` | C string handling |
| **Wide Character** | `wmemset`, `wcscpy`, `wcslen`, `wcschr` | Unicode string operations |
| **String Search** | `strstr`, `strspn`, `strcspn`, `strchrnul` | Pattern matching and searching |
| **Case Comparison** | `strcasecmp`, `strncasecmp` | Locale-aware string comparison |
| **Platform Specific** | `bzero` (Unix), `_platform_*` (macOS) | OS-specific implementations |

Sources: [drmemory/replace.c:62-109](), [drmemory/replace.c:115-120]()

## Implementation Details

### Custom Function Implementations

Dr. Memory's replacement functions are implemented in a dedicated code section to facilitate debugging and memory management:

```mermaid
graph LR
    CODE_SECTION[".replace Code Section"] --> MEMSET["replace_memset<br/>(184-204)"]
    CODE_SECTION --> MEMCPY["replace_memcpy<br/>(225-254)"]
    CODE_SECTION --> STRLEN["replace_strlen<br/>(403-409)"]
    CODE_SECTION --> STRCMP["replace_strcmp<br/>(483-503)"]
    
    MEMSET --> FASTPATH["Fastpath Optimization<br/>(4-byte aligned)"]
    MEMCPY --> OVERLAP_CHECK["Overlap Detection"]
    STRLEN --> NULL_TERM["Null Terminator Search"]
    STRCMP --> BYTE_COMPARE["Byte-by-byte Comparison"]
```

Each replacement function is designed to:
- Maintain identical semantics to the original library function
- Work correctly with Dr. Memory's shadow memory system
- Provide reasonable performance through simple optimizations
- Handle edge cases that might confuse instrumentation

Sources: [drmemory/replace.c:184-837](), [drmemory/replace.c:167-178]()

### Indirect Function Resolution

Modern C libraries often use indirect function calls to select optimized implementations at runtime. Dr. Memory includes special logic to detect and replace all variants of these functions:

```mermaid
graph TD
    RESOLVER["Function Resolver<br/>(strlen, strcmp)"] --> DECODE["Instruction Decoding<br/>(replace_all_indirect)"]
    DECODE --> LEA_DETECT["LEA Instruction Detection"]
    LEA_DETECT --> VARIANT_ADDR["Variant Address Extraction"]
    VARIANT_ADDR --> REPLACE_ALL["Replace All Variants"]
    
    LEA_DETECT --> GOT_CALC["GOT Calculation<br/>(32-bit)"]
    LEA_DETECT --> RIP_REL["RIP-relative<br/>(64-bit)"]
```

This handles cases where glibc uses ELF indirect code objects to dynamically resolve to architecture-specific optimized versions, ensuring all possible code paths are instrumented correctly.

Sources: [drmemory/replace.c:995-1129](), [drmemory/replace.c:1037-1128]()

### Memory Layout and Organization

```mermaid
graph TB
    subgraph "Process Memory Space"
        APP_CODE["Application Code"] --> LIBC["System C Library<br/>(original functions)"]
        APP_CODE --> REPLACE_SEC[".replace Section<br/>(custom implementations)"]
        
        DRWRAP["drwrap Redirection"] --> REPLACE_SEC
        LIBC -.-> DRWRAP
        
        REPLACE_SEC --> SHADOW_SYS["Shadow Memory System"]
        REPLACE_SEC --> HEAP_MGR["Heap Management"]
    end
    
    subgraph "Replacement Data Structures"
        NAME_TABLE["replace_name_table<br/>(hashtable)"]
        ADDR_ARRAY["replace_routine_addr[]<br/>(function pointers)"]
        NAME_ARRAY["replace_routine_name[]<br/>(string names)"]
    end
```

The replacement functions are placed in a separate, page-aligned code section to facilitate debugging and ensure they can be easily identified in crash dumps or profiling tools.

Sources: [drmemory/replace.c:167-178](), [drmemory/replace.c:923-933]()

## Platform-Specific Considerations

### Windows-Specific Handling

Windows platforms require special handling for wide character functions and platform-specific calling conventions:

- Visual Studio 64-bit labels `memmove` as `memcpy`, requiring overlap handling in the `memcpy` replacement
- Support for both narrow and wide character versions of string functions
- Integration with Windows symbol resolution and module loading

### Unix-Specific Features

Unix platforms include additional functions and behaviors:
- `bzero` function replacement
- `rawmemchr` and `strchrnul` GNU extensions  
- Platform-specific function prefixes on macOS (`_platform_*`)
- Locale-aware `strcasecmp` functions with `tolower()` integration

Sources: [drmemory/replace.c:962-969](), [drmemory/replace.c:100-109](), [drmemory/replace.c:505-562]()

## Configuration and Control

### Command Line Options

The replacement system supports several configuration options:

- `-replace_libc`: Enable/disable library function replacement
- `-libc_addrs`: Specify static addresses for replacement when symbols are unavailable
- `-use_symcache`: Enable symbol caching for performance

### Symbol Detection

The system uses multiple strategies to locate functions for replacement:

1. **Symbol enumeration** during module load
2. **Static address specification** via command line options  
3. **Indirect function detection** for optimized library variants
4. **Pattern matching** for platform-specific naming conventions

Sources: [drmemory/replace.c:906-922](), [drmemory/replace.c:970-971]()

## Testing and Validation

The replacement system includes comprehensive testing to ensure functional correctness:

### Test Coverage

```mermaid
graph LR
    TEST_SUITE["String/Memory Tests<br/>(strmem_tests.cpp)"] --> MEMMOVE_TEST["Memmove Overlap Tests"]
    TEST_SUITE --> WCSCHR_TEST["Wide Character Tests"]  
    TEST_SUITE --> STRSTR_TEST["String Search Tests"]
    TEST_SUITE --> LOCALE_TEST["Locale-specific Tests"]
    
    MEMMOVE_TEST --> ALIGN_TEST["Alignment Scenarios"]
    MEMMOVE_TEST --> OVERLAP_TEST["Forward/Backward Overlap"]
    WCSCHR_TEST --> MALLOC_CHUNK["Sub-malloc Chunk Allocation"]
    STRSTR_TEST --> PATTERN_MATCH["Pattern Matching Edge Cases"]
```

The test suite validates that replacement functions maintain identical behavior to their library counterparts while working correctly with Dr. Memory's instrumentation.

Sources: [tests/app_suite/strmem_tests.cpp:26-237]()

---

# Page: Extensions and Framework

# Extensions and Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CMakeLists.txt](docs/CMakeLists.txt)
- [docs/CMake_doxyfile.cmake](docs/CMake_doxyfile.cmake)
- [docs/Doxyfile.in](docs/Doxyfile.in)
- [drsymcache/CMakeLists.txt](drsymcache/CMakeLists.txt)
- [drsyscall/CMakeLists.txt](drsyscall/CMakeLists.txt)
- [drsyscall/drsyscall.dox](drsyscall/drsyscall.dox)
- [framework/drmf.dox](framework/drmf.dox)
- [framework/public.h](framework/public.h)
- [make/rccheck.cmake](make/rccheck.cmake)
- [make/resources.rc](make/resources.rc)
- [tools/verinfo.c](tools/verinfo.c)
- [umbra/CMakeLists.txt](umbra/CMakeLists.txt)
- [umbra/umbra.dox](umbra/umbra.dox)

</details>



This document covers the Dr. Memory Framework (DRMF), a modular extension system that provides reusable components for memory debugging and analysis tools. The framework is built on top of DynamoRIO and consists of several specialized extensions that can be used independently or together to create sophisticated analysis tools.

For information about the standalone tools that use these extensions, see [Standalone Tools](#5). For details about the build system that orchestrates framework compilation, see [Build System](#6).

## Framework Architecture

The Dr. Memory Framework follows a layered architecture where DynamoRIO provides the foundation, DRMF provides reusable extensions, and various tools compose these extensions to create specialized functionality.

### Extension System Overview

```mermaid
graph TD
    DR["DynamoRIO Platform"] --> DRMF["Dr. Memory Framework"]
    
    subgraph "DRMF Extensions"
        DRSYSCALL["drsyscall<br/>System Call Monitoring"]
        UMBRA["umbra<br/>Shadow Memory Framework"]
        DRSYMCACHE["drsymcache<br/>Symbol Caching"]
        DRFUZZ["drfuzz<br/>Fuzz Testing"]
    end
    
    subgraph "Framework Infrastructure"
        PUBLIC_H["framework/public.h<br/>Common API & Types"]
        DRMF_UTILS["framework/drmf_utils.c<br/>Utility Functions"]
        VERSION["framework/version.c<br/>Version Management"]
    end
    
    subgraph "Client Tools"
        DRMEMORY["Dr. Memory"]
        DRHEAPSTAT["Dr. Heapstat"]
        DRLTRACE["drltrace"]
        DRSTRACE["drstrace"]
    end
    
    DRMF --> DRSYSCALL
    DRMF --> UMBRA
    DRMF --> DRSYMCACHE
    DRMF --> DRFUZZ
    
    PUBLIC_H --> DRSYSCALL
    PUBLIC_H --> UMBRA
    PUBLIC_H --> DRSYMCACHE
    PUBLIC_H --> DRFUZZ
    
    DRMF_UTILS --> DRSYSCALL
    DRMF_UTILS --> UMBRA
    DRMF_UTILS --> DRSYMCACHE
    
    VERSION --> DRSYSCALL
    VERSION --> UMBRA
    VERSION --> DRSYMCACHE
    VERSION --> DRFUZZ
    
    DRSYSCALL --> DRMEMORY
    UMBRA --> DRMEMORY
    DRSYMCACHE --> DRMEMORY
    
    DRSYSCALL --> DRLTRACE
    DRSYSCALL --> DRSTRACE
```

**Framework Extension Architecture**

Sources: [framework/public.h:22-88](), [framework/drmf.dox:36-102]()

### Common Framework Components

The framework provides a shared foundation through several key components:

**Version Management**: The framework uses a sophisticated versioning scheme defined in [framework/public.h:46-58]() with `DRMF_VERSION_COMPAT` and `DRMF_VERSION_CUR` macros to ensure API compatibility across versions.

**Status Codes**: A comprehensive set of status codes is defined in [framework/public.h:60-79]() through the `drmf_status_t` enum, providing standardized error handling across all extensions.

**Utility Infrastructure**: Extensions share common utility functions through `drmf_utils.c` and can optionally suppress notifications for exported versions.

Sources: [framework/public.h:22-88](), [drsyscall/CMakeLists.txt:39](), [umbra/CMakeLists.txt:82]()

## Core Extensions

### drsyscall Extension

The `drsyscall` extension provides comprehensive system call monitoring capabilities beyond the basic DynamoRIO API.

```mermaid
graph TD
    subgraph "drsyscall Implementation"
        DRSYSCALL_C["drsyscall.c<br/>Core Implementation"]
        
        subgraph "Platform-Specific Components"
            LINUX["drsyscall_linux.c<br/>table_linux.c<br/>table_linux_ioctl.c"]
            WINDOWS["drsyscall_windows.c<br/>table_windows_*.c<br/>drsyscall_wingdi.c"]
            MACOS["drsyscall_macos.c<br/>table_macos_bsd.c"]
        end
        
        subgraph "Library Variants"
            SHARED["drmf_drsyscall<br/>Exported Shared Library"]
            STATIC["drmf_drsyscall_static<br/>Exported Static Library"]
            INTERNAL["drmf_drsyscall_int<br/>Internal Static Library"]
        end
    end
    
    DRSYSCALL_C --> LINUX
    DRSYSCALL_C --> WINDOWS
    DRSYSCALL_C --> MACOS
    
    DRSYSCALL_C --> SHARED
    DRSYSCALL_C --> STATIC
    DRSYSCALL_C --> INTERNAL
```

**drsyscall Extension Components**

The extension provides several key features:
- **System Call Tables**: Platform-specific tables mapping system call numbers to names and parameter types
- **Parameter Analysis**: Detailed analysis of system call arguments and return values  
- **Memory Region Iteration**: Ability to iterate over memory regions read/written by system calls
- **Cross-Platform Abstraction**: Unified API across Linux, Windows, and macOS

Key functions include `drsys_init()`, `drsys_exit()`, and `drsys_cur_syscall_result()` for managing the extension lifecycle and querying system call information.

Sources: [drsyscall/CMakeLists.txt:21-159](), [drsyscall/drsyscall.dox:36-137]()

### umbra Extension  

The `umbra` extension provides a shadow memory framework for efficiently tracking metadata associated with application memory.

```mermaid
graph TD
    subgraph "umbra Implementation"
        UMBRA_C["umbra.c<br/>Core Shadow Memory Logic"]
        
        subgraph "Architecture-Specific"
            UMBRA_64["umbra_64.c<br/>64-bit Implementation"]
            UMBRA_32["umbra_32.c<br/>32-bit Implementation"]
        end
        
        subgraph "API Components"
            MAPPING["umbra_create_mapping()<br/>umbra_destroy_mapping()"]
            SHADOW_MEM["umbra_create_shadow_memory()<br/>umbra_delete_shadow_memory()"]
            ACCESS["Shadow Memory Access APIs"]
        end
    end
    
    UMBRA_C --> UMBRA_64
    UMBRA_C --> UMBRA_32
    
    UMBRA_C --> MAPPING
    UMBRA_C --> SHADOW_MEM
    UMBRA_C --> ACCESS
```

**umbra Shadow Memory Extension**

The extension provides:
- **Mapping Schemes**: Configurable schemes for mapping application addresses to shadow addresses
- **Lazy Allocation**: Page fault-based lazy shadow memory allocation for memory efficiency
- **Direct Access**: Advanced APIs for direct shadow memory access when performance is critical
- **Memory Region Iteration**: APIs to iterate over application and shadow memory regions

Key functions include `umbra_init()`, `umbra_exit()`, `umbra_create_mapping()`, and `umbra_create_shadow_memory()`.

Sources: [umbra/CMakeLists.txt:21-122](), [umbra/umbra.dox:36-106]()

### drsymcache Extension

The `drsymcache` extension provides persistent caching of symbol lookup data to improve performance of repeated symbol operations.

The extension is built with dependencies on `drmgr` and `drsyms` as configured in [drsymcache/CMakeLists.txt:49-64]() through the `configure_drsymcache_target` macro. It provides both shared and static library variants following the same pattern as other extensions.

Sources: [drsymcache/CMakeLists.txt:21-108]()

### drfuzz Extension

The `drfuzz` extension provides a fuzzing framework for automated testing, though specific implementation details are not visible in the provided files. It follows the same build patterns as other extensions and is referenced in the documentation system.

Sources: [make/resources.rc:103-110](), [docs/CMakeLists.txt:64-65]()

## Extension Build System

### Build Configuration Pattern

All DRMF extensions follow a consistent build pattern implemented through CMake macros:

```mermaid
graph TD
    subgraph "Build Configuration"
        CONFIGURE["configure_*_target()<br/>Common Build Settings"]
        EXPORT["export_*_target()<br/>Export Configuration"]
        
        subgraph "Library Variants"
            SHARED_LIB["Shared Library<br/>For External Use"]
            STATIC_LIB["Static Library<br/>For External Use"]
            INTERNAL_LIB["Internal Static Library<br/>For Dr. Memory Use"]
        end
        
        subgraph "Platform Settings"
            PIC_FLAGS["-fPIC on Unix<br/>Position Independent Code"]
            WIN_FLAGS["Windows-specific Flags<br/>/Gs65536 for x64"]
            RESOURCES["Windows Resource Files<br/>Version Information"]
        end
    end
    
    CONFIGURE --> SHARED_LIB
    CONFIGURE --> STATIC_LIB
    CONFIGURE --> INTERNAL_LIB
    
    CONFIGURE --> PIC_FLAGS
    CONFIGURE --> WIN_FLAGS
    
    RESOURCES --> SHARED_LIB
```

**Extension Build Configuration Pattern**

Each extension implements three build macros:
- **configure_*_target()**: Sets common compilation flags, PIC settings, and dependencies
- **export_*_target()**: Configures export settings and installs targets
- **Library variants**: Three versions - shared (exported), static (exported), and internal static

The pattern is exemplified in [drsyscall/CMakeLists.txt:86-102](), [umbra/CMakeLists.txt:53-78](), and [drsymcache/CMakeLists.txt:49-77]().

Sources: [drsyscall/CMakeLists.txt:86-128](), [umbra/CMakeLists.txt:53-90](), [drsymcache/CMakeLists.txt:49-87]()

### Resource Management

Windows builds include comprehensive version information through a shared resource file [make/resources.rc:1-209]() that defines version details for all DRMF components:

| Component | RC_IS_* Define | Description |
|-----------|----------------|-------------|
| drsyscall | `RC_IS_DRSYSCALL` | System call monitor |
| umbra | `RC_IS_UMBRA` | Shadow memory translator |
| drsymcache | `RC_IS_DRSYMCACHE` | Symbol caching library |
| drfuzz | `RC_IS_DRFUZZ` | Fuzz testing library |

The resource system provides file descriptions, version numbers, and company information for all framework components, ensuring consistent metadata across the entire framework.

Sources: [make/resources.rc:99-114](), [make/rccheck.cmake:25-54]()

## Documentation System

### Doxygen Integration

The framework uses a sophisticated documentation system that processes `.dox` files for each extension:

```mermaid
graph TD
    subgraph "Documentation Sources"
        DOX_FILES["*.dox Files<br/>Extension Documentation"]
        HEADERS["Header Files<br/>API Documentation"]
        OPTIONS["Options Documentation<br/>Generated from C code"]
    end
    
    subgraph "Processing Pipeline"
        CMAKE_DOXYFILE["CMake_doxyfile.cmake<br/>Configuration Generation"]
        CMAKE_RUNDOXYGEN["CMake_rundoxygen.cmake<br/>Documentation Generation"]
        DOXYFILE_IN["Doxyfile.in<br/>Template Configuration"]
    end
    
    subgraph "Output Formats"
        HTML_DOCS["HTML Documentation<br/>For Local Viewing"]
        EMBED_DOCS["Embedded Documentation<br/>For Web Integration"]
        RTF_DOCS["RTF Documentation<br/>Alternative Format"]
    end
    
    DOX_FILES --> CMAKE_DOXYFILE
    HEADERS --> CMAKE_DOXYFILE
    OPTIONS --> CMAKE_DOXYFILE
    
    CMAKE_DOXYFILE --> DOXYFILE_IN
    DOXYFILE_IN --> CMAKE_RUNDOXYGEN
    
    CMAKE_RUNDOXYGEN --> HTML_DOCS
    CMAKE_RUNDOXYGEN --> EMBED_DOCS
    CMAKE_RUNDOXYGEN --> RTF_DOCS
```

**Documentation Generation Pipeline**

The documentation system processes extension-specific `.dox` files as configured in [docs/CMakeLists.txt:111]():
- `drmf.dox`: Framework overview
- `drsyscall.dox`: System call monitoring extension  
- `umbra.dox`: Shadow memory extension
- `drsymcache.dox`: Symbol caching extension
- `drfuzz.dox`: Fuzzing framework extension

Each extension's documentation is integrated into the main Dr. Memory documentation through the `INPUT` configuration in [docs/Doxyfile.in:107-108]().

Sources: [docs/CMakeLists.txt:109-111](), [docs/Doxyfile.in:107-108](), [docs/CMake_doxyfile.cmake:210-226]()

## Usage and Integration

### CMake Integration

To use DRMF extensions in a client application, developers use the standard DynamoRIO extension mechanism:

```cmake
find_package(DrMemoryFramework)
use_DynamoRIO_extension(clientname drsyscall)
use_DynamoRIO_extension(clientname umbra)
```

The framework automatically configures include paths, library dependencies, and proper linking through the `find_package(DrMemoryFramework)` command.

### Extension Lifecycle

Each extension follows a consistent initialization pattern:
1. **Initialization**: Call extension-specific `*_init()` function (e.g., `drsys_init()`, `umbra_init()`)
2. **Registration**: Register for relevant DynamoRIO events through `drmgr`
3. **Usage**: Use extension APIs during event callbacks
4. **Cleanup**: Call extension-specific `*_exit()` function at process termination

The extensions integrate with DynamoRIO's `drmgr` extension to ensure proper event ordering and resource management.

Sources: [framework/drmf.dox:56-101](), [drsyscall/drsyscall.dox:48-102](), [umbra/umbra.dox:45-105]()

---

# Page: drsyscall Extension

# drsyscall Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drsyscall/drsyscall.c](drsyscall/drsyscall.c)
- [drsyscall/drsyscall.h](drsyscall/drsyscall.h)
- [drsyscall/drsyscall_linux.c](drsyscall/drsyscall_linux.c)
- [drsyscall/drsyscall_numx.h](drsyscall/drsyscall_numx.h)
- [drsyscall/drsyscall_os.h](drsyscall/drsyscall_os.h)
- [drsyscall/drsyscall_usercallx.h](drsyscall/drsyscall_usercallx.h)
- [drsyscall/drsyscall_windows.c](drsyscall/drsyscall_windows.c)
- [drsyscall/drsyscall_windows.h](drsyscall/drsyscall_windows.h)
- [drsyscall/drsyscall_wingdi.c](drsyscall/drsyscall_wingdi.c)
- [drsyscall/table_defines.h](drsyscall/table_defines.h)
- [drsyscall/table_windows_ntgdi.c](drsyscall/table_windows_ntgdi.c)
- [drsyscall/table_windows_ntuser.c](drsyscall/table_windows_ntuser.c)
- [drsyscall/table_windows_ntusercall.c](drsyscall/table_windows_ntusercall.c)
- [tests/framework/drsyscall_client.c](tests/framework/drsyscall_client.c)
- [tests/framework/strace_client.c](tests/framework/strace_client.c)
- [tools/sysnums.pl](tools/sysnums.pl)

</details>



The drsyscall extension is a system call monitoring and analysis framework built on DynamoRIO that provides comprehensive tracking of system calls across Windows and Linux platforms. It serves as a core component of the Dr. Memory framework, enabling detailed analysis of system call parameters, memory arguments, and return values for memory debugging and security analysis tools.

For information about the broader Dr. Memory framework architecture, see [Extensions and Framework](#4). For details about standalone tools that use drsyscall, see [drstrace - System Call Tracer](#5.2).

## Architecture Overview

The drsyscall extension follows a layered architecture with platform-specific implementations and shared core logic for system call interception and analysis.

### Core System Architecture

```mermaid
graph TB
    subgraph "Public API Layer"
        API["drsyscall.h<br/>Public Interface"]
        TYPES["drsys_syscall_t<br/>drsys_arg_t<br/>drsys_sysnum_t"]
    end
    
    subgraph "Core Engine"
        CORE["drsyscall.c<br/>Core Logic"]
        ITER["Iterator Framework<br/>drsys_iterate_args()<br/>drsys_iterate_memargs()"]
        LOOKUP["syscall_lookup()<br/>System Call Resolution"]
    end
    
    subgraph "Platform Abstraction"
        OS_INTERFACE["drsyscall_os.h<br/>OS Interface"]
        WINDOWS_IMPL["drsyscall_windows.c<br/>Windows Implementation"]
        LINUX_IMPL["drsyscall_linux.c<br/>Linux Implementation"]
    end
    
    subgraph "System Call Tables"
        WIN_TABLES["Windows Tables<br/>table_windows_*.c"]
        LINUX_TABLES["Linux Tables<br/>syscall_info[]"]
        NUMBERING["drsyscall_numx.h<br/>System Call Numbers"]
    end
    
    subgraph "Storage and Indexing"
        HASHTABLES["systable<br/>secondary_systable<br/>name2num_table"]
        LOCKS["systable_lock<br/>Thread Safety"]
    end
    
    API --> CORE
    TYPES --> ITER
    CORE --> OS_INTERFACE
    CORE --> LOOKUP
    OS_INTERFACE --> WINDOWS_IMPL
    OS_INTERFACE --> LINUX_IMPL
    WINDOWS_IMPL --> WIN_TABLES
    LINUX_IMPL --> LINUX_TABLES
    WIN_TABLES --> NUMBERING
    LOOKUP --> HASHTABLES
    HASHTABLES --> LOCKS
    
    style API fill:#e1f5fe
    style CORE fill:#c8e6c9
    style OS_INTERFACE fill:#fff3e0
    style HASHTABLES fill:#fce4ec
```

Sources: [drsyscall/drsyscall.h:1-1000](), [drsyscall/drsyscall.c:1-500](), [drsyscall/drsyscall_os.h:1-500]()

### System Call Processing Pipeline

```mermaid
flowchart TD
    APP["Application<br/>System Call"] --> INTERCEPT["DynamoRIO Interception<br/>Pre/Post Syscall Events"]
    
    INTERCEPT --> PRE_PROCESS["event_pre_syscall()<br/>drsys_cur_syscall()"]
    PRE_PROCESS --> LOOKUP_NUM["syscall_lookup()<br/>drsys_sysnum_t resolution"]
    LOOKUP_NUM --> ITER_ARGS["drsys_iterate_args()<br/>drsys_iterate_memargs()"]
    
    ITER_ARGS --> PARAM_ANALYSIS["Parameter Analysis<br/>sysarg_iter_info_t<br/>Memory Validation"]
    PARAM_ANALYSIS --> CALLBACKS["User Callbacks<br/>drsys_iter_cb_t"]
    
    INTERCEPT --> POST_PROCESS["event_post_syscall()<br/>Result Analysis"]
    POST_PROCESS --> RESULT_CHECK["drsys_cur_syscall_result()<br/>Success Validation"]
    
    CALLBACKS --> USER_TOOL["Client Tools<br/>Dr. Memory<br/>drstrace"]
    RESULT_CHECK --> USER_TOOL
    
    style APP fill:#e3f2fd
    style PARAM_ANALYSIS fill:#ffebee
    style USER_TOOL fill:#e8f5e8
```

Sources: [drsyscall/drsyscall.c:158-220](), [drsyscall/drsyscall_os.h:343-380]()

## Core Data Structures

The drsyscall extension relies on several key data structures for representing system calls and their parameters.

### System Call Information Structure

The `syscall_info_t` structure serves as the central repository for system call metadata:

| Field | Type | Purpose |
|-------|------|---------|
| `num` | `drsys_sysnum_t` | Primary and secondary system call numbers |
| `name` | `const char*` | System call name (e.g., "NtAllocateVirtualMemory") |
| `flags` | `uint` | `SYSINFO_*` flags for special handling |
| `return_type` | `uint` | Return value type information |
| `arg_count` | `int` | Number of parameters |
| `arg[]` | `sysinfo_arg_t[]` | Parameter descriptions |
| `num_out` | `drsys_sysnum_t*` | Secondary table pointer for complex syscalls |

Sources: [drsyscall/drsyscall_os.h:275-298]()

### Parameter Information Structure

The `sysinfo_arg_t` structure describes individual system call parameters:

| Field | Type | Purpose |
|-------|------|---------|
| `param` | `int` | Parameter ordinal (0-based) |
| `size` | `int` | Size or reference to size parameter |
| `flags` | `uint` | `SYSARG_*` flags (READ/WRITE/COMPLEX_TYPE) |
| `misc` | `int` | Type information or element size |
| `type_name` | `const char*` | Symbolic type name |

Sources: [drsyscall/drsyscall_os.h:219-234]()

### Runtime Context Structure

The `cls_syscall_t` structure maintains per-thread system call context:

```mermaid
classDiagram
    class cls_syscall_t {
        +drsys_sysnum_t sysnum
        +syscall_info_t* sysinfo
        +dr_mcontext_t mc
        +bool pre
        +uint64[] sysarg
        +ptr_int_t[] extra_info
        +size_t[] sysarg_known_sz
        +app_pc[] sysarg_ptr
        +byte*[] sysarg_val
    }
    
    class sysarg_iter_info_t {
        +drsys_arg_t* arg
        +drsys_iter_cb_t cb_mem
        +drsys_iter_cb_t cb_arg
        +void* user_data
        +cls_syscall_t* pt
        +bool abort
    }
    
    class drsys_arg_t {
        +drsys_syscall_t* syscall
        +drsys_sysnum_t sysnum
        +void* drcontext
        +bool pre
        +dr_mcontext_t* mc
        +int ordinal
        +drsys_param_mode_t mode
        +drsys_param_type_t type
        +reg_id_t reg
        +void* start_addr
        +uint64 value
    }
    
    cls_syscall_t --> sysarg_iter_info_t : "used by"
    sysarg_iter_info_t --> drsys_arg_t : "contains"
```

Sources: [drsyscall/drsyscall_os.h:300-341](), [drsyscall/drsyscall.h:232-300]()

## System Call Tables and Numbering

The drsyscall extension maintains comprehensive tables mapping system call numbers to metadata across different operating system versions.

### Windows System Call Organization

```mermaid
graph TB
    subgraph "System Call Sources"
        NTDLL["ntdll.dll<br/>NT Native API"]
        USER32["user32.dll<br/>Win32 User API"]
        GDI32["gdi32.dll<br/>Win32 GDI API"]
        KERNEL32["kernel32.dll<br/>Win32 Kernel API"]
    end
    
    subgraph "Table Files"
        NTDLL_TABLE["table_windows_ntdll.c<br/>syscall_ntdll_info[]"]
        USER_TABLE["table_windows_ntuser.c<br/>syscall_user32_info[]"]
        GDI_TABLE["table_windows_ntgdi.c<br/>syscall_gdi32_info[]"]
        USERCALL_TABLE["table_windows_ntusercall.c<br/>Secondary syscalls"]
    end
    
    subgraph "Number Mapping"
        NUMX["drsyscall_numx.h<br/>Version-specific numbers"]
        USERCALLX["drsyscall_usercallx.h<br/>Secondary call numbers"]
    end
    
    subgraph "Runtime Tables"
        SYSTABLE["systable<br/>hashtable_t"]
        SECONDARY["secondary_systable<br/>hashtable_t"]
        NAME2NUM["name2num_table<br/>hashtable_t"]
    end
    
    NTDLL --> NTDLL_TABLE
    USER32 --> USER_TABLE
    GDI32 --> GDI_TABLE
    
    NTDLL_TABLE --> NUMX
    USER_TABLE --> NUMX
    GDI_TABLE --> NUMX
    USER_TABLE --> USERCALLX
    
    NUMX --> SYSTABLE
    USERCALLX --> SECONDARY
    SYSTABLE --> NAME2NUM
    
    style NTDLL fill:#e1f5fe
    style RUNTIME fill:#c8e6c9
    style NUMX fill:#fff3e0
```

Sources: [drsyscall/drsyscall_numx.h:1-100](), [drsyscall/table_windows_ntuser.c:82-200](), [drsyscall/drsyscall_windows.c:490-520]()

### Cross-Platform System Call Resolution

The extension provides unified interfaces for system call lookup across platforms:

| Function | Platform | Purpose |
|----------|----------|---------|
| `os_syscall_get_num()` | Both | Name to number translation |
| `syscall_lookup()` | Both | Number to info structure lookup |
| `drsyscall_os_get_sysparam_location()` | Both | Parameter location resolution |
| `syscall_num_from_wrapper()` | Windows | Extract number from wrapper function |
| `name2num_record()` | Windows | Register syscall number mappings |

Sources: [drsyscall/drsyscall_os.h:184-194](), [drsyscall/drsyscall_windows.c:545-585]()

## Windows-Specific Implementation

The Windows implementation handles the complexity of multiple system call gateways and version-specific numbering.

### System Call Gateway Detection

```mermaid
flowchart TD
    SYSCALL_INSTR["System Call Instruction<br/>Detected by DynamoRIO"] --> GATEWAY_CHECK["check_syscall_gateway()"]
    
    GATEWAY_CHECK --> SYSENTER_CHECK{"`OP_sysenter?`"}
    GATEWAY_CHECK --> SYSCALL_CHECK{"`OP_syscall?`"}
    GATEWAY_CHECK --> INT_CHECK{"`OP_int?`"}
    GATEWAY_CHECK --> WOW64_CHECK{"`wow64 syscall?`"}
    
    SYSENTER_CHECK -->|Yes| SET_SYSENTER["syscall_gateway = DRSYS_GATEWAY_SYSENTER"]
    SYSCALL_CHECK -->|Yes| SET_SYSCALL["syscall_gateway = DRSYS_GATEWAY_SYSCALL"]
    INT_CHECK -->|Yes| SET_INT["syscall_gateway = DRSYS_GATEWAY_INT"]
    WOW64_CHECK -->|Yes| SET_WOW64["syscall_gateway = DRSYS_GATEWAY_WOW64"]
    
    SET_SYSENTER --> GATEWAY_SET["Gateway Method Determined"]
    SET_SYSCALL --> GATEWAY_SET
    SET_INT --> GATEWAY_SET
    SET_WOW64 --> GATEWAY_SET
```

Sources: [drsyscall/drsyscall.c:164-215]()

### Version-Specific Number Resolution

The Windows implementation supports multiple OS versions through structured number tables:

```mermaid
graph LR
    subgraph "OS Version Detection"
        WIN_VER["win_ver<br/>dr_os_version_info_t"]
        VERSION_SWITCH["Version Switch Logic"]
    end
    
    subgraph "Number Arrays"
        WIN7_NUMS["win7x64_sysnums[]<br/>win7wow_sysnums[]<br/>win7x86_sysnums[]"]
        WIN10_NUMS["win10x64_sysnums[]<br/>win10wow_sysnums[]<br/>win10x86_sysnums[]"]
        WIN11_NUMS["win10_1511_*_sysnums[]"]
    end
    
    subgraph "Runtime Resolution"
        SPOT_CHECK["Spot Check<br/>NUM_SPOT_CHECKS validation"]
        NAME2NUM_POPULATE["name2num_record()<br/>Population"]
    end
    
    WIN_VER --> VERSION_SWITCH
    VERSION_SWITCH --> WIN7_NUMS
    VERSION_SWITCH --> WIN10_NUMS
    VERSION_SWITCH --> WIN11_NUMS
    
    WIN7_NUMS --> SPOT_CHECK
    WIN10_NUMS --> SPOT_CHECK
    WIN11_NUMS --> SPOT_CHECK
    
    SPOT_CHECK --> NAME2NUM_POPULATE
```

Sources: [drsyscall/drsyscall_windows.c:795-900](), [drsyscall/drsyscall_numx.h:87-95]()

## Linux Implementation

The Linux implementation uses a more straightforward approach with packed system call numbers for 32-bit and 64-bit support.

### System Call Table Structure

```mermaid
classDiagram
    class Linux_Tables {
        +syscall_info[] : Static table
        +count_syscall_info : Table size
        +syscall_ioctl_info[] : ioctl secondary table
        +count_syscall_ioctl_info : ioctl table size
    }
    
    class Hashtable_Organization {
        +systable : Primary syscalls
        +secondary_systable : ioctl syscalls  
        +name2num_table : Name lookup
    }
    
    class Number_Packing {
        +PACKNUM(x64,x86,arm,aarch64) : Macro
        +UNPACK_NATIVE() : Runtime extraction
        +UNPACK_X64() : 64-bit extraction
        +UNPACK_X86() : 32-bit extraction
    }
    
    Linux_Tables --> Hashtable_Organization : "loaded into"
    Number_Packing --> Linux_Tables : "used by"
```

Sources: [drsyscall/drsyscall_linux.c:70-90](), [drsyscall/drsyscall_linux.c:114-158]()

### Parameter Location Resolution

Linux system call parameters are passed in registers with platform-specific conventions:

| Platform | Param 0 | Param 1 | Param 2 | Param 3 | Param 4 | Param 5 |
|----------|---------|---------|---------|---------|---------|---------|
| x86-64 | `RDI` | `RSI` | `RDX` | `R10` | `R8` | `R9` |
| x86-32 | `EBX` | `ECX` | `EDX` | `ESI` | `EDI` | `EBP` |
| ARM | `R0` | `R1` | `R2` | `R3` | `R4` | `R5` |

Sources: [drsyscall/drsyscall_linux.c:196-224]()

## Integration Points

The drsyscall extension integrates with several framework components and provides extension points for client tools.

### Dr. Memory Framework Integration

```mermaid
graph TB
    subgraph "Framework Events"
        DRMGR_EVENTS["drmgr Events<br/>DRMGR_PRIORITY_PRESYS_DRSYS<br/>DRMGR_PRIORITY_POSTSYS_DRSYS"]
        PRE_SYSCALL["Pre-syscall Event<br/>Priority -100"]
        POST_SYSCALL["Post-syscall Event<br/>Priority -100"]
        LAST_CHANCE["Last-chance Event<br/>Priority 10000"]
    end
    
    subgraph "Client Integration"
        CLIENT_CALLBACKS["Client Callbacks<br/>drsys_iter_cb_t"]
        MEMORY_CHECKING["Memory Argument Validation"]
        CUSTOM_HANDLING["Custom Parameter Handling"]
    end
    
    subgraph "Thread Safety"
        TLS_STORAGE["Thread-local Storage<br/>cls_syscall_t per thread"]
        LOCK_MANAGEMENT["systable_lock<br/>Hashtable protection"]
    end
    
    DRMGR_EVENTS --> PRE_SYSCALL
    DRMGR_EVENTS --> POST_SYSCALL
    DRMGR_EVENTS --> LAST_CHANCE
    
    PRE_SYSCALL --> CLIENT_CALLBACKS
    POST_SYSCALL --> CLIENT_CALLBACKS
    CLIENT_CALLBACKS --> MEMORY_CHECKING
    CLIENT_CALLBACKS --> CUSTOM_HANDLING
    
    TLS_STORAGE --> LOCK_MANAGEMENT
```

Sources: [drsyscall/drsyscall.h:65-94](), [drsyscall/drsyscall.c:115-125]()

### Extensibility and Customization

The framework provides several mechanisms for extending system call analysis:

| Extension Point | Purpose | Implementation |
|----------------|---------|----------------|
| `drsys_options_t` | Configuration options | Global settings structure |
| Custom type handlers | Complex parameter types | Handler function registration |
| Secondary tables | Multi-level syscalls | `SYSINFO_SECONDARY_TABLE` flag |
| Unknown syscall analysis | Dynamic discovery | Memory comparison techniques |
| Platform-specific callbacks | OS-dependent logic | `drsyscall_os_*` functions |

Sources: [drsyscall/drsyscall.h:400-500](), [drsyscall/drsyscall_os.h:350-400]()

---

# Page: umbra Extension

# umbra Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/framework/CMakeLists.txt](tests/framework/CMakeLists.txt)
- [tests/framework/umbra_client_faulty_redzone.c](tests/framework/umbra_client_faulty_redzone.c)
- [tests/framework/umbra_client_insert_app_to_shadow.c](tests/framework/umbra_client_insert_app_to_shadow.c)
- [umbra/umbra_32.c](umbra/umbra_32.c)
- [umbra/umbra_64.c](umbra/umbra_64.c)

</details>



The umbra extension is a shadow memory framework within the Dr. Memory Framework (DRMF) that provides efficient shadow memory mapping capabilities for memory debugging tools. It serves as the foundational component for tracking memory state by maintaining a parallel "shadow" copy of application memory with associated metadata. For information about the broader framework context, see [Extensions and Framework](#4). For system call monitoring capabilities, see [drsyscall Extension](#4.1).

## Architecture Overview

Umbra implements architecture-specific shadow memory mapping schemes optimized for different platforms. The extension provides a unified API while using different underlying strategies based on the target architecture.

```mermaid
graph TB
    subgraph "Application Layer"
        DRMEMORY["Dr. Memory Tool"]
        DRHEAPSTAT["Dr. Heapstat Tool"] 
        CLIENT["Custom Clients"]
    end
    
    subgraph "Umbra Extension API"
        API["umbra.h Public Interface"]
        MAP_CREATE["umbra_create_mapping()"]
        SHADOW_OPS["Shadow Memory Operations"]
        MAP_DESTROY["umbra_destroy_mapping()"]
    end
    
    subgraph "Architecture Implementations"
        X86_IMPL["umbra_32.c<br/>Table Lookup Approach"]
        X64_IMPL["umbra_64.c<br/>Direct Mapping Approach"]
    end
    
    subgraph "Core Data Structures"
        UMBRA_MAP["umbra_map_t"]
        SHADOW_TABLE["Shadow Table (x86)"]
        APP_SEGMENTS["App Segments (x64)"]
    end
    
    subgraph "DynamoRIO Platform"
        DR_MEM["Memory Management"]
        DR_INSTR["Instrumentation"]
    end
    
    DRMEMORY --> API
    DRHEAPSTAT --> API
    CLIENT --> API
    
    API --> MAP_CREATE
    API --> SHADOW_OPS
    API --> MAP_DESTROY
    
    MAP_CREATE --> X86_IMPL
    MAP_CREATE --> X64_IMPL
    SHADOW_OPS --> X86_IMPL
    SHADOW_OPS --> X64_IMPL
    
    X86_IMPL --> SHADOW_TABLE
    X64_IMPL --> APP_SEGMENTS
    
    X86_IMPL --> DR_MEM
    X64_IMPL --> DR_MEM
    X86_IMPL --> DR_INSTR
    X64_IMPL --> DR_INSTR
```

Sources: [umbra/umbra_64.c:28-35](), [umbra/umbra_32.c:28-35](), [tests/framework/CMakeLists.txt:180-243]()

## Shadow Memory Mapping Schemes

Umbra uses different mapping strategies based on the target architecture to optimize performance and memory usage.

### x86 Table Lookup Approach

The x86 implementation uses a table-based lookup system that divides the 32-bit address space into 64KB chunks.

```mermaid
graph TB
    subgraph "Address Space Division"
        APP_ADDR["Application Address<br/>32-bit"]
        CHUNK_IDX["Chunk Index<br/>Top 16 bits"]
        CHUNK_OFF["Chunk Offset<br/>Bottom 16 bits"]
    end
    
    subgraph "Shadow Table"
        TABLE["shadow_table[64K entries]<br/>ptr_int_t displacement values"]
        DEFAULT_BLK["default_block<br/>special_block_t"]
        SPECIAL_BLKS["special_blocks[]<br/>shared readonly blocks"]
    end
    
    subgraph "Shadow Memory Blocks"
        SHADOW_BLK["Shadow Block<br/>64KB scaled chunks"]
        REDZONE_PRE["Pre-Redzone"]
        REDZONE_POST["Post-Redzone"]
    end
    
    APP_ADDR --> CHUNK_IDX
    APP_ADDR --> CHUNK_OFF
    
    CHUNK_IDX --> TABLE
    TABLE --> SHADOW_BLK
    TABLE --> DEFAULT_BLK
    TABLE --> SPECIAL_BLKS
    
    SHADOW_BLK --> REDZONE_PRE
    SHADOW_BLK --> REDZONE_POST
```

Sources: [umbra/umbra_32.c:41-55](), [umbra/umbra_32.c:60-69](), [umbra/umbra_32.c:507-529]()

### x64 Direct Mapping Approach

The x64 implementation uses direct mapping with segment-based address translation for efficient shadow memory access.

```mermaid
graph TB
    subgraph "Memory Layout (Linux Example)"
        APP1["app1: [0x000-0x100)<br/>exec, heap, data"]
        APP2["app2: [0x550-0x570)<br/>PIE"]
        APP3["app3: [0x7F0-0x800)<br/>lib, stack, vdso"]
        APP4["app4: [0xFFFFFFFFF600-0xFFFFFFFFF601]<br/>vsyscall"]
    end
    
    subgraph "Shadow Mapping Formula"
        FORMULA["SHDW(app) = (app & 0x00000FFF'FFFFFFFF) + 0x00001200'00000000"]
    end
    
    subgraph "Shadow Memory Ranges"
        SHDW1["shdw1: [0x1200-0x1300)"]
        SHDW2["shdw2: [0x1700-0x1900)"]
        SHDW3["shdw3: [0x2100-0x2200)"]
        SHDW4["shdw4: [0x21FFF-0x21FFF601]"]
    end
    
    subgraph "Segment Management"
        APP_SEGMENTS["app_segments[]<br/>app_segment_t"]
        SHADOW_BITMAP["shadow_bitmap[]<br/>allocation tracking"]
        RESERVE_RANGES["reserve_base/end[]<br/>shadow's shadow"]
    end
    
    APP1 --> FORMULA
    APP2 --> FORMULA  
    APP3 --> FORMULA
    APP4 --> FORMULA
    
    FORMULA --> SHDW1
    FORMULA --> SHDW2
    FORMULA --> SHDW3
    FORMULA --> SHDW4
    
    SHDW1 --> APP_SEGMENTS
    SHDW2 --> APP_SEGMENTS
    SHDW3 --> APP_SEGMENTS
    SHDW4 --> APP_SEGMENTS
    
    APP_SEGMENTS --> SHADOW_BITMAP
    APP_SEGMENTS --> RESERVE_RANGES
```

Sources: [umbra/umbra_64.c:76-234](), [umbra/umbra_64.c:295-312](), [umbra/umbra_64.c:357-430]()

## Core Data Structures and APIs

### Key Data Types

The umbra extension defines several critical data structures for managing shadow memory mappings:

| Data Structure | Purpose | Architecture |
|----------------|---------|--------------|
| `umbra_map_t` | Main mapping context | Both |
| `umbra_map_options_t` | Configuration options | Both |
| `app_segment_t` | Application memory segment | x64 only |
| `special_block_t` | Shared readonly blocks | x86 only |
| `shadow_table` | Address translation table | x86 only |

### Primary API Functions

```mermaid
graph LR
    subgraph "Map Lifecycle"
        CREATE["umbra_create_mapping()"]
        DESTROY["umbra_destroy_mapping()"]
    end
    
    subgraph "Shadow Memory Operations"
        CREATE_SHADOW["umbra_create_shadow_memory()"]
        DELETE_SHADOW["umbra_delete_shadow_memory()"]
        READ_SHADOW["umbra_read_shadow_memory()"]
        WRITE_SHADOW["umbra_write_shadow_memory()"]
    end
    
    subgraph "Address Translation"
        INSERT_XLATE["umbra_insert_app_to_shadow()"]
        GET_SHADOW["umbra_get_shadow_memory()"]
    end
    
    subgraph "Advanced Features"
        REPLACE_SHARED["umbra_replace_shared_shadow_memory()"]
        CLEAR_REDUNDANT["umbra_clear_redundant_blocks()"]
        HANDLE_FAULT["umbra_handle_fault()"]
    end
    
    CREATE --> CREATE_SHADOW
    CREATE_SHADOW --> INSERT_XLATE
    INSERT_XLATE --> READ_SHADOW
    READ_SHADOW --> WRITE_SHADOW
    WRITE_SHADOW --> REPLACE_SHARED
    REPLACE_SHARED --> CLEAR_REDUNDANT
    CLEAR_REDUNDANT --> DELETE_SHADOW
    DELETE_SHADOW --> DESTROY
```

Sources: [umbra/umbra_32.c:618-694](), [umbra/umbra_64.c:934-997](), [tests/framework/umbra_client_insert_app_to_shadow.c:88-100]()

## Configuration Options

Umbra provides extensive configuration through the `umbra_map_options_t` structure:

### Scaling Options

| Scale Mode | Description | Memory Ratio |
|------------|-------------|--------------|
| `UMBRA_MAP_SCALE_DOWN_8X` | 8 app bytes → 1 shadow byte | 1:8 |
| `UMBRA_MAP_SCALE_DOWN_4X` | 4 app bytes → 1 shadow byte | 1:4 |
| `UMBRA_MAP_SCALE_DOWN_2X` | 2 app bytes → 1 shadow byte | 1:2 |
| `UMBRA_MAP_SCALE_SAME_1X` | 1 app byte → 1 shadow byte | 1:1 |
| `UMBRA_MAP_SCALE_UP_2X` | 1 app byte → 2 shadow bytes | 2:1 |

### Feature Flags

| Flag | Purpose |
|------|---------|
| `UMBRA_MAP_CREATE_SHADOW_ON_TOUCH` | Lazy shadow memory allocation |
| `UMBRA_MAP_SHADOW_SHARED_READONLY` | Enable shared readonly blocks |

### Redzone Protection

Umbra supports configurable redzones around shadow memory blocks for detecting buffer overruns:

```mermaid
graph LR
    subgraph "Shadow Block Layout"
        PRE_RZ["Pre-Redzone<br/>configurable size"]
        SHADOW["Shadow Data<br/>actual shadow memory"]
        POST_RZ["Post-Redzone<br/>configurable size"]
    end
    
    subgraph "Redzone Options"
        FAULTY["make_redzone_faulty<br/>DR_MEMPROT_NONE"]
        VALUE["redzone_value<br/>fill pattern"]
        SIZE["redzone_size<br/>byte count"]
    end
    
    PRE_RZ --> SHADOW
    SHADOW --> POST_RZ
    
    FAULTY --> PRE_RZ
    FAULTY --> POST_RZ
    VALUE --> PRE_RZ  
    VALUE --> POST_RZ
    SIZE --> PRE_RZ
    SIZE --> POST_RZ
```

Sources: [umbra/umbra_32.c:585-610](), [tests/framework/umbra_client_faulty_redzone.c:84-86]()

## Testing Infrastructure

The umbra extension includes comprehensive tests covering both architecture implementations and various feature combinations:

### Test Categories

```mermaid
graph TB
    subgraph "Core Functionality Tests"
        EMPTY["umbra_test_empty<br/>basic initialization"]
        SHADOW_MEM["umbra_test_shadow_mem<br/>memory operations"]
        INSERT["umbra_test_insert_app_to_shadow<br/>address translation"]
    end
    
    subgraph "Advanced Feature Tests"  
        CONSISTENCY["umbra_test_consistency<br/>data consistency"]
        ALLSCALES["umbra_test_allscales<br/>all scaling modes"]
        OVERLAP["umbra_test_overlap<br/>segment overlap handling"]
    end
    
    subgraph "Architecture-Specific Tests"
        FAULTY_RZ["umbra_client_faulty_redzone<br/>x86 only"]
        WILD["umbra_wild<br/>stress testing"]
    end
    
    subgraph "Test Applications"
        APP["umbra_app.c<br/>test target"]
        WILD_APP["umbra_wild.c<br/>stress target"]
    end
    
    EMPTY --> APP
    SHADOW_MEM --> APP
    INSERT --> APP
    CONSISTENCY --> APP
    ALLSCALES --> APP
    OVERLAP --> APP
    FAULTY_RZ --> APP
    WILD --> WILD_APP
```

Sources: [tests/framework/CMakeLists.txt:180-243](), [tests/framework/umbra_client_insert_app_to_shadow.c:72-100](), [tests/framework/umbra_client_faulty_redzone.c:65-97]()

### Test Client Implementation

The test clients demonstrate key umbra usage patterns:

1. **Initialization**: Create mapping with specific options
2. **Instrumentation**: Insert address translation code
3. **Fault Handling**: Handle shared block and redzone faults  
4. **Cleanup**: Destroy mapping and verify resource cleanup

Test clients use DynamoRIO's instrumentation APIs (`drmgr`, `drreg`, `drutil`) in combination with umbra APIs to validate functionality across different scenarios and configurations.

Sources: [tests/framework/umbra_client_insert_app_to_shadow.c:53-100](), [tests/framework/umbra_client_faulty_redzone.c:50-97]()

---

# Page: drfuzz Extension

# drfuzz Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drfuzz/CMakeLists.txt](drfuzz/CMakeLists.txt)
- [drfuzz/drfuzz.c](drfuzz/drfuzz.c)
- [drfuzz/drfuzz.dox](drfuzz/drfuzz.dox)
- [drfuzz/drfuzz.h](drfuzz/drfuzz.h)
- [drfuzz/drfuzz_mutator.c](drfuzz/drfuzz_mutator.c)
- [drfuzz/drfuzz_mutator.h](drfuzz/drfuzz_mutator.h)
- [drmemory/docs/fuzzer.dox](drmemory/docs/fuzzer.dox)
- [drmemory/fuzzer.c](drmemory/fuzzer.c)
- [drmemory/fuzzer.h](drmemory/fuzzer.h)
- [tests/framework/drfuzz_client_mutator.c](tests/framework/drfuzz_client_mutator.c)
- [tests/fuzz/CMakeLists.txt](tests/fuzz/CMakeLists.txt)
- [tests/fuzz/custom_mutator.c](tests/fuzz/custom_mutator.c)

</details>



## Purpose and Scope

The drfuzz extension is a DynamoRIO-based fuzzing framework that provides automated testing capabilities through repeated execution of target functions with mutated inputs. As part of the Dr. Memory Framework (DRMF), drfuzz enables systematic discovery of memory errors, crashes, and vulnerabilities by instrumenting application functions and applying various mutation strategies to their arguments.

This document covers the core drfuzz extension architecture, mutator system, and API usage. For information about Dr. Memory's integrated fuzzing mode that builds on drfuzz, see [Fuzz Testing Mode documentation](). For details about other DRMF extensions, see [Extensions and Framework](#4).

## Architecture Overview

The drfuzz extension operates through a multi-layered architecture that separates fuzzing control, mutation strategies, and target instrumentation:

### Core drfuzz Extension Architecture

```mermaid
graph TB
    subgraph "Client Applications"
        CLIENT["Client Code"]
        DRMEM["Dr. Memory<br/>fuzzer.c"]
    end
    
    subgraph "drfuzz Extension Core"
        INIT["drfuzz_init()"]
        TARGET["drfuzz_fuzz_target()"]
        EVENTS["Event Callbacks<br/>fault_event<br/>crash_thread_event"]
        CONTEXT["fuzz_pass_context_t<br/>Thread Local State"]
    end
    
    subgraph "Target Instrumentation"
        WRAP["drwrap Integration"]
        PRE["pre_fuzz_handler()"]
        POST["post_fuzz_handler()"]
        REDIRECT["Execution Redirection"]
    end
    
    subgraph "Mutator Framework" 
        MUTAPI["drfuzz_mutator_api_t"]
        DEFAULT["Default Mutator<br/>drfuzz_mutator.c"]
        CUSTOM["Custom Mutators<br/>Plugin Libraries"]
    end
    
    subgraph "DynamoRIO Platform"
        DRMGR["drmgr"]
        DRWRAP["drwrap"]
        DR["DynamoRIO Core"]
    end
    
    CLIENT --> INIT
    CLIENT --> TARGET
    DRMEM --> TARGET
    
    TARGET --> WRAP
    WRAP --> PRE
    WRAP --> POST
    POST --> REDIRECT
    
    PRE --> MUTAPI
    MUTAPI --> DEFAULT
    MUTAPI --> CUSTOM
    
    INIT --> DRMGR
    WRAP --> DRWRAP
    DRWRAP --> DR
    DRMGR --> DR
    
    TARGET --> CONTEXT
    PRE --> CONTEXT
    POST --> CONTEXT
    
    TARGET --> EVENTS
```

Sources: [drfuzz/drfuzz.c:1-1200](), [drfuzz/drfuzz.h:33-500](), [drmemory/fuzzer.c:1-200]()

### Key Data Structures

The extension maintains several core data structures that coordinate fuzzing operations:

```mermaid
graph LR
    subgraph "Global State"
        HTABLE["fuzz_target_htable<br/>hashtable_t"]
        CALLBACKS["drfuzz_callbacks_t<br/>fault_event<br/>crash_thread_event"]
    end
    
    subgraph "Per-Target State"
        FTARGET["fuzz_target_t<br/>func_pc<br/>arg_count<br/>pre_fuzz_cb<br/>post_fuzz_cb"]
    end
    
    subgraph "Per-Thread State"  
        FCONTEXT["fuzz_pass_context_t<br/>dcontext<br/>live_targets<br/>cached_targets<br/>thread_state"]
        PTARGET["pass_target_t<br/>wrapcxt<br/>target<br/>original_args<br/>current_args"]
        TSTATE["drfuzz_fault_thread_state_t<br/>faults<br/>targets"]
    end
    
    HTABLE --> FTARGET
    FCONTEXT --> PTARGET
    PTARGET --> FTARGET
    FCONTEXT --> TSTATE
```

Sources: [drfuzz/drfuzz.c:62-158](), [drfuzz/drfuzz.c:120-158](), [drfuzz/drfuzz.h:69-170]()

## Core Components

### Target Registration and Management

The `drfuzz_fuzz_target()` function registers functions for fuzzing by wrapping them with drwrap and storing metadata in a global hashtable:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `drfuzz_fuzz_target()` | Register function for fuzzing | `func_pc`, `arg_count`, `pre_fuzz_cb`, `post_fuzz_cb` |
| `drfuzz_unfuzz_target()` | Unregister fuzz target | `func_pc` |
| `pre_fuzz_handler()` | Wrapper entry point | Manages argument mutation and iteration setup |
| `post_fuzz_handler()` | Wrapper exit point | Controls iteration continuation via execution redirection |

Sources: [drfuzz/drfuzz.c:370-401](), [drfuzz/drfuzz.c:652-767]()

### Execution Flow Control

The fuzzing process follows a precise execution pattern controlled by the wrapper handlers:

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant PRE as "pre_fuzz_handler"
    participant CLIENT as "Client Callback"
    participant POST as "post_fuzz_handler"
    participant TARGET as "Target Function"
    
    APP->>PRE: Function entry
    PRE->>PRE: Save original args
    PRE->>PRE: Restore from cached state
    PRE->>CLIENT: pre_fuzz_cb(fuzzcxt, mc)
    CLIENT->>CLIENT: Mutate arguments
    PRE->>TARGET: Execute with mutated args
    TARGET->>POST: Function return
    POST->>CLIENT: post_fuzz_cb(fuzzcxt)
    CLIENT->>POST: return continue?
    alt Continue fuzzing
        POST->>POST: Redirect to function entry
        POST->>PRE: Next iteration
    else Stop fuzzing
        POST->>APP: Return to application
    end
```

Sources: [drfuzz/drfuzz.c:652-732](), [drfuzz/drfuzz.c:735-767]()

### Fault Detection and Reporting

The extension registers signal/exception handlers to capture crashes during fuzzing and maintains detailed state information:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `drfuzz_fault_t` | Basic fault information | `fault_code`, `fault_pc`, `access_address` |
| `drfuzz_fault_thread_state_t` | Per-thread fault chain | `faults_observed`, `faults[]`, `targets` |
| `drfuzz_crash_state_t` | Process-wide crash state | `thread_count`, `thread_states[]` |

Sources: [drfuzz/drfuzz.h:94-170](), [drfuzz/drfuzz.c:222-244]()

## Mutator System

### Mutator API Interface

The mutator system uses a plugin architecture with a standardized API defined in `drfuzz_mutator.h`:

```mermaid
graph TD
    subgraph "Mutator Lifecycle"
        START["drfuzz_mutator_start()<br/>Initialize with seed and options"]
        HASVAL["drfuzz_mutator_has_next_value()<br/>Check if more values available"]
        GETNEXT["drfuzz_mutator_get_next_value()<br/>Generate next mutation"]
        GETCUR["drfuzz_mutator_get_current_value()<br/>Retrieve current value"]
        FEEDBACK["drfuzz_mutator_feedback()<br/>Provide coverage feedback"]
        STOP["drfuzz_mutator_stop()<br/>Cleanup resources"]
    end
    
    START --> HASVAL
    HASVAL --> GETNEXT
    GETNEXT --> GETCUR
    GETCUR --> FEEDBACK
    FEEDBACK --> HASVAL
    HASVAL --> STOP
    
    subgraph "Default Mutator Implementation"
        BITFLIP["Bitflip Algorithms<br/>Ordered/Random"]
        NUMERIC["Numeric Mutations<br/>Sequential/Random"]
        DICT["Dictionary Tokens<br/>AFL-compatible format"]
    end
    
    GETNEXT --> BITFLIP
    GETNEXT --> NUMERIC  
    GETNEXT --> DICT
```

Sources: [drfuzz/drfuzz_mutator.h:95-155](), [drfuzz/drfuzz_mutator.c:445-507]()

### Default Mutator Configuration

The built-in mutator supports multiple algorithms and mutation units:

| Algorithm | Unit | Description | Options |
|-----------|------|-------------|---------|
| `MUTATOR_ALG_ORDERED` | `MUTATOR_UNIT_BITS` | Sequential bit flipping | `-sparsity` for coverage control |
| `MUTATOR_ALG_RANDOM` | `MUTATOR_UNIT_BITS` | Random bit flipping | `-random_seed`, `-flags` |
| `MUTATOR_ALG_ORDERED` | `MUTATOR_UNIT_NUM` | Sequential numeric values | `-max_value` |
| `MUTATOR_ALG_RANDOM` | `MUTATOR_UNIT_NUM` | Random numeric values | `-max_value`, `-random_seed` |
| Both | `MUTATOR_UNIT_TOKEN` | Dictionary-based mutation | `-dictionary` (AFL format) |

Sources: [drfuzz/drfuzz_mutator.c:60-102](), [drfuzz/drfuzz_mutator.c:308-439]()

### Custom Mutator Development

Custom mutators can be implemented by creating shared libraries that export the required API functions. The extension loads mutators dynamically using `drfuzz_mutator_load()`:

```mermaid
graph LR
    subgraph "Custom Mutator Library"
        EXPORT["LIB_EXPORT functions"]
        IMPL["Custom Implementation"]
        VERSIONING["Version Compatibility<br/>DRFUZZLIB_VERSION_*"]
    end
    
    subgraph "drfuzz Core"
        LOAD["drfuzz_mutator_load()"]
        API["drfuzz_mutator_api_t"]
        INVOKE["Function Pointer Invocation"]
    end
    
    EXPORT --> LOAD
    LOAD --> API
    API --> INVOKE
    IMPL --> EXPORT
    VERSIONING --> LOAD
```

Sources: [drfuzz/drfuzz_mutator.h:23-77](), [tests/fuzz/custom_mutator.c:48-133]()

## Integration with Dr. Memory

### Dr. Memory Fuzzer Module

Dr. Memory integrates drfuzz through the `fuzzer.c` module, which provides a higher-level interface for memory debugging during fuzzing:

```mermaid
graph TB
    subgraph "Dr. Memory Frontend"
        OPTIONS["Command Line Options<br/>-fuzz_target<br/>-fuzz_corpus"]
        PARSE["fuzzer_fuzz_target()<br/>Target descriptor parsing"]
    end
    
    subgraph "Dr. Memory Fuzzer Core"
        FSTATE["fuzz_state_t<br/>Per-thread fuzzing state"]
        SHADOW["Shadow Memory Integration<br/>save/restore state"]
        CORPUS["Corpus Management<br/>corpus_vec<br/>mutator_vec"]
        REPORT["Error Reporting<br/>fuzzer_error_report()"]
    end
    
    subgraph "drfuzz Extension"
        DRFUZZ_API["drfuzz_fuzz_target()"]
        CALLBACKS["pre_fuzz_corpus()<br/>post_fuzz()"]
    end
    
    OPTIONS --> PARSE
    PARSE --> FSTATE
    FSTATE --> SHADOW
    FSTATE --> CORPUS
    PARSE --> DRFUZZ_API
    DRFUZZ_API --> CALLBACKS
    CALLBACKS --> SHADOW
    CALLBACKS --> REPORT
```

Sources: [drmemory/fuzzer.c:86-157](), [drmemory/fuzzer.c:304-551](), [drmemory/fuzzer.h:32-93]()

### Shadow Memory State Management

During fuzzing iterations, Dr. Memory saves and restores shadow memory state to ensure consistent memory tracking across multiple executions:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `shadow_state_t` | Per-iteration state storage | Register args, buffer shadow, stack shadow |
| `shadow_state_save_stack_frame()` | Preserve call frame state | Shadow register and stack memory capture |
| `shadow_state_restore_stack_frame()` | Reset call frame state | Restore shadow memory for next iteration |

Sources: [drmemory/fuzzer.c:999-1095](), [drmemory/fuzzer.c:1011-1069]()

## Usage Patterns

### Basic Fuzzing Setup

1. **Initialize the extension**: Call `drfuzz_init()` with client ID
2. **Register target function**: Use `drfuzz_fuzz_target()` with function pointer and callbacks  
3. **Implement callbacks**: Define `pre_fuzz_cb` for argument mutation and `post_fuzz_cb` for iteration control
4. **Handle events**: Register fault and crash event handlers for error detection
5. **Cleanup**: Call `drfuzz_exit()` during client shutdown

### Corpus-Based Fuzzing

Dr. Memory supports corpus-based fuzzing with input file collections and coverage-guided mutation through the `-fuzz_corpus` option and related configuration.

### Testing and Validation

The extension includes comprehensive test suites covering mutator algorithms, custom mutator development, and integration scenarios in the `tests/fuzz/` and `tests/framework/` directories.

Sources: [tests/fuzz/CMakeLists.txt:53-192](), [tests/framework/drfuzz_client_mutator.c:107-460]()

---

# Page: Standalone Tools

# Standalone Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drltrace/CMakeLists.txt](drltrace/CMakeLists.txt)
- [drltrace/drltrace.cpp](drltrace/drltrace.cpp)
- [drltrace/drltrace.dox](drltrace/drltrace.dox)
- [drltrace/drltrace.h](drltrace/drltrace.h)
- [drltrace/drltrace_frontend.cpp](drltrace/drltrace_frontend.cpp)
- [drltrace/drltrace_libcalls.cpp](drltrace/drltrace_libcalls.cpp)
- [drltrace/drltrace_options.cpp](drltrace/drltrace_options.cpp)
- [drltrace/drltrace_options.h](drltrace/drltrace_options.h)
- [drmemory/docs/tools.dox](drmemory/docs/tools.dox)
- [drstrace/CMakeLists.txt](drstrace/CMakeLists.txt)
- [drstrace/drstrace.c](drstrace/drstrace.c)
- [drstrace/drstrace_frontend.c](drstrace/drstrace_frontend.c)
- [drstrace/drstrace_unit_tests.c](drstrace/drstrace_unit_tests.c)

</details>



## Purpose and Scope

This document covers the standalone tools included in the Dr. Memory package that provide specialized tracing and analysis capabilities beyond the core memory debugging functionality. These tools are built on the Dr. Memory Framework (DRMF) and leverage DynamoRIO's dynamic binary instrumentation platform to provide targeted monitoring of application behavior.

The standalone tools include:
- **drltrace** - Library call tracer that records calls to exported library functions ([5.1](#5.1))
- **drstrace** - System call tracer that monitors system calls on Windows ([5.2](#5.2))

For information about the core Dr. Memory memory debugger, see [Dr. Memory Overview](#1). For details about the underlying framework components, see [Extensions and Framework](#4).

## Architecture Overview

The standalone tools follow a consistent architectural pattern built on the Dr. Memory Framework, as shown below:

### Tool Architecture

```mermaid
graph TB
    subgraph "User Interface"
        drltrace_exe["drltrace.exe<br/>Frontend Process"]
        drstrace_exe["drstrace.exe<br/>Frontend Process"]
    end
    
    subgraph "DynamoRIO Client Libraries"
        drltracelib["drltracelib.dll/so<br/>Library Call Instrumentation"]
        drstracelib["drstracelib.dll<br/>System Call Instrumentation"]
    end
    
    subgraph "DRMF Extensions"
        drsyscall_ext["drmf_drsyscall_static<br/>System Call Framework"]
        drwrap_ext["drwrap_static<br/>Function Wrapping"]
        drmgr_ext["drmgr_static<br/>Manager Framework"]
        drx_ext["drx_static<br/>Utility Extensions"]
    end
    
    subgraph "DynamoRIO Platform"
        dynamorio["dynamorio.dll<br/>Dynamic Binary Instrumentation"]
    end
    
    subgraph "Target Application"
        target_app["Application Process<br/>Under Analysis"]
    end
    
    drltrace_exe --> drltracelib
    drstrace_exe --> drstracelib
    
    drltracelib --> drwrap_ext
    drltracelib --> drsyscall_ext
    drltracelib --> drmgr_ext
    drltracelib --> drx_ext
    
    drstracelib --> drsyscall_ext
    drstracelib --> drmgr_ext
    drstracelib --> drx_ext
    
    drwrap_ext --> dynamorio
    drsyscall_ext --> dynamorio
    drmgr_ext --> dynamorio
    drx_ext --> dynamorio
    
    dynamorio --> target_app
```

Sources: [drstrace/CMakeLists.txt:25-73](), [drltrace/CMakeLists.txt:66-73](), [drstrace/drstrace_frontend.c:1-25](), [drltrace/drltrace_frontend.cpp:1-35]()

### Common Frontend Pattern

Both tools implement a consistent frontend/backend pattern where a standalone executable handles process creation and DynamoRIO configuration, while a separate client library performs the actual instrumentation:

```mermaid
graph LR
    subgraph "Frontend Process"
        frontend_main["main() function"]
        arg_parser["Command Line Parser"]
        dr_config["DR Configuration"]
        process_inject["Process Injection"]
    end
    
    subgraph "Target Process"
        dr_runtime["DynamoRIO Runtime"]
        client_lib["Tool Client Library"]
        app_code["Application Code"]
    end
    
    frontend_main --> arg_parser
    arg_parser --> dr_config
    dr_config --> process_inject
    process_inject --> dr_runtime
    dr_runtime --> client_lib
    client_lib --> app_code
```

Sources: [drstrace/drstrace_frontend.c:236-770](), [drltrace/drltrace_frontend.cpp:269-519]()

## Build System Integration

The tools are integrated into the overall Dr. Memory build system through individual CMakeLists.txt files that define both the frontend executable and client library targets:

### Build Configuration Structure

| Component | drstrace | drltrace |
|-----------|----------|----------|
| Frontend Executable | `drstrace.exe` | `drltrace.exe` |
| Client Library | `drstracelib.dll` | `drltracelib.dll/so` |
| Main Source | [drstrace/drstrace.c]() | [drltrace/drltrace.cpp]() |
| Frontend Source | [drstrace/drstrace_frontend.c]() | [drltrace/drltrace_frontend.cpp]() |
| Options | Command-line parsing | [drltrace/drltrace_options.cpp]() |
| Configuration | Hardcoded | [drltrace/drltrace_libcalls.cpp]() |

### Dependency Management

```mermaid
graph TB
    subgraph "Build Targets"
        drstrace_target["drstrace executable"]
        drstracelib_target["drstracelib shared library"]
        drltrace_target["drltrace executable"] 
        drltracelib_target["drltracelib shared library"]
    end
    
    subgraph "DRMF Dependencies"
        drmf_drsyscall["drmf_drsyscall_static"]
        drmgr_static["drmgr_static"]
        drx_static["drx_static"]
        drwrap_static["drwrap_static"]
        drsyms_static["drsyms_static"]
    end
    
    subgraph "DR Dependencies"
        drinjectlib["drinjectlib"]
        drconfiglib["drconfiglib"]
        drfrontendlib["drfrontendlib"]
    end
    
    drstrace_target --> drinjectlib
    drstrace_target --> drconfiglib
    drstrace_target --> drfrontendlib
    drstrace_target --> drmf_drsyscall
    
    drstracelib_target --> drmf_drsyscall
    drstracelib_target --> drmgr_static
    drstracelib_target --> drx_static
    drstracelib_target --> drsyms_static
    
    drltrace_target --> drinjectlib
    drltrace_target --> drconfiglib
    drltrace_target --> drfrontendlib
    drltrace_target --> drmf_drsyscall
    
    drltracelib_target --> drmgr_static
    drltracelib_target --> drwrap_static
    drltracelib_target --> drx_static
    drltracelib_target --> drmf_drsyscall
```

Sources: [drstrace/CMakeLists.txt:42-73](), [drstrace/CMakeLists.txt:141-143](), [drltrace/CMakeLists.txt:50-73](), [drltrace/CMakeLists.txt:119-124]()

## Runtime Operation

### Instrumentation Flow

Both tools follow a similar runtime pattern for instrumenting target applications:

```mermaid
sequenceDiagram
    participant Frontend as "Frontend Process"
    participant DR as "DynamoRIO"
    participant Client as "Client Library" 
    participant Target as "Target App"
    
    Frontend->>DR: dr_inject_process_create()
    Frontend->>DR: dr_register_process()
    Frontend->>DR: dr_register_client()
    Frontend->>DR: dr_inject_process_run()
    
    DR->>Client: dr_init()
    Client->>DR: Register event callbacks
    
    Target->>DR: Execute instruction
    DR->>Client: Event callback
    Client->>Client: Log/trace operation
    
    Target->>DR: Function call
    DR->>Client: Wrapper callback
    Client->>Client: Record call details
```

Sources: [drstrace/drstrace_frontend.c:670-740](), [drltrace/drltrace_frontend.cpp:471-512](), [drstrace/drstrace.c:658-722](), [drltrace/drltrace.cpp:450-480]()

### Key Differences

While both tools share the same basic architecture, they target different aspects of application behavior:

| Aspect | drstrace | drltrace |
|--------|----------|----------|
| **Target** | System calls | Library function calls |
| **Platform** | Windows-focused | Cross-platform |
| **Instrumentation** | drsyscall events | drwrap function wrapping |
| **Configuration** | Built-in syscall knowledge | External config files |
| **Symbol Support** | Windows PDB symbols | Multiple symbol formats |

### Output Generation

Both tools generate detailed trace output with different focus areas:

- **drstrace** produces system call traces with argument details, return values, and success/failure status
- **drltrace** produces library call traces with function arguments, return addresses, and configurable detail levels

Sources: [drstrace/drstrace.c:511-567](), [drltrace/drltrace.cpp:237-312]()

The tools provide valuable debugging and analysis capabilities by leveraging the robust instrumentation foundation provided by the Dr. Memory Framework and DynamoRIO platform.

---

# Page: drltrace - Library Call Tracer

# drltrace - Library Call Tracer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drltrace/CMakeLists.txt](drltrace/CMakeLists.txt)
- [drltrace/drltrace.cpp](drltrace/drltrace.cpp)
- [drltrace/drltrace.dox](drltrace/drltrace.dox)
- [drltrace/drltrace.h](drltrace/drltrace.h)
- [drltrace/drltrace_frontend.cpp](drltrace/drltrace_frontend.cpp)
- [drltrace/drltrace_libcalls.cpp](drltrace/drltrace_libcalls.cpp)
- [drltrace/drltrace_options.cpp](drltrace/drltrace_options.cpp)
- [drltrace/drltrace_options.h](drltrace/drltrace_options.h)

</details>



This document describes the `drltrace` tool, a standalone library call tracer built on the Dr. Memory Framework. It provides detailed technical information about the tool's architecture, instrumentation mechanisms, and configuration system.

For information about system call tracing, see [drstrace - System Call Tracer](#5.2). For the overall Dr. Memory Framework extension system, see [Extensions and Framework](#4).

## Purpose and Architecture

`drltrace` is a dynamic binary instrumentation tool that records calls to exported library functions in shared libraries loaded by a target process. Similar to the Linux `ltrace` tool, it traces library function invocations and can display function arguments and return values based on configurable type information.

The tool implements a two-component architecture: a frontend launcher that configures and injects instrumentation, and a client library that performs the actual tracing within the target process.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Host Process"
        FE["drltrace frontend<br/>(drltrace_frontend.cpp)"]
        CONFIG["Configuration Files<br/>(drltrace.config)"]
    end
    
    subgraph "Target Application Process"
        APP["Target Application"]
        DRLTRACELIB["drltracelib client<br/>(drltrace.cpp)"]
        DRWRAP["drwrap Extension<br/>(Function Wrapping)"]
        DRSYSCALL["drsyscall Extension<br/>(Argument Parsing)"]
    end
    
    subgraph "DynamoRIO Platform"
        DR["DynamoRIO Runtime"]
        DRMGR["drmgr Extension"]
    end
    
    FE --> APP
    FE --> CONFIG
    CONFIG --> DRLTRACELIB
    
    DRLTRACELIB --> DRWRAP
    DRLTRACELIB --> DRSYSCALL
    DRLTRACELIB --> DRMGR
    
    APP --> DR
    DRWRAP --> DR
    DRSYSCALL --> DR
    DRMGR --> DR
    
    DRWRAP -.-> APP
```

Sources: [drltrace/drltrace_frontend.cpp:1-520](), [drltrace/drltrace.cpp:1-531](), [drltrace/CMakeLists.txt:32-145]()

## Core Components

### Frontend Launcher

The `drltrace` frontend executable handles process creation, DynamoRIO configuration, and client library injection. Key responsibilities include:

| Component | File | Purpose |
|-----------|------|---------|
| Frontend Entry | [drltrace_frontend.cpp:269-519]() | Main entry point, argument parsing, process management |
| Input Validation | [drltrace_frontend.cpp:82-108]() | Validates target application and DynamoRIO installation |
| Process Configuration | [drltrace_frontend.cpp:122-196]() | Sets up DynamoRIO injection and client registration |
| Log Directory Management | [drltrace_frontend.cpp:198-233]() | Handles log directory creation and permission checking |

The frontend uses the `droption_parser_t` class to parse command-line arguments and passes filtered options to the client library through the `op_ltracelib_ops` mechanism.

### Client Library

The `drltracelib` shared library implements the core tracing functionality within the target process:

```mermaid
graph TD
    subgraph "Module Events"
        LOAD["event_module_load"]
        UNLOAD["event_module_unload"]
    end
    
    subgraph "Function Wrapping"
        ITERATE["iterate_exports"]
        FILTER["library_matches_filter"]
        WRAP["drwrap_wrap_ex"]
    end
    
    subgraph "Call Interception"
        ENTRY["lib_entry"]
        ARGS["print_symbolic_args"]
        PRINT["print_arg"]
    end
    
    subgraph "Configuration System"
        CONFIG["parse_config"]
        HASHTABLE["libcalls_table"]
        SEARCH["libcalls_search"]
    end
    
    LOAD --> ITERATE
    UNLOAD --> ITERATE
    ITERATE --> FILTER
    FILTER --> WRAP
    WRAP --> ENTRY
    ENTRY --> ARGS
    ARGS --> CONFIG
    ARGS --> HASHTABLE
    HASHTABLE --> SEARCH
    ARGS --> PRINT
```

Sources: [drltrace/drltrace.cpp:314-385](), [drltrace/drltrace.cpp:237-312](), [drltrace/drltrace_libcalls.cpp:57-80]()

## Instrumentation Mechanism

### Function Export Wrapping

The client library discovers and wraps exported functions using DynamoRIO's symbol export iteration API:

1. **Module Load Detection**: The `event_module_load` function is called when new modules are loaded into the target process
2. **Export Enumeration**: `iterate_exports` uses `dr_symbol_export_iterator_t` to enumerate all exported functions in the module
3. **Selective Wrapping**: Functions are filtered based on user configuration (`op_only_to_lib`, `op_ignore_underscore`)
4. **Wrapper Installation**: `drwrap_wrap_ex` installs the `lib_entry` callback for each qualifying export

The wrapping mechanism handles both direct code exports and indirect function pointers on Linux platforms.

### Argument Processing Pipeline

When a wrapped function is called, the argument processing follows this pipeline:

```mermaid
flowchart TD
    CALL["Library Function Call"]
    ENTRY["lib_entry callback"]
    
    subgraph "Argument Processing"
        FILTER_CHECK["only_from_app filter"]
        LOOKUP["Module Lookup"]
        PRINT_NAME["Print Function Name"]
        ARG_RESOLVE["Argument Resolution"]
    end
    
    subgraph "Type Resolution"
        CONFIG_LOOKUP["Config File Lookup"]
        DRSYSCALL_LOOKUP["drsyscall Lookup"]
        UNKNOWN_ARGS["Type-blind Printing"]
    end
    
    CALL --> ENTRY
    ENTRY --> FILTER_CHECK
    FILTER_CHECK --> LOOKUP
    LOOKUP --> PRINT_NAME
    PRINT_NAME --> ARG_RESOLVE
    
    ARG_RESOLVE --> CONFIG_LOOKUP
    CONFIG_LOOKUP --> DRSYSCALL_LOOKUP
    DRSYSCALL_LOOKUP --> UNKNOWN_ARGS
    
    CONFIG_LOOKUP -.-> PRINT_NAME
    DRSYSCALL_LOOKUP -.-> PRINT_NAME
    UNKNOWN_ARGS -.-> PRINT_NAME
```

Sources: [drltrace/drltrace.cpp:237-312](), [drltrace/drltrace.cpp:199-231](), [drltrace/drltrace.cpp:167-183]()

## Configuration System

### Configuration File Format

The configuration system supports custom function prototypes specified in pipe-separated format:

```
return_type|function_name|arg1_type|arg2_type|...
```

Example configuration entries:
```
void|malloc|size_t
int|printf|char*|...
HANDLE|CreateFile|char*|DWORD|DWORD|HANDLE|DWORD
```

### Type System

The configuration parser in `drltrace_libcalls.cpp` implements a cross-platform type system:

| Type Category | Windows Types | Linux Types | drsys_type_t |
|---------------|---------------|-------------|--------------|
| Integer Types | `INT`, `DWORD`, `UINT` | `int`, `long` | `DRSYS_TYPE_SIGNED_INT` |
| Handle Types | `HANDLE`, `HKEY`, `HDC` | N/A | `DRSYS_TYPE_HANDLE` |
| String Types | `char*`, `wchar_t*` | `char*` | `DRSYS_TYPE_CSTRING` |
| Size Types | `SIZE_T` | `size_t` | `DRSYS_TYPE_SIZE_T` |

The type parsing supports parameter direction annotations (`__in`, `__out`, `__inout`) and pointer dereferencing indicators (`*`).

Sources: [drltrace/drltrace_libcalls.cpp:99-234](), [drltrace/drltrace_libcalls.cpp:251-302]()

### Configuration Hashtable

Function prototypes are stored in a hashtable for efficient lookup during tracing:

```mermaid
graph TD
    subgraph "Configuration Processing"
        FILE["Config File"]
        PARSE["parse_config"]
        SPLIT["split by lines"]
        PARSE_LINE["parse_line"]
    end
    
    subgraph "Type Processing"
        SPLIT_TOKENS["split by '|'"]
        PARSE_TYPE["config_parse_type"]
        CREATE_ARG["drsys_arg_t creation"]
    end
    
    subgraph "Storage"
        HASHTABLE["libcalls_table"]
        VECTOR["std::vector<drsys_arg_t*>"]
        INSERT["libcalls_hashtable_insert"]
    end
    
    FILE --> PARSE
    PARSE --> SPLIT
    SPLIT --> PARSE_LINE
    PARSE_LINE --> SPLIT_TOKENS
    SPLIT_TOKENS --> PARSE_TYPE
    PARSE_TYPE --> CREATE_ARG
    CREATE_ARG --> VECTOR
    VECTOR --> INSERT
    INSERT --> HASHTABLE
```

Sources: [drltrace/drltrace_libcalls.cpp:304-367](), [drltrace/drltrace_libcalls.cpp:57-80](), [drltrace/drltrace_libcalls.cpp:75-79]()

## Output Format and Logging

### Output Structure

The tool generates structured output showing function calls with thread IDs, module information, and argument details:

```
~~<thread_id>~~ <module>!<function_name>
    arg 0: <value> (type=<type_name>, size=<size>)
    arg 1: <value> (type=<type_name>, size=<size>)
    [and return to module id:<id>, offset:<offset>]
```

### Logging Infrastructure

The logging system supports multiple output modes:

| Mode | Configuration | Implementation |
|------|---------------|----------------|
| File Output | `op_logdir` directory | `drx_open_unique_appid_file` |
| Console Output | `op_logdir` = "-" | Direct to `STDERR` |
| Per-Process Logs | Default behavior | Separate files per process ID |

The `open_log_file` function handles log file creation with proper permissions and unique naming for multi-process scenarios.

Sources: [drltrace/drltrace.cpp:391-410](), [drltrace/drltrace.cpp:413-419]()

## Command-Line Options

### Primary Options

The tool provides extensive configuration through command-line options defined in `drltrace_options.cpp`:

| Option | Scope | Default | Purpose |
|--------|-------|---------|---------|
| `-logdir` | ALL | "." | Output directory for log files |
| `-only_from_app` | CLIENT | false | Filter calls to only those from main application |
| `-follow_children` | FRONTEND | true | Trace child processes |
| `-num_max_args` | CLIENT | 6 | Maximum arguments to display |
| `-num_unknown_args` | CLIENT | 2 | Arguments to show for unknown functions |
| `-only_to_lib` | CLIENT | "" | Restrict tracing to specific library |
| `-config` | ALL | "" | Path to custom configuration file |
| `-use_config` | CLIENT | true | Enable configuration file usage |

### Option Processing

The option system implements a two-phase parsing approach:
1. **Frontend Phase**: Parses `DROPTION_SCOPE_FRONTEND` and `DROPTION_SCOPE_ALL` options
2. **Client Phase**: Receives filtered options through `op_ltracelib_ops` sweep mechanism

Sources: [drltrace/drltrace_options.cpp:47-124](), [drltrace/drltrace_frontend.cpp:317-321](), [drltrace/drltrace.cpp:450-453]()

## Build System

### CMake Configuration

The build system creates two primary targets:

```mermaid
graph TD
    subgraph "Source Files"
        DRLTRACE_CPP["drltrace.cpp"]
        LIBCALLS_CPP["drltrace_libcalls.cpp"]
        OPTIONS_CPP["drltrace_options.cpp"]
        FRONTEND_CPP["drltrace_frontend.cpp"]
    end
    
    subgraph "Build Targets"
        DRLTRACELIB["drltracelib (shared library)"]
        DRLTRACE_EXE["drltrace (executable)"]
        CONFIG["drltrace.config"]
    end
    
    subgraph "Dependencies"
        DR["DynamoRIO Extensions"]
        DRMGR["drmgr_static"]
        DRWRAP["drwrap_static"]
        DRSYSCALL["drmf_drsyscall_static"]
        DRCOVLIB["drcovlib_static"]
    end
    
    DRLTRACE_CPP --> DRLTRACELIB
    LIBCALLS_CPP --> DRLTRACELIB
    OPTIONS_CPP --> DRLTRACELIB
    OPTIONS_CPP --> DRLTRACE_EXE
    FRONTEND_CPP --> DRLTRACE_EXE
    
    DRMGR --> DRLTRACELIB
    DRWRAP --> DRLTRACELIB
    DRSYSCALL --> DRLTRACELIB
    DRCOVLIB --> DRLTRACELIB
    
    DR --> DRLTRACE_EXE
```

The build system handles platform-specific library naming and linking requirements, including special handling for Windows symbol resolution and Unix string function conflicts.

Sources: [drltrace/CMakeLists.txt:32-210](), [drltrace/CMakeLists.txt:50-93](), [drltrace/CMakeLists.txt:96-145]()

---

# Page: drstrace - System Call Tracer

# drstrace - System Call Tracer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drmemory/docs/tools.dox](drmemory/docs/tools.dox)
- [drstrace/CMakeLists.txt](drstrace/CMakeLists.txt)
- [drstrace/drstrace.c](drstrace/drstrace.c)
- [drstrace/drstrace_frontend.c](drstrace/drstrace_frontend.c)
- [drstrace/drstrace_unit_tests.c](drstrace/drstrace_unit_tests.c)

</details>



drstrace is a standalone system call tracing tool built on the Dr. Memory Framework (DRMF). It provides detailed monitoring and logging of system calls executed by target applications, with support for symbolic parameter information and structured data type formatting. Currently implemented for Windows, drstrace serves as both a debugging aid and a system behavior analysis tool.

This page covers drstrace's architecture, implementation, and usage. For information about the broader Dr. Memory Framework that drstrace builds upon, see [Extensions and Framework](#4). For the related library call tracer, see [drltrace - Library Call Tracer](#5.1).

## Architecture Overview

drstrace follows a client-server architecture where a frontend process configures and launches target applications with an injected client library that performs the actual system call interception.

```mermaid
flowchart TD
    subgraph "User Process"
        FE["drstrace Frontend<br/>(drstrace_frontend.c)"]
    end
    
    subgraph "Target Application Process"
        APP["Target Application"]
        CLIENT["drstrace Client Library<br/>(drstracelib)"]
        DR["DynamoRIO Runtime"]
    end
    
    subgraph "Dr. Memory Framework Extensions"
        DRSYSCALL["drsyscall Extension<br/>System Call Monitoring"]
        DRSYMS["drsyms Extension<br/>Symbol Resolution"]
    end
    
    subgraph "Output & Symbols"
        LOGFILES["Log Files<br/>(per process)"]
        SYMCACHE["Symbol Cache<br/>(WinTypes.pdb)"]
    end
    
    FE -->|"Configure & Inject"| DR
    DR -->|"Load"| CLIENT
    CLIENT -->|"Uses"| DRSYSCALL
    CLIENT -->|"Uses"| DRSYMS
    APP -->|"System Calls"| CLIENT
    CLIENT -->|"Intercept & Log"| LOGFILES
    DRSYMS -->|"Fetch/Cache"| SYMCACHE
```

**System Call Interception Flow**

```mermaid
sequenceDiagram
    participant App as "Target Application"
    participant Client as "drstrace Client"
    participant DRSys as "drsyscall Extension"
    participant Output as "Log Output"
    
    App->>Client: Execute system call
    Client->>DRSys: event_pre_syscall()
    DRSys->>Client: drsys_iterate_args()
    Client->>Client: print_arg() for each parameter
    Client->>Output: Write formatted syscall info
    App->>App: Execute actual syscall in kernel
    Client->>DRSys: event_post_syscall()
    DRSys->>Client: drsys_iterate_args() (return values)
    Client->>Client: print_arg() for output parameters
    Client->>Output: Write syscall results
```

Sources: [drstrace/drstrace.c:1-777](), [drstrace/drstrace_frontend.c:1-771](), [drstrace/CMakeLists.txt:1-206]()

## Core Components

### Frontend Executable

The `drstrace` frontend executable handles user interaction, command-line parsing, and process injection setup.

| Component | File | Purpose |
|-----------|------|---------|
| Main Entry Point | [drstrace_frontend.c:237-770]() | `_tmain()` - command-line processing and injection |
| Option Parsing | [drstrace_frontend.c:325-422]() | Parse user options like `-logdir`, `-symcache_path` |
| Process Injection | [drstrace_frontend.c:670-761]() | Configure DynamoRIO and inject client library |
| Symbol Management | [drstrace_frontend.c:594-639]() | Set up symbol caching and fetch WinTypes.pdb |

Key data structures:
- `drstrace_options_t` - holds configuration options like log directory and symbol paths

Sources: [drstrace/drstrace_frontend.c:236-770](), [drstrace/CMakeLists.txt:131-157]()

### Client Library (drstracelib)

The client library gets injected into target processes and performs the actual system call interception and logging.

```mermaid
flowchart LR
    subgraph "drstracelib Components"
        INIT["dr_init()<br/>Initialization"]
        FILTER["event_filter_syscall()<br/>Syscall Filtering"]
        PRE["event_pre_syscall()<br/>Pre-call Handler"]
        POST["event_post_syscall()<br/>Post-call Handler"]
        PRINT["print_arg()<br/>Argument Formatting"]
        CONST["drstrace_named_consts.c<br/>Named Constants"]
    end
    
    INIT --> FILTER
    FILTER --> PRE
    PRE --> PRINT
    POST --> PRINT
    PRINT --> CONST
```

**Core Event Handlers:**

| Function | Location | Purpose |
|----------|----------|---------|
| `dr_init()` | [drstrace/drstrace.c:658-722]() | Initialize extensions, register callbacks |
| `event_filter_syscall()` | [drstrace/drstrace.c:570-573]() | Determine which syscalls to intercept |
| `event_pre_syscall()` | [drstrace/drstrace.c:512-541]() | Log syscall entry with input parameters |
| `event_post_syscall()` | [drstrace/drstrace.c:544-567]() | Log syscall exit with output parameters |
| `drsys_iter_arg_cb()` | [drstrace/drstrace.c:501-509]() | Callback to process each syscall argument |

Sources: [drstrace/drstrace.c:512-722](), [drstrace/CMakeLists.txt:28-83]()

### Argument Processing and Type Handling

drstrace provides sophisticated handling of system call arguments with type-aware formatting.

**Type Processing Pipeline:**

```mermaid
flowchart TD
    ARG["drsys_arg_t<br/>Syscall Argument"]
    
    SYMNAME{"Has enum_name?"}
    STRUCT{"Type >= DRSYS_TYPE_STRUCT?"}
    KNOWN{"Known compound type?"}
    SIMPLE["print_simple_value()"]
    
    ARG --> SYMNAME
    SYMNAME -->|Yes| STRUCT
    SYMNAME -->|No| SIMPLE
    STRUCT -->|Yes| KNOWN
    STRUCT -->|No| SIMPLE
    KNOWN -->|Yes| COMPOUND["print_known_compound_type()"]
    KNOWN -->|No| ENUM["drstrace_print_enum_const_name()"]
    
    COMPOUND --> OUTPUT["Formatted Output"]
    ENUM --> OUTPUT
    SIMPLE --> OUTPUT
```

**Supported Data Types:**

| Type Category | Handler Function | Examples |
|---------------|------------------|-----------|
| Simple Types | `print_simple_value()` | HANDLE, int, unsigned int, pointers |
| Named Constants | `drstrace_print_enum_const_name()` | FILE_ATTRIBUTE_*, REG_OPTION_* |
| Compound Types | `print_known_compound_type()` | UNICODE_STRING, OBJECT_ATTRIBUTES |
| Structures | `drstrace_print_info_class_struct()` | Complex kernel structures via symbols |

Sources: [drstrace/drstrace.c:111-498](), [drstrace/drstrace_named_consts.c]()

### Symbol Support and Type Resolution

drstrace leverages Windows debug symbols (WinTypes.pdb) to provide detailed type information for system call parameters.

**Symbol Resolution Flow:**

```mermaid
flowchart TD
    FETCH["Symbol Fetching<br/>(Frontend)"]
    CACHE["Local Symbol Cache<br/>(.pdb files)"]
    RESOLVE["Type Resolution<br/>(Client Library)"]
    
    FETCH --> CACHE
    CACHE --> RESOLVE
    
    subgraph "Symbol Operations"
        GETTYPE["drsym_get_type_by_name()"]
        EXPAND["drsym_expand_type()"]
        PRINT["print_structure()"]
    end
    
    RESOLVE --> GETTYPE
    GETTYPE --> EXPAND  
    EXPAND --> PRINT
```

**Symbol Management Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| Symbol Fetching | [drstrace_frontend.c:594-639]() | Download WinTypes.pdb from Microsoft Symbol Server |
| Symbol Caching | [drstrace_frontend.c:571-592]() | Manage local symbol cache directory |
| Type Resolution | [drstrace.c:386-426]() | `drstrace_print_info_class_struct()` |
| Structure Printing | [drstrace.c:284-360]() | `print_structure()` - recursive type formatting |

Sources: [drstrace/drstrace_frontend.c:571-639](), [drstrace/drstrace.c:284-426]()

## Usage and Configuration

### Command Line Interface

drstrace provides several configuration options for controlling logging behavior and symbol resolution:

| Option | Purpose | Default |
|--------|---------|---------|
| `--` | Separator before target application command | Required |
| `-logdir <dir>` | Directory for log files | Current directory (`.`) |
| `-symcache_path <path>` | Symbol cache location | Auto-determined |
| `-[no_]load_symbols` | Enable/disable network symbol fetching | Enabled |
| `-no_follow_children` | Trace only parent process | Traces all children |
| `-verbose <N>` | Verbosity level | 1 |

**Example Usage:**
```shell
# Basic usage - trace calc.exe
drstrace.exe -- calc.exe

# Custom log directory
drstrace.exe -logdir C:\Logs -- myapp.exe arg1 arg2

# Disable symbol fetching
drstrace.exe -no_load_symbols -- target.exe
```

Sources: [drstrace/drstrace_frontend.c:106-129](), [drmemory/docs/tools.dox:39-123]()

### Output Format

drstrace generates detailed logs with formatted system call information:

**Log File Structure:**
- **Filename Pattern:** `drstrace.<appname>.<pid>.<counter>.log`
- **Per-Process Logs:** Separate file for each traced process
- **Structured Format:** Pre-call and post-call information for each syscall

**Sample Output:**
```
NtOpenKeyEx
    arg 0: 0x001fcd0c (type=HANDLE*, size=0x4)
    arg 1: 0x109 (type=unsigned int, size=0x4)
    arg 2: len=0x18, root=0x3c, name=150/152 "SOFTWARE\Microsoft\...", att=0x40, sd=0x00000000, sqos=0x00000000 (type=OBJECT_ATTRIBUTES*, size=0x4)
    arg 3: REG_OPTION_RESERVED or REG_OPTION_NON_VOLATILE (type=named constant, value=0x0, size=0x4)
succeeded =>
    arg 0: 0x001fcd0c => 0x134 (type=HANDLE*, size=0x4)
    retval: 0x0 (type=NTSTATUS, size=0x4)
```

Sources: [drmemory/docs/tools.dox:58-87](), [drstrace/drstrace.c:576-591]()

## Implementation Details

### Named Constants Support

drstrace includes comprehensive support for Windows named constants to make syscall arguments more readable.

**Named Constants Architecture:**

```mermaid
flowchart LR
    TABLES["Named Constant Tables<br/>(drstrace_named_consts.c)"]
    HASHTABLE["Runtime Hashtable<br/>(nconsts_table)"]
    LOOKUP["Constant Lookup<br/>drstrace_print_enum_const_name()"]
    
    TABLES -->|"Load at startup"| HASHTABLE
    HASHTABLE --> LOOKUP
```

The system uses a hashtable populated at startup from static constant arrays, supporting both single constants and bitwise OR combinations.

Sources: [drstrace/drstrace.c:52-188](), [drstrace/drstrace.c:710-720]()

### Memory Management and Buffering

drstrace uses stack-allocated buffers for output formatting to minimize heap allocation overhead during system call interception.

**Buffering Strategy:**
- `OUTBUF_SIZE` (2048 bytes) stack buffers per syscall
- `FLUSH_BUFFER()` macro ensures output before syscall execution
- Separate buffers for pre-call and post-call processing

Sources: [drstrace/drstrace.c:54-70](), [drstrace/drstrace.c:538-566]()

## Platform Support and Limitations

### Current Platform Support
- **Windows:** Full support with symbol resolution
- **Linux:** Planned (marked as TODO in code)
- **MacOS:** Planned (marked as TODO in code)

### Known Limitations

| Limitation | Description | Impact |
|------------|-------------|---------|
| Tracing Window | Starts at executable entry point | Misses static library initialization syscalls |
| Windows Console | Output issues on XP/2000 | Use file output for complete logs |
| Symbol Dependency | Requires WinTypes.pdb for full type info | Network dependency on first run |
| Windows-Only | No Linux/Mac implementation yet | Platform-specific tool |

Sources: [drmemory/docs/tools.dox:104-123](), [drstrace/drstrace.c:29-31]()

## Unit Testing

drstrace includes comprehensive unit tests that validate argument processing, symbol fetching, and output formatting.

**Test Coverage:**
- System call argument formatting for various data types
- Symbol fetching and caching functionality  
- Named constant resolution
- Structure printing with complex types

**Key Test Functions:**
- `drstrace_unit_test_syscall_init()` / `drstrace_unit_test_syscall_exit()`
- `check_symbol_fetching()` - validates symbol download and caching
- `check_output()` - verifies formatted output matches expected results

Sources: [drstrace/drstrace_unit_tests.c:1-515](), [drstrace/CMakeLists.txt:161-192]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [drmemory/docs/release.dox](drmemory/docs/release.dox)
- [drmemory/docs/using.dox](drmemory/docs/using.dox)
- [drmemory/frontend.c](drmemory/frontend.c)
- [drsymcache/CMakeLists.txt](drsymcache/CMakeLists.txt)
- [drsyscall/CMakeLists.txt](drsyscall/CMakeLists.txt)
- [make/rccheck.cmake](make/rccheck.cmake)
- [make/resources.rc](make/resources.rc)
- [tools/verinfo.c](tools/verinfo.c)
- [umbra/CMakeLists.txt](umbra/CMakeLists.txt)

</details>



This document covers Dr. Memory's CMake-based build system, including platform configuration, dependency management, tool selection, and output generation. For information about the testing infrastructure that integrates with this build system, see [Testing Infrastructure](#7). For details about the standalone tools built by this system, see [Standalone Tools](#5).

## Overview

Dr. Memory uses CMake as its primary build system to support cross-platform compilation across Windows, Linux, macOS, and Android. The build system manages complex configurations including multiple architectures (x86, x64, ARM), different tools (Dr. Memory, Dr. Heapstat), and integration with the DynamoRIO platform.

```mermaid
graph TD
    subgraph "Build Configuration"
        CMAKE_MAIN["CMakeLists.txt<br/>Main Build Configuration"]
        POLICIES["make/policies.cmake<br/>Build Policies"]
        PLATFORM_DETECT["Platform Detection<br/>Windows/Linux/macOS/Android"]
        ARCH_DETECT["Architecture Detection<br/>x86/x64/ARM"]
    end
    
    subgraph "Tool Selection"
        TOOL_SELECT["Tool Selection Logic"]
        DRMEMORY_BUILD["Dr. Memory Build"]
        DRHEAPSTAT_BUILD["Dr. Heapstat Build"]
    end
    
    subgraph "Component Builds"
        FRONTEND["drmemory/frontend.c<br/>Frontend Executable"]
        DRSYSCALL_CMAKE["drsyscall/CMakeLists.txt<br/>System Call Extension"]
        UMBRA_CMAKE["umbra/CMakeLists.txt<br/>Shadow Memory Extension"]
        DRSYMCACHE_CMAKE["drsymcache/CMakeLists.txt<br/>Symbol Cache Extension"]
    end
    
    subgraph "DynamoRIO Integration"
        DR_CONFIG["DynamoRIO Configuration"]
        DR_LOCAL["Local DR Build"]
        DR_EXTERNAL["External DR Package"]
    end
    
    subgraph "Output Generation"
        BIN_OUTPUT["bin/ directory<br/>Executables"]
        LIB_OUTPUT["lib/ directory<br/>Libraries"]
        RESOURCES["resources.rc<br/>Version Information"]
    end
    
    CMAKE_MAIN --> POLICIES
    CMAKE_MAIN --> PLATFORM_DETECT
    CMAKE_MAIN --> ARCH_DETECT
    CMAKE_MAIN --> TOOL_SELECT
    
    TOOL_SELECT --> DRMEMORY_BUILD
    TOOL_SELECT --> DRHEAPSTAT_BUILD
    
    CMAKE_MAIN --> FRONTEND
    CMAKE_MAIN --> DRSYSCALL_CMAKE
    CMAKE_MAIN --> UMBRA_CMAKE
    CMAKE_MAIN --> DRSYMCACHE_CMAKE
    
    CMAKE_MAIN --> DR_CONFIG
    DR_CONFIG --> DR_LOCAL
    DR_CONFIG --> DR_EXTERNAL
    
    CMAKE_MAIN --> BIN_OUTPUT
    CMAKE_MAIN --> LIB_OUTPUT
    CMAKE_MAIN --> RESOURCES
```

**Build System Architecture Overview**

Sources: [CMakeLists.txt:1-1200](), [make/policies.cmake:1-50]()

## Platform and Architecture Configuration

The build system automatically detects the target platform and architecture, setting appropriate compilation flags and library dependencies for each environment.

### Platform Detection

```mermaid
graph TD
    subgraph "Platform Detection Logic"
        PLATFORM_CHECK["Platform Detection"]
        WINDOWS["WIN32<br/>Windows Platform"]
        LINUX["UNIX && !APPLE<br/>Linux Platform"]
        MACOS["APPLE<br/>macOS Platform"]
        ANDROID["CMAKE_SYSTEM_NAME=Android<br/>Android Platform"]
    end
    
    subgraph "Platform-Specific Configuration"
        WIN_CONFIG["Windows Configuration<br/>- Visual Studio flags<br/>- dbghelp.dll detection<br/>- DDK/WDK paths"]
        LINUX_CONFIG["Linux Configuration<br/>- GCC flags<br/>- libunwind detection<br/>- Visibility settings"]
        MAC_CONFIG["macOS Configuration<br/>- Clang flags<br/>- DWARF settings<br/>- dsymutil integration"]
        ANDROID_CONFIG["Android Configuration<br/>- NDK toolchain<br/>- Device copy support<br/>- SELinux handling"]
    end
    
    PLATFORM_CHECK --> WINDOWS
    PLATFORM_CHECK --> LINUX
    PLATFORM_CHECK --> MACOS
    PLATFORM_CHECK --> ANDROID
    
    WINDOWS --> WIN_CONFIG
    LINUX --> LINUX_CONFIG
    MACOS --> MAC_CONFIG
    ANDROID --> ANDROID_CONFIG
```

**Platform Configuration Flow**

The build system sets platform-specific defines and configurations:

- **Windows**: Configures Visual Studio compiler flags, locates debug libraries (`dbghelp.dll`, `symsrv.dll`), and sets up Windows-specific resource compilation
- **Linux**: Sets up GCC warning flags, libunwind detection, and position-independent code compilation
- **macOS**: Configures Clang-specific settings, DWARF debug format preferences, and `dsymutil` integration for debug symbols
- **Android**: Handles NDK cross-compilation, device deployment via ADB, and SELinux considerations

Sources: [CMakeLists.txt:70-76](), [CMakeLists.txt:484-670](), [CMakeLists.txt:302-482]()

### Architecture Configuration

```mermaid
graph TD
    subgraph "Architecture Detection"
        ARCH_CHECK["CMAKE_SYSTEM_PROCESSOR"]
        ARM_DETECT["arm* processors"]
        X86_DETECT["Other processors"]
    end
    
    subgraph "Architecture Settings"
        ARM_CONFIG["ARM Configuration<br/>SET(ARM 1)<br/>armv7-a flags<br/>NEON support"]
        X86_CONFIG["X86 Configuration<br/>SET(X86 1)<br/>32/64-bit detection"]
        BITNESS["CMAKE_SIZEOF_DATA_PTR<br/>Pointer size detection"]
        X64_SET["X64=ON, LIB_ARCH=lib64<br/>BIN_ARCH=bin64"]
        X32_SET["X64=OFF, LIB_ARCH=lib32<br/>BIN_ARCH=bin"]
    end
    
    ARCH_CHECK --> ARM_DETECT
    ARCH_CHECK --> X86_DETECT
    
    ARM_DETECT --> ARM_CONFIG
    X86_DETECT --> X86_CONFIG
    X86_CONFIG --> BITNESS
    BITNESS --> X64_SET
    BITNESS --> X32_SET
```

**Architecture-Specific Build Configuration**

Sources: [CMakeLists.txt:99-105](), [CMakeLists.txt:262-271](), [CMakeLists.txt:330-345]()

## Tool Selection and Configuration

The build system supports building different memory debugging tools from the same codebase through CMake options.

### Tool Selection Logic

```mermaid
graph TD
    subgraph "Tool Selection"
        TOOL_OPTION["TOOL_DR_HEAPSTAT option"]
        DRMEMORY_PATH["Dr. Memory Path<br/>toolname=drmemory<br/>TOOL_DR_MEMORY=ON"]
        DRHEAPSTAT_PATH["Dr. Heapstat Path<br/>toolname=drheapstat<br/>TOOL_DR_HEAPSTAT=ON"]
    end
    
    subgraph "Tool-Specific Configuration"
        DRMEM_DEFINES["Dr. Memory Defines<br/>-DTOOL_DR_MEMORY<br/>toolname_cap='Dr. Memory'"]
        DRHEAP_DEFINES["Dr. Heapstat Defines<br/>-DTOOL_DR_HEAPSTAT<br/>-DUSE_MD5 (optional)<br/>toolname_cap='Dr. Heapstat'"]
    end
    
    subgraph "Common Configuration"
        SHARED_SETTINGS["Shared Settings<br/>Version numbers<br/>Build directories<br/>Common defines"]
    end
    
    TOOL_OPTION --> DRMEMORY_PATH
    TOOL_OPTION --> DRHEAPSTAT_PATH
    
    DRMEMORY_PATH --> DRMEM_DEFINES
    DRHEAPSTAT_PATH --> DRHEAP_DEFINES
    
    DRMEM_DEFINES --> SHARED_SETTINGS
    DRHEAP_DEFINES --> SHARED_SETTINGS
```

**Tool Configuration Variables**

The build system uses these key variables for tool selection:
- `toolname`: Base name used for executables and directories
- `toolname_cap`: Capitalized tool name for display
- `TOOL_DR_MEMORY`/`TOOL_DR_HEAPSTAT`: Preprocessor defines for conditional compilation

Sources: [CMakeLists.txt:134-154](), [CMakeLists.txt:117-126]()

## Version Management

Dr. Memory uses a sophisticated version numbering system that incorporates source control information for unique build identification.

```mermaid
graph TD
    subgraph "Version Source Detection"
        VCS_CHECK["Version Control Check"]
        SVN_PATH["SVN Repository<br/>.svn directory"]
        GIT_PATH["Git Repository<br/>.git directory"]
        FALLBACK["No VCS<br/>Default timestamp"]
    end
    
    subgraph "Version Number Generation"
        SVN_REV["SVN Revision<br/>svn info command"]
        GIT_TIMESTAMP["Git Timestamp<br/>git log -n 1 --format=%ct"]
        DATE_FALLBACK["System Date<br/>date +%s command"]
        DAYCOUNT_CALC["Daycount Calculation<br/>timestamp / (60*60*24)"]
    end
    
    subgraph "Version Assembly"
        PATCH_LEVEL["VERSION_NUMBER_PATCHLEVEL"]
        FULL_VERSION["TOOL_VERSION_NUMBER<br/>2.6.{patchlevel}"]
        BUILD_NUMBER["TOOL_BUILD_NUMBER<br/>Formula from version"]
        VERSION_DEFINES["Version Defines<br/>-DVERSION_NUMBER<br/>-DVERSION_STRING<br/>-DBUILD_NUMBER"]
    end
    
    VCS_CHECK --> SVN_PATH
    VCS_CHECK --> GIT_PATH
    VCS_CHECK --> FALLBACK
    
    SVN_PATH --> SVN_REV
    GIT_PATH --> GIT_TIMESTAMP
    FALLBACK --> DATE_FALLBACK
    
    GIT_TIMESTAMP --> DAYCOUNT_CALC
    DATE_FALLBACK --> DAYCOUNT_CALC
    
    SVN_REV --> PATCH_LEVEL
    DAYCOUNT_CALC --> PATCH_LEVEL
    
    PATCH_LEVEL --> FULL_VERSION
    FULL_VERSION --> BUILD_NUMBER
    BUILD_NUMBER --> VERSION_DEFINES
```

**Version Number Calculation**

For Git repositories, the build system calculates a day count from the most recent commit timestamp to create a monotonically increasing version number that remains stable for the same commit across different build environments.

Sources: [CMakeLists.txt:156-253]()

## DynamoRIO Integration

Dr. Memory builds on top of DynamoRIO, and the build system handles both local DynamoRIO builds and external DynamoRIO installations.

### DynamoRIO Configuration

```mermaid
graph TD
    subgraph "DynamoRIO Detection"
        DR_DIR_CHECK["DynamoRIO_DIR variable"]
        USER_SPECIFIED["User-specified Path<br/>External DynamoRIO"]
        LOCAL_BUILD["Local Build Path<br/>Git submodule"]
    end
    
    subgraph "External DynamoRIO"
        DR_FIND["find_package(DynamoRIO)"]
        VERSION_CHECK["Version validation<br/>DynamoRIO_VERSION_REQUIRED"]
        CONFIG_IMPORT["Import DynamoRIOConfig.cmake"]
    end
    
    subgraph "Local DynamoRIO Build"
        SUBMODULE["Git Submodule<br/>dynamorio/"]
        DR_OPTIONS["DynamoRIO Build Options<br/>BUILD_DOCS=OFF<br/>BUILD_SAMPLES=OFF"]
        INSTALL_CONFIG["Installation Configuration<br/>DO_DR_INSTALL=OFF<br/>DO_DR_INSTALL_TARGETS=ON"]
    end
    
    subgraph "Common Configuration"
        DR_FLAGS["DynamoRIO Flags<br/>-disable_traces<br/>-bb_single_restore_prefix<br/>-max_bb_instrs 256"]
        CLIENT_CONFIG["Client Configuration<br/>configure_DynamoRIO_client()"]
    end
    
    DR_DIR_CHECK --> USER_SPECIFIED
    DR_DIR_CHECK --> LOCAL_BUILD
    
    USER_SPECIFIED --> DR_FIND
    DR_FIND --> VERSION_CHECK
    VERSION_CHECK --> CONFIG_IMPORT
    
    LOCAL_BUILD --> SUBMODULE
    SUBMODULE --> DR_OPTIONS
    DR_OPTIONS --> INSTALL_CONFIG
    
    CONFIG_IMPORT --> CLIENT_CONFIG
    INSTALL_CONFIG --> CLIENT_CONFIG
    CLIENT_CONFIG --> DR_FLAGS
```

**DynamoRIO Build Integration**

The build system automatically configures DynamoRIO with optimal settings for Dr. Memory, including disabling traces for better shadow memory performance and setting appropriate instrumentation limits.

Sources: [CMakeLists.txt:816-948](), [CMakeLists.txt:108-116]()

## Component Build System

Dr. Memory's modular architecture is reflected in its component-based build system, where each major component has its own CMakeLists.txt file.

### Component Configuration Pattern

```mermaid
graph TD
    subgraph "Component Build Pattern"
        COMPONENT_CMAKE["Component CMakeLists.txt"]
        MACRO_CONFIG["configure_{component}_target<br/>Common configuration"]
        MACRO_EXPORT["export_{component}_target<br/>Export configuration"]
        
        SHARED_LIB["Shared Library Target<br/>Public API export"]
        STATIC_LIB["Static Library Target<br/>Side-by-side static"]
        INTERNAL_LIB["Internal Library Target<br/>Debug infrastructure"]
    end
    
    subgraph "Configuration Steps"
        PIC_FLAGS["Position Independent Code<br/>-fPIC on Unix"]
        DEFINES_CONFIG["Preprocessor Defines<br/>DEFINES_NO_D"]
        DR_EXTENSIONS["DynamoRIO Extensions<br/>drmgr, drcontainers, drsyms"]
        EXPORT_SETUP["Export Target Setup<br/>INTERFACE_LINK_LIBRARIES"]
    end
    
    COMPONENT_CMAKE --> MACRO_CONFIG
    COMPONENT_CMAKE --> MACRO_EXPORT
    
    MACRO_CONFIG --> SHARED_LIB
    MACRO_CONFIG --> STATIC_LIB
    MACRO_CONFIG --> INTERNAL_LIB
    
    MACRO_CONFIG --> PIC_FLAGS
    MACRO_CONFIG --> DEFINES_CONFIG
    MACRO_CONFIG --> DR_EXTENSIONS
    MACRO_EXPORT --> EXPORT_SETUP
```

**Component Build Examples**

Each Dr. Memory Framework (DRMF) component follows this pattern:

- **drsyscall**: System call monitoring framework with Windows-specific syscall tables
- **umbra**: Shadow memory framework with architecture-specific implementations
- **drsymcache**: Symbol caching for performance optimization

Sources: [drsyscall/CMakeLists.txt:86-115](), [umbra/CMakeLists.txt:53-78](), [drsymcache/CMakeLists.txt:49-77]()

## Resource and Metadata Management

The build system handles Windows resource compilation and version information embedding across all built binaries.

### Resource Compilation System

```mermaid
graph TD
    subgraph "Resource Configuration"
        RESOURCE_RC["make/resources.rc<br/>Common resource template"]
        RC_DEFINES["RC_IS_* Defines<br/>Binary-specific configuration"]
        VERSION_VARS["Version Variables<br/>VERSION_STRING<br/>VERSION_COMMAS<br/>BUILD_NUMBER"]
    end
    
    subgraph "Binary-Specific Resources"
        FRONTEND_RC["RC_IS_FRONTEND<br/>drmemory.exe"]
        TOOLLIB_RC["RC_IS_TOOLLIB<br/>drmemorylib.dll"]
        DRSYSCALL_RC["RC_IS_DRSYSCALL<br/>drsyscall.dll"]
        UMBRA_RC["RC_IS_UMBRA<br/>umbra.dll"]
    end
    
    subgraph "Resource Content"
        FILE_VERSION["File Version Info<br/>FILEVERSION/PRODUCTVERSION"]
        FILE_DESC["File Description<br/>Tool-specific descriptions"]
        COMPANY_INFO["Company Information<br/>Copyright notices"]
    end
    
    subgraph "Validation"
        VERINFO_TOOL["tools/verinfo.c<br/>Version validation utility"]
        RCCHECK_CMAKE["make/rccheck.cmake<br/>Resource verification"]
    end
    
    RESOURCE_RC --> RC_DEFINES
    RC_DEFINES --> FRONTEND_RC
    RC_DEFINES --> TOOLLIB_RC
    RC_DEFINES --> DRSYSCALL_RC
    RC_DEFINES --> UMBRA_RC
    
    VERSION_VARS --> FILE_VERSION
    RC_DEFINES --> FILE_DESC
    FILE_VERSION --> COMPANY_INFO
    
    COMPANY_INFO --> VERINFO_TOOL
    VERINFO_TOOL --> RCCHECK_CMAKE
```

**Resource Management Process**

The build system uses a single resource template that generates appropriate version information for each binary based on preprocessor defines. This ensures consistent versioning across all Dr. Memory components.

Sources: [make/resources.rc:1-209](), [tools/verinfo.c:30-76](), [make/rccheck.cmake:25-54]()

## Build Output Structure

The build system organizes outputs in a standardized directory structure that matches the installation layout.

### Output Directory Organization

| Directory | Content | Purpose |
|-----------|---------|---------|
| `bin/` or `bin64/` | Frontend executables | Primary user-facing tools |
| `bin/{debug,release}/` | Debug/release libraries | Tool implementation libraries |
| `drmf/` | Framework libraries | Reusable DRMF components |
| `dynamorio/` | DynamoRIO binaries | Core instrumentation platform |
| `docs/` | Generated documentation | HTML API documentation |
| `logs/` | Runtime logs | Default log output directory |

The build system configures output directories based on architecture and build type:

```cmake
set(CMAKE_LIBRARY_OUTPUT_DIRECTORY "${PROJECT_BINARY_DIR}/${BUILD_LIB}")
set(CMAKE_ARCHIVE_OUTPUT_DIRECTORY "${CMAKE_LIBRARY_OUTPUT_DIRECTORY}")
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY "${PROJECT_BINARY_DIR}/${BUILD_BIN}")
```

Sources: [CMakeLists.txt:697-726](), [CMakeLists.txt:672-710]()

## Compiler Configuration

The build system applies comprehensive compiler configuration to ensure optimal performance and compatibility across platforms.

### Cross-Platform Compiler Settings

```mermaid
graph TD
    subgraph "Unix Compiler Configuration"
        UNIX_FLAGS["Base Flags<br/>-Wall -Werror<br/>-Wno-strict-aliasing"]
        GCC_SPECIFIC["GCC-Specific<br/>-Wno-format-truncation<br/>-Wno-string-compare"]
        VISIBILITY["Symbol Visibility<br/>-fvisibility=internal/hidden"]
        CXX_STD["C++ Standard<br/>-std=c++11"]
    end
    
    subgraph "Windows Compiler Configuration"
        MSVC_FLAGS["Base Flags<br/>/W2 /WX /GS-<br/>/MP (parallel build)"]
        RUNTIME_CHECKS["Runtime Check Removal<br/>/GZ removal<br/>/EHsc exception handling"]
        OPTIMIZATION["Optimization<br/>/Ob2 (full inlining)<br/>/Oy- (frame pointers)"]
        FS_FLAG["File System<br/>/FS (VS2013+)"]
    end
    
    subgraph "Architecture-Specific"
        ARM_FLAGS["ARM Flags<br/>-mthumb -march=armv7-a<br/>-mfloat-abi=softfp"]
        X86_FLAGS["x86 Flags<br/>Standard x86/x64 settings"]
        MACOS_FLAGS["macOS Flags<br/>-mmacosx-version-min=10.9<br/>-gdwarf-4"]
    end
    
    UNIX_FLAGS --> GCC_SPECIFIC
    GCC_SPECIFIC --> VISIBILITY
    VISIBILITY --> CXX_STD
    
    MSVC_FLAGS --> RUNTIME_CHECKS
    RUNTIME_CHECKS --> OPTIMIZATION
    OPTIMIZATION --> FS_FLAG
    
    CXX_STD --> ARM_FLAGS
    FS_FLAG --> ARM_FLAGS
    ARM_FLAGS --> X86_FLAGS
    X86_FLAGS --> MACOS_FLAGS
```

**Compiler Optimization Strategy**

The build system applies different optimization strategies based on build type:
- **Debug builds**: Enable statistics and debugging features with `-DDEBUG -DSTATISTICS`
- **Release builds**: Use `RelWithDebInfo` to maintain debug symbols while optimizing performance
- **Platform-specific**: Apply platform-appropriate optimization flags and security features

Sources: [CMakeLists.txt:273-283](), [CMakeLists.txt:302-359](), [CMakeLists.txt:359-418]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.cmake](package.cmake)
- [tests/cs2bug.cpp](tests/cs2bug.cpp)
- [tests/cs2bug.light.out](tests/cs2bug.light.out)
- [tests/cs2bug.light.res](tests/cs2bug.light.res)
- [tests/cs2bug.out](tests/cs2bug.out)
- [tests/cs2bug.res](tests/cs2bug.res)
- [tests/cs2bug.wrap.out](tests/cs2bug.wrap.out)
- [tests/cs2bug.wrap.res](tests/cs2bug.wrap.res)
- [tests/cs2bugMTd.out](tests/cs2bugMTd.out)
- [tests/cs2bugMTd.res](tests/cs2bugMTd.res)
- [tests/reachable.out](tests/reachable.out)
- [tests/reachable.res](tests/reachable.res)
- [tests/runsuite.cmake](tests/runsuite.cmake)
- [tests/runsuite_wrapper.pl](tests/runsuite_wrapper.pl)
- [tests/runtest.cmake](tests/runtest.cmake)

</details>



Dr. Memory employs a comprehensive testing system that validates memory debugging functionality across multiple platforms, build configurations, and execution modes. This infrastructure orchestrates test execution, validates results against expected patterns, and integrates with continuous integration systems to ensure code quality and functionality.

For information about individual test framework mechanics, see [Test Framework](#7.1). For details about complete test suite orchestration, see [Test Suite Orchestration](#7.2). For continuous integration workflows, see [Continuous Integration](#7.4).

## Testing Architecture Overview

The Dr. Memory testing infrastructure operates through a multi-layered architecture that separates individual test execution from suite orchestration and packaging validation.

```mermaid
graph TB
    subgraph "Test Orchestration Layer"
        RUNSUITE[runsuite.cmake<br/>"Test Suite Controller"]
        WRAPPER[runsuite_wrapper.pl<br/>"CI Integration Layer"]
        PACKAGE[package.cmake<br/>"Release Testing"]
    end
    
    subgraph "Test Execution Layer"
        RUNTEST[runtest.cmake<br/>"Individual Test Runner"]
        TESTBUILD[testbuild_ex<br/>"Build Configuration"]
    end
    
    subgraph "Test Validation Layer"
        OUTPAT[".out files<br/>Expected stdout/stderr"]
        RESPAT[".res files<br/>Expected results"]
        PATTERNS["Pattern Matching Engine<br/>remove_up_to_and_including_line()"]
    end
    
    subgraph "Test Assets"
        TESTCPP["Test Source Files<br/>cs2bug.cpp, registers.c"]
        SUPPFILES["Suppression Files<br/>Error Filtering"]
        LOGFILES["Log Files<br/>DrMemory output"]
    end
    
    WRAPPER --> RUNSUITE
    RUNSUITE --> TESTBUILD
    TESTBUILD --> RUNTEST
    RUNTEST --> PATTERNS
    PATTERNS --> OUTPAT
    PATTERNS --> RESPAT
    RUNTEST --> TESTCPP
    RUNTEST --> LOGFILES
    RUNSUITE --> PACKAGE
```

**Test Orchestration Layer**
- `runsuite.cmake` coordinates multiple build configurations and test runs
- `runsuite_wrapper.pl` provides CI system integration and result parsing
- `package.cmake` validates packaging and release builds

**Test Execution Layer** 
- `runtest.cmake` executes individual tests with timeout and validation
- `testbuild_ex()` function manages build configuration variants

**Test Validation Layer**
- Pattern matching engine compares actual vs expected output
- Conditional pattern support for platform-specific variations
- Results file analysis for memory error detection validation

Sources: [tests/runsuite.cmake:1-429](), [tests/runtest.cmake:1-725](), [tests/runsuite_wrapper.pl:1-329](), [package.cmake:1-267]()

## Test Execution Framework

The `runtest.cmake` script provides the core test execution framework, handling individual test runs with comprehensive validation and error reporting.

### Test Execution Parameters

The test runner accepts multiple configuration parameters that control test behavior:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `cmd` | Command to execute with space encoding | `drmemory@@-logdir@@/tmp@target.exe` |
| `outpat` | Expected stdout/stderr patterns file | `cs2bug.out` |
| `respat` | Expected results file patterns | `cs2bug.res` |
| `resmark` | Prefix marking results file paths | `Results saved to ` |
| `nudge` | Command for nudge testing | Perl script for process signaling |
| `exit_code` | Expected exit code or "ANY" | `0` or `ANY` |
| `timeout` | Test timeout in seconds | `120` |

### Pattern Matching Engine

The framework implements sophisticated pattern matching to validate test output against expected results:

```mermaid
graph TD
    INPUT[cmd_err<br/>"Test Output"]
    PREPROCESS[["Preprocessing:<br/>- Remove platform paths<br/>- Normalize brackets<br/>- Strip trailing spaces"]]
    CONDITIONAL[["Conditional Processing:<br/>- %if WINDOWS/%if UNIX<br/>- %if X64/%if X32<br/>- Platform version checks"]]
    PATTERNS[["Pattern Matching:<br/>- Sequential line matching<br/>- %ANYLINE alternatives<br/>- %OPTIONAL sections"]]
    VALIDATION[["Validation Functions:<br/>- remove_up_to_and_including_line()<br/>- strip_trailing_newline_regex()"]]
    RESULT[["Test Result:<br/>PASS/FAIL with diagnostics"]]
    
    INPUT --> PREPROCESS
    PREPROCESS --> CONDITIONAL 
    CONDITIONAL --> PATTERNS
    PATTERNS --> VALIDATION
    VALIDATION --> RESULT
```

**Conditional Pattern Support**
- `%if WINDOWS` / `%if UNIX` for platform-specific expectations
- `%if X64` / `%if X32` for architecture-specific patterns  
- `%OPTIONAL` / `%ENDOPTIONAL` for variability across compiler versions
- `%ANYLINE` / `%ENDANYLINE` for alternative acceptable outputs

**Pattern Processing Functions**
- [`remove_up_to_and_including_line()`](tests/runtest.cmake:409-422) ensures ordered pattern matching
- [`strip_trailing_newline_regex()`](tests/runtest.cmake:425-429) normalizes line endings
- Regex character escaping converts literals to safe patterns

Sources: [tests/runtest.cmake:22-51](), [tests/runtest.cmake:324-403](), [tests/runtest.cmake:409-429]()

### Nudge Testing Support

The framework provides specialized support for testing background processes through nudge mechanisms:

```mermaid
sequenceDiagram
    participant T as "Test Runner"
    participant BG as "Background Process" 
    participant N as "Nudge Script"
    participant F as "Output File"
    
    T->>BG: Execute run_app_in_bg
    BG->>F: Write "starting" marker
    T->>T: Wait for startup confirmation
    T->>N: Execute nudge command (twice)
    N->>BG: Send nudge signal
    BG->>F: Write summary output
    T->>T: Wait for completion markers
    T->>BG: Kill process (DRkill.exe/pkill)
    T->>F: Read final output for validation
```

**Nudge Test Process**
- Background process execution via `run_app_in_bg`
- Startup synchronization through output file monitoring
- Dual nudge execution to test accumulation behavior
- Platform-specific process termination (`DRkill.exe` on Windows, `pkill` on Unix)
- Timeout handling with configurable limits (`TIMEOUT_SHORT`, `TIMEOUT_APP`)

Sources: [tests/runtest.cmake:146-297]()

## Build Configuration Matrix

The testing infrastructure validates Dr. Memory across an extensive matrix of build configurations and target platforms:

### Primary Build Configurations

```mermaid
graph TD
    subgraph "Build Types"
        DEBUG["Debug Builds<br/>CMAKE_BUILD_TYPE=Debug"]
        RELEASE["Release Builds<br/>CMAKE_BUILD_TYPE=Release"] 
    end
    
    subgraph "Architectures"
        X86_32["32-bit x86<br/>testbuild_ex(..., OFF, ...)"]
        X86_64["64-bit x86<br/>testbuild_ex(..., ON, ...)"]
    end
    
    subgraph "Tools"
        DRMEMORY["Dr. Memory<br/>TOOL_DR_MEMORY:BOOL=ON"]
        DRHEAPSTAT["Dr. Heapstat<br/>TOOL_DR_HEAPSTAT:BOOL=ON"]
    end
    
    subgraph "Cross-Platform Targets"
        ARM32["ARM Linux<br/>toolchain-arm32.cmake"]
        ANDROID["Android<br/>toolchain-android-gcc.cmake"]
        VMKERNEL["VMkernel<br/>VMKERNEL:BOOL=ON"]
    end
    
    DEBUG --> X86_32
    DEBUG --> X86_64
    RELEASE --> X86_32  
    RELEASE --> X86_64
    
    X86_32 --> DRMEMORY
    X86_32 --> DRHEAPSTAT
    X86_64 --> DRMEMORY
    X86_64 --> DRHEAPSTAT
    
    DRMEMORY --> ARM32
    DRMEMORY --> ANDROID
    DRMEMORY --> VMKERNEL
```

**Standard Configuration Matrix**
- Debug and Release builds for both 32-bit and 64-bit architectures
- Tool-specific builds (Dr. Memory vs Dr. Heapstat) 
- Platform exclusions (Dr. Heapstat not supported on ARM/Mac)

**Cross-Compilation Support**
- ARM Linux cross-compilation using `CMAKE_TOOLCHAIN_FILE`
- Android testing with `adb` device integration
- VMkernel builds for ESXi environments

Sources: [tests/runsuite.cmake:225-305](), [tests/runsuite.cmake:307-393]()

## Pre-Commit Quality Gates

The test suite implements automated source code quality checks as part of the pre-commit validation process:

### Source Code Validation

The `runsuite.cmake` script performs comprehensive source file analysis before executing functional tests:

| Check Type | Pattern | Purpose |
|------------|---------|---------|
| NOTIFY Macro Usage | `NOTIFY[^(\n]*\\([^)]*\\\\n` | Enforce NL macro over `\n` |
| Development Markers | `NOCHECKIN` | Prevent accidental commits |
| Trailing Whitespace | ` \n` | Code formatting consistency |
| Line Endings | `\r\n` via Perl | Prevent DOS line endings |

**File Filtering Logic**
- Excludes `dynamorio/`, `.git/`, `.svn/`, `third_party/` directories
- Skips binary files (`.png`) and temporary files (`~`)
- Processes all source files for consistent formatting

**Error Reporting**
- `FATAL_ERROR` with context for formatting violations
- Detailed pattern matching with surrounding context
- Integration with CI systems for automated enforcement

Sources: [tests/runsuite.cmake:155-212]()

## Cross-Platform Testing Strategy

Dr. Memory's testing infrastructure addresses platform-specific variations through conditional test patterns and CI integration:

### Platform-Specific Test Variations

Test result files use conditional patterns to handle platform differences:

```bash
# Example from cs2bug.res
%if WINDOWS
~~Dr.M~~       9 unique,    12 total invalid heap argument(s)
%endif
%if UNIX  
~~Dr.M~~      11 unique,    12 total invalid heap argument(s)
%endif
```

**Conditional Pattern Types**
- Operating system: `%if WINDOWS`, `%if UNIX`, `%if MACOS`
- Architecture: `%if X64`, `%if X32`
- Compiler variations: `%OPTIONAL` blocks for version-specific behavior
- Build configuration: Debug vs Release pattern differences

### CI Integration and Failure Handling

The `runsuite_wrapper.pl` script provides sophisticated CI integration with platform-specific failure tolerance:

```mermaid
graph TD
    WRAPPER[runsuite_wrapper.pl<br/>"CI Entry Point"]
    PARSE[["Result Parsing:<br/>- Extract test failures<br/>- Count error types<br/>- Identify flaky tests"]]
    IGNORE[["Platform Ignore Lists:<br/>- Windows: cs2bug, winthreads<br/>- Linux: pcache-use, fuzz_threads<br/>- Mac: malloc issues"]]
    REPORT[["Failure Classification:<br/>- Real failures → exit code<br/>- Ignored failures → warnings<br/>- Flaky tests → no impact"]]
    
    WRAPPER --> PARSE
    PARSE --> IGNORE
    IGNORE --> REPORT
```

**Platform-Specific Ignore Lists**
- Windows: Known issues with threading tests, GDI operations
- Linux: Performance cache issues, thread synchronization  
- Mac: Limited platform support with basic test subset

**CI Target Handling**
- Package builds disable test execution to prevent deployment issues
- Travis clang builds skip tests due to known compiler issues
- Flaky test identification through `_FLAKY` suffix convention

Sources: [tests/runsuite_wrapper.pl:172-276](), [tests/cs2bug.res:22-133]()

---

# Page: Test Framework

# Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/cs2bug.cpp](tests/cs2bug.cpp)
- [tests/cs2bug.light.out](tests/cs2bug.light.out)
- [tests/cs2bug.light.res](tests/cs2bug.light.res)
- [tests/cs2bug.out](tests/cs2bug.out)
- [tests/cs2bug.res](tests/cs2bug.res)
- [tests/cs2bug.wrap.out](tests/cs2bug.wrap.out)
- [tests/cs2bug.wrap.res](tests/cs2bug.wrap.res)
- [tests/cs2bugMTd.out](tests/cs2bugMTd.out)
- [tests/cs2bugMTd.res](tests/cs2bugMTd.res)
- [tests/reachable.out](tests/reachable.out)
- [tests/reachable.res](tests/reachable.res)
- [tests/runtest.cmake](tests/runtest.cmake)

</details>



The Dr. Memory Test Framework provides a comprehensive system for executing and validating individual tests against Dr. Memory's memory debugging capabilities. This framework is responsible for running test applications, capturing their output, and comparing results against expected patterns to ensure Dr. Memory correctly detects memory errors.

For information about test suite orchestration and continuous integration, see [Test Suite Orchestration](#7.2). For details about specific register and memory tests, see [Register and Memory Tests](#7.3).

## Overview

The test framework is built around the `runtest.cmake` script, which serves as the core test execution engine. This CMake-based framework runs individual test applications under Dr. Memory, captures both standard output and Dr. Memory's results files, and validates the output against expected patterns stored in template files.

The framework supports multiple test modes, platform-specific behaviors, conditional pattern matching, and various Dr. Memory tools including Dr. Memory itself and Dr. Heapstat.

## Test Execution Architecture

```mermaid
flowchart TD
    subgraph "Test Input"
        APP["Test Application<br/>(e.g., cs2bug.cpp)"]
        OUTPAT["Expected Output Patterns<br/>(.out files)"]
        RESPAT["Expected Results Patterns<br/>(.res files)"]
        CMD["Test Command<br/>(with Dr. Memory options)"]
    end
    
    subgraph "runtest.cmake"
        RUNTEST["runtest.cmake<br/>Main Test Engine"]
        PARAMPROC["Parameter Processing<br/>Environment Setup"]
        CMDEXEC["Command Execution<br/>Timeout Handling"]
        PATPROC["Pattern Processing<br/>Conditional Logic"]
    end
    
    subgraph "Test Execution"
        DRMEM["Dr. Memory Tool<br/>(drmemory/drheapstat)"]
        TESTAPP["Running Test App<br/>Under Instrumentation"]
        NUDGE["Nudge Operations<br/>(Background Tests)"]
    end
    
    subgraph "Output Capture"
        STDOUT["Standard Output<br/>Error Summaries"]
        STDERR["Standard Error<br/>Dr. Memory Messages"]
        RESFILE["Results File<br/>Detailed Error Reports"]
    end
    
    subgraph "Validation"
        OUTMATCH["Output Pattern Matching<br/>Line-by-line Comparison"]
        RESMATCH["Results Pattern Matching<br/>Error Report Validation"]
        CONDEVAL["Conditional Evaluation<br/>Platform-specific Logic"]
    end
    
    APP --> RUNTEST
    OUTPAT --> RUNTEST
    RESPAT --> RUNTEST
    CMD --> RUNTEST
    
    RUNTEST --> PARAMPROC
    PARAMPROC --> CMDEXEC
    CMDEXEC --> PATPROC
    
    CMDEXEC --> DRMEM
    DRMEM --> TESTAPP
    CMDEXEC --> NUDGE
    
    TESTAPP --> STDOUT
    TESTAPP --> STDERR
    DRMEM --> RESFILE
    
    STDOUT --> OUTMATCH
    STDERR --> OUTMATCH
    RESFILE --> RESMATCH
    
    OUTMATCH --> CONDEVAL
    RESMATCH --> CONDEVAL
    PATPROC --> CONDEVAL
    
    style RUNTEST fill:#f9f9f9
    style CONDEVAL fill:#e1f5fe
```

**Test Framework Execution Flow**

The framework orchestrates test execution through multiple coordinated stages, from input processing through final validation.

Sources: [tests/runtest.cmake:1-725]()

## Core Components and File Types

```mermaid
graph TB
    subgraph "Test Definition Files"
        TESTCPP["Test Programs<br/>cs2bug.cpp<br/>registers.c"]
        OUTFILES["Expected Output<br/>cs2bug.out<br/>reachable.out"]
        RESFILES["Expected Results<br/>cs2bug.res<br/>reachable.res"]
        VARIANTS["Test Variants<br/>cs2bug.light.out<br/>cs2bug.wrap.res"]
    end
    
    subgraph "runtest.cmake Core"
        MAIN["Main Script Logic<br/>runtest.cmake:1-725"]
        ENVSETUP["Environment Setup<br/>runtest.cmake:54-109"]
        CMDPROC["Command Processing<br/>runtest.cmake:129-144"]
        EXECENG["Execution Engine<br/>runtest.cmake:146-319"]
    end
    
    subgraph "Pattern Matching System"
        PATPROC["Pattern Processing<br/>runtest.cmake:324-403"]
        LINEREM["Line Removal Function<br/>remove_up_to_and_including_line"]
        CONDPROC["Conditional Processing<br/>%if/%endif Logic"]
        STRMATCH["String Matching<br/>Regex Substitution"]
    end
    
    subgraph "Validation Components"
        OUTVAL["Output Validation<br/>runtest.cmake:434-498"]
        RESVAL["Results Validation<br/>runtest.cmake:504-720"]
        SUPPTEST["Suppression Testing<br/>runtest.cmake:679-718"]
        ERRREPORT["Error Reporting<br/>CI Debug Output"]
    end
    
    TESTCPP --> MAIN
    OUTFILES --> MAIN
    RESFILES --> MAIN
    VARIANTS --> MAIN
    
    MAIN --> ENVSETUP
    MAIN --> CMDPROC
    MAIN --> EXECENG
    
    EXECENG --> PATPROC
    PATPROC --> LINEREM
    PATPROC --> CONDPROC
    PATPROC --> STRMATCH
    
    PATPROC --> OUTVAL
    PATPROC --> RESVAL
    RESVAL --> SUPPTEST
    OUTVAL --> ERRREPORT
    RESVAL --> ERRREPORT
    
    style MAIN fill:#f0f8ff
    style PATPROC fill:#fff3e0
    style RESVAL fill:#e8f5e8
```

**Test Framework Component Structure**

The framework consists of test definition files, the core runtest.cmake engine, pattern matching system, and validation components.

Sources: [tests/runtest.cmake:22-42](), [tests/cs2bug.res:1-133](), [tests/cs2bug.out:1-70](), [tests/cs2bug.cpp:1-259]()

## Pattern Matching and Conditional Logic

The test framework implements a sophisticated pattern matching system that supports platform-specific and architecture-specific test expectations:

### Conditional Directives

| Directive | Purpose | Example |
|-----------|---------|---------|
| `%if X64` / `%if X32` | Architecture-specific patterns | Different register names and memory sizes |
| `%if WINDOWS` / `%if UNIX` | Platform-specific behavior | Different system call interfaces |
| `%if WINDOWS_8_PLUS` | OS version-specific | Windows version differences |
| `%OPTIONAL` / `%ENDOPTIONAL` | Optional error patterns | Compiler/version-dependent errors |
| `%ANYLINE` / `%ENDANYLINE` | Alternative expected lines | Multiple valid outputs |
| `%OUT_OF_ORDER` / `%IN_ORDER` | Line ordering requirements | Leak report ordering |

### Pattern Processing Features

The framework processes patterns through multiple transformation stages:

1. **Literal Escaping**: Regex characters are escaped to match literally [tests/runtest.cmake:334-336]()
2. **Conditional Evaluation**: Platform and architecture conditions are resolved [tests/runtest.cmake:344-383]()
3. **Variable Substitution**: Architecture-specific substitutions like register names [tests/runtest.cmake:372-377]()
4. **Address Canonicalization**: Memory addresses are normalized for consistent matching [tests/runtest.cmake:590-594]()

Sources: [tests/runtest.cmake:324-403](), [tests/cs2bug.res:26-29](), [tests/cs2bug.res:105-133]()

## Test Execution Modes

### Standard Test Execution

Standard tests execute a command under Dr. Memory and validate both stderr output and results files:

```mermaid
sequenceDiagram
    participant RT as "runtest.cmake"
    participant DM as "Dr. Memory"
    participant APP as "Test Application"
    participant FS as "File System"
    
    RT->>DM: Execute command with timeout
    DM->>APP: Instrument and run application
    APP->>DM: Memory operations with errors
    DM->>FS: Write results file
    DM->>RT: Return stderr output
    RT->>FS: Read expected patterns
    RT->>RT: Validate stderr against .out patterns
    RT->>FS: Read results file
    RT->>RT: Validate results against .res patterns
    RT->>RT: Report success/failure
```

### Nudge Test Execution

Nudge tests run applications in the background and send nudge signals to trigger intermediate reporting:

```mermaid
sequenceDiagram
    participant RT as "runtest.cmake"
    participant BG as "Background Process"
    participant NUDGE as "Nudge Script"
    participant FS as "File System"
    
    RT->>BG: Start application in background
    RT->>FS: Wait for output file creation
    RT->>FS: Wait for "starting" message  
    RT->>NUDGE: Send first nudge signal
    RT->>NUDGE: Send second nudge signal
    RT->>FS: Wait for summary output
    RT->>BG: Kill background process
    RT->>RT: Validate accumulated output
```

The nudge test logic handles platform differences in process management and supports both Windows and Unix process termination [tests/runtest.cmake:146-319]().

Sources: [tests/runtest.cmake:146-319](), [tests/runtest.cmake:306-319]()

## Test File Format Specifications

### Expected Output Files (.out)

Output files contain patterns expected in Dr. Memory's stderr output, focusing on error summaries and statistics:

```
~~Dr.M~~ ERRORS FOUND:
~~Dr.M~~       5 unique,     5 total unaddressable access(es)
~~Dr.M~~       2 unique,     2 total uninitialized access(es)
~~Dr.M~~       9 unique,    12 total invalid heap argument(s)
```

### Expected Results Files (.res)

Results files contain patterns expected in Dr. Memory's detailed results output, including specific error locations and stack traces:

```
: UNINITIALIZED READ
cs2bug.cpp:87
: UNADDRESSABLE ACCESS beyond heap bounds: reading 4 byte(s)
cs2bug.cpp:95
: INVALID HEAP ARGUMENT: allocated with operator new[], freed with operator delete
cs2bug.cpp:97
memory was allocated here:
cs2bug.cpp:91
```

### Special Pattern Markers

The framework supports several special markers for flexible pattern matching:

- `%ANY%`: Matches any text (converted to `.*` regex) [tests/runtest.cmake:342]()
- `%SKIPLINE`: Matches any single line [tests/runtest.cmake:402]()
- `#`: Comment lines (ignored) [tests/runtest.cmake:338]()

Sources: [tests/cs2bug.out:32-64](), [tests/cs2bug.res:22-42](), [tests/runtest.cmake:334-403]()

## Suppression File Testing

The framework includes automated suppression file testing capabilities. When a test command contains "suppress" but not "-suppress", the framework:

1. Generates a suppression file from the initial test run
2. Re-executes the test with the generated suppression file
3. Validates that errors are properly suppressed using "suppress-noerrors" pattern files

This ensures suppression file generation and application work correctly across different platforms and test scenarios [tests/runtest.cmake:679-718]().

## Error Reporting and Debugging

The framework provides enhanced error reporting, especially for Continuous Integration environments:

- **Detailed Failure Messages**: Includes expected vs. actual pattern mismatches
- **CI Debug Output**: Automatically displays results file contents when `ENV{CI}` is set
- **Pattern Matching Hints**: Attempts to find similar patterns when exact matches fail
- **File Content Dumping**: Shows complete results files for failed tests in CI environments

This debugging support helps developers diagnose test failures both locally and in automated CI environments [tests/runtest.cmake:651-658](), [tests/runtest.cmake:521-535]().

Sources: [tests/runtest.cmake:679-718](), [tests/runtest.cmake:479-498](), [tests/runtest.cmake:521-535](), [tests/runtest.cmake:651-658]()

---

# Page: Test Suite Orchestration

# Test Suite Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.cmake](package.cmake)
- [tests/runsuite.cmake](tests/runsuite.cmake)
- [tests/runsuite_wrapper.pl](tests/runsuite_wrapper.pl)

</details>



This document covers how Dr. Memory's complete test suite is orchestrated across multiple build configurations, platforms, and environments using the `runsuite.cmake` system and its integration with packaging and CI/CD workflows. For information about individual test execution and the test framework, see [Test Framework](#7.1). For details about continuous integration workflows, see [Continuous Integration](#7.4).

## System Overview

The test suite orchestration system coordinates the execution of Dr. Memory tests across a matrix of build configurations, platforms, and tools. The system is built around three main components: `runsuite.cmake` for test orchestration, `runsuite_wrapper.pl` for CI integration, and `package.cmake` for release packaging.

```mermaid
flowchart TD
    CLI["Command Line Interface"] --> WRAPPER["runsuite_wrapper.pl"]
    CLI --> RUNSUITE["runsuite.cmake"]
    CLI --> PACKAGE["package.cmake"]
    
    WRAPPER --> RUNSUITE
    WRAPPER --> PACKAGE
    
    RUNSUITE --> BUILDS["Build Matrix Generator"]
    BUILDS --> CONFIGS["Build Configurations"]
    
    CONFIGS --> DRMEM_DBG_32["drmemory-dbg-32"]
    CONFIGS --> DRMEM_REL_32["drmemory-rel-32"] 
    CONFIGS --> DRMEM_DBG_64["drmemory-dbg-64"]
    CONFIGS --> DRMEM_REL_64["drmemory-rel-64"]
    CONFIGS --> DRHEAP_DBG_32["drheapstat-dbg-32"]
    CONFIGS --> DRHEAP_REL_32["drheapstat-rel-32"]
    CONFIGS --> DRHEAP_DBG_64["drheapstat-dbg-64"]
    CONFIGS --> DRHEAP_REL_64["drheapstat-rel-64"]
    
    CONFIGS --> CROSS_ARM["ARM Cross-compilation"]
    CONFIGS --> CROSS_ANDROID["Android Cross-compilation"]
    CONFIGS --> VMK_BUILDS["VMkernel Builds"]
    
    RUNSUITE --> PRECOMMIT["Pre-commit Checks"]
    PRECOMMIT --> SOURCE_CHECKS["Source Code Validation"]
    
    RUNSUITE --> TEST_EXEC["Test Execution"]
    TEST_EXEC --> RESULTS["Test Results Processing"]
    RESULTS --> ERROR_REPORT["Error Reporting"]
    
    PACKAGE --> PKG_BUILD["Package Creation"]
    PKG_BUILD --> DELIVERABLES["Release Deliverables"]
```

The orchestration system manages the complete testing lifecycle from source validation through test execution to package creation.

Sources: [tests/runsuite.cmake:1-429](), [tests/runsuite_wrapper.pl:1-329](), [package.cmake:1-267]()

## Build Configuration Matrix

The system generates a comprehensive matrix of build configurations based on platform capabilities and testing requirements. The configuration matrix is defined by the `testbuild_ex` calls in `runsuite.cmake`.

```mermaid
graph TD
    subgraph "Tool Selection"
        TOOLS["Tool Selection Logic"]
        TOOLS --> DRMEM_ONLY["arg_drmemory_only"]
        TOOLS --> DRHEAP_ONLY["arg_drheapstat_only"] 
        TOOLS --> BOTH["Both Tools"]
    end
    
    subgraph "Architecture Matrix"
        ARCH["Architecture Selection"]
        ARCH --> X86_32["32-bit x86"]
        ARCH --> X86_64["64-bit x86"]
        ARCH --> ARM_32["32-bit ARM"]
        ARCH --> ANDROID["Android ARM"]
    end
    
    subgraph "Build Types"
        BUILD_TYPE["Build Configuration"]
        BUILD_TYPE --> DEBUG["Debug Builds"]
        BUILD_TYPE --> RELEASE["Release Builds"]
    end
    
    subgraph "Platform Variants"
        PLATFORMS["Platform Support"]
        PLATFORMS --> NATIVE["Native Builds"]
        PLATFORMS --> VMK["VMkernel Builds"]
        PLATFORMS --> CROSS["Cross-compilation"]
    end
    
    subgraph "Generated Configs"
        GEN["testbuild_ex Calls"]
        X86_32 --> GEN
        X86_64 --> GEN
        ARM_32 --> GEN
        ANDROID --> GEN
        DEBUG --> GEN
        RELEASE --> GEN
        NATIVE --> GEN
        VMK --> GEN
        CROSS --> GEN
        DRMEM_ONLY --> GEN
        DRHEAP_ONLY --> GEN
        BOTH --> GEN
    end
```

The configuration matrix is controlled by command-line arguments and platform detection logic.

| Configuration | 32-bit | 64-bit | Debug | Release | Cross-compile |
|---------------|--------|--------|-------|---------|---------------|
| `drmemory-dbg-32` | ✓ | | ✓ | | |
| `drmemory-rel-32` | ✓ | | | ✓ | |
| `drmemory-dbg-64` | | ✓ | ✓ | | |
| `drmemory-rel-64` | | ✓ | | ✓ | |
| `drmemory-arm-dbg-32` | ✓ | | ✓ | | ✓ |
| `drmemory-android-dbg-32` | ✓ | | ✓ | | ✓ |
| `drheapstat-*` | Both | Both | Both | Both | |

Sources: [tests/runsuite.cmake:225-305](), [tests/runsuite.cmake:307-393]()

## Command-Line Interface and Arguments

The orchestration system accepts a variety of command-line arguments to control test execution scope and behavior. Arguments are processed as semicolon-separated lists in CMake.

```mermaid
flowchart LR
    subgraph "Argument Categories"
        SCOPE["Scope Control"]
        PLATFORM["Platform Control"] 
        BUILD["Build Control"]
        CI["CI/CD Control"]
        PATH["Path Control"]
    end
    
    SCOPE --> DRMEM_ONLY["drmemory_only"]
    SCOPE --> DRHEAP_ONLY["drheapstat_only"]
    SCOPE --> DEBUG_ONLY["debug_only"]
    SCOPE --> NONTEST_ONLY["nontest_only"]
    
    PLATFORM --> TEST_VMK["test_vmk"]
    PLATFORM --> VMK_ONLY["vmk_only"]
    PLATFORM --> CROSS_AARCH["cross_aarchxx_linux_only"]
    PLATFORM --> CROSS_ANDROID["cross_android_only"]
    
    BUILD --> LONG["long"]
    BUILD --> PACKAGE["package"]
    
    CI --> TRAVIS["travis"]
    CI --> CI_TARGET["CI_TARGET env var"]
    
    PATH --> DR_PATH["DR=/path/to/dynamorio"]
    PATH --> DRVMK_PATH["DRvmk=/path/to/vmk"]
```

The argument parsing logic handles both explicit flags and path specifications for external dependencies.

Sources: [tests/runsuite.cmake:52-88](), [tests/runsuite_wrapper.pl:38-49]()

## Platform-Specific Orchestration

The system adapts its orchestration strategy based on the target platform, with special handling for cross-compilation, mobile platforms, and specialized environments.

```mermaid
flowchart TD
    PLATFORM_DETECT["Platform Detection"] --> APPLE["APPLE"]
    PLATFORM_DETECT --> UNIX["UNIX"] 
    PLATFORM_DETECT --> WIN32["WIN32"]
    
    APPLE --> MAC_CONFIG["Mac Configuration"]
    MAC_CONFIG --> NO_32BIT["No 32-bit Support"]
    MAC_CONFIG --> DRHEAP_SKIP["Skip Dr. Heapstat"]
    MAC_CONFIG --> OSX_LABELS["OSX Test Labels Only"]
    
    UNIX --> CROSS_COMPILE["Cross-compilation Support"]
    CROSS_COMPILE --> ARM_TOOLCHAIN["ARM Toolchain Detection"]
    CROSS_COMPILE --> ANDROID_ADB["Android ADB Detection"]
    CROSS_COMPILE --> VMK_SUPPORT["VMkernel Support"]
    
    ARM_TOOLCHAIN --> ARM_BUILDS["ARM Build Generation"]
    ANDROID_ADB --> ANDROID_TESTS["Android Test Execution"]
    VMK_SUPPORT --> VMK_BUILDS["VMkernel Build Generation"]
    
    WIN32 --> MINGW_CONFIG["MinGW Configuration"]
    WIN32 --> MSVC_CONFIG["MSVC Configuration"]
```

Platform detection drives configuration matrix generation and test execution strategies.

Sources: [tests/runsuite.cmake:32-37](), [tests/runsuite.cmake:130-134](), [tests/runsuite.cmake:307-393]()

## CI/CD Integration and Error Handling

The `runsuite_wrapper.pl` script provides CI/CD integration with sophisticated error handling and failure analysis capabilities.

```mermaid
sequenceDiagram
    participant CI as "CI System"
    participant Wrapper as "runsuite_wrapper.pl"
    participant CTest as "ctest"
    participant Suite as "runsuite.cmake"
    
    CI->>Wrapper: Execute with args
    Wrapper->>Wrapper: Parse CI environment
    Wrapper->>Wrapper: Fork for output tee
    
    alt Package Build
        Wrapper->>CTest: Run package.cmake
        CTest->>Suite: Execute packaging
    else Regular Build
        Wrapper->>CTest: Run runsuite.cmake
        CTest->>Suite: Execute test matrix
    end
    
    Suite-->>CTest: Test results
    CTest-->>Wrapper: Raw output
    Wrapper->>Wrapper: Parse test failures
    Wrapper->>Wrapper: Apply ignore filters
    Wrapper->>Wrapper: Generate error summary
    Wrapper->>CI: Exit code + summary
```

The wrapper script includes platform-specific failure ignore lists to handle known CI environment issues.

| Platform | Ignored Test Failures | Reason |
|----------|----------------------|---------|
| Windows 32-bit | `procterm`, `winthreads`, `malloc_callstacks` | i#1938 AppVeyor issues |
| Windows 64-bit | `badjmp`, `cs2bug`, `suppress` | i#2180 Full-mode failures |
| Linux 32-bit | `pcache-use`, `fuzz_threads`, `selfmod` | i#2202, i#2242, i#2491 |
| Mac | `malloc` | i#2038 Platform-specific issue |

Sources: [tests/runsuite_wrapper.pl:172-277](), [tests/runsuite_wrapper.pl:96-126]()

## Pre-commit Source Validation

The orchestration system includes comprehensive source code validation as part of the test suite execution.

```mermaid
flowchart TD
    SOURCE_SCAN["Source File Scanner"] --> FILE_FILTER["File Filtering"]
    FILE_FILTER --> EXCLUDE_DIRS["Exclude .git, .svn, dynamorio, third_party"]
    FILE_FILTER --> EXCLUDE_FILES["Exclude .png, ~, runsuite"]
    
    FILE_FILTER --> CONTENT_CHECKS["Content Validation"]
    CONTENT_CHECKS --> NL_CHECK["NOTIFY NL vs \\n Check"]
    CONTENT_CHECKS --> NOCHECKIN_CHECK["NOCHECKIN Detection"]
    CONTENT_CHECKS --> TRAILING_SPACE["Trailing Space Detection"]
    CONTENT_CHECKS --> CRLF_CHECK["DOS Line Ending Check"]
    
    NL_CHECK --> FATAL_ERROR["FATAL_ERROR on Violation"]
    NOCHECKIN_CHECK --> FATAL_ERROR
    TRAILING_SPACE --> FATAL_ERROR
    CRLF_CHECK --> FATAL_ERROR
```

The pre-commit checks ensure code quality standards before any builds or tests execute.

Sources: [tests/runsuite.cmake:155-212]()

## Package Integration

The orchestration system integrates tightly with the packaging system to ensure tested builds are packaged correctly for distribution.

```mermaid
graph TD
    ORCHESTRATION["Test Suite Orchestration"] --> PKG_TRIGGER["Package Build Trigger"]
    PKG_TRIGGER --> PKG_CONFIG["Package Configuration"]
    
    PKG_CONFIG --> BUILD_MATRIX["Package Build Matrix"]
    BUILD_MATRIX --> DRHEAP_32["drheapstat-release-32"]
    BUILD_MATRIX --> DRHEAP_64["drheapstat-release-64"]
    BUILD_MATRIX --> DRMEM_32["drmemory-release-32"] 
    BUILD_MATRIX --> DRMEM_64["drmemory-release-64"]
    
    BUILD_MATRIX --> PKG_CREATION["Package Creation"]
    PKG_CREATION --> ARCHIVE_GEN["Archive Generation"]
    PKG_CREATION --> DOC_COPY["Documentation Copy"]
    
    ARCHIVE_GEN --> DELIVERABLES["Final Deliverables"]
    DOC_COPY --> HTML_DOCS["HTML Documentation"]
    DOC_COPY --> EMBED_DOCS["Embedded Documentation"]
```

The packaging system reuses the same build configuration names and cache settings as the test orchestration system.

Sources: [package.cmake:152-196](), [package.cmake:223-265]()

## Error Reporting and Result Analysis

The system provides detailed error analysis and reporting capabilities through the `error_string` function and result parsing logic.

```mermaid
flowchart TD
    TEST_OUTPUT["Test Output"] --> ERROR_PARSE["Error Parsing"]
    ERROR_PARSE --> ASSERT_DETECT["ASSERT Detection"]
    ERROR_PARSE --> UNRECOV_DETECT["Unrecoverable Error Detection"] 
    ERROR_PARSE --> DR_ERROR_DETECT["DynamoRIO Error Detection"]
    ERROR_PARSE --> CURIOSITY_DETECT["CURIOSITY Detection"]
    ERROR_PARSE --> MATCH_FAIL_DETECT["Match Failure Detection"]
    
    ASSERT_DETECT --> FORMAT_ERROR["Format Error Message"]
    UNRECOV_DETECT --> FORMAT_ERROR
    DR_ERROR_DETECT --> FORMAT_ERROR
    CURIOSITY_DETECT --> FORMAT_ERROR
    MATCH_FAIL_DETECT --> FORMAT_ERROR
    
    FORMAT_ERROR --> CONTEXT_EXTRACT["Extract Context"]
    CONTEXT_EXTRACT --> FINAL_REPORT["Final Error Report"]
```

The error analysis system provides detailed context for test failures to aid in debugging.

Sources: [tests/runsuite.cmake:401-426](), [tests/runsuite_wrapper.pl:149-322]()

---

# Page: Register and Memory Tests

# Register and Memory Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/addronly-reg.res](tests/addronly-reg.res)
- [tests/bitfield.strict.res](tests/bitfield.strict.res)
- [tests/registers.blocklist.res](tests/registers.blocklist.res)
- [tests/registers.c](tests/registers.c)
- [tests/registers.pattern.res](tests/registers.pattern.res)
- [tests/registers.res](tests/registers.res)

</details>



This document covers Dr. Memory's comprehensive register and memory access testing infrastructure, which validates the core memory debugging functionality through systematic testing of CPU register state tracking, memory access pattern detection, and specialized x86/x64 instruction handling.

For information about the broader testing framework that orchestrates these tests, see [Test Framework](#7.1). For details about CI/CD integration of these tests, see [Continuous Integration](#7.4).

## Purpose and Test Coverage

The register and memory tests serve as the primary validation mechanism for Dr. Memory's core instrumentation capabilities. These tests systematically exercise Dr. Memory's ability to:

- Track initialization state of CPU registers across instruction boundaries
- Detect unaddressable memory access violations beyond heap bounds  
- Handle complex x86/x64 instruction semantics including sub-word operations
- Propagate shadow memory state through various instruction types
- Maintain register state consistency across function calls

The test suite validates both the shadow memory system and register tracking mechanisms that form the foundation of Dr. Memory's error detection capabilities.

## Test Architecture Overview

```mermaid
flowchart TD
    TC["tests/registers.c"] --> MAIN["main()"]
    MAIN --> REG["regtest()"]
    MAIN --> SUB["subdword_test()"]
    MAIN --> REP["repstr_test()"]
    MAIN --> EFL["eflags_test()"]
    MAIN --> MEM["mem2mem_test()"]
    MAIN --> CMP["cmpxchg8b_test()"]
    MAIN --> AND["and_or_test()"]
    MAIN --> FLT["float_test()"]
    MAIN --> ADR["addronly_test()"]
    MAIN --> NOP["nop_test()"]
    MAIN --> XMM["copy_through_xmm_test()"]
    MAIN --> MMX["mmx_test()"]
    
    REG --> ASM1["regtest_asm()"]
    SUB --> ASM2["subdword_test_asm()"]
    REP --> ASM3["repstr_test_asm()"]
    EFL --> ASM4["eflags_test_asm()"]
    
    ASM1 --> DR["Dr. Memory Instrumentation"]
    ASM2 --> DR
    ASM3 --> DR
    ASM4 --> DR
    
    DR --> ERR["Error Detection"]
    ERR --> RES["Test Result Files"]
    
    RES --> MAIN_RES["registers.res"]
    RES --> PAT_RES["registers.pattern.res"]  
    RES --> ADDR_RES["addronly-reg.res"]
    RES --> BLOCK_RES["registers.blocklist.res"]
```

**Test Execution Flow**

The test architecture consists of C wrapper functions that invoke specialized assembly routines designed to trigger specific types of memory errors that Dr. Memory should detect.

Sources: [tests/registers.c:306-344](), [tests/registers.res:1-135]()

## Core Test Functions

### Register State Validation

The `regtest()` function validates that Dr. Memory correctly preserves CPU register state across instrumentation boundaries:

| Function | Purpose | Assembly Routine |
|----------|---------|------------------|
| `regtest()` | Register preservation testing | `regtest_asm()` |  
| `check_reg()` | Register value comparison | N/A |

The test captures register state before and after instrumented code execution, comparing values to detect any unintended modifications by the instrumentation engine.

```mermaid
flowchart LR
    GPR["gpr_pre struct"] --> CAPTURE["regtest_asm()"]
    CAPTURE --> LOADS["Memory Loads/Stores"]
    LOADS --> ALU["ALU Operations"]  
    ALU --> STACK["Stack Operations"]
    STACK --> POST["gpr_post struct"]
    POST --> COMPARE["check_reg()"]
    COMPARE --> VERIFY["Register Integrity Verification"]
```

**Register State Tracking Components**

Sources: [tests/registers.c:77-92](), [tests/registers.c:613-691]()

### Memory Access Pattern Testing

The memory access tests systematically exercise different categories of memory operations:

| Test Function | Memory Pattern | Error Type |
|---------------|----------------|------------|
| `subdword_test()` | Sub-word uninitialized reads | UNINITIALIZED READ |
| `mem2mem_test()` | Memory-to-memory transfers | Stack operations |
| `addronly_test()` | Address-only access | UNADDRESSABLE ACCESS |
| `repstr_test()` | String instruction sequences | Multiple access types |

These tests allocate uninitialized memory buffers and perform specific access patterns designed to trigger Dr. Memory's error detection mechanisms.

Sources: [tests/registers.c:94-108](), [tests/registers.c:141-146](), [tests/registers.c:194-206]()

## Register Tracking Validation

### CPU Register State Tests

The register tests validate Dr. Memory's ability to track initialization state across all x86/x64 register categories:

```mermaid
flowchart TD
    subgraph "General Purpose Registers"
        EAX["eax/rax"]
        ECX["ecx/rcx"] 
        EDX["edx/rdx"]
        EBX["ebx/rbx"]
    end
    
    subgraph "Index Registers"
        ESI["esi/rsi"]
        EDI["edi/rdi"]
        ESP["esp/rsp"]
        EBP["ebp/rbp"]
    end
    
    subgraph "Sub-word Registers"
        AX["ax"]
        AH["ah"]
        AL["al"]
        CL["cl"]
        CH["ch"]
    end
    
    subgraph "Flags Register"  
        EFLAGS["eflags/rflags"]
    end
    
    EAX --> SHADOW["Shadow Register State"]
    ECX --> SHADOW
    EDX --> SHADOW
    EBX --> SHADOW
    ESI --> SHADOW
    EDI --> SHADOW
    AX --> SHADOW
    AH --> SHADOW
    AL --> SHADOW
    CL --> SHADOW
    CH --> SHADOW
    EFLAGS --> SHADOW
    
    SHADOW --> DETECT["Error Detection Engine"]
```

**Register Shadow State Management**

The test results demonstrate Dr. Memory's capability to detect uninitialized reads from specific register portions, including complex sub-word register aliasing scenarios.

Sources: [tests/registers.res:23-46](), [tests/registers.res:59-83]()

### Flags Register Propagation

The `eflags_test()` validates shadow state propagation through conditional operations:

- `cmovb` - Conditional move based on carry flag
- `sbb` - Subtract with borrow flag propagation  
- `setb` - Set byte based on carry flag
- `jb` - Jump based on carry flag

These operations test Dr. Memory's ability to track uninitialized state through CPU flags that influence control flow.

Sources: [tests/registers.c:129-138](), [tests/registers.c:351-380]()

## Memory Access Validation

### Heap Boundary Detection

The addronly tests validate Dr. Memory's capability to detect accesses beyond allocated heap boundaries:

```mermaid
flowchart LR
    HEAP["malloc(128)"] --> PTR["char *undef"]
    PTR --> ACCESS1["undef[128]"]
    PTR --> ACCESS2["undef[129]"] 
    PTR --> ACCESS3["undef[130]"]
    
    ACCESS1 --> ERROR1["UNADDRESSABLE ACCESS"]
    ACCESS2 --> ERROR2["UNADDRESSABLE ACCESS"] 
    ACCESS3 --> ERROR3["UNADDRESSABLE ACCESS"]
    
    ERROR1 --> REPORT["Error Reporting"]
    ERROR2 --> REPORT
    ERROR3 --> REPORT
```

**Heap Boundary Violation Detection**

These tests confirm that Dr. Memory correctly identifies when memory accesses extend beyond the allocated heap region boundaries.

Sources: [tests/addronly-reg.res:26-44](), [tests/registers.c:567-610]()

### String Instruction Handling

The `repstr_test()` validates Dr. Memory's handling of complex string manipulation instructions:

- `rep movsb` - Repeated memory copy operations
- `rep stosb` - Repeated memory store operations  
- `repne cmpsb` - Repeated memory comparison with early termination

These instructions present unique challenges for shadow memory tracking due to their implicit loop behavior and variable execution counts.

Sources: [tests/registers.c:110-127](), [tests/registers.c:494-538]()

## Specialized Instruction Testing

### SIMD Register Operations

The XMM and MMX tests validate shadow state tracking through SIMD registers:

| Instruction Category | Test Function | Key Instructions |
|---------------------|---------------|------------------|
| SSE/AVX | `copy_through_xmm_test()` | `movdqu`, `xorps`, `movq` |
| MMX | `mmx_test()` | `movq`, `pxor`, `punpcklbw` |
| Packed Operations | `xmm_operations()` | `pextrw`, `psrlw`, `pinsrd` |

```mermaid
flowchart TD
    MEM_SRC["Source Memory"] --> XMM_LOAD["movdqu xmm0, [src]"]
    XMM_LOAD --> XMM_OP["SIMD Operations"]
    XMM_OP --> XMM_STORE["movdqu [dst], xmm0"]
    XMM_STORE --> MEM_DST["Destination Memory"]
    
    XMM_OP --> SHADOW_SIMD["SIMD Shadow State"]
    SHADOW_SIMD --> VALIDATE["Shadow Propagation Validation"]
```

**SIMD Shadow State Propagation**

These tests ensure that uninitialized data propagation through SIMD registers maintains correct shadow state across packed operations and register-to-memory transfers.

Sources: [tests/registers.c:245-269](), [tests/registers.c:830-921](), [tests/registers.c:923-975]()

### Floating Point Operations

The floating point tests validate shadow state handling through x87 and SSE floating point instructions:

- `cvttsd2si` - Convert scalar double to signed integer
- Floating point load/store operations
- Mixed integer/floating point register usage

Sources: [tests/registers.c:167-173](), [tests/registers.c:694-703]()

## Test Result Validation

### Expected Error Patterns

The test result files define the expected error detection patterns across different Dr. Memory configurations:

| Result File | Configuration | Primary Focus |
|------------|---------------|---------------|
| `registers.res` | Standard mode | Complete error detection |
| `registers.pattern.res` | Pattern mode | Reduced error set |
| `addronly-reg.res` | Address-only mode | Heap boundary violations |
| `registers.blocklist.res` | Blocklist mode | Filtered error reporting |

The test validation system compares actual Dr. Memory output against these expected result patterns to ensure consistent error detection behavior across different operational modes.

Sources: [tests/registers.res:1-135](), [tests/registers.pattern.res:1-37](), [tests/addronly-reg.res:1-47]()

### Cross-Platform Consistency

The test results include platform-specific conditional sections using `%if WINDOWS` and `%if UNIX` directives to account for differences in:

- Assembly instruction encoding between platforms
- Memory layout variations  
- System-specific error reporting formats
- Platform-specific instruction availability

This ensures that the core memory debugging functionality remains consistent across supported platforms while accommodating necessary platform-specific variations.

Sources: [tests/registers.res:22-57](), [tests/registers.res:58-93]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-aarchxx.yml](.github/workflows/ci-aarchxx.yml)
- [.github/workflows/ci-clang.yml](.github/workflows/ci-clang.yml)
- [.github/workflows/ci-package.yml](.github/workflows/ci-package.yml)
- [.github/workflows/ci-windows.yml](.github/workflows/ci-windows.yml)
- [.github/workflows/ci-x86.yml](.github/workflows/ci-x86.yml)

</details>



This document describes Dr. Memory's continuous integration system, which uses GitHub Actions to automatically build, test, and package the software across multiple platforms and architectures. The CI system orchestrates the complete development workflow from code changes to release artifacts.

For information about the underlying test framework and individual test execution, see [Test Framework](#7.1). For details about test suite orchestration and packaging, see [Test Suite Orchestration](#7.2).

## Overview

Dr. Memory's CI system is implemented using GitHub Actions workflows that provide automated testing across multiple platforms, compilers, and architectures. The system consists of five main workflow types:

- **Platform-specific CI workflows** that run on every push and pull request
- **Package creation workflow** that builds release artifacts on a scheduled basis
- **Cross-compilation workflows** for ARM and Android targets
- **Documentation deployment workflows** (referenced but not detailed here)

All workflows use the `runsuite_wrapper.pl` script as the primary entry point to orchestrate builds and testing through the underlying `runsuite.cmake` system.

## Workflow Types and Triggers

### Continuous Integration Workflows

The main CI workflows are triggered on pushes to the `master` branch and pull request events:

| Workflow | File | Platform | Compiler | Architecture |
|----------|------|----------|----------|--------------|
| `ci-x86` | `.github/workflows/ci-x86.yml` | Ubuntu 20.04 | GCC | x86-64, x86-32 |
| `ci-clang` | `.github/workflows/ci-clang.yml` | Ubuntu 20.04 | Clang | x86-64, x86-32 |
| `ci-windows` | `.github/workflows/ci-windows.yml` | Windows 2019 | MSVC 2019 | x86-64, x86-32 |
| `ci-aarchxx` | `.github/workflows/ci-aarchxx.yml` | Ubuntu 20.04 | GCC Cross | AArch64, ARM |

Each workflow includes duplicate run cancellation logic for pull requests using the `n1hility/cancel-previous-runs` action to prevent resource waste.

### Package Creation Workflow

The `ci-package` workflow creates release artifacts and is triggered in two ways:

- **Scheduled execution**: Weekly on Saturdays at 2 AM UTC via cron schedule
- **Manual dispatch**: Through the GitHub Actions UI with optional version parameters

```mermaid
graph TD
    SCHEDULE["Weekly Cron Schedule<br/>Saturday 2 AM UTC"] --> PACKAGE_WORKFLOW["ci-package workflow"]
    MANUAL["Manual Workflow Dispatch<br/>with version inputs"] --> PACKAGE_WORKFLOW
    
    PACKAGE_WORKFLOW --> LINUX_JOB["Linux x86 Job<br/>ubuntu-20.04"]
    PACKAGE_WORKFLOW --> WINDOWS_JOB["Windows Job<br/>windows-2019"]
    
    LINUX_JOB --> LINUX_TARBALL["DrMemory-Linux-*.tar.gz"]
    WINDOWS_JOB --> WINDOWS_ZIP["DrMemory-Windows-*.zip"]
    WINDOWS_JOB --> WINDOWS_MSI["DrMemory-Windows-*.msi"]
    
    LINUX_TARBALL --> RELEASE_JOB["create_release Job"]
    WINDOWS_ZIP --> RELEASE_JOB
    WINDOWS_MSI --> RELEASE_JOB
    
    RELEASE_JOB --> GITHUB_RELEASE["GitHub Release<br/>with Assets"]
```

**Sources:** [.github/workflows/ci-package.yml:24-38](), [.github/workflows/ci-package.yml:204-296]()

## Build Environment Setup

### Linux Environment Configuration

All Linux-based workflows follow a common pattern for environment setup:

1. **Checkout with recursive submodules** using `actions/checkout@v2`
2. **Fetch origin/master** for pre-commit source file checks required by `runsuite.cmake`
3. **Install system dependencies** including `doxygen`, `jsonlint`, `g++-multilib`, `libunwind-dev`
4. **Manual i386 package installation** to work around GitHub Actions package repository limitations
5. **CMake version downgrade** to 3.19.7 to avoid 32-bit toolchain issues

The Linux environment setup handles multilib configuration by manually extracting and copying i386 packages:

```mermaid
graph LR
    APT_DOWNLOAD["apt download<br/>i386 packages"] --> EXTRACT_DEBS["Extract .deb files<br/>to ../extract"]
    EXTRACT_DEBS --> RSYNC_LIBS["rsync libraries to<br/>/usr/lib/i386-linux-gnu/<br/>/lib32/"]
    RSYNC_LIBS --> RSYNC_HEADERS["rsync headers to<br/>/usr/include/"]
```

**Sources:** [.github/workflows/ci-x86.yml:63-85](), [.github/workflows/ci-clang.yml:63-80]()

### Windows Environment Configuration

Windows workflows use a different setup pattern:

1. **Install Doxygen** using `ssciwr/doxygen-install@v1`
2. **Download Ninja build system** from GitHub releases
3. **Configure Visual Studio 2019 environment** using `vcvars32.bat`
4. **Set up WiX Toolset** for MSI package creation (package workflow only)

**Sources:** [.github/workflows/ci-windows.yml:59-76](), [.github/workflows/ci-package.yml:139-173]()

### Cross-Compilation Environment

The AArch64/ARM workflow sets up cross-compilation toolchains:

- **AArch64/ARM cross-compilers**: `g++-arm-linux-gnueabihf`, `g++-aarch64-linux-gnu`
- **ARM packages**: Manual extraction of ARM packages from Ubuntu ports repository
- **Android NDK**: Downloads and configures Android NDK r10e for Android ARM builds

**Sources:** [.github/workflows/ci-aarchxx.yml:64-76](), [.github/workflows/ci-aarchxx.yml:102-116]()

## Test Execution Framework

### Primary Execution Path

All workflows use the same primary execution mechanism through `runsuite_wrapper.pl`:

```mermaid
graph TD
    WORKFLOW_TRIGGER["GitHub Actions Workflow"] --> RUNSUITE_WRAPPER["runsuite_wrapper.pl travis"]
    RUNSUITE_WRAPPER --> RUNSUITE_CMAKE["runsuite.cmake"]
    RUNSUITE_CMAKE --> BUILD_TESTS["Build Process"]
    RUNSUITE_CMAKE --> RUN_TESTS["Test Execution"]
    
    BUILD_TESTS --> CMAKE_BUILD["CMake Build<br/>with platform-specific flags"]
    RUN_TESTS --> RUNTEST_CMAKE["runtest.cmake<br/>individual test execution"]
    
    CMAKE_BUILD --> BINARIES["Compiled Binaries<br/>drmemory, drltrace, etc."]
    RUNTEST_CMAKE --> TEST_RESULTS["Test Results<br/>and Error Reports"]
```

**Sources:** [.github/workflows/ci-x86.yml:93-95](), [.github/workflows/ci-windows.yml:68-80]()

### Platform-Specific Execution Parameters

Different workflows pass specific parameters to `runsuite_wrapper.pl`:

| Workflow | Parameters | Purpose |
|----------|------------|---------|
| `ci-x86` | `travis` | Standard full build and test |
| `ci-clang` | `travis` | Clang compiler validation |
| `ci-windows` 32-bit | `travis use_ninja 32_only drmemory_only debug_only` | Focused Windows testing |
| `ci-windows` 64-bit | `travis use_ninja 64_only debug_only` | 64-bit Windows testing |
| `ci-windows` builds | `travis use_ninja nontest_only` | Build validation only |
| `ci-aarchxx` | `travis` with `DRMEMORY_CROSS_AARCHXX_LINUX_ONLY=yes` | Cross-compilation only |

**Sources:** [.github/workflows/ci-windows.yml:80](), [.github/workflows/ci-windows.yml:121](), [.github/workflows/ci-aarchxx.yml:78-82]()

## Version Management and Packaging

### Version Number Generation

The package workflow generates version numbers using different strategies:

```mermaid
graph TD
    VERSION_INPUT{"Manual Version Input<br/>github.event.inputs.version"}
    VERSION_INPUT -->|Empty| CRONBUILD_VERSION["Cronbuild Version<br/>2.6.$(git_timestamp / 86400)"]
    VERSION_INPUT -->|Set| MANUAL_VERSION["Manual Version<br/>github.event.inputs.version"]
    
    CRONBUILD_VERSION --> BUILD_NUMBER_CHECK{"Build Number > 0?"}
    MANUAL_VERSION --> BUILD_NUMBER_CHECK
    
    BUILD_NUMBER_CHECK -->|Yes| APPEND_BUILD["Append Build Number<br/>VERSION-BUILD"]
    BUILD_NUMBER_CHECK -->|No| FINAL_VERSION["Final Version Number"]
    APPEND_BUILD --> FINAL_VERSION
    
    FINAL_VERSION --> PACKAGE_NAMING["Package Naming<br/>DrMemory-Platform-VERSION"]
```

The cronbuild version calculation uses: `2.6.$(git log -n 1 --format=%ct / (60*60*24))` where the timestamp is divided by seconds per day to create a daily build number.

**Sources:** [.github/workflows/ci-package.yml:88-104](), [.github/workflows/ci-package.yml:214-235]()

### Release Artifact Creation

The package workflow creates platform-specific artifacts:

1. **Linux tarball**: Built on Ubuntu 20.04 with both 32-bit and 64-bit binaries
2. **Windows ZIP**: Portable Windows distribution  
3. **Windows MSI**: Windows installer package using WiX Toolset

The release creation process uses a three-job architecture:
- **Build jobs** create platform-specific packages and upload as artifacts
- **Release job** downloads all artifacts and creates a GitHub release
- **Asset upload** attaches all package files to the release

**Sources:** [.github/workflows/ci-package.yml:44-121](), [.github/workflows/ci-package.yml:128-194](), [.github/workflows/ci-package.yml:204-296]()

## Environment Variables and Configuration

### CI-Specific Environment Variables

Key environment variables used across workflows:

| Variable | Purpose | Used In |
|----------|---------|---------|
| `CI_TARGET` | Specifies build target (`package`) | Package workflow |
| `VERSION_NUMBER` | Sets package version | Package workflow |
| `DEPLOY_DOCS` | Controls documentation deployment | Package workflow |
| `DRMEMORY_CROSS_AARCHXX_LINUX_ONLY` | Limits cross-compilation scope | AArch64 workflow |
| `DRMEMORY_CROSS_ANDROID_ONLY` | Limits Android build scope | Android workflow |
| `DRMEMORY_ANDROID_TOOLCHAIN` | Specifies Android toolchain path | Android workflow |

**Sources:** [.github/workflows/ci-package.yml:110-113](), [.github/workflows/ci-aarchxx.yml:121-122]()

### Workflow Dependencies and Artifact Flow

```mermaid
graph TD
    subgraph "Package Workflow Jobs"
        X86_JOB["x86 Job<br/>Linux Build"]
        WINDOWS_JOB["windows Job<br/>Windows Build"]
        RELEASE_JOB["create_release Job<br/>GitHub Release"]
    end
    
    subgraph "Artifacts"
        LINUX_ARTIFACT["linux-tarball<br/>artifact"]
        ZIP_ARTIFACT["windows-zip<br/>artifact"]
        MSI_ARTIFACT["windows-msi<br/>artifact"]
    end
    
    subgraph "Release Assets"
        LINUX_ASSET["DrMemory-Linux-*.tar.gz"]
        ZIP_ASSET["DrMemory-Windows-*.zip"]
        MSI_ASSET["DrMemory-Windows-*.msi"]
    end
    
    X86_JOB --> LINUX_ARTIFACT
    WINDOWS_JOB --> ZIP_ARTIFACT
    WINDOWS_JOB --> MSI_ARTIFACT
    
    LINUX_ARTIFACT --> RELEASE_JOB
    ZIP_ARTIFACT --> RELEASE_JOB
    MSI_ARTIFACT --> RELEASE_JOB
    
    RELEASE_JOB --> LINUX_ASSET
    RELEASE_JOB --> ZIP_ASSET
    RELEASE_JOB --> MSI_ASSET
```

The `create_release` job uses `needs: [x86, windows]` to ensure it only runs after successful completion of the build jobs, and downloads artifacts using `actions/download-artifact@v4` before uploading them as release assets.

**Sources:** [.github/workflows/ci-package.yml:204-205](), [.github/workflows/ci-package.yml:250-296]()

---

# Page: Configuration and Customization

# Configuration and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/callstack.c](common/callstack.c)
- [common/callstack.h](common/callstack.h)
- [drmemory/options.c](drmemory/options.c)
- [drmemory/options.h](drmemory/options.h)
- [drmemory/optionsx.h](drmemory/optionsx.h)
- [drmemory/report.c](drmemory/report.c)
- [drmemory/suppress-default.win.txt](drmemory/suppress-default.win.txt)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/app_suite/default-suppressions.txt](tests/app_suite/default-suppressions.txt)
- [tests/app_suite/ntuser_tests_win.cpp](tests/app_suite/ntuser_tests_win.cpp)
- [tests/app_suite/pdh_win.cpp](tests/app_suite/pdh_win.cpp)
- [tests/gdi.suppress](tests/gdi.suppress)

</details>



This document covers how to configure and customize Dr. Memory's behavior through command-line options, suppression files, and other configuration mechanisms. It explains the option system, suppression file format, and how different configuration settings control Dr. Memory's operation.

For information about building and compiling Dr. Memory, see [Build System](#6). For details about the testing infrastructure, see [Testing Infrastructure](#7).

## Command-Line Options System

Dr. Memory provides an extensive set of command-line options that control its behavior. The options system is implemented using a macro-based approach that generates option parsing code, usage documentation, and option data structures.

### Option Definition Framework

The options are defined in a centralized header file using macros that specify the option's scope, type, default value, and documentation:

```mermaid
graph TB
    optionsx["optionsx.h<br/>Option Definitions"]
    
    subgraph "Option Processing"
        parser["options.c<br/>options_init()"]
        validator["Option Validation"]
        storage["drmemory_options_t<br/>Global Options Struct"]
    end
    
    subgraph "Option Categories"
        front["Front-end Options<br/>-logdir, -follow_children"]
        client["Client Options<br/>-light, -brief, -verbose"]
        internal["Internal Options<br/>Developer-only"]
    end
    
    subgraph "Option Types"
        bool_opts["Boolean Options<br/>-light, -brief"]
        string_opts["String Options<br/>-logdir, -suppress"]
        numeric_opts["Numeric Options<br/>-verbose, -callstack_max_frames"]
    end
    
    optionsx --> parser
    parser --> validator
    validator --> storage
    
    optionsx --> front
    optionsx --> client
    optionsx --> internal
    
    parser --> bool_opts
    parser --> string_opts
    parser --> numeric_opts
```

**Option Definition Framework**

The option system uses several key macros defined in [drmemory/optionsx.h:50-64]():

- `OPTION_CLIENT_EX`: Defines client options with aliases
- `OPTION_CLIENT_BOOL`: Defines boolean client options  
- `OPTION_CLIENT_STRING`: Defines string client options
- `OPTION_FRONT`: Defines front-end script options

### Core Configuration Options

```mermaid
graph LR
    subgraph "Essential Options"
        light["light<br/>Lightweight Mode"]
        brief["brief<br/>Simplified Reports"]
        logdir["logdir<br/>Output Directory"]
        verbose["verbose<br/>Logging Level"]
    end
    
    subgraph "Error Detection"
        uninitialized["check_uninitialized<br/>Uninit Detection"]
        leaks["count_leaks<br/>Leak Detection"]
        pattern["pattern<br/>Pattern Mode"]
        shadowing["shadowing<br/>Shadow Memory"]
    end
    
    subgraph "Callstack Control"
        max_frames["callstack_max_frames<br/>Stack Depth"]
        malloc_frames["malloc_max_frames<br/>Alloc Stacks"]
        style["callstack_style<br/>Display Format"]
    end
    
    subgraph "Suppression Control"
        suppress["suppress<br/>Suppression Files"]
        gen_suppress["gen_suppress_*<br/>Generate Suppressions"]
        blocklist["lib_blocklist<br/>Library Filtering"]
    end
```

**Core Configuration Categories**

Sources: [drmemory/optionsx.h:131-290](), [drmemory/options.c:132-139]()

### Option Processing Pipeline

The option processing follows a structured pipeline that validates and applies configuration settings:

```mermaid
flowchart TD
    input["Command Line String"]
    
    tokenize["get_option_word()<br/>Tokenize Options"]
    
    match["Option Matching<br/>-option_name"]
    
    subgraph "Type-Specific Reading"
        read_bool["option_read_bool()"]
        read_string["option_read_opstring_t()"]
        read_uint["option_read_uint()"]
        read_int["option_read_int()"]
    end
    
    validate["Range/Value Validation"]
    
    store["Store in options struct"]
    
    post_process["Post-processing<br/>Dependencies & Defaults"]
    
    input --> tokenize
    tokenize --> match
    match --> read_bool
    match --> read_string
    match --> read_uint
    match --> read_int
    
    read_bool --> validate
    read_string --> validate
    read_uint --> validate
    read_int --> validate
    
    validate --> store
    store --> post_process
```

**Option Processing Flow**

The main option parsing logic is implemented in [drmemory/options.c:340-379](), which iterates through the command-line string and matches each option against the defined option set.

Sources: [drmemory/options.c:168-320](), [drmemory/options.h:33-52]()

## Suppression System

The suppression system allows users to filter out false positive error reports by matching against callstack patterns. Suppressions are specified in text files using a structured format.

### Suppression File Format

```mermaid
graph TB
    subgraph "Suppression Entry Structure"
        error_type["ERROR_TYPE<br/>LEAK, UNINITIALIZED READ, etc."]
        name_field["name=description"]
        instruction["instruction=asm_pattern"]
        callstack["Callstack Frames<br/>module!function patterns"]
    end
    
    subgraph "Frame Pattern Types"
        module_func["module!function<br/>ntdll.dll!RtlAllocateHeap"]
        module_offset["<module+offset><br/><ntdll.dll+0x1234>"]
        wildcards["Wildcards<br/>..., *, module!*"]
        syscall["system call Name<br/>system call NtAllocateVirtualMemory"]
    end
    
    subgraph "Suppression Processing"
        parser["read_suppression_file()"]
        matcher["suppress_spec_matches()"]
        reporter["Error Filtering"]
    end
    
    error_type --> parser
    name_field --> parser
    instruction --> parser
    callstack --> parser
    
    module_func --> matcher
    module_offset --> matcher
    wildcards --> matcher
    syscall --> matcher
    
    parser --> matcher
    matcher --> reporter
```

**Suppression File Structure and Processing**

### Suppression Types and Patterns

Dr. Memory supports various suppression types corresponding to different error categories:

| Suppression Type | Purpose | Example Usage |
|------------------|---------|---------------|
| `LEAK` | Suppress memory leaks | Library initialization leaks |
| `POSSIBLE LEAK` | Suppress potential leaks | Mid-chunk pointer leaks |
| `UNINITIALIZED READ` | Suppress uninit reads | Bit manipulation false positives |
| `UNADDRESSABLE ACCESS` | Suppress unaddr access | Beyond-TOS deliberate writes |
| `INVALID HEAP ARGUMENT` | Suppress heap errors | Mismatched alloc/free pairs |
| `WARNING` | Suppress warnings | Performance-related warnings |

### Frame Pattern Matching

The suppression system supports several frame pattern types for flexible matching:

```mermaid
graph LR
    subgraph "Pattern Types"
        exact["Exact Match<br/>ntdll.dll!RtlAllocateHeap"]
        wildcard_func["Function Wildcard<br/>module!*"]
        wildcard_module["Module Wildcard<br/>*!function"]
        ellipsis["Frame Skip<br/>..."]
        modoffs["Module+Offset<br/><module+0x1234>"]
        no_module["No Module<br/><not in a module>"]
    end
    
    subgraph "Matching Logic"
        frame_compare["suppress_frame_match()"]
        string_match["Wildcard Matching"]
        instruction_match["Instruction Pattern"]
    end
    
    exact --> frame_compare
    wildcard_func --> frame_compare
    wildcard_module --> frame_compare
    ellipsis --> frame_compare
    modoffs --> frame_compare
    no_module --> frame_compare
    
    frame_compare --> string_match
    frame_compare --> instruction_match
```

**Suppression Pattern Matching System**

Sources: [drmemory/report.c:357-797](), [drmemory/suppress-default.win.txt:22-29]()

### Default Suppression Examples

Dr. Memory includes a comprehensive default suppression file for Windows that demonstrates the suppression syntax:

```mermaid
graph TB
    subgraph "Common Suppression Categories"
        random["Random Number Generation<br/>i#65: SystemFunction036"]
        activation["Activation Context Leaks<br/>i#286: Thread initialization"]
        heap_bugs["Known System Bugs<br/>i#337: RtlpLowFragHeapAlloc"]
        bit_manip["Bit Manipulation<br/>i#492: test instructions"]
    end
    
    subgraph "Suppression Examples"
        uninit_random["UNINITIALIZED READ<br/>system call NtDeviceIoControlFile<br/>ADVAPI32.dll!SystemFunction036"]
        
        leak_activation["LEAK<br/>ntdll.dll!RtlAllocateActivationContextStack"]
        
        uninit_heap["UNINITIALIZED READ<br/>ntdll.dll!*<br/>ntdll.dll!RtlAllocateHeap"]
        
        bit_test["UNINITIALIZED READ<br/>instruction=test * $0x??<br/>usp10.dll!*"]
    end
    
    random --> uninit_random
    activation --> leak_activation
    heap_bugs --> uninit_heap
    bit_manip --> bit_test
```

**Default Suppression Categories and Examples**

The default suppression file demonstrates real-world suppression patterns for system libraries and known false positives, as shown in [drmemory/suppress-default.win.txt:26-34]().

Sources: [drmemory/suppress-default.win.txt:1-29](), [drmemory/report.c:800-827]()

## Configuration Processing

Dr. Memory's configuration system processes options through multiple stages, applying defaults, validating ranges, and resolving dependencies between options.

### Option Storage and Management

```mermaid
graph TB
    subgraph "Option Data Structures"
        defaults["option_defaults<br/>Default Values"]
        current["options<br/>Current Values"]
        specified["option_specified<br/>Explicit Settings"]
    end
    
    subgraph "Processing Functions"
        init["options_init()"]
        reset["options_reset_to_defaults()"]
        validate["Range Validation"]
        post["Post-processing"]
    end
    
    subgraph "Option Dependencies"
        light_mode["Light Mode Effects<br/>Disables uninit checking"]
        brief_mode["Brief Mode Effects<br/>Enables delay_frees_stack"]
        shadow_deps["Shadowing Dependencies<br/>Requires spill slots"]
    end
    
    defaults --> init
    init --> current
    init --> specified
    
    current --> validate
    validate --> post
    
    post --> light_mode
    post --> brief_mode
    post --> shadow_deps
```

**Configuration Processing and Dependencies**

### Option Validation and Error Handling

The option system includes comprehensive validation and error reporting:

```mermaid
flowchart TD
    option_parse["Parse Option"]
    
    type_check["Type Validation"]
    range_check["Range Validation"]
    dependency_check["Dependency Validation"]
    
    error_handler["option_error()<br/>Report and Abort"]
    usage_error["usage_error()<br/>Display Help"]
    
    success["Apply Option"]
    
    option_parse --> type_check
    type_check --> range_check
    range_check --> dependency_check
    
    type_check -->|Invalid Type| error_handler
    range_check -->|Out of Range| error_handler
    dependency_check -->|Conflict| error_handler
    
    error_handler --> usage_error
    dependency_check -->|Valid| success
```

**Option Validation Flow**

The validation system ensures that options have valid types, fall within acceptable ranges, and don't conflict with other settings, as implemented in [drmemory/options.c:213-269]().

Sources: [drmemory/options.c:132-163](), [drmemory/options.c:194-208](), [drmemory/options.h:56-62]()

## Callstack Configuration

Dr. Memory provides extensive options for controlling how callstacks are recorded, symbolized, and displayed. These options affect both performance and the quality of error reports.

### Callstack Recording Options

```mermaid
graph TB
    subgraph "Recording Control"
        max_frames["callstack_max_frames<br/>Error Report Depth"]
        malloc_frames["malloc_max_frames<br/>Allocation Tracking"]
        free_frames["free_max_frames<br/>Free Tracking"]
    end
    
    subgraph "Walking Methods"
        fp_walk["Frame Pointer Walking"]
        unwind["Unwind Info Walking<br/>callstack_use_unwind"]
        scan["Stack Scanning<br/>FP_* flags"]
    end
    
    subgraph "Display Options"
        style_flags["callstack_style<br/>Format Control"]
        truncate["callstack_truncate_below<br/>Stop Points"]
        hide_modules["callstack_modname_hide<br/>Module Filtering"]
        hide_exe["callstack_exe_hide<br/>Executable Hiding"]
    end
    
    subgraph "Performance vs Accuracy"
        fast["Fast Mode<br/>FP_SEARCH_DO_NOT_DISASM"]
        accurate["Accurate Mode<br/>FP_VERIFY_CALL_TARGET"]
        balanced["Balanced Mode<br/>Default Settings"]
    end
    
    max_frames --> fp_walk
    malloc_frames --> unwind
    free_frames --> scan
    
    fp_walk --> style_flags
    unwind --> truncate
    scan --> hide_modules
    
    style_flags --> fast
    truncate --> accurate
    hide_modules --> balanced
```

**Callstack Configuration Options**

### Callstack Style Flags

The `callstack_style` option uses bitfield flags to control callstack display formatting:

| Flag | Value | Description |
|------|-------|-------------|
| `PRINT_FRAME_NUMBERS` | 0x0001 | Show frame numbers |
| `PRINT_ABS_ADDRESS` | 0x0002 | Show absolute addresses |
| `PRINT_MODULE_OFFSETS` | 0x0004 | Show module+offset |
| `PRINT_SYMBOL_OFFSETS` | 0x0008 | Show symbol+offset |
| `PRINT_SRCFILE_NEWLINE` | 0x0020 | File:line on separate line |
| `PRINT_ALIGN_COLUMNS` | 0x0100 | Align columns |
| `PRINT_MODULE_ID` | 0x0400 | Show unique module ID |

Sources: [drmemory/optionsx.h:226-245](), [common/callstack.h:176-198](), [common/callstack.c:308-317]()

## Testing Configuration

The test infrastructure demonstrates how different configuration combinations are used to validate Dr. Memory's functionality across various scenarios.

### Test Configuration Patterns

```mermaid
graph TB
    subgraph "Test Categories"
        basic["Basic Tests<br/>hello, malloc, free"]
        options["Option Tests<br/>-light, -leaks_only"]
        suppress["Suppression Tests<br/>Custom suppress files"]
        platform["Platform Tests<br/>MinGW, debug builds"]
    end
    
    subgraph "Configuration Functions"
        newtest["newtest()<br/>Standard test"]
        newtest_nobuild["newtest_nobuild()<br/>Option variant"]
        newtest_custbuild["newtest_custbuild()<br/>Custom flags"]
        newtest_gcc["newtest_gcc()<br/>MinGW tests"]
    end
    
    subgraph "Test Parameters"
        test_ops["test_ops<br/>App arguments"]
        drmem_ops["drmem_ops<br/>Dr. Memory options"]
        dr_ops["dr_ops<br/>DynamoRIO options"]
        postprocess["postprocess<br/>Results analysis"]
    end
    
    basic --> newtest
    options --> newtest_nobuild
    suppress --> newtest_custbuild
    platform --> newtest_gcc
    
    newtest --> test_ops
    newtest_nobuild --> drmem_ops
    newtest_custbuild --> dr_ops
    newtest_gcc --> postprocess
```

**Test Configuration Framework**

### Example Test Configurations

The test system demonstrates various configuration patterns:

```mermaid
flowchart LR
    subgraph "Light Mode Tests"
        leaks_only["leaks-only malloc<br/>-leaks_only"]
        addronly["addronly free<br/>-light"]
        pattern_mode["Pattern Mode<br/>-no_check_uninitialized"]
    end
    
    subgraph "Performance Tests"
        slowpath["slowpath registers<br/>-no_fastpath"]
        nosymcache["nosymcache malloc<br/>-no_use_symcache"]
        redzone["redzone16 malloc<br/>-redzone_size 16"]
    end
    
    subgraph "Suppression Tests"
        suppress_test["suppress suppress<br/>Custom suppress file"]
        blocklist["blocklist_uninit registers<br/>-check_uninit_blocklist"]
        gen_suppress["suppress-genoffs<br/>-no_gen_suppress_syms"]
    end
```

**Test Configuration Examples**

Common test patterns include testing light mode with `-leaks_only`, performance variations with `-no_fastpath`, and suppression functionality with custom suppress files, as shown in [tests/CMakeLists.txt:674-714]().

Sources: [tests/CMakeLists.txt:296-433](), [tests/CMakeLists.txt:674-714](), [tests/gdi.suppress:22-28]()

---

# Page: Suppression System

# Suppression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drmemory/suppress-default.win.txt](drmemory/suppress-default.win.txt)
- [tests/app_suite/default-suppressions.txt](tests/app_suite/default-suppressions.txt)
- [tests/app_suite/ntuser_tests_win.cpp](tests/app_suite/ntuser_tests_win.cpp)
- [tests/app_suite/pdh_win.cpp](tests/app_suite/pdh_win.cpp)
- [tests/gdi.suppress](tests/gdi.suppress)

</details>



The suppression system in Dr. Memory provides a mechanism to filter out false positive error reports and known issues in system libraries, third-party software, and test code. It allows users to maintain clean error reports by suppressing expected or benign errors while preserving detection of genuine application bugs.

For information about error detection and reporting mechanisms, see [Error Detection and Reporting](#3.3). For details on configuration options, see [Configuration and Customization](#8).

## Purpose and Functionality

The suppression system serves several critical functions:

- **False Positive Filtering**: Suppresses known false positives in system libraries and runtime environments
- **Third-Party Library Issues**: Filters out known bugs in external dependencies that cannot be fixed
- **Test Environment Management**: Allows deliberate errors in test code while maintaining clean test runs
- **Platform-Specific Handling**: Manages OS and compiler-specific memory management behaviors

## Suppression File Architecture

```mermaid
graph TD
    subgraph "Suppression File Types"
        DEFAULT["suppress-default.win.txt<br/>System Default Suppressions"]
        APP_SUITE["default-suppressions.txt<br/>Test Suite Suppressions"]
        CUSTOM["*.suppress<br/>Custom User Suppressions"]
        SPECIALIZED["gdi.suppress<br/>Component-Specific"]
    end
    
    subgraph "Error Processing Pipeline"
        ERROR_DETECT["Error Detection<br/>report.c"]
        SUPPRESS_CHECK["Suppression Matching<br/>Pattern Analysis"]
        REPORT_OUTPUT["Filtered Report Output"]
    end
    
    subgraph "Suppression Engine Components"
        PATTERN_MATCH["Pattern Matching<br/>Callstack Analysis"]
        INSTRUCTION_MATCH["Instruction Matching<br/>Opcode Analysis"]
        MODULE_MATCH["Module Matching<br/>DLL/Library Names"]
    end
    
    DEFAULT --> SUPPRESS_CHECK
    APP_SUITE --> SUPPRESS_CHECK
    CUSTOM --> SUPPRESS_CHECK
    SPECIALIZED --> SUPPRESS_CHECK
    
    ERROR_DETECT --> SUPPRESS_CHECK
    SUPPRESS_CHECK --> PATTERN_MATCH
    SUPPRESS_CHECK --> INSTRUCTION_MATCH
    SUPPRESS_CHECK --> MODULE_MATCH
    
    PATTERN_MATCH --> REPORT_OUTPUT
    INSTRUCTION_MATCH --> REPORT_OUTPUT
    MODULE_MATCH --> REPORT_OUTPUT
```

Sources: [drmemory/suppress-default.win.txt:1-1127](), [tests/app_suite/default-suppressions.txt:1-216](), [tests/gdi.suppress:1-29]()

## Suppression File Format and Syntax

### Basic Structure

Each suppression entry follows a structured format consisting of an error type header followed by matching criteria:

```
ERROR_TYPE
name=optional_identifier
optional_matching_criteria
callstack_pattern_1
callstack_pattern_2
...
callstack_pattern_n
```

### Error Types

The system supports multiple error categories that can be suppressed:

| Error Type | Description | Example Usage |
|------------|-------------|---------------|
| `LEAK` | Memory leaks | System library allocations never freed |
| `POSSIBLE LEAK` | Potential memory leaks | Mid-chunk pointers in linked lists |
| `REACHABLE LEAK` | Memory reachable at shutdown | CRT initialization allocations |
| `UNINITIALIZED READ` | Use of uninitialized memory | Deliberate random number generation |
| `UNADDRESSABLE ACCESS` | Invalid memory access | Beyond-stack access in crypto libraries |
| `INVALID HEAP ARGUMENT` | Heap API misuse | CRT mismatch scenarios |
| `GDI USAGE ERROR` | Graphics API misuse | System library GDI handle issues |
| `HANDLE LEAK` | System handle leaks | OS-level resource leaks |
| `WARNING` | General warnings | Test framework notifications |

### Pattern Matching Syntax

```mermaid
graph LR
    subgraph "Pattern Elements"
        WILDCARD["* (any text)"]
        ELLIPSIS["... (multiple frames)"]
        MODULE["module.dll!function"]
        SYSCALL["system call Name"]
        INSTRUCTION["instruction=opcode pattern"]
    end
    
    subgraph "Matching Process"
        CALLSTACK["Call Stack<br/>Frame Analysis"]
        COMPARE["Pattern Comparison<br/>Top-Down Matching"]
        RESULT["Match Result<br/>Suppress/Report"]
    end
    
    WILDCARD --> COMPARE
    ELLIPSIS --> COMPARE
    MODULE --> COMPARE
    SYSCALL --> COMPARE
    INSTRUCTION --> COMPARE
    
    CALLSTACK --> COMPARE
    COMPARE --> RESULT
```

Sources: [drmemory/suppress-default.win.txt:28-35](), [drmemory/suppress-default.win.txt:102-106](), [tests/gdi.suppress:22-28]()

## Common Suppression Patterns

### System Library Issues

Many suppressions target known issues in Windows system libraries:

**Activation Context Leaks** - Threading-related system allocations that are not properly cleaned up:
```
LEAK
name=default i#286 (activation context leak)
ntdll.dll!Rtl*ActivationContext*
```

**Critical Section Allocations** - System-managed critical sections using internal pointer structures:
```
POSSIBLE LEAK
name=default i#306 (critical section 8-byte-in pointer)
...
ntdll.dll!RtlInitializeCriticalSection
```

### Compiler Runtime Issues

**CRT Mismatches** - Scenarios where different allocation layers are mixed:
```
INVALID HEAP ARGUMENT
name=default i#960 CRT mismatch
MSVCR*.dll!*
```

**MinGW Runtime Issues** - Known problems in MinGW compiler runtime:
```
UNADDRESSABLE ACCESS
name=default i#1134: mingw CRT TlsGetValue after TlsFree
KERNEL*.dll!TlsGetValue
*!__mingwthr_run_key_dtors*
```

### Instruction-Level Suppressions

Some suppressions target specific CPU instructions that exhibit false positives:

**Bit Manipulation** - Instructions that test individual bits but appear as uninitialized reads:
```
UNINITIALIZED READ
name=default i#492 (bit manip)
instruction=test   * $0x??
usp10.dll!DoubleWideCharMappedString::DoubleWideCharMappedString
```

**Beyond-Stack Access** - Deliberate stack manipulation in cryptographic code:
```
UNADDRESSABLE ACCESS
name=default i#462 (write beyond TOS)
instruction=mov    %e?? -> 0xfffffffc(%esp)
CRYPTBASE.dll!AesEncrypt
```

Sources: [drmemory/suppress-default.win.txt:55-63](), [drmemory/suppress-default.win.txt:740-743](), [drmemory/suppress-default.win.txt:164-168](), [drmemory/suppress-default.win.txt:128-132]()

## Test Environment Suppressions

### Deliberate Test Errors

The test suite includes suppressions for intentional errors used to verify Dr. Memory's detection capabilities:

**Race Condition Tests**:
```
UNINITIALIZED READ
name=i#837: deliberate race in test
racecheck*!DoubleCheckedLocking::UseMe
racecheck*!DoubleCheckedLocking::Worker?
```

**Allocation Failure Tests**:
```
WARNING
name=deliberate calloc failure
*!MallocTests_CallocOverflow_Test::TestBody*
```

### Platform-Specific Test Issues

**Windows API Testing** - Issues that arise during system API testing:
```
LEAK
name=i#1140 closed-MessageBox A
KERNELBASE.dll!LocalAlloc
MSCTF.dll!*
```

Sources: [tests/app_suite/default-suppressions.txt:81-89](), [tests/app_suite/default-suppressions.txt:94-108]()

## Suppression Management Process

```mermaid
flowchart TD
    subgraph "Issue Discovery"
        ERROR_REPORT["Error Report<br/>Generated by Dr. Memory"]
        ANALYSIS["Error Analysis<br/>Determine if False Positive"]
        CLASSIFICATION["Classification<br/>System/3rd Party/Test"]
    end
    
    subgraph "Suppression Creation"
        PATTERN_DESIGN["Pattern Design<br/>Create Matching Rules"]
        VALIDATION["Validation<br/>Test Against Known Cases"]
        DOCUMENTATION["Documentation<br/>Add Issue References"]
    end
    
    subgraph "Maintenance"
        ISSUE_TRACKING["Issue Tracking<br/>Link to Bug Reports"]
        PERIODIC_REVIEW["Periodic Review<br/>Remove Fixed Issues"]
        VERSION_UPDATES["Version Updates<br/>OS/Compiler Changes"]
    end
    
    ERROR_REPORT --> ANALYSIS
    ANALYSIS --> CLASSIFICATION
    CLASSIFICATION --> PATTERN_DESIGN
    
    PATTERN_DESIGN --> VALIDATION
    VALIDATION --> DOCUMENTATION
    DOCUMENTATION --> ISSUE_TRACKING
    
    ISSUE_TRACKING --> PERIODIC_REVIEW
    PERIODIC_REVIEW --> VERSION_UPDATES
```

### Issue Reference System

Each suppression includes references to tracked issues:

- **GitHub Issues**: References like `i#286`, `i#337` link to specific bug reports
- **Descriptive Names**: Meaningful names help identify the purpose of each suppression
- **Platform Information**: Version-specific information for OS or compiler issues

### Maintenance Practices

**Regular Review**: Suppressions should be periodically reviewed to determine if underlying issues have been fixed in newer versions of system libraries or compilers.

**Version Tracking**: Platform-specific suppressions may need updates when supporting new OS versions or compiler releases.

**False Negative Risk**: Overly broad suppressions carry the risk of hiding genuine application errors, requiring careful balance in pattern specificity.

Sources: [drmemory/suppress-default.win.txt:25-50](), [tests/app_suite/default-suppressions.txt:25-27]()

## Integration with Dr. Memory Core

The suppression system integrates with Dr. Memory's core error reporting mechanism through pattern matching during the error analysis phase. When an error is detected, the call stack and error characteristics are compared against loaded suppression patterns before generating user-visible reports.

This integration ensures that suppressed errors are filtered out early in the reporting pipeline, maintaining performance while providing clean, actionable error reports focused on genuine application issues.

Sources: [drmemory/suppress-default.win.txt:1-1127](), [tests/app_suite/default-suppressions.txt:21-27]()

---

# Page: Developer Documentation

# Developer Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CMakeLists.txt](docs/CMakeLists.txt)
- [docs/CMake_doxyfile.cmake](docs/CMake_doxyfile.cmake)
- [docs/Doxyfile.in](docs/Doxyfile.in)
- [drsyscall/drsyscall.dox](drsyscall/drsyscall.dox)
- [framework/drmf.dox](framework/drmf.dox)
- [framework/public.h](framework/public.h)
- [umbra/umbra.dox](umbra/umbra.dox)

</details>



## Purpose and Scope

This document provides technical guidance for developers working on the Dr. Memory codebase itself, focusing on documentation generation systems, development workflows, and maintaining the Dr. Memory Framework (DRMF) documentation infrastructure. 

For information about using Dr. Memory or its extensions, see [Dr. Memory Overview](#1). For details on building Dr. Memory from source, see [Build System](#6).

## Documentation Generation System Overview

Dr. Memory uses a sophisticated multi-stage documentation generation system based on Doxygen, with custom CMake scripts for preprocessing and configuration. The system generates both standalone HTML documentation and embeddable web documentation.

### Documentation Build Architecture

```mermaid
flowchart TD
    subgraph "Source Files"
        DOX_SRC[".dox files<br/>main.dox, using.dox, drmf.dox"]
        DOX_IN[".dox.in files<br/>options-base.dox.in"]
        HEADERS["API Headers<br/>framework/public.h<br/>drsyscall/drsyscall.h<br/>umbra/umbra.h"]
        OPTIONS_C["options-docs.c<br/>Option Documentation"]
    end
    
    subgraph "Configuration Generation"
        CMAKE_CPP["CMAKE_CPP_FOR_OPS<br/>C Preprocessor"]
        DOXYFILE_SCRIPT["CMake_doxyfile.cmake<br/>Configuration Script"]
        DOXYFILE_IN["Doxyfile.in<br/>Template"]
    end
    
    subgraph "Build Outputs"
        OPTIONS_DOX["options-docs.dox<br/>Generated Options Docs"]
        DOXYFILE["Doxyfile<br/>Final Configuration"]
        HTML_DOCS["html/index.html<br/>Standalone Documentation"]
        EMBED_DOCS["embed/html/index.html<br/>Embeddable Documentation"]
    end
    
    OPTIONS_C --> CMAKE_CPP
    CMAKE_CPP --> OPTIONS_DOX
    
    DOX_SRC --> DOXYFILE_SCRIPT
    DOX_IN --> DOXYFILE_SCRIPT
    HEADERS --> DOXYFILE_SCRIPT
    OPTIONS_DOX --> DOXYFILE_SCRIPT
    DOXYFILE_IN --> DOXYFILE_SCRIPT
    
    DOXYFILE_SCRIPT --> DOXYFILE
    
    DOXYFILE --> HTML_DOCS
    DOXYFILE --> EMBED_DOCS
```

**Sources:** [docs/CMakeLists.txt:83-130](), [docs/CMake_doxyfile.cmake:82-228](), [docs/Doxyfile.in:1-250]()

The documentation system processes multiple input types:
- **Doxygen source files** (`.dox`) containing documentation content
- **Template files** (`.dox.in`) for dynamic content generation  
- **API headers** with embedded documentation comments
- **Configuration templates** (`Doxyfile.in`) for Doxygen settings

## Doxygen Configuration System

### Configuration Template Processing

The `Doxyfile.in` template uses CMake variable substitution and custom preprocessing to generate platform-specific and tool-specific documentation configurations.

```mermaid
flowchart LR
    subgraph "Template Variables"
        TOOL_VER["TOOL_VERSION=X.Y.Z"]
        FRONT_END["FRONT_END=drmemory"]
        PLATFORM["PLATFORM=Linux"]
        ENABLED_SEC["ENABLED_SECTIONS"]
    end
    
    subgraph "CMake Processing"
        CMAKE_DOXYFILE["CMake_doxyfile.cmake"]
        REPLACE_FUNC["replace_aliases()"]
        CONFIGURE["configure_file()"]
    end
    
    subgraph "Final Configuration"
        FINAL_DOXYFILE["Doxyfile"]
        PROJECT_NAME["PROJECT_NAME = Dr. Memory"]
        INPUT_PATHS["INPUT paths"]
        OUTPUT_DIR["OUTPUT_DIRECTORY"]
    end
    
    TOOL_VER --> CMAKE_DOXYFILE
    FRONT_END --> CMAKE_DOXYFILE
    PLATFORM --> CMAKE_DOXYFILE
    ENABLED_SEC --> CMAKE_DOXYFILE
    
    CMAKE_DOXYFILE --> REPLACE_FUNC
    CMAKE_DOXYFILE --> CONFIGURE
    
    REPLACE_FUNC --> FINAL_DOXYFILE
    CONFIGURE --> FINAL_DOXYFILE
    
    FINAL_DOXYFILE --> PROJECT_NAME
    FINAL_DOXYFILE --> INPUT_PATHS
    FINAL_DOXYFILE --> OUTPUT_DIR
```

**Sources:** [docs/CMake_doxyfile.cmake:102-130](), [docs/Doxyfile.in:47-49](), [docs/Doxyfile.in:135-176]()

### Key Configuration Parameters

| Parameter | Purpose | Configuration |
|-----------|---------|---------------|
| `ALIASES` | Tool-specific text substitution | `TOOL_VERSION=X.Y.Z FRONT_END=drmemory` |
| `ENABLED_SECTIONS` | Conditional documentation sections | `SCOPE_IS_PUBLIC_* TYPE_IS_BOOL_bool` |
| `INPUT` | Documentation source files | `main.dox using.dox options-docs.dox` |
| `PROJECT_NAME` | Generated documentation title | Dynamically set via `toolname_cap_spc` |

**Sources:** [docs/Doxyfile.in:47-49](), [docs/Doxyfile.in:81-86](), [docs/Doxyfile.in:107-108]()

## CMake Build System for Documentation

### Documentation Target Generation

The `generate_html()` macro in `CMakeLists.txt` creates documentation build targets with dependency tracking and custom processing steps.

```mermaid
flowchart TD
    subgraph "Macro Parameters"
        NAME["name: htmldocs/embed_docs"]
        DEST_DIR["dest_dir: build directory"]
        EMBEDDABLE["embeddable: ON/OFF"]
    end
    
    subgraph "Build Steps"
        OPTIONS_CMD["add_custom_command<br/>options-docs.dox.in generation"]
        DOXYFILE_CMD["add_custom_command<br/>Doxyfile generation"]
        HTML_CMD["add_custom_command<br/>HTML generation"]
    end
    
    subgraph "Dependencies"
        DOX_FILES["dox_files: *.dox"]
        HEADERS_DEP["headers: API headers"]
        OPTIONS_DEP["options-docs.c"]
        CMAKE_SCRIPTS["CMake_*.cmake scripts"]
    end
    
    subgraph "Outputs"
        OPTIONS_OUT["options-docs.dox.in"]
        DOXYFILE_OUT["Doxyfile"]
        HTML_OUT["html/index.html"]
        TARGET["Custom Target"]
    end
    
    NAME --> OPTIONS_CMD
    DEST_DIR --> OPTIONS_CMD
    EMBEDDABLE --> OPTIONS_CMD
    
    OPTIONS_DEP --> OPTIONS_CMD
    DOX_FILES --> DOXYFILE_CMD
    HEADERS_DEP --> DOXYFILE_CMD
    CMAKE_SCRIPTS --> DOXYFILE_CMD
    
    OPTIONS_CMD --> OPTIONS_OUT
    DOXYFILE_CMD --> DOXYFILE_OUT
    HTML_CMD --> HTML_OUT
    
    OPTIONS_OUT --> DOXYFILE_CMD
    DOXYFILE_OUT --> HTML_CMD
    HTML_OUT --> TARGET
```

**Sources:** [docs/CMakeLists.txt:83-179](), [docs/CMakeLists.txt:86-94](), [docs/CMakeLists.txt:96-130]()

### Build Target Configuration

The system creates two main documentation targets:

- **`htmldocs`**: Standalone HTML documentation with navigation tree
- **`embed_docs`**: Stripped-down version for web embedding

**Sources:** [docs/CMakeLists.txt:181-190](), [docs/CMakeLists.txt:203-208]()

## Framework Documentation Structure

### DRMF Extension Documentation

The Dr. Memory Framework documentation is organized into modular extension-specific documentation files, each following a consistent structure.

```mermaid
flowchart TD
    subgraph "Core Framework"
        DRMF_DOX["framework/drmf.dox<br/>Framework Overview"]
        PUBLIC_H["framework/public.h<br/>Common API Types"]
    end
    
    subgraph "Extension Documentation"
        DRSYSCALL_DOX["drsyscall/drsyscall.dox<br/>System Call Monitoring"]
        UMBRA_DOX["umbra/umbra.dox<br/>Shadow Memory"]
        DRSYMCACHE_DOX["drsymcache/drsymcache.dox<br/>Symbol Caching"]
        DRFUZZ_DOX["drfuzz/drfuzz.dox<br/>Fuzzing Framework"]
    end
    
    subgraph "Generated Content"
        OPTIONS_DOCS["options-docs.dox<br/>Generated from options-docs.c"]
        API_HEADERS["Extension Headers<br/>drsyscall.h, umbra.h, etc."]
    end
    
    DRMF_DOX --> DRSYSCALL_DOX
    DRMF_DOX --> UMBRA_DOX
    DRMF_DOX --> DRSYMCACHE_DOX
    DRMF_DOX --> DRFUZZ_DOX
    
    PUBLIC_H --> API_HEADERS
    OPTIONS_DOCS --> DRMF_DOX
```

**Sources:** [framework/drmf.dox:36-102](), [docs/CMakeLists.txt:60-66](), [docs/CMake_doxyfile.cmake:210-226]()

### Documentation Page Structure

Each extension follows a standard documentation pattern:

| Section | Purpose | Example |
|---------|---------|---------|
| `\page` directive | Top-level page definition | `\page page_drsyscall Dr. Syscall` |
| Setup section | CMake integration instructions | `find_package(DrMemoryFramework)` |
| API section | Technical API documentation | Event replacement, key features |
| Implementation details | Platform-specific information | System call number handling |

**Sources:** [drsyscall/drsyscall.dox:36-137](), [umbra/umbra.dox:36-106]()

## Development Workflows

### Adding New Extension Documentation

To add documentation for a new DRMF extension:

1. **Create documentation file**: `extension/extension.dox` with standard structure
2. **Update CMake configuration**: Add to `docs/CMakeLists.txt` headers list [docs/CMakeLists.txt:60-66]()
3. **Update Doxygen input**: Add to `docs/CMake_doxyfile.cmake` srclist [docs/CMake_doxyfile.cmake:210-226]()
4. **Update framework page**: Link from `framework/drmf.dox` [framework/drmf.dox:43-54]()

### Documentation Generation Commands

```bash
# Generate standalone documentation
cmake --build . --target htmldocs

# Generate embeddable documentation  
cmake --build . --target embed_docs

# Clean documentation outputs
cmake --build . --target clean
```

### Version and Alias Management

The documentation system uses version-aware alias replacement for tool-specific content:

- **Version substitution**: `TOOL_VERSION=X.Y.Z` → actual version number
- **Tool name replacement**: `drmemory` → `${toolname}` for other tools
- **Platform-specific content**: `PLATFORM=Linux` → Windows/MacOS as needed

**Sources:** [docs/CMake_doxyfile.cmake:155-176](), [docs/CMake_doxyfile.cmake:102-130]()

### Framework API Versioning

The DRMF uses a compatibility-based versioning system defined in `framework/public.h`:

```c
#define DRMF_VERSION_COMPAT ${DRMF_VERSION_COMPAT}
#define DRMF_VERSION_CUR ${DRMF_VERSION_CUR}
```

**Sources:** [framework/public.h:53-57]()

This enables extension compatibility checking and ensures proper API evolution across Dr. Memory releases.