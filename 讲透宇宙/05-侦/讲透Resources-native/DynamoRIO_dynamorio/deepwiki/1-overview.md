<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/dynamorio · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [License.txt](License.txt)
- [README](README)
- [README.md](README.md)
- [api/docs/bt.dox](api/docs/bt.dox)
- [api/docs/building.dox](api/docs/building.dox)
- [api/docs/code_style.dox](api/docs/code_style.dox)
- [api/docs/deployment.dox](api/docs/deployment.dox)
- [api/docs/ext.gendox](api/docs/ext.gendox)
- [api/docs/home.dox](api/docs/home.dox)
- [api/docs/intro.dox](api/docs/intro.dox)
- [api/docs/ldstex.dox](api/docs/ldstex.dox)
- [api/docs/release.dox](api/docs/release.dox)
- [api/docs/samples.dox](api/docs/samples.dox)
- [api/docs/test_suite.dox](api/docs/test_suite.dox)
- [api/docs/tool.gendox](api/docs/tool.gendox)
- [api/docs/workflow.dox](api/docs/workflow.dox)
- [api/samples/CMakeLists.txt](api/samples/CMakeLists.txt)
- [api/samples/ssljack.c](api/samples/ssljack.c)
- [clients/drcachesim/README.md](clients/drcachesim/README.md)
- [clients/drcpusim/README.md](clients/drcpusim/README.md)
- [clients/drdisas/drdisas.cpp](clients/drdisas/drdisas.cpp)
- [clients/drdisas/drdisas.dox](clients/drdisas/drdisas.dox)
- [clients/drdisas/test_regdeps.template](clients/drdisas/test_regdeps.template)
- [clients/drdisas/test_simple.template](clients/drdisas/test_simple.template)
- [clients/drdisas/test_syntax.template](clients/drdisas/test_syntax.template)
- [core/CMakeLists.txt](core/CMakeLists.txt)
- [make/DynamoRIOConfig.cmake.in](make/DynamoRIOConfig.cmake.in)
- [make/policies.cmake](make/policies.cmake)
- [make/utils.cmake](make/utils.cmake)
- [make/utils_exposed.cmake](make/utils_exposed.cmake)
- [suite/tests/CMakeLists.txt](suite/tests/CMakeLists.txt)
- [suite/tests/client-interface/attach_blocking.runall](suite/tests/client-interface/attach_blocking.runall)
- [suite/tests/client-interface/ldstex.c](suite/tests/client-interface/ldstex.c)
- [suite/tests/client-interface/ldstex.dll.c](suite/tests/client-interface/ldstex.dll.c)
- [suite/tests/client-interface/ldstex.expect](suite/tests/client-interface/ldstex.expect)
- [suite/tests/linux/infloop.c](suite/tests/linux/infloop.c)
- [suite/tests/runall.cmake](suite/tests/runall.cmake)

</details>



This page provides a high-level introduction to DynamoRIO's architecture and core concepts. DynamoRIO is a dynamic binary instrumentation framework that intercepts and modifies application code at runtime, enabling tools for program analysis, profiling, optimization, and security enforcement.

