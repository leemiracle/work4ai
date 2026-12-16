<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/drmemory · page 2 System Architecture · fetched 2026-11-16 -->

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

