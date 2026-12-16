<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/drmemory · page 1 Dr. Memory Overview · fetched 2026-11-16 -->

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