For details on specific subsystems, see [Core Runtime Architecture](#2), [Instrumentation Framework](#3), [DrMemtrace: Memory Tracing and Cache Simulation](#4), and [Platform-Specific Implementation Details](#5). For information on building clients, see [Developer Reference](#7).

## What is DynamoRIO

DynamoRIO operates as a **process virtual machine**, interposing between an application and the operating system. It maintains complete control over the application's execution by intercepting all instructions before they execute, storing translated code in a **code cache**, and dispatching execution through a central control loop.

Key capabilities:
- **Transparency**: Applications run unmodified on stock operating systems and hardware
- **Efficiency**: Optimized code cache and dispatch mechanisms minimize overhead
- **Comprehensive control**: Every instruction passes through DynamoRIO's instrumentation layer
- **Cross-platform**: Supports Windows, Linux, macOS, and Android on x86, x64, ARM, and AArch64

Sources: [api/docs/intro.dox:40-102](), [core/dynamo.c:1-40]()

## High-Level Architecture

```mermaid
graph TB
    subgraph "Application_Process_Space"
        APP["Application Code<br/>(unmodified)"]
    end
    
    subgraph "DynamoRIO_Core"
        INIT["dynamorio_app_init()<br/>core/dynamo.c"]
        DISPATCH["d_r_dispatch loop<br/>core/dispatch.c"]
        BUILD["build_basic_block_fragment()<br/>core/fragment.c"]
        FCACHE["Code Cache (fcache_enter/fcache_return)<br/>core/fcache.c"]
    end
    
    subgraph "Instrumentation_Layer"
        EVENTS["Event Callbacks (dr_register_bb_event)<br/>core/lib/instrument.c"]
        CLIENT["Client Tool"]
    end
    
    subgraph "Architecture_Layer"
        DECODE["decode/encode/mangle<br/>core/ir/"]
        ARCHX86["x86 Implementation<br/>core/arch/x86/"]
        ARCHARM["ARM Implementation<br/>core/arch/arm/"]
        AARCH64["AArch64 Implementation<br/>core/arch/aarch64/"]
        RISCV["RISC-V Implementation<br/>core/arch/riscv64/"]
    end
    
    subgraph "OS_Interface"
        OSSYS["System Call Interception<br/>core/unix/os.c, core/win32/os.c"]
        SIGNAL["Signal/Exception Handling<br/>core/unix/signal.c, core/win32/callback.c"]
    end
    
    APP -->|"enters DR"| INIT
    INIT -->|"start execution"| DISPATCH
    DISPATCH -->|"fragment miss"| BUILD
    BUILD -->|"emit event (instrument)"| EVENTS
    EVENTS -->|"client modifies IR"| CLIENT
    CLIENT -->|"return"| BUILD
    BUILD -->|"encode and mangle"| DECODE
    DECODE -->|"arch-specific decode/encode"| ARCHX86
    DECODE -->|"arch-specific decode/encode"| ARCHARM
    DECODE -->|"arch-specific decode/encode"| AARCH64
    DECODE -->|"arch-specific decode/encode"| RISCV
    ARCHX86 -->|"store translated code"| FCACHE
    ARCHARM -->|"store translated code"| FCACHE
    AARCH64 -->|"store translated code"| FCACHE
    RISCV -->|"store translated code"| FCACHE
    FCACHE -->|"execute code cache"| APP
    APP -->|"syscall/signal"| OSSYS
    APP -->|"exception"| SIGNAL
    OSSYS -->|"intercept"| DISPATCH
    SIGNAL -->|"intercept"| DISPATCH
```

Sources: [CMakeLists.txt:1-50](), [core/dynamo.c:40-100](), [core/dispatch.c:40-80](), [core/fragment.c:1-140]()

## Core Execution Model

DynamoRIO's execution model centers on a **code cache** and **dispatch loop**:

### Initialization and Startup

The entry point is `dynamorio_app_init()` in [core/dynamo.c:800-920](), which:
1. Initializes global data structures via `d_r_dynamo_start()` [core/dynamo.c:1500-1600]()
2. Sets up OS-specific interception via `d_r_os_init()` ([core/unix/os.c:900-1010](), [core/win32/os.c:200-330]())
3. Configures runtime options via `options_init()` [core/options.c:1-100]()
4. Establishes the code cache via `fcache_init()` [core/fcache.c:1-100]()
5. Transfers control to the dispatch loop function `d_r_dispatch()` [core/dispatch.c:100-230]()

### Dispatch Loop Execution Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Dispatch as "d_r_dispatch<br/>core/dispatch.c"
    participant Fragment as "fragment_lookup<br/>core/fragment.c"
    participant Build as "build_basic_block_fragment<br/>core/fragment.c"
    participant Client as "Client Events<br/>core/lib/instrument.c"
    participant Cache as "fcache_enter<br/>core/fcache.c"
    
    App->>Dispatch: Control transfer (next_tag)
    Dispatch->>Fragment: fragment_lookup(tag)
    
    alt Fragment found
        Fragment-->>Dispatch: fragment_t*
        Dispatch->>Cache: fcache_enter(fragment)
        Cache->>App: Execute cached code
    else Fragment miss
        Dispatch->>Build: build_basic_block_fragment()
        Build->>Build: decode instructions
        Build->>Client: dr_emit_instrumentation_event()
        Client->>Client: Modify instrlist_t (IR)
        Client-->>Build: Modified instructions
        Build->>Build: encode and mangle
        Build->>Cache: store fragment
        Cache-->>Dispatch: fragment_t*
        Dispatch->>Cache: fcache_enter(fragment)
        Cache->>App: Execute cached code
    end
    
    App->>Dispatch: Exit stub or syscall
```

Sources: [core/dispatch.c:100-400](), [core/fragment.c:1-140](), [core/fcache.c:1-100]()

### Key Data Structures

| Structure          | Location               | Purpose                                            |
|--------------------|------------------------|----------------------------------------------------|
| `dcontext_t`       | [core/globals.h:500-720]()  | Thread-local execution context with registers, flags, and fragment cache |
| `fragment_t`       | [core/fragment.h:1-160]()   | Metadata for a cached code fragment (basic block or trace)       |
| `instrlist_t`      | [core/ir/instrlist.c:1-60]()| Linked list representing an instruction sequence (IR)             |
| `fcache_t`         | [core/fcache.h:1-120]()     | Data structure managing the code cache memory regions             |
| `vm_area_t`        | [core/vmareas.h:1-100]()   | Keeps track of virtual memory areas and executable regions         |

Sources: [core/globals.h:500-900](), [core/fragment.h:1-200](), [core/ir/instrlist.c:1-60](), [core/fcache.h:1-120]()

## Major Subsystems

### Code Cache Management

The code cache, managed in `core/fcache.c`, stores translated application code fragments:

- **Basic blocks**: Single-entry sequences of instructions ending in control flow
- **Traces**: Frequently executed sequences stitched together for performance
- Supports **private caches** (per-thread) and **shared caches** (process-wide)
- Fragment lookup is implemented with hashtables for quick execution transfer in [core/fragment.c:500-650]()

### Instruction Representation Layer (IR)

DynamoRIO uses an architecture-neutral IR for instruction manipulation:

```mermaid
graph LR
    Native["Native Binary (x86/ARM/RISCV)"]
    Decode["Decoder core/ir/decode.c"]
    Instr["instr_t core/ir/instr.c"]
    Opnd["opnd_t core/ir/opnd.c"]
    InstrList["instrlist_t core/ir/instrlist.c"]
    Client["Client Tool"]
    Encode["Encoder core/ir/encode.c"]
    
    Native -->|decode| Decode
    Decode --> Instr
    Instr --> Opnd
    Instr --> InstrList
    InstrList -->|event| Client
    Client -->|modify IR| InstrList
    InstrList --> Encode
    Encode --> Native
```

- `instr_t`: Abstract instruction type [core/ir/instr.c:1-140]()
- `opnd_t`: Abstract operand type (registers, immediates, memory) [core/ir/opnd.c:1-60]()
- `instrlist_t`: Linked list of instructions [core/ir/instrlist.c:1-60]()

Architecture-specific implementations for decode/encode occur in directories:
- x86: [core/arch/x86/]()
- ARM: [core/arch/arm/]()
- AArch64: [core/arch/aarch64/]()
- RISC-V: [core/arch/riscv64/]()

Sources: [core/ir/instr.c:1-140](), [core/ir/decode.c:1-100](), [core/ir/instrlist.c:1-60]()

### System Call and Signal Interception

**Unix/Linux** uses signal handlers and syscall interception implemented in [core/unix/signal.c]() and [core/unix/os.c]().

- `main_signal_handler()` handles signals raised during execution, enabling DynamoRIO to regain control [core/unix/signal.c:270-310]()
- System calls intercepted via vsyscall/vdso interface hooking [core/unix/os.c:410-460]()
- Thread creation hooked via clone syscall interception [core/unix/os.c:2500-2700]()

**Windows** intercepts system calls and exceptions via user-mode callback hooks:

- Trampolines hooking dispatcher functions like `KiUserCallbackDispatcher` and APCs [core/win32/callback.c:120-160]()
- Exception handling hooks for structured exception dispatching [core/win32/callback.c:160-200]()
- System calls intercepted using user-mode trampolines [core/win32/syscall.c]()

Sources: [core/unix/signal.c:1-300](), [core/win32/callback.c:100-200](), [core/unix/os.c:380-460]()

### Thread Management

Threads are tracked in a global `all_threads` hashtable, keyed by thread ID [core/dynamo.c:270-290](). Key steps:

- Unix thread creation intercepted via `clone` syscall in [core/unix/os.c:2500-2700]()
- Windows thread creation intercepted via NtCreateThread-related APIs [core/win32/os.c:400-500]()
- Per-thread context (`dcontext_t`) allocated in `create_new_dynamo_context()` [core/dynamo.c:2000-2150]()
- TLS managed through OS-specific mechanisms in [core/unix/tls.c]() and [core/win32/os.c:130-160]()
- Synchronization ensured with `thread_initexit_lock` [core/dynamo.c:280-300]()

Sources: [core/dynamo.c:270-290](), [core/unix/os.c:2500-2800](), [core/win32/os.c:130-160]()

### Memory Management

- **Heap management** uses virtual memory heaps (`vmm_heap_t`) and committed heap units (`heap_unit_t`) to supply dynamic memory for code and data in [core/heap.c:1-120]()
- Thread-local heaps reduce lock contention during allocations
- Special heaps for fixed-size allocations and fragmentation control

- **Virtual Memory Areas** tracked by `vm_area_t` structures in [core/vmareas.c:1-110]()
- Tracks executable regions, handles code discovery, and detects self-modifying code

Sources: [core/heap.c:1-140](), [core/vmareas.c:1-110]()

## Client Instrumentation API

Clients extend DynamoRIO by registering callbacks on various runtime events to observe and modify instruction streams:

| Event                          | Location                      | Purpose                                    |
|--------------------------------|-------------------------------|--------------------------------------------|
| `dr_register_bb_event()`        | [core/lib/instrument.c:100-200]() | Called for each basic block before caching |
| `dr_register_trace_event()`     | [core/lib/instrument.c:200-300]() | Invoked during trace formation             |
| `dr_register_module_load_event()` | [core/lib/module_api.c:1-100]()  | Called on module load events                |
| `dr_register_thread_init_event()` | [core/lib/instrument.c:300-400]() | Called on thread creation                   |
| `dr_register_pre_syscall_event()` | [core/lib/instrument.c:400-500]() | Called before system calls                  |

Instrumentation events are fired from `instrument_basic_block()` during fragment building [core/lib/instrument.c:1000-1150]().

Sources: [core/lib/instrument.c:100-500](), [core/fragment.c:1500-1600]()

## Platform Support

```mermaid
graph TB
    subgraph "Operating_Systems"
        LINUX["Linux<br/>core/unix/os.c"]
        WINDOWS["Windows<br/>core/win32/os.c"]
        MACOS["macOS (in progress)<br/>core/unix/os.c"]
        ANDROID["Android<br/>core/unix/os.c"]
    end
    
    subgraph "Architectures"
        X86["x86/x64<br/>core/arch/x86/"]
        ARM32["ARM 32-bit<br/>core/arch/arm/"]
        AARCH64["AArch64<br/>core/arch/aarch64/"]
        RISCV["RISC-V 64-bit<br/>core/arch/riscv64/"]
    end
    
    subgraph "Build System"
        CMAKE["CMakeLists.txt"]
        CONFIG["DynamoRIOConfig.cmake"]
    end
    
    LINUX -.supports.-> X86
    LINUX -.supports.-> ARM32
    LINUX -.supports.-> AARCH64
    LINUX -.supports.-> RISCV
    WINDOWS -.supports.-> X86
    MACOS -.supports.-> X86
    MACOS -.supports.-> AARCH64
    ANDROID -.supports.-> ARM32
    ANDROID -.supports.-> AARCH64
    
    CMAKE -->|"configures platforms"| LINUX
    CMAKE -->|"configures platforms"| WINDOWS
    CMAKE -->|"configures platforms"| MACOS
    CONFIG -->|"exports config info"| CMAKE
```

Platform-specific code organization:
- OS abstraction layers in [core/unix/] vs [core/win32/] directories
- Architecture-specific implementations in [core/arch/x86/](), [core/arch/arm/](), [core/arch/aarch64/](), and [core/arch/riscv64/]()
- Shared system components (dispatch, fragment, fcache, contexts) in [core/]

Target platform detection and build control defined in [CMakeLists.txt:195-360]().

Sources: [CMakeLists.txt:195-360](), [core/unix/os.c:1-50](), [core/win32/os.c:1-50]()

## Build System Architecture

The build system uses CMake and produces libraries and tools.

| Target          | Type           | Purpose                                      |
|-----------------|----------------|----------------------------------------------|
| `dynamorio`     | Shared library | Core DynamoRIO runtime (e.g., dynamorio.dll, libdynamorio.so) |
| `drmemfuncs`    | Static library | Custom memory functions for auxiliary tools [core/CMakeLists.txt:129-134]() |
| `drlibc`        | Static library | libc replacement code for internal use [core/CMakeLists.txt:142-178]() |
| `drdecode`      | Static library | Standalone instruction decoder library       |
| Extensions      | Shared libraries | Extensions such as drwrap, drmgr, drreg, drutil under [ext/] |

Clients are integrated using `configure_DynamoRIO_client()` defined in [make/DynamoRIOConfig.cmake.in:150-160]().

Sources: [CMakeLists.txt:1-100](), [core/CMakeLists.txt:1-50](), [make/DynamoRIOConfig.cmake.in:1-100]()

## Initialization Sequence

### Process Startup (Unix)

1. `_init()` or `our_init()` are invoked by the OS loader [core/unix/os.c:795-813]()
2. `dynamorio_app_init()` initializes core runtime structures and interception [core/dynamo.c:800-920]()
3. `dynamorio_app_take_over()` engages control over the application [core/dynamo.c:1000-1100]()
4. Control enters the dispatch loop `d_r_dispatch()` [core/dispatch.c:100-150]()

### Process Startup (Windows)

1. `DllMain(DLL_PROCESS_ATTACH)` is called on library load [core/win32/os.c:301-350]()
2. Early injection hooks installed [core/win32/os.c:250-300]()
3. `dynamorio_app_init()` performs runtime initialization [core/dynamo.c:800-920]()
4. Callback interceptor init `callback_init()` is called [core/win32/callback.c:200-300]()

### Thread Initialization

- Thread creation intercepted (e.g., `clone` syscall on Unix, `NtCreateThread` on Windows) [core/unix/os.c:2500-2700](), [core/win32/os.c:400-500]()
- `dynamo_thread_init()` creates a `dcontext_t` for each thread [core/dynamo.c:2000-2150]()
- Threads enter dispatch loop on first execution [core/dispatch.c:100-150]()

Sources: [core/unix/os.c:795-813](), [core/win32/os.c:301-350](), [core/dynamo.c:800-1100]()

---

For more comprehensive design details, see [DynamoRIO Design Philosophy](#1.1). For supported platform specifics, see [Supported Platforms](#1.2).

Sources:  
- [api/docs/intro.dox:40-102]()  
- [core/dynamo.c:1-40, 800-920, 1500-1600, 2000-2150]()  
- [core/dispatch.c:100-400]()  
- [core/fragment.c:1-140]()  
- [core/fcache.c:1-100]()  
- [core/globals.h:500-900]()  
- [core/fragment.h:1-200]()  
- [core/ir/instr.c:1-140]()  
- [core/ir/opnd.c:1-60]()  
- [core/ir/instrlist.c:1-60]()  
- [core/unix/os.c:2500-2700, 380-460, 795-813, 900-1010]()  
- [core/win32/os.c:130-160, 200-350, 400-500]()  
- [core/win32/callback.c:100-200, 200-300]()  
- [core/unix/signal.c:1-310]()  
- [core/lib/instrument.c:100-500, 1000-1150]()  
- [core/CMakeLists.txt:1-50, 129-178, 195-360]()  
- [make/DynamoRIOConfig.cmake.in:1-100, 150-160]()

---

