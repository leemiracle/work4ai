<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/dynamorio · page 7 Developer Reference · fetched 2026-11-16 -->

# Developer Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/fcache.c](core/fcache.c)
- [core/heap.c](core/heap.c)
- [core/heap.h](core/heap.h)
- [core/lib/globals_shared.h](core/lib/globals_shared.h)
- [core/options.c](core/options.c)
- [core/optionsx.h](core/optionsx.h)
- [ext/drmgr/drmgr.c](ext/drmgr/drmgr.c)
- [ext/drmgr/drmgr.dox](ext/drmgr/drmgr.dox)
- [ext/drmgr/drmgr.h](ext/drmgr/drmgr.h)
- [ext/drutil/drutil.c](ext/drutil/drutil.c)
- [ext/drutil/drutil.h](ext/drutil/drutil.h)
- [make/configure.cmake.h](make/configure.cmake.h)
- [suite/tests/client-interface/drmgr-test.c](suite/tests/client-interface/drmgr-test.c)
- [suite/tests/client-interface/drmgr-test.dll.c](suite/tests/client-interface/drmgr-test.dll.c)
- [suite/tests/client-interface/drmgr-test.templatex](suite/tests/client-interface/drmgr-test.templatex)
- [suite/tests/client-interface/drutil-test.dll.c](suite/tests/client-interface/drutil-test.dll.c)

</details>



This document serves as a high-level reference for developers extending or modifying the DynamoRIO core. It provides an overview of internal systems, from the configuration engine to architecture-specific hooks, and links to detailed child pages for advanced implementation topics.

## Core Architecture Overview

DynamoRIO operates as a process virtual machine, intercepting application execution and redirecting it into a managed code cache. This process involves several tightly coupled subsystems:

```mermaid
graph TD
    subgraph "Core Execution Engine"
        Dispatch["d_r_dispatch() [core/dispatch.c]"]
        Cache["Code Cache [core/fcache.c]"]
        Frag["Fragment Manager [core/fragment.c]"]
    end

    subgraph "System Support"
        Options["Options System [core/options.c]"]
        Heap["Heap Manager [core/heap.c]"]
        Arch["ISA Abstraction [core/ir/]"]
    end

    subgraph "External Interfaces"
        API["Instrumentation API [core/lib/instrument.c]"]
        Ext["Extensions [ext/]"]
    end

    Dispatch --> Cache
    Dispatch --> Frag
    Dispatch --> Options
    Dispatch --> Heap
    Cache --> Arch
    API --> Ext
```

Sources: [core/dispatch.c:1-50](), [core/fcache.c:39-45](), [core/fragment.c:1-30](), [core/options.c:37-41](), [core/heap.c:39-40]().

## Subsystem Details

### Configuration and Options System
DynamoRIO uses a sophisticated multi-include pattern in `core/optionsx.h` to define runtime parameters. This allows the same file to generate the `options_t` structure, default value initializations, and command-line parsing logic. Options are categorized as `STATIC` (fixed at startup) or `DYNAMIC` (modifiable during execution via the `DYNAMO_OPTION` macro).

For details, see [Configuration and Options System](#7.1).

Sources: [core/optionsx.h:44-59](), [core/options.c:129-137](), [core/options.c:166-172]().

### Adding New Instruction Set Architectures
Support for various ISAs (x86, ARM, AArch64, RISC-V) is abstracted through an internal Instruction Representation (IR). Adding a new ISA requires implementing a codec (decoder/encoder), often using automated table generation scripts like `codec.py` for AArch64 or `arm_table_gen.pl` for ARM.

For details, see [Adding New Instruction Set Architectures](#7.2).

Sources: [core/lib/globals_shared.h:61-75](), [make/configure.cmake.h:48-53]().

### Creating Client Tools
Clients are the primary way to extend DynamoRIO functionality. The framework provides a `dr_client_main` entry point and an extensive event-based API. Developers use CMake integration via `configure_DynamoRIO_client` to manage dependencies and build configurations.

For details, see [Creating Client Tools](#7.3).

Sources: [ext/drmgr/drmgr.h:129-145](), [suite/tests/client-interface/drmgr-test.dll.c:90-110]().

### Self-Protection and Security
DynamoRIO employs a `SELFPROT` mechanism to protect its own code and data from being overwritten by the application it monitors. This includes managing memory protection levels (read-only vs. writable) for internal structures and interception code buffers.

For details, see [Self-Protection and Security](#7.4).

Sources: [core/heap.c:151-157](), [core/heap.h:117-132]().

## Extension Ecosystem (Ext)

Beyond the core API, DynamoRIO includes a library of extensions in the `ext/` directory that simplify common instrumentation tasks.

| Extension | Primary Role | Key Code Entities |
|-----------|--------------|-------------------|
| `drmgr` | Multi-instrumentation coordination | `drmgr_register_bb_app2app_event` [ext/drmgr/drmgr.c:108-131]() |
| `drreg` | Register reservation and spill management | `drreg_reserve_register` |
| `drutil` | Memory reference and ISA utilities | `drutil_insert_get_mem_addr` [ext/drutil/drutil.c:199-203]() |
| `drx` | Soft-kill and buffer management | `drx_buf_insert_load_buf_ptr` |

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Coord["Instrumentation Coordination"]
        Mem["Memory Utilities"]
        Reg["Register Management"]
    end

    subgraph "Code Entity Space"
        Coord --> drmgr_c["ext/drmgr/drmgr.c"]
        Mem --> drutil_c["ext/drutil/drutil.c"]
        Reg --> drreg_c["ext/drreg/drreg.c"]
    end
```

Sources: [ext/drmgr/drmgr.h:59-114](), [ext/drutil/drutil.h:1-50]().

## Memory Management

DynamoRIO implements a custom heap manager to maintain transparency and avoid re-entrancy issues with application-level `malloc`. It manages virtual memory through `vmm_heap_t` and provides thread-local vs. global allocation pools.

- **Global Heap**: Used for shared structures [core/heap.c:206-213]().
- **Thread-Local Heap**: Used for private thread data to reduce lock contention [core/heap.c:194-196]().
- **Special Heaps**: Reachable memory for x64 displacements [core/heap.h:103-114]().

Sources: [core/heap.c:70-102](), [core/heap.h:45-77]().

## Execution Control Flow

The dispatcher loop is the heart of the runtime, transitioning between the application context and the code cache.

```mermaid
sequenceDiagram
    participant App as "Application Context"
    participant Disp as "d_r_dispatch() [core/dispatch.c]"
    participant Frag as "Fragment Manager [core/fragment.c]"
    participant Cache as "fcache_t [core/fcache.c]"

    App->>Disp: Context Switch (Interruption/Syscall)
    Disp->>Frag: fragment_lookup()
    alt Fragment Exists
        Frag-->>Disp: fragment_t*
    else Missing
        Disp->>Frag: build_basic_block_fragment()
    end
    Disp->>Cache: dispatch_enter_fcache()
    Cache->>App: Execute Managed Code
```

Sources: [core/fcache.c:56-65](), [core/heap.c:104-143]().

---

