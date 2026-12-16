<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/drmemory · page 3 Core Components · fetched 2026-11-16 -->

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

