# Page: Overview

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

# Page: DynamoRIO Design Philosophy

# DynamoRIO Design Philosophy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [api/docs/bt.dox](api/docs/bt.dox)
- [api/docs/intro.dox](api/docs/intro.dox)
- [api/docs/release.dox](api/docs/release.dox)
- [api/docs/samples.dox](api/docs/samples.dox)
- [api/samples/CMakeLists.txt](api/samples/CMakeLists.txt)
- [api/samples/ssljack.c](api/samples/ssljack.c)
- [core/CMakeLists.txt](core/CMakeLists.txt)
- [core/arch/aarch64/emit_utils.c](core/arch/aarch64/emit_utils.c)
- [core/arch/aarchxx/mangle.c](core/arch/aarchxx/mangle.c)
- [core/arch/arch.c](core/arch/arch.c)
- [core/arch/arch.h](core/arch/arch.h)
- [core/arch/arch_exports.h](core/arch/arch_exports.h)
- [core/arch/arm/emit_utils.c](core/arch/arm/emit_utils.c)
- [core/arch/emit_utils_shared.c](core/arch/emit_utils_shared.c)
- [core/arch/interp.c](core/arch/interp.c)
- [core/arch/mangle_shared.c](core/arch/mangle_shared.c)
- [core/arch/x86/emit_utils.c](core/arch/x86/emit_utils.c)
- [core/arch/x86/mangle.c](core/arch/x86/mangle.c)
- [core/fcache.c](core/fcache.c)
- [core/heap.c](core/heap.c)
- [core/heap.h](core/heap.h)
- [core/lib/globals_shared.h](core/lib/globals_shared.h)
- [core/lib/instrument.c](core/lib/instrument.c)
- [core/lib/instrument.h](core/lib/instrument.h)
- [core/options.c](core/options.c)
- [core/optionsx.h](core/optionsx.h)
- [core/translate.c](core/translate.c)
- [make/DynamoRIOConfig.cmake.in](make/DynamoRIOConfig.cmake.in)
- [make/configure.cmake.h](make/configure.cmake.h)
- [make/policies.cmake](make/policies.cmake)
- [make/utils.cmake](make/utils.cmake)
- [make/utils_exposed.cmake](make/utils_exposed.cmake)
- [suite/tests/CMakeLists.txt](suite/tests/CMakeLists.txt)

</details>



This document outlines the core design principles that guide DynamoRIO's architecture and implementation. It explains how the system achieves transparency, efficiency, a robust code cache architecture, and its instrumentation model. This foundational understanding supports the detailed technical documents describing the system’s components and APIs.

---

## Core Design Principles

DynamoRIO's design addresses the challenge of safely and efficiently instrumenting arbitrary unmodified applications at runtime. The following four principles underlie the entire system:

```mermaid
graph TD
    subgraph "CoreDesignPrinciples"
        Transparency["Transparency<br/>Preserve app behavior"]
        Efficiency["Efficiency<br/>Minimize runtime overhead"]
        CodeCache["Code Cache Architecture<br/>Fragment-based, dynamic translation"]
        Instrumentation["Instrumentation Model<br/>Event-based, fine-grained control"]
    end

    Transparency --> Implementation1["Register and memory state preservation"]
    Transparency --> Implementation2["Stack and resource isolation"]
    Transparency --> Implementation3["Signal and exception transparency"]

    Efficiency --> Implementation4["Direct fragment linking"]
    Efficiency --> Implementation5["Trace formation and caching"]
    Efficiency --> Implementation6["Optimized dispatch loop"]

    CodeCache --> Implementation7["Fragment_t structures"]
    CodeCache --> Implementation8["Separate caches: basic blocks and traces"]
    CodeCache --> Implementation9["Fragment hashtables and replacement policies"]

    Instrumentation --> Implementation10["Client API with event callbacks"]
    Instrumentation --> Implementation11["Multi-client support and priority chains"]
    Instrumentation --> Implementation12["Instruction representation (instr_t, opnd_t)"]
```

*Sources: core/lib/instrument.c:39-151, core/dispatch.c:115-243, api/docs/intro.dox:86-145*

---

## Transparency

Transparency means DynamoRIO does not alter the original application's semantics or behavior except as explicitly intended by instrumentation clients. This includes:

- **Preserving Application State:** All architectural registers, flags, and memory states as seen by the application are saved and restored precisely during context switches into and out of DynamoRIO code.
- **Isolating Runtime Resources:** DynamoRIO manages separate stacks, heaps, and TLS areas for itself to avoid interfering or clashing with application resources.
- **Signal and Exception Fidelity:** The system transparently forwards OS signals, exceptions, and interrupts with reconstructed application contexts to maintain observed behaviors.
- **Thread and Process Correctness:** Creation, synchronization, and termination of threads and processes are handled without violating application assumptions.

Key implementation points involve careful interception of context on entry points, saving/restoring dcontext_t structures, and emulating OS behavior when required.

```mermaid
flowchart TD
    AppThread["Application Thread"]
    DRCtxSwitch["Context Switch\nSave/Restore dcontext_t"]
    DRCode["DynamoRIO Runtime Code"]
    HostOS["Operating System"]

    AppThread -->|Jump to code cache| DRCtxSwitch
    DRCtxSwitch --> DRCode
    DRCode --> DRCtxSwitch
    DRCtxSwitch -->|Restore registers| AppThread

    HostOS -->|Signal/Exception| DRCtxSwitch
    DRCtxSwitch -->|Forward with app context| AppThread
```

*Sources: core/win32/callback.c:280-525, core/synch.c:120-150, core/dynamo.c:600-670*

---

## Efficiency

DynamoRIO minimizes instrumentation overhead by employing:

- **Code Caching:** Translated and instrumented fragments are cached, avoiding repeated translation for hot code paths.
- **Direct Fragment Linking:** Targets inside the cache link directly to one another, bypassing dispatcher overhead on common paths.
- **Trace Formation:** Frequently executed sequences of basic blocks are combined into single trace fragments for greater performance.
- **Lean Dispatch Loop:** The core dispatch loop is highly optimized in assembly and caches indirect branch lookups to minimize transitions costs.

This design allows instrumentation with minimal interruption to native execution speed.

```mermaid
flowchart LR
    AppCode["Application Original Code"]
    Dispatch["DynamoRIO Dispatcher Loop"]
    CacheLookup["Fragment Lookup"]
    CacheHit["Execute Cached Fragment"]
    CacheMiss["Translate & Instrument Fragment"]
    Link["Direct Fragment Linking"]
    TraceBuilder["Trace Formation"]

    AppCode --> Dispatch
    Dispatch --> CacheLookup
    CacheLookup -->|Hit| CacheHit
    CacheLookup -->|Miss| CacheMiss
    CacheMiss --> TraceBuilder
    TraceBuilder --> CacheHit
    CacheHit --> Link
    Link --> Dispatch
```

*Sources: core/dispatch.c:115-145, core/dispatch.c:195-243, api/docs/intro.dox:130-150*

---

## Code Cache Architecture

DynamoRIO's code cache is fragment-based and organized to optimize reuse and linking:

- **fragment_t Structures:** Represent a piece of instrumented code, typically a basic block or trace.
- **Separate Caches:** Includes basic block cache and trace cache, specialized for different granularity.
- **Fragment Hashtables:** Efficiently locate previously translated fragments for reuse.
- **Replacement Policy:** FIFO/free-list schemes reclaim code cache when full, supporting coarse grained units to handle large blocks efficiently.

The code cache also maintains metadata for each fragment, enabling fast dispatch, linking, and cleanup.

```mermaid
graph TD
    subgraph CodeCache
        FragHashTable["Fragment Hashtable\n(fragment_lookup_fragment_t)"]
        BasicBlockCache["Basic Block Cache\n(fragment_t)"]
        TraceCache["Trace Cache\n(trace_t)"]
        ReplacementList["FIFO / Free List Replacement"]
    end

    Dispatch --> FragHashTable
    FragHashTable -->|Hit| BasicBlockCache
    FragHashTable -->|Miss| TraceCache
    TraceCache --> ReplacementList
    BasicBlockCache --> ReplacementList
```

*Sources: core/fcache.c:50-125, core/fragment.h:40-130, core/heap.c:100-155*

---

## Instrumentation Model

DynamoRIO exposes an event-based instrumentation model with fine-grained control:

- **Client API with Event Callbacks:** Clients register functions to be called on events such as basic block creation, module load, thread start/exit, and system calls.
- **Multi-client Support:** Multiple instrumentation clients can be active simultaneously, with prioritized callback invocation (last registered called first).
- **Instruction Representation:** Clients manipulate code at instruction level with `instr_t` and `opnd_t` abstractions for well-structured IR.
- **Modularity:** Architecture-specific instruction decoding, encoding, and mangling allow transparent support across ISAs.

Client code can modify or insert instructions before execution, enabling profiling, instrumentation, or security checks dynamically.

```mermaid
flowchart TD
    Client["Instrumentation Client"]
    DRCore["DynamoRIO Core"]
    EventReg["dr_register_*_event()"]
    EventCallbacks["Callback Lists"]
    BBCreation["Basic Block/Trace Creation"]
    InstructionReuse["Instruction Manipulation\n(instr_t, opnd_t)"]

    Client -->|Register| EventReg
    EventReg --> EventCallbacks
    DRCore --> BBCreation
    BBCreation --> EventCallbacks
    EventCallbacks --> Client
    DRCore --> InstructionReuse
    InstructionReuse --> Client
```

*Sources: core/lib/instrument.c:120-230, api/docs/intro.dox:200-280*

---

## Summary Diagram: Natural Language Concepts to Code Entities

```mermaid
graph LR
    subgraph "DynamoRIO System (Natural Language)"
        TransparencyNode["Transparency Principle"]
        EfficiencyNode["Efficiency Principle"]
        CodeCacheNode["Code Cache Architecture"]
        InstrumentationNode["Instrumentation Model"]
    end

    subgraph "DynamoRIO Implementation (Code Entities)"
        dcontext_t["dcontext_t\n(Register & Memory State)"]
        fragment_t["fragment_t\n(Code Fragments)"]
        fcache_t["fcache_t\n(Code Cache Manager)"]
        dr_register_events["dr_register_*_event()\n(Event Registration API)"]
        instr_t["instr_t\n(Instruction IR)"]
        dispatch_loop["d_r_dispatch()\n(Dispatcher Loop)"]
        dispatch_cache_lookup["fragment_lookup_fragment_t\n(Fragment Lookup)"]
    end

    TransparencyNode --> dcontext_t
    EfficiencyNode --> dispatch_loop
    EfficiencyNode --> dispatch_cache_lookup
    CodeCacheNode --> fragment_t
    CodeCacheNode --> fcache_t
    InstrumentationNode --> dr_register_events
    InstrumentationNode --> instr_t
```

*Sources: core/lib/instrument.c:34-230, core/dispatch.c:105-200, core/fcache.c:60-130*

---

## In-Depth: Data Flow in Instrumentation and Dispatch

```mermaid
sequenceDiagram
    participant AppCode as Application Code
    participant DR as DynamoRIO Core
    participant Cache as Code Cache
    participant Client as Instrumentation Client

    AppCode->>DR: Transfer Control (via fcache_enter)
    DR->>Cache: Lookup fragment (fragment_lookup_fragment_t)
    alt Fragment Found
        Cache-->>DR: Fragment pointer (fragment_t)
        DR->>DR: Execute fragment code
    else Fragment Not Found
        DR->>DR: Translate & Instrument (using instr_t)
        DR->>Cache: Insert new fragment (fcache_t)
    end
    DR->>Client: Invoke event callbacks (e.g., basic_block_app2app_event)
    Client-->>DR: Modify instructions (instrlist_t)
    DR->>AppCode: Return Control
```

This sequence shows the interaction between the application, DynamoRIO's code cache, and the instrumentation clients during execution.

*Sources: core/lib/instrument.c:75-150, core/dispatch.c:130-170*

---

# References and Further Reading

- [Instrumentation Interface and Callback Management](core/lib/instrument.c:30-250)  
- [Code Cache Management and Fragment Structures](core/fcache.c:40-130)  
- [Dispatcher and Execution Control](core/dispatch.c:100-250)  
- [Instruction Representation and Manipulation](core/instr.h, core/lib/instrument.c)  
- [Overview and Conceptual Introduction](api/docs/intro.dox)  

---

This design philosophy establishes DynamoRIO as a performant, transparent, and extensible dynamic binary instrumentation system capable of working reliably across diverse platforms and architectures.

Sources:  
core/lib/instrument.c:1-250(), core/dispatch.c:100-250(), core/fcache.c:40-130(), api/docs/intro.dox:80-150(), core/win32/callback.c:280-525()

---

# Page: Supported Platforms

# Supported Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/are-format-checks-disabled/action.yml](.github/actions/are-format-checks-disabled/action.yml)
- [.github/workflows/ci-aarchxx-cross.yml](.github/workflows/ci-aarchxx-cross.yml)
- [.github/workflows/ci-aarchxx.yml](.github/workflows/ci-aarchxx.yml)
- [.github/workflows/ci-clang-format.yml](.github/workflows/ci-clang-format.yml)
- [.github/workflows/ci-docs.yml](.github/workflows/ci-docs.yml)
- [.github/workflows/ci-osx.yml](.github/workflows/ci-osx.yml)
- [.github/workflows/ci-package.yml](.github/workflows/ci-package.yml)
- [.github/workflows/ci-riscv64.yml](.github/workflows/ci-riscv64.yml)
- [.github/workflows/ci-windows.yml](.github/workflows/ci-windows.yml)
- [.github/workflows/ci-x86.yml](.github/workflows/ci-x86.yml)
- [api/docs/download.dox](api/docs/download.dox)
- [api/docs/new_release.dox](api/docs/new_release.dox)
- [api/docs/transp.dox](api/docs/transp.dox)
- [core/arch/aarch64/proc.c](core/arch/aarch64/proc.c)
- [core/arch/arm/proc.c](core/arch/arm/proc.c)
- [core/arch/proc.h](core/arch/proc.h)
- [core/arch/proc_api.h](core/arch/proc_api.h)
- [core/arch/proc_shared.c](core/arch/proc_shared.c)
- [core/arch/riscv64/emit_utils.c](core/arch/riscv64/emit_utils.c)
- [core/arch/riscv64/mangle.c](core/arch/riscv64/mangle.c)
- [core/arch/riscv64/proc.c](core/arch/riscv64/proc.c)
- [core/arch/x86/proc.c](core/arch/x86/proc.c)
- [core/ir/riscv64/codec.c](core/ir/riscv64/codec.c)
- [core/ir/riscv64/codec.h](core/ir/riscv64/codec.h)
- [core/ir/riscv64/codec.py](core/ir/riscv64/codec.py)
- [core/ir/riscv64/isl/README.md](core/ir/riscv64/isl/README.md)
- [core/ir/riscv64/isl/rv32c.txt](core/ir/riscv64/isl/rv32c.txt)
- [core/ir/riscv64/isl/rv64c.txt](core/ir/riscv64/isl/rv64c.txt)
- [core/ir/riscv64/isl/rvc.txt](core/ir/riscv64/isl/rvc.txt)
- [core/ir/riscv64/isl/v.txt](core/ir/riscv64/isl/v.txt)
- [core/ir/riscv64/isl/xtheadcmo.txt](core/ir/riscv64/isl/xtheadcmo.txt)
- [core/ir/riscv64/isl/xtheadsync.txt](core/ir/riscv64/isl/xtheadsync.txt)
- [core/ir/riscv64/trie.h](core/ir/riscv64/trie.h)
- [core/lib/mcxtx_api.h](core/lib/mcxtx_api.h)
- [core/unix/include/syscall_linux_riscv64.h](core/unix/include/syscall_linux_riscv64.h)
- [core/unix/signal_linux_riscv64.c](core/unix/signal_linux_riscv64.c)
- [make/CMake_riscv64_gen_codec.cmake](make/CMake_riscv64_gen_codec.cmake)
- [make/version.txt](make/version.txt)
- [suite/tests/api/ir_riscv64.c](suite/tests/api/ir_riscv64.c)
- [suite/tests/api/ir_riscv64.expect](suite/tests/api/ir_riscv64.expect)
- [suite/tests/client-interface/check_for_pauth.c](suite/tests/client-interface/check_for_pauth.c)
- [suite/tests/client-interface/features.dll.c](suite/tests/client-interface/features.dll.c)

</details>



This page documents the various platforms supported by DynamoRIO, including operating systems, architectures, and processor features. It provides detailed insights into supported OS versions, CPU architectures, platform-specific implementation details, and cross-compilation capabilities.

## Operating Systems

DynamoRIO supports dynamic binary instrumentation across multiple OS platforms, abstracting platform-specific differences via well-designed abstractions.

| Operating System | Status          | Notes                                           |
|------------------|-----------------|------------------------------------------------|
| Linux            | Full support    | Primary development platform                    |
| Windows          | Full support    | Requires Microsoft C++ compiler for building   |
| macOS            | Full support    | Minimum version 10.7.5+ (Darwin kernel 11+)    |
| Android          | Full support    | Cross-compilation required from Linux host     |
| VMkernel         | Experimental    | Not officially supported                        |

### Linux Support

Linux is the primary platform for DynamoRIO with robust support across different libc implementations like glibc and musl. The system call interfaces, thread management, and signal handling are implemented for Linux with extensive support for x86, x64, ARM, AArch64, and RISC-V.

- Supported libc: glibc, musl
- Kernel versions tested: 2.6.12 and above recommended
- Thread local storage supported via `%fs` (32-bit) and `%gs` (64-bit)

Sources: [CMakeLists.txt:198-222](), [core/unix/os.c:86-198]()

### Windows Support

DynamoRIO supports Windows platforms with native x86 and x64 architectures. Building requires MSVC tools, and the system provides mechanisms to intercept `ntdll.dll` syscalls using custom import libraries, decoupling from reliance on Windows DDK/WDK.

- Windows XP and newer supported
- Full instrumentation capabilities including exception and syscall interception

Sources: [CMakeLists.txt:224-226](), [core/CMakeLists.txt:344-370]()

### macOS Support

macOS support requires Darwin 11+ (equivalent to macOS 10.7.5 and above). Earlier versions might work but are neither tested nor supported officially. The detection of the Darwin kernel version takes place at runtime using `get_uname()` to ensure compliant environments.

```mermaid
graph TD
    A["get_uname()"] --> B{"Darwin Kernel Version >= 11?"}
    B -- Yes --> C["Full Support Enabled"]
    B -- No --> D["Warning: Unsupported macOS Version"]
```

Sources: [core/unix/os.c:872-884](), [CMakeLists.txt:195-197]()

### Android Support

Android support leverages cross-compilation from a Linux host system. Key Android-specific features include configurable binary base directories (`DR_DEVICE_BASEDIR`), device deployment via `adb` (`DR_COPY_TO_DEVICE`), and dynamic API level detection to handle Android-specific compatibility nuances.

- Cross-compilation toolchain integration
- Deployment helpers for device synchronization and testing
- Based on Android NDK and Linux kernel features

Sources: [CMakeLists.txt:230-249](), [core/unix/os.c:96-98](), [core/CMakeLists.txt:394-397]()

## Hardware Architectures

DynamoRIO supports dynamic instrumentation across multiple CPU architectures, covering decades of mainstream and emerging ISAs.

| Architecture | Status          | Notes                                |
|--------------|-----------------|-------------------------------------|
| x86 (32-bit) | Full support    | Original architecture, mature       |
| x86-64 (AMD64) | Full support  | Full feature parity with x86 32-bit |
| ARM (32-bit) | Full support    | AArch32 support with Thumb mode     |
| AArch64 (ARM64) | Full support  | 64-bit ARM with SVE and PAC support |
| RISC-V (64-bit) | Experimental | Newly added, evolving support       |

### Architecture and OS Support Matrix

```mermaid
graph TD
    subgraph Operating Systems
        L[Linux]
        W[Windows]
        M[macOS]
        A[Android]
    end

    subgraph Architectures
        x86["x86 (32-bit)"]
        x64["x86-64 (64-bit)"]
        ARM["ARM (32-bit)"]
        AArch64["AArch64 (64-bit)"]
        RISCV64["RISC-V (64-bit)"]
    end

    L --- x86
    L --- x64
    L --- ARM
    L --- AArch64
    L --- RISCV64

    W --- x86
    W --- x64

    M --- x64
    M --- AArch64

    A --- ARM
    A --- AArch64
```

Sources: [CMakeLists.txt:252-311](), [core/CMakeLists.txt:292-341]()

## Architecture-Specific Features

Each supported architecture exposes unique CPU features and instruction sets that DynamoRIO detects and supports via its code instrumentation pipelines.

### x86 / x64 Features

- Detection and support for AVX, AVX2, AVX512 extensions.
- Full integrated handling of floating-point support and frame pointer omission (FPO).
- Runtime feature checks and static CMake build-time configuration.

### ARM (AArch32) Features

- Thumb and ARM mode instruction handling.
- VFP/NEON SIMD support.
- Software divide emulation on ARMv7 using libgcc for unsupported hardware divide instructions.

### AArch64 Features

- SVE (Scalable Vector Extensions) support including the SVE2 instruction set.
- PAC (Pointer Authentication Codes) support for enhanced security.
- Runtime detection with several CPU feature registers read using `mrs` instructions.

### RISC-V (RISCV64) Features

- Support for RV64GC: 64-bit general-purpose integer and compressed instruction set.
- Emerging support including CSR handling and vector registers.

```mermaid
flowchart LR
    Config["CMake Arch Configuration"] --> x86Features["x86: AVX, AVX2, AVX512"]
    Config --> armFeatures["ARM: Thumb, NEON, Software Divide"]
    Config --> aarch64Features["AArch64: SVE, SVE2, PAC"]
    Config --> riscvFeatures["RISC-V: RV64GC"]

    RuntimeDetection["Runtime CPU Feature Detection"]
    RuntimeDetection --> x86Features
    RuntimeDetection --> armFeatures
    RuntimeDetection --> aarch64Features
```

Sources: [CMakeLists.txt:660-682](), [core/arch/aarch64/proc.c:55-155](), [core/ir/aarch64/codec_sve.txt](), [core/ir/aarch64/codec_sve2.txt]()

## Cross-Architecture Support

DynamoRIO supports cross-compilation and cross-architecture instrumentation, especially useful for development and testing environments.

- `TARGET_ARCH` CMake variable controls the target platform architecture, enabling host-target divergence.
- Cross-compilation is supported mainly on Linux-based hosts.
- Cross-architecture between different bitwidths (32 vs 64) is disallowed.
- Cross-architecture on Windows is not supported.
- Support exists for building on x86 or x64 hosts targeting AArch64, ARM, or RISCV64.

```mermaid
graph TD
    TARGET_ARCH["TARGET_ARCH CMake variable"] --> ArchCheck{"Identify Target Architecture"}

    ArchCheck --> ARM64_AMD64["aarch64 / arm64"]
    ArchCheck --> ARM32["arm (32-bit)"]
    ArchCheck --> RISCV64["riscv64"]
    ArchCheck --> X64["x86_64 / amd64"]
    ArchCheck --> X86["i386 / x86"]

    HostTargetCheck{"Is Host != Target?"} -->|Yes| WindowsCheck{"Is Host Windows?"}
    WindowsCheck -->|Yes| ErrorWinXArch["Error: Not supported on Windows"]
    WindowsCheck -->|No| BitwidthCheck{"Are Host and Target Same Bitwidth?"}

    BitwidthCheck -->|No| ErrorBitwidth["Error: Different bitwidth not supported"]
    BitwidthCheck -->|Yes| EnabledCrossComp["DR_HOST_NOT_TARGET cross-compilation"]

```

Sources: [CMakeLists.txt:253-359]()

## Platform-Specific Implementation Details

DynamoRIO abstracts platform-specific implementation details to maintain portability and optimize runtime behavior.

### Thread-Local Storage (TLS)

TLS is provided differently per platform and architecture. DynamoRIO uses architecture and OS-specific registers or segment registers for fast TLS access.

| Platform/Arch   | Register Used   | Notes                          |
|-----------------|-----------------|--------------------------------|
| Linux x86-32    | `%fs` segment   | Segment register TLS base      |
| Linux x86-64    | `%gs` segment   | Segment register TLS base      |
| macOS x86-64    | `%gs` segment   | Shared with app TLS segment    |
| ARM 32-bit      | `TPIDRURW`      | Thread ID register             |
| AArch64 Linux   | `TPIDRRO_EL0`   | Thread ID register             |
| AArch64 macOS   | `TPIDR_EL0`     | Thread ID register             |
| RISC-V          | `tp`            | Thread pointer register        |

```mermaid
graph TD
    TLS_Init["Platform and Architecture Detection"] --> TLS_Selection["TLS Register Selection"]

    TLS_Selection --> x86_TLS["x86: FS (32-bit), GS (64-bit)"]
    TLS_Selection --> ARM_TLS["ARM: TPIDRURW, TPIDRRO_EL0, TPIDR_EL0"]
    TLS_Selection --> RISCV_TLS["RISC-V: tp"]

    TLS_Impl["Platform Specific Implementation"] --> TLS_Selection
```

Sources: [core/unix/os_exports.h:77-131]()

### Signal Handling

Signal handling is implemented with respect to OS and architecture differences:

- Linux uses `rt_sigaction` with support for kernel compatibility layers for older kernels.
- macOS uses BSD-based signal APIs.
- AArch64, ARM, and RISC-V include custom signal context and CPU state saving/restoring logic.
- The thread suspension signal is dynamically set:
  - By default, `SIGILL` (illegal instruction)
  - When running under QEMU emulation, `SIGSTKFLT` to avoid QEMU crashes.

Sources: [core/unix/signal.c:585-999](), [core/unix/os.c:991-998]()

### System Call Handling

Syscalls are intercepted and handled according to the conventions per architecture:

| Architecture | Syscall Register | Syscall Convention                 |
|--------------|------------------|----------------------------------|
| x86          | `%eax`           | `int 0x80` or `sysenter`          |
| x86-64       | `%rax`           | `syscall`                        |
| ARM          | `r7`             | `swi #0`                        |
| AArch64      | `x8`             | `svc #0`                        |
| RISC-V       | `a7`             | `ecall`                        |

Sources: [core/unix/os_exports.h:136-144]()

## Toolchain Requirements

DynamoRIO’s build system requires specific compilers, assemblers, and linkers per platform:

| Platform | Compiler           | Linker           | Assembler         |
|----------|--------------------|------------------|-------------------|
| Linux    | GCC or Clang       | GNU ld or gold   | GNU as (≥ 2.18.50)|
| Windows  | Microsoft Visual C++| Microsoft linker | Microsoft ml/ml64 |
| macOS    | GCC or Clang       | Apple ld         | Apple as          |

- The Linux assembler must support Intel syntax (`-msyntax=intel`) for x86 builds.
- Cross-compilation toolchains for ARM and AArch64 on Linux include gcc cross-compilers.
- Android toolchains integrate with the NDK and are used with cross-compilation.

Sources: [CMakeLists.txt:710-747](), [make/DynamoRIOConfig.cmake.in:261-271]()

## Minimum OS Requirements

For stable operation, the following platform minimum versions are recommended:

| OS    | Minimum Version     | Notes                                           |
|-------|---------------------|------------------------------------------------|
| macOS | 10.7.5+ (Darwin 11) | Older versions lack thread_selfid syscall       |
| Linux | Kernel 2.6.12+      | Older kernels might work but are not officially tested |
| Windows | Windows XP+       | No explicit minimum version check enforced     |

```mermaid
graph TB
    LinuxCheck["Linux Kernel Version Check"]
    LinuxCheck -->|≥ 2.6.12| LinuxSupported["Supported"]
    LinuxCheck -->|< 2.6.12| LinuxWarning["May not be fully supported"]

    macOSCheck["macOS Darwin Kernel Version Check"]
    macOSCheck -->|≥ 11| macOSSupported["Supported"]
    macOSCheck -->|< 11| macOSWarning["Unsupported"]

    AndroidCheck["Android API Level Detection"]
    AndroidCheck --> AndroidSupported
```

Sources: [core/unix/os.c:567-595](), [core/unix/os.c:872-885](), [core/CMakeLists.txt:398-404]()

## Cross-Compilation Support

DynamoRIO offers robust support for cross-compilation, especially for Linux hosts compiling for Android or ARM/AArch64 platforms.

Highlights:

- Cross-compilation toolchain configuration using CMake with `TARGET_ARCH`.
- Support for running some tests under QEMU emulation in cross environments.
- Android deployment features integrated for device synchronization.
- Software divide emulation for ARMv7 during cross-compilation.

```mermaid
graph TD
    CrossComp["Cross-Compilation Setup"] --> TargetArchSet["Set TARGET_ARCH"]
    TargetArchSet --> ToolchainConfig["Configure CMake Toolchain Files"]

    ToolchainConfig --> QEMUTest["QEMU Emulation for Tests"]
    ToolchainConfig --> AndroidDeploy["Android Device Deployment via ADB"]

    AndroidDeploy --> DeploymentOptions["Options: DR_DEVICE_BASEDIR, DR_COPY_TO_DEVICE"]
```

Sources: [CMakeLists.txt:370-377](), [CMakeLists.txt:219-249]()

---

This page synthesizes the extensive platform and architecture support present in DynamoRIO. The modular OS and architecture abstractions allow DynamoRIO to scale its instrumentation capabilities across many modern systems efficiently.

# Appendix: Association Diagram of OS to Code Entities

```mermaid
graph LR
    OS_Linux["Linux"]
    OS_Windows["Windows"]
    OS_macOS["macOS"]
    OS_Android["Android"]

    core_unix_os_c["core/unix/os.c"]
    core_unix_signal_c["core/unix/signal.c"]
    core_unix_os_exports_h["core/unix/os_exports.h"]
    core_windows_sys_c["core/win32/syscall.c"]
    core_cmake_lists["CMakeLists.txt"]
    core_unix_syscall_h["core/unix/syscall.h"]
    core_unix_syscall_linux_x86_h["core/unix/syscall_linux_x86.h"]
    
    OS_Linux --> core_unix_os_c
    OS_Linux --> core_unix_signal_c
    OS_Linux --> core_unix_os_exports_h
    OS_Linux --> core_unix_syscall_linux_x86_h
    OS_Windows --> core_windows_sys_c
    OS_macOS --> core_unix_os_c
    OS_macOS --> core_unix_os_exports_h
    OS_Android --> core_unix_os_c
    OS_Android --> core_cmake_lists

    core_cmake_lists -.-> {Workflow Files}
```

Sources: [core/unix/os.c](), [core/unix/signal.c](), [core/unix/os_exports.h](), [core/win32/syscall.c](), [CMakeLists.txt]()

# Appendix: Association Diagram of Architectures to Code Entities

```mermaid
graph LR
    Arch_x86["x86 (32-bit)"]
    Arch_x64["x86-64 (64-bit)"]
    Arch_ARM["ARM (32-bit)"]
    Arch_AArch64["AArch64 (64-bit)"]
    Arch_RISCV64["RISC-V (64-bit)"]

    arch_x86_proc_c["core/arch/x86/proc.c"]
    arch_aarch64_proc_c["core/arch/aarch64/proc.c"]
    arch_arm_proc_c["core/arch/arm/proc.c"]
    arch_riscv64_proc_c["core/arch/riscv64/proc.c"]
    arch_riscv64_mangle_c["core/arch/riscv64/mangle.c"]

    Arch_x86 --> arch_x86_proc_c
    Arch_x64 --> arch_x86_proc_c
    Arch_ARM --> arch_arm_proc_c
    Arch_AArch64 --> arch_aarch64_proc_c
    Arch_RISCV64 --> arch_riscv64_proc_c
    Arch_RISCV64 --> arch_riscv64_mangle_c
```

Sources: [core/arch/x86/proc.c](), [core/arch/aarch64/proc.c](), [core/arch/arm/proc.c](), [core/arch/riscv64/proc.c](), [core/arch/riscv64/mangle.c]()

---

This page comprehensively details DynamoRIO's support for systems and architectures, clarifying the layers at which the framework interfaces with each to deliver reliable and high-performance dynamic instrumentation.

---

# Page: Core Runtime Architecture

# Core Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/arch/aarch64/emit_utils.c](core/arch/aarch64/emit_utils.c)
- [core/arch/aarchxx/mangle.c](core/arch/aarchxx/mangle.c)
- [core/arch/arch.c](core/arch/arch.c)
- [core/arch/arch.h](core/arch/arch.h)
- [core/arch/arch_exports.h](core/arch/arch_exports.h)
- [core/arch/arm/emit_utils.c](core/arch/arm/emit_utils.c)
- [core/arch/emit_utils_shared.c](core/arch/emit_utils_shared.c)
- [core/arch/interp.c](core/arch/interp.c)
- [core/arch/mangle_shared.c](core/arch/mangle_shared.c)
- [core/arch/x86/emit_utils.c](core/arch/x86/emit_utils.c)
- [core/arch/x86/mangle.c](core/arch/x86/mangle.c)
- [core/dispatch.c](core/dispatch.c)
- [core/dynamo.c](core/dynamo.c)
- [core/fcache.c](core/fcache.c)
- [core/globals.h](core/globals.h)
- [core/heap.c](core/heap.c)
- [core/heap.h](core/heap.h)
- [core/lib/globals_shared.h](core/lib/globals_shared.h)
- [core/lib/instrument.c](core/lib/instrument.c)
- [core/lib/instrument.h](core/lib/instrument.h)
- [core/options.c](core/options.c)
- [core/optionsx.h](core/optionsx.h)
- [core/os_shared.h](core/os_shared.h)
- [core/synch.c](core/synch.c)
- [core/translate.c](core/translate.c)
- [core/win32/callback.c](core/win32/callback.c)
- [core/win32/os.c](core/win32/os.c)
- [core/win32/os_exports.h](core/win32/os_exports.h)
- [core/win32/os_private.h](core/win32/os_private.h)
- [core/win32/syscall.c](core/win32/syscall.c)
- [core/win32/syscallx.h](core/win32/syscallx.h)
- [make/configure.cmake.h](make/configure.cmake.h)

</details>



This page presents a high-level overview of DynamoRIO’s core runtime components and execution model. It introduces the essential subsystems that collaborate to intercept, transform, and execute application code dynamically and transparently. Detailed technical discussions and implementation specifics appear in the child pages.

---

## 2.1 Initialization and Execution Control

The runtime initializes through a multi-phase sequence beginning with `dynamorio_app_init()` ([core/dynamo.c:400-740]()). This sequence includes option parsing, memory and system setup, and finally takeover of application threads.

At runtime, DynamoRIO orchestrates execution via a central dispatch loop implemented in `d_r_dispatch(dcontext_t *dcontext)` ([core/dispatch.c:132-243]()). This loop manages transitions between the application and the code cache, handling fragment lookup, building basic blocks or traces, and entering the transformed code for execution.

Control flow management ensures that no application instruction executes without passing through DynamoRIO’s dispatch infrastructure. Special tags and exceptions are handled explicitly within this loop.

For detailed coverage of initialization procedures, execution dispatch loop, and control flow handling, see [Initialization and Execution Control](#2.1).

---

## 2.2 Code Cache and Fragment Management

DynamoRIO’s code cache stores dynamically translated application code fragments for efficient reuse. The fundamental unit is the `fragment_t` structure representing basic blocks or traces ([core/fragment.h:30-100]()). The architecture includes:

- **Fragment Lookup**: Rapid hash table lookups (`fragment_lookup_fine_and_coarse()`) to find cached fragments using application PCs ([core/fragment.c]).
- **Fragment Creation**: Building new fragments when miss occurs; involves instruction decoding, mangling for safe relocation, and instrumentation ([core/arch/emit_utils_shared.c]).
- **Code Cache Organization**: The cache, represented by `fcache_t`, consists of multiple heap units (`fcache_unit_t`) allocated from the virtual memory manager ([core/fcache.c]).
- **Replacement Policies**: Implements FIFO or free-list replacement to recycle code cache units under memory pressure.

Fragments also track coarse-grain units for larger code areas shared across threads. Exit stubs and indirect branch lookup (IBL) routines handle control flow outside the cache.

See [Code Cache and Fragment Management](#2.2) for comprehensive details.

---

## 2.3 Memory Management

DynamoRIO manages its memory independently of the application using layered allocators designed for stability and security ([core/heap.c]):

- **Virtual Memory Manager (VMM)**: Reserves large contiguous address space and commits pages as needed across several distinct heaps (`vmm_heap_t`), e.g., the reachable `vmcode` heap for executable code, and `vmheap` for general data.
- **Thread-Local and Global Heaps**: Use thread-private heaps to minimize contention and a global heap for shared allocations.
- **Special Heaps and Large Allocations**: Fixed-size buckets for frequently allocated objects, and direct OS allocations for large non-heap objects.
- **Heap Units and Free Lists**: Memory regions are managed in units (`heap_unit_t`) with free lists by block size.

This strict separation prevents conflicts with application allocations, supports self-protection mechanisms, and facilitates precise memory tracking.

For details on allocation strategies, heap internals, and reachable allocations, see [Memory Management](#2.3).

---

## 2.4 Thread Management and Synchronization

DynamoRIO intercepts thread creation and termination events to maintain full control over thread state ([core/dynamo.c:1200-1350], [core/synch.c]):

- **Thread Context (`dcontext_t`)**: Per-thread structure holding execution state, including next application PC, last exit info, and machine context ([core/globals.h:450-536]).
- **Thread Record (`thread_record_t`)**: Tracks OS thread IDs and bookkeeping information ([core/globals.h:269-281]).
- **Thread Interception**: Platform-specific interception strategies:
  - Linux/Unix intercept `clone()` system calls ([core/unix/os.c]).
  - Windows hooks `LdrInitializeThunk()` to catch thread starts ([core/win32/callback.c]).
- **TLS and Stolen Register**: Thread-local storage includes pointers to `dcontext_t`, with ARM/AArch64/RISC-V using a stolen register for fast TLS access ([core/arch/arch_exports.h:140-210]).
- **Synchronization Primitives**: Locks and conditions synchronize thread state during complex operations such as detach, suspend, or cache flush.

Refer to [Thread Management and Synchronization](#2.4) for in-depth coverage.

---

## 2.5 OS Abstraction Layer

DynamoRIO relies on a platform abstraction layer to isolate OS-specific behavior ([core/win32/os.c], [core/unix/os.c]):

- **System Call Interception**: Hooks system call entry/exit for both Windows and Unix systems to manage execution transitions and track process state.
- **Thread and Process Interaction**: OS hooks facilitate thread interception, access to thread-local storage, and process environment tracking.
- **File Descriptor and Environment Management**: Provides wrappers around OS functions to maintain transparency and control.

This abstraction enables DynamoRIO’s cross-platform support while encapsulating system-dependent mechanisms.

See [OS Abstraction Layer](#2.5) for implementation specifics.

---

## 2.6 Virtual Memory Area Tracking

DynamoRIO maintains detailed tracking of the address space via `vm_area_t` structures ([core/vmareas.h]) to:

- Monitor executable and data memory regions allocated to the application.
- Associate cached fragments with memory regions to detect self-modifying code.
- Identify when application code pages are modified, prompting cache invalidation.

This memory tracking system integrates with the code cache and fragment management to ensure correctness and transparency.

Detailed explanations appear in [Virtual Memory Area Tracking](#2.6).

---

## Overview Diagram: Core Runtime Components and Their Code Entities

```mermaid
graph TD
    subgraph "Core Runtime"
        Dispatch["d_r_dispatch()\n(dispatch.c:132-243)"]
        FragmentLookup["fragment_lookup_fine_and_coarse()\n(fragment.c)"]
        BuildBB["build_basic_block_fragment()\n(emit_utils_shared.c)"]
        FCache["fcache_t, fcache_unit_t\n(fcache.c, fragment.h)"]
        Monitor["monitor_cache_enter()\n(monitor.c)"]
    end

    subgraph "Thread Context"
        DContext["dcontext_t\n(globals.h:450-536)"]
        ThreadRec["thread_record_t\n(globals.h:269-281)"]
        LocalState["local_state_t\n(arch_exports.h:140-210)"]
    end

    subgraph "Memory Management"
        VMMHeap["vmm_heap_t\n(heap.c)"]
        VMAreas["vm_area_t\n(vmareas.h)"]
        SpecialHeap["special_heap_t\n(heap.c)"]
    end

    subgraph "OS Abstraction"
        OSInit["os_init()\n(win32/os.c, unix/os.c)"]
        SyscallHandler["handle_post_system_call()\n(dispatch.c:90-123)"]
        SignalHandler["main_signal_handler()\n(unix/signal.c)"]
        CallbackHandler["callback_interception()\n(win32/callback.c)"]
    end

    App["Application Code"] -->|next_tag| Dispatch
    Dispatch -->|cache lookup| FragmentLookup
    FragmentLookup -->|miss| BuildBB
    BuildBB -->|new fragment_t| FCache
    Monitor -->|trace construction| FCache
    FCache -->|fcache_enter()| Execute["Execute Cache Code"]
    Execute -->|exit stub| Dispatch

    Dispatch --- DContext
    DContext --- ThreadRec
    DContext --- LocalState

    Dispatch <--> VMMHeap
    FCache --- VMAreas

    Dispatch --> SyscallHandler
    Dispatch --> SignalHandler
    Dispatch --> CallbackHandler
```

---

## Dispatch Execution Flow: Linking Runtime to Code

```mermaid
flowchart TD
    DRDispatch["d_r_dispatch(dcontext) (dispatch.c:132-243)"] --> CheckTag["Check dcontext->next_tag"]
    CheckTag -->|special tag| HandleSpecial["handle_special_tag()"]
    CheckTag -->|normal| FragmentLookup["fragment_lookup_fine_and_coarse() (fragment.c)"]

    FragmentLookup -->|found| MonitorDecision["monitor_cache_enter() (monitor.c)"]
    FragmentLookup -->|not found| BuildBB["build_basic_block_fragment() (emit_utils_shared.c)"]
    
    BuildBB --> AddFrag["fragment_add(fragment_t*) (fragment.c)"]
    AddFrag --> MonitorDecision

    MonitorDecision -->|continue block| EnterCache["dispatch_enter_fcache() (dispatch.c)"]
    MonitorDecision -->|start trace| BuildTrace["build_trace() (monitor.c)"]
    BuildTrace --> EnterCache

    EnterCache --> ExecuteCache["Execute code cache fragment"]
    ExecuteCache --> ExitCache["dispatch_exit_fcache()"]
    ExitCache --> UpdateStats["dispatch_exit_fcache_stats()"]
    UpdateStats --> PostSyscall["handle_post_system_call()"]
    PostSyscall --> DRDispatch

    HandleSpecial --> DRDispatch
```

---

# Summary

DynamoRIO’s core runtime provides the scaffolding required to:

- Intercept all threads of a process and take control of execution
- Dynamically decode, instrument, and compile application code fragments into a flexible code cache
- Manage memory regions, threads, and OS interactions to ensure seamless operation and transparency
- Provide stable, efficient runtime support across multiple OS and ISA platforms

Each subsystem is modular and extensible to maintain strong isolation and support a wide range of instrumentation client use-cases.

---

# Links to Child Pages

For detailed technical descriptions, follow to the respective subsystems’ wiki pages:

- [Initialization and Execution Control](#2.1)
- [Code Cache and Fragment Management](#2.2)
- [Memory Management](#2.3)
- [Thread Management and Synchronization](#2.4)
- [OS Abstraction Layer](#2.5)
- [Virtual Memory Area Tracking](#2.6)

---

Sources:  
- [core/dispatch.c:71-96,132-243]()  
- [core/fragment.c:1-500]()  
- [core/fcache.c:1-300]()  
- [core/arch/emit_utils_shared.c:1-500]()  
- [core/instrument.c:1-300]()  
- [core/dynamo.c:400-740,1200-1350]()  
- [core/globals.h:269-281,450-536]()  
- [core/arch/arch_exports.h:140-210]()  
- [core/heap.c:1-500]()  
- [core/unix/os.c:1-500]()  
- [core/win32/os.c:30-150]()  
- [core/win32/callback.c:1-500]()  
- [core/vmareas.h:1-100]()  
- [core/synch.c:1-500]()

---

# Page: Initialization and Execution Control

# Initialization and Execution Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/arch/aarch64/emit_utils.c](core/arch/aarch64/emit_utils.c)
- [core/arch/aarchxx/mangle.c](core/arch/aarchxx/mangle.c)
- [core/arch/arch.c](core/arch/arch.c)
- [core/arch/arch.h](core/arch/arch.h)
- [core/arch/arch_exports.h](core/arch/arch_exports.h)
- [core/arch/arm/emit_utils.c](core/arch/arm/emit_utils.c)
- [core/arch/emit_utils_shared.c](core/arch/emit_utils_shared.c)
- [core/arch/interp.c](core/arch/interp.c)
- [core/arch/mangle_shared.c](core/arch/mangle_shared.c)
- [core/arch/x86/emit_utils.c](core/arch/x86/emit_utils.c)
- [core/arch/x86/mangle.c](core/arch/x86/mangle.c)
- [core/dispatch.c](core/dispatch.c)
- [core/dynamo.c](core/dynamo.c)
- [core/globals.h](core/globals.h)
- [core/lib/instrument.c](core/lib/instrument.c)
- [core/lib/instrument.h](core/lib/instrument.h)
- [core/monitor.c](core/monitor.c)
- [core/monitor.h](core/monitor.h)
- [core/os_shared.h](core/os_shared.h)
- [core/synch.c](core/synch.c)
- [core/translate.c](core/translate.c)
- [core/win32/callback.c](core/win32/callback.c)
- [core/win32/os.c](core/win32/os.c)
- [core/win32/os_exports.h](core/win32/os_exports.h)
- [core/win32/os_private.h](core/win32/os_private.h)
- [core/win32/syscall.c](core/win32/syscall.c)
- [core/win32/syscallx.h](core/win32/syscallx.h)

</details>



This page details the initialization sequence of DynamoRIO, including platform-specific entry points such as `DllMain` on Windows and `our_init()` on Unix, the core initialization phases (`dynamorio_app_init` and its subphases), the per-thread initialization process, and the central dispatch control loop (`d_r_dispatch`). It concludes with an overview of the execution states and control flow management inside DynamoRIO during dynamic binary instrumentation.

---

## Initialization Sequence

DynamoRIO requires a carefully ordered initialization to set up its runtime environment before controlling application execution. This initialization path includes platform-dependent startup, followed by core runtime setup, and thread initializations.

### Platform-Specific Entry Points

DynamoRIO integrates into the target process via platform-specific load routines. On Windows, the dynamic library’s entry point (`DllMain`) serves as the starting point. On Unix-like systems, `_init()` or `.init_array` entries trigger DynamoRIO initialization.

```mermaid
flowchart TB
    WindowsStart["Windows Process Start"] -->|"DLL Load"| DllMain["DllMain(DLL_PROCESS_ATTACH)"]
    DllMain --> WinInit["Windows-specific setup (early inject)"]
    WinInit --> CommonInit["dynamorio_app_init()"]

    UnixStart["Unix Process Start"] -->|"Library Load"| InitFunc["_init() or .init_array our_init()"]
    InitFunc --> UnixInit["Unix-specific setup"]
    UnixInit --> CommonInit

    CommonInit --> PhaseOne["dynamorio_app_init_part_one_options()"]
    PhaseOne --> PhaseTwo["dynamorio_app_init_part_two_finalize()"]
```

- **Windows (`DllMain`)**: When the DynamoRIO DLL is loaded (`DLL_PROCESS_ATTACH`), it performs platform-specific preparations, including scanning the call stack for `LdrpLoadDll` to support early injection mechanisms before invoking the main initialization routine `dynamorio_app_init()`.

- **Unix (`_init()`/`.init_array`)**: During shared library initialization, `our_init()` is called, which sets environment variables and then calls `dynamorio_app_init()`.

Sources:  
[core/win32/os.c:301-363]()  
[core/unix/os.c:736-813]()

---

### Core Initialization Flow

The main initialization function `dynamorio_app_init()` is split into two phases to allow for early option processing before heavier subsystems start.

```mermaid
flowchart TB
    AppInit["dynamorio_app_init()"] --> InitPart1["dynamorio_app_init_part_one_options()"]
    InitPart1 --> InitPart2["dynamorio_app_init_part_two_finalize()"]

    subgraph Phase1["Phase 1: Options and Configuration"]
        InitPart1 --> Syscalls["syscalls_init() (Windows)"]
        InitPart1 --> PageSize["os_page_size_init() (Unix)"]
        InitPart1 --> Stats["statistics_pre_init()"]
        InitPart1 --> Config["d_r_config_init()"]
        InitPart1 --> Options["options_init()"]
        InitPart1 --> Utils["utils_init()"]
        InitPart1 --> DataSec["data_section_init()"]
        InitPart1 --> Logfile["open_log_file()"]
    end

    subgraph Phase2["Phase 2: Core Components"]
        InitPart2 --> VmmHeap["vmm_heap_init()"]
        InitPart2 --> HeapInit["heap_init()"]
        InitPart2 --> LoadClients["instrument_load_client_libs()"]
        InitPart2 --> VmAreas["dynamo_vm_areas_init()"]
        InitPart2 --> Decode["decode_init()"]
        InitPart2 --> OsInit["os_init()"]
        InitPart2 --> ThreadInit["dynamo_thread_init()"]
        InitPart2 --> ArchInit["arch_init()"]
        InitPart2 --> LinkInit["link_init()"]
        InitPart2 --> FragInit["fragment_init()"]
        InitPart2 --> FcacheInit["fcache_init()"]
        InitPart2 --> MonitorInit["monitor_init()"]
    end

    InitPart2 --> SetFlags["dynamo_initialized = true"]
```

- **Phase 1: Option Processing**
  - Reads and initializes runtime options and configuration.
  - Prepares statistics collection structures.
  - Initializes platform specifics such as syscall support (on Windows) and page size (on Unix).
  - Sets up data sections protection.
  - Configures logging facilities.

- **Phase 2: Core Runtime Initialization**
  - Initializes virtual memory manager heap and general heap.
  - Loads instrument client libraries.
  - Sets up virtual memory areas tracking.
  - Prepares the instruction decoder.
  - Performs OS-specific initialization.
  - Initializes thread management.
  - Sets up architecture-specific logic.
  - Initializes the code cache and fragment management.
  - Initializes the monitoring subsystem for trace management.
  - At the end, sets the global `dynamo_initialized` flag to true.

Sources:  
[core/dynamo.c:393-428]()  
[core/dynamo.c:400-505]()  
[core/dynamo.c:508-787]()

---

### Thread Initialization

Each thread executing under DynamoRIO control requires its own thread-private context (`dcontext_t`) and supporting data structures. Thread initialization consists of context allocation, stack setup, TLS setup, and integration into DynamoRIO’s global thread tracking.

```mermaid
flowchart TB
    ThreadInit["dynamo_thread_init(existing_dcontext, tls_setup, stack)"] --> CheckExisting{"existing_dcontext != NULL?"}
    
    CheckExisting -->|"No"| CreateCtx["create_new_dynamo_context(alloc_tls=true, shared_itbl=true)"]
    CheckExisting -->|"Yes"| UseExisting["Use existing dcontext"]

    CreateCtx --> AllocDcontext["Heap allocate dcontext_t"]
    AllocDcontext --> SetupFields["Initialize dcontext fields:<br/> - owning_thread = d_r_get_thread_id()<br/> - whereami = DR_WHERE_DISPATCH"]
    SetupFields --> AllocStack["Allocate dstack via stack_alloc()"]

    UseExisting --> InitCtx["initialize_dynamo_context(dcontext)"]
    AllocStack --> InitCtx

    InitCtx --> SetTLS["os_tls_init(dcontext)"]
    SetTLS --> AddThread["add_thread(dcontext)"]

    AddThread --> SubsystemInit["Call subsystem thread_init:<br/> - synch_thread_init()<br/> - vm_areas_thread_init()<br/> - heap_thread_init()<br/> - arch_thread_init()"]

    SubsystemInit --> InsertInstrument["instrument_thread_init(dcontext)"]
    InsertInstrument --> Ready["Thread ready for dispatch"]

    ThreadExit["dynamo_thread_exit()"] --> RemoveThread["remove_thread(dcontext)"]
    RemoveThread --> SubsystemExit["call subsystem thread_exit functions"]
    SubsystemExit --> DeleteCtx["delete_dynamo_context(dcontext)"]
    DeleteCtx --> FreeStack["stack_free(dcontext->dstack)"]
```

- **`dcontext_t`** encapsulates the thread’s machine context, control flow state, and subsystem-specific data.
- Each thread has a private DynamoRIO stack (`dstack`) allocated via `stack_alloc()`.
- Thread-Local Storage (TLS) is initialized to provide quick access to `dcontext`.
- The global `all_threads` hashtable tracks all threads, protected by `all_threads_lock`.
- Subsystems such as synchronization, heap, virtual memory tracking, architecture, and instrumentation prepare their per-thread state.
- Cleanup is symmetrical: threads are removed from global tables, subsystems called for teardown, and memory freed.

Sources:  
[core/dynamo.c:940-1116]()  
[core/dynamo.c:1148-1226]()  
[core/dynamo.c:1264-1295]()  
[core/dynamo.c:1325-1517]()

---

## Control Flow Management

DynamoRIO’s central mechanism for controlling execution is the dispatch loop in the function `d_r_dispatch()`. This loop manages transfers between the application’s native code and DynamoRIO’s instrumented code fragments in the code cache.

### The Dispatch Loop (`d_r_dispatch`)

`d_r_dispatch()` is the heart of DynamoRIO’s execution control. It is entered initially at startup and after every fragment cache exit. It operates on a clean DynamoRIO stack without preserved state to avoid issues with self-modification or protection.

```mermaid
flowchart TD
    Entry["d_r_dispatch(dcontext)"] --> EnterDR["dispatch_enter_dynamorio():<br/>Set whereami = DR_WHERE_DISPATCH"]

    EnterDR --> LoopStart["Loop: Fetch dcontext->next_tag"]

    LoopStart --> CheckSpecial{"is_in_dynamo_dll(next_tag) ||<br/> next_tag == BACK_TO_NATIVE_AFTER_SYSCALL?"}
    CheckSpecial -->|"Yes"| HandleSpecial["handle_special_tag()"]
    HandleSpecial --> LoopStart

    CheckSpecial -->|"No"| FragmentLookup["fragment_lookup_fine_and_coarse(next_tag, last_exit)"]
    FragmentLookup --> CheckFound{"targetf != NULL?"}

    CheckFound -->|"No"| BuildBB["build_basic_block_fragment(next_tag)"]
    BuildBB --> Monitor

    CheckFound -->|"Yes"| Monitor["monitor_cache_enter(dcontext, targetf)"]
    Monitor --> MonitorDecision{"Monitor decision"}

    MonitorDecision -->|"Start trace"| BuildTrace["Build trace fragment"]
    BuildTrace --> EnterFcache

    MonitorDecision -->|"Continue execution"| EnterFcache["dispatch_enter_fcache(dcontext, targetf)"]

    EnterFcache --> LinkCheck["If lazy link needed: link_fragment()"]

    LinkCheck --> EnterCache["enter_fcache(entry_func, targetf->start_pc)"]

    EnterCache --> Execute["Execute fragment code cache (whereami = DR_WHERE_FCACHE)"]

    Execute --> ExitStub["Exit via linkstub"]

    ExitStub --> AsmExit["Assembly exit routine:<br/>Save app context to dcontext"]

    AsmExit --> ExitDispatch["dispatch_exit_fcache(dcontext)"]

    ExitDispatch --> ProcessExit["Process exit reason:<br/>- branch target<br/>- syscall<br/>- callback"]

    ProcessExit --> LoopStart
```

Key aspects:

- **Dispatch Entry**: Sets thread state to `DR_WHERE_DISPATCH`.
- **Special Tag Handling**: Checks if the next program counter (`next_tag`) is a special address inside DynamoRIO or a special marker.
- **Fragment Cache Lookup**: Searches the fine-grained and coarse-grained fragment tables.
- **Fragment Creation**: Builds a basic block fragment if none found.
- **Monitor Hook**: May replace the fragment with a trace; handles client notifications.
- **Cache Execution Entry**: Transfers control to the code cache fragment.
- **Exit Handling**: On fragment exit, saves application state and processes the exit reason to determine the next target.

Sources:  
[core/dispatch.c:132-243]()  
[core/dispatch.c:279-355]()  
[core/dispatch.c:357-527]()  
[core/dispatch.c:535-576]()  
[core/dispatch.c:583-607]()

---

### Fragment Cache Execution

Execution inside the code cache uses specialized assembly routines for fast transitions to and from instrumented code.

```mermaid
flowchart TB
    DispatchLoop["d_r_dispatch() loop"] --> PrepEntry["dispatch_enter_fcache(dcontext, targetf)"]

    PrepEntry --> LazyLinkCheck{"last_exit != NULL?"}
    LazyLinkCheck -->|"Yes"| DoLink["link_fragment(dcontext, targetf, last_exit)"]
    LazyLinkCheck -->|"No"| SelectEntry

    DoLink --> SelectEntry

    SelectEntry["Select entry routine: fcache_enter_routine or fcache_enter_shared_routine"] --> EnterCall

    EnterCall["enter_fcache(dcontext, entry_func, cache_pc)"] --> AsmEntry

    AsmEntry["Assembly entry routine:<br/>- Save DR state<br/>- Load app registers from dcontext->mcontext<br/>- Jump to cache_pc"] --> Execute

    Execute["Execute fragment code cache (whereami = DR_WHERE_FCACHE)"] --> ExitStub

    ExitStub["Exit stubs:<br/>- Direct exit<br/>- Indirect exit<br/>- Syscall exit<br/>- others"] --> AsmExit

    AsmExit["Assembly exit routine:<br/>- Save app registers to dcontext->mcontext<br/>- Restore DR state<br/>- Return to dispatch"] --> ExitDispatch

    ExitDispatch["dispatch_exit_fcache(dcontext)"] --> DispatchLoop
```

- **Lazy Linking**: If the fragment was reached from an exit stub (`last_exit != NULL`), the exit stub is linked to the new fragment before execution.
- **Entry Routine Selection**: Private entry routine for per-thread fragments or shared routine for global fragments.
- **Assembly Entry (`enter_fcache`)** switches the stack and register contexts to the application fragment.
- **Exit Stubs**: Various stubs for different exit types trigger the assembly exit, which saves application register context back to `dcontext`.
- Control returns to `d_r_dispatch` for the next iteration.

Sources:  
[core/dispatch.c:357-527]()  
[core/dispatch.c:535-576]()  
[core/dispatch.c:583-607]()

---

### Special Control Flow Cases

DynamoRIO handles several special cases where the control flow deviates from code cache execution:

- **System Call Handling**: Exit stubs mark syscall exits. After exiting the cache, system calls are handled by `handle_post_system_call()`, which may run client pre/post syscall handlers, carry out native syscall execution, or special fork/exec handling.

- **Native Execution Mode**: Sometimes DynamoRIO lets the application run natively without instrumentation, e.g., for uninstrumentable code sections or native system libraries. `dispatch_enter_native()` transitions control to these native regions by setting `whereami = DR_WHERE_APP`.

- **Internal/Callback Handling**: The dispatch loop can detect when control enters DynamoRIO DLL code (e.g., for callbacks or internal routines) and handles it appropriately to maintain control integrity.

Sources:  
[core/dispatch.c:661-732]()  
[core/dispatch.c:245-277]()  
[core/dispatch.c:170-173]()  
[core/dispatch.c:779-881]()

---

## Thread Synchronization and Safe Spots

DynamoRIO uses a fine-grained thread synchronization state machine to manage thread safe spots where threads can be inspected or manipulated safely.

```mermaid
stateDiagram-v2
    [*] --> NONE: "Thread created"

    NONE: "THREAD_SYNCH_NONE (Not safe)"
    NONE --> NO_LOCKS: "enter_threadexit() or safe_read_if_fast_check()"

    NO_LOCKS: "THREAD_SYNCH_NO_LOCKS (Safe place, no locks held)"
    NO_LOCKS --> VALID_MCONTEXT: "translate_from_synchall_to_dispatch()"
    NO_LOCKS --> NONE: "Exit safe spot"

    VALID_MCONTEXT: "THREAD_SYNCH_VALID_MCONTEXT (Machine context present)"
    VALID_MCONTEXT --> NO_LOCKS: "Context invalidated"
    VALID_MCONTEXT --> SUSPENDED_VALID_MCONTEXT: "OS thread suspend"
    VALID_MCONTEXT --> TERMINATED: "Thread exit"

    SUSPENDED_VALID_MCONTEXT: "THREAD_SYNCH_SUSPENDED_VALID_MCONTEXT (Thread suspended, context valid)"
    SUSPENDED_VALID_MCONTEXT --> VALID_MCONTEXT: "Thread resumed"
    SUSPENDED_VALID_MCONTEXT --> TERMINATED: "Thread exit"

    TERMINATED: "THREAD_SYNCH_TERMINATED (Exited but not cleaned)"
    TERMINATED --> TERMINATED_AND_CLEANED: "cleanup_and_terminate()"

    TERMINATED_AND_CLEANED: "THREAD_SYNCH_TERMINATED_AND_CLEANED (Fully cleaned)"
    TERMINATED_AND_CLEANED --> [*]: "Thread destroyed"
```

Locations considered safe spots include points before lock acquisition, during system calls, thread exit code, and during safe read operations. The synchronization subsystem provides blocking, polling, and translation theorems to bring threads to a safe and inspectable state.

Sources:  
[core/synch.c:74-90]()

---

## Key Data Structures

### `dcontext_t` — Thread Context

`dcontext_t` is the central per-thread data structure holding:

| Field Category         | Key Fields                         | Description                                            |
|-----------------------|----------------------------------|--------------------------------------------------------|
| Machine Context       | `upcontext / mcontext`            | Application register state and privileged state        |
| Control Flow          | `next_tag, last_exit, last_fragment` | Next program counter, last exit linkstub, current fragment |
| Execution State       | `whereami`                        | Current execution location in DynamoRIO (dispatch, app, cache, etc.) |
| Thread Stack          | `dstack`                         | Per-thread private execution stack                      |
| Thread Identity       | `owning_thread, thread_record`    | Thread ID and pointer to global thread_record           |
| Synchronization       | `synch_state`                    | Thread safe spot synchronization status                 |
| System Call Details   | `sys_num, sys_param0..5`          | System call number and parameters                        |
| Subsystem Pointers    | Various pointers to heap, monitor, instrumentation data | Subsystem-specific thread state |

Sources:  
[core/globals.h:734-834]()

---

### `thread_record_t` — Thread Tracking Entry

Each thread is represented in the global `all_threads` hashtable by a `thread_record_t`, containing:

| Field              | Type             | Description                              |
|--------------------|------------------|----------------------------------------|
| `id`               | `thread_id_t`    | OS thread identifier (hash key)        |
| `under_dynamo_control` | `bool`         | Whether thread is under DynamoRIO control |
| `dcontext`         | `dcontext_t *`   | Pointer to thread's context             |
| `next`             | `thread_record_t *` | Next record in hash chain              |
| `retakeover`       | `bool`           | Indicates if thread requires retakeover|
| `synch_state`      | `thread_synch_state_t` | Current synchronization state    |

Global access to threads is protected by `all_threads_lock`.

Sources:  
[core/globals.h:276-289]()  
[core/dynamo.c:270]()

---

### `linkstub_t` — Exit Stubs

`linkstub_t` structures represent exits from code cache fragments, each with:

| Field     | Role                                       |
|-----------|--------------------------------------------|
| Fragment  | Source fragment pointer                     |
| Target Tag| Target PC for direct branches               |
| Flags     | Type of exit: direct, indirect, syscall, call, return, etc. |

When executed, exit stubs save application state to `dcontext` and transfer control back to `d_r_dispatch`.

Sources:  
[core/fragment.h]()  
[core/link.h]()

---

## Execution States and Transitions

DynamoRIO manages thread execution through distinct states tracked by `dcontext->whereami` with transitions triggered by control flow or system events.

```mermaid
stateDiagram-v2
    [*] --> DISPATCH: "Thread init"

    DISPATCH: "DR_WHERE_DISPATCH (d_r_dispatch loop)"
    DISPATCH --> FCACHE: "dispatch_enter_fcache()"
    DISPATCH --> APP: "dispatch_enter_native()"
    DISPATCH --> TRAMPOLINE: "Context Switch"

    FCACHE: "DR_WHERE_FCACHE (Code cache execution)"
    FCACHE --> FCACHE: "Direct branches"
    FCACHE --> IBL: "Indirect branch lookup"
    FCACHE --> DISPATCH: "Cache exit"
    FCACHE --> SYSCALL: "System call exit"
    FCACHE --> SIGNAL: "Signal handler"

    IBL: "DR_WHERE_IBL (Indirect branch lookup)"
    IBL --> FCACHE: "Target found"
    IBL --> DISPATCH: "Target not found"

    SYSCALL: "DR_WHERE_SYSCALL (Syscall processing)"
    SYSCALL --> DISPATCH: "Post syscall handling"
    SYSCALL --> TRAMPOLINE: "Fork, clone or execve"

    APP: "DR_WHERE_APP (Native app execution)"
    APP --> DISPATCH: "Syscall or exception"
    APP --> SIGNAL: "Signal delivered"
    APP --> TRAMPOLINE: "Re-attach if needed"

    SIGNAL: "DR_WHERE_SIGNAL_HANDLER (Signal/Exception)"
    SIGNAL --> DISPATCH: "Handled"
    SIGNAL --> APP: "Forward to app"

    TRAMPOLINE: "DR_WHERE_TRAMPOLINE (Context switch)"
    TRAMPOLINE --> DISPATCH: "Restore context"

    CLEANCALL: "DR_WHERE_CLEANCALL (Client clean calls)"
    CLEANCALL --> FCACHE: "Return to cache"
    FCACHE --> CLEANCALL: "Clean call inserted"

    DISPATCH --> [*]: "Thread exit"
```

**Key state transitions:**

- `dispatch_enter_dynamorio`: Sets `whereami = DR_WHERE_DISPATCH`
- `enter_fcache`: Sets `whereami = DR_WHERE_FCACHE`
- `dispatch_enter_native`: Sets `whereami = DR_WHERE_APP`
- IBL entries set `whereami = DR_WHERE_IBL`

Sources:  
[core/dispatch.c:279-355]()  
[core/dispatch.c:535-576]()  
[core/dispatch.c:245-277]()  
[core/lib/globals_shared.h]()

---

## Summary Diagram: Initialization and Execution Control Overview

```mermaid
flowchart LR
    subgraph PlatformEntry
        WinDllMain["DllMain (Windows)"]
        UnixInitFunc["_init() / .init_array (Unix)"]
    end
    subgraph CommonInit
        AppInit["dynamorio_app_init"]
        PartOne["app_init_part_one_options()"]
        PartTwo["app_init_part_two_finalize()"]
    end
    subgraph ThreadMgmt
        ThreadInit["dynamo_thread_init()"]
        CreateDcontext["create_new_dynamo_context()"]
        SetupTLS["os_tls_init()"]
        AddThread["add_thread()"]
    end
    subgraph Dispatch
        DRDispatch["d_r_dispatch()"]
        FragmentLookup["fragment_lookup_fine_and_coarse()"]
        BuildFragment["build_basic_block_fragment()"]
        CacheEnter["dispatch_enter_fcache()"]
        CacheExec["Code Cache Execution"]
        ExitStub["Exit Stubs (linkstub_t)"]
        ExitDispatch["dispatch_exit_fcache()"]
    end

    WinDllMain --> AppInit
    UnixInitFunc --> AppInit
    AppInit --> PartOne --> PartTwo
    PartTwo --> ThreadInit
    ThreadInit --> CreateDcontext --> SetupTLS --> AddThread
    AddThread --> DRDispatch
    DRDispatch --> FragmentLookup -->|found| CacheEnter --> CacheExec --> ExitStub --> ExitDispatch --> DRDispatch
    FragmentLookup -->|not found| BuildFragment --> CacheEnter
    ExitDispatch --> DRDispatch
```

This high-level diagram maps the relationship and flow between platform entry points, core initialization, per-thread setup, and the main dispatch loop controlling execution.

---

# References

- Initialization sequence and core startup: [core/dynamo.c:391-787]()  
- Windows entry via `DllMain`: [core/win32/os.c:301-363]()  
- Dispatch loop (`d_r_dispatch`): [core/dispatch.c:132-243](), [core/dispatch.c:279-607]()  
- Thread initialization and management: [core/dynamo.c:940-1517]()  
- Execution states and transitions: [core/lib/globals_shared.h](), [core/dispatch.c:245-355]()  
- Thread synchronization states: [core/synch.c:74-1108]()

---

This concludes the detailed technical overview of DynamoRIO's Initialization and Execution Control mechanisms.

---

# Page: Code Cache and Fragment Management

# Code Cache and Fragment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/emit.c](core/emit.c)
- [core/fcache.c](core/fcache.c)
- [core/fragment.c](core/fragment.c)
- [core/fragment.h](core/fragment.h)
- [core/heap.c](core/heap.c)
- [core/heap.h](core/heap.h)
- [core/lib/globals_shared.h](core/lib/globals_shared.h)
- [core/lib/statsx.h](core/lib/statsx.h)
- [core/link.c](core/link.c)
- [core/link.h](core/link.h)
- [core/options.c](core/options.c)
- [core/optionsx.h](core/optionsx.h)
- [core/utils.c](core/utils.c)
- [core/utils.h](core/utils.h)
- [core/vmareas.c](core/vmareas.c)
- [core/vmareas.h](core/vmareas.h)
- [make/configure.cmake.h](make/configure.cmake.h)

</details>



## Purpose and Scope

This document describes DynamoRIO's code cache and fragment management system, which is central to its dynamic binary instrumentation functionality. The system stores translated and instrumented application code fragments in a code cache and manages these fragments' metadata, lifecycle, and interconnections.

It covers the design and implementation of the `fragment_t` structures representing fragments, the architecture of the code cache managed by `fcache_t` and its units, the fragment hashtables for fast lookup, FIFO and free-list based replacement policies, and the coarse-grain unit approach to conserving metadata overhead.

For related topics, see [Initialization and Execution Control](#2.1) and [Memory Management](#2.3).

## Overview

DynamoRIO dynamically translates application code into cached fragments, enabling instrumentation and optimization. Each fragment corresponds to either a basic block (single-entry, single-exit block) or a trace (series of concatenated blocks). The system tracks these fragments via metadata and stores their translated code in a flexible code cache formed by one or more code units.

The general data flow is:

```mermaid
graph TB
    subgraph "Application Memory"
        APP_CODE["Application Code<br/>Original Instructions"]
    end
    
    subgraph "Fragment Management"
        FRAG_T["fragment_t<br/>Metadata"]
        LINKSTUB["linkstub_t<br/>Exit Points"]
        HASHTABLE["Fragment Hashtables<br/>Tag → fragment_t"]
    end
    
    subgraph "Code Cache (fcache)"
        FCACHE_T["fcache_t<br/>Cache Manager"]
        FCACHE_UNIT["fcache_unit_t<br/>Memory Units"]
        CACHED_CODE["Cached Code<br/>Instrumented/Mangled"]
        EXIT_STUB["Exit Stubs"]
    end
    
    subgraph "Execution"
        DISPATCH["d_r_dispatch<br/>Main Loop"]
        LOOKUP["Fragment Lookup"]
    end
    
    APP_CODE -->|"build_bb_ilist()"| FRAG_T
    FRAG_T -->|"emit_fragment()"| CACHED_CODE
    FRAG_T -->|"exit stubs linked via"| LINKSTUB
    LINKSTUB -->|"embedded in"| EXIT_STUB
    HASHTABLE -->|"indexes"| FRAG_T
    FCACHE_T -->|"manages"| FCACHE_UNIT
    FCACHE_UNIT -->|"contains"| CACHED_CODE
    FCACHE_UNIT -->|"contains"| EXIT_STUB
    DISPATCH -->|"fragment_lookup()"| LOOKUP
    LOOKUP -->|"searches"| HASHTABLE
    LOOKUP -->|"returns"| FRAG_T
    FRAG_T -->|"start_pc"| CACHED_CODE
```

Sources: [core/fragment.h:1-450](), [core/fragment.c:1-200](), [core/fcache.c:1-300]()

---

## Fragment Types and Structure

### Fragment Types

DynamoRIO classifies fragments into:

- **Basic Blocks (b.b.s)**: Single-entry, single-exit blocks ending with a control transfer instruction.
- **Traces**: Hot paths formed by concatenating multiple basic blocks.

Fragments have properties indicated by flags such as `FRAG_IS_TRACE`, `FRAG_SHARED` (thread-shared caches), and `FRAG_COARSE_GRAIN` (coarse fragments).

### `fragment_t` Structure

The core metadata for each fragment is stored in the `fragment_t` struct.

| Field            | Type       | Purpose                                                  |
|------------------|------------|----------------------------------------------------------|
| `tag`            | `app_pc`   | Application PC identifying fragment start                |
| `start_pc`       | `cache_pc` | Cache address of emitted fragment code                    |
| `size`           | `ushort`   | Bytes occupied by fragment body                           |
| `prefix_size`    | `byte`     | Size (bytes) of any prefix code preceding body           |
| `flags`          | `uint`     | Fragment flags (e.g. trace, shared, coarse-grain)         |
| `fcache_extra`   | -          | Extra cache-related data (free lists, unit references)    |

When a fragment is a trace, an extended structure `trace_t` contains additional info:

| Field            | Type        | Purpose                                         |
|------------------|-------------|------------------------------------------------|
| `bbs`            | Array       | Constituent basic block tags                     |
| `num_bbs`        | `ushort`    | Number of basic blocks in trace                 |
| `hot_counter`    | Counter     | Execution count for promotion and optimization  |

### Linkstubs and Exit Points

Fragments connect to other fragments via **linkstubs**, representing exit points corresponding to control transfers.

- Each exit point on a fragment corresponds to a `linkstub_t`:
  - `direct_linkstub_t` for direct branches with static targets.
  - `indirect_linkstub_t` for indirect branches requiring runtime lookup.
  - `cbr_fallthrough_linkstub_t` for conditional branch fall-through paths.

```mermaid
graph LR
    subgraph "Fragment A"
        FRAG_A_CODE["Fragment Code"]
        FRAG_A_EXIT1["Exit Stub 1"]
        FRAG_A_EXIT2["Exit Stub 2"]
    end
    
    subgraph "Fragment A Metadata"
        FRAG_A_T["fragment_t"]
        LINK_A1["linkstub_t<br/>direct_linkstub_t"]
        LINK_A2["linkstub_t<br/>indirect_linkstub_t"]
    end
    
    subgraph "Fragment B"
        FRAG_B_CODE["Fragment Code"]
    end
    
    FRAG_A_CODE -->|"jmp"| FRAG_A_EXIT1
    FRAG_A_CODE -->|"conditional"| FRAG_A_EXIT2
    FRAG_A_T -->|"contains"| LINK_A1
    FRAG_A_T -->|"contains"| LINK_A2
    LINK_A1 -.->|"points to"| FRAG_B_CODE
    FRAG_A_EXIT1 -.->|"linked"| FRAG_B_CODE
    FRAG_A_EXIT2 -.->|"IBL lookup"| DISPATCH["Indirect Branch Lookup"]
```

Sources: [core/fragment.h:150-650](), [core/arch/emit_utils_shared.c:100-250]()

---

## Code Cache Architecture

### `fcache_t` Structure

The code cache is managed by `fcache_t`, which controls memory allocations, free lists, and cache organization.

| Field           | Type             | Purpose                                          |
|-----------------|------------------|--------------------------------------------------|
| `units`         | `fcache_unit_t*` | Linked list of memory units                       |
| `init_unit`     | `fcache_unit_t`  | Inline initial memory unit                        |
| `free_list`     | `cache_pc`       | Linked fragments or free space for reuse         |
| `is_shared`     | `bool`           | Indicates thread-shared cache                     |
| `is_trace`      | `bool`           | Indicates trace cache vs basic block cache       |

### `fcache_unit_t` Structure

Memory for code cache is allocated in units, each represented by a `fcache_unit_t`. Each unit is a contiguous committed region of memory.

| Field             | Type            | Purpose                                          |
|-------------------|-----------------|------------------------------------------------|
| `start_pc`        | `cache_pc`      | Start of code cache memory (inclusive)          |
| `end_pc`          | `cache_pc`      | End of committed space (open interval)           |
| `cur_pc`          | `cache_pc`      | Next allocation point                             |
| `reserved_end_pc` | `cache_pc`      | End of reserved but uncommitted space             |
| `next_local`      | `fcache_unit_t*`| Next unit in thread-private list                  |
| `next_global`     | `fcache_unit_t*`| Next unit in global (shared) list                  |

The code cache is split into several separate caches with distinct `fcache_t` instances:

```mermaid
graph TB
    subgraph "Thread Private"
        PRIV_BB_FCACHE["fcache_t<br/>Private BB Cache"]
        PRIV_TRACE_FCACHE["fcache_t<br/>Private Trace Cache"]
        PRIV_UNIT1["fcache_unit_t"]
        PRIV_UNIT2["fcache_unit_t"]
    end

    subgraph "Thread Shared"
        SHARED_BB_FCACHE["fcache_t<br/>Shared BB Cache"]
        SHARED_TRACE_FCACHE["fcache_t<br/>Shared Trace Cache"]
        SHARED_UNIT1["fcache_unit_t"]
        SHARED_UNIT2["fcache_unit_t"]
    end

    subgraph "Memory"
        VMM_VMCODE["vmcode heap<br/>Reachable Allocation"]
        COMMITTED["Committed Pages"]
        RESERVED["Reserved Pages"]
    end

    PRIV_BB_FCACHE -->|"units"| PRIV_UNIT1
    PRIV_UNIT1 -->|"next_local"| PRIV_UNIT2
    PRIV_TRACE_FCACHE -->|"units"| PRIV_UNIT2

    SHARED_BB_FCACHE -->|"units"| SHARED_UNIT1
    SHARED_UNIT1 -->|"next_local"| SHARED_UNIT2
    SHARED_TRACE_FCACHE -->|"units"| SHARED_UNIT2

    PRIV_UNIT1 -->|"allocated from"| VMM_VMCODE
    SHARED_UNIT1 -->|"allocated from"| VMM_VMCODE
    VMM_VMCODE -->|"contains"| COMMITTED
    VMM_VMCODE -->|"contains"| RESERVED
```

### Cache Organization

- **Private caches** are per-thread and stored in `dcontext_t->private_code`.
- **Shared caches** (`shared_cache`) are global and shared by all threads.
- Options like `-shared_bbs` and `-shared_traces` control whether fragments share a cache.
- On x64, private caches are often disabled to preserve reachability constraints in the 32-bit offset space.

Sources: [core/fcache.c:50-400](), [core/fcache.h:1-200]()

---

## Fragment Hashtables and Lookup

### Hashtable Structure

Fragments are indexed in hashtables (`fragment_table_t`) for quick lookup by application PC tag:

```mermaid
graph TB
    subgraph "fragment_table_t"
        TABLE["Table"]
        HASH_MASK["hash_mask (size − 1)"]
        HASH_BITS["hash_bits (log2(size))"]
        ENTRIES["fragment_entry_t[] (Buckets)"]
    end

    subgraph "fragment_entry_t"
        ENTRY["Entry"]
        UNION_TAG_FRAGMENT["union { tag, fragment }"]
        UNION_FUTURE_FRAGMENT["union { future_tag, flags }"]
    end

    TABLE --> ENTRIES
    ENTRIES --> ENTRY
    ENTRY --> UNION_TAG_FRAGMENT
    ENTRY --> UNION_FUTURE_FRAGMENT
```

- Each entry is a union, storing either a tag and a fragment pointer or a tag and flags for "future" fragments.

### Hash Function

The hash function varies by architecture:

- On **x86**, uses bits from the application PC with configurable offset (`ibl_hash_func_offset` option).
- On **ARM/AArch64**, uses shifted tag adjusted for instruction alignment.
- A single-probe hash is used, with a mask derived from table size.

### Lookup Flow

Lookup involves:

1. Compute hash: `hash = (tag >> shift) & hash_mask`
2. Access bucket: `entry = table->table[hash]`
3. Verify tag and return fragment pointer

An illustration of lookup flow:

```mermaid
sequenceDiagram
    participant Dispatch as d_r_dispatch
    participant Lookup as fragment_lookup()
    participant Table as fragment_table_t
    participant Fragment as fragment_t
    participant Cache as Code Cache

    Dispatch->>Lookup: fragment_lookup(dcontext, tag)
    Lookup->>Table: Compute hash(tag)
    Table->>Table: Access table[hash]

    alt Fragment exists
        Table-->>Lookup: Entry with matching tag
        Lookup->>Fragment: Return fragment_t pointer
        Lookup-->>Dispatch: fragment_t*
        Dispatch->>Cache: Execute fragment at start_pc
    else Fragment not found
        Table-->>Lookup: NULL or tag mismatch
        Lookup-->>Dispatch: NULL
        Dispatch->>Dispatch: build_basic_block()
    end
```

Sources: [core/fragment.c:400-700](), [core/arch/arch.h:800-1000]()

---

## Fragment Lifecycle

### Fragment Creation

Fragment creation involves:

1. **Building**: Decode instructions from application memory; produce an instruction list (`instrlist_t`).
2. **Mangling**: Modify the instruction list for instrumentation and self-modification checks.
3. **Emission**: Allocate space in code cache units and encode the fragment's binary code and exit stubs.
4. **Insertion**: Allocate and initialize `fragment_t` metadata and insert it into the fragment hashtable.

```mermaid
graph TD
    START["Application PC<br/>(tag)"]
    BUILD["build_basic_block_fragment()<br/>Decode & Build IR"]
    MANGLE["mangle_bb_ilist()<br/>Instrument & Mangle"]
    EMIT["emit_fragment_ex()<br/>Encode to Cache"]
    ADD["fragment_add()<br/>Insert Metadata"]
    HASHTABLE["Fragment Hashtable"]
    EXECUTE["Execute Fragment"]

    START --> BUILD
    BUILD --> MANGLE
    MANGLE --> EMIT
    EMIT --> ADD
    ADD --> HASHTABLE
    HASHTABLE --> EXECUTE

    EMIT -.-> FCACHE["fcache_t functions<br/>cache manager"]
    ADD -.-> HEAP["Heap allocation for fragment_t"]
```

### Fragment Linking

Linking patches exit stubs to directly jump to target fragments, avoiding dispatcher overhead.

- **Unlinked exit stub**: Exit stub jumps to the dispatcher (`fcache_return`).
- **Linked exit stub**: Exit stub jumps directly to target fragment's start.

```mermaid
graph LR
    UNLINKED["Exit Stub (Unlinked):<br/>mov linkstub, reg; jmp fcache_return"]
    FCACHE_RETURN["fcache_return (Dispatch)"]
    LINKED["Exit Stub (Linked):<br/>mov linkstub, reg; jmp target"]
    TARGET["Target Fragment start_pc"]

    UNLINKED --> FCACHE_RETURN
    FCACHE_RETURN -.-> LINK_FUNCTION["link_fragment()"]
    LINK_FUNCTION -.-> LINKED
    LINKED --> TARGET
```

Indirect branches (calls, indirect jumps, ret) use specialized exit stubs that jump to Indirect Branch Lookup (`IBL`) routines, which perform hash-based resolution.

Sources: [core/link.c:1-500](), [core/arch/emit_utils_shared.c:500-900]()

### Fragment Replacement

When cache capacity is exhausted, fragments are replaced based on policy:

- **FIFO** (default for basic blocks): Oldest fragments evicted first via a circular free list.
- **Free list** (optionally for traces): Reuses deleted fragment slots.
- **Capacity limitations** enforced by options like `-cache_bb_max` and `-cache_trace_max`.
- Replacement involves unlinking incoming links, removing from hashtable, freeing `fragment_t`, and marking cache space free.

Sources: [core/fcache.c:1500-2000](), [core/fragment.c:2500-3000]()

---

## Exit Stubs

Exit stubs handle control transfers at fragment exits.

### Exit Stub Structure and Sizes

Exit stubs use a small sequence of instructions tailored per architecture.

**Example x86-64 direct exit stub:**
```
mov    %rax, fs:[xax_offset]
mov    &linkstub, %rax
jmp    <target or fcache_return>
```

**Example x86-64 indirect exit stub (if enabled):**
```
mov    %rbx, fs:[xbx_offset]
mov    &linkstub, %rax
jmp    indirect_branch_lookup
```

Typical sizes (bytes) per architecture:

| Architecture | Direct Exit Stub | Indirect Exit Stub | Coarse Direct Stub |
|--------------|------------------|--------------------|--------------------|
| x86-32       | 9                | 14                 | 5                  |
| x86-64       | 16               | 19                 | 10                 |
| AArch64      | 16               | 28                 | 12                 |
| ARM          | 12               | 20                 | 8                  |

Sizes defined via macros like `DIRECT_EXIT_STUB_SIZE()` and `STUB_INDIRECT_SIZE()`.

Sources: [core/arch/emit_utils_shared.c:100-220](), [core/arch/arch_exports.h:1500-1700]()

---

## Coarse-Grain Fragment Units

Coarse-grain units optimize memory usage by reducing metadata overhead when caching larger contiguous regions.

### Coarse-Unit Architecture

```mermaid
graph TB
    subgraph "Coarse Unit"
        COARSE_INFO["coarse_info_t<br/>Unit Metadata"]
        CACHE["Code Cache<br/>(without individual fragment_t)"]
        ENTRANCE_STUBS["Entrance Stubs<br/>for primary exits"]
        STUB_FRAGMENT["Stub Fragment<br/>Sentinel metadata"]
        PERSISTED["Persisted?<br/>(pcache file)"]
    end

    subgraph "Tables"
        HTABLE["htable_t<br/>Tag → offset"]
        STUBS_TABLE["Stubs Table<br/>Offset → target"]
    end

    subgraph "VM Area"
        VMAREA["vm_area_t with FRAG_COARSE_GRAIN"]
        VMAREA_CUSTOM["vm_area_t.custom.client → coarse_info_t*"]
    end

    COARSE_INFO --> HTABLE
    COARSE_INFO --> STUBS_TABLE
    COARSE_INFO --> CACHE
    COARSE_INFO --> STUB_FRAGMENT
    COARSE_INFO --> PERSISTED
    VMAREA --> COARSE_INFO
    VMAREA_CUSTOM -.-> COARSE_INFO
```

### Advantages

- Eliminates per-fragment metadata allocation by storing one sentinel `fragment_t`.
- Hashtable stores offsets instead of pointers, sharply lowering fragmentation overhead.
- Integrated support for persisted caches (`.pcache` files) allowing reuse between runs.
- Reduced metadata size from ~40-100 bytes per fragment to ~4-8 bytes.

### Limitations

- No per-fragment hotness or advanced metadata; coarse unit behaves as a single entity.
- One unit cannot mix coarse and fine-grain fragments.
- External entrances require special entrance stubs.

Sources: [core/fragment.h:700-900](), [core/fcache.c:2500-3200](), [core/perscache.c:1-400]()

---

## Memory Layout and Allocation

### Fragment Memory Sources

| Component                | Heap                   | Accounting Category       |
|-------------------------|------------------------|---------------------------|
| `fragment_t` metadata    | Thread or global heap   | `ACCT_FRAGMENT`           |
| Basic block fragments    | Nonpersistent heap     | `ACCT_FRAG_TABLE`         |
| Trace fragments          | Nonpersistent heap     | `ACCT_TRACE`              |
| Linkstubs                | Inline in `fragment_t` | Included in fragment memory|
| Cache units (code bytes) | VMM vmcode heap        | `ACCT_FCACHE`             |
| Entrance stubs           | Within cache units     | Part of fcache            |

### Code Cache Layout

Each `fcache_unit_t` manages a contiguous region structured as:

```mermaid
graph TB
    subgraph "fcache_unit_t"
        UNIT_HEADER["Unit Header<br/>fcache_unit_t struct"]
        START_PC["start_pc"]
        FRAGMENT1["Fragment 1: code + exit stubs"]
        FRAGMENT2["Fragment 2: code + exit stubs"]
        FRAGMENT3["Fragment 3: code + exit stubs"]
        CUR_PC["cur_pc (next alloc)"]
        FREE_SPACE["Free Space"]
        END_PC["end_pc (committed)"]
        RESERVED["Reserved (uncommitted)"]
        RESERVED_END["reserved_end_pc"]
    end

    UNIT_HEADER -.-> START_PC
    START_PC --> FRAGMENT1 --> FRAGMENT2 --> FRAGMENT3 --> CUR_PC
    CUR_PC --> FREE_SPACE --> END_PC --> RESERVED --> RESERVED_END
```

- Fragments in cache contain a prefix (if enabled), body, and exit stubs.
- Allocations advance `cur_pc` forward within committed space.
- When committed memory is exhausted, a new unit is created or the cache expanded.

Sources: [core/fcache.c:500-800](), [core/heap.c:200-500]()

---

## Fragment Flags

The `flags` field of `fragment_t` encodes fragment properties:

### Core Flags

| Flag                  | Usage                                          |
|-----------------------|------------------------------------------------|
| `FRAG_IS_TRACE`       | Distinguishes traces from basic blocks          |
| `FRAG_SHARED`         | Part of thread-shared cache                      |
| `FRAG_COARSE_GRAIN`   | Coarse-grain unit membership                      |
| `FRAG_CANNOT_DELETE`  | Fragment protected from eviction                   |
| `FRAG_SELFMOD_SANDBOXED` | Self-modifying code sandboxing                     |
| `FRAG_DYNGEN`         | Dynamically generated code                         |
| `FRAG_HAS_SYSCALL`    | Contains system call                                |
| `FRAG_MUST_END_TRACE` | Trace cannot be extended further                     |

### Architecture-Specific Flags

| Flag             | Purpose                                      |
|------------------|----------------------------------------------|
| `FRAG_32_BIT`    | x86-64 mixed mode: fragment contains 32-bit code |
| `FRAG_X86_TO_X64` | x86 code translated to execute as x64            |

Macros like `FRAG_IS_TRACE(frag)`, `TEST(FRAG_SHARED, flags)`, and `FRAG_IS_32(frag)` facilitate flag checks.

Sources: [core/fragment.h:50-150](), [core/globals.h:1800-2000]()

---

## Performance Considerations

### Code Cache Efficiency

- **Cache line alignment** (e.g., `-align_bbs`, `-align_traces`) reduces instruction cache misses.
- **Direct linking** allows near elimination of dispatcher overhead on hot paths.
- **IBL routines** (Indirect Branch Lookup) speed up indirect control transfers via specialized hash tables.
- **Trace formation** captures frequently executed paths for improved locality and speed.
- **Separate caches** for BBs and traces isolate different fragment types and prevent cache pollution.
- **Replacement policies** ensure bounded cache sizes and timely eviction of cold fragments.

### Lookup Performance

- Single-probe hash tables keep hashtable lookups fast and cache-friendly.
- Hash functions are tailored per architecture to minimize collisions.
- Specialized IBL tables for indirect calls, returns, and jumps optimize branch target searches.
- Trade-offs between private caches (no sync overhead) and shared caches (memory savings and better locality).

Sources: [core/fragment.c:700-1000](), [core/fcache.c:1000-1300]()

---

## Instrumentation Integration

DynamoRIO's fragment system provides customizable instrumentation points to client tools:

### Instrumentation Events

| Event                  | Description                                             |
|------------------------|---------------------------------------------------------|
| **Basic Block Event** (`dr_register_bb_event()`) | Called before a BB is added to cache to enable instrumentation on instruction list. Clients may request trace formation. |
| **Trace Event** (`dr_register_trace_event()`) | Called before a trace is inserted to enable instrumentation or veto. |
| **Fragment Delete Event** (`dr_register_delete_event()`) | Called when a fragment is evicted, allowing clients to clean up associated data. |

Clients receive the list of decoded instructions (`instrlist_t`) before emission.

Sources: [core/fragment.c:1800-2200](), [core/arch/interp.c:2000-2500]()

---

## Summary

The DynamoRIO code cache and fragment management system:

- Represents executable code via `fragment_t` structures (BBs or traces).
- Stores instrumented code in flexible `fcache_t` managed units for efficient memory use.
- Uses fragment hashtables for rapid tag-to-fragment translations.
- Employs linkstubs and exit stubs for efficient inter-fragment jumps.
- Supports FIFO and free-list replacement policies for cache capacity management.
- Implements coarse-grain units to reduce metadata overhead and enable persistent caching.
- Provides instrumentation hooks for client APIs.
- Balances performance with flexibility and correctness for dynamic binary instrumentation.

This comprehensive layering enables DynamoRIO to offer efficient, transparent, and robust code instrumentation at runtime.

---

# References

- [core/fragment.h:1-900]()
- [core/fragment.c:1-200]()
- [core/fcache.c:1-400]()
- [core/link.c:1-500]()
- [core/arch/emit_utils_shared.c:50-250]()
- [core/arch/arch_exports.h:1500-1700]()
- [core/perscache.c:1-400]()

---

# Page: Memory Management

# 2.3 Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/fcache.c](core/fcache.c)
- [core/fragment.c](core/fragment.c)
- [core/fragment.h](core/fragment.h)
- [core/heap.c](core/heap.c)
- [core/heap.h](core/heap.h)
- [core/lib/globals_shared.h](core/lib/globals_shared.h)
- [core/lib/statsx.h](core/lib/statsx.h)
- [core/options.c](core/options.c)
- [core/optionsx.h](core/optionsx.h)
- [core/utils.c](core/utils.c)
- [core/utils.h](core/utils.h)
- [core/vmareas.c](core/vmareas.c)
- [core/vmareas.h](core/vmareas.h)
- [make/configure.cmake.h](make/configure.cmake.h)

</details>



## Purpose and Scope

This document details DynamoRIO's memory management subsystem responsible for all internal memory allocation, virtual memory management, and memory region tracking. It covers the heap system including `vmm_heap_t` and `heap_unit_t`, management of thread-local versus global heaps, implementation of reachable allocations on x64 architectures ensuring 32-bit reachability, and handling of special heaps used in DynamoRIO.

For code cache specifics, see section [Code Cache and Fragment Management](#2.2). For thread management, see [Thread Management and Synchronization](#2.4). For virtual memory region tracking, see [Virtual Memory Area Tracking](#2.6).

---

## Architecture Overview

DynamoRIO's memory management is layered, with primary components:

- Virtual Memory Manager (VMM), which reserves and manages large virtual address space regions with bitmap tracking.
- Heap System, built atop the VMM to provide fine-grained allocation using heap units and block-size free lists.
- Virtual Memory Area Tracking subsystem, managing executable areas and various special memory regions.

These layers interface between DynamoRIO components (e.g., fragments, code cache, threads) and the OS memory primitives.

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application"]
    end
    
    subgraph "DynamoRIO Core"
        FRAGMENT["Fragment Manager<br/>fragment.c"]
        FCACHE["Code Cache<br/>fcache.c"]
        THREAD["Thread Management"]
    end
    
    subgraph "Memory Management Layer"
        HEAP_API["Heap API<br/>heap_alloc()<br/>global_heap_alloc()<br/>heap_reachable_alloc()"]
        
        HEAP_SYS["Heap System<br/>thread_units_t<br/>heap_unit_t"]
        
        VMM["Virtual Memory Manager<br/>vmm_heap_t<br/>vm_heap_t"]
        
        VMAREAS["VM Area Tracking<br/>vm_area_vector_t<br/>executable_areas<br/>dynamo_areas"]
    end
    
    subgraph "OS Layer"
        OS_MEM["OS Memory API<br/>os_heap_reserve()<br/>os_heap_commit()<br/>os_heap_decommit()"]
    end
    
    APP -.->|"executes under"| FRAGMENT
    FRAGMENT -->|"allocates"| HEAP_API
    FCACHE -->|"allocates"| HEAP_API
    THREAD -->|"allocates stacks"| HEAP_API
    
    HEAP_API -->|"manages"| HEAP_SYS
    HEAP_SYS -->|"allocates from"| VMM
    HEAP_API -->|"tracks in"| VMAREAS
    
    VMM -->|"reserves/commits"| OS_MEM
    
    style VMM fill:#e1f5ff,stroke:#0066cc,stroke-width:2px
    style HEAP_SYS fill:#ffe1e1,stroke:#cc0066,stroke-width:2px
    style VMAREAS fill:#fff5e1,stroke:#cc9900,stroke-width:2px
```

**Sources:** [core/heap.c:1-100](), [core/heap.h:1-100](), [core/vmareas.c:1-100]()

---

## Virtual Memory Manager (VMM)

The VMM handles low-level virtual memory reservation and commitment. It reserves large contiguous virtual memory regions and manages allocations within them using bitmaps to track free and used blocks. On x64, the VMM maintains constraints to ensure allocated code and data are reachable within 32-bit relative offsets.

### VMM Regions and Structure

There are two primary `vm_heap_t` regions:

- `vmheap`: General-purpose heap reserved space anywhere in the process address space.
- `vmcode`: Dedicated code cache space and related allocations requiring 32-bit reachability on x64.

Each `vm_heap_t` tracks its reservation with bitmaps and manages both reserved and committed memory.

```mermaid
graph TB
    subgraph "heap_management_t Structure - VMM Components"
        VMHEAP["vmheap: vm_heap_t<br/>General heap data<br/>Anywhere in address space"]
        VMCODE["vmcode: vm_heap_t<br/>Code cache + reachable data<br/>(x64 requires 32-bit reachability)"]
        HEAP["heap: heap_t<br/>Unit tracking"]
        GLOBAL["global_units: thread_units_t<br/>Thread-shared global heap"]
        GLOBAL_NP["global_nonpersistent_units<br/>Flushable on reset"]
        GLOBAL_REACH["global_reachable_units<br/>Heap reachable by vmcode"]
    end
    
    VMHEAP -->|"Allocates from"| VMHEAP_BLOCKS["Bitmap blocks<br/>vmm_block_size (default 64KB)"]
    VMCODE -->|"Allocates from"| VMCODE_BLOCKS["Bitmap blocks<br/>Must be address reachable"]
    HEAP -->|"Tracks"| UNITS["heap_unit_t list<br/>All allocated units & dead units"]
    GLOBAL -->|"Allocates from"| VMHEAP
    GLOBAL_NP -->|"Allocates from"| VMHEAP
    GLOBAL_REACH -->|"Allocates from"| VMCODE
```

The `vm_heap_t` structure includes fields like:

- `start_addr`: base virtual address of the entire reservation.
- `end_addr`: end of the reserved virtual region.
- `alloc_start`, `alloc_size`: the actual OS-committed allocation subrange.
- `num_blocks`: number of allocation blocks tracked (in units of `vmm_block_size`).
- `blocks`: bitmap representing block usage.
- `lock`: protects modifications to the bitmap.

**Sources:** [core/heap.c:620-681](), [core/heap.c:686-687]()

### VMM Allocation Flow

Memory allocation in the VMM proceeds by bitmap scanning for contiguous free blocks. If no suitable blocks are available, a new OS-level reservation is made. Commit operations (`os_heap_commit`) happen separately on demand.

```mermaid
sequenceDiagram
    participant Client as "Allocator (heap system or API)"
    participant VMM as "vmm_heap_reserve_blocks()"
    participant Bitmap as "Bitmap Management"
    participant OS as "OS Memory API"
    
    Client->>VMM: Request N bytes
    VMM->>VMM: Calculate number of blocks needed
    VMM->>Bitmap: Search for contiguous free blocks
    
    alt Blocks available
        Bitmap-->>VMM: Return block range
        VMM->>Bitmap: Mark blocks as used
        VMM-->>Client: Return base allocated address
    else No sufficient blocks
        VMM->>OS: Call os_heap_reserve() to reserve more memory
        OS-->>VMM: Return new reservation or failure
        VMM-->>Client: Return address or out-of-memory error
    end
    
    Note over Client,OS: Memory commitment deferred to separate calls
```

**Sources:** [core/heap.c:1238-1340](), [core/heap.c:695-721]()

---

## Heap System

The heap system layers on the VMM to provide efficient, faster allocations resembling `malloc()` but customized for DynamoRIO's needs. It manages committed units of memory (`heap_unit_t`), free lists for common fixed-size blocks, and variable-sized allocations.

### Heap Hierarchy and Thread Locality

DynamoRIO maintains separate heaps for thread-local allocations and global shared allocations, optimizing for concurrency and flush/reset cycles.

```mermaid
graph TB
    subgraph "Per-Thread Private Heaps"
        TH["thread_heap_t"]
        TH_LOCAL["local_heap<br/>thread_units_t<br/>General allocations"]
        TH_NONPERS["nonpersistent_heap<br/>thread_units_t<br/>Fragments, linking<br/>Flushed on reset"]
        TH_REACH["reachable_heap<br/>thread_units_t<br/>32-bit reachable (x64 only)"]
        
        TH --> TH_LOCAL
        TH --> TH_NONPERS
        TH --> TH_REACH
    end
    
    subgraph "Thread-Shared (Global) Heaps"
        SHARED["allocated in heap_management_t"]
        GLOBAL_U["global_units<br/>Persistent global allocations"]
        GLOBAL_NP_U["global_nonpersistent_units<br/>Flushable on reset"]
        GLOBAL_UNPROT["global_unprotected_units<br/>Always writable"]
        GLOBAL_REACH_U["global_reachable_units<br/>32-bit reachable"]
        
        SHARED --> GLOBAL_U
        SHARED --> GLOBAL_NP_U
        SHARED --> GLOBAL_UNPROT
        SHARED --> GLOBAL_REACH_U
    end
    
    TH_LOCAL -->|"backed by"| VMM_HEAP["vmheap: vm_heap_t"]
    TH_NONPERS -->|"backed by"| VMM_HEAP
    GLOBAL_U -->|"backed by"| VMM_HEAP
    GLOBAL_NP_U -->|"backed by"| VMM_HEAP
    GLOBAL_UNPROT -->|"backed by"| VMM_HEAP
    
    TH_REACH -->|"backed by"| VMM_CODE["vmcode: vm_heap_t"]
    GLOBAL_REACH_U -->|"backed by"| VMM_CODE
    
    style VMM_HEAP fill:#e1f5ff
    style VMM_CODE fill:#ffe1e1
```

**Sources:** [core/heap.c:267-285](), [core/heap.c:651-680]()

### Thread Units (`thread_units_t`)

This structure manages memory units for a particular heap:

| Field | Type | Description |
|-------|------|-------------|
| `top_unit` | `heap_unit_t*` | Head of linked list of units |
| `cur_unit` | `heap_unit_t*` | Current unit for allocation bump-pointer |
| `free_list` | array of `heap_pc` pointers | Free lists indexed by block size |
| `num_units` | `int` | Number of units allocated (DEBUG) |
| `dcontext` | `dcontext_t*` | Thread owner, NULL for global |
| `which` | `which_vmm_t` | Indicates VMM type backing this heap |
| `writable` | `bool` | Current page protection state |

**Sources:** [core/heap.c:250-263]()

### Heap Units (`heap_unit_t`)

Each heap unit is a contiguous committed region of virtual memory containing allocated blocks and free space.

```mermaid
graph LR
    subgraph "heap_unit_t Layout"
        HEADER["heap_unit_t header containing metadata"]
        START_PC["start_pc<br/>Base address of allocated space"]
        ALLOCATED["Allocated blocks + free list blocks"]
        CUR_PC["cur_pc<br/>Bump-pointer for next allocation"]
        FREE_SPACE["Unallocated but committed space"]
        END_PC["end_pc (committed end)"]
        RESERVED["Reserved but not committed"]
        RES_END_PC["reserved_end_pc (end of reservation)"]
    end
    
    HEADER --> START_PC --> ALLOCATED --> CUR_PC --> FREE_SPACE --> END_PC --> RESERVED --> RES_END_PC
```

The unit uses a bump pointer allocation scheme inside committed space to minimize overhead.

**Sources:** [core/heap.c:219-232]()

### Block Size Strategy

To reduce fragmentation and improve efficiency, DynamoRIO allocates common sizes from fixed-size block free lists:

```c
// BLOCK_SIZES array sample (approximate sizes in bytes):
8,                      // For instr bits and smallest allocations
12 or 24,               // future_fragment_t size (platform dependent)
24,                     // fcache empties and vm_area_t objects
36 or 40,               // fragment + indirect_linkstub_t (debug/release sizes)
60-128,                 // fragment + direct_linkstub + cbr_fallthrough_linkstub combinations
256, 512, UINT_MAX      // Larger and variable-size allocations (UINT_MAX uses header)
```

Variable-length allocations use an in-band size header with freelist pointers stored in the blocks themselves when free.

**Sources:** [core/heap.c:104-143]()

### Allocation Flow

```mermaid
sequenceDiagram
    participant Client as "Client Request"
    participant API as "heap_alloc()/common_heap_alloc()"
    participant FREE_LIST as "Free List for block size"
    participant UNIT as "heap_unit_t"
    participant VMM as "VMM"
    
    Client->>API: Request allocation N bytes
    API->>API: Round N to nearest block size
    API->>FREE_LIST: Check free_list for that size
    
    alt Free block available
        FREE_LIST-->>API: Return free block
        API-->>Client: Allocated memory
    else No free block
        API->>UNIT: Check space in cur_unit
        alt Space available
            UNIT->>UNIT: Bump cur_pc to allocate
            UNIT-->>API: Block address
            API-->>Client: Allocated memory
        else Need more space
            API->>UNIT: Attempt extend by vmm_heap_commit()
            alt Extended successfully
                UNIT->>API: New space available
                API-->>Client: Allocated memory
            else Must allocate new unit
                API->>VMM: Reserve new heap unit memory
                VMM-->>API: New unit memory
                API->>UNIT: Link new unit into units list
                API-->>Client: Allocated memory in new unit
            end
        end
    end
```

**Sources:** [core/heap.c:1799-2090](), [core/heap.c:571-574]()

### Unit Growth Strategy

Heap units grow progressively:

| Option Name                  | Default (32-bit) | Default (64-bit) | Description                       |
|-----------------------------|------------------|------------------|---------------------------------|
| `initial_heap_unit_size`     | 8 KB             | 16 KB            | Starting size for thread-local units |
| `initial_global_heap_unit_size` | 16 KB         | 64 KB            | Starting size for global heap units |
| `max_heap_unit_size`         | 256 KB           | 1 MB             | Maximum size before allocating new unit |
| `heap_commit_increment`      | 64 KB            | 256 KB           | Increment size when extending committed memory |

Dynamically, units double in size up to max size; beyond that, new units are allocated.

**Sources:** [core/heap.c:184-187](), [core/optionsx.h:1254-1279]()

---

## Memory Allocation API

### Important Allocation Interfaces

| Function | Description |
| -------- | ----------- |
| `heap_alloc(dcontext_t *dcontext, size_t size, which_heap_t which)` | General allocator for thread-local heaps if dcontext is non-NULL, global otherwise. |
| `global_heap_alloc(size_t size, which_heap_t which)` | Allocates from global heap (thread-shared). |
| `nonpersistent_heap_alloc(dcontext_t *dcontext, size_t size, which_heap_t which)` | Allocates from nonpersistent flushable heap. |
| `heap_reachable_alloc(dcontext_t *dcontext, size_t size, which_heap_t which)` | Allocates memory reachable via 32-bit relative addressing on x64. |
| `heap_mmap(size_t size, int prot, which_heap_t which)` | Large allocations backed by mmap (bypasses heap units). |
| `stack_alloc(size_t size, app_pc min_addr)` | Special allocation for thread stacks with possible address constraints. |

Underlying all use `common_heap_alloc(thread_units_t *tu, size_t size, which_heap_t which)`.

```mermaid
graph TB
    subgraph "Allocation API"
        HA["heap_alloc()"]
        GHA["global_heap_alloc()"]
        NPHA["nonpersistent_heap_alloc()"]
        HRA["heap_reachable_alloc()"]
        HM["heap_mmap()"]
        SA["stack_alloc()"]
    end
    
    subgraph "Implementation"
        COMMON["common_heap_alloc(thread_units_t *, size_t, which_heap_t)"]
        VMM_RESERVE["vmm_heap_reserve_blocks()"]
        OS_RESERVE["os_heap_reserve()"]
    end
    
    HA --> COMMON
    GHA --> COMMON
    NPHA --> COMMON
    HRA --> COMMON
    
    HM --> VMM_RESERVE
    SA --> VMM_RESERVE
    
    COMMON --> VMM_RESERVE
    VMM_RESERVE --> OS_RESERVE
    
    style COMMON fill:#e1f5ff
    style VMM_RESERVE fill:#ffe1e1
```

**Sources:** [core/heap.h:206-210](), [core/heap.h:277-280](), [core/heap.h:291-295](), [core/heap.h:302-306]()

### Heap Accounting Categories

With `HEAP_ACCOUNTING` enabled (generally in debug builds), allocations are tracked by category:

| Category            | Use Case                          |
|---------------------|---------------------------------|
| `ACCT_FRAGMENT`     | Fragment structures              |
| `ACCT_COARSE_LINK`  | Coarse-grain linking data       |
| `ACCT_FRAG_FUTURE`  | Future fragments                |
| `ACCT_FRAG_TABLE`   | Fragment hash tables             |
| `ACCT_IBLTABLE`     | Indirect branch lookup tables   |
| `ACCT_TRACE`        | Trace structures                |
| `ACCT_FCACHE_EMPTY` | Code cache empty slots           |
| `ACCT_IR`           | Instruction representation (instr_t) |
| `ACCT_VMAREAS`      | Virtual memory area tracking     |
| `ACCT_CLIENT`       | Client library allocations       |
| `ACCT_OTHER`        | Miscellaneous                   |

When calling allocation/free functions, the category parameter is used to record stats and aid debugging.

**Sources:** [core/heap.h:46-84](), [core/heap.c:366-395]()

---

## x64 Reachability Constraints

On x64 platforms, DynamoRIO must ensure that code cache and certain heap objects reside within ±2GB reachable addresses for efficient 32-bit relative addressing used by instructions.

### Reachable Region Logic

The reachable heap region is computed such that all addresses in the `must_reach_region` (addresses the heap must be reachable from) fit within a ±2GB window relative to the heap allocations.

```mermaid
graph TB
    subgraph "Reachability Setup"
        REQ["request_region_be_heap_reachable(start, size)"]
        MUST_START["must_reach_region_start"]
        MUST_END["must_reach_region_end"]
        ALLOW_START["heap_allowable_region_start"]
        ALLOW_END["heap_allowable_region_end"]
    end
    
    subgraph "Constraints"
        CALC_START["must_start - 2GB"]
        CALC_END["must_end + 2GB"]
        HEAP_4GB_FLAG["-heap_in_lower_4GB option"]
        LIMIT_4GB["Range limited to below 4GB if flag set"]
    end
    
    REQ -->|"Updates"| MUST_START
    REQ -->|"Updates"| MUST_END
    
    MUST_START --> CALC_START
    MUST_END --> CALC_END
    
    CALC_START --> ALLOW_START
    CALC_END --> ALLOW_END
    
    HEAP_4GB_FLAG -->|If set| LIMIT_4GB
    LIMIT_4GB --> ALLOW_END (constrain)
    
    ALLOW_START -.-> MUST_START (must be <=)
    MUST_END -.-> ALLOW_END (must be <=)
```

**Sources:** [core/heap.c:443-461](), [core/heap.c:473-549]()

### Reachability Implementation

Macros calculate 32-bit reachable address bounds:

```c
#define REACHABLE_32BIT_START(must_start, must_end) \
    ((must_start) - INT_MAX)

#define REACHABLE_32BIT_END(must_start, must_end) \
    ((must_end) + INT_MAX)
```

Functions used:

- `bool rel32_reachable_from_vmcode(byte *target);`
- `bool rel32_reachable_from_current_vmcode(byte *target);`

These confirm whether a target address is reachable from the current or future code cache allocations.

**Sources:** [core/heap.c:481-549]()

---

## Virtual Memory Area Tracking

DynamoRIO tracks executable and other important memory regions with `vm_area_vector_t` structures maintaining lists of `vm_area_t` entries.

### VM Area Vectors and Entries

Several global and thread-local area vectors exist:

```mermaid
graph TB
    subgraph "Global VM Area Vectors"
        EXEC["executable_areas<br/>vm_area_vector_t<br/>All executable code regions"]
        DYNAMO["dynamo_areas<br/>vm_area_vector_t<br/>DR's memory"]
        FUTURE["futureexec_areas<br/>Regions soon becoming executable"]
        IAT["IAT_areas<br/>Import Address Tables"]
        EMULATE["emulate_write_areas<br/>Write-emulated regions"]
        PATCH["patch_proof_areas<br/>Tamper-resistant code"]
    end
    
    subgraph "Per-Thread VM Area Vectors"
        THREAD_AREAS["thread_data_t.areas<br/>Thread-local executable areas"]
    end
    
    subgraph "vm_area_t Structure"
        START["start: app_pc"]
        END["end: app_pc"]
        VM_FLAGS["vm_flags (uint): VM_WRITABLE, VM_DR_HEAP, etc."]
        FRAG_FLAGS["frag_flags (uint): FRAG_SHARED, FRAG_COARSE_GRAIN"]
        CUSTOM["union: fragment_t* or client data"]
#ifdef DEBUG
        COMMENT["comment string"]
#endif
    end
    
    EXEC -.-> START
    DYNAMO -.-> START
    THREAD_AREAS -.-> START
```

**Sources:** [core/vmareas.c:177-210](), [core/vmareas.h:56-70]()

### VM Area Vector API Operations

Operations on `vm_area_vector_t` such as adding, inserting, finding, and merging regions are thread-safe and use read-write locks for concurrency.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant API as "vmvector_*() API"
    participant Vector as "vm_area_vector_t"
    participant Lock as "Read-Write Lock"

    Client->>API: vmvector_add(v, start, end, data)
    API->>Lock: Acquire write lock
    Lock-->>API: Lock acquired

    API->>Vector: Find insert point and check for overlap
    alt Adjacent or overlapping
        API->>Vector: Merge or split existing regions
    else No overlap
        API->>Vector: Insert new area at position
    end

    API->>Lock: Release write lock
    API-->>Client: Done

    Note over Client,Lock: Lookups use read locks for concurrent reads
```

**Sources:** [core/vmareas.c:237-256](), [core/vmareas.h:145-213]()

### VM Area Vector Data Structure

`vm_area_vector_t` generic region tracking structure includes:

| Field                 | Type                      | Description                           |
|-----------------------|---------------------------|-------------------------------------|
| `buf`                 | `vm_area_t*`              | Array of areas, sorted by address   |
| `size`                | `int`                     | Capacity of array                   |
| `length`              | `int`                     | Number of entries currently stored |
| `flags`               | `uint`                    | Flags indicating vector properties  |
| `lock`                | `read_write_lock_t`       | Synchronization for shared vectors   |
| `free_payload_func`   | function pointer          | Frees payload on removal             |
| `split_payload_func`  | function pointer          | Splits payload for region splits    |
| `should_merge_func`   | function pointer          | Determines if two regions should merge |
| `merge_payload_func`  | function pointer          | Merges payloads on region merges    |

**Sources:** [core/vmareas.h:82-114](), [core/vmareas.c:214-232]()

### Executable Areas and Coarse Units

Executable areas track JIT-ed code regions. For coarse-grain fragments, each executable area holds a `coarse_info_t` with:

- A separate code cache and hashtable
- Frozen vs. active state for cache flushing
- Per-module information for fine-grain control

The API to access the coarse info is:

```c
coarse_info_t * get_executable_area_coarse_info(app_pc addr);
```

**Sources:** [core/vmareas.h:324-325](), [core/vmareas.c:2390-2411]()

---

## Synchronization

Memory management employs multiple locks to maintain thread-safe operations and to avoid deadlocks.

### Lock Hierarchy

```mermaid
graph TB
    subgraph "Lock Acquisition Order (Top to Bottom)"
        VMAREA_LOCK["dynamo_vm_areas_lock()<br/>Highest, must be acquired first"]
        HEAP_UNIT_LOCK["heap_unit_lock<br/>recursive_lock_t<br/>Manages heap units"]
        GLOBAL_ALLOC_LOCK["global_alloc_lock<br/>recursive_lock_t<br/>Global allocations"]
        VECTOR_LOCKS["Vector read_write_lock_t locks<br/>Per vector synchronization"]
        DEAD_TABLES_LOCK["dead_tables_lock<br/>mutex_t<br/>For IBT dead tables list"]
    end
    
    VMAREA_LOCK --> HEAP_UNIT_LOCK
    HEAP_UNIT_LOCK --> GLOBAL_ALLOC_LOCK
    GLOBAL_ALLOC_LOCK -.-> VECTOR_LOCKS
```

Usage pattern:

- Memory allocations acquire `global_alloc_lock`.
- VM area updates acquire `dynamo_vm_areas_lock` then `heap_unit_lock`.
- Locks must be acquired in the hierarchy to prevent deadlocks.

**Sources:** [core/heap.c:306-326](), [core/heap.c:351-358](), [core/vmareas.c:410-411]()

### Coordination Example

The heap code checks if it's safe to allocate or free heap units without risking deadlock:

```c
static bool
safe_to_allocate_or_free_heap_units()
{
    return ((!self_owns_recursive_lock(&global_alloc_lock) &&
             !self_owns_recursive_lock(&heap_unit_lock)) ||
            self_owns_dynamo_vm_area_lock());
}
```

This ensures either no conflicting locks are held or the VM area lock is held to prevent deadlock with that higher-priority lock.

**Sources:** [core/heap.c:353-358](), [core/vmareas.c:435-450]()

---

## Memory Protection

DynamoRIO implements protection of allocated memory regions according to security sensitivity and option flags.

### Protection Levels

```mermaid
graph TB
    subgraph "Memory Protection Classes"
        RARELY_PROT["DATASEC_RARELY_PROT<br/>(Options and rarely-modified globals)"]
        FREQ_PROT["DATASEC_FREQ_PROT<br/>(Frequently-modified global data)"]
        CXTSW_PROT["DATASEC_CXTSW_PROT<br/>(Context-switch protected)"]
        NEVER_PROT["DATASEC_NEVER_PROT<br/>(Always writable data)"]
    end
    
    subgraph "Heap Regions"
        LOCAL_HEAP["Local heap (thread-private)<br/>Can be protected or unprotected"]
        GLOBAL_HEAP["Global heap<br/>Can be process-wide protected"]
        UNPROT_HEAP["Unprotected heap<br/>Always writable"]
    end
    
    subgraph "Operations"
        UNPROTECT["SELF_UNPROTECT_DATASEC()"]
        PROTECT["SELF_PROTECT_DATASEC()"]
    end
    
    RARELY_PROT -.-> UNPROTECT -.-> PROTECT
```

### Heap Protection API

Protection API functions allow switching heap memory between writable and read-only:

- `void protect_local_heap(dcontext_t *dcontext, bool writable);`
- `bool local_heap_protected(dcontext_t *dcontext);`
- `void protect_global_heap(bool writable);`
- Unprotected heap allocations are always writable and allocated via:
  - `void *global_unprotected_heap_alloc(size_t size HEAPACCT(which_heap_t which));`
  - `void global_unprotected_heap_free(void *p, size_t size HEAPACCT(which_heap_t which));`

This scheme improves protection against tampering and exploits.

**Sources:** [core/heap.h:309-322](), [core/options.c:234-239]()

---

## Out-of-Memory Handling

DynamoRIO accounts for multiple causes of out-of-memory conditions and provides reporting and deferred reset handling.

### Out-of-Memory Sources

```c
typedef enum {
    OOM_INIT     = 0x1,  // Initial allocation failed - driver conflict
    OOM_RESERVE  = 0x2,  // Out of virtual address reservation (increase -vm_size)
    OOM_COMMIT   = 0x4,  // System-wide commit limit reached (increase pagefile)
    OOM_EXTEND   = 0x8,  // Failed to extend committed memory (usually commit limit)
} oom_source_t;
```

### Low Memory Event Flow

```mermaid
sequenceDiagram
    participant Alloc as "Allocation Request"
    participant VMM as "Virtual Memory Manager"
    participant Report as "report_low_on_memory()"
    participant Event as "Low Memory Event"
    participant Reset as "Reset and Recovery Handler"

    Alloc->>VMM: Request allocation
    VMM->>VMM: Attempt allocation
    
    alt Allocation fails
        VMM->>Report: Log memory low error (which, source, error)
        Report->>Event: Set low_on_memory_pending flag
        Report->>Report: Log error detail for diagnostics

        Event->>Reset: Trigger cleanup/reset at safe point
        Reset->>Reset: Free caches, flush flushable heaps
        Reset-->>VMM: Retry allocation after cleanup
    end
```

**Sources:** [core/heap.c:2556-2623](), [core/heap.c:329-333]()

---

## Key Data Structures Summary

### `heap_management_t`

Central struct managing all heap subsystems, allocated on the heap for self-protection:

```c
typedef struct _heap_management_t {
    vm_heap_t vmheap;                    // General heap VMM (any address)
    vm_heap_t vmcode;                    // Code cache + reachable heap VMM (x64 reachability)
    file_t dual_map_file;                // For W^X dual mapping support
    vm_addr_t vmcode_writable_base;     // Address base of writable view of vmcode
    vm_addr_t vmcode_writable_alloc;    // Current allocation in writable view
    heap_t heap;                        // Unit tracking for heap units
    thread_units_t global_units;         // Global persistent heap units
    thread_units_t global_nonpersistent_units; // Flushable on reset global heap units
    bool global_heap_writable;           // Current global heap writable status
    thread_units_t global_unprotected_units;   // Always writable heap units
    thread_units_t global_reachable_units;     // x64 reachable heap units
} heap_management_t;
```

**Sources:** [core/heap.c:651-681]()

### `thread_heap_t`

Per-thread heap consisting of three specialized heaps:

```c
typedef struct _thread_heap_t {
    thread_units_t *local_heap;           // General thread-private allocations
    thread_units_t *nonpersistent_heap;   // Fragment and linking allocations - flushed on reset
    thread_units_t *reachable_heap;       // x64 reachable heap allocations
#ifdef UNIX
    heap_pc fork_copy_start;              // Support for fork W^X copy regions
    size_t fork_copy_size;
    vm_area_vector_t *fork_copy_areas;
#endif
} thread_heap_t;
```

**Sources:** [core/heap.c:267-285]()

### `vm_area_t`

Represents a single contiguous virtual memory region with flags:

```c
typedef struct vm_area_t {
    app_pc start;              // Region start address (inclusive)
    app_pc end;                // Region end address (exclusive)
    uint vm_flags;             // VM_WRITABLE, VM_DR_HEAP, etc.
    uint frag_flags;           // FRAG_SHARED, FRAG_COARSE_GRAIN, etc.
#ifdef DEBUG
    char *comment;             // Debug string description
#endif
    union {
        fragment_t *frags;     // Fragment linked list (if applicable)
        void *client;          // Client custom data
    } custom;
} vm_area_t;
```

**Sources:** [core/vmareas.c:177-210]()

---

## Configuration Options Overview

Key memory configuration options (from `optionsx.h`) govern heap and VMM parameters:

| Option                        | Default (32-bit) | Default (64-bit) | Description                             |
|-------------------------------|------------------|------------------|---------------------------------------|
| `vm_size`                    | 256MB            | 2GB              | Virtual memory reservation size        |
| `vmm_block_size`             | 64KB             | 64KB             | Minimum VMM allocation block size      |
| `initial_heap_unit_size`     | 8KB              | 16KB             | Initial thread-local heap unit size    |
| `initial_global_heap_unit_size` | 16KB          | 64KB             | Initial global heap unit size           |
| `max_heap_unit_size`         | 256KB            | 1MB              | Maximum heap unit size before new unit |
| `heap_commit_increment`      | 64KB             | 256KB            | Committed memory extension size        |
| `guard_pages`                | true             | true             | Use guard pages for heap units          |
| `per_thread_guard_pages`     | true             | false            | Guard pages on thread-private allocations |
| `heap_in_lower_4GB`          | false            | false            | Force heap placement below 4GB on x64  |
| `reachable_heap`             | false            | false            | Place entire heap in reachable region   |

These options allow tuning based on platform, security, and performance requirements.

**Sources:** [core/optionsx.h:1254-1279](), [core/optionsx.h:1346-1377](), [core/optionsx.h:1634-1637]()

---

This completes the in-depth documentation of DynamoRIO's internal memory management components, including heap management structures, allocation flows, special reachable heaps on x64, VM area tracking, synchronization, protection, and out-of-memory handling mechanisms.

**Sources Recap:**

- [core/heap.c:1-5000]()
- [core/heap.h:1-350]()
- [core/vmareas.c:1-4000]()
- [core/vmareas.h:50-350]()
- [core/optionsx.h:1200-1400]()
- [core/options.c:200-300]()
- [core/utils.c:1-500]()
- [core/fcache.c:1-2000]()

---

# Page: Thread Management and Synchronization

# Thread Management and Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/dispatch.c](core/dispatch.c)
- [core/dynamo.c](core/dynamo.c)
- [core/globals.h](core/globals.h)
- [core/os_shared.h](core/os_shared.h)
- [core/synch.c](core/synch.c)
- [core/win32/callback.c](core/win32/callback.c)
- [core/win32/os.c](core/win32/os.c)
- [core/win32/os_exports.h](core/win32/os_exports.h)
- [core/win32/os_private.h](core/win32/os_private.h)
- [core/win32/syscall.c](core/win32/syscall.c)
- [core/win32/syscallx.h](core/win32/syscallx.h)
- [make/CMake_asm.cmake](make/CMake_asm.cmake)
- [suite/tests/api/detach_state.c](suite/tests/api/detach_state.c)
- [suite/tests/api/detach_state_shared.c](suite/tests/api/detach_state_shared.c)
- [suite/tests/api/detach_state_shared.h](suite/tests/api/detach_state_shared.h)
- [suite/tests/client-interface/external_detach_state.c](suite/tests/client-interface/external_detach_state.c)
- [suite/tests/client-interface/external_detach_state.runall](suite/tests/client-interface/external_detach_state.runall)
- [suite/tests/client-interface/external_detach_state.template](suite/tests/client-interface/external_detach_state.template)
- [suite/tests/linux/clone.c](suite/tests/linux/clone.c)
- [suite/tests/linux/thread.c](suite/tests/linux/thread.c)
- [suite/tests/linux/threadexit.c](suite/tests/linux/threadexit.c)
- [suite/tests/linux/threadexit2.c](suite/tests/linux/threadexit2.c)
- [suite/tests/pthreads/ptsig.c](suite/tests/pthreads/ptsig.c)
- [suite/tests/thread.h](suite/tests/thread.h)

</details>



This page details DynamoRIO's implementation of thread management and synchronization mechanisms, covering thread creation and exit, the architecture and key fields of the `dcontext_t` structure, thread-local storage (TLS), the lock hierarchy and deadlock prevention, and synchronization protocols for thread detachment and suspension.

---

## Thread Lifecycle

DynamoRIO manages application threads by intercepting their creation and exit, tracking each thread's execution via a dedicated per-thread data structure (`dcontext_t`). Threads transition through well-defined states under DynamoRIO control.

### Thread States and Transitions

Threads go through these main states:

```mermaid
stateDiagram-v2
    [*] --> Creating: Thread creation syscall intercepted
    Creating --> Initializing: dynamorio_thread_init()
    Initializing --> Running: Initialization complete
    Running --> Suspended: Suspend requested/synchronize operation
    Suspended --> Running: Thread resumed
    Running --> Exiting: Thread exit syscall intercepted
    Exiting --> Cleanup: dynamorio_thread_exit()
    Cleanup --> [*]: Thread cleaned and removed
    
    note right of Creating
        Unix: clone_record_t allocated and uninit_thread_count incremented
        Windows: intercepted via KiUserApcDispatcher or LdrInitializeThunk
    end note
    
    note right of Initializing
        Allocates dcontext_t
        Initializes thread-local storage (TLS)
        Registers thread in global thread table
    end note
    
    note right of Running
        Executing using DR's code cache
        Under control of DR instrumentation and dispatch
    end note
```

The handling of thread creation and exit is intercepted at OS boundaries to integrate the thread fully within DynamoRIO’s runtime.

**Sources:** [core/dynamo.c:1900-2100](), [core/unix/os.c:3800-4200](), [core/win32/callback.c:1200-1400]()

---

## Thread Creation and Initialization

### Thread Creation Interception

- **Unix**: System calls such as `clone`, `fork`, and `vfork` are intercepted to detect new thread or process creation.
- **Windows**: Thread creation is intercepted via kernel callbacks and APC (Asynchronous Procedure Calls), notably through `KiUserApcDispatcher` and `LdrInitializeThunk`.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant App as Application Thread
    participant ParentDR as Parent DR-controlled Thread
    participant OS as Operating System
    participant NewThreadDR as New DR-controlled Thread
    
    App->>ParentDR: Thread creation syscall (clone or similar)
    ParentDR->>ParentDR: Pre-syscall processing (e.g., allocate clone_record_t)
    ParentDR->>OS: Execute syscall to create thread
    OS->>NewThreadDR: New thread starts at intercepted entry point
    NewThreadDR->>NewThreadDR: dynamorio_thread_init() called
    NewThreadDR->>NewThreadDR: Allocate and initialize dcontext_t
    NewThreadDR->>NewThreadDR: Initialize TLS slots
    NewThreadDR->>ParentDR: Notify initialization complete
    ParentDR->>ParentDR: Post-syscall processing
    NewThreadDR->>NewThreadDR: Enter DynamoRIO dispatch loop
```

This flow ensures that every new thread is fully under DynamoRIO's control from its start.

**Sources:** [core/unix/os.c:3800-4200](), [core/win32/callback.c:2200-2500](), [core/dynamo.c:1900-2000]()

---

## The dcontext_t Structure

The `dcontext_t` structure embodies all per-thread data necessary for DynamoRIO to manage execution, including machine context, execution state, thread identifiers, and synchronization data.

### Structure Overview

```mermaid
graph TB
    DC["dcontext_t"]
    DC --> TR["thread_record_t* (thread_record)"]
    DC --> MC["priv_mcontext_t* (mcontext)"]
    DC --> UP["unprotected_context_t (upcontext)"]
    DC --> OS["os_thread_data_t* (os_field)"]
    DC --> SIG["thread_sig_info_t* (signal_field)"]
    DC --> DS["byte* (dstack)"]
    DC --> NT["app_pc (next_tag)"]
    DC --> LE["linkstub_t* (last_exit)"]
    DC --> WA["where_am_i_t (whereami)"]
    DC --> TID["thread_id_t (thread_id)"]
    DC --> OWN["bool (owning_thread)"]
    DC --> UC["bool (under_control)"]
```

- `thread_record`: Pointer to global thread record
- `mcontext`: Machine context representing CPU registers
- `upcontext`: Unprotected copy of machine context
- `os_field`: OS-specific thread data (e.g., stack base/top)
- `signal_field`: Signal-related thread info
- `dstack`: DynamoRIO’s private thread stack pointer
- `next_tag`: App PC to execute next
- `last_exit`: Last fragment/call exit stub
- `whereami`: Location indicator (DR code, app, fcache)
- `thread_id`: OS-assigned thread identifier
- `owning_thread`: Indicates if this thread owns the dcontext (mostly self)
- `under_control`: Whether thread is currently controlled by DR runtime

### Key Fields Explained

| Field             | Description                                                  |
|-------------------|--------------------------------------------------------------|
| `next_tag`        | Next application instruction pointer to be executed         |
| `last_exit`       | Linkstub that triggered last exit (e.g., a jump out of cache)|
| `mcontext`        | Full saved CPU context (register state)                      |
| `dstack`          | Separate DynamoRIO stack isolated from app stack             |
| `thread_id`       | OS thread identifier                                         |
| `under_control`   | Flag indicating thread is under DynamoRIO's management       |

**Sources:** [core/globals.h:1400-1800]()

---

## Thread-Local Storage (TLS)

### Overview

DynamoRIO relies on fast per-thread storage to quickly retrieve the current thread's `dcontext_t`. This is implemented using OS and architecture-specific TLS features, enabling efficient access in hot paths.

### TLS Implementation by Platform

| Platform       | TLS Mechanism                    | Access Method                                 |
|----------------|---------------------------------|----------------------------------------------|
| Linux x86      | Thread segments (GDT/LDT)        | `fs` segment register and offset             |
| Linux x64      | Thread segments (GDT)            | `fs` segment register and offset             |
| Linux ARM      | Hardware thread pointer register | `mrc p15, 0, <reg>, c13, c0, 3` instruction  |
| Linux AArch64  | Special system register          | `mrs <reg>, tpidr_el0`                        |
| Windows x86    | Thread Environment Block (TEB)  | `fs:[offset]`                                |
| Windows x64    | Thread Environment Block (TEB)  | `gs:[offset]`                                |
| macOS          | pthread library TLS             | `gs` segment (x64), special registers       |

### TLS Slot Layout

```mermaid
graph TB
    subgraph TLS_Mem_Region
        Slot0["Slot 0: Pointer to TLS memory itself"]
        Slot1["Slot 1: dcontext_t*"]
        SlotN["Slots 2 and onward: Client TLS"]
    end

    subgraph Access_Paths
        ASM["Assembly hot paths"]
        FAST["C Fast Path"]
        SLOW["C Slow Path (thread lookup)"]
    end

    ASM -->|Direct segment read| Slot1
    FAST -->|Macro reads from TLS offset| Slot1
    SLOW -->|Lookup by thread ID in global table| Slot1
```

### TLS Access

Fast thread access is achieved by reading the `dcontext_t*` directly from the TLS segment at a fixed offset. The macro `get_thread_private_dcontext()` encapsulates this:

```c
#define get_thread_private_dcontext() ((dcontext_t *)d_r_get_tls(tls_dcontext_offs))
```

Where `tls_dcontext_offs` is the slot offset for `dcontext_t*` in TLS, set at initialization.

### TLS Initialization and Cleanup

- `os_tls_init()` initializes TLS slots globally during process startup.
- On thread creation, the specific TLS slots are allocated and linked to the newly created `dcontext_t`.
- `os_tls_exit()` cleans up TLS data on thread termination.

**Sources:** [core/unix/os.c:2200-2400](), [core/win32/os.c:2200-2400](), [core/globals.h:1400-1600]()

---

## Synchronization Primitives and Lock Hierarchy

### Lock Types and Usage

DynamoRIO implements various locking primitives for thread synchronization:

```mermaid
graph TB
    mutex_t["mutex_t (basic lock)"]
    recursive_lock_t["recursive_lock_t (reentrant mutex)"]
    rwlock_t["read_write_lock_t"]

    mutex_t --> recursive_lock_t
    mutex_t --> rwlock_t

    mutex_t -- used for --> all_threads_lock
    recursive_lock_t -- used for --> thread_in_DR_exclusion
    rwlock_t -- used for --> vm_area_lock (example)
```

### Common Locks in Thread Management

| Lock Name             | Type           | Purpose                                  | Protection Level            |
|-----------------------|----------------|------------------------------------------|----------------------------|
| `thread_initexit_lock` | mutex_t        | Serializes thread creation and exit      | CXTSW_PROTECTED            |
| `all_threads_lock`     | mutex_t        | Protects global `all_threads` hash table | CXTSW_PROTECTED            |
| `thread_in_DR_exclusion` | recursive_lock_t | Tracks which threads are in DR code for detach | CXTSW_PROTECTED          |
| `initstack_mutex`      | spin_mutex_t   | Protects shared initstack during takeovers | NEVER_PROTECTED            |

### Lock Hierarchy to Prevent Deadlocks

```mermaid
graph TD
    L1["thread_initexit_lock (highest)"]
    L2["all_threads_lock"]
    L3["thread_in_DR_exclusion"]
    L4["per-thread synch_lock"]
    L5["Other subsystem locks (low-level)"]

    L1 --> L2 --> L3 --> L4 --> L5
```

- Locks must be acquired in this order.
- Avoid acquiring locks out of order to prevent deadlock.
- The highest locks guard thread lifecycle and global thread list modifications.
- Lower locks guard per-thread synchronization and other internal structures.

**Sources:** [core/synch.c:50-120](), [core/dynamo.c:260-300]()

---

## Thread Synchronization and Suspension

### Synchronization States and Transitions

```mermaid
stateDiagram-v2
    [*] --> Running: Thread actively executing
    Running --> SynchRequested: Initiator requests synchronization (synch_with_thread)
    SynchRequested --> AtSafeSpot: Target thread reaches safe spot (check_wait_at_safe_spot)
    AtSafeSpot --> Suspended: Thread suspends on synch_lock
    Suspended --> Running: Synchronization ends, thread resumed

    note right of SynchRequested
        pending_synch_count incremented,
        synch permissions updated
    end note

    note right of AtSafeSpot
        Thread checks for suspend,
        suspends itself if safe
    end note

    note right of Suspended
        Initiator performs flush, detach, or translation
    end note
```

### Synchronization API Summary

| Function                   | Description                                   |
|----------------------------|-----------------------------------------------|
| `synch_with_thread()`      | Synchronize and suspend a single thread       |
| `synch_with_all_threads()` | Synchronize and suspend all threads except caller |
| `end_synch_with_thread()`  | Resume a previously suspended thread          |
| `end_synch_with_all_threads()` | Resume all previously suspended threads         |
| `check_wait_at_safe_spot()`| Thread-side check for pending synchs, self-suspends if needed |

### Safe Spots for Suspension

Threads may only be safely suspended at specific known safe points to avoid inconsistent state or deadlocks:

| Safe Spot                | Description                                                                       |
|--------------------------|-----------------------------------------------------------------------------------|
| Dispatch Loop            | Before fragment lookup and cache entry                                          |
| System Call Suspension   | Before and after system calls, avoiding certain sensitive syscalls               |
| Clean Call Returns       | After client callbacks are complete, before returning to app                      |
| Signal Handler Delivery  | At signal handler context, before returning control                              |

Unsafe points include holding locks, executing user instrumented code, or mid-instruction.

### Detach Synchronization Flow

```mermaid
sequenceDiagram
    participant Detacher as Detaching Thread
    participant Target as Target Threads
    participant Cache as Code Cache
    participant OS as Operating System
    
    Detacher->>Detacher: Set global started_detach flag
    Detacher->>Detacher: Acquire thread_initexit_lock
    Detacher->>Target: Call synch_with_all_threads()
    
    loop Each thread suspended
        Target->>Target: Exit code cache
        Target->>Target: Reach safe spot
        Target->>Target: Suspend self on synch_lock
    end

    Detacher->>Cache: Flush code cache and restore hooks
    Detacher->>Detacher: Free thread and global resources
    Detacher->>Target: Call end_synch_with_all_threads()
    
    loop Threads resumed
        Target->>Target: Resume execution in DR
        Target->>OS: Switch back to native if needed
    end
    
    Detacher->>OS: Exit DR detaching thread
```

**Sources:** [core/dynamo.c:3500-3800](), [core/synch.c:400-900]()

---

## Global Thread Table Management

### Thread Table Structure

A global hash table (`all_threads`) maintains per-thread records (`thread_record_t`), indexed by thread ID for efficient lookup on synchronization, creation, and exit.

```mermaid
graph TB
    ATL["all_threads_lock (protects table)"]
    ATH["all_threads[] (hash table buckets)"]
    subgraph Buckets
        B0["Bucket 0"]
        B1["Bucket 1"]
        BN["Bucket N"]
    end
    subgraph Threads_in_Buckets
        TR1["thread_record_t"]
        TR2["thread_record_t"]
        TR3["thread_record_t"]
    end

    ATL --> ATH
    ATH --> Buckets
    B0 --> TR1
    B1 --> TR2
    BN --> TR3
```

### Thread Record Fields Overview

| Field                  | Description                         |
|------------------------|-------------------------------------|
| `id`                   | Operating system thread ID          |
| `dcontext`              | Pointer to the thread's dcontext    |
| `under_dynamo_control` | Flag whether thread is under DR     |
| `execve`               | For Unix, marks thread during execve transition |
| `retakeover`           | Needs to be retaken over by DR runtime for control |
| `next`                 | Next thread_record in hash bucket chain |
| `synch`                | Thread synchronization data (thread_synch_data_t) |

### Thread Table Operations

**Adding a New Thread:**

```mermaid
graph LR
    NewThread["New thread"]
    Lock1["Acquire thread_initexit_lock"]
    Lock2["Acquire all_threads_lock"]
    Add["Add thread_record_t to all_threads hash"]
    Update["Increment num_known_threads"]
    Unlock["Release locks"]

    NewThread --> Lock1 --> Lock2 --> Add --> Update --> Unlock
```

**Looking Up a Thread:**

- Hash by thread ID to find correct bucket.
- Iterate linked list in bucket to find matching record.
- Protected by `all_threads_lock` (read or write as needed).

**Removing a Thread:**

```mermaid
graph LR
    ThreadExit["Thread exiting"]
    Lock1["Acquire thread_initexit_lock"]
    Lock2["Acquire all_threads_lock"]
    Remove["Remove thread_record_t from all_threads"]
    Update["Decrement num_known_threads"]
    Unlock["Release locks"]
    Free["Free thread_record_t storage"]

    ThreadExit --> Lock1 --> Lock2 --> Remove --> Update --> Unlock --> Free
```

**Sources:** [core/dynamo.c:1500-1900](), [core/globals.h:1100-1200]()

---

## Thread-Local Stack Management

### Separate DynamoRIO Stack (dstack)

DynamoRIO assigns each thread its own private stack (dstack), distinct from the application's native stack, used during DR's internal execution (dispatch, clean calls, exceptions).

### Stack Usage and Switching

```mermaid
graph TB
    AppStack["Application Stack (app_xsp)"]
    Dstack["DynamoRIO Stack (dstack)"]
    InitStack["Initial DR initialization stack (d_r_initstack)"]

    DispatchLoop["Dispatch Loop (uses dstack)"]
    CodeCache["Code Cache Execution (uses app stack)"]
    CleanCall["Client Clean Call (uses dstack)"]
    SysCall["System Calls (uses app stack)"]

    EnterFCACHE["fcache_enter: switch to app stack"]
    ExitFCACHE["fcache_exit: switch back to dstack"]

    DispatchLoop --> Dstack
    CodeCache --> AppStack
    CleanCall --> Dstack
    SysCall --> AppStack

    EnterFCACHE --> AppStack
    ExitFCACHE --> Dstack

    InitStack --> DispatchLoop
```

- `dstack` is allocated per thread, typically 56KB by default (configurable by `-stack_size`).
- `d_r_initstack` is a shared global stack used during early thread takeover initialization.
- To transfer control between DR-managed code and application code, stacks are switched accordingly.

### Stack Layout and Protection

- `dstack` is allocated from a special heap separated from the application’s stack.
- No guard pages by default due to performance considerations.
- In debug builds, stack bounds are sometimes checked.

**Sources:** [core/dynamo.c:1900-2100](), [core/arch/x86/x86.asm:500-700](), [core/globals.h:400-450]()

---

## Thread Initialization and Cleanup Sequence

### Initialization Flow

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant Intercept as Interception Point (callback, APC)
    participant Initialize as dynamorio_thread_init
    participant DContext as dcontext_t Creation
    participant TLS as TLS Setup
    participant Dispatch as Dispatch Loop
    
    OS->>Intercept: New thread creation or injection
    Intercept->>Initialize: Interception handler calls dynamorio_thread_init()
    Initialize->>DContext: Allocate and initialize dcontext_t
    DContext->>TLS: Setup thread-local storage with dcontext pointer
    Initialize->>Initialize: Add thread to all_threads
    Initialize->>Initialize: Perform OS-specific thread initialization
    Initialize->>Dispatch: Enter the DynamoRIO control dispatch loop
    Dispatch->>Dispatch: Begin instrumented execution
```

**Sources:** [core/dynamo.c:1900-2200](), [core/unix/os.c:3800-4200]()

### Cleanup Flow

```mermaid
sequenceDiagram
    participant App as Application Code
    participant Exit as Thread Exit Handler
    participant Synch as Synchronization for Exit
    participant Cleanup as Cleanup Routine
    participant OS as Operating System
    
    App->>Exit: Thread exit detected (syscall intercepted)
    Exit->>Synch: Ensure no outstanding synchronizations are pending
    Synch->>Synch: Wait for safe spots or resume threads as needed
    Exit->>Cleanup: Invoke dynamo_thread_exit()
    Cleanup->>Cleanup: Execute client-defined thread exit procedures
    Cleanup->>Cleanup: Free thread fragments and other resources
    Cleanup->>Cleanup: Remove thread from all_threads table
    Cleanup->>Cleanup: Free dcontext_t and associated memory
    Cleanup->>OS: Perform real thread exit syscall to OS
    OS->>OS: Thread terminates
```

**Sources:** [core/dynamo.c:2200-2500](), [core/unix/os.c:4200-4600]()

---

## Platform-Specific Thread Management Details

### Unix-Specific Aspects

- Uses syscall interception (clone, fork) for thread/process creation.
- Maintains `clone_record_t` per new thread during creation.
- Handles special clone flags: `CLONE_VM`, `CLONE_THREAD`, `CLONE_SETTLS`, and `CLONE_CHILD_CLEARTID`.
- For `execve`, reinitializes DR state and resets thread management structures.
- Supports futex synchronization for thread exit.

**Sources:** [core/unix/os.c:3800-4600]()

### Windows-Specific Aspects

- Intercepts thread creation via callbacks at `KiUserApcDispatcher` and `LdrInitializeThunk`.
- Manages Windows Thread Environment Block (TEB) for thread-local data.
- Handles Asynchronous Procedure Calls (APCs) and Structured Exception Handling (SEH).
- Uses special IPC and synchronization mechanisms for thread takeover and detach.
- Has dedicated code paths for 32-bit, 64-bit, and WOW64 threads.

**Sources:** [core/win32/callback.c:1200-2500](), [core/win32/os.c:1800-2200]()

---

## Summary

DynamoRIO employs a comprehensive thread management and synchronization system that:

- Intercepts thread creation and exit to manage thread control throughout its lifecycle.
- Maintains a rich `dcontext_t` structure with all thread state for efficient instrumentation and execution.
- Utilizes fast thread-local storage mechanisms tailored to each platform’s architecture to access per-thread data with minimal overhead.
- Implements a strict lock hierarchy and specialized synchronization primitives to prevent deadlocks during complex operations such as detach and flush.
- Provides mechanisms for safe thread suspension and resumption only at well-defined "safe spots" in execution.
- Tracks threads in a global hash table facilitating efficient thread lookup and management.
- Isolates its own runtime stack (dstack) per thread, switching stacks between DR and application code as needed.
- Supports platform-specific nuances via dedicated OS and architecture-specific code paths.

This design balances the need for fast runtime execution in the common case with robust control and correctness in exceptional operating conditions.

---

### Key Source Files

- Thread initialization, exit, and global thread table management: [`core/dynamo.c`](core/dynamo.c:1850-2550)
- Synchronization primitives and thread suspension: [`core/synch.c`](core/synch.c:40-900)
- Unix thread creation and TLS management: [`core/unix/os.c`](core/unix/os.c:2200-4600)
- Windows thread callbacks and interception: [`core/win32/callback.c`](core/win32/callback.c:1200-2500)
- Windows TLS and system calls: [`core/win32/os.c`](core/win32/os.c:1800-2600)

---

# Diagrams Bridging Natural Language to Code Entities

### Thread Lifecycle and Key Functions Mapping

```mermaid
graph LR
    ThreadCreation["Thread creation syscall intercepted"]
    dynamorio_thread_init["dynamorio_thread_init() [core/dynamo.c:1900-1970]"]
    Allocate_dcontext["Allocate dcontext_t [core/dynamo.c:1950-1990]"]
    Initialize_TLS["Initialize TLS slots [core/unix/os.c:2300-2400], [core/win32/os.c:2200-2400]"]
    Add_to_all_threads["Add to all_threads hash [core/dynamo.c:1600-1700]"]
    Enter_dispatch["Enter dispatch loop d_r_dispatch() [core/dispatch.c:130-300]"]

    ThreadCreation --> dynamorio_thread_init --> Allocate_dcontext --> Initialize_TLS --> Add_to_all_threads --> Enter_dispatch
```

### Synchronization Locks and Functions Mapping

```mermaid
graph TD
    synch_with_thread["synch_with_thread() [core/synch.c:400-500]"]
    synch_with_all_threads["synch_with_all_threads() [core/synch.c:500-600]"]
    end_synch_with_thread["end_synch_with_thread() [core/synch.c:600-700]"]
    thread_initexit_lock["thread_initexit_lock mutex [core/globals.h:1700-1750]"]
    all_threads_lock["all_threads_lock mutex [core/globals.h:1750-1800]"]
    thread_synch_lock["per-thread spin_mutex_t synch_lock [core/synch.c:58-70]"]

    synch_with_all_threads -->|Acquires| thread_initexit_lock & all_threads_lock
    synch_with_thread -->|Acquires| thread_synch_lock
    end_synch_with_thread -->|Releases| thread_synch_lock
```

---

*This page is a leaf in the documentation hierarchy and covers thread management and synchronization in technical detail.*

Sources: `core/dynamo.c`, `core/unix/os.c`, `core/win32/callback.c`, `core/win32/os.c`, `core/synch.c`, `core/globals.h`, `core/dispatch.c`

---

# Page: OS Abstraction Layer

# OS Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/dispatch.c](core/dispatch.c)
- [core/dynamo.c](core/dynamo.c)
- [core/globals.h](core/globals.h)
- [core/os_shared.h](core/os_shared.h)
- [core/synch.c](core/synch.c)
- [core/unix/memcache.c](core/unix/memcache.c)
- [core/unix/memcache.h](core/unix/memcache.h)
- [core/unix/memquery.c](core/unix/memquery.c)
- [core/unix/memquery.h](core/unix/memquery.h)
- [core/unix/memquery_emulate.c](core/unix/memquery_emulate.c)
- [core/unix/memquery_linux.c](core/unix/memquery_linux.c)
- [core/unix/memquery_macos.c](core/unix/memquery_macos.c)
- [core/unix/os.c](core/unix/os.c)
- [core/unix/os_exports.h](core/unix/os_exports.h)
- [core/unix/os_private.h](core/unix/os_private.h)
- [core/unix/os_public.h](core/unix/os_public.h)
- [core/unix/signal.c](core/unix/signal.c)
- [core/unix/signal_macos.c](core/unix/signal_macos.c)
- [core/unix/signal_private.h](core/unix/signal_private.h)
- [core/win32/callback.c](core/win32/callback.c)
- [core/win32/os.c](core/win32/os.c)
- [core/win32/os_exports.h](core/win32/os_exports.h)
- [core/win32/os_private.h](core/win32/os_private.h)
- [core/win32/syscall.c](core/win32/syscall.c)
- [core/win32/syscallx.h](core/win32/syscallx.h)
- [suite/tests/api/static_maps_mixup.c](suite/tests/api/static_maps_mixup.c)
- [suite/tests/api/static_maps_mixup_novars.templatex](suite/tests/api/static_maps_mixup_novars.templatex)
- [suite/tests/api/static_maps_mixup_yesvars.templatex](suite/tests/api/static_maps_mixup_yesvars.templatex)

</details>



## Purpose and Scope

The OS Abstraction Layer in DynamoRIO provides a unified and consistent interface to platform-specific operating system functionality. This layer abstracts differences across supported OSes including Unix variants (Linux, macOS, Android) and Windows, allowing the DynamoRIO core runtime to operate uniformly regardless of the underlying environment.

Key areas covered by this abstraction include:

- System call interception and handling
- File descriptor and resource management
- Environment variable handling and preservation
- Thread-local storage (TLS) management
- Signal and exception handling
- Memory allocation primitives

Platform-specific implementations exist under `core/unix/` and `core/win32/` source directories. This layer exposes functionality to the rest of the DynamoRIO framework while hiding OS-specific details behind common interfaces.

## Architecture Overview

The OS Abstraction Layer bridges the DynamoRIO core runtime and the OS kernel. Its modular design divides into a shared interface plus Unix-specific and Windows-specific backends.

```mermaid
graph TB
    subgraph "DynamoRIO Core"
        DISPATCH["d_r_dispatch<br/>Execution Loop"]
        FRAGMENT["Fragment Management"]
        MEMORY["Memory Management"]
        THREAD["Thread Management & TLS"]
    end

    subgraph "OS Abstraction Layer"
        OSSHARED["os_shared.h<br/>Shared OS Interface"]

        subgraph "Unix Implementation"
            UNIXOS["core/unix/os.c<br/>Unix OS Routines"]
            SIGNAL["core/unix/signal.c<br/>Signal Handling"]
            UNIXEXPORTS["core/unix/os_exports.h<br/>Unix Exports"]
        end

        subgraph "Windows Implementation"
            WINOS["core/win32/os.c<br/>Windows OS Routines"]
            CALLBACK["core/win32/callback.c<br/>Callbacks/APC"]
            SYSCALL["core/win32/syscall.c<br/>Syscall Handling"]
            WINEXPORTS["core/win32/os_exports.h<br/>Windows Exports"]
        end
    end

    subgraph "Operating System Kernel"
        KERNEL["Kernel"]
        SYSCALLS["System Calls"]
    end

    DISPATCH --> OSSHARED
    FRAGMENT --> OSSHARED
    MEMORY --> OSSHARED
    THREAD --> OSSHARED

    OSSHARED --> UNIXOS
    OSSHARED --> WINOS

    UNIXOS --> SYSCALLS
    SIGNAL --> KERNEL
    WINOS --> SYSCALLS
    CALLBACK --> KERNEL
    SYSCALL --> SYSCALLS
```

*Sources: [core/os_shared.h:1-300](), [core/unix/os_exports.h:1-100](), [core/win32/os_exports.h:1-100]()*


## Core Components

### Initialization and Lifecycle

The OS Abstraction Layer initializes during or shortly after DynamoRIO startup and provides lifecycle management functions. Core initialization functions include:

| Function           | Purpose                                  | Applicable Platform    |
|--------------------|------------------------------------------|-----------------------|
| `d_r_os_init()`    | Initializes OS-related structures and state | Unix and Windows      |
| `os_tls_init()`    | Initializes thread-local storage mechanism | Unix and Windows      |
| `os_heap_init()`   | Prepares OS heap interface for DynamoRIO allocations | Unix and Windows |
| `os_thread_init(dctx, os_data)` | Per-thread OS initialization called during thread setup | Unix and Windows |
| `os_thread_exit(dctx, other_thread)` | Per-thread cleanup on thread exit | Unix and Windows      |
| `os_slow_exit()`   | Full cleanup—called on detach (debug mode) | Unix and Windows      |
| `os_fast_exit()`   | Quick cleanup called on process exit     | Unix and Windows      |

These functions prepare DynamoRIO to intercept system calls, manage resources, and coordinate with OS threading and memory subsystems.

*Sources: [core/os_shared.h:49-104](), [core/unix/os.c:1-500](), [core/win32/os.c:1-500]()*


### System Call Interception

DynamoRIO intercepts system calls to mediate and instrument their handling. The mechanism differs by OS, but the abstraction layer presents a transparent interface upward.

#### System Call Interception Flow Diagram

```mermaid
graph TB
    APP["Application Code"]

    subgraph "Windows Path"
        WINSYSCALL["System Call Wrappers in ntdll.dll"]
        WINTRAMP["Syscall Trampolines<br/>Interception Code"]
        WINCB["Callback Dispatcher<br/>KiUserCallbackDispatcher"]
        WINAPC["APC Dispatcher<br/>KiUserApcDispatcher"]
    end

    subgraph "Unix Path"
        UNIXSYSCALL["System Call Invocation<br/>int 0x80 / syscall / sysenter"]
        UNIXSIGNAL["Signal Handler<br/>main_signal_handler"]
        VSYSCALL["vsyscall/vdso Code Page"]
    end

    subgraph "DynamoRIO Core"
        PRESYSCALL["pre_system_call()"]
        POSTSYSCALL["post_system_call()"]
        DISPATCH["d_r_dispatch Execution Loop"]
    end

    APP --> WINSYSCALL
    APP --> UNIXSYSCALL
    APP --> VSYSCALL

    WINSYSCALL --> WINTRAMP
    WINCB --> WINTRAMP
    WINAPC --> WINTRAMP
    WINTRAMP --> PRESYSCALL

    UNIXSYSCALL --> PRESYSCALL
    VSYSCALL --> PRESYSCALL
    UNIXSIGNAL --> DISPATCH

    PRESYSCALL --> POSTSYSCALL
    POSTSYSCALL --> DISPATCH
```

**Windows Implementation**  
- Uses interception trampolines injected near the DynamoRIO DLL within ntdll.dll syscall wrappers to intercept system calls.  
- Maintains allocated buffers `interception_code_array` for hooking, with clear ranges `syscall_trampolines_start` and `syscall_trampolines_end`.  
- Hooks also cover asynchronous kernel callbacks, APCs, and structured exceptions (via `KiUserCallbackDispatcher`, `KiUserApcDispatcher`, etc.).  

**Unix Implementation**  
- Uses signal handlers and kernel-mediated control transfer mechanisms to detect syscall entry and exit points.  
- Leverages vsyscall/vdso pages and signal trampoline handlers (`main_signal_handler()`) to manage syscall interception.  

*Sources: [core/win32/callback.c:89-118](), [core/win32/syscall.c:1-100](), [core/unix/os.c:411-437](), [core/unix/signal.c:273-276]()*


### File and Resource Management

DynamoRIO maintains its own resource tables tracking files and handles to prevent interference with application code and to manage lifecycle correctly.

#### Unix File Descriptor Management

DynamoRIO uses a generic table `fd_table` to track file descriptors it owns, separate from application FDs:

- Supports up to `MAX_FD_ADD_PRE_HEAP` descriptors reserved early.
- Each FD entry maintains flags like `DR_FILE_CLOSE_ON_FORK` (indicates FD should be closed in child after fork) or `DR_FILE_ALLOW_LARGE` (exempt from FD limits).
- Provides operations for adding/removing entries, and closes file descriptors through `close_file()`.

```mermaid
graph LR
    subgraph "File Descriptor Management"
        FD_TABLE["fd_table (generic_table_t)"]
        FD_PREHEAP["fd_add_pre_heap[MAX_FD_ADD_PRE_HEAP]"]
        APP_RLIMIT["app_rlimit_nofile - app FD limit"]
        MIN_DR_FD["min_dr_fd - lowest DR FD for collision avoidance"]
    end

    subgraph "Operations"
        FD_ADD["fd_table_add()"]
        FD_REMOVE["fd_table_remove()"]
        FD_CLOSE["close_file()"]
    end

    FD_PREHEAP --> FD_TABLE
    APP_RLIMIT --> MIN_DR_FD
    FD_ADD --> FD_TABLE
    FD_REMOVE --> FD_TABLE
    FD_CLOSE --> FD_REMOVE
```

*Sources: [core/unix/os.c:345-370](), [core/unix/os_private.h:140-160]()*  

#### Windows Handle Management

- On Windows, resources are managed via HANDLEs wrapped in `file_t` types.  
- Dedicated APIs perform open/close/duplication handling for files and synchronization objects.  

*Sources: [core/win32/os_exports.h:176-180]()*


### Environment Variable Handling

DynamoRIO preserves application environment consistency by managing environment variables outside libc.

#### Unix Environment Variable Handling

- Maintains a private pointer `our_environ` to the environment array, reflecting the kernel-provided environment on startup.
- Provides libc-independent environment lookup functions like `our_getenv()`, which iterate directly over `our_environ`.
- Supports `our_unsetenv()` for removing environment variables by shifting entries.
- Supports `disable_env()` to mark variables as disabled without removing (preserves AUXV data).
- Updates environment pointer via `dynamorio_set_envp()` at process start or early injections.

```mermaid
graph TB
    KERNEL["Kernel Stack Initialization"]

    OURENVIRON["our_environ (char ** environment array)"]

    GETENV["our_getenv(name)"]
    UNSETENV["our_unsetenv(name)"]
    DISABLEENV["disable_env(name)"]
    SETENVP["dynamorio_set_envp(envp)"]

    KERNEL --> SETENVP
    SETENVP --> OURENVIRON

    OURENVIRON --> GETENV
    OURENVIRON --> UNSETENV
    OURENVIRON --> DISABLEENV
```

- This design avoids reliance on libc’s `environ` which may be replaced or corrupted.
- It ensures correctness when execve or fork is used.

*Sources: [core/unix/os.c:166-174](), [core/unix/os.c:622-733]()*  

#### Windows Environment Handling

- On Windows, environment details are cached from the Process Environment Block (PEB), referenced by `peb_ptr`.
- PEB caching improves efficiency as accessing the environment from Windows APIs is less uniform.

*Sources: [core/win32/os.c:111-112](), [core/win32/os_private.h:1-100]()*


### Thread-Local Storage (TLS)

DynamoRIO relies heavily on TLS for storing and quickly accessing per-thread state (`dcontext_t`). TLS usage differs substantially across Unix and Windows.

#### Unix TLS Architecture

- On Unix, DynamoRIO typically steals or hijacks a segment register (e.g., `%fs` on x86 or `%gs` on x64) for its own TLS access.  
- Multiple TLS implementation variants exist:

| TLS Type               | Description                              |
|------------------------|------------------------------------------|
| `TLS_TYPE_MANGLED`     | Directly mangle segment selectors       |
| `TLS_TYPE_ARCH_PRCTL`  | Using `arch_prctl` syscall to set FS/GS |
| `TLS_TYPE_MOD_GDT`     | Modifying Global Descriptor Table entries for TLS |

- The per-thread TLS structure `os_local_state_t` contains pointers to TLS and stack info; DynamoRIO accesses it via the stolen segment.

```mermaid
graph TB
    TLS_GLOBAL["tls_global_type"]

    subgraph "TLS Methods"
        TLS_MANGLE["TLS_TYPE_MANGLED<br/>Segment selector mangling"]
        TLS_ARCH_PRCTL["TLS_TYPE_ARCH_PRCTL<br/>arch_prctl syscall"]
        TLS_GDT_MOD["TLS_TYPE_MOD_GDT<br/>GDT modification"]
    end

    subgraph "TLS Structures"
        OS_LOCAL_STATE["os_local_state_t"]
        LOCAL_STATE["local_state_t"]
        DCONTEXT["dcontext_t"]
        APP_TLS_BASE["App TLS base"]
    end

    TLS_GLOBAL --> TLS_MANGLE
    TLS_GLOBAL --> TLS_ARCH_PRCTL
    TLS_GLOBAL --> TLS_GDT_MOD

    TLS_MANGLE --> OS_LOCAL_STATE
    TLS_ARCH_PRCTL --> OS_LOCAL_STATE
    TLS_GDT_MOD --> OS_LOCAL_STATE

    OS_LOCAL_STATE --> LOCAL_STATE
    LOCAL_STATE --> DCONTEXT
    LOCAL_STATE --> APP_TLS_BASE
```

*Sources: [core/unix/os_exports.h:66-98](), [core/unix/tls.h:1-100](), [core/unix/os.c:236-243]()*  

#### Windows TLS Architecture

- Windows allocates TLS slots through OS APIs and stores per-thread data in the Thread Environment Block (TEB).  
- DynamoRIO caches TLS offsets `tls_local_state_offs` and `tls_dcontext_offs` for efficient JNI-like quick access from inline assembly.  

*Sources: [core/win32/os.c:147-150]()*


### Signal and Exception Handling

The OS Abstraction Layer manages asynchronous event handling in a cross-platform manner:

| Platform | Mechanism             | DynamoRIO Entry Point / Hook                         |
|----------|----------------------|----------------------------------------------------|
| Unix    | Signals              | `main_signal_handler()` and related signal APIs    |
| Windows | Structured Exceptions| Hooked via `KiUserExceptionDispatcher`             |
| Windows | APCs (Asynchronous Procedure Calls) | Hooked via `KiUserApcDispatcher`         |
| Windows | Callbacks            | Hooked via `KiUserCallbackDispatcher`              |

#### Unix Signal Handling

- Signal handling state is managed per-thread using structures like `thread_sig_info_t` which track pending signals, signal masks, and handlers.
- Signal interception logic manages delivery, deferral, and execution in coordination with the DynamoRIO execution loop.

#### Windows Exception and Callback Handling

- Windows interception hooks are installed into kernel dispatch points inside ntdll.dll.
- The interception buffer `interception_code_array` hosts trampoline code for callbacks and exceptions.
- Dispatcher addresses: `exception_pc`, `callback_pc`, `apc_pc` mark the interception entry points.

*Sources: [core/unix/signal.c:273-276](), [core/unix/signal_private.h:1-100](), [core/win32/callback.c:96-114]()*


## Memory Allocation Interface

DynamoRIO abstracts platform-specific memory allocation primitives:

### Unix Memory Allocation

- Memory allocation uses `mmap()` with flags `MAP_ANONYMOUS` and optionally `MAP_32BIT`, and protections specified.
- Functions:  

  - `os_raw_mem_alloc()` reserves address space, optionally with executable or reachable properties (reachable refers to limited 32-bit PC-relative addressability).
  - `os_raw_mem_free()` unmaps previously allocated regions.
- Also has support for Linux-specific features like `brk` emulation for early heap allocations and `app_brk_map`.

```mermaid
graph LR
    RAW_ALLOC["os_raw_mem_alloc()"]
    RAW_FREE["os_raw_mem_free()"]

    MMAP["mmap() with MAP_ANONYMOUS"]
    MUNMAP["munmap()"]

    REACHABLE_ALLOC["Reachable Allocation<br/>32-bit offset limited"]
    BRK_EMUL["brk emulation on Linux i#1004"]

    RAW_ALLOC --> MMAP
    RAW_FREE --> MUNMAP
    RAW_ALLOC --> REACHABLE_ALLOC
    MMAP --> BRK_EMUL
```

*Sources: [core/unix/os.c:371-376](), [core/os_shared.h:106-135]()*  

### Windows Memory Allocation

- Windows uses `VirtualAlloc()` and `VirtualFree()` with separation of reserve and commit steps.
- Page protection constants (`PAGE_READWRITE`, `PAGE_EXECUTE_READWRITE`, etc.) control allocation properties.

*Sources: [core/win32/os.c:1-200]()*


## Platform-Specific Extensions

### Unix-Specific Functionality

- Fork/clone interception to maintain DynamoRIO context across process creation.
- Execve handling preserving environment.
- vfork emulation for older kernels (PR 237).
- Parsing `/proc/self/maps` to track loaded modules and memory regions.
- Handling mremap syscall behavior (PR 1004).
- Memory dump facilities for debugging (`dr_create_memory_dump()`).

*Sources: [core/unix/os.c:195-244](), [core/unix/os_private.h:1-100]()*  

### Windows-Specific Functionality

- Early injection at distinct points (`INJECT_LOCATION_*`) for threads and processes.
- Thread interception mechanisms via `LdrInitializeThunk`.
- Hooking callback, APC, and exception dispatchers.
- Multiple OS version-specific syscall tables for compatibility.
- Wow64 (32-bit on 64-bit) syscall support with separate syscall number arrays.
- Dynamic syscall number resolution for compatibility with Windows updates.

*Sources: [core/win32/callback.c:1-300](), [core/win32/syscall.c:1-200](), [core/win32/syscallx.h:1-100]()*


## Key Data Structures

| Structure              | Description                                                         | Location            |
|------------------------|---------------------------------------------------------------------|---------------------|
| `os_local_state_t`     | Unix per-thread OS-private state: TLS info, signal mask, thread data| [core/unix/os_private.h:90-150]()    |
| `os_thread_data_t`     | Windows per-thread OS-private state: stack info, synchronization    | [core/win32/os_private.h:52-150]()   |
| `thread_sig_info_t`    | Unix signal handling, per-thread and per-signal state              | [core/unix/signal_private.h:1-100]() |
| `intercept_map_t`      | Windows interception hook mappings                                 | [core/win32/callback.c:156-169]()     |

These structures maintain thread-local and process-local OS state that supports the abstraction layer’s operation.

## Initialization Sequence

The typical initialization sequence in DynamoRIO involves OS abstraction layer setup and integration with the core runtime:

```mermaid
sequenceDiagram
    participant App
    participant Init as "DynamoRIO Initialization"
    participant OS as "OS Abstraction Layer"
    participant Kernel

    App->>Init: dynamorio_app_init()
    Init->>OS: d_r_os_init()
    OS->>OS: os_page_size_init()
    OS->>OS: syscalls_init()
    OS->>OS: os_tls_init()
    OS->>Kernel: Initialize Thread-Local Storage access
    OS->>OS: os_heap_init()
    OS->>OS: Register signal/exception handlers
    Init->>OS: os_thread_init(dcontext)
    OS->>OS: Set up per-thread OS structures & TLS
    Init->>App: Control returns to application
```

This bootstraps DynamoRIO’s interface to the OS for further runtime operations such as syscall interception, thread management, and resource tracking.

*Sources: [core/dynamo.c:393-507](), [core/unix/os.c:1-1000](), [core/win32/os.c:1-1000]()*

---

# Page: Virtual Memory Area Tracking

# Virtual Memory Area Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/fragment.c](core/fragment.c)
- [core/fragment.h](core/fragment.h)
- [core/lib/statsx.h](core/lib/statsx.h)
- [core/utils.c](core/utils.c)
- [core/utils.h](core/utils.h)
- [core/vmareas.c](core/vmareas.c)
- [core/vmareas.h](core/vmareas.h)
- [suite/tests/api/static_signal.c](suite/tests/api/static_signal.c)
- [suite/tests/api/static_signal.expect](suite/tests/api/static_signal.expect)
- [suite/tests/client-interface/execfault.c](suite/tests/client-interface/execfault.c)
- [suite/tests/linux/bad-signal-stack.c](suite/tests/linux/bad-signal-stack.c)
- [suite/tests/linux/signal-base.h](suite/tests/linux/signal-base.h)
- [suite/tests/linux/sigplain-base.h](suite/tests/linux/sigplain-base.h)
- [suite/tests/security-common/selfmod.c](suite/tests/security-common/selfmod.c)
- [suite/tests/security-common/selfmod.template](suite/tests/security-common/selfmod.template)

</details>



## Purpose and Scope

The Virtual Memory Area (VM area) tracking subsystem in DynamoRIO manages comprehensive metadata about the application's address space regions. Its essential functions include:

- Tracking executable and writable memory regions, including their properties and flags.
- Associating code fragments (`fragment_t`) with their originating memory regions (`vm_area_t`).
- Detecting and handling self-modifying code (SMC) by monitoring writes to executable pages.
- Coordinating with the code cache to maintain cache consistency upon memory modifications.
- Supporting security and instrumentation policies via detailed region tracking and flags.

This page details the data structures, synchronization models, data flow, and key functions used to implement VM area tracking, including the handling of executable regions, fragment-to-vm-area association, and SMC detection.

**Sources:** [core/vmareas.c:37-39](), [core/vmareas.h:37-114]()

---

## Core Data Structures

### vm_area_t

The `vm_area_t` struct encapsulates metadata for a contiguous range of virtual memory addresses. It maintains flags reflecting memory region properties and links to fragments derived from that region.

```mermaid
classDiagram
    class vm_area_t {
        +app_pc start
        +app_pc end
        +uint vm_flags
        +uint frag_flags
        +char *comment
        +union {
            fragment_t *frags
            void *client
        } custom
    }
    
    note for vm_area_t "Represents [start, end) interval\n vm_flags: memory protections and state\n frag_flags: flags for fragments in this area\n custom.frags: head of fragment list for this region\n custom.client: client-specific custom data"
```

- **start, end:** Boundaries of the memory region (half-open interval).
- **vm_flags:** Bitmask representing memory and region properties (e.g., writable, unmodified image, DR heap).
- **frag_flags:** Flags specific to fragments in this region (e.g., selfmod sandboxed).
- **custom.frags:** Linked list head of `fragment_t` structures originating in this VM area.
- **custom.client:** Opaque client data used by the vmvector interface.

This structure is central to tracking executable areas and associating them with instrumented code fragments.

**Sources:** [core/vmareas.c:177-210](), [core/vmareas.h:56-114]()

---

### vm_area_vector_t

A `vm_area_vector_t` is a dynamic, sorted vector of `vm_area_t` entries, providing efficient lookups and management of VM areas. It supports synchronization and merging policies via callbacks.

```mermaid
classDiagram
    class vm_area_vector_t {
        +vm_area_t *buf
        +int size
        +int length
        +uint flags
        +read_write_lock_t lock
        +void (*free_payload_func)(void *)
        +void *(*split_payload_func)(void *)
        +bool (*should_merge_func)(bool, void *, void *)
        +void *(*merge_payload_func)(void *, void *)
    }
    
    vm_area_vector_t --> vm_area_t : array of
    vm_area_vector_t ..> read_write_lock_t : synchronization
    note for vm_area_vector_t "Sorted vector of non-overlapping vm_area_t regions\nSupports merging adjacent regions\nProtected by read-write lock if VECTOR_SHARED"
```

- **buf:** Pointer to array of `vm_area_t`.
- **size, length:** Capacity and current number of entries.
- **flags:** VECTOR_* flags control vector behavior (e.g., locking, merge policies).
- **lock:** Read-write lock for thread-shared vectors.
- **Callback functions:** Manage merging, splitting, and freeing of region payloads.

The vector invariants ensure no overlapping regions exist, providing a consistent and efficient data structure for managing virtual memory areas.

**Sources:** [core/vmareas.h:82-114](), [core/vmareas.c:237-256]()

---

### thread_data_t (Per-thread area tracking)

Each thread maintains private tracking state via `thread_data_t`, which includes a thread-private VM area vector and related caches for fast lookups.

```mermaid
classDiagram
    class thread_data_t {
        +vm_area_vector_t areas
        +vm_area_t *last_area
        +app_pc last_decode_area_page_pc
        +bool last_decode_area_valid
        +uint thrown_exceptions
    }
    
    class dcontext_t {
        +void *vm_areas_field
    }
    
    dcontext_t --> thread_data_t : points to via vm_areas_field
    thread_data_t --> vm_area_vector_t : contains
```

- **areas:** Thread-private vector of VM areas unique for that thread.
- **last_area:** Cache of last accessed VM area for fast repeated lookup.
- **last_decode_area_page_pc & valid flag:** Cache for last page decoded to optimize inline decode checks.
- **thrown_exceptions:** Count of exceptions thrown; used for diagnostics or policy.

This per-thread structure avoids locking and reduces contention when accessing thread-private executable regions.

**Sources:** [core/vmareas.c:215-232](), [core/vmareas.c:419-427]()

---

## Global VM Area Vectors and Purpose

DynamoRIO maintains multiple global VM area vectors, each serving different purposes for region tracking and policy enforcement.

```mermaid
graph TD
    exec["executable_areas"]
    dyn["dynamo_areas"]
    written["written_areas"]
    pretend["pretend_writable_areas"]
    futureexec["futureexec_areas"]
    patch["patch_proof_areas"]
    emulate["emulate_write_areas"]
    iat["IAT_areas"]
    thread_private["thread_data->areas (per-thread)"]

    exec -->|main executable regions| written
    exec --> pretend
    futureexec --> exec
    patch --> exec
    emulate --> exec
    iat --> exec

    style exec fill:#f9f,stroke:#333,stroke-width:1px
    style dyn fill:#bbf,stroke:#333,stroke-width:1px
```

| Vector Name             | Purpose                                                | Lock Type              |
|------------------------|-------------------------------------------------------|-----------------------|
| `executable_areas`      | Thread-shared vector of all executable virtual areas, stores coarse-grain state for cache management | Read-write lock (shared) |
| `dynamo_areas`          | Tracks DynamoRIO's own allocated memory regions like heap and stacks | Read-write lock (shared) |
| `written_areas`         | Tracks write counts and exec counts for switching from sandboxing to page-protection methods | Read-write lock (shared) |
| `pretend_writable_areas`| Areas that DynamoRIO marked read-only but that app might still write to | Read-write lock (shared) |
| `futureexec_areas`      | Areas marked executable upon future event (e.g., flush or alloc) | Read-write lock (shared) |
| `patch_proof_areas`     | Areas that are monitored for patch-proofing purposes | Read-write lock (shared) |
| `emulate_write_areas`   | Regions where writes are emulated, such as Import Address Tables | Read-write lock (shared) |
| `IAT_areas`             | Import Address Table and Global Offset Table areas | Read-write lock (shared) |
| `thread_data->areas`    | Per-thread private vector of executable areas | No locking (thread private) |

These vectors are critical to DynamoRIO's notion of executable memory layout and coherence.

**Sources:** [core/vmareas.c:263-314](), [core/vmareas.h:135-142]()

---

## VM Area Flags

The `vm_flags` and `frag_flags` indicate the properties and states of VM areas and fragments.

### VM Flags (vm_flags)

```mermaid
graph LR
 VM_WRITABLE["VM_WRITABLE<br/>0x0001: App memory writable"]
 VM_UNMOD_IMAGE["VM_UNMOD_IMAGE<br/>0x0002: Mapped image, unmodified"]
 VM_DELETE_ME["VM_DELETE_ME<br/>0x0004: Pending deletion (thread local only)"]
 VM_WAS_FUTURE["VM_WAS_FUTURE<br/>0x0008: Moved from future list"]
 VM_DR_HEAP["VM_DR_HEAP<br/>0x0010: DynamoRIO heap area"]
 VM_ONCE_ONLY["VM_ONCE_ONLY<br/>0x0020: Remove on first execution"]
 VM_MADE_READONLY["VM_MADE_READONLY<br/>0x0040*: Marked read-only by DR"]
 VM_DELAY_READONLY["VM_DELAY_READONLY<br/>0x0080: Not yet read-only but planned"]
 VM_PATTERN_REVERIFY["VM_PATTERN_REVERIFY<br/>0x0100: Re-verify code region on execution"]
 VM_DRIVER_ADDRESS["VM_DRIVER_ADDRESS<br/>0x0200: Driver hooker area"]
 VM_PERSISTED_CACHE["VM_PERSISTED_CACHE<br/>0x0400: Area has persisted cache"]
 VM_EXECUTED_FROM["VM_EXECUTED_FROM<br/>0x0800: Executed from"]
 VM_ADD_TO_SHARED_DATA["VM_ADD_TO_SHARED_DATA<br/>0x1000: Add to shared data delayed"]
 VM_JIT_MANAGED["VM_JIT_MANAGED<br/>0x2000: JIT managed code"]

 VM_WRITABLE --> VM_MADE_READONLY
```

> *Note: `VM_MADE_READONLY` is equal to `VM_WRITABLE` and is tested using the macro `DR_MADE_READONLY(flags)` because marking read-only is done by DynamoRIO for consistency in self-modifying code detection.*

These flags mark whether the area is writable, whether it comes from an unmodified image, if it is managed by DynamoRIO's heap, or if it has been modified such that page protections have been changed.

**Sources:** [core/vmareas.c:69-136]()

---

### Fragment Flags (frag_flags)

Fragment flags give finer control about fragment behaviors within a memory area.

Key flags include:

| Flag                            | Meaning                                      |
|---------------------------------|----------------------------------------------|
| `FRAG_SELFMOD_SANDBOXED` (0x008000) | Fragment originates from self-mod sandboxed area |
| `FRAG_DYNGEN` (0x100000)            | Dynamic generated code (non-image memory)     |
| `FRAG_COARSE_GRAIN` (0x10000000)    | Coarse-grain cache unit, no detailed fragments |
| `FRAG_HAS_TRANSLATION_INFO`          | Translation info available for fragment       |

These flags are applied on fragments that are linked back to their VM area to indicate usage and consistency.

**Sources:** [core/fragment.h:50-175]()

---

## Synchronization Model

VM area vectors employ a multi-tiered locking strategy to maintain concurrency safety without excessive contention.

```mermaid
graph TD
    L1["dynamo_vm_areas_lock (global top-level lock)"]
    L2["heap_unit_lock (heap unit management)"]
    L3["vm_area_vector->lock (RW lock for vector)"]

    L1 --> L2
    L2 --> L3

    subgraph "Read path"
        R_LOCK["Acquire read lock"]
        LOOKUP["Binary search in sorted vector"]
        R_UNLOCK["Release read lock"]
    end

    subgraph "Write path"
        W_LOCK["Acquire write lock"]
        MUTATE["Add/Remove/Merge VM areas"]
        UPDATE_SHARED["Update shared data if needed"]
        W_UNLOCK["Release write lock"]
    end

    R_LOCK --> LOOKUP --> R_UNLOCK
    W_LOCK --> MUTATE --> UPDATE_SHARED --> W_UNLOCK
```

- The highest priority lock is the global `dynamo_vm_areas_lock()`.
- Next priority is the `heap_unit_lock` to protect heap allocations tied with VM areas.
- Each `vm_area_vector_t` has its own read-write lock.
- Thread-private vectors do not require locking.
- Reads may proceed concurrently with other readers.
- Writes are done under exclusive locks, with invariants maintained during updates.

To avoid circular dependencies, heap updates and VM area updates may be delayed and batched.

**Sources:** [core/vmareas.c:237-256](), [core/vmareas.c:437-454](), [core/heap.c:309-326]()

---

## Key Operations and Data Flow

### Adding a VM Area

The addition of a new memory region to a VM vector is carefully handled to maintain the vector's sorted, non-overlapping, and optionally merged state.

```mermaid
sequenceDiagram
    participant Client as Client Code
    participant VMVector as vmvector_add()
    participant Vector as vm_area_vector_t
    participant Merge as Merge/Split Callbacks

    Client->>VMVector: vmvector_add(start, end, payload)
    VMVector->>Vector: acquire write lock
    VMVector->>Vector: binary search insertion point

    alt Overlap with existing region
        VMVector->>Merge: should_merge_func(adjacent, old_data, new_data)
        alt Merge allowed
            Merge->>Vector: merge regions, merge_payload_func()
        else
            Merge->>Vector: split region, add non-overlapping pieces
        end
    else No overlap
        VMVector->>Vector: check adjacent merge condition
        alt Merge allowed
            Merge->>Vector: merge adjacent regions
        else
            VMVector->>Vector: insert new area at proper position
        end
    end

    VMVector->>Vector: release write lock
    VMVector-->>Client: return
```

- Binary search efficiently locates insertion position.
- Overlapping regions cause evaluation of merging policy via callbacks.
- Adjacent regions may merge to reduce fragmentation.
- All mutation is under exclusive write lock for thread safety.

**Sources:** [core/vmareas.c:1133-1381]()

---

### Looking Up a VM Area by Address

Efficient lookups rely on caching and binary search:

```mermaid
graph TD
    Start["lookup_addr(vm_area_vector_t, addr)"]

    Start --> CacheCheck{"check last_area cache (thread-private)"}
    CacheCheck -->|hit| ReturnArea["return cached area"]
    CacheCheck -->|miss| AcquireLock["acquire vector lock (if shared)"]
    AcquireLock --> BinarySearch["binary search in sorted vector"]
    BinarySearch -->|found| CacheUpdate["update last_area cache\nreturn found area"]
    BinarySearch -->|not found| ReturnNULL["return NULL"]
    CacheUpdate --> ReleaseLock["release lock (if acquired)"]
    ReturnNULL --> ReleaseLock
```

- For thread-private vectors, a cached last accessed region (`last_area`) is checked first.
- Otherwise, a binary search on the sorted vector finds the matching region.
- Read locks allow concurrent lookups by multiple threads.
- The cache speeds up repeated lookups in the same or nearby regions.

**Sources:** [core/vmareas.c:1446-1542]()

---

### Fragment to VM Area Associations

Fragments are linked into VM areas for tracking and coherence management.

```mermaid
graph LR
    VM_AREA["vm_area_t"]
    FRAG_LIST["fragment_t linked list (custom.frags)"]
    FRAG1["fragment_t (F1)"]
    FRAG2["fragment_t (F2)"]
    FRAG3["fragment_t (F3)"]

    VM_AREA --> FRAG_LIST
    FRAG_LIST --> FRAG1
    FRAG1 --> FRAG2
    FRAG2 --> FRAG3

    FRAG1 -.-> VM_AREA : also_vmarea
    FRAG2 -.-> VM_AREA : also_vmarea
    FRAG3 -.-> VM_AREA : also_vmarea

    linkStyle 5,6,7 stroke-dasharray: 5 5
```

- The `vm_area_t.custom.frags` points to a linked list of fragments originating from this area.
- Fragments maintain `next_vmarea` and `prev_vmarea` pointers to chain in this list.
- Each fragment may refer back to multiple vm_areas via `also_vmarea`.
- When areas change (e.g., flushed), all linked fragments are invalidated or updated to keep consistency.

**Sources:** [core/vmareas.c:177-210](), [core/fragment.h:242-306]()

---

## Self-Modifying Code Detection and Handling

DynamoRIO employs a sophisticated mechanism to detect and respond to self-modifying code (SMC) by modeling and monitoring writes to executable regions.

### Written Areas Tracking

A separate vector `written_areas` tracks how often each executable area has been written:

| Field | Description |
|--------|-------------|
| `written_count` | Number of times the area has been written |
| `selfmod_execs` | Number of times execution was seen from this area |
| `ro2s_xfers` | Count of transitions from read-only to sandboxed mode (debug) |
| `s2ro_xfers` | Count of transitions from sandboxed to read-only mode (debug) |

Based on write frequency, DynamoRIO decides whether to:

- Use **sandboxing**, where writes to code are instrumented and tracked.
- Switch to **page protection**, marking pages as read-only and trapping updates via page faults.

This threshold is controlled by `-sandbox2ro_threshold` and related options.

**Sources:** [core/vmareas.c:147-166](), [core/optionsx.h:2426-2522]()

---

### Self-Modifying Code Handling Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant PF as PageFaultHandler
    participant VM as vm_area_vector_t
    participant Written as written_areas vector
    participant Cache as fcache & fragments

    App->>PF: Write to executable address
    PF->>VM: is_executable_area_writable(address)?
    VM->>VM: lookup_addr(executable_areas)
    
    alt Writable exec area found
        VM->>Written: increment written_count for area
        Written->>Written: compare with sandbox2ro_threshold
        
        alt written_count below threshold
            Written->>VM: mark fragments as FRAG_SELFMOD_SANDBOXED
            VM->>Cache: flush fragments from affected area
        else above threshold
            Written->>VM: mark area VM_MADE_READONLY
            VM->>OS: os_set_protection(read-only)
            VM->>Cache: flush fragments from area
        end
    else Not executable/or not writable
        PF->>App: normal fault handling
    end
```

- Writes to executable pages cause page faults or are instrumented.
- The write count is updated for the corresponding VM area.
- Depending on thresholds, DynamoRIO either instruments writes (sandboxing) or uses page protections to detect modifications.
- Flushing invalidates cached code fragments affected by changes to preserve correctness.

**Sources:** [core/vmareas.c:4049-4238]()

---

## Integration with Other Subsystems

### Interaction with Code Cache and Fragments

```mermaid
graph TB
    EXEC_AREAS["executable_areas (vm_area_vector_t)"]
    FRAGS["fragment_t linked list"]
    FCACHE["fcache_t (code cache units)"]
    FIFO["FIFO replacement (flush)"]

    EXEC_AREAS --> FRAGS: frags pointer
    FRAGS --> FCACHE: fragment code
    EXEC_AREAS --> FIFO: flush fragments in area
    FIFO --> FRAGS: removes fragment entries
```

- `executable_areas` provide source memory info for fragments.
- Fragments are linked from VM areas and contain executable code.
- When memory changes, `fragment_flush_region()` flushes all fragments in the affected VM area.
- Indicates coarse-grain cache management via `coarse_info_t` stored in `executable_areas`.

**Sources:** [core/vmareas.c:2456-2530](), [core/fragment.c:2892-3024]()

---

### Integration with Heap Management

```mermaid
graph LR
    VMM["vmm_heap_t (virtual memory manager)"]
    HEAP_UNIT["heap_unit_t (committed regions)"]
    DYNAMO_AREAS["dynamo_areas (vm_area_vector_t)"]
    UPDATE["update_dynamo_vm_areas() function"]
    PENDING_FLAG["dynamo_areas_pending_remove"]
    UPTODATE_FLAG["dynamo_areas_uptodate"]

    VMM --> HEAP_UNIT: allocates
    HEAP_UNIT -.- DYNAMO_AREAS: circular dependency (allocation)
    HEAP_UNIT --> PENDING_FLAG: set pending flag
    PENDING_FLAG --> UPDATE: delayed batch update triggers
    UPDATE --> DYNAMO_AREAS: update vector
    UPDATE --> UPTODATE_FLAG: clear flag
```

- The heap unit allocator and VM area tracking have circular dependencies.
- To avoid deadlocks, VM area updates are deferred and batched, controlled by pending and uptodate flags.
- Updates may be triggered when the heap is exhausted, explicitly via function call, or on reader access.

**Sources:** [core/vmareas.c:514-524](), [core/vmareas.c:3077-3183](), [core/heap.c:353-358]()

---

## Thread-private vs Shared VM Areas

DynamoRIO differentiates between thread-private and shared VM area vectors to optimize performance and reduce lock contention:

```mermaid
graph TB
    subgraph Thread-Shared Areas (GLOBAL_DCONTEXT)
        SHARED_DATA["shared_data (thread_data_t*)"]
        SHARED_VECTORS["shared_data->areas (VECTOR_SHARED)"]
        SHARED_BB["shared_bb (fragment_table_t)"]
        SHARED_TRACE["shared_trace (fragment_table_t)"]
    end
    
    subgraph Thread 1
        DC1["dcontext_t"]
        TDATA1["thread_data_t (dc->vm_areas_field)"]
        TAREAS1["TDATA1->areas (thread-private)"]
        TBB1["Private bb hashtable"]
    end
    
    subgraph Thread 2
        DC2["dcontext_t"]
        TDATA2["thread_data_t (dc->vm_areas_field)"]
        TAREAS2["TDATA2->areas (thread-private)"]
        TBB2["Private bb hashtable"]
    end
    
    SHARED_DATA --> SHARED_VECTORS
    SHARED_VECTORS --> SHARED_BB
    SHARED_VECTORS --> SHARED_TRACE
    
    DC1 --> TDATA1 --> TAREAS1 --> TBB1
    DC2 --> TDATA2 --> TAREAS2 --> TBB2
    
    TAREAS1 -.-> TAREAS2 : (no locking or sharing)
```

- **Shared areas** are stored in a global `shared_data` structure accessible to all threads with locking.
- **Thread-private areas** live in each thread's `thread_data_t` and require no locking.
- The `GET_DATA(dc, flags)` macro selects the appropriate vector depending on context and fragment sharing flag.
- This dual design reduces synchronization overhead on common lookups for private code.

**Sources:** [core/vmareas.c:331-438](), [core/vmareas.c:419-427]()

---

## Summary

The Virtual Memory Area tracking subsystem is a foundational part of DynamoRIO's runtime, enabling:

- Precise tracking of executable and writable memory regions.
- Efficient association of code cache fragments to their source memory regions.
- Self-modifying code detection through tracking and adaptive policies.
- Synchronization via per-vector locks and thread-private caches to optimize performance.
- Integration with heap allocation and code cache for consistent memory and code management.
- Support for security and instrumentation policies by tracking special regions like IATs and patch-proof areas.

### Important Implementation Files

| File               | Description                                           |
|--------------------|-------------------------------------------------------|
| `core/vmareas.c`   | Primary implementation covering all aspects of VM areas |
| `core/vmareas.h`   | Data structure and API declarations                      |
| `core/fragment.c`  | Fragment management and relation to VM areas            |
| `core/fragment.h`  | Fragment flags and structure                             |
| `core/heap.c`      | Heap allocator integration with VM area tracking        |
| `core/fcache.c`    | Code cache integration and cache flushing               |

---

End of section 2.6 - Virtual Memory Area Tracking.

---

**Sources:**  
- [core/vmareas.c:37-114, 177-232, 263-314, 4049-4238]()  
- [core/vmareas.h:37-114]()  
- [core/fragment.c:2892-3024]()  
- [core/fragment.h:50-175, 242-306]()  
- [core/heap.c:309-326, 353-358]()

---

# Page: Instrumentation Framework

# Instrumentation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/arch/aarch64/emit_utils.c](core/arch/aarch64/emit_utils.c)
- [core/arch/aarchxx/mangle.c](core/arch/aarchxx/mangle.c)
- [core/arch/arch.c](core/arch/arch.c)
- [core/arch/arch.h](core/arch/arch.h)
- [core/arch/arch_exports.h](core/arch/arch_exports.h)
- [core/arch/arm/emit_utils.c](core/arch/arm/emit_utils.c)
- [core/arch/emit_utils_shared.c](core/arch/emit_utils_shared.c)
- [core/arch/interp.c](core/arch/interp.c)
- [core/arch/mangle_shared.c](core/arch/mangle_shared.c)
- [core/arch/x86/emit_utils.c](core/arch/x86/emit_utils.c)
- [core/arch/x86/mangle.c](core/arch/x86/mangle.c)
- [core/lib/instrument.c](core/lib/instrument.c)
- [core/lib/instrument.h](core/lib/instrument.h)
- [core/translate.c](core/translate.c)
- [ext/drmgr/drmgr.c](ext/drmgr/drmgr.c)
- [ext/drmgr/drmgr.dox](ext/drmgr/drmgr.dox)
- [ext/drmgr/drmgr.h](ext/drmgr/drmgr.h)
- [ext/drutil/drutil.c](ext/drutil/drutil.c)
- [ext/drutil/drutil.h](ext/drutil/drutil.h)
- [suite/tests/client-interface/drmgr-test.c](suite/tests/client-interface/drmgr-test.c)
- [suite/tests/client-interface/drmgr-test.dll.c](suite/tests/client-interface/drmgr-test.dll.c)
- [suite/tests/client-interface/drmgr-test.templatex](suite/tests/client-interface/drmgr-test.templatex)
- [suite/tests/client-interface/drutil-test.dll.c](suite/tests/client-interface/drutil-test.dll.c)

</details>



The DynamoRIO Instrumentation Framework provides the core infrastructure that enables dynamic binary instrumentation (DBI). It serves as the intermediary layer connecting DynamoRIO's core runtime with client tools (clients). The framework offers a rich, event-driven API allowing clients to observe, analyze, and transform application code as it executes. Additionally, it encapsulates architecture-specific components that abstract instruction representation, decoding, encoding, and code mangling for different ISAs.

---

## Framework Architecture Overview

The instrumentation framework is structured into two main parts:

- **Client API and Event Management**: This side handles client registration for events, manages invocation of callbacks, and supports instrumentation insertion.
- **Architecture-Specific Components**: This part deals with ISA-specific instruction abstractions, decoding, encoding, and code mangling needed for transparent binary instrumentation.

```mermaid
graph TB
    subgraph "Client Tools"
        DRCACHESIM["drcachesim<br/>(Memory Trace Simulator)"]
        DRCOV["drcov<br/>(Code Coverage)"]
        CUSTOM["Custom Client Tools"]
    end
    
    subgraph "Instrumentation Framework"
        CLIENT_API["Client API<br/>dr_register_*_event()<br/>dr_insert_*()"]
        EVENT_MGR["Event Management<br/>callback_list_t<br/>call_all()"]
        CLEAN_CALL["Clean Call Mechanism<br/>prepare_for_clean_call()<br/>cleanup_after_clean_call()"]
        
        CLIENT_API --> EVENT_MGR
        CLIENT_API --> CLEAN_CALL
    end
    
    subgraph "Architecture Abstraction"
        IR["IR Layer<br/>instr_t<br/>opnd_t"]
        DECODE["Decode/Encode<br/>per-ISA"]
        MANGLE["Code Mangling<br/>mangle.c"]
        
        IR --> DECODE
        IR --> MANGLE
    end
    
    subgraph "DynamoRIO Core Runtime"
        DISPATCH["Execution Dispatch<br/>d_r_dispatch"]
        CODECACHE["Code Cache<br/>Fragment Management"]
    end
    
    DRCACHESIM --> CLIENT_API
    DRCOV --> CLIENT_API
    CUSTOM --> CLIENT_API
    
    EVENT_MGR --> DISPATCH
    CLEAN_CALL --> MANGLE
    MANGLE --> CODECACHE
    DECODE --> CODECACHE
    DISPATCH --> CODECACHE
```

*Diagram: Instrumentation Framework Architecture*

This layered architecture abstracts the complexity of runtime code transformation, providing a uniform interface for clients while supporting multiple architectures efficiently.

Sources:  
- [core/lib/instrument.c:125-191]()  
- [core/arch/arch_exports.h:45-80]()  

---

## Client API and Event Model (see page 3.1)

The Client API implements an event-driven model, where clients register to be notified of specific runtime events, such as basic block (BB) creation, trace formation, thread lifecycle changes, and system calls.

Clients implement a `dr_client_main()` entrypoint which DynamoRIO calls upon client library load. During this initialization, clients register event callbacks using functions like `dr_register_bb_event()`, `dr_register_trace_event()`, and many others.

Clients receive callback events with detailed application state captured in data structures such as `instrlist_t` (instruction lists) and are given opportunities to insert or modify instrumentation code.

### Event Registration

```mermaid
flowchart TD
    subgraph "Client Initialization"
        Start["DynamoRIO Starts"] --> LoadClient["Load Client Library"]
        LoadClient --> |"Call dr_client_main"| ClientInit["Client Initialization"]
        ClientInit --> RegisterBB["dr_register_bb_event()"]
        ClientInit --> RegisterTrace["dr_register_trace_event()"]
        ClientInit --> RegisterThread["dr_register_thread_init_event()"]
        ClientInit --> RegisterModule["dr_register_module_load_event()"]
        ClientInit --> RegisterSyscall["dr_register_pre_syscall_event()"]
    end
```

*Diagram: Client Event Registration Process*

Callbacks are stored internally in lists and invoked in reverse order of registration, so callbacks registered first have higher priority.

### Callback Execution Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant DR as "DynamoRIO Core"
    participant EventMgr as "Event Manager<br/>instrument.c"
    participant Client as "Client Callback"
    
    App->>DR: Execute application code
    DR->>DR: Translate code to basic block
    DR->>EventMgr: Trigger basic block event
    EventMgr->>Client: invoke all bb_event callbacks (call_all)
    Client->>Client: Analyze/transform instrlist_t
    Client-->>EventMgr: Return DR_EMIT_DEFAULT or DR_EMIT_STORE_TRANSLATIONS
    EventMgr-->>DR: Provide modified instrlist_t
    DR->>DR: Encode modified code into code cache
    DR->>App: Execute instrumented code
```

*Diagram: Client Event Callback Flow*

### Key Event Types

| Event Category | Major Events | Description |
|----------------|--------------|-------------|
| Code Transformation | `dr_register_bb_event()`, `dr_register_trace_event()`, `dr_register_delete_event()` | Transform code on translation |
| Process Lifecycle | `dr_client_main()`, `dr_register_exit_event()`, `dr_register_post_attach_event()` | Manage process init/exit and attach/detach |
| Thread Lifecycle | `dr_register_thread_init_event()`, `dr_register_thread_exit_event()` | Notify of thread creation/termination |
| Module Events | `dr_register_module_load_event()`, `dr_register_module_unload_event()` | Track dynamic library loads/unloads |
| System Call Events | `dr_register_pre_syscall_event()`, `dr_register_post_syscall_event()`, `dr_register_filter_syscall_event()` | Intercept system calls |
| Exception Handling | `dr_register_exception_event()`, `dr_register_signal_event()` | Handle signals and exceptions |

For detailed API and callback semantics see child page **3.1 Client API and Event Model**.

Sources:  
- [core/lib/instrument.c:199-304]()  
- [core/lib/instrument.c:440-533]()  

---

## Architecture-Specific Components (see page 3.2)

DynamoRIO supports multiple ISAs through architecture-specific components providing instruction abstraction, decoding, encoding, and code mangling. These components ensure transparent runtime translation and instrumentation regardless of the hardware.

### Instruction Representation (IR)

At the core of the abstraction lies the architecture-independent IR, consisting primarily of:

- `instr_t`: Represents a single instruction, including opcode, operands, and ancillary data.
- `opnd_t`: Encapsulates instruction operands (registers, immediates, memory references).
- `INSTR_CREATE_*` macros: High-level macros simplify the creation of new instructions.

This IR layer is the foundation upon which all architecture-specific decode and encode operations are built.

```mermaid
graph LR
    subgraph "IR Layer"
        INSTR["instr_t<br/>(Instruction)"]
        OPND["opnd_t<br/>(Operands)"]
        INSTR_CREATE["INSTR_CREATE_* Macros"]
        
        INSTR_CREATE --> INSTR
        INSTR --> OPND
    end
    
    subgraph "ISA-Specific Components"
        X86_DEC["x86/decode.c"]
        ARM_DEC["arm/decode.c"]
        A64_CODEC["aarch64/codec.c"]
        
        X86_DEC --> INSTR
        ARM_DEC --> INSTR
        A64_CODEC --> INSTR
    end
    
    subgraph "Client Usage"
        CLIENT["Client Code"] --> INSTR_CREATE
        CLIENT --> INSTR
    end
```

*Diagram: Instruction Representation Architecture*

See child page **3.2.1 Instruction Representation (IR)** for details on `instr_t`, `opnd_t`, and the common IR interface.

Sources:  
- [core/arch/arch_exports.h:45-51]()  
- [core/arch/instr.h]() (not fully listed here)  

### Per-Architecture Support

DynamoRIO currently supports the following architectures with associated components:

| Architecture | Decoding | Mangling | Key Files |
|--------------|----------|----------|-----------|
| **x86/x64** | Table-driven decoder ([core/arch/x86/decode.c]()) | Instruction rewriting; indirect branch mangling ([core/arch/x86/mangle.c]()) | [core/arch/x86/decode.c](), [core/arch/x86/mangle.c]() |
| **ARM (A32/T32)** | Generated tables via Perl scripts ([core/arch/arm/decode.c]()) | IT block handling, exclusive load/store mangling ([core/arch/arm/mangle.c]()) | [core/arch/arm/decode.c](), [core/arch/arm/mangle.c]() |
| **AArch64 (A64)** | Codec generated from Python scripts ([core/arch/aarch64/codec.c]()) | SVE support, exclusive instructions ([core/arch/aarch64/mangle.c]()) | [core/arch/aarch64/codec.c](), [core/arch/aarch64/mangle.c]() |
| **RISC-V** | Generated decoder | LR/SC handling | [core/arch/riscv64/]() |

See child pages **3.2.2 ARM and Thumb Instruction Handling** and **3.2.3 AArch64 Instruction Handling** for in-depth discussion.

Sources:  
- [core/arch/x86/mangle.c:1-50]()  
- [core/arch/aarchxx/mangle.c:1-65]()  
- [core/arch/arch_exports.h:150-258]()  

### Code Mangling and Clean Calls

To maintain correct application semantics during instrumentation, DynamoRIO applies code mangling — transformations to original code such as fixing PC-relative addresses, handling indirect branches, and managing stack state.

The clean call mechanism allows clients to safely call C functions from instrumented code, preserving application state.

```mermaid
graph TD
    subgraph "Code Mangling Pipeline"
        DECODE["Decode<br/>Application Instructions"]
        MANGLE["Code Mangling<br/>(mangle.c)"]
        INSERT["Client Instrumentation"]
        ENCODE["Encode to Code Cache"]
        
        DECODE --> MANGLE
        MANGLE --> INSERT
        INSERT --> ENCODE
    end
    
    subgraph "Mangling Operations"
        PC_REL["PC-relative Fixup"]
        INDIRECT["Indirect Branch Instrumentation"]
        STACK["Stack and Register Adjustments"]
        ISA_SPEC["ISA-specific Transforms"]
        
        MANGLE --> PC_REL
        MANGLE --> INDIRECT
        MANGLE --> STACK
        MANGLE --> ISA_SPEC
    end
    
    subgraph "Clean Calls"
        PREP["prepare_for_clean_call()"]
        CLIENT_CALL["Client Function"]
        CLEANUP["cleanup_after_clean_call()"]
        
        INSERT --> PREP
        PREP --> CLIENT_CALL
        CLIENT_CALL --> CLEANUP
    end
```

*Diagram: Code Mangling and Clean Call Pipeline*

**Clean Call State Preservation** is carefully implemented to save and restore registers, flags, and stack pointers in architecture-appropriate order, for example in `prepare_for_clean_call()` and `cleanup_after_clean_call()` found in [core/arch/mangle_shared.c](), which also handles SIMD register preservation and alignment concerns.

See child page **3.2.4 Code Mangling and Clean Calls** for details.

Sources:  
- [core/arch/mangle_shared.c:59-130]()  
- [core/arch/mangle_shared.c:191-386]()  
- [core/arch/emit_utils_shared.c:50-170]()  

---

## Summary for Clients and Developers

- Clients implement `dr_client_main()` as their entrypoint.
- At initialization, clients register event callbacks using `dr_register_*_event()` APIs.
- Instrumentation is inserted during callbacks on basic blocks, traces, system calls, etc.
- The IR layer (`instr_t`, `opnd_t`) is used for instruction manipulation.
- Architecture-specific components automatically handle decoding, encoding, and mangling complexities.
- The clean call mechanism enables safe calls to client code via preserved application state.
- Thread safety and synchronization are maintained internally by the framework when registering and calling callbacks.

This page serves as a top-level overview of the Instrumentation Framework. For details on the client API and event model, refer to page 3.1. For architecture-specific instruction and mangling details, see page 3.2 and its child pages.

---

## Key Implementation Files

| Component | Filename | Description |
|-----------|----------|-------------|
| Client API and Event Model | core/lib/instrument.c | Event registration, callback management, clean call APIs |
| Instruction Abstractions | core/arch/instr.h, core/arch/opnd.h | IR layer: `instr_t`, `opnd_t` |
| x86/x64 Architecture | core/arch/x86/decode.c, mangle.c | Instruction decoding and mangling |
| ARM Architecture | core/arch/arm/decode.c, mangle.c | ARM-specific decoding and instrumentation |
| AArch64 Architecture | core/arch/aarch64/codec.c, mangle.c | AArch64 decoding and mangling |
| Clean Call Implementation | core/arch/mangle_shared.c | Common clean call stack and register save/restore |
| Instruction Emit Utilities | core/arch/emit_utils_shared.c, core/arch/*/emit_utils.c | Exit stubs, linking, and instrumentation utilities |

Sources:  
- [core/lib/instrument.c:1-100]()  
- [core/arch/arch_exports.h:1-80]()  
- [core/arch/arch.c:1-150]()  
- [core/arch/mangle_shared.c:1-130]()  
- [core/arch/emit_utils_shared.c:30-190]()  

---

# References to Child Pages

- **3.1 Client API and Event Model** — Complete documentation of client initialization, event registration APIs, basic block and trace events, callback ordering, and client_main semantics.

- **3.2 Architecture-Specific Components** — Detailed overview of architecture abstraction layers, instruction representation, per-ISA decode/mangle/emit handling, and clean call mechanisms.  
  - 3.2.1 Instruction Representation (instr_t, opnd_t and macros)  
  - 3.2.2 ARM and Thumb Instruction Handling  
  - 3.2.3 AArch64 Instruction Handling  
  - 3.2.4 Code Mangling and Clean Calls  

For full technical details on client usage and architecture internals, refer to these pages.

---

This high-level description bridges the "Natural Language Space" of concepts like "Instrumentation Events" and "Architecture Abstraction" to the "Code Entity Space" of functions, files, and data structures, preparing developers for in-depth exploration and client development.

Sources:  
- [core/lib/instrument.c]()  
- [core/arch/arch_exports.h]()  
- [core/arch/mangle_shared.c]()  
- [core/arch/emit_utils_shared.c]()  
- [core/arch/x86/mangle.c]()  
- [core/arch/aarchxx/mangle.c]()

---

# Page: Client API and Event Model

# Client API and Event Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/samples/bbcount.c](api/samples/bbcount.c)
- [api/samples/bbsize.c](api/samples/bbsize.c)
- [api/samples/countcalls.c](api/samples/countcalls.c)
- [api/samples/div.c](api/samples/div.c)
- [api/samples/inc2add.c](api/samples/inc2add.c)
- [api/samples/inline.c](api/samples/inline.c)
- [api/samples/inscount.cpp](api/samples/inscount.cpp)
- [api/samples/instrcalls.c](api/samples/instrcalls.c)
- [api/samples/opcodes.c](api/samples/opcodes.c)
- [api/samples/prefetch.c](api/samples/prefetch.c)
- [api/samples/stats.c](api/samples/stats.c)
- [core/arch/aarch64/emit_utils.c](core/arch/aarch64/emit_utils.c)
- [core/arch/aarchxx/mangle.c](core/arch/aarchxx/mangle.c)
- [core/arch/arch.c](core/arch/arch.c)
- [core/arch/arch.h](core/arch/arch.h)
- [core/arch/arch_exports.h](core/arch/arch_exports.h)
- [core/arch/arm/emit_utils.c](core/arch/arm/emit_utils.c)
- [core/arch/emit_utils_shared.c](core/arch/emit_utils_shared.c)
- [core/arch/interp.c](core/arch/interp.c)
- [core/arch/mangle_shared.c](core/arch/mangle_shared.c)
- [core/arch/x86/emit_utils.c](core/arch/x86/emit_utils.c)
- [core/arch/x86/mangle.c](core/arch/x86/mangle.c)
- [core/lib/dr_events.h](core/lib/dr_events.h)
- [core/lib/instrument.c](core/lib/instrument.c)
- [core/lib/instrument.h](core/lib/instrument.h)
- [core/translate.c](core/translate.c)
- [suite/tests/api/detach.c](suite/tests/api/detach.c)
- [suite/tests/api/startstop.c](suite/tests/api/startstop.c)
- [suite/tests/api/startstop.expect](suite/tests/api/startstop.expect)
- [suite/tests/client-interface/events.c](suite/tests/client-interface/events.c)
- [suite/tests/client-interface/events.dll.c](suite/tests/client-interface/events.dll.c)
- [suite/tests/client-interface/events_cpp.cpp](suite/tests/client-interface/events_cpp.cpp)
- [suite/tests/client-interface/events_cpp.dll.cpp](suite/tests/client-interface/events_cpp.dll.cpp)
- [suite/tests/client-interface/pcache.dll.c](suite/tests/client-interface/pcache.dll.c)
- [suite/tests/condvar.h](suite/tests/condvar.h)
- [suite/tests/thread_clone.h](suite/tests/thread_clone.h)
- [suite/tests/win32/nativeterminate.c](suite/tests/win32/nativeterminate.c)
- [suite/tests/win32/threadchurn.c](suite/tests/win32/threadchurn.c)
- [suite/tests/win32/threadexit.c](suite/tests/win32/threadexit.c)

</details>



## Purpose and Scope

This page documents DynamoRIO's client API and its event-driven architecture. A client is a dynamically loaded library that registers callbacks to observe and modify the application execution at runtime. This model exposes instrumentation points, allowing tools to insert analysis and transformation routines on the application's code dynamically.

We cover here:

- The client entry endpoint: `dr_client_main`
- The set of `dr_register_*_event` functions for event registration
- Events related to basic blocks and traces, including how instrumentation callbacks are ordered and invoked.

This page focuses purely on event registration, callbacks, and their sequencing. For detailed instruction-level APIs, see the architecture-specific pages [3.2]. For client tool building, see the client API and build guide.

---

## Client Initialization and Registration Framework

### Client Entrypoint: `dr_client_main`

Clients implement the function:

```c
DR_EXPORT void dr_client_main(client_id_t id, int argc, const char *argv[]);
```

This entrypoint is called once during DynamoRIO's startup or when a client is attached to a running process. Clients register their event callbacks during this call by invoking `dr_register_*_event()` functions for all interested runtime events.

Clients cannot register events after this initialization phase for most event types. This design ensures the runtime can efficiently organize event dispatch.

### Version Check and Init Names

DynamoRIO looks for either `dr_client_main` (preferred) or the legacy `dr_init` function in the client library. It performs a version compatibility check via a special exported symbol `USES_DR_VERSION` (string). This prevents loading incompatible clients.

```c
#define INSTRUMENT_INIT_NAME_LEGACY "dr_init"
#define INSTRUMENT_INIT_NAME "dr_client_main"
#define USES_DR_VERSION_NAME "_USES_DR_VERSION_"
```

(Implementation in `core/lib/instrument.c` lines 83-112) [core/lib/instrument.c:83-112]()

---

## Event Types and Registration Functions

DynamoRIO defines multiple event types reflecting various stages and facets of program execution. Clients register callbacks for these through a family of APIs:

| API Function                         | Event Type                | Description                                                         |
|------------------------------------|---------------------------|---------------------------------------------------------------------|
| `dr_register_exit_event()`          | Process Exit              | Called when the process is terminating                              |
| `dr_register_thread_init_event()`   | Thread Init               | On thread creation                                                  |
| `dr_register_thread_exit_event()`   | Thread Exit               | On thread termination                                              |
| `dr_register_fork_init_event()`     | Fork Init (Unix)          | In child process after `fork()`                                     |
| `dr_register_post_attach_event()`   | Post-Attach Event         | After attaching to running process                                 |
| `dr_register_bb_event()`             | Basic Block Event         | Instrumentation at basic block granularity                         |
| `dr_register_trace_event()`          | Trace Event               | Instrumentation at trace (hot path) granularity                    |
| `dr_register_delete_event()`         | Fragment Delete Event     | Notification on code cache eviction                                |
| `dr_register_module_load_event()`    | Module Load               | When a module/library loads                                        |
| `dr_register_module_unload_event()`  | Module Unload             | When a module/library unloads                                      |
| `dr_register_exception_event()`      | Exception Event           | OS exceptions (Windows/Linux)                                      |
| `dr_register_signal_event()`         | Signal Event (Linux only) | Unix signals                                                       |
| `dr_register_pre_syscall_event()`    | Pre-Syscall Event         | Before system call execution                                       |
| `dr_register_post_syscall_event()`   | Post-Syscall Event        | After system call execution                                        |
| `dr_register_filter_syscall_event()` | Filter Syscall            | To select which syscalls to monitor                               |
| `dr_register_kernel_xfer_event()`    | Kernel Transfer Event     | Kernel-level context transfers (APCs, signals)                    |
| `dr_register_nudge_event()`          | Nudge Event               | For external notifications to a client                            |

These functions return `void` and take a function pointer to the client callback with a prototype specific to each event. There exist corresponding `dr_unregister_*_event()` to deregister callbacks.

---

## Basic Block and Trace Event Callbacks

### Basic Block Event (`dr_register_bb_event`)

This is the most common instrumentation event, triggered when DynamoRIO creates a new basic block fragment. Client callbacks receive:

```c
dr_emit_flags_t bb_event_callback(void *drcontext, void *tag, instrlist_t *bb,
                                  bool for_trace, bool translating);
```

- `drcontext`: Client-private thread context
- `tag`: Starting application address of the basic block
- `bb`: Instruction list representing the basic block (list of `instr_t` elements)
- `for_trace`: True if the block is part of a trace (hot path)
- `translating`: True if doing fault translation (e.g. for exceptions)

Clients can inspect and modify the basic block `instrlist_t` to insert or remove instructions, perform analyses, or transparently instrument application code.

The callback returns `dr_emit_flags_t` flags controlling the emission such as storing translations or preserving behavior.

### Trace Event (`dr_register_trace_event`)

Called when DynamoRIO creates a trace. Traces are sequences of basic blocks linked along hot execution paths for efficient instrumentation.

The trace event callback prototype is:

```c
dr_emit_flags_t trace_event_callback(void *drcontext, void *tag, instrlist_t *trace, bool translating);
```

`trace` is an instruction list representing the concatenated trace.

### Fragment Delete Event (`dr_register_delete_event`)

Clients can register to be notified when a fragment (basic block or trace) is removed from the cache, allowing them to clean up any client-side metadata or state related to that fragment.

---

## Event Callback Ordering

DynamoRIO supports multiple callbacks registered for the same event. The order of invocation is crucial:

- Callbacks are called in **reverse order of registration**, i.e., the most recently registered callback runs first.
- The callback registered first is called last, giving it an opportunity to override changes by later-registered callbacks.
- This rule applies both within a single client and across multiple loaded clients.

This ordering prevents priority inversion where a client could elevate its callback by re-registering at runtime.

```mermaid
graph TB
    Event["Event Occurs (e.g., Basic Block Creation)"]
    
    Event --> CB_New["Callback (last registered)"]
    CB_New --> CB_Mid["Callback (middle)"]
    CB_Mid --> CB_Old["Callback (first registered)"]
    CB_Old --> Continue["Continue Execution"]
```

---

## Event Invocation Flow: Basic Blocks

Basic block callbacks are invoked during fragment building. The simplified flow is:

```mermaid
graph TB
    Dispatch["d_r_dispatch() - Main Dispatch Loop"]
    Lookup["fragment_lookup_fine_and_coarse() - Cache Lookup"]
    NotFound["BB Not Found?"]
    Lock["Acquire SHARED_BB_LOCK"]
    Build["build_basic_block_fragment()"]
    Decode["Decode instructions"]
    CreateIL["Create instrlist_t"]
    ClientCBs["Invoke BB Event Callbacks (reverse order)"]
    Mangle["Mangle (insert control flow, ...
    Encode["Encode basic block to cache"]
    Unlock["Release SHARED_BB_LOCK"]
    EnterCache["Enter Cache to execute"]
    Execute["Execute instrumented code"]
    ExitStub["Exit stub returns to d_r_dispatch()"]

    Dispatch --> Lookup
    Lookup -->|Found| EnterCache
    Lookup -->|Not Found| NotFound
    NotFound --> Lock
    Lock --> Lookup
    Lookup -->|Still Not Found| Build
    Build --> Decode
    Decode --> CreateIL
    CreateIL --> ClientCBs
    ClientCBs --> Mangle
    Mangle --> Encode
    Encode --> Unlock
    Unlock --> EnterCache
    EnterCache --> Execute
    Execute -->|Exit stub| Dispatch
```

### Important Functions

| Function                         | Location                  | Role                            |
|---------------------------------|---------------------------|--------------------------------|
| `d_r_dispatch()`                 | [core/dispatch.c:132-373]() | Main dispatch loop             |
| `fragment_lookup_fine_and_coarse()` | [core/dispatch.c:178]()     | Lookup fragment in code cache  |
| `build_basic_block_fragment()`  | [core/dispatch.c:211]()       | Build new basic block fragment |
| `instrument_basic_block()`       | [core/lib/instrument.c:103-173]() | Call BB callbacks and mangle |

When a basic block is built and the client BB events are invoked in reverse registration order, each callback receives the `instrlist_t` representing the block. They may modify it and the final form is encoded into the cache.

---

## System Call Event Model (Overview)

DynamoRIO intercepts system calls to enable client monitoring before and after kernel entry:

```mermaid
sequenceDiagram
    participant App as Application
    participant Cache as Code Cache
    participant DR as DynamoRIO Core
    participant Filter as Filter Callbacks
    participant Pre as Pre-Syscall Callbacks
    participant Kernel as OS Kernel
    participant Post as Post-Syscall Callbacks
    
    App->>Cache: System call instruction
    Cache->>DR: Control transfer for syscall interception
    
    DR->>Filter: filter_syscall_event(sysnum)
    Filter-->>DR: true/false (monitor or skip)
    
    alt Monitor
        DR->>Pre: pre_syscall_event(sysnum, params)
        Pre->>Pre: Examine/modify syscall arguments
        Pre-->>DR: true/false (execute or skip syscall)
        
        alt Execute syscall
            DR->>Kernel: Perform syscall
            Kernel-->>DR: Return value
        else Skip syscall
            DR->>DR: Use specified return value
        end
        
        DR->>Post: post_syscall_event(sysnum, result)
        Post->>Post: Examine/modify syscall results
        Post-->>DR: Modified result
    end
    
    DR->>Cache: Return to cache execution
```

---

## Thread Context and Safety Considerations

- Event callbacks receive a `void *drcontext` which is a thread-private context pointer.
- This context is valid only during the callback invocation.
- Clients should NOT cache or save this pointer. Use DynamoRIO TLS APIs to store per-thread data.
- For complex instrumentation requiring execution of arbitrary client code from inside instrumented code, clients use **clean calls**, which save/restore registers and handle DR internals.

---

## Summary Table: Main Registration APIs and Event Categories

| Event Category              | Registration Function              | Notes                              |
|----------------------------|----------------------------------|----------------------------------|
| Initialization / Exit      | dr_register_exit_event             | Process exit                     |
|                            | dr_register_thread_init_event      | New thread                      |
|                            | dr_register_thread_exit_event      | Thread exit                    |
|                            | dr_register_fork_init_event        | After fork in child (Unix)      |
|                            | dr_register_post_attach_event      | After attaching to a process    |
| Code Cache Instrumentation | dr_register_bb_event               | Per-basic-block instrumentation |
|                            | dr_register_trace_event            | Per-trace instrumentation       |
|                            | dr_register_delete_event           | Fragment deletion                |
| Modules                   | dr_register_module_load_event       | Library load                   |
|                            | dr_register_module_unload_event     | Library unload                 |
| Exception/Signals          | dr_register_exception_event          | Windows/Linux                 |
|                            | dr_register_signal_event             | Linux only                    |
| System Calls              | dr_register_filter_syscall_event     | Filter which syscalls              |
|                            | dr_register_pre_syscall_event        | Before syscall                   |
|                            | dr_register_post_syscall_event       | After syscall                    |
| Kernel Transfers          | dr_register_kernel_xfer_event          | Kernel-mediated transfers (APC, signals, etc.) |
| Nudges                   | dr_register_nudge_event               | External notifications           |

---

## Mermaid Diagram: Client API Event Model Overview (Mapping Natural Language to Code Entities)

```mermaid
graph TB
    subgraph ClientInitialization
        CM[dr_client_main]
        Reg1[dr_register_bb_event()]
        Reg2[dr_register_thread_init_event()]
        Reg3[dr_register_exit_event()]
        CM --> Reg1
        CM --> Reg2
        CM --> Reg3
    end

    subgraph RuntimeEvents
        BB[Basic Block Event]
        Trace[Trace Event]
        ExitProc[Process Exit Event]
        ThreadInit[Thread Init Event]
        ThreadExit[Thread Exit Event]
        SyscallPre[Pre-Syscall Event]
        SyscallPost[Post-Syscall Event]
        ModuleLoad[Module Load Event]
        Signal[Signal/Exception Event]
    end

    subgraph CoreRuntime
        Dispatch[d_r_dispatch()]
        BuildBB[build_basic_block_fragment()]
        InvokeBB[instrument_basic_block()]
        EncodeCache[encode to code cache]
        ExecuteCode[Execute instrumented code]
    end

    ClientInitialization --> RuntimeEvents
    RuntimeEvents --> InvokeBB
    Dispatch --> BuildBB
    BuildBB --> InvokeBB
    InvokeBB --> EncodeCache
    EncodeCache --> ExecuteCode
    ExecuteCode --> Dispatch
```

---

## References and Sources

- Client registration and event callback list management: [core/lib/instrument.c:45-163]()
- Client main entrypoint and version check: [core/lib/instrument.c:83-134]()
- Event callback ordering discussion and macros: [core/lib/instrument.c:120-160]()
- Dispatch loop and basic block building with callbacks: [core/dispatch.c:132-217]() (not shown here but linked in description)
- Basic block event signature and callback flags: [core/lib/instrument.h:102-120]()
- System call filtering and pre/post syscall events: [api/docs/intro.dox sections mentioned], also partially in core/syscall related files (not shown)
- High-level client event invocation model: [api/docs/intro.dox:186-270]()

---

This documentation is essential for clients wishing to build runtime analysis and instrumentation tools with DynamoRIO, providing clear insight into the client API's event registration, callback invocation order, and the integration of instrumentation within the DynamoRIO core runtime.

---

# Page: Architecture-Specific Components

# Architecture-Specific Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/docs/transp.dox](api/docs/transp.dox)
- [core/arch/aarch64/aarch64.asm](core/arch/aarch64/aarch64.asm)
- [core/arch/aarch64/asm_offsetsx.h](core/arch/aarch64/asm_offsetsx.h)
- [core/arch/aarch64/mangle_aarch64.h](core/arch/aarch64/mangle_aarch64.h)
- [core/arch/aarch64/proc.c](core/arch/aarch64/proc.c)
- [core/arch/arm/arm.asm](core/arch/arm/arm.asm)
- [core/arch/arm/asm_offsetsx.h](core/arch/arm/asm_offsetsx.h)
- [core/arch/arm/proc.c](core/arch/arm/proc.c)
- [core/arch/asm_defines.asm](core/arch/asm_defines.asm)
- [core/arch/asm_offsets.c](core/arch/asm_offsets.c)
- [core/arch/asm_offsets.h](core/arch/asm_offsets.h)
- [core/arch/proc.h](core/arch/proc.h)
- [core/arch/proc_api.h](core/arch/proc_api.h)
- [core/arch/proc_shared.c](core/arch/proc_shared.c)
- [core/arch/riscv64/emit_utils.c](core/arch/riscv64/emit_utils.c)
- [core/arch/riscv64/mangle.c](core/arch/riscv64/mangle.c)
- [core/arch/riscv64/proc.c](core/arch/riscv64/proc.c)
- [core/arch/riscv64/riscv64.asm](core/arch/riscv64/riscv64.asm)
- [core/arch/x86/proc.c](core/arch/x86/proc.c)
- [core/arch/x86/x86.asm](core/arch/x86/x86.asm)
- [core/drlibc/drlibc_notdr_saferead.c](core/drlibc/drlibc_notdr_saferead.c)
- [core/drlibc/drlibc_xarch.asm](core/drlibc/drlibc_xarch.asm)
- [core/ir/riscv64/codec.c](core/ir/riscv64/codec.c)
- [core/ir/riscv64/codec.h](core/ir/riscv64/codec.h)
- [core/ir/riscv64/codec.py](core/ir/riscv64/codec.py)
- [core/ir/riscv64/isl/README.md](core/ir/riscv64/isl/README.md)
- [core/ir/riscv64/isl/rv32c.txt](core/ir/riscv64/isl/rv32c.txt)
- [core/ir/riscv64/isl/rv64c.txt](core/ir/riscv64/isl/rv64c.txt)
- [core/ir/riscv64/isl/rvc.txt](core/ir/riscv64/isl/rvc.txt)
- [core/ir/riscv64/isl/v.txt](core/ir/riscv64/isl/v.txt)
- [core/ir/riscv64/isl/xtheadcmo.txt](core/ir/riscv64/isl/xtheadcmo.txt)
- [core/ir/riscv64/isl/xtheadsync.txt](core/ir/riscv64/isl/xtheadsync.txt)
- [core/ir/riscv64/trie.h](core/ir/riscv64/trie.h)
- [core/lib/mcxtx_api.h](core/lib/mcxtx_api.h)
- [core/unix/include/syscall_linux_riscv64.h](core/unix/include/syscall_linux_riscv64.h)
- [core/unix/signal_linux_riscv64.c](core/unix/signal_linux_riscv64.c)
- [make/CMake_riscv64_gen_codec.cmake](make/CMake_riscv64_gen_codec.cmake)
- [suite/tests/api/ir_riscv64.c](suite/tests/api/ir_riscv64.c)
- [suite/tests/api/ir_riscv64.expect](suite/tests/api/ir_riscv64.expect)
- [suite/tests/client-interface/check_for_pauth.c](suite/tests/client-interface/check_for_pauth.c)
- [suite/tests/client-interface/features.dll.c](suite/tests/client-interface/features.dll.c)
- [suite/tests/common/nzcv.c](suite/tests/common/nzcv.c)
- [suite/tests/common/nzcv.expect](suite/tests/common/nzcv.expect)

</details>



This page describes DynamoRIO's architecture abstraction layer and the per-ISA (Instruction Set Architecture) implementation details. It covers how DynamoRIO isolates architecture-specific code, manages different processor architectures (x86, x64, ARM, AArch64, RISC-V), and implements architecture-specific runtime components like code generation, mangling, and register management.

For information about the instruction representation (IR) layer that sits above this architecture layer, see [Instruction Representation (IR)](#3.2.1). For details on specific architecture implementations, see [ARM and Thumb Instruction Handling](#3.2.2), [AArch64 Instruction Handling](#3.2.3), and [Code Mangling and Clean Calls](#3.2.4).

---

## Architecture Abstraction Overview

DynamoRIO adopts a layered architecture to support multiple ISAs efficiently and cleanly. At the core lies an architecture abstraction layer that exposes a uniform interface to the rest of the runtime while encapsulating architecture-specific details, instruction encodings, register definitions, and conventions.

Below this abstraction are multiple per-architecture implementations, each responsible for assembling the necessary low-level mechanisms such as instruction mangling, context switching, and runtime stubs.

```mermaid
graph TB
    subgraph "Core Runtime Layer"
        DISPATCH["d_r_dispatch<br/>dispatch.c"]
        FCACHE["Fragment Cache<br/>fcache.c"]
        FRAGMENT["Fragment Management<br/>fragment.c"]
    end
    
    subgraph "Architecture Abstraction Layer"
        ARCH_EXPORTS["arch_exports.h<br/>Common Interface"]
        ARCH_H["arch.h<br/>Internal Definitions"]
        ARCH_C["arch.c<br/>Initialization & Gencode"]
    end
    
    subgraph "Per-Architecture Implementation"
        X86_IMPL["x86/x64<br/>core/arch/x86/"]
        ARM_IMPL["ARM/Thumb<br/>core/arch/arm/"]
        AARCH64_IMPL["AArch64<br/>core/arch/aarchxx/"]
        RISCV_IMPL["RISC-V<br/>core/arch/riscv64/"]
    end
    
    subgraph "Shared Architecture Code"
        MANGLE_SHARED["mangle_shared.c<br/>Common Mangling"]
        EMIT_SHARED["emit_utils_shared.c<br/>Common Emit Utilities"]
        INTERP["interp.c<br/>Interpreter"]
    end
    
    DISPATCH --> ARCH_EXPORTS
    FCACHE --> ARCH_EXPORTS
    FRAGMENT --> ARCH_EXPORTS
    
    ARCH_EXPORTS --> MANGLE_SHARED
    ARCH_EXPORTS --> EMIT_SHARED
    ARCH_EXPORTS --> INTERP
    
    MANGLE_SHARED --> X86_IMPL
    MANGLE_SHARED --> ARM_IMPL
    MANGLE_SHARED --> AARCH64_IMPL
    MANGLE_SHARED --> RISCV_IMPL
    
    EMIT_SHARED --> X86_IMPL
    EMIT_SHARED --> ARM_IMPL
    EMIT_SHARED --> AARCH64_IMPL
    EMIT_SHARED --> RISCV_IMPL
```

*Sources: [core/arch/arch_exports.h:1-638](), [core/arch/arch.h:1-450](), [core/arch/arch.c:1-450]()*

---

### Key Architecture Abstractions

The architecture layer defines several pivotal abstractions that standardize core architecture-dependent mechanisms:

| Abstraction            | Purpose                                            | Implementation Location                  |
|------------------------|----------------------------------------------------|-----------------------------------------|
| `generated_code_t`     | Holds architecture-specific runtime routines such as IBL, syscalls, context switching | [core/arch/arch.h:234-363]()            |
| `local_state_t`         | Per-thread local architecture state and register spills | [core/arch/arch_exports.h:202-210]()   |
| `spill_state_t`         | Defines register spill slots used for context saving in IBL and exits | [core/arch/arch_exports.h:150-200]()   |
| `ibl_branch_type_t`     | Enumerates indirect branch types (return, indirect call, indirect jump) | [core/arch/arch_exports.h:84-96]()     |
| `clean_call_info_t`     | Stores information to optimize clean call instrumentation | [core/arch/mangle_shared.c:59-60]()    |

*Sources: [core/arch/arch_exports.h:84-210](), [core/arch/arch.h:234-363](), [core/arch/mangle_shared.c:59-60]()*

---

## Generated Code Structure

DynamoRIO generates architecture-specific code snippets at runtime to facilitate fast transitions between application and instrumentation code, handle indirect branches, and perform system call interceptions.

Each thread maintains a `generated_code_t` structure containing pointers to these routines:

```mermaid
graph TB
    subgraph "generated_code_t Structure"
        GEN_START["gen_start_pc<br/>Start of generated code"]
        GEN_END["gen_end_pc<br/>End of generated code"]
        
        FCACHE_ENTER["fcache_enter<br/>Enter code cache"]
        FCACHE_RETURN["fcache_return<br/>Exit code cache"]
        
        IBL_TRACE["trace_ibl[3]<br/>Trace IBL routines"]
        IBL_BB["bb_ibl[3]<br/>Basic block IBL routines"]
        IBL_COARSE["coarse_ibl[3]<br/>Coarse IBL routines"]
        
        DO_SYSCALL["do_syscall<br/>System call handler"]
        DO_CLONE["do_clone_syscall<br/>Clone handler (Unix)"]
        
        RESET_STUB["reset_exit_stub<br/>Reset exit stub"]
        CLEAN_SAVE["clean_call_save<br/>Clean call context save"]
        CLEAN_RESTORE["clean_call_restore<br/>Clean call context restore"]
    end
    
    GEN_START --> FCACHE_ENTER
    FCACHE_ENTER --> FCACHE_RETURN
    FCACHE_RETURN --> IBL_TRACE
    IBL_TRACE --> IBL_BB
    IBL_BB --> IBL_COARSE
    IBL_COARSE --> DO_SYSCALL
    DO_SYSCALL --> DO_CLONE
    DO_CLONE --> RESET_STUB
    RESET_STUB --> CLEAN_SAVE
    CLEAN_SAVE --> CLEAN_RESTORE
    CLEAN_RESTORE --> GEN_END
    
    IBL_TRACE -.contains.-> IBL_RETURN["IBL_RETURN"]
    IBL_TRACE -.contains.-> IBL_INDCALL["IBL_INDCALL"]
    IBL_TRACE -.contains.-> IBL_INDJMP["IBL_INDJMP"]
```

These code fragments handle control transfer between application and DynamoRIO, including:

- Entering and exiting the code cache
- Indirect branch lookups (IBL) optimized per branch type and fragment type
- System call interception and emulation
- Clean call setup and teardown for client instrumentation

*Sources: [core/arch/arch.h:234-363](), [core/arch/arch.c:68-80](), [core/arch/arch.c:315-400]()*

---

### Generated Code Emission

The entire suite of architecture runtime code is generated and assembled at runtime by `shared_gencode_emit()` within the architecture initialization phase. This includes routines such as:

- `fcache_enter` and `fcache_return`: entry/exit points for execution within the DynamoRIO code cache
- IBL (Indirect Branch Lookup) routines for handling dynamic control flow
- System call handling code (including clone handling on Unix)
- Reset stub and clean call save/restore wrappers

*Sources: [core/arch/arch.c:316-467]()*


---

## Thread-Local Storage (TLS) Layout for Spills and State

DynamoRIO leverages thread-local storage to hold per-thread architectural spill states and pointers for rapid access without passing context pointers throughout the runtime.

The general TLS layout for all architectures includes:

```mermaid
graph LR
    subgraph "TLS Layout - Common"
        SPILL["spill_state_t<br/>Register spills"]
        DCONTEXT_PTR["dcontext pointer"]
        FCACHE_RET["fcache_return address"]
        IBL_PTRS["IBL routine pointers"]
        ARCH_STATE["Architecture-specific state"]
    end
    
    subgraph "x86/x64 Spills"
        XAX["TLS_XAX_SLOT"]
        XBX["TLS_XBX_SLOT"]
        XCX["TLS_XCX_SLOT (IBL_TARGET_REG)"]
        XDX["TLS_XDX_SLOT"]
    end
    
    subgraph "ARM/AArch64 Spills"
        R0["TLS_REG0_SLOT"]
        R1["TLS_REG1_SLOT"]
        R2["TLS_REG2_SLOT (IBL_TARGET_REG)"]
        R3["TLS_REG3_SLOT"]
        R4["TLS_REG4_SLOT"]
        R5["TLS_REG5_SLOT"]
        REG_STOLEN["TLS_REG_STOLEN_SLOT (stolen reg)"]
    end
    
    subgraph "RISC-V Spills"
        A0["TLS_REG0_SLOT"]
        A1["TLS_REG1_SLOT"]
        A2["TLS_REG2_SLOT (IBL_TARGET_REG)"]
        A3["TLS_REG3_SLOT"]
        A4["TLS_REG4_SLOT"]
        A5["TLS_REG5_SLOT"]
        TP_STOLEN["TLS_REG_STOLEN_SLOT (stolen TP reg)"]
    end
```

This layout allows quick register spill storage and retrieval during instrumentation and indirect branch handling.

*Sources: [core/arch/arch_exports.h:150-277](), [core/arch/arch.h:87-122]()*


---

### Register Spill Slots by Architecture

| Architecture | Scratch Registers                         | TLS Spill Slot Macro           | Special Notes                      |
|--------------|-----------------------------------------|-------------------------------|----------------------------------|
| **x86/x64**  | SCRATCH_REG0: XAX, SCRATCH_REG1: XBX    | TLS_XAX_SLOT, TLS_XBX_SLOT      | TLS_XCX_SLOT is also `IBL_TARGET_REG` |
|              | SCRATCH_REG2: XCX                       | TLS_XCX_SLOT                   |                                  |
|              | SCRATCH_REG3: XDX                       | TLS_XDX_SLOT                   |                                  |
| **ARM**      | SCRATCH_REG0-R5 (R0-R5)                 | TLS_REG0_SLOT to TLS_REG5_SLOT | `TLS_REG_STOLEN_SLOT` for stolen reg (usually R10) |
|              | Stolen register (usually R10)           | TLS_REG_STOLEN_SLOT            | App's original stolen register saved here |
| **AArch64**  | SCRATCH_REG0-R5 (X0-X5)                 | TLS_REG0_SLOT to TLS_REG5_SLOT | `TLS_REG_STOLEN_SLOT` (usually X28)   |
|              | Stolen register (usually X28)           | TLS_REG_STOLEN_SLOT            |                                  |
| **RISC-V**   | SCRATCH_REG0-R5 (A0-A5)                 | TLS_REG0_SLOT to TLS_REG5_SLOT | `TLS_REG_STOLEN_SLOT` for stolen TP  |
|              | Stolen TP register                      | TLS_REG_STOLEN_SLOT            |                                  |

*Sources: [core/arch/arch_exports.h:215-277](), [core/arch/arch.h:87-202]()*


---

## Architecture-Specific Code Mangling

Mangling is the process of transforming application instructions into safely executable instrumented code that respects architecture constraints.

Mangling is implemented in both a shared component for common logic and architecture-specific components for ISA-dependent transformations.

```mermaid
graph TB
    subgraph "Mangling Entry Points"
        MANGLE_TRACE["mangle_trace()<br/>interp.c"]
        MANGLE_BB["mangle()<br/>mangle_shared.c"]
    end
    
    subgraph "Shared Mangling - mangle_shared.c"
        INSERT_EXIT["insert_exit_stub_other_flags()"]
        FIXUP_LAST["fixup_last_cti()"]
        PREPARE_CLEAN["prepare_for_clean_call()"]
        CLEANUP_CLEAN["cleanup_after_clean_call()"]
    end
    
    subgraph "x86-Specific - x86/mangle.c"
        MANGLE_REL["mangle_rel_addr()"]
        MANGLE_INDIRECT["mangle_indirect_call()"]
        MANGLE_SYSCALL_X86["mangle_syscall()"]
        MANGLE_RIP["mangle_rip_relative_addr()"]
    end
    
    subgraph "ARM-Specific - aarchxx/mangle.c"
        MANGLE_EXCLUSIVE["mangle_exclusive_monitor_op()"]
        MANGLE_LDSTEX["convert_to_ldstex_possibly()"]
        MANGLE_SYSCALL_ARM["mangle_syscall()"]
        MANGLE_ICACHE["mangle_icache_op()"]
    end
    
    subgraph "Shared Exit Stub Code"
        EXIT_STUB_SIZE["exit_stub_size()"]
        PAD_EXITSTUB["pad_for_exitstub_alignment()"]
        PATCHABLE["is_patchable_exit_stub()"]
    end
    
    MANGLE_TRACE --> MANGLE_BB
    MANGLE_BB --> INSERT_EXIT
    MANGLE_BB --> FIXUP_LAST
    MANGLE_BB --> PREPARE_CLEAN
    MANGLE_BB --> CLEANUP_CLEAN
    
    INSERT_EXIT --> MANGLE_REL
    INSERT_EXIT --> MANGLE_INDIRECT
    INSERT_EXIT --> MANGLE_SYSCALL_X86
    
    INSERT_EXIT --> MANGLE_EXCLUSIVE
    INSERT_EXIT --> MANGLE_LDSTEX
    INSERT_EXIT --> MANGLE_SYSCALL_ARM
    
    INSERT_EXIT --> EXIT_STUB_SIZE
    INSERT_EXIT --> PAD_EXITSTUB
```

*Sources: [core/arch/mangle_shared.c:59-346](), [core/arch/emit_utils_shared.c:152-334](), [core/arch/interp.c:1-600]()*


---

### Clean Call Mechanism

Clean calls enable instrumentation code to safely invoke arbitrary client functions from the instrumented application by switching stacks and saving/restoring application context.

Key functions involved in the clean call sequence:

| Function                        | Purpose                                            | Location                          |
|--------------------------------|---------------------------------------------------|---------------------------------|
| `prepare_for_clean_call()`      | Saves application state, switches to DR stack    | [core/arch/mangle_shared.c:193-346]() |
| `cleanup_after_clean_call()`    | Restores application state, switches back         | [core/arch/mangle_shared.c:348-445]() |
| `insert_get_mcontext_base()`    | Loads dcontext pointer for context access          | [core/arch/mangle_shared.c:118-130]() |

**Simplified clean call sequence:**

1. Save the application stack pointer (`xsp`) into the dcontext.
2. Load the dcontext’s DynamoRIO stack pointer (`dstack`) into the stack pointer register.
3. Push all general-purpose and floating-point registers into a saved `priv_mcontext_t` layout.
4. Perform the clean call invocation.
5. Pop all saved registers from the stack to restore app state.
6. Restore the application stack pointer.

*Sources: [core/arch/mangle_shared.c:193-445]()*


---

### Exit Stub Structure

Exit stubs facilitate the control flow transition from instrumented code back to the DynamoRIO dispatch or runtime. The general form differs depending on stub type:

**Direct Exit Stub (common to all):**
```
spill scratch_reg0 → TLS
move &linkstub → scratch_reg0
jmp fcache_return
[optional padding or inline data]
```

**Indirect Exit Stub (with `-indirect_stubs` build flag):**
```
spill scratch_reg1 → TLS
move &linkstub → scratch_reg1
jmp indirect_branch_lookup
```

The stub sizes and contents vary by architecture and stub kind, computed by `exit_stub_size()`:

- Direct stubs are usually 12-20 bytes.
- Indirect stubs depend on architecture and configuration.
- Coarse-grain stub variants optimize for coarse fragment granularity.

*Sources: [core/arch/emit_utils_shared.c:152-215]()*


---

## Per-Architecture Implementation Details

### x86/x64 Specifics

- Located in `core/arch/x86/`.
- Supports variable-length and complex instruction encodings.
- No need for explicit instruction cache synchronization due to hardware coherency.
- On x64, supports mixed 32-bit/64-bit modes including WOW64 emulation.
- Special handling for RIP-relative addressing.

**Mixed-Mode on x64:**

DynamoRIO maintains three separate `generated_code_t` structures:

- `shared_code` for native x64 code.
- `shared_code_x86` for 32-bit code under WOW64.
- `shared_code_x86_to_x64` for transitions.

The `GENCODE_IS_X86()` macro and `gencode_mode` field manage which mode is currently active.

*Sources: [core/arch/arch.c:70-80](), [core/arch/arch.h:54-69]()*


---

### ARM and AArch64 Specifics

- ARM/Thumb support in `core/arch/arm/`.
- AArch64 support in `core/arch/aarchxx/`.
- Fixed-length instructions: 32-bit for AArch64, mixed 16-bit/32-bit for ARM Thumb/A32.
- No hardware instruction cache coherency; DynamoRIO performs explicit Icache flushes.
- Register stealing strategy uses a dedicated register (`dr_reg_stolen`), usually R10 for ARM, X28 for AArch64.
- The stolen register’s original application value is saved in TLS (`TLS_REG_STOLEN_SLOT`).
- Exclusive monitor instructions (`LDEX`, `STEX`) require special mangling with conversion to CAS when the `-ldstex2cas` option is active.
- Managed state for exclusive monitors is maintained in TLS (`ldstex_addr`, `ldstex_value`, `ldstex_size`).

*Sources: [core/arch/arch_exports.h:436-441](), [core/arch/arch_exports.h:264-276](), [core/arch/aarchxx/mangle.c:1-500]()*


---

### RISC-V Specifics

- Implemented in `core/arch/riscv64/`.
- Fixed 32-bit instruction length, optional compressed 16-bit instructions.
- Similar register stealing approach, specifically the TP register.
- Load-reserved/store-conditional (`LR`/`SC`) instructions like ARM's exclusive instructions are converted to CAS for instrumentation.
- State for LR/SC is tracked in TLS (`lrsc_addr`, `lrsc_value`, `lrsc_size`).
- The stolen TP register value is likewise saved/restored via `TLS_REG_STOLEN_SLOT`.

*Sources: [core/arch/arch_exports.h:159-167](), [core/arch/arch_exports.h:271-276]()*


---

## Architecture Initialization and Lifecycle

The architecture layer initializes through a series of coordinated calls during DynamoRIO startup and thread creation:

```mermaid
sequenceDiagram
    participant Main as dynamo_shared_init
    participant Arch as d_r_arch_init
    participant Proc as proc_init
    participant Interp as interp_init
    participant GenCode as arch_thread_init
    
    Main->>Proc: proc_init()
    Note over Proc: CPU feature detection<br/>(AVX, AVX512, SVE, etc.)
    
    Main->>Arch: d_r_arch_init()
    Note over Arch: Initialize syscall method<br/>Allocate and generate shared_code
    
    Arch->>GenCode: generate_shared_gencode()
    Note over GenCode: Emit fcache_enter, fcache_return,<br/>IBL routines, syscall handlers
    
    Main->>Interp: interp_init()
    Note over Interp: Initialize bb_building_lock<br/>Open bbdump file
    
    Note over Main: Per-thread initialization
    Main->>GenCode: arch_thread_init(dcontext)
    Note over GenCode: Generate private gencode<br/>Initialize TLS and thread state
```

Key functions in this sequence:

| Function            | Purpose                           | Location                      |
|---------------------|---------------------------------|-------------------------------|
| `d_r_arch_init()`    | Global architecture init         | [core/arch/arch.c:422-467]()  |
| `arch_thread_init()` | Per-thread architecture init    | [core/arch/arch_exports.h:426]() |
| `interp_init()`      | Setup interpreter and locks      | [core/arch/interp.c:131-138]() |
| `mangle_arch_init()` | Initialize mangling subsystem    | [core/arch/aarchxx/mangle.c:60-64]() |
| `proc_init()`        | Processor feature detection      | [core/arch/proc_api.h:1-200]() |

*Sources: [core/arch/arch.c:422-467](), [core/arch/interp.c:131-163]()*


---

## Indirect Branch Lookup (IBL) Routines

IBL routines handle indirect control transfers (returns, indirect calls, indirect jumps) by performing runtime lookups in fragment hashtables. These are essential for jump caches and fast indirect branching.

```mermaid
graph TB
    subgraph "IBL Branch Types"
        IBL_RETURN["IBL_RETURN<br/>Function returns"]
        IBL_INDCALL["IBL_INDCALL<br/>Indirect calls"]
        IBL_INDJMP["IBL_INDJMP<br/>Indirect jumps"]
    end
    
    subgraph "IBL Fragment Types"
        TRACE_IBL["Trace IBL<br/>trace_ibl[3]"]
        BB_IBL["Basic Block IBL<br/>bb_ibl[3]"]
        COARSE_IBL["Coarse IBL<br/>coarse_ibl[3]"]
    end
    
    subgraph "IBL Code Structure - ibl_code_t"
        IBL_HEAD["ibl_head_is_inlined<br/>bool"]
        IBL_STUB_LEN["inline_stub_length<br/>uint"]
        IBL_UNLINK["unlinked_ibl_entry<br/>cache_pc"]
        IBL_INDIRECT["indirect_branch_lookup_routine<br/>cache_pc"]
        HASHTABLE["hashtable<br/>fragment_entry_t*"]
    end
    
    IBL_RETURN --> TRACE_IBL
    IBL_INDCALL --> TRACE_IBL
    IBL_INDJMP --> TRACE_IBL
    
    IBL_RETURN --> BB_IBL
    IBL_INDCALL --> BB_IBL
    IBL_INDJMP --> BB_IBL
    
    IBL_RETURN --> COARSE_IBL
    IBL_INDCALL --> COARSE_IBL
    IBL_INDJMP --> COARSE_IBL
    
    TRACE_IBL --> IBL_HEAD
    TRACE_IBL --> IBL_STUB_LEN
    TRACE_IBL --> IBL_UNLINK
    TRACE_IBL --> IBL_INDIRECT
    TRACE_IBL --> HASHTABLE
```

The `ibl_code_t` structure representing each IBL routine includes:

```c
typedef struct {
    ibl_branch_type_t branch_type;  // return, indcall, indjmp
    bool ibl_head_is_inlined;
    uint inline_stub_length;
    cache_pc indirect_branch_lookup_routine;  // entry address
    cache_pc unlinked_ibl_entry;    // unlinked entry address
    cache_pc target_delete_entry;   // entry point for atomic deletion
    fragment_entry_t **hashtable;   // pointer to fragment hashtable
    // ... other fields
} ibl_code_t;
```

**IBL Lookup Flow:**

1. Application executes an indirect control transfer.
2. Exit stub saves the target address in `IBL_TARGET_REG` (usually XCX/R2/A2).
3. Control branches to the corresponding IBL routine.
4. IBL computes the hash: `(target >> 2) & hash_mask`.
5. Looks up fragment in the hashtable at the computed index.
6. If found, jumps to the cached fragment.
7. If not found, returns to dispatch for fragment building.

*Sources: [core/arch/arch.h:198-233](), [core/arch/arch_exports.h:84-102](), [core/arch/arch.c:99-101](), [core/arch/arch_exports.h:114-137]()*

---

## Context Structure (`dcontext_t`) and Offsets

`dcontext_t` represents the thread's machine state and DynamoRIO internals. Architecture-specific code references its members through fixed offsets defined in `arch.h`. This facilitates consistent access and self-protection of context data.

```mermaid
graph TB
    subgraph "dcontext_t Memory Layout"
        UNPROT["unprotected_context_t (MC_OFFS)"]
        MCONTEXT["priv_mcontext_t (registers & PC)"]
        ERRNO["errno"]
        AT_SYSCALL["at_syscall"]
        
        PROT["PROTECTED SECTION (PROT_OFFS)"]
        NEXT_TAG["next_tag"]
        LAST_EXIT["last_exit"]
        LAST_FRAG["last_fragment"]
        DSTACK["dstack"]
        PRIVATE_CODE["private_code (generated_code_t*)"]
    end
    
    subgraph "priv_mcontext_t Registers"
        REG_OFFSETS["Architecture-specific offsets"]
        XAX["XAX_OFFSET / R0_OFFSET"]
        XBX["XBX_OFFSET / R1_OFFSET"]
        XSP["XSP_OFFSET"]
        PC["PC_OFFSET"]
        XFLAGS["XFLAGS_OFFSET"]
    end
    
    UNPROT --> MCONTEXT
    MCONTEXT --> ERRNO
    ERRNO --> AT_SYSCALL
    AT_SYSCALL --> PROT
    
    PROT --> NEXT_TAG
    NEXT_TAG --> LAST_EXIT
    LAST_EXIT --> LAST_FRAG
    LAST_FRAG --> DSTACK
    DSTACK --> PRIVATE_CODE
    
    MCONTEXT --> REG_OFFSETS
    REG_OFFSETS --> XAX
    REG_OFFSETS --> XBX
    REG_OFFSETS --> XSP
    REG_OFFSETS --> PC
    REG_OFFSETS --> XFLAGS
```

**Offset Conventions:**

- Unprotected offsets (starting from zero) refer to raw `unprotected_context_t` fields.
- Protected section offsets are offset by `PROT_OFFS` to distinguish protected members.
- This layout supports efficient and safe access to cached execution state and facilitates internal self-protection enforcement.

*Sources: [core/arch/arch.h:73-233]()*


---

## Summary

DynamoRIO's architecture-specific components implement a robust abstraction layer that:

- Provides a common interface (`arch_exports.h`) hiding ISA differences.
- Manages generated runtime code per thread for indirect branch lookups, syscalls, and clean calls.
- Implements per-architecture TLS layouts for fast context switching and spilling.
- Performs architecture-aware code mangling and instrumentation.
- Supports clean call mechanisms for safe client callbacks.
- Implements multiple ISAs with specialized detail, notably x86/x64, ARM/Thumb, AArch64, and RISC-V.
- Coordinates startup and thread initialization with processor feature detection, code generation, and interpreter setup.

Detailed subtopics are covered in the child pages:

- [Instruction Representation (IR)](#3.2.1) — Instruction and operand abstractions across ISAs
- [ARM and Thumb Instruction Handling](#3.2.2) — ARM and Thumb decoding/encoding and instr_info_t
- [AArch64 Instruction Handling](#3.2.3) — AArch64 codec system, SVE/SVE2, opnd_defs.txt
- [Code Mangling and Clean Calls](#3.2.4) — Instruction mangling, clean call mechanism, and indirect branch lookup routines

*Sources: [core/arch/arch_exports.h:1-638](), [core/arch/arch.h:1-450](), [core/arch/arch.c:1-600](), [core/arch/mangle_shared.c:1-500]()*

---

# Page: Instruction Representation (IR)

# Instruction Representation (IR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/drlibc/drlibc.c](core/drlibc/drlibc.c)
- [core/drlibc/drlibc.h](core/drlibc/drlibc.h)
- [core/drlibc/drlibc_aarch64.asm](core/drlibc/drlibc_aarch64.asm)
- [core/drlibc/drlibc_arm.asm](core/drlibc/drlibc_arm.asm)
- [core/drlibc/drlibc_notdr_error.c](core/drlibc/drlibc_notdr_error.c)
- [core/drlibc/drlibc_notdr_ignoreassert.c](core/drlibc/drlibc_notdr_ignoreassert.c)
- [core/drlibc/drlibc_riscv64.asm](core/drlibc/drlibc_riscv64.asm)
- [core/drlibc/drlibc_x86.asm](core/drlibc/drlibc_x86.asm)
- [core/ir/aarch64/encode.c](core/ir/aarch64/encode.c)
- [core/ir/arm/encode.c](core/ir/arm/encode.c)
- [core/ir/arm/instr_create_api.h](core/ir/arm/instr_create_api.h)
- [core/ir/arm/opcode_api.h](core/ir/arm/opcode_api.h)
- [core/ir/decode.h](core/ir/decode.h)
- [core/ir/decode_api.h](core/ir/decode_api.h)
- [core/ir/decode_shared.c](core/ir/decode_shared.c)
- [core/ir/encode_api.h](core/ir/encode_api.h)
- [core/ir/instr_create_shared_api.h](core/ir/instr_create_shared_api.h)
- [core/ir/instr_inline_api.h](core/ir/instr_inline_api.h)
- [core/ir/isa_regdeps/encoding_common.c](core/ir/isa_regdeps/encoding_common.c)
- [core/ir/opnd.h](core/ir/opnd.h)
- [core/ir/opnd_api.h](core/ir/opnd_api.h)
- [core/ir/opnd_shared.c](core/ir/opnd_shared.c)
- [core/ir/riscv64/encode.c](core/ir/riscv64/encode.c)
- [core/ir/x86/decode.c](core/ir/x86/decode.c)
- [core/ir/x86/decode_private.h](core/ir/x86/decode_private.h)
- [core/ir/x86/encode.c](core/ir/x86/encode.c)
- [core/lib/globals_api.h](core/lib/globals_api.h)
- [suite/tests/api/drdecode_arm.c](suite/tests/api/drdecode_arm.c)
- [suite/tests/api/drdecode_x86.c](suite/tests/api/drdecode_x86.c)
- [suite/tests/linux/clone.template](suite/tests/linux/clone.template)

</details>



## Purpose and Scope

This page describes DynamoRIO's **Instruction Representation (IR)**, the architecture-independent intermediate representation used to manipulate machine instructions. The IR provides a unified abstraction layer that allows DynamoRIO and its clients to analyze and transform code without dealing with raw instruction bytes or architecture-specific encoding details.

The IR consists of two primary abstractions: `instr_t` (instruction) and `opnd_t` (operand), along with a comprehensive API for creating, examining, and modifying instructions.

---

## Core Data Structures

### The instr_t Structure

The `instr_t` structure represents a single machine instruction. It is the central entity in the IR, containing all information necessary to decode, encode, and analyze an instruction.

Key components of `instr_t`:
- **Opcode**: An integer identifying the instruction operation (e.g., `OP_add`, `OP_mov`). Opcode constants are defined per architecture (e.g., [core/ir/arm/opcode_api.h:43-100]()).
- **Operands**: Arrays of `opnd_t` structures representing source and destination operands.
- **Flags**: Properties such as `INSTR_OPERANDS_VALID` or `INSTR_RAW_BITS_VALID` [core/ir/instr_inline_api.h:51-54]().
- **ISA Mode**: The processor mode used for the instruction (e.g., `DR_ISA_AMD64`, `DR_ISA_ARM_THUMB`) [core/ir/encode_api.h:46-128]().

The structure is designed to be architecture-agnostic at the top level, though the specific opcodes and operand interpretations vary by ISA.

**Sources**: [core/ir/instr.h:1-100](), [core/ir/instr_inline_api.h:51-54](), [core/ir/encode_api.h:46-128]()

### The opnd_t Structure

The `opnd_t` structure represents an instruction operand. It is a tagged union (compacted into `black_box` fields in some headers to maintain opaque access [core/ir/opnd.h:120-129]()) that represents various operand types.

#### Common Operand Types
- **Register**: Created via `opnd_create_reg()`. Uses `reg_id_t` constants like `DR_REG_XAX` or `DR_REG_R0` [core/ir/opnd_shared.c:105-107]().
- **Immediate**: Integer (`opnd_create_immed_int`), float, or double constants [core/ir/opnd_shared.c:79-89]().
- **Base-Disp**: Memory references using `base + (index * scale) + displacement` [core/ir/opnd_shared.c:109-112]().
- **PC/Instr**: Targets for control flow, either as absolute PCs or pointers to other `instr_t` objects [core/ir/opnd_shared.c:94-102]().

#### Operand Sizes
Operand sizes are defined by the `opnd_size_t` enum (e.g., `OPSZ_1`, `OPSZ_4`, `OPSZ_8`). Some sizes are variable based on the processor mode, such as `OPSZ_4x8` which represents 4 bytes in 32-bit mode and 8 bytes in 64-bit mode [core/ir/opnd_api.h:78-130]().

**Sources**: [core/ir/opnd.h:120-129](), [core/ir/opnd_shared.c:73-132](), [core/ir/opnd_api.h:69-137]()

---

## Instruction Creation API

### INSTR_CREATE_* Macros

DynamoRIO provides architecture-specific macros to simplify instruction creation. These macros ensure that the correct opcode is used and that operands are placed in the expected source/destination slots.

**Example (x86)**:
[suite/tests/api/drdecode_x86.c:60-61]() uses `INSTR_CREATE_mov_st` to create a store.
```c
INSTR_CREATE_mov_st(GD, OPND_CREATE_MEM32(REG_XCX, -3), opnd_create_reg(REG_EAX))
```

**Example (AArch64)**:
The codec system generates these macros to match the ISA's requirements [core/ir/aarch64/encode.c:45-126]().

**Sources**: [core/ir/instr_create_shared_api.h:1-50](), [core/ir/arm/instr_create_api.h:1-100](), [suite/tests/api/drdecode_x86.c:52-77]()

### Platform-Independent XINST_CREATE_* Macros

For common operations like loads, stores, and jumps, DynamoRIO provides `XINST_CREATE_*` macros that map to the appropriate instruction for the current target architecture.

| Macro | General Purpose |
|-------|-----------------|
| `XINST_CREATE_load` | Load a value from memory to a register |
| `XINST_CREATE_store`| Store a register value to memory |
| `XINST_CREATE_move` | Move a value between registers |
| `XINST_CREATE_jump` | Unconditional jump to a PC or label |

**Sources**: [suite/tests/api/drdecode_x86.c:136-137](), [core/ir/instr_create_shared_api.h]()

---

## Architecture Abstraction Layer

The IR serves as a bridge between raw machine code and high-level analysis.

### System Mapping: Native to IR

```mermaid
graph TD
    subgraph "Native Code Space"
        BYTES["Raw Bytes (app_pc)"]
        ENC["Machine Encoding"]
    end

    subgraph "DynamoRIO IR Space"
        INSTR["instr_t Entity"]
        OPND["opnd_t Entity"]
        LIST["instrlist_t"]
    end

    subgraph "Code Entities"
        DECODE_FUNC["decode()"]
        ENCODE_FUNC["instr_encode()"]
        CREATE_MACRO["INSTR_CREATE_nnn"]
    end

    BYTES -->|"Input to"| DECODE_FUNC
    DECODE_FUNC -->|"Produces"| INSTR
    INSTR -->|"Contains"| OPND
    INSTR -->|"Member of"| LIST
    
    CREATE_MACRO -->|"Initializes"| INSTR
    INSTR -->|"Input to"| ENCODE_FUNC
    ENCODE_FUNC -->|"Produces"| ENC
    ENC -->|"Written to"| BYTES
```
**Sources**: [core/ir/decode_shared.c:243-245](), [core/ir/x86/encode.c:37-45](), [core/ir/opnd_api.h:40-44]()

### Data Flow: Decoding and Encoding

The flow of data through the IR involves the `instr_info_t` table, which holds static information about instructions (like implicit eflags or operand types) [core/ir/decode.h:84-122]().

```mermaid
graph LR
    subgraph "Decoding Flow"
        D_BYTES["app_pc bytes"] --> D_DEC["decode()"]
        D_DEC --> D_TABLE["instr_info_t lookup"]
        D_TABLE --> D_INSTR["instr_t populated"]
    end

    subgraph "Encoding Flow"
        E_INSTR["instr_t modified"] --> E_ENC["instr_encode()"]
        E_ENC --> E_TABLE["instr_info_t check"]
        E_TABLE --> E_BYTES["Generated bytes"]
    end
```
**Sources**: [core/ir/decode.h:84-122](), [core/ir/x86/decode.c:138-161](), [core/ir/x86/encode.c:58-123]()

---

## Key Functions and Implementation

### Decoding Entry Points
- `decode(dcontext_t *dcontext, byte *pc, instr_t *instr)`: Decodes a single instruction from `pc` into `instr` [core/ir/x86/decode.c:96-98]().
- `decode_from_copy()`: Decodes from a buffer instead of the original app location.
- `instr_decode_with_current_dcontext()`: Internal helper used when operands need to be validated on-demand [core/ir/instr_inline_api.h:51-54]().

### Encoding Entry Points
- `instr_encode(dcontext_t *dcontext, instr_t *instr, byte *pc)`: Encodes `instr` into the buffer at `pc` [core/ir/x86/encode.c:91-92]().
- `instrlist_encode(dcontext_t *dcontext, instrlist_t *ilist, byte *pc, bool has_labels)`: Encodes an entire list of instructions, resolving relative offsets and labels [suite/tests/api/drdecode_x86.c:64-65]().

### IR Manipulation
- `instr_get_opcode(instr_t *instr)`: Returns the `OP_` constant [core/ir/encode_api.h:121-125]().
- `opnd_get_reg(opnd_t op)`: Extracts the register ID from a register operand [suite/tests/api/drdecode_x86.c:147]().
- `instr_set_translation(instr_t *instr, app_pc pc)`: Sets the original application address for an instruction, crucial for fault translation.

**Sources**: [core/ir/x86/decode.c:96-161](), [core/ir/x86/encode.c:91-123](), [core/ir/instr_inline_api.h:51-54](), [suite/tests/api/drdecode_x86.c:60-158]()

---

## Architecture-Specific Details

### Vector Length Handling
For modern ISAs with variable vector lengths (AArch64 SVE or RISC-V Vector), DynamoRIO maintains a global or thread-local vector length state.
- `dr_set_vector_length(int vl)`: Configures the length in bits (e.g., 128 to 2048 for SVE) [core/ir/decode_shared.c:187-208]().
- `dr_get_vector_length()`: Retrieves the current configured length [core/ir/decode_shared.c:210-214]().

### x86 Specifics
The x86 IR must handle complex prefixing (Lock, Segments, VEX/EVEX).
- `PREFIX_SIGNIFICANT`: Defines which prefixes affect instruction semantics (e.g., `PREFIX_LOCK`, `PREFIX_XACQUIRE`) [core/ir/decode.h:52-54]().
- `opnd_is_vsib(opnd_t op)`: Specifically checks for VSIB (Vector Sparse Index Base) addressing used in AVX instructions [core/ir/opnd_shared.c:180-186]().

**Sources**: [core/ir/decode_shared.c:180-214](), [core/ir/decode.h:52-70](), [core/ir/opnd_shared.c:180-186]()

---

# Page: ARM and Thumb Instruction Handling

# ARM and Thumb Instruction Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/drcachesim/tests/allasm-aarch64-cache.templatex](clients/drcachesim/tests/allasm-aarch64-cache.templatex)
- [clients/drcachesim/tests/allasm-arm.templatex](clients/drcachesim/tests/allasm-arm.templatex)
- [clients/drcachesim/tests/allasm-thumb.templatex](clients/drcachesim/tests/allasm-thumb.templatex)
- [clients/drcachesim/tests/multiproc.c](clients/drcachesim/tests/multiproc.c)
- [clients/drcachesim/tests/multiproc.templatex](clients/drcachesim/tests/multiproc.templatex)
- [suite/tests/api/dis-armA32.expect](suite/tests/api/dis-armA32.expect)
- [suite/tests/api/dis-armT32.expect](suite/tests/api/dis-armT32.expect)
- [suite/tests/common/allasm_aarch64_cache.expect](suite/tests/common/allasm_aarch64_cache.expect)
- [suite/tests/common/allasm_arm.asm](suite/tests/common/allasm_arm.asm)
- [suite/tests/common/allasm_thumb.asm](suite/tests/common/allasm_thumb.asm)
- [tools/arm_macros_gen.pl](tools/arm_macros_gen.pl)

</details>



## Purpose and Scope

This document describes DynamoRIO's support for ARM (A32) and Thumb (T32) instruction sets. It covers the instruction table generation pipeline, the structure of decoding/encoding tables, and the mechanisms for creating instruction representations. For AArch64 (ARMv8 64-bit) instruction handling, see section 3.2.3. For the common instruction representation layer used across all architectures, see section 3.2.1.

## Overview of ARM and Thumb ISA Support

DynamoRIO supports both the 32-bit ARM (A32) and Thumb (T32) instruction sets through a table-driven approach. The instruction tables are semi-automatically generated from ARM Architecture Reference Manual encodings using Perl scripts, then manually refined and chained together for efficient decoding.

### Key Components

Title: ARM/Thumb Instruction Processing Pipeline
```mermaid
graph TB
    subgraph "Generation Phase"
        MANUAL["ARM Manual Text"]
        TABLE_GEN["arm_table_gen.pl"]
        MANUAL -->|text input| TABLE_GEN
    end
    
    subgraph "Table Files"
        A32_TABLES["A32 Tables<br/>table_a32_*.c"]
        T32_TABLES["T32 Tables<br/>table_t32_*.c"]
        TABLE_PRIVATE["table_private.h<br/>Opcode definitions"]
        TABLE_ENCODE["table_encode_common.c<br/>Encoding helpers"]
        
        TABLE_GEN -->|generates entries| A32_TABLES
        TABLE_GEN -->|generates entries| T32_TABLES
    end
    
    subgraph "Chaining Phase"
        CHAIN_SCRIPT["arm_table_chain.pl"]
        A32_TABLES -->|processes| CHAIN_SCRIPT
        T32_TABLES -->|processes| CHAIN_SCRIPT
        CHAIN_SCRIPT -->|updates| A32_TABLES
        CHAIN_SCRIPT -->|updates| T32_TABLES
    end
    
    subgraph "Macro Generation"
        MACRO_GEN["arm_macros_gen.pl"]
        A32_TABLES -->|extracts signatures| MACRO_GEN
        T32_TABLES -->|extracts signatures| MACRO_GEN
        MACRO_GEN -->|produces| INSTR_CREATE["INSTR_CREATE_* macros"]
    end
    
    subgraph "Runtime Components"
        DECODE["decode.c<br/>Instruction decoder"]
        ENCODE["encode.c<br/>Instruction encoder"]
        MANGLE["mangle.c<br/>Instruction mangler"]
        
        A32_TABLES -->|used by| DECODE
        T32_TABLES -->|used by| DECODE
        A32_TABLES -->|used by| ENCODE
        T32_TABLES -->|used by| ENCODE
        INSTR_CREATE -->|used by| MANGLE
    end
```

**Sources:** [tools/arm_macros_gen.pl:1-53](), [tools/arm_macros_gen.pl:56-66](), [tools/arm_macros_gen.pl:72-158]()

### A32 vs T32 Instruction Sets

| Feature | A32 (ARM) | T32 (Thumb) |
|---------|-----------|-------------|
| **Instruction width** | 32-bit fixed | 16-bit or 32-bit (Thumb-2) |
| **Encoding prefix** | Condition code (bits 31-28) | Special prefixes (e.g., `0b1111`) |
| **Table files** | `table_a32_*.c` | `table_t32_*.c`, `table_t32_16.c` |
| **Predication** | Most instructions conditionally executed | Limited (IT blocks) |
| **Register naming** | Rd, Rn, Rm, Rs | Different slot naming (RCw, RU, RV, etc.) |

**Sources:** [tools/arm_macros_gen.pl:75-76](), [tools/arm_macros_gen.pl:226-249](), [suite/tests/common/allasm_thumb.asm:38-40]()

## Instruction Table Generation Pipeline

### Stage 1: Initial Table Generation

The `arm_table_gen.pl` script (not fully provided but referenced by macro gen) processes text extracted from the ARM Architecture Reference Manual to generate initial table entries. It identifies instruction encodings and creates `instr_info_t` structure initializations.

**Key script behavior:**
- Identifies encoding lines starting with `Encoding A` (A32) or `Encoding T` (T32).
- Extracts opcode bits and operand fields.
- Converts operand names to DynamoRIO type identifiers (e.g., `Rd` → `RBw`).

**Sources:** [tools/arm_macros_gen.pl:40-46](), [tools/arm_macros_gen.pl:103-156]()

### Stage 2: Encoding Chain Construction

The `arm_table_chain.pl` script processes the generated table files to construct encoding chains. These chains link alternative encodings of the same opcode for efficient decoding.

**Priority rules for chain ordering:**

| Priority Adjustment | Condition | Rationale |
|---------------------|-----------|-----------|
| +500 | 16-bit Thumb instruction | Prefer shorter T32.16 over T32.32 |
| +100 | P=1, W=0 (pre-index) | Common addressing mode |
| +10 | Quadword SIMD (VBq) | Wider operation preferred |
| -1000 | Has `exop` field | Extended operands must be last |

**Sources:** [tools/arm_macros_gen.pl:87-88](), [tools/arm_macros_gen.pl:109-118]()

### Stage 3: Macro Generation

The `arm_macros_gen.pl` script extracts operand signatures from the table files and generates `INSTR_CREATE_*` macros for each instruction form.

Title: Macro Signature Extraction and Normalization
```mermaid
graph TB
    subgraph "Parse Table Entries"
        READ["Read table files<br/>.h files first"]
        EXTRACT_OPC["Extract opcode<br/>{OP_add, ...}"]
        EXTRACT_OPNDS["Extract operands<br/>RAw, RBw, RDw, i12"]
        GET_FLAGS["Get flags<br/>srcX4, dstX3"]
    end
    
    subgraph "Classify Operands"
        SPLIT_DST_SRC["Split dsts/srcs"]
        COLLAPSE_TYPES["collapse_types function<br/>i8/i12 → i"]
        NORMALIZE_REGS["Normalize regs<br/>Thumb names → ARM names"]
    end
    
    subgraph "Generate Signature"
        CREATE_SIG["Create signature<br/>'Rd; Rn Rm'"]
        CHECK_VAR["Check variants<br/>_shreg, _shimm, _wb"]
        MAP_TO_ASM["Map to asm names<br/>RAw → Rn"]
    end
    
    subgraph "Output Macros"
        GEN_MACRO["Generate macro<br/>INSTR_CREATE_add"]
    end
    
    READ --> EXTRACT_OPC
    EXTRACT_OPC --> EXTRACT_OPNDS
    EXTRACT_OPNDS --> GET_FLAGS
    GET_FLAGS --> SPLIT_DST_SRC
    SPLIT_DST_SRC --> COLLAPSE_TYPES
    COLLAPSE_TYPES --> NORMALIZE_REGS
    NORMALIZE_REGS --> CREATE_SIG
    CREATE_SIG --> CHECK_VAR
    CHECK_VAR --> MAP_TO_ASM
    MAP_TO_ASM --> GEN_MACRO
```

**Sources:** [tools/arm_macros_gen.pl:69-72](), [tools/arm_macros_gen.pl:79-133](), [tools/arm_macros_gen.pl:134-156]()

#### Register Name Normalization

The script normalizes Thumb register slot names to match ARM conventions to create unified macro signatures.

Title: Register Slot Normalization Map
```mermaid
graph LR
    subgraph "Thumb T32 Slot"
        T_RCW["RCw"]
        T_RU["RU"]
        T_RV["RV"]
        T_RW["RW"]
        T_RX["RX"]
    end
    
    subgraph "Normalized ARM A32 Slot"
        A_RBW["RBw"]
        A_RD["RD"]
        A_RB["RB"]
        A_RA["RA"]
        A_RD2["RD"]
    end
    
    T_RCW -->|maps to| A_RBW
    T_RU -->|maps to| A_RD
    T_RV -->|maps to| A_RB
    T_RW -->|maps to| A_RA
    T_RX -->|maps to| A_RD2
    
    A_RBW --> FINAL["Unified Signature"]
    A_RD --> FINAL
    A_RB --> FINAL
    A_RA --> FINAL
```

**Sources:** [tools/arm_macros_gen.pl:190-249](), [tools/arm_macros_gen.pl:703-724]()

## Instruction Table Structure

### instr_info_t Structure

Each instruction encoding is represented by an `instr_info_t` structure. The `arm_macros_gen.pl` script parses these from the table files.

**Common operand type codes used in tables:**

| Code | Meaning | Example Instruction |
|------|---------|---------------------|
| `RAw` | Base register (Rn), writeback | `ldr r0, [r1]!` |
| `RBw` | Destination register (Rd), write | `mov r0, r1` |
| `RDw` | Second source register (Rm), write | `add r0, r1, r2` |
| `i12` | 12-bit immediate | `add r0, r1, #4095` |
| `sh2` | Shift type (2 bits) | `lsl`, `lsr`, `asr`, `ror` |

**Sources:** [tools/arm_macros_gen.pl:103-156](), [tools/arm_macros_gen.pl:686-726]()

### Macro Variants

The script generates different macro variants based on operand patterns detected in the tables:

| Variant Suffix | Condition | Example |
|----------------|-----------|---------|
| `_wbreg` | Writeback with register index | `INSTR_CREATE_ldr_wbreg` |
| `_wbimm` | Writeback with immediate offset | `INSTR_CREATE_ldr_wbimm` |
| `_shreg` | Shift amount in register | `INSTR_CREATE_add_shreg` |
| `_shimm` | Shift amount immediate | `INSTR_CREATE_add_shimm` |
| `_varsrc` | Variable source count (list) | `INSTR_CREATE_vpush_varsrc` |

**Sources:** [tools/arm_macros_gen.pl:405-494](), [tools/arm_macros_gen.pl:541-564]()

## Testing and Verification

DynamoRIO uses extensive assembly tests to verify the correctness of the ARM/Thumb decoder and encoder.

### Assembly Test Suites

- **A32 Testing:** `suite/tests/common/allasm_arm.asm` contains a comprehensive set of ARM instructions including SIMD (NEON) and system calls. [suite/tests/common/allasm_arm.asm:1-165]()
- **T32 Testing:** `suite/tests/common/allasm_thumb.asm` focuses on Thumb-specific features like IT blocks and 16-bit vs 32-bit encodings. [suite/tests/common/allasm_thumb.asm:1-235]()

### Disassembly Expectation Files

The decoder is verified against expectation files that list the expected IR representation for a given hex encoding.

**A32 Example:**
`+0x0000 8184ac71 orr.hi %r4 %r1 ror %r12[1byte] -> %r10`
**Sources:** [suite/tests/api/dis-armA32.expect:1]()

**T32 Example:**
`+0x0000 ac71 add %sp $0x000001c4 -> %r4`
**Sources:** [suite/tests/api/dis-armT32.expect:1]()

### Cache Simulation Integration

Instruction handling is also verified via `drcachesim` templates, ensuring that instruction fetch and data access patterns are correctly modeled for both ARM and Thumb.

**Sources:** [clients/drcachesim/tests/allasm-arm.templatex:1-42](), [clients/drcachesim/tests/allasm-thumb.templatex:1-38]()

## Maintenance and Extension

### Adding New Instructions

To add support for a new ARM or Thumb instruction:

1. **Update Table Files:** Add the new `instr_info_t` entry to the appropriate `table_a32_*.c` or `table_t32_*.c` file.
2. **Run Chain Script:** Execute `arm_table_chain.pl` to link the new encoding into the opcode's chain.
3. **Generate Macros:** Run `arm_macros_gen.pl` to create the corresponding `INSTR_CREATE_*` macros.
   ```bash
   tools/arm_macros_gen.pl core/ir/arm/table_{a32,t32}*.[ch]
   ```
4. **Verify:** Add the instruction to `allasm_arm.asm` or `allasm_thumb.asm` and verify disassembly in the `.expect` files.

**Sources:** [tools/arm_macros_gen.pl:40-46](), [tools/arm_macros_gen.pl:56-66]()

---

# Page: AArch64 Instruction Handling

# AArch64 Instruction Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/ir/aarch64/codec.c](core/ir/aarch64/codec.c)
- [core/ir/aarch64/codec.h](core/ir/aarch64/codec.h)
- [core/ir/aarch64/codec.py](core/ir/aarch64/codec.py)
- [core/ir/aarch64/codec_sve.txt](core/ir/aarch64/codec_sve.txt)
- [core/ir/aarch64/codec_sve2.txt](core/ir/aarch64/codec_sve2.txt)
- [core/ir/aarch64/codec_v80.txt](core/ir/aarch64/codec_v80.txt)
- [core/ir/aarch64/codec_v81.txt](core/ir/aarch64/codec_v81.txt)
- [core/ir/aarch64/codec_v82.txt](core/ir/aarch64/codec_v82.txt)
- [core/ir/aarch64/codec_v83.txt](core/ir/aarch64/codec_v83.txt)
- [core/ir/aarch64/codecsort.py](core/ir/aarch64/codecsort.py)
- [core/ir/aarch64/instr_create_api.h](core/ir/aarch64/instr_create_api.h)
- [core/ir/aarch64/opnd_defs.txt](core/ir/aarch64/opnd_defs.txt)
- [make/CMake_aarch64_gen_codec.cmake](make/CMake_aarch64_gen_codec.cmake)
- [make/aarch64_check_codec_order.py](make/aarch64_check_codec_order.py)
- [suite/tests/api/dis-a64-sve.txt](suite/tests/api/dis-a64-sve.txt)
- [suite/tests/api/dis-a64-sve2.txt](suite/tests/api/dis-a64-sve2.txt)
- [suite/tests/api/dis-a64-v83.txt](suite/tests/api/dis-a64-v83.txt)
- [suite/tests/api/dis-a64.txt](suite/tests/api/dis-a64.txt)
- [suite/tests/api/ir_aarch64.h](suite/tests/api/ir_aarch64.h)
- [suite/tests/api/ir_aarch64_sve.c](suite/tests/api/ir_aarch64_sve.c)
- [suite/tests/api/ir_aarch64_sve2.c](suite/tests/api/ir_aarch64_sve2.c)
- [suite/tests/api/ir_aarch64_v80.c](suite/tests/api/ir_aarch64_v80.c)
- [suite/tests/api/ir_aarch64_v81.c](suite/tests/api/ir_aarch64_v81.c)
- [suite/tests/api/ir_aarch64_v82.c](suite/tests/api/ir_aarch64_v82.c)
- [suite/tests/api/ir_aarch64_v82.expect](suite/tests/api/ir_aarch64_v82.expect)
- [suite/tests/api/ir_aarch64_v83.c](suite/tests/api/ir_aarch64_v83.c)

</details>



## Purpose and Scope

This page documents the AArch64 instruction encoding and decoding system, including the code generation framework using Python scripts, operand type definitions, instruction pattern formats, and support for multiple architecture versions (ARMv8.0, ARMv8.2, SVE, SVE2). For the common instruction representation layer (`instr_t` and `opnd_t`), see [Instruction Representation (IR)](#3.2.1). For ARM 32-bit (A32/T32) instruction handling, see [ARM and Thumb Instruction Handling](#3.2.2). For instruction mangling and runtime hooks, see [Code Mangling and Clean Calls](#3.2.4).

## Overview of the Codec System

The AArch64 codec uses a code generation approach where Python scripts process human-readable text definition files to generate C encoder and decoder functions. This design separates instruction specifications from implementation details.

**Diagram: AArch64 Codec Architecture**

```mermaid
graph TB
    subgraph "Definition Files"
        OPND_DEFS["opnd_defs.txt<br/>Operand type masks"]
        CODEC_V80["codec_v80.txt<br/>ARMv8.0 patterns"]
        CODEC_V82["codec_v82.txt<br/>ARMv8.2 patterns"]
        CODEC_SVE["codec_sve.txt<br/>SVE patterns"]
        CODEC_SVE2["codec_sve2.txt<br/>SVE2 patterns"]
    end
    
    subgraph "Code Generation"
        CODEC_PY["codec.py<br/>Generator script"]
        CHECK_PY["aarch64_check_codec_order.py<br/>Validation"]
    end
    
    subgraph "Generated Headers"
        OPND_DEC["opnd_decode_funcs.h"]
        OPND_ENC["opnd_encode_funcs.h"]
        DEC_GEN["decode_gen_v80.h<br/>decode_gen_v82.h<br/>decode_gen_sve.h<br/>decode_gen_sve2.h"]
        ENC_GEN["encode_gen_v80.h<br/>encode_gen_v82.h<br/>encode_gen_sve.h<br/>encode_gen_sve2.h"]
        OPCODE_NAMES["opcode_names.h"]
        OPCODE_API["opcode_api.h"]
    end
    
    subgraph "Runtime Implementation"
        CODEC_C["codec.c<br/>decode_common()<br/>encode_common()"]
        INSTR_API["instr_create_api.h<br/>INSTR_CREATE macros"]
    end
    
    OPND_DEFS --> CODEC_PY
    CODEC_V80 --> CODEC_PY
    CODEC_V82 --> CODEC_PY
    CODEC_SVE --> CODEC_PY
    CODEC_SVE2 --> CODEC_PY
    
    CODEC_PY --> OPND_DEC
    CODEC_PY --> OPND_ENC
    CODEC_PY --> DEC_GEN
    CODEC_PY --> ENC_GEN
    CODEC_PY --> OPCODE_NAMES
    CODEC_PY --> OPCODE_API
    
    OPND_DEC --> CODEC_C
    OPND_ENC --> CODEC_C
    DEC_GEN --> CODEC_C
    ENC_GEN --> CODEC_C
    OPCODE_API --> INSTR_API
    
    CHECK_PY -.validates.-> CODEC_C
    CHECK_PY -.validates.-> OPND_DEFS
```

Sources: [core/ir/aarch64/codec.py:1-48](), [core/ir/aarch64/codec.c:1-40](), [make/CMake_aarch64_gen_codec.cmake:20-80]()

## Operand Definition Format

The `opnd_defs.txt` file defines operand types using a mask-based syntax. Each operand type specifies which bits in the 32-bit instruction encoding it handles and how.

### Mask Symbol Semantics

| Symbol | Behavior |
|--------|----------|
| `-` | Bit is not handled by operand encoder or decoder [core/ir/aarch64/opnd_defs.txt:45-45]() |
| `?` | Bit is read by encoder and decoder but not generated by encoder [core/ir/aarch64/opnd_defs.txt:46-46]() |
| `x` | Bit is read by decoder and generated by encoder [core/ir/aarch64/opnd_defs.txt:47-47]() |
| `+` | As 'x', but at least one of the bits marked must be set [core/ir/aarch64/opnd_defs.txt:48-48]() |
| `^` | Bit is allowed to vary by the spec, but by default is set to 1 by the encoder [core/ir/aarch64/opnd_defs.txt:49-49]() |

The mask consists of 32 characters (one per bit) starting from bit 31 on the left to bit 0 on the right.

### Operand Type Examples

```
Pattern                          Type          Description
-------------------------------- impsp        # implicit SP operand
----------------------------xxxx nzcv          # flag bit specifier (bits 0-3)
---------------------------xxxxx w0            # W register at bits 0-4 (or WZR)
---------------------------xxxxx x0            # X register at bits 0-4 (or XZR)
----------------------xxxxx----- w5            # W register at bits 5-9
----------------------xxxxx----- x5            # X register at bits 5-9
-------------------xxxxxxxx----- imm8_5        # 8-bit immediate at bits 5-12
-------------------xxxxxxxx----- simm8_5       # signed 8-bit immediate at bits 5-12
---------------------------xxxxx z0            # SVE Z vector register at bits 0-4
---------------------------xxxxx z_b_0         # Z register with byte elements
---------------------------xxxxx z_h_0         # Z register with halfword elements
---------------------------xxxxx z_s_0         # Z register with single elements
---------------------------xxxxx z_d_0         # Z register with double elements
----------------------------xxxx p0            # SVE predicate register at bits 0-3
------------------xxxx---------- p10_mrg       # Predicate at bits 10-13, merging
------------------xxxx---------- p10_zer       # Predicate at bits 10-13, zeroing
```

The numeric suffix in operand names (e.g., `w0`, `w5`, `imm8_5`) indicates the bit position of the lowest bit of the field [core/ir/aarch64/opnd_defs.txt:59-60]().

Sources: [core/ir/aarch64/opnd_defs.txt:36-203]()

## Instruction Pattern Format

Instruction patterns in `codec_v80.txt`, `codec_v82.txt`, `codec_sve.txt`, and `codec_sve2.txt` define encodings for each instruction variant.

### Pattern Syntax

```
<32-bit pattern> <nzcv> <enum> <feature> <mnemonic> <dst_opnds> : <src_opnds>
```

**Fields:**
- `<32-bit pattern>`: Binary pattern using `0` (must be 0), `1` (must be 1), `x` (variable, handled by operands) [core/ir/aarch64/codec_v80.txt:65-69]()
- `<nzcv>`: Flag behavior: `n` (no flags), `r` (reads NZCV), `w` (writes NZCV), `rw` (both) [core/ir/aarch64/codec_v80.txt:101-108]()
- `<enum>`: Unique integer ID for this encoding group [core/ir/aarch64/codec_v80.txt:79-81]()
- `<feature>`: Required architectural feature (e.g., `SVE`, `FP16`, `BF16`) [core/ir/aarch64/codec_v80.txt:112-119]()
- `<mnemonic>`: Instruction name
- `<dst_opnds>`: Destination operand types
- `<src_opnds>`: Source operand types

### Base AArch64 Examples

```
# ADD with shifted register: ADD <Wd>, <Wn>, <Wm>{, <shift> #<amount>}
# Actual pattern definition:
x0001011xx0xxxxxxxxxxxxxxxxxxxxx  n   9    BASE        add            wx0 : wx5 wx16 shift3 imm6
```

### SVE Instruction Examples

```
# SVE ABS (predicated): ABS <Zd>.<T>, <Pg>/M, <Zn>.<T>
00000100xx010110101xxxxxxxxxxxxx  n   6    SVE      abs  z_size_bhsd_0 : p10_mrg_lo.gov z_size_bhsd_5

# Predicate suffix meanings:
# .gov - Governing predicate (controls which lanes are active)
# p10_mrg_lo - Predicate at bit 10, merging behavior, lower 8 predicates (p0-p7)
```

Sources: [core/ir/aarch64/codec_v80.txt:61-150](), [core/ir/aarch64/codec_sve.txt:41-66]()

## Code Generation Process

The `codec.py` script orchestrates parsing of definition files and generation of C code.

**Diagram: Code Generation Pipeline**

```mermaid
graph TB
    subgraph "Phase 1: Parsing"
        READ_OPND["parse_opnd_defs()<br/>Read opnd_defs.txt"]
        READ_PATTERNS["parse_codec_files()<br/>Read codec_*.txt files"]
        BUILD_OPND_TABLE["build_opnd_table()<br/>Map masks to types"]
        BUILD_PATTERN_TABLE["build_pattern_table()<br/>Group by opcode"]
    end
    
    subgraph "Phase 2: Validation"
        CHECK_OVERLAP["check_pattern_overlap()<br/>Detect conflicts"]
        CHECK_COVERAGE["check_operand_coverage()<br/>Verify all x bits handled"]
        CHECK_DEPENDENCIES["check_encoder_deps()<br/>Detect cycles"]
    end
    
    subgraph "Phase 3: Generation"
        GEN_DECODE_OPND["generate_opnd_decoders()<br/>decode_opnd_*() functions"]
        GEN_ENCODE_OPND["generate_opnd_encoders()<br/>encode_opnd_*() functions"]
        GEN_DECODE_INSTR["generate_opndset_decoders()<br/>decode_opnds*() functions"]
        GEN_ENCODE_INSTR["generate_opndset_encoders()<br/>encode_opnds*() functions"]
        GEN_NAMES["generate_opcode_names()<br/>Disassembly strings"]
    end
    
    subgraph "Output Files"
        OUT_OPND_DEC["opnd_decode_funcs.h"]
        OUT_OPND_ENC["opnd_encode_funcs.h"]
        OUT_INSTR_DEC["decode_gen_*.h"]
        OUT_INSTR_ENC["encode_gen_*.h"]
        OUT_NAMES["opcode_names.h"]
    end
    
    READ_OPND --> BUILD_OPND_TABLE
    READ_PATTERNS --> BUILD_PATTERN_TABLE
    BUILD_OPND_TABLE --> CHECK_COVERAGE
    BUILD_PATTERN_TABLE --> CHECK_OVERLAP
    CHECK_COVERAGE --> CHECK_DEPENDENCIES
    CHECK_OVERLAP --> CHECK_DEPENDENCIES
    
    CHECK_DEPENDENCIES --> GEN_DECODE_OPND
    CHECK_DEPENDENCIES --> GEN_ENCODE_OPND
    CHECK_DEPENDENCIES --> GEN_DECODE_INSTR
    CHECK_DEPENDENCIES --> GEN_ENCODE_INSTR
    CHECK_DEPENDENCIES --> GEN_NAMES
    
    GEN_DECODE_OPND --> OUT_OPND_DEC
    GEN_ENCODE_OPND --> OUT_OPND_ENC
    GEN_DECODE_INSTR --> OUT_INSTR_DEC
    GEN_ENCODE_INSTR --> OUT_INSTR_ENC
    GEN_NAMES --> OUT_NAMES
```

### Generated Function Patterns

**Instruction Decoder Set:**
The script generates `decode_opnds*` functions that call individual operand decoders and set the instruction opcode and operands [core/ir/aarch64/codec.py:139-174]().

Sources: [core/ir/aarch64/codec.py:34-174]()

## Encoding and Decoding in codec.c

The `codec.c` file implements high-level encoding and decoding using generated functions. It contains the per-operand-type decode/encode functions next to each other to facilitate inlining [core/ir/aarch64/codec.c:34-39]().

### Key Functions in codec.c

| Function | Purpose |
|----------|---------|
| `decode_bitmask()` | Decode immediate argument of bitwise operations [core/ir/aarch64/codec.c:77-108]() |
| `encode_bitmask()` | Encode immediate argument of bitwise operations [core/ir/aarch64/codec.c:113-161]() |
| `extract_int()` | Extract signed integer from subfield of word [core/ir/aarch64/codec.c:164-169]() |
| `extract_uint()` | Extract unsigned integer from subfield of word [core/ir/aarch64/codec.c:172-177]() |
| `highest_bit_set()` | Find the highest bit set in subfield [core/ir/aarch64/codec.c:180-190]() |
| `lowest_bit_set()` | Find the lowest bit set in subfield [core/ir/aarch64/codec.c:193-203]() |
| `get_reg_offset()` | Map vector registers to their size offsets (QUAD, DOUBLE, etc.) [core/ir/aarch64/codec.c:206-220]() |

**Diagram: Instruction Decoding Flow**

```mermaid
graph TB
    START["decode_common(dcontext, pc, instr)"]
    READ["Read 32-bit encoding<br/>from pc address"]
    
    TRY_SVE2["decode_sve2(enc, instr)<br/>Try SVE2 patterns"]
    TRY_SVE["decode_sve(enc, instr)<br/>Try SVE patterns"]
    TRY_V82["decode_v82(enc, instr)<br/>Try v8.2 patterns"]
    TRY_V80["decode_v80(enc, instr)<br/>Try v8.0 patterns"]
    
    MATCH["Pattern matched<br/>in lookup table"]
    DECODE_OPNDS["decode_opnds*(enc, dcontext, pc, instr, opcode)<br/>Decode operands"]
    BUILD_INSTR["instr_set_opcode(instr, opcode)<br/>Add decoded operands"]
    
    INVALID["Set opcode to OP_INVALID"]
    SUCCESS["Return decoded instr_t"]
    
    START --> READ
    READ --> TRY_SVE2
    TRY_SVE2 -->|"No match"| TRY_SVE
    TRY_SVE -->|"No match"| TRY_V82
    TRY_V82 -->|"No match"| TRY_V80
    TRY_V80 -->|"No match"| INVALID
    
    TRY_SVE2 -->|"Matched"| MATCH
    TRY_SVE -->|"Matched"| MATCH
    TRY_V82 -->|"Matched"| MATCH
    TRY_V80 -->|"Matched"| MATCH
    
    MATCH --> DECODE_OPNDS
    DECODE_OPNDS -->|"Success"| BUILD_INSTR
    DECODE_OPNDS -->|"Failed"| INVALID
    BUILD_INSTR --> SUCCESS
    INVALID --> SUCCESS
```

Sources: [core/ir/aarch64/codec.c:34-220](), [core/ir/aarch64/codec.py:139-174]()

## Special Encoding Cases

### Bitmask Immediates

AArch64 logical instructions use a special immediate encoding. The `decode_bitmask` function handles the N, immr, and imms fields to reconstruct the bitmask [core/ir/aarch64/codec.c:77-108]().

### Tag Granule Scaling

The codec handles Memory Tagging Extension (MTE) granule scaling using a fixed log2 tag granule value of 4 [core/ir/aarch64/codec.c:65-65]().

### Memory Operation Indexing

Memory operations support different indexing modes:
- `MEM_OP_INDEX_POST` (1) [core/ir/aarch64/codec.c:69-69]()
- `MEM_OP_INDEX_NONE` (2) [core/ir/aarch64/codec.c:70-70]()
- `MEM_OP_INDEX_PRE` (3) [core/ir/aarch64/codec.c:71-71]()

Sources: [core/ir/aarch64/codec.c:65-161]()

## SVE and SVE2 Support

The Scalable Vector Extension introduces new register types and predicated execution.

### SVE Operand Types

```
# SVE Z registers
---------------------------xxxxx  z0         # Z register [core/ir/aarch64/opnd_defs.txt:108-108]()
---------------------------xxxxx  z_b_0      # Z register with byte elements [core/ir/aarch64/opnd_defs.txt:109-109]()

# SVE P registers
----------------------------xxxx  p0         # P register [core/ir/aarch64/opnd_defs.txt:85-85]()
-----------------------xxxx-----  p5         # P register at bit 5 [core/ir/aarch64/opnd_defs.txt:124-124]()
```

The `gov` flag in operand sets indicates governing predication, which triggers `instr_set_has_register_predication(instr)` and marks the operand with `DR_OPND_IS_GOVERNING` [core/ir/aarch64/codec.py:162-166]().

### SVE2 Extensions

SVE2 instructions like `AESD` and `ADCLB` are defined in `codec_sve2.txt`.

Sources: [core/ir/aarch64/codec_sve.txt:43-96](), [core/ir/aarch64/opnd_defs.txt:85-113](), [core/ir/aarch64/codec.py:162-166]()

## INSTR_CREATE Macros

The `instr_create_api.h` header provides convenience macros for programmatic instruction creation.

### Platform-Independent Macros

```c
// Load from memory
#define XINST_CREATE_load(dc, r, m) ... [core/ir/aarch64/instr_create_api.h:152-163]()

// Store to memory
#define XINST_CREATE_store(dc, m, r) ... [core/ir/aarch64/instr_create_api.h:182-193]()
```

### AArch64-Specific Macros

```c
// Create a zero register operand (WZR or XZR)
#define OPND_CREATE_ZR(reg) \
    opnd_create_reg(opnd_get_size(reg) == OPSZ_4 ? DR_REG_WZR : DR_REG_XZR) [core/ir/aarch64/instr_create_api.h:111-112]()

// Create shift operands
#define OPND_CREATE_LSL() opnd_add_flags(OPND_CREATE_INT(DR_SHIFT_LSL), DR_OPND_IS_SHIFT) [core/ir/aarch64/instr_create_api.h:118-118]()
```

Sources: [core/ir/aarch64/instr_create_api.h:38-193]()

## Vector Element Width Operands

Vector instructions use an additional immediate operand to specify element width.

### Element Width Constants

```c
#define VECTOR_ELEM_WIDTH_BYTE 0   [core/ir/aarch64/instr_create_api.h:42-42]()
#define VECTOR_ELEM_WIDTH_HALF 1   [core/ir/aarch64/instr_create_api.h:48-48]()
#define VECTOR_ELEM_WIDTH_SINGLE 2 [core/ir/aarch64/instr_create_api.h:54-54]()
#define VECTOR_ELEM_WIDTH_DOUBLE 3 [core/ir/aarch64/instr_create_api.h:60-60]()
```

Sources: [core/ir/aarch64/instr_create_api.h:42-90]()

## Test Infrastructure

### Test File Format

Test data files like `dis-a64.txt` contain colon-separated fields:
1. Hex encoding [suite/tests/api/dis-a64.txt:38-39]()
2. Disassembly (unused by testing) [suite/tests/api/dis-a64.txt:41-42]()
3. Optional expected re-encoding [suite/tests/api/dis-a64.txt:44-47]()
4. Expected DynamoRIO disassembly [suite/tests/api/dis-a64.txt:49-51]()

### API Test Macros

The `ir_aarch64.h` header defines macros for running instruction tests:
- `TEST_INSTR(instruction_name)`: Defines a test function [suite/tests/api/ir_aarch64.h:50-51]()
- `TEST_LOOP(opcode, create_name, number, expected, args...)`: Iterates through test cases [suite/tests/api/ir_aarch64.h:67-73]()
- `EXPECT_DISASSEMBLY(disass_strings...)`: Validates the disassembly output [suite/tests/api/ir_aarch64.h:124-130]()

Sources: [suite/tests/api/dis-a64.txt:31-52](), [suite/tests/api/ir_aarch64.h:50-130](), [suite/tests/api/ir_aarch64_sve.c:51-93]()

## Build Integration

The `codec.py` script is automatically run by CMake whenever `opnd_defs.txt` or any `codec_*.txt` file changes [core/ir/aarch64/codec.py:44-46]().

Sources: [core/ir/aarch64/codec.py:34-46](), [make/CMake_aarch64_gen_codec.cmake:20-80]()

---

# Page: Code Mangling and Clean Calls

# Code Mangling and Clean Calls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/arch/aarch64/aarch64.asm](core/arch/aarch64/aarch64.asm)
- [core/arch/aarch64/asm_offsetsx.h](core/arch/aarch64/asm_offsetsx.h)
- [core/arch/aarch64/clean_call_opt.c](core/arch/aarch64/clean_call_opt.c)
- [core/arch/aarch64/emit_utils.c](core/arch/aarch64/emit_utils.c)
- [core/arch/aarch64/mangle_aarch64.h](core/arch/aarch64/mangle_aarch64.h)
- [core/arch/aarchxx/mangle.c](core/arch/aarchxx/mangle.c)
- [core/arch/arch.c](core/arch/arch.c)
- [core/arch/arch.h](core/arch/arch.h)
- [core/arch/arch_exports.h](core/arch/arch_exports.h)
- [core/arch/arm/arm.asm](core/arch/arm/arm.asm)
- [core/arch/arm/asm_offsetsx.h](core/arch/arm/asm_offsetsx.h)
- [core/arch/arm/clean_call_opt.c](core/arch/arm/clean_call_opt.c)
- [core/arch/arm/emit_utils.c](core/arch/arm/emit_utils.c)
- [core/arch/asm_defines.asm](core/arch/asm_defines.asm)
- [core/arch/asm_offsets.c](core/arch/asm_offsets.c)
- [core/arch/asm_offsets.h](core/arch/asm_offsets.h)
- [core/arch/clean_call_opt_shared.c](core/arch/clean_call_opt_shared.c)
- [core/arch/emit_utils_shared.c](core/arch/emit_utils_shared.c)
- [core/arch/interp.c](core/arch/interp.c)
- [core/arch/mangle_shared.c](core/arch/mangle_shared.c)
- [core/arch/riscv64/riscv64.asm](core/arch/riscv64/riscv64.asm)
- [core/arch/x86/clean_call_opt.c](core/arch/x86/clean_call_opt.c)
- [core/arch/x86/emit_utils.c](core/arch/x86/emit_utils.c)
- [core/arch/x86/mangle.c](core/arch/x86/mangle.c)
- [core/arch/x86/x86.asm](core/arch/x86/x86.asm)
- [core/drlibc/drlibc_notdr_saferead.c](core/drlibc/drlibc_notdr_saferead.c)
- [core/drlibc/drlibc_xarch.asm](core/drlibc/drlibc_xarch.asm)
- [core/lib/instrument.c](core/lib/instrument.c)
- [core/lib/instrument.h](core/lib/instrument.h)
- [core/translate.c](core/translate.c)
- [suite/tests/client-interface/cleancall-opt-1.c](suite/tests/client-interface/cleancall-opt-1.c)
- [suite/tests/client-interface/cleancall-opt-1.dll.c](suite/tests/client-interface/cleancall-opt-1.dll.c)
- [suite/tests/client-interface/cleancall-opt-shared.h](suite/tests/client-interface/cleancall-opt-shared.h)
- [suite/tests/client-interface/inline.c](suite/tests/client-interface/inline.c)
- [suite/tests/client-interface/inline.dll.c](suite/tests/client-interface/inline.dll.c)
- [suite/tests/client-interface/inline.template](suite/tests/client-interface/inline.template)
- [suite/tests/common/nzcv.c](suite/tests/common/nzcv.c)
- [suite/tests/common/nzcv.expect](suite/tests/common/nzcv.expect)

</details>



## Purpose and Scope

This document describes DynamoRIO's code mangling system and clean call mechanism. **Code mangling** is the process of transforming application instructions so they execute correctly within DynamoRIO's code cache, handling control flow redirection, register conflicts, and context preservation. **Clean calls** are a mechanism that allows instrumentation code to call arbitrary functions with full register state preservation and stack switching.

For information about the instruction representation used during mangling, see [Instruction Representation (IR)](3.2.1). For broader instrumentation framework concepts, see [Client API and Event Model](3.1).

## Code Mangling Overview

Code mangling transforms application instructions to execute correctly in the code cache. The mangling process handles several critical operations:

- **Control Transfer Instructions (CTIs)**: Branches, calls, and returns must be redirected to code cache addresses or exit stubs.
- **Register Conflicts**: Application code may use registers that DynamoRIO reserves (e.g., stolen register on ARM/AArch64).
- **Memory References**: Some memory operations require special handling for transparency (e.g., rip-relative addressing on x64).
- **System Calls**: System call instructions must be intercepted and processed via routines like `emit_syscall_routines` [core/arch/arch.c:104-105]().
- **Self-Modifying Code**: Requires sandboxing and special handling to maintain cache consistency [core/arch/emit_utils_shared.c:43-45]().

### Mangling Flow and Code Entities

```mermaid
graph TB
    subgraph "Mangling Pipeline"
        APP_CODE["Application Instructions"]
        DECODE["Decode: decode_next_pc()"]
        MANGLE["Mangle: mangle_trace() / mangle_arch()"]
        ENCODE["Encode: instr_encode()"]
        
        APP_CODE --> DECODE
        DECODE --> MANGLE
        MANGLE --> ENCODE
    end
    
    subgraph "Mangling Logic"
        direction TB
        MANGLE_SHARED["mangle_shared.c"]
        MANGLE_X86["x86/mangle.c"]
        MANGLE_ARM["aarchxx/mangle.c"]
        
        MANGLE --> MANGLE_SHARED
        MANGLE_SHARED --> MANGLE_X86
        MANGLE_SHARED --> MANGLE_ARM
    end
    
    subgraph "Exit Mechanisms"
        DIRECT_EXIT["Direct Exit Stub: STUB_DIRECT_SIZE"]
        INDIRECT_EXIT["Indirect Exit Stub: STUB_INDIRECT_SIZE"]
        FCACHE_RETURN["fcache_return routine"]
        
        MANGLE_SHARED --> DIRECT_EXIT
        MANGLE_SHARED --> INDIRECT_EXIT
        DIRECT_EXIT --> FCACHE_RETURN
        INDIRECT_EXIT --> FCACHE_RETURN
    end
```
Sources: [core/arch/interp.c:97-98](), [core/arch/mangle_shared.c:40-42](), [core/arch/emit_utils_shared.c:121-144]()

## Clean Call Mechanism

Clean calls enable instrumentation code to call arbitrary functions while preserving complete application state. The mechanism performs context switching between application and DynamoRIO execution contexts.

### Core Components

```mermaid
graph LR
    subgraph "Clean Call Sequence"
        APP_STATE["Application Execution"]
        PREPARE["prepare_for_clean_call()"]
        CALL["Instrumentation Function"]
        CLEANUP["cleanup_after_clean_call()"]
        
        APP_STATE --> PREPARE
        PREPARE --> CALL
        CALL --> CLEANUP
        CLEANUP --> APP_STATE
    end
    
    subgraph "State Management"
        TLS_SPILL["spill_state_t (TLS slots)"]
        DSTACK["dcontext_t.dstack"]
        MCONTEXT["priv_mcontext_t on Stack"]
        
        PREPARE --> TLS_SPILL
        PREPARE --> DSTACK
        PREPARE --> MCONTEXT
    end
```

The key functions are:
- **`prepare_for_clean_call()`** at [core/arch/mangle_shared.c:193-346]() - Saves application state.
- **`cleanup_after_clean_call()`** at [core/arch/mangle_shared.c:348-445]() - Restores application state.

Sources: [core/arch/mangle_shared.c:59-445](), [core/arch/arch_exports.h:81-83]()

### Context Switching Process

The `prepare_for_clean_call()` function performs these operations in sequence:

1. **Stack Switch**: Saves application XSP and loads DynamoRIO stack pointer from `dstack_OFFSET` [core/arch/mangle_shared.c:92-94]().
2. **Register Save**: Pushes registers in `priv_mcontext_t` order. On x86, this uses `insert_push_all_registers` [core/arch/x86/mangle.c:141-145]().
3. **SIMD Register Save**: Conditionally saves SIMD registers if `clean_call_needs_simd()` returns true [core/arch/mangle_shared.c:133-139]().
4. **Stack Alignment**: Ensures ABI-required stack alignment via `get_ABI_stack_alignment()` [core/arch/mangle_shared.c:66-67]().
5. **Flag Clearing**: Clears flags for the callee via `insert_clear_eflags()` [core/arch/x86/mangle.c:113-129]().

Sources: [core/arch/mangle_shared.c:193-346](), [core/arch/x86/mangle.c:141-232]()

### Register Preservation Strategy

DynamoRIO uses different strategies per architecture to preserve registers:

| Architecture | GPR Save Mechanism | SIMD Save |
|--------------|-------------------|-----------|
| **x86-32** | `pusha` [core/arch/x86/mangle.c:156-158]() | `movups/vmovdqu` |
| **x86-64** | Individual `push` [core/arch/x86/mangle.c:153-155]() | `movdqu/vmovdqu` |
| **AArch64** | `stp` pairs [core/arch/aarchxx/mangle.c:147-150]() | `stp` (V regs) |
| **ARM** | `stm` or `str` [core/arch/arm/emit_utils.c:119-121]() | `vstr` |

On x86, preservation of SIMD registers (XMM/YMM/ZMM) is conditional. AVX-512 support is tracked via `d_r_avx512_code_in_use` [core/arch/arch.c:93-94]().

Sources: [core/arch/mangle_shared.c:133-139](), [core/arch/x86/mangle.c:141-290](), [core/arch/aarchxx/mangle.c:112-288]()

## Key Data Structures

### clean_call_info_t

The `clean_call_info_t` structure controls clean call optimization:

| Field | Purpose |
|-------|---------|
| `num_simd_skip` | Number of SIMD registers to skip saving [core/arch/mangle_shared.c:136-137]() |
| `num_regs_skip` | Number of GPRs to skip saving [core/arch/mangle_shared.c:158-159]() |
| `skip_save_flags` | Whether to skip saving EFLAGS/NZCV [core/arch/mangle_shared.c:154-155]() |
| `preserve_mcontext` | Whether full mcontext preservation is needed [core/arch/mangle_shared.c:135]() |

Sources: [core/arch/mangle_shared.c:59-160](), [core/arch/arch_exports.h:81-83]()

### spill_state_t

The `spill_state_t` structure defines TLS slots for register spilling:

```mermaid
classDiagram
    class spill_state_t {
        +reg_t xax / r0
        +reg_t xbx / r1
        +reg_t xcx / r2
        +reg_t xdx / r3
        +reg_t r4 / r5 (AArchXX/RISCV)
        +reg_t reg_stolen
        +dcontext_t dcontext
    }
    class local_state_t {
        +spill_state_t spill
    }
    class local_state_extended_t {
        +spill_state_t spill
        +table_stat_state_t stats
    }
    local_state_t --|> spill_state_t
    local_state_extended_t --|> spill_state_t
```
Sources: [core/arch/arch_exports.h:150-209]()

## Architecture-Specific Implementations

### ARM/AArch64 and Stolen Register Handling

ARM and AArch64 architectures reserve a "stolen register" (e.g., `r10` on ARM) for TLS access [core/arch/arm/emit_utils.c:60-61](). 
- Mangling must ensure application uses of the stolen register are redirected to a TLS slot: `TLS_REG_STOLEN_SLOT` [core/arch/arch.c:119-121]().
- AArch64 utilizes `stp` (Store Pair) for saving registers during clean calls [core/arch/aarchxx/mangle.c:147-150]().
- SVE (Scalable Vector Extension) registers are saved using `STR` with vector length multipliers [core/arch/aarchxx/mangle.c:78-80]().

Sources: [core/arch/arch.c:108-121](), [core/arch/aarchxx/mangle.c:75-150](), [core/arch/arm/emit_utils.c:114-131]()

### Indirect Branch Lookup (IBL) Routines

IBL routines are generated code used to perform fast hashtable lookups for indirect branches in the cache.
- Branch types include `IBL_RETURN`, `IBL_INDCALL`, and `IBL_INDJMP` [core/arch/arch_exports.h:84-96]().
- Lookups use `lookup_table_access_t` which contains the `hash_mask` and `lookuptable` pointer [core/arch/arch_exports.h:114-117]().
- These routines are emitted via `emit_ibl_routines()` [core/arch/arch.c:98-101]().

Sources: [core/arch/arch_exports.h:84-137](), [core/arch/arch.c:98-101]()

## System Call Interception

System calls are mangled to redirect execution to DynamoRIO's syscall handling routines.
- Methods include `SYSCALL_METHOD_SYSENTER`, `SYSCALL_METHOD_INT`, and others [core/arch/arch.c:82-83]().
- The `do_syscall` routine in `generated_code_t` is the target for mangled syscall instructions [core/arch/arch.c:170-171]().
- On Windows, routines like `shared_syscall` and `unlinked_shared_syscall` are used [core/arch/arch.c:158-161]().

Sources: [core/arch/arch.c:82-105](), [core/arch/arch.c:158-171]()

## Fault Translation

When a fault occurs in the code cache, DynamoRIO must translate the cache PC back to an application PC.
- `translate_walk_t` tracks the state of the translation process [core/translate.c:74-102]().
- It accounts for `xsp_adjust` caused by mangling-inserted pushes/pops [core/translate.c:91]().
- It tracks register spills via `reg_spill_offs` to restore application state [core/translate.c:85]().

Sources: [core/translate.c:59-102](), [core/translate.c:117-141]()

---

# Page: DrMemtrace: Memory Tracing and Cache Simulation

# DrMemtrace: Memory Tracing and Cache Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/drcachesim/CMakeLists.txt](clients/drcachesim/CMakeLists.txt)
- [clients/drcachesim/analysis_tool.h](clients/drcachesim/analysis_tool.h)
- [clients/drcachesim/analyzer.cpp](clients/drcachesim/analyzer.cpp)
- [clients/drcachesim/analyzer.h](clients/drcachesim/analyzer.h)
- [clients/drcachesim/analyzer_multi.cpp](clients/drcachesim/analyzer_multi.cpp)
- [clients/drcachesim/common/options.cpp](clients/drcachesim/common/options.cpp)
- [clients/drcachesim/common/options.h](clients/drcachesim/common/options.h)
- [clients/drcachesim/common/utils.h](clients/drcachesim/common/utils.h)
- [clients/drcachesim/docs/drcachesim.dox.in](clients/drcachesim/docs/drcachesim.dox.in)
- [clients/drcachesim/launcher.cpp](clients/drcachesim/launcher.cpp)
- [clients/drcachesim/tests/trace_interval_analysis_unit_tests.cpp](clients/drcachesim/tests/trace_interval_analysis_unit_tests.cpp)

</details>



DrMemtrace is a comprehensive memory tracing and analysis framework within DynamoRIO. It enables detailed collection of instruction and memory access traces from multi-threaded, multi-process applications and feeds them to extensible analysis tools. The system supports both online tracing (via IPC pipes) and offline tracing (storing to disk for post-mortem analysis).

## System Architecture

DrMemtrace is divided into two primary stages: trace generation (the tracer) and trace analysis (the analyzer). The tracer is a DynamoRIO client that instruments the application, while the analyzer is a standalone framework that drives various tools like cache simulators or reuse distance calculators.

```mermaid
graph TD
    subgraph "Tracer (DynamoRIO Client)"
        A["Application"] -- "Instrumentation" --> B["instru_t Hierarchy"]
        B -- "Trace Buffers" --> C["Buffer Management"]
    end

    subgraph "Communication Layer"
        C -- "Online (IPC)" --> D["ipc_reader_t"]
        C -- "Offline (Files)" --> E["Raw Trace Files"]
    end

    subgraph "Post-Processing (Offline only)"
        E --> F["raw2trace_t Engine"]
        F --> G["Processed Trace Files"]
    end

    subgraph "Analysis Framework"
        D --> H["scheduler_tmpl_t"]
        G --> H
        H -- "memref_t stream" --> I["analyzer_multi_t"]
        I -- "process_memref()" --> J["analysis_tool_tmpl_t"]
    end

    subgraph "Analysis Tools"
        J --> K["cache_simulator_t"]
        J --> L["tlb_simulator_t"]
        J --> M["reuse_distance_t"]
        J --> N["opcode_mix_t"]
    end
```

Sources: [clients/drcachesim/docs/drcachesim.dox.in:78-89](), [clients/drcachesim/analyzer_multi.h:45-55](), [clients/drcachesim/tracer/instru.h:37-55]()

## Trace Generation and Instrumentation

The tracer component (typically `drmemtrace.dll` or `.so`) uses DynamoRIO's instrumentation API to insert code into the application's basic blocks. It manages per-thread buffers to store memory references and instruction fetches.

*   **Online Mode**: Traces are streamed over a named pipe (configured via `op_ipc_name` [clients/drcachesim/common/options.cpp:62-71]()) to a simulator process.
*   **Offline Mode**: Traces are written to thread-specific files in a directory (configured via `op_outdir` [clients/drcachesim/common/options.cpp:72-77]()) for later analysis.
*   **Instrumentation**: The `instru_t` class hierarchy defines how memory references are recorded for different architectures and modes (e.g., online vs offline).

For details, see [Trace Generation and Instrumentation](#4.1).

Sources: [clients/drcachesim/tracer/tracer.cpp:34-38](), [clients/drcachesim/common/options.cpp:56-60](), [clients/drcachesim/tracer/instru.h:37-55]()

## Raw Trace Post-Processing

In offline mode, the tracer produces "raw" traces to minimize instrumentation overhead. These raw traces must be converted into a structured format before analysis.

*   **`raw2trace_t`**: The engine responsible for converting raw data into a sequence of `memref_t` or `trace_entry_t` records [clients/drcachesim/tracer/raw2trace.h:470-500]().
*   **Instruction Decoding**: The converter uses a decoder to fill in implicit information (like instruction encodings and sizes) that was not stored in the raw trace to save space.
*   **Module Mapping**: It maps instruction addresses back to their original modules using `module_mapper_t` and `modules.log`.

For details, see [Raw Trace Post-Processing](#4.2).

Sources: [clients/drcachesim/tracer/raw2trace.cpp:33-35](), [clients/drcachesim/analyzer_multi.cpp:41-42](), [clients/drcachesim/docs/drcachesim.dox.in:113-141]()

## Trace Scheduling System

The `scheduler_tmpl_t` is the core component that manages how trace data is presented to analysis tools. It handles the complexities of multi-threaded traces and multi-core simulation.

*   **Scheduling Strategies**: Supports replaying the trace as it was recorded or dynamically scheduling software threads onto a fixed number of simulated cores (`-cores` option [clients/drcachesim/common/options.h:107-107]()).
*   **Core-Sharded Mode**: Allows parallel analysis where each simulated core is processed by a separate worker thread.
*   **Work Stealing**: Implements mechanisms to balance the load across worker threads during analysis.

For details, see [Trace Scheduling System](#4.3).

Sources: [clients/drcachesim/scheduler.h:55-100](), [clients/drcachesim/analyzer.h:136-136](), [clients/drcachesim/common/options.cpp:120-128]()

## Analysis Tools and Framework

The `analyzer_multi_t` class acts as the top-level driver for analysis. It consumes the trace stream and dispatches records to one or more tools that implement the `analysis_tool_tmpl_t` interface.

### Analysis Tools Overview

| Tool Name | Class / Create Function | Purpose |
| :--- | :--- | :--- |
| `cache_simulator` | `cache_simulator_create()` | Models CPU cache hierarchy (L1, L2, LL) |
| `TLB_simulator` | `tlb_simulator_create()` | Models Translation Lookaside Buffers |
| `reuse_distance` | `drmemtrace_reuse_distance` | Measures temporal locality of memory accesses |
| `histogram` | `drmemtrace_histogram` | Provides frequency counts of memory addresses |
| `opcode_mix` | `drmemtrace_opcode_mix` | Breaks down the distribution of instruction opcodes |
| `view` | `drmemtrace_view` | Human-readable visualization of the trace |

Sources: [clients/drcachesim/analyzer_multi.cpp:56-69](), [clients/drcachesim/CMakeLists.txt:165-176](), [clients/drcachesim/common/options.h:39-55]()

### Framework Features
*   **Interval Analysis**: Supports taking snapshots of tool state at regular instruction or time intervals for time-series analysis [clients/drcachesim/analyzer.h:125-127]().
*   **Invariant Checker**: A specialized tool used to verify that traces do not violate architectural or framework-specific invariants [clients/drcachesim/analyzer_multi.cpp:135-182]().

For details, see [Analysis Tools and Framework](#4.4).

Sources: [clients/drcachesim/analysis_tool.h:111-155](), [clients/drcachesim/analyzer.cpp:33-50](), [clients/drcachesim/tests/trace_interval_analysis_unit_tests.cpp:33-43]()

---

# Page: Trace Generation and Instrumentation

# Trace Generation and Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/drcachesim/common/memref.h](clients/drcachesim/common/memref.h)
- [clients/drcachesim/common/named_pipe.h](clients/drcachesim/common/named_pipe.h)
- [clients/drcachesim/common/named_pipe_unix.cpp](clients/drcachesim/common/named_pipe_unix.cpp)
- [clients/drcachesim/common/named_pipe_win.cpp](clients/drcachesim/common/named_pipe_win.cpp)
- [clients/drcachesim/common/trace_entry.h](clients/drcachesim/common/trace_entry.h)
- [clients/drcachesim/tests/allasm_instcount.asm](clients/drcachesim/tests/allasm_instcount.asm)
- [clients/drcachesim/tests/burst_malloc.cpp](clients/drcachesim/tests/burst_malloc.cpp)
- [clients/drcachesim/tests/invariant_checker_test.cpp](clients/drcachesim/tests/invariant_checker_test.cpp)
- [clients/drcachesim/tests/memref_gen.h](clients/drcachesim/tests/memref_gen.h)
- [clients/drcachesim/tests/offline-allasm-instcount.templatex](clients/drcachesim/tests/offline-allasm-instcount.templatex)
- [clients/drcachesim/tests/offline-burst_malloc.templatex](clients/drcachesim/tests/offline-burst_malloc.templatex)
- [clients/drcachesim/tests/offline-collect-syscall-records.templatex](clients/drcachesim/tests/offline-collect-syscall-records.templatex)
- [clients/drcachesim/tests/offline-windows-memdump.templatex](clients/drcachesim/tests/offline-windows-memdump.templatex)
- [clients/drcachesim/tests/phys-threads.templatex](clients/drcachesim/tests/phys-threads.templatex)
- [clients/drcachesim/tests/raw2trace_unit_tests.cpp](clients/drcachesim/tests/raw2trace_unit_tests.cpp)
- [clients/drcachesim/tools/invariant_checker.cpp](clients/drcachesim/tools/invariant_checker.cpp)
- [clients/drcachesim/tools/invariant_checker.h](clients/drcachesim/tools/invariant_checker.h)
- [clients/drcachesim/tracer/func_trace.cpp](clients/drcachesim/tracer/func_trace.cpp)
- [clients/drcachesim/tracer/func_trace.h](clients/drcachesim/tracer/func_trace.h)
- [clients/drcachesim/tracer/instr_counter.cpp](clients/drcachesim/tracer/instr_counter.cpp)
- [clients/drcachesim/tracer/instr_counter.h](clients/drcachesim/tracer/instr_counter.h)
- [clients/drcachesim/tracer/instru.cpp](clients/drcachesim/tracer/instru.cpp)
- [clients/drcachesim/tracer/instru.h](clients/drcachesim/tracer/instru.h)
- [clients/drcachesim/tracer/instru_offline.cpp](clients/drcachesim/tracer/instru_offline.cpp)
- [clients/drcachesim/tracer/instru_online.cpp](clients/drcachesim/tracer/instru_online.cpp)
- [clients/drcachesim/tracer/output.cpp](clients/drcachesim/tracer/output.cpp)
- [clients/drcachesim/tracer/output.h](clients/drcachesim/tracer/output.h)
- [clients/drcachesim/tracer/physaddr.cpp](clients/drcachesim/tracer/physaddr.cpp)
- [clients/drcachesim/tracer/physaddr.h](clients/drcachesim/tracer/physaddr.h)
- [clients/drcachesim/tracer/raw2trace.cpp](clients/drcachesim/tracer/raw2trace.cpp)
- [clients/drcachesim/tracer/raw2trace.h](clients/drcachesim/tracer/raw2trace.h)
- [clients/drcachesim/tracer/tracer.cpp](clients/drcachesim/tracer/tracer.cpp)
- [clients/drcachesim/tracer/tracer.h](clients/drcachesim/tracer/tracer.h)

</details>



## Purpose and Scope

This document describes the trace generation and instrumentation components of DynamoRIO's `drmemtrace` system. The tracer client captures and records memory access information from applications running under DynamoRIO instrumentation. It operates in either online mode (streaming trace data to an analyzer via a pipe) or offline mode (writing trace data to files for later analysis). This document focuses on the instrumentation mechanisms, the `instru_t` class hierarchy, trace buffer management, and the overall trace generation architecture. For information about trace post-processing, see page 4.2; for trace analysis tools, see page 4.4.

## Architecture Overview

The tracer client efficiently captures memory accesses with minimal overhead through a layered instrumentation architecture centered around the `instru_t` class hierarchy.

Tracer Client High-Level Architecture

```mermaid
flowchart TB
    App["Target Application"]
    DR["DynamoRIO Core"]
    TracerMain["tracer.cpp<br/>drmemtrace_client_main()"]
    
    subgraph "Instrumentation Layer"
        Instru["instru_t<br/>Abstract Base"]
        InstOffline["offline_instru_t"]
        InstOnline["online_instru_t"]
    end
    
    subgraph "Event Handlers"
        BBAnalysis["event_bb_analysis()"]
        AppInstr["event_app_instruction()"]
        BBSetup["event_bb_setup()"]
    end
    
    subgraph "Buffer Management"
        PerThread["per_thread_t<br/>TLS data"]
        BufPtr["BUF_PTR(seg_base)"]
        CleanCall["clean_call()"]
    end
    
    subgraph "Output"
        Offline["offline_file_output()"]
        Online["ipc_pipe.write()"]
    end
    
    App --> DR
    DR --> TracerMain
    TracerMain --> InstOffline
    TracerMain --> InstOnline
    InstOffline -.implements.-> Instru
    InstOnline -.implements.-> Instru
    
    TracerMain --> BBAnalysis
    TracerMain --> AppInstr
    TracerMain --> BBSetup
    
    BBAnalysis --> Instru
    AppInstr --> Instru
    
    Instru --> PerThread
    PerThread --> BufPtr
    BufPtr --> CleanCall
    
    CleanCall --> Offline
    CleanCall --> Online
```

Sources: [clients/drcachesim/tracer/tracer.cpp:34-98](), [clients/drcachesim/tracer/instru.cpp](), [clients/drcachesim/tracer/instru_offline.cpp:33-54](), [clients/drcachesim/tracer/instru_online.cpp:33-50]()

### Key Components

The tracer client is structured around several key abstractions:

1. **`tracer.cpp`**: Main entry point (`drmemtrace_client_main()`) and event orchestration. [clients/drcachesim/tracer/tracer.cpp:92-96]()
2. **`instru_t` hierarchy**: Abstract instrumentation interface with `offline_instru_t` and `online_instru_t` implementations. [clients/drcachesim/tracer/instru.h:179-195]()
3. **`per_thread_t`**: Thread-local storage structure containing trace buffers and metadata. [clients/drcachesim/tracer/tracer.h:120-170]()
4. **Event handlers**: DynamoRIO callbacks for basic block analysis, instruction instrumentation, and syscall handling. [clients/drcachesim/tracer/tracer.cpp:470-509]()
5. **Buffer management**: Thread-local trace buffers with redzone overflow detection. [clients/drcachesim/tracer/tracer.cpp:125-133]()
6. **Output layer**: File-based output for offline mode, IPC pipe for online mode. [clients/drcachesim/tracer/output.cpp:34-59]()
7. **`drbbdup` integration**: Dynamic mode switching for filtering and windowing. [clients/drcachesim/tracer/tracer.cpp:52-57]()

## The instru_t Hierarchy

The `instru_t` class hierarchy provides an abstraction for generating trace entries. The base `instru_t` class defines the interface, while `offline_instru_t` and `online_instru_t` provide mode-specific implementations.

instru_t Class Hierarchy

```mermaid
classDiagram
    class instru_t {
        <<abstract>>
        +append_pid()
        +append_tid()
        +append_thread_exit()
        +append_timestamp(byte* buf) size_t
        +append_marker(byte* buf, type, value) size_t
        +append_unit_header(byte* buf, tid) size_t
        +instrument_instr(instr_t*) int
        +instrument_ibundle(instrlist_t*, instr_t**) int
        +instrument_memref(memref, instr_t*) int
        +get_sizeof_entry() size_t
        +set_frozen_timestamp()
        +get_timestamp() uint64
        +get_cpu_id() int
    }
    
    class offline_instru_t {
        +append_pid() size_t
        +append_tid() size_t
        +append_thread_exit() size_t
        +append_marker() size_t
        +append_iflush() size_t
        +instrument_instr() int
        +instrument_memref() int
        -write_delayed_branches()
    }
    
    class online_instru_t {
        +append_pid() size_t
        +append_tid() size_t
        +append_thread_exit() size_t
        +append_marker() size_t
        +instrument_instr() int
        +instrument_memref() int
        -uses memref_t format
    }
    
    class user_data_t {
        +app_pc last_app_pc
        +instr_t* strex
        +int num_delay_instrs
        +instr_t* delay_instrs[]
        +bool repstr
        +bool scatter_gather
        +void* instru_field
        +bool recorded_instr
        +int bb_instr_count
    }
    
    instru_t <|-- offline_instru_t : implements
    instru_t <|-- online_instru_t : implements
    instru_t --> user_data_t : uses for BB state
```

Sources: [clients/drcachesim/tracer/instru.h:179-240](), [clients/drcachesim/tracer/instru_offline.cpp:67-90](), [clients/drcachesim/tracer/instru_online.cpp:57-65](), [clients/drcachesim/tracer/tracer.cpp:139-151]()

### Mode Differences

**Offline mode** (`offline_instru_t`):
- Writes `offline_entry_t` structures to buffers. [clients/drcachesim/tracer/instru_offline.cpp:83-85]()
- Records instruction encodings and PC values for later decoding via `encoding_file_`. [clients/drcachesim/tracer/instru_offline.cpp:88-90]()
- Uses delayed branch handling for control flow reconstruction.
- Writes to per-thread files via `write_file_func_` callbacks. [clients/drcachesim/tracer/instru_offline.cpp:85-87]()

**Online mode** (`online_instru_t`):
- Writes `trace_entry_t` structures directly to buffers. [clients/drcachesim/tracer/instru_online.cpp:62-64]()
- Includes instruction encodings inline when `-instr_encodings` is specified.
- Simpler structure optimized for immediate consumption via IPC. [clients/drcachesim/tracer/tracer.cpp:154]()

Sources: [clients/drcachesim/tracer/instru_offline.cpp:67-133](), [clients/drcachesim/tracer/instru_online.cpp:57-65]()

### Client Initialization

The `drmemtrace_client_main()` function in `tracer.cpp` serves as the entry point. It:

1. Parses command-line options via `droption_parser_t`. [clients/drcachesim/tracer/tracer.cpp:107-110]()
2. Creates the appropriate `instru_t` instance (`offline_instru_t` or `online_instru_t`). [clients/drcachesim/tracer/tracer.cpp:157]()
3. Registers event callbacks with `drmgr`: `event_bb_analysis`, `event_app_instruction`. [clients/drcachesim/tracer/tracer.cpp:54-58]()
4. Initializes `drbbdup` for dynamic mode switching if needed. [clients/drcachesim/tracer/tracer.cpp:52]()
5. Sets up thread-local storage (TLS) via `drmgr_register_tls_field()`. [clients/drcachesim/tracer/tracer.cpp:173]()

Sources: [clients/drcachesim/tracer/tracer.cpp:92-96](), [clients/drcachesim/tracer/tracer.cpp:470-509]()

## Trace Buffer Management

The tracer uses thread-local storage (TLS) to maintain separate buffers for each thread, avoiding synchronization overhead.

Thread-Local Buffer Management

```mermaid
flowchart TD
    subgraph "TLS Structure per_thread_t"
        SegBase["seg_base<br/>(byte* current ptr)"]
        BufBase["buf_base<br/>(buffer start)"]
        RedZone["Redzone<br/>(overflow detection)"]
    end
    
    subgraph "Buffer Layout"
        Header["Header Slots<br/>buf_hdr_slots_size"]
        Entries["Trace Entries<br/>trace_buf_size"]
        RZ["Redzone<br/>redzone_size"]
        Header --> Entries
        Entries --> RZ
    end
    
    subgraph "Buffer Operations"
        InlineCode["Inline instrumentation<br/>writes entries"]
        Check["Check BUF_PTR<br/>against redzone"]
        Clean["clean_call()<br/>flush buffer"]
        Output["process_and_output_buffer()"]
    end
    
    SegBase -.points to.-> Entries
    BufBase -.points to.-> Header
    
    InlineCode --> SegBase
    SegBase --> Check
    Check -->|"Near redzone"| Clean
    Clean --> Output
    Output --> SegBase
```

Sources: [clients/drcachesim/tracer/tracer.cpp:119-133](), [clients/drcachesim/tracer/tracer.cpp:168-176](), [clients/drcachesim/tracer/tracer.h:120-170]()

### Buffer Structure Details

The `per_thread_t` structure (defined in `tracer.h`) contains:

| Field | Type | Purpose |
|-------|------|---------|
| `seg_base` | `byte*` | Current write position in buffer, stored in TLS. |
| `buf_base` | `byte*` | Start of the buffer allocation. |
| `file` | `file_t` | Output file handle (offline mode). |
| `num_refs` | `uint64` | Count of references written. |

**Buffer sizing**:
- `trace_buf_size`: The buffer size for holding trace entries. [clients/drcachesim/tracer/tracer.cpp:127]()
- `redzone_size`: Allocated right after the trace buffer to detect when it is full. [clients/drcachesim/tracer/tracer.cpp:128-132]()
- `max_buf_size`: Total allocation including header slots. [clients/drcachesim/tracer/tracer.cpp:133]()

Sources: [clients/drcachesim/tracer/tracer.cpp:119-133](), [clients/drcachesim/tracer/tracer.h:120-170]()

## Tracing Modes: Online vs Offline

The tracer supports two operational modes with different data formats and output mechanisms.

### Online Mode

In online mode:
- Creates `online_instru_t` instance. [clients/drcachesim/tracer/instru_online.cpp:57-65]()
- Uses `trace_entry_t` format (defined in `trace_entry.h`). [clients/drcachesim/common/trace_entry.h:125-130]()
- Writes to a single global pipe `ipc_pipe` for simulation. [clients/drcachesim/tracer/tracer.cpp:154]()
- Analyzer process reads from pipe in real-time.

Sources: [clients/drcachesim/tracer/tracer.cpp:154](), [clients/drcachesim/tracer/instru_online.cpp:57-65](), [clients/drcachesim/common/trace_entry.h:125-130]()

### Offline Mode

In offline mode:
- Creates `offline_instru_t` instance. [clients/drcachesim/tracer/instru_offline.cpp:77-90]()
- Uses `offline_entry_t` format (compact, deferred decoding). [clients/drcachesim/tracer/instru_offline.cpp:83-85]()
- Writes per-thread raw trace files to `logsubdir`. [clients/drcachesim/tracer/tracer.cpp:111]()
- Metadata like module lists are stored in `module_file`. [clients/drcachesim/tracer/tracer.cpp:117]()
- Requires post-processing via `raw2trace_t`. [clients/drcachesim/tracer/raw2trace.h:102-110]()

Sources: [clients/drcachesim/tracer/instru_offline.cpp:77-133](), [clients/drcachesim/tracer/tracer.cpp:111-120](), [clients/drcachesim/tracer/raw2trace.h:102-110]()

## Filtering and Trace Reduction

### L0 Cache Filtering

The L0 filter reduces trace volume by omitting references that hit a simple simulated cache.

| Option | Description |
|--------|-------------|
| `op_L0I_filter` | Filter instruction fetch L0 hits. [clients/drcachesim/tracer/output.cpp:116]() |
| `op_L0D_filter` | Filter data access L0 hits. [clients/drcachesim/tracer/output.cpp:195]() |

The filter uses virtual addresses and maintains per-thread cache state. Filtered references increment a counter recorded in markers.

Sources: [clients/drcachesim/tracer/output.cpp:116-127](), [clients/drcachesim/tracer/output.cpp:191-196]()

## Trace Entry Format

### Common Entry Types

Defined in `trace_entry.h`, these types identify the nature of each record.

| Type | Description |
|------|-------------|
| `TRACE_TYPE_READ` | A data load. [clients/drcachesim/common/trace_entry.h:137]() |
| `TRACE_TYPE_WRITE` | A data store. [clients/drcachesim/common/trace_entry.h:138]() |
| `TRACE_TYPE_MARKER` | Metadata marker (timestamp, CPU ID, etc.). [clients/drcachesim/common/trace_entry.h:160]() |
| `TRACE_TYPE_THREAD` | Thread ID identification. [clients/drcachesim/common/trace_entry.h:162]() |
| `TRACE_TYPE_INSTR` | Instruction fetch. [clients/drcachesim/common/trace_entry.h:174]() |

### Marker Types

Markers provide metadata and synchronization points:

| Marker Type | Purpose |
|-------------|---------|
| `TRACE_MARKER_TYPE_VERSION` | Format version number. [clients/drcachesim/common/trace_entry.h:71-122]() |
| `TRACE_MARKER_TYPE_TIMESTAMP` | Wall-clock timestamp. [clients/drcachesim/tracer/raw2trace.cpp:138-141]() |
| `TRACE_MARKER_TYPE_CPU_ID` | CPU core ID. [clients/drcachesim/tracer/instru.h:239]() |
| `TRACE_MARKER_TYPE_KERNEL_EVENT` | Asynchronous event (signal/interrupt). [clients/drcachesim/common/trace_entry.h:116]() |

Sources: [clients/drcachesim/common/trace_entry.h:130-180](), [clients/drcachesim/tracer/raw2trace.cpp:103-141]()

## Invariant Checking

The `invariant_checker_t` tool verifies the integrity of generated traces, ensuring they adhere to expected rules (e.g., PC continuity, correct timestamp ordering).

| Function | Purpose |
|----------|---------|
| `process_memref()` | Validates a single memory reference against previous state. [clients/drcachesim/tools/invariant_checker.h:102]() |
| `report_if_false()` | Logs an invariant failure with thread/ordinal context. [clients/drcachesim/tools/invariant_checker.cpp:120-156]() |
| `parallel_shard_init()` | Initializes per-thread state for parallel checking. [clients/drcachesim/tools/invariant_checker.cpp:164-177]() |

Sources: [clients/drcachesim/tools/invariant_checker.h:87-118](), [clients/drcachesim/tools/invariant_checker.cpp:67-156]()

---

# Page: Raw Trace Post-Processing

# Raw Trace Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/drcachesim/common/memref.h](clients/drcachesim/common/memref.h)
- [clients/drcachesim/common/trace_entry.h](clients/drcachesim/common/trace_entry.h)
- [clients/drcachesim/drpt2trace/CMakeLists.txt](clients/drcachesim/drpt2trace/CMakeLists.txt)
- [clients/drcachesim/drpt2trace/drir.h](clients/drcachesim/drpt2trace/drir.h)
- [clients/drcachesim/drpt2trace/drpt2trace.cpp](clients/drcachesim/drpt2trace/drpt2trace.cpp)
- [clients/drcachesim/drpt2trace/elf_loader.cpp](clients/drcachesim/drpt2trace/elf_loader.cpp)
- [clients/drcachesim/drpt2trace/libipt/CMakeLists.txt](clients/drcachesim/drpt2trace/libipt/CMakeLists.txt)
- [clients/drcachesim/drpt2trace/pt2ir.cpp](clients/drcachesim/drpt2trace/pt2ir.cpp)
- [clients/drcachesim/drpt2trace/pt2ir.h](clients/drcachesim/drpt2trace/pt2ir.h)
- [clients/drcachesim/tests/analysis_unit_tests.cpp](clients/drcachesim/tests/analysis_unit_tests.cpp)
- [clients/drcachesim/tests/burst_replace.cpp](clients/drcachesim/tests/burst_replace.cpp)
- [clients/drcachesim/tests/burst_syscall_inject.cpp](clients/drcachesim/tests/burst_syscall_inject.cpp)
- [clients/drcachesim/tests/invariant_checker_test.cpp](clients/drcachesim/tests/invariant_checker_test.cpp)
- [clients/drcachesim/tests/memref_gen.h](clients/drcachesim/tests/memref_gen.h)
- [clients/drcachesim/tests/mock_reader.h](clients/drcachesim/tests/mock_reader.h)
- [clients/drcachesim/tests/mock_syscall_sequences.x64](clients/drcachesim/tests/mock_syscall_sequences.x64)
- [clients/drcachesim/tests/offline-burst_syscall_inject.template](clients/drcachesim/tests/offline-burst_syscall_inject.template)
- [clients/drcachesim/tests/offline-kernel-simple.templatex](clients/drcachesim/tests/offline-kernel-simple.templatex)
- [clients/drcachesim/tests/offline-rseq.templatex](clients/drcachesim/tests/offline-rseq.templatex)
- [clients/drcachesim/tests/raw2trace-simple.templatex](clients/drcachesim/tests/raw2trace-simple.templatex)
- [clients/drcachesim/tests/raw2trace_io.cpp](clients/drcachesim/tests/raw2trace_io.cpp)
- [clients/drcachesim/tests/raw2trace_unit_tests.cpp](clients/drcachesim/tests/raw2trace_unit_tests.cpp)
- [clients/drcachesim/tests/syscall_insertion.templatex](clients/drcachesim/tests/syscall_insertion.templatex)
- [clients/drcachesim/tests/syscall_insertion_core_sharded.templatex](clients/drcachesim/tests/syscall_insertion_core_sharded.templatex)
- [clients/drcachesim/tools/invariant_checker.cpp](clients/drcachesim/tools/invariant_checker.cpp)
- [clients/drcachesim/tools/invariant_checker.h](clients/drcachesim/tools/invariant_checker.h)
- [clients/drcachesim/tracer/instru.cpp](clients/drcachesim/tracer/instru.cpp)
- [clients/drcachesim/tracer/instru.h](clients/drcachesim/tracer/instru.h)
- [clients/drcachesim/tracer/instru_offline.cpp](clients/drcachesim/tracer/instru_offline.cpp)
- [clients/drcachesim/tracer/instru_online.cpp](clients/drcachesim/tracer/instru_online.cpp)
- [clients/drcachesim/tracer/kcore_copy.cpp](clients/drcachesim/tracer/kcore_copy.cpp)
- [clients/drcachesim/tracer/kcore_copy.h](clients/drcachesim/tracer/kcore_copy.h)
- [clients/drcachesim/tracer/raw2trace.cpp](clients/drcachesim/tracer/raw2trace.cpp)
- [clients/drcachesim/tracer/raw2trace.h](clients/drcachesim/tracer/raw2trace.h)
- [clients/drcachesim/tracer/raw2trace_directory.cpp](clients/drcachesim/tracer/raw2trace_directory.cpp)
- [clients/drcachesim/tracer/raw2trace_directory.h](clients/drcachesim/tracer/raw2trace_directory.h)
- [clients/drcachesim/tracer/raw2trace_launcher.cpp](clients/drcachesim/tracer/raw2trace_launcher.cpp)
- [clients/drcachesim/tracer/syscall_pt_trace.cpp](clients/drcachesim/tracer/syscall_pt_trace.cpp)
- [clients/drcachesim/tracer/syscall_pt_trace.h](clients/drcachesim/tracer/syscall_pt_trace.h)
- [clients/drcachesim/tracer/tracer.cpp](clients/drcachesim/tracer/tracer.cpp)
- [clients/drcov/drcov.c](clients/drcov/drcov.c)
- [clients/drcov/postprocess/drcov2lcov.cpp](clients/drcov/postprocess/drcov2lcov.cpp)
- [ext/drcovlib/drcovlib.c](ext/drcovlib/drcovlib.c)
- [ext/drcovlib/drcovlib.dox](ext/drcovlib/drcovlib.dox)
- [ext/drcovlib/drcovlib.h](ext/drcovlib/drcovlib.h)
- [ext/drcovlib/modules.c](ext/drcovlib/modules.c)
- [ext/drpttracer/drpttracer.c](ext/drpttracer/drpttracer.c)
- [ext/drpttracer/drpttracer.dox](ext/drpttracer/drpttracer.dox)
- [ext/drpttracer/drpttracer.h](ext/drpttracer/drpttracer.h)
- [suite/tests/client-interface/drmodtrack-test.dll.cpp](suite/tests/client-interface/drmodtrack-test.dll.cpp)
- [suite/tests/client-interface/drpttracer_SUDO-test.dll.c](suite/tests/client-interface/drpttracer_SUDO-test.dll.c)

</details>



This page describes how raw offline traces collected by DrMemtrace are post-processed and converted into a structured format suitable for analysis. The `raw2trace_t` class orchestrates this conversion, transforming raw `offline_entry_t` records into `trace_entry_t` and `memref_t` structures that analysis tools consume. For information about how traces are collected, see page 4.1.

## Overview

Raw offline traces consist of compact binary records that reference modules by index and offset rather than absolute addresses. The `raw2trace_t` class performs post-processing to:

1.  **Module Mapping**: Resolve module indices and offsets to actual addresses using `module_mapper_t`.
2.  **Instruction Decoding**: Decode instructions from module memory or embedded encodings.
3.  **Address Reconstruction**: Reconstruct elided memory reference addresses.
4.  **Kernel Trace Injection**: Inject system call and context switch traces from templates or Intel PT data.
5.  **Control Flow Fixup**: Ensure proper control flow continuity, handling delayed branches and special cases.
6.  **Trace Validation**: Produce traces that satisfy invariants checked by `invariant_checker_t`.

The conversion pipeline transforms data from the compact offline format into the analysis-ready trace format.

Sources: [clients/drcachesim/tracer/raw2trace.cpp:33-35](), [clients/drcachesim/tracer/raw2trace.h:468-498]()

## raw2trace_t Architecture

The `raw2trace_t` class orchestrates the conversion process with several key components working together.

**Core Components of raw2trace_t**

```mermaid
graph TB
    subgraph "raw2trace_t_Core"
        R2T["raw2trace_t"]
        MODMAP["module_mapper_t"]
        THREAD_DATA["raw2trace_thread_data_t"]
    end
    
    subgraph "Input_Sources"
        RAW_FILES["Raw_Trace_Files\n(offline_entry_t)"]
        MODULE_FILE["Module_Map_File"]
        ENCODING_FILE["Encoding_File\n(optional)"]
        SYSCALL_TEMPLATE["System_Call_Templates\n(optional)"]
        PT_FILES["Intel_PT_Files\n(kernel_traces,_optional)"]
    end
    
    subgraph "Processing_Per_Thread"
        READ_HEADER["process_header()"]
        PROCESS_ENTRY["process_offline_entry()"]
        APPEND_BB["append_bb_entries()"]
        DECODE_CACHE["Decode_Cache"]
    end
    
    subgraph "Special_Handling"
        SYSCALL_INJ["write_syscall_template()"]
        RSEQ_HANDLER["adjust_and_emit_rseq_buffer()"]
        DELAYED_BRANCH["write_delayed_branches()"]
    end
    
    subgraph "Output"
        TRACE_ENTRIES["trace_entry_t_stream"]
        MEMREF["memref_t\n(consumed_by_tools)"]
    end
    
    RAW_FILES --> R2T
    MODULE_FILE --> MODMAP
    ENCODING_FILE --> MODMAP
    SYSCALL_TEMPLATE --> R2T
    PT_FILES --> R2T
    
    R2T --> MODMAP
    R2T --> THREAD_DATA
    
    THREAD_DATA --> READ_HEADER
    READ_HEADER --> PROCESS_ENTRY
    PROCESS_ENTRY --> APPEND_BB
    APPEND_BB --> DECODE_CACHE
    
    PROCESS_ENTRY --> SYSCALL_INJ
    PROCESS_ENTRY --> RSEQ_HANDLER
    APPEND_BB --> DELAYED_BRANCH
    
    THREAD_DATA --> TRACE_ENTRIES
    TRACE_ENTRIES --> MEMREF
```

| Component | Description |
| :--- | :--- |
| `raw2trace_t` | Main class orchestrating conversion via `do_conversion()` [clients/drcachesim/tracer/raw2trace.h:472-575]() |
| `module_mapper_t` | Maps module indices to loaded modules, provides instruction decoding [clients/drcachesim/tracer/raw2trace.h:526-568]() |
| `raw2trace_thread_data_t` | Per-thread state including decode cache, output buffer, statistics [clients/drcachesim/tracer/raw2trace.h:651-748]() |
| `block_summary_t` | Caches decoded instruction summaries for basic blocks [clients/drcachesim/tracer/raw2trace.h:356-384]() |
| `instr_summary_t` | Compact representation of instruction properties (memrefs, branches, etc.) [clients/drcachesim/tracer/raw2trace.h:139-280]() |

Sources: [clients/drcachesim/tracer/raw2trace.h:139-748]()

## Input: Raw Trace Format

Raw offline traces use the `offline_entry_t` union type to compactly represent various trace entries.

**offline_entry_t Structure**

```mermaid
classDiagram
    class offline_entry_t {
        <<union>>
        +timestamp_t timestamp
        +tid_t tid
        +pid_t pid
        +pc_t pc
        +addr_t addr
        +extended_t extended
    }
    
    class pc_t {
        +byte type : OFFLINE_TYPE_PC
        +uint16 instr_count
        +uint32 modidx
        +uint64 modoffs
    }
    
    class addr_t {
        +byte type : OFFLINE_TYPE_MEMREF
        +uint64 addr
    }
    
    class extended_t {
        +byte type : OFFLINE_TYPE_EXTENDED
        +byte ext
        +uint valueA
        +ushort valueB
    }
    
    offline_entry_t *-- pc_t : "basic_block"
    offline_entry_t *-- addr_t : "memref"
    offline_entry_t *-- extended_t : "marker/header/footer"
```

**Key Entry Types**

| Type | Purpose | Details |
| :--- | :--- | :--- |
| `OFFLINE_TYPE_PC` | Basic block entry | Contains `modidx`, `modoffs`, `instr_count` |
| `OFFLINE_TYPE_MEMREF` | Memory reference | Contains address (may be elided with high bit set) |
| `OFFLINE_TYPE_TIMESTAMP` | Timestamp | Microseconds since epoch |
| `OFFLINE_TYPE_THREAD` | Thread ID | Identifies thread context |
| `OFFLINE_TYPE_PID` | Process ID | Identifies process context |
| `OFFLINE_TYPE_EXTENDED` | Extended entry | Used for markers (`OFFLINE_EXT_TYPE_MARKER`), headers (`OFFLINE_EXT_TYPE_HEADER`), footers (`OFFLINE_EXT_TYPE_FOOTER`) |

The compact format uses module index + offset instead of absolute PCs, enabling efficient storage. Memory addresses can be elided when they share the same base register as a prior reference.

Sources: [clients/drcachesim/tracer/raw2trace.cpp:432-473](), [clients/drcachesim/tracer/raw2trace_shared.h:50-130]()

## Processed Trace Format

The processed trace format uses the `trace_entry_t` structure, which provides a more standardized representation for analysis tools.

```mermaid
classDiagram
    class trace_entry_t {
        ushort type
        ushort size
        addr_t addr
    }
    
    class memref_t {
        union {
            instr_t instr
            data_t data
            marker_t marker
            exit_t exit
        }
    }
    
    trace_entry_t <-- memref_t: "transformed_into"
```

The processed trace includes enhanced entry types such as `TRACE_TYPE_READ`, `TRACE_TYPE_WRITE`, and various `TRACE_TYPE_INSTR_*` types.

Sources: [clients/drcachesim/common/trace_entry.h:120-295](), [clients/drcachesim/common/memref.h:120-227]()

## Module Mapping and Address Resolution

The `module_mapper_t` class resolves module indices and offsets to actual memory addresses and provides instruction decoding capabilities.

**Module Mapper Workflow**

```mermaid
flowchart TD
    MODULE_FILE["Module_Map_File"] --> PARSE["module_mapper_t::create()"]
    PARSE --> LOAD["Load_modules_via_drmodtrack_offline_read()"]
    
    LOAD --> MAP{Mapping_Type}
    MAP -->|"Encodings_Available"| USE_ENCODINGS["Use_OFFLINE_FILE_TYPE_ENCODINGS"]
    MAP -->|"Map_Modules"| MAP_MODULES["Map_module_files_into_memory"]
    
    USE_ENCODINGS --> DECODE_FROM_ENCODING["Decode_from_embedded_encodings"]
    MAP_MODULES --> DECODE_FROM_MODULE["Decode_from_mapped_module"]
    
    subgraph "Address_Resolution"
        LOOKUP["find_mapped_trace_address()"]
        MODIDX["modidx_+_modoffs"] --> LOOKUP
        LOOKUP --> APP_PC["Returns_app_pc"]
    end
    
    subgraph "Instruction_Decoding"
        GET_PC["get_decode_pc()"]
        APP_PC --> GET_PC
        GET_PC --> DECODE_PC["Returns_decode_pc"]
        DECODE_PC --> DR_DECODE["DR_decode_APIs"]
    end
```

Sources: [clients/drcachesim/tracer/raw2trace.cpp:154-176](), [clients/drcachesim/tracer/raw2trace.h:526-568]()

## Conversion Process: Raw to Trace Entries

The conversion from `offline_entry_t` to `trace_entry_t` occurs in several phases.

| Function | Purpose |
| :--- | :--- |
| `raw2trace_t::do_conversion()` | Main entry point, orchestrates thread processing [clients/drcachesim/tracer/raw2trace.h:501]() |
| `process_header()` | Reads thread/process IDs, writes header to output [clients/drcachesim/tracer/raw2trace.cpp:356-410]() |
| `process_offline_entry()` | Dispatches on entry type, handles markers and special cases [clients/drcachesim/tracer/raw2trace.cpp:432-484]() |
| `append_bb_entries()` | Decodes basic block, reconstructs memory references [clients/drcachesim/tracer/raw2trace.cpp:601-732]() |

Sources: [clients/drcachesim/tracer/raw2trace.cpp:356-732]()

## System Call and Kernel Trace Injection

Raw2trace supports injecting kernel execution traces for system calls and context switches, either from pre-recorded templates or from Intel PT data.

### System Call Templates

System call templates contain pre-recorded traces of kernel execution during system calls. When `TRACE_MARKER_TYPE_SYSCALL` is encountered, `raw2trace_t` looks up a template via `get_syscall_template()` and injects the corresponding instructions and memory references into the trace.

Sources: [clients/drcachesim/tracer/raw2trace.cpp:208-213](), [clients/drcachesim/tracer/raw2trace.cpp:226-353]()

### Intel PT Kernel Traces

When built with `BUILD_PT_POST_PROCESSOR`, raw2trace can inject kernel traces decoded from Intel PT data. The `pt2ir_t` class converts Intel PT binary data to DynamoRIO IR (`drir_t`), which is then processed into trace entries.

Sources: [clients/drcachesim/tracer/raw2trace.cpp:736-797](), [clients/drcachesim/drpt2trace/pt2ir.h:50-100]()

### Restartable Sequence (rseq) Handling

Linux restartable sequences require special handling to correctly represent aborted sequences. During an rseq region, output is buffered in `rseq_buffer_`. If an abort or side exit occurs, `adjust_and_emit_rseq_buffer()` removes uncommitted instructions and adds appropriate markers.

Sources: [clients/drcachesim/tracer/raw2trace.cpp:486-537](), [clients/drcachesim/tracer/raw2trace.h:750-780]()

## Trace Validation

The `invariant_checker_t` tool validates traces to ensure they satisfy correctness invariants such as PC continuity and memory reference consistency.

**Key Invariants Checked**

1.  **PC Continuity**: Instructions must be adjacent or have explicit control flow markers.
2.  **Memory Reference Consistency**: Expected read/write counts from `instr_summary_t` must match actual memref entries.
3.  **System Call Consistency**: `TRACE_MARKER_TYPE_SYSCALL` must follow the syscall instruction.

Sources: [clients/drcachesim/tools/invariant_checker.cpp:119-156](), [clients/drcachesim/tools/invariant_checker.h:87-117]()

## Encoding Management

Instruction encodings can be stored in two ways: embedded in the trace or in a separate encoding file. The `bitset_hash_table_t` efficiently tracks which PCs have had encodings emitted to avoid redundancy while ensuring seekability at chunk boundaries.

Sources: [clients/drcachesim/tracer/raw2trace.h:386-465](), [clients/drcachesim/tracer/raw2trace.cpp:1094-1142]()

---

# Page: Trace Scheduling System

# Trace Scheduling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/drcachesim/common/memtrace_stream.h](clients/drcachesim/common/memtrace_stream.h)
- [clients/drcachesim/scheduler/scheduler.cpp](clients/drcachesim/scheduler/scheduler.cpp)
- [clients/drcachesim/scheduler/scheduler.h](clients/drcachesim/scheduler/scheduler.h)
- [clients/drcachesim/scheduler/scheduler_dynamic.cpp](clients/drcachesim/scheduler/scheduler_dynamic.cpp)
- [clients/drcachesim/scheduler/scheduler_fixed.cpp](clients/drcachesim/scheduler/scheduler_fixed.cpp)
- [clients/drcachesim/scheduler/scheduler_impl.cpp](clients/drcachesim/scheduler/scheduler_impl.cpp)
- [clients/drcachesim/scheduler/scheduler_impl.h](clients/drcachesim/scheduler/scheduler_impl.h)
- [clients/drcachesim/scheduler/scheduler_replay.cpp](clients/drcachesim/scheduler/scheduler_replay.cpp)
- [clients/drcachesim/tests/core_serial.templatex](clients/drcachesim/tests/core_serial.templatex)
- [clients/drcachesim/tests/multi_indir.templatex](clients/drcachesim/tests/multi_indir.templatex)
- [clients/drcachesim/tests/schedule_stats_maxcores.templatex](clients/drcachesim/tests/schedule_stats_maxcores.templatex)
- [clients/drcachesim/tests/schedule_stats_nopreempt.templatex](clients/drcachesim/tests/schedule_stats_nopreempt.templatex)
- [clients/drcachesim/tests/schedule_stats_test.cpp](clients/drcachesim/tests/schedule_stats_test.cpp)
- [clients/drcachesim/tests/scheduler_launcher.cpp](clients/drcachesim/tests/scheduler_launcher.cpp)
- [clients/drcachesim/tests/scheduler_unit_tests.cpp](clients/drcachesim/tests/scheduler_unit_tests.cpp)
- [clients/drcachesim/tests/switch_insertion.templatex](clients/drcachesim/tests/switch_insertion.templatex)
- [clients/drcachesim/tools/schedule_stats.cpp](clients/drcachesim/tools/schedule_stats.cpp)
- [clients/drcachesim/tools/schedule_stats.h](clients/drcachesim/tools/schedule_stats.h)

</details>



## Purpose and Scope

The trace scheduling system manages the mapping and interleaving of multiple trace input streams onto simulated output CPU cores for analysis. It provides three primary scheduling strategies: dynamic scheduling with preemption and migration, replay of previously recorded schedules, and fixed mapping with timestamp ordering. This page covers the scheduler architecture, scheduling algorithms, ready queue management, work stealing, and context switching mechanisms.

For information about trace generation and instrumentation that produces the inputs consumed by the scheduler, see [Trace Generation and Instrumentation](#4.1). For the analysis tools that consume the scheduled streams, see [Analysis Tools and Framework](#4.4).

---

## Architecture Overview

The scheduler is implemented using a templated class hierarchy with the pImpl idiom to support runtime selection of scheduling strategies while maintaining a consistent external interface.

### Class Hierarchy

The core interface `scheduler_tmpl_t` delegates to a private implementation `scheduler_impl_tmpl_t`.

```mermaid
classDiagram
    class scheduler_tmpl_t~RecordType,ReaderType~ {
        +init(workload_inputs, output_count, options) scheduler_status_t
        +get_stream(ordinal) stream_t*
        +get_input_stream_count() int
        +write_recorded_schedule() scheduler_status_t
        -impl_ unique_ptr~scheduler_impl_tmpl_t~
    }
    
    class scheduler_impl_tmpl_t~RecordType,ReaderType~ {
        <<abstract>>
        #inputs_ vector~input_info_t~
        #outputs_ vector~output_info_t~
        #options_ scheduler_options_t
        +init(workload_inputs, output_count, options)*
        +next_record(output, record, input, cur_time)*
        #set_initial_schedule()*
        #pick_next_input_for_mode()*
        #swap_in_input()*
        #swap_out_input()*
    }
    
    class scheduler_dynamic_tmpl_t~RecordType,ReaderType~ {
        -ready_queue_per_output vector~input_queue_t~
        -unscheduled_priority_ input_queue_t
        +set_initial_schedule()
        +pick_next_input_for_mode()
        -add_to_ready_queue()
        -pop_from_ready_queue()
        -rebalance_queues()
        -steal_input()
    }
    
    class scheduler_replay_tmpl_t~RecordType,ReaderType~ {
        +set_initial_schedule()
        +pick_next_input_for_mode()
        -read_recorded_schedule()
    }
    
    class scheduler_fixed_tmpl_t~RecordType,ReaderType~ {
        +set_initial_schedule()
        +pick_next_input_for_mode()
    }
    
    class stream_t {
        +next_record(record) stream_status_t
        +next_record(record, cur_time) stream_status_t
        +get_record_ordinal() uint64_t
        +get_instruction_ordinal() uint64_t
        +get_schedule_statistic(stat) double
        -scheduler_ scheduler_impl_tmpl_t*
        -ordinal_ output_ordinal_t
    }
    
    scheduler_tmpl_t o-- scheduler_impl_tmpl_t : impl_
    scheduler_impl_tmpl_t <|-- scheduler_dynamic_tmpl_t
    scheduler_impl_tmpl_t <|-- scheduler_replay_tmpl_t
    scheduler_impl_tmpl_t <|-- scheduler_fixed_tmpl_t
```

The scheduler is instantiated with two common specializations:
- `scheduler_t` = `scheduler_tmpl_t<memref_t, reader_t>` [clients/drcachesim/scheduler/scheduler.h:77]()
- `record_scheduler_t` = `scheduler_tmpl_t<trace_entry_t, record_reader_t>` [clients/drcachesim/scheduler/scheduler.h:89]()

Sources: [clients/drcachesim/scheduler/scheduler.h:89-145](), [clients/drcachesim/scheduler/scheduler.cpp:45-70](), [clients/drcachesim/scheduler/scheduler_impl.h:96-110]()

### Implementation Strategy Selection

The `init` function chooses the implementation based on `scheduler_options_t.mapping`.

```mermaid
flowchart TD
    Start["init(workload_inputs, output_count, options)"]
    CheckMapping{"options.mapping"}
    
    CheckMapping -->|"MAP_TO_ANY_OUTPUT"| CreateDynamic["Create scheduler_dynamic_tmpl_t<br/>Dynamic preemptive scheduling"]
    CheckMapping -->|"MAP_AS_PREVIOUSLY"| CreateReplay["Create scheduler_replay_tmpl_t<br/>Replay recorded schedule"]
    CheckMapping -->|"MAP_TO_RECORDED_OUTPUT<br/>+ replay_as_traced_istream"| CreateReplay
    CheckMapping -->|"Other (Fixed)"| CreateFixed["Create scheduler_fixed_tmpl_t<br/>Fixed assignment or timestamp order"]
    
    CreateDynamic --> InitImpl["impl_->init()"]
    CreateReplay --> InitImpl
    CreateFixed --> InitImpl
    
    InitImpl --> SetInitialSchedule["impl_->set_initial_schedule()"]
```

Sources: [clients/drcachesim/scheduler/scheduler.cpp:47-69]()

---

## Scheduling Strategies

### Dynamic Scheduling (MAP_TO_ANY_OUTPUT)

Dynamic scheduling implements preemptive multitasking using ready queues and work stealing.

#### Ready Queue Architecture

Each output maintains its own `input_queue_t` of ready inputs, and there is a global `unscheduled_priority_` queue for inputs that are waiting for explicit schedule events (e.g., after `TRACE_MARKER_TYPE_SYSCALL_UNSCHEDULE`).

```mermaid
flowchart TB
    subgraph "Per-Output Ready Queues"
        Output0["Output 0<br/>ready_queue"]
        Output1["Output 1<br/>ready_queue"]
    end
    
    subgraph "Global Unscheduled Queue"
        Unscheduled["unscheduled_priority_<br/>Blocked/Unscheduled inputs"]
    end
    
    Running["Running<br/>cur_input on output"]
    
    Running -->|"Quantum expires"| Output0
    Running -->|"Blocked syscall"| Output0
    Output0 -.->|"Work steal"| Output1
    Running -->|"Unschedule marker"| Unscheduled
    Unscheduled -->|"Schedule marker"| Output0
```

Sources: [clients/drcachesim/scheduler/scheduler_impl.h:404-445](), [clients/drcachesim/scheduler/scheduler_dynamic.cpp:76-154]()

#### Context Switching and Quantum Management

The scheduler preempts inputs based on quantum expiration or blocking operations. Quantum duration is configured via `scheduler_options_t` using either instruction counts or microseconds [clients/drcachesim/scheduler/scheduler.h:577-586]().

When a switch is needed, `pick_next_input_for_mode` is called to select the next input from the ready queue. The scheduler updates `SCHED_STAT_QUANTUM_PREEMPTS` and other statistics defined in `memtrace_stream_t::schedule_statistic_t` [clients/drcachesim/common/memtrace_stream.h:71-133]().

Sources: [clients/drcachesim/scheduler/scheduler_impl.cpp:2413-2577](), [clients/drcachesim/scheduler/scheduler.h:652-722]()

#### Work Stealing and Load Balancing

When an output's ready queue becomes empty, it attempts to steal work from other outputs via `steal_input`. Periodic rebalancing is performed via `rebalance_queues` to redistribute inputs across outputs based on queue lengths and bindings [clients/drcachesim/scheduler/scheduler_dynamic.cpp:845-1155]().

Sources: [clients/drcachesim/scheduler/scheduler_dynamic.cpp:658-843]()

### Replay Scheduling (MAP_AS_PREVIOUSLY)

Replay scheduling reads a previously recorded schedule and reproduces it exactly.

#### Schedule Record Format

The recorded schedule uses `schedule_record_t` structures [clients/drcachesim/scheduler/scheduler_impl.h:324-391]():

| Field | Type | Description |
|-------|------|-------------|
| `type` | `record_type_t` | `DEFAULT`, `VERSION`, `FOOTER`, `IDLE`, etc. |
| `key.input` | `input_ordinal_t` | Input stream ordinal |
| `value.start_instruction` | `uint64_t` | Starting instruction ordinal |
| `stop_instruction` | `uint64_t` | Ending instruction ordinal (exclusive) |
| `timestamp` | `uint64_t` | Timestamp in microseconds |

#### Replay Execution Flow

The `scheduler_replay_tmpl_t` class advances through these records, ensuring that each output processes the correct input range. If `DEPENDENCY_TIMESTAMPS` is enabled, it synchronizes outputs based on the recorded timestamps to avoid one output getting too far ahead of others [clients/drcachesim/scheduler/scheduler_replay.cpp:316-418]().

Sources: [clients/drcachesim/scheduler/scheduler_replay.cpp:94-169]()

### Fixed Scheduling

Fixed scheduling strategies assign inputs to outputs statically.
- **MAP_TO_CONSISTENT_OUTPUT**: Each input is assigned to exactly one output in a round-robin fashion. Outputs process their assigned inputs sequentially [clients/drcachesim/scheduler/scheduler_fixed.cpp:59-68]().
- **MAP_TO_RECORDED_OUTPUT (Single Output)**: Inputs are interleaved based on their recorded timestamps [clients/drcachesim/scheduler/scheduler_fixed.cpp:121-141]().

Sources: [clients/drcachesim/scheduler/scheduler_fixed.cpp:70-97]()

---

## Input and Output Management

### Input Information Structure

Each input stream is represented by an `input_info_t` structure [clients/drcachesim/scheduler/scheduler_impl.h:168-306]():

- **`reader`**: The trace reader for this input stream.
- **`lock`**: Protects fields modified during scheduling.
- **`binding`**: Set of output ordinals this input can run on.
- **`priority`**: Higher values have higher scheduling priority.
- **`cur_output`**: Which output is currently executing this input.
- **`next_timestamp`**: The timestamp of the next record in the stream.

### Output Information Structure

Each output stream is represented by an `output_info_t` structure [clients/drcachesim/scheduler/scheduler_impl.h:467-520]():

- **`stream`**: The `stream_t` presented to the analyzer.
- **`cur_input`**: The input currently assigned to this output.
- **`ready_queue`**: The queue of inputs ready to run on this output.
- **`stats`**: Array of `int64_t` for `schedule_statistic_t` counts.

---

## Dependencies and Synchronization

### Timestamp Ordering (DEPENDENCY_TIMESTAMPS)

When enabled, the scheduler uses the `InputTimestampComparator` to order inputs in ready queues based on their recorded timestamps [clients/drcachesim/scheduler/scheduler_impl.h:404-420](). This ensures a globally ordered interleaving of traces.

### Direct Thread Switching

The scheduler supports explicit inter-input dependencies via `TRACE_MARKER_TYPE_DIRECT_THREAD_SWITCH`. When encountered, the scheduler attempts to switch immediately to the target thread ID if it is available [clients/drcachesim/scheduler/scheduler_dynamic.cpp:285-368]().

---

## Kernel Trace Injection

The scheduler can dynamically inject kernel context switch and syscall traces into the user-mode trace stream.

- **Syscall Injection**: When a `TRACE_MARKER_TYPE_SYSCALL` marker is encountered, the scheduler may inject a matching syscall trace from a `kernel_syscall_reader` [clients/drcachesim/scheduler/scheduler_impl.cpp:1788-1983]().
- **Context Switch Injection**: Triggered by `TRACE_MARKER_TYPE_CONTEXT_SWITCH_START`, injecting kernel-level switch sequences [clients/drcachesim/scheduler/scheduler_impl.cpp:1986-2116]().

---

## Analysis and Statistics

The `schedule_stats_t` tool (and its template `schedule_stats_template_t`) provides detailed reporting on scheduling behavior, including context switch counts, instructions per switch histograms, and migration counts [clients/drcachesim/tools/schedule_stats.h:56-180]().

It tracks statistics per core and per thread, calculating metrics like Context Switches Per 1000 Instructions (CSPKI) [clients/drcachesim/tools/schedule_stats.cpp:217-250]().

Sources: [clients/drcachesim/tools/schedule_stats.cpp:181-215](), [clients/drcachesim/tests/schedule_stats_test.cpp:78-126]()

---

# Page: Analysis Tools and Framework

# Analysis Tools and Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/drcachesim/CMakeLists.txt](clients/drcachesim/CMakeLists.txt)
- [clients/drcachesim/analysis_tool.h](clients/drcachesim/analysis_tool.h)
- [clients/drcachesim/analyzer.cpp](clients/drcachesim/analyzer.cpp)
- [clients/drcachesim/analyzer.h](clients/drcachesim/analyzer.h)
- [clients/drcachesim/analyzer_multi.cpp](clients/drcachesim/analyzer_multi.cpp)
- [clients/drcachesim/common/options.cpp](clients/drcachesim/common/options.cpp)
- [clients/drcachesim/common/options.h](clients/drcachesim/common/options.h)
- [clients/drcachesim/simulator/cache.cpp](clients/drcachesim/simulator/cache.cpp)
- [clients/drcachesim/simulator/cache.h](clients/drcachesim/simulator/cache.h)
- [clients/drcachesim/simulator/cache_line.h](clients/drcachesim/simulator/cache_line.h)
- [clients/drcachesim/simulator/cache_simulator.cpp](clients/drcachesim/simulator/cache_simulator.cpp)
- [clients/drcachesim/simulator/cache_simulator.h](clients/drcachesim/simulator/cache_simulator.h)
- [clients/drcachesim/simulator/cache_stats.cpp](clients/drcachesim/simulator/cache_stats.cpp)
- [clients/drcachesim/simulator/cache_stats.h](clients/drcachesim/simulator/cache_stats.h)
- [clients/drcachesim/simulator/caching_device.cpp](clients/drcachesim/simulator/caching_device.cpp)
- [clients/drcachesim/simulator/caching_device.h](clients/drcachesim/simulator/caching_device.h)
- [clients/drcachesim/simulator/caching_device_block.h](clients/drcachesim/simulator/caching_device_block.h)
- [clients/drcachesim/simulator/caching_device_stats.cpp](clients/drcachesim/simulator/caching_device_stats.cpp)
- [clients/drcachesim/simulator/caching_device_stats.h](clients/drcachesim/simulator/caching_device_stats.h)
- [clients/drcachesim/simulator/simulator.cpp](clients/drcachesim/simulator/simulator.cpp)
- [clients/drcachesim/simulator/simulator.h](clients/drcachesim/simulator/simulator.h)
- [clients/drcachesim/simulator/tlb_simulator.cpp](clients/drcachesim/simulator/tlb_simulator.cpp)
- [clients/drcachesim/simulator/tlb_simulator.h](clients/drcachesim/simulator/tlb_simulator.h)
- [clients/drcachesim/tests/basic_counts.templatex](clients/drcachesim/tests/basic_counts.templatex)
- [clients/drcachesim/tests/burst_gencode.cpp](clients/drcachesim/tests/burst_gencode.cpp)
- [clients/drcachesim/tests/drcachesim_unit_tests.cpp](clients/drcachesim/tests/drcachesim_unit_tests.cpp)
- [clients/drcachesim/tests/drmemtrace.allasm_x86_64.trace.zip](clients/drcachesim/tests/drmemtrace.allasm_x86_64.trace.zip)
- [clients/drcachesim/tests/histogram-offline.templatex](clients/drcachesim/tests/histogram-offline.templatex)
- [clients/drcachesim/tests/histogram.templatex](clients/drcachesim/tests/histogram.templatex)
- [clients/drcachesim/tests/offline-altbindir.templatex](clients/drcachesim/tests/offline-altbindir.templatex)
- [clients/drcachesim/tests/offline-basic_counts.templatex](clients/drcachesim/tests/offline-basic_counts.templatex)
- [clients/drcachesim/tests/offline-burst_threadL0filter.templatex](clients/drcachesim/tests/offline-burst_threadL0filter.templatex)
- [clients/drcachesim/tests/offline-burst_threadfilter.templatex](clients/drcachesim/tests/offline-burst_threadfilter.templatex)
- [clients/drcachesim/tests/offline-gencode.templatex](clients/drcachesim/tests/offline-gencode.templatex)
- [clients/drcachesim/tests/offline-interval-opcode-mix-output.templatex](clients/drcachesim/tests/offline-interval-opcode-mix-output.templatex)
- [clients/drcachesim/tests/offline-opcode_mix.templatex](clients/drcachesim/tests/offline-opcode_mix.templatex)
- [clients/drcachesim/tests/offline-skip.expect](clients/drcachesim/tests/offline-skip.expect)
- [clients/drcachesim/tests/offline-skip2.expect](clients/drcachesim/tests/offline-skip2.expect)
- [clients/drcachesim/tests/offline-skip_instrs_opcode_mix.templatex](clients/drcachesim/tests/offline-skip_instrs_opcode_mix.templatex)
- [clients/drcachesim/tests/offline-tlb_simulator_v2p.templatex](clients/drcachesim/tests/offline-tlb_simulator_v2p.templatex)
- [clients/drcachesim/tests/offline-trim.templatex](clients/drcachesim/tests/offline-trim.templatex)
- [clients/drcachesim/tests/offline-view.templatex](clients/drcachesim/tests/offline-view.templatex)
- [clients/drcachesim/tests/opcode_mix.templatex](clients/drcachesim/tests/opcode_mix.templatex)
- [clients/drcachesim/tests/opcode_mix_test.cpp](clients/drcachesim/tests/opcode_mix_test.cpp)
- [clients/drcachesim/tests/record_filter_unit_tests.cpp](clients/drcachesim/tests/record_filter_unit_tests.cpp)
- [clients/drcachesim/tests/reuse_distance.templatex](clients/drcachesim/tests/reuse_distance.templatex)
- [clients/drcachesim/tests/reuse_distance_test.cpp](clients/drcachesim/tests/reuse_distance_test.cpp)
- [clients/drcachesim/tests/reuse_offline.expect](clients/drcachesim/tests/reuse_offline.expect)
- [clients/drcachesim/tests/reuse_offline_threads.templatex](clients/drcachesim/tests/reuse_offline_threads.templatex)
- [clients/drcachesim/tests/skip_unit_tests.cpp](clients/drcachesim/tests/skip_unit_tests.cpp)
- [clients/drcachesim/tests/trace_interval_analysis_unit_tests.cpp](clients/drcachesim/tests/trace_interval_analysis_unit_tests.cpp)
- [clients/drcachesim/tests/view_test.cpp](clients/drcachesim/tests/view_test.cpp)
- [clients/drcachesim/tools/basic_counts.cpp](clients/drcachesim/tools/basic_counts.cpp)
- [clients/drcachesim/tools/basic_counts.h](clients/drcachesim/tools/basic_counts.h)
- [clients/drcachesim/tools/filter/kernel_filter.h](clients/drcachesim/tools/filter/kernel_filter.h)
- [clients/drcachesim/tools/filter/record_filter.cpp](clients/drcachesim/tools/filter/record_filter.cpp)
- [clients/drcachesim/tools/filter/record_filter.h](clients/drcachesim/tools/filter/record_filter.h)
- [clients/drcachesim/tools/filter/record_filter_create.h](clients/drcachesim/tools/filter/record_filter_create.h)
- [clients/drcachesim/tools/filter/trim_filter.h](clients/drcachesim/tools/filter/trim_filter.h)
- [clients/drcachesim/tools/histogram.cpp](clients/drcachesim/tools/histogram.cpp)
- [clients/drcachesim/tools/histogram.h](clients/drcachesim/tools/histogram.h)
- [clients/drcachesim/tools/opcode_mix.cpp](clients/drcachesim/tools/opcode_mix.cpp)
- [clients/drcachesim/tools/opcode_mix.h](clients/drcachesim/tools/opcode_mix.h)
- [clients/drcachesim/tools/record_filter_launcher.cpp](clients/drcachesim/tools/record_filter_launcher.cpp)
- [clients/drcachesim/tools/reuse_distance.cpp](clients/drcachesim/tools/reuse_distance.cpp)
- [clients/drcachesim/tools/reuse_distance.h](clients/drcachesim/tools/reuse_distance.h)
- [clients/drcachesim/tools/reuse_time.cpp](clients/drcachesim/tools/reuse_time.cpp)
- [clients/drcachesim/tools/reuse_time.h](clients/drcachesim/tools/reuse_time.h)
- [clients/drcachesim/tools/view.cpp](clients/drcachesim/tools/view.cpp)
- [clients/drcachesim/tools/view.h](clients/drcachesim/tools/view.h)

</details>



This document describes the analysis tools framework in DrMemtrace, which provides a flexible infrastructure for analyzing memory traces. The framework supports various analysis tools including cache simulators, TLB simulators, invariant checkers, and custom analysis tools.

## Overview

The DrMemtrace analysis framework is built around the `analysis_tool_t` interface and the `analyzer_t` orchestration framework. Analysis tools implement the `analysis_tool_t` interface to process memory reference records (`memref_t`), and the analyzer framework manages trace reading, scheduling, and tool invocation.

The framework consists of several key components:

1.  **Analysis Tool Interface**: Base class `analysis_tool_t` defining the tool contract.
2.  **Analyzer Framework**: Classes `analyzer_t` and `analyzer_multi_t` that orchestrate tool execution.
3.  **Built-in Tools**: Pre-built tools for cache simulation, invariant checking, etc.
4.  **Scheduler Integration**: Support for replaying, dynamic scheduling, and core-sharded execution via `scheduler_tmpl_t`.

### Diagram: Analysis Framework Architecture

```mermaid
flowchart TD
    subgraph "Trace Sources"
        TraceFiles["Trace Files\n(offline)"]
        IPCPipe["IPC Pipe\n(online)"]
    end
    
    subgraph "Reader Layer"
        FileReader["file_reader_t\nrecord_file_reader_t"]
        IPCReader["ipc_reader_t"]
    end
    
    subgraph "Scheduler Layer"
        Scheduler["scheduler_t\nscheduler_dynamic_t\nscheduler_replay_t"]
    end
    
    subgraph "Analyzer Framework"
        AnalyzerMulti["analyzer_multi_t"]
        Analyzer["analyzer_t"]
    end
    
    subgraph "Analysis Tools"
        CacheSim["cache_simulator_t"]
        TLBSim["tlb_simulator_t"]
        InvariantChecker["invariant_checker_t"]
        Histogram["histogram_t"]
        OtherTools["Other Tools..."]
    end
    
    TraceFiles --> FileReader
    IPCPipe --> IPCReader
    FileReader --> Scheduler
    IPCReader --> Scheduler
    Scheduler --> AnalyzerMulti
    AnalyzerMulti --> Analyzer
    Analyzer --> CacheSim
    Analyzer --> TLBSim
    Analyzer --> InvariantChecker
    Analyzer --> Histogram
    Analyzer --> OtherTools
```

**Sources:** [clients/drcachesim/analyzer.h:36-96](), [clients/drcachesim/analyzer_multi.cpp:74-133](), [clients/drcachesim/analysis_tool.h:66-132]()

## Analysis Tool Interface

The `analysis_tool_tmpl_t` class (specialized as `analysis_tool_t` for `memref_t`) provides the base interface that all analysis tools must implement. Tools receive a stream of `memref_t` records representing memory references and other trace events.

### Diagram: analysis_tool_t Interface

```mermaid
classDiagram
    class analysis_tool_tmpl_t {
        <<template>>
        +initialize_stream(memtrace_stream_t*)
        +process_memref(memref_t&) bool
        +print_results() bool
        +parallel_shard_supported() bool
        +parallel_shard_init_stream(shard_index, worker_data, stream)*
        +parallel_shard_memref(shard_data, memref_t&) bool
        +parallel_shard_exit(shard_data) bool
        +parallel_shard_error(shard_data) string
        +supports_interval_snapshots() bool
        +generate_interval_snapshot(interval_id) void*
    }
    
    class analysis_tool_t {
        <<typedef>>
    }
    
    class cache_simulator_t {
        -l1_icaches_
        -l1_dcaches_
        -llcaches_
        +process_memref(memref_t&)
        +print_results()
    }
    
    class tlb_simulator_t {
        -itlbs_
        -dtlbs_
        -lltlbs_
        +process_memref(memref_t&)
        +print_results()
    }
    
    class invariant_checker_t {
        -per_shard_t
        +parallel_shard_init_stream()
        +parallel_shard_memref()
        +report_if_false()
    }
    
    analysis_tool_tmpl_t <|-- cache_simulator_t
    analysis_tool_tmpl_t <|-- tlb_simulator_t
    analysis_tool_tmpl_t <|-- invariant_checker_t
    analysis_tool_t --|> analysis_tool_tmpl_t : specialization
```

### Core Methods
The primary methods that tools implement are:
- **`initialize_stream(memtrace_stream_t *stream)`**: Called once per tool to initialize with the trace stream [clients/drcachesim/analysis_tool.h:88-90]().
- **`process_memref(const memref_t &memref)`**: Called for each memory reference or trace record [clients/drcachesim/analysis_tool.h:111-111]().
- **`print_results()`**: Called at the end to output analysis results [clients/drcachesim/analysis_tool.h:129-129]().

### Parallel Analysis Support
Tools can optionally support parallel analysis by implementing the `parallel_shard_*` methods [clients/drcachesim/analysis_tool.h:132-178]():
- **`parallel_shard_supported()`**: Returns true if the tool supports parallel analysis.
- **`parallel_shard_init_stream(...)`**: Initialize per-shard state.
- **`parallel_shard_memref(...)`**: Process a memref in a specific shard.
- **`parallel_shard_exit(...)`**: Cleanup shard state.

**Sources:** [clients/drcachesim/analysis_tool.h:66-299](), [clients/drcachesim/tools/view.cpp:88-121]()

## Analyzer Framework

The analyzer framework consists of `analyzer_t` and `analyzer_multi_t` classes that orchestrate the execution of analysis tools.

### Diagram: Analyzer Execution Flow

```mermaid
sequenceDiagram
    participant Launcher as "Launcher/Main"
    participant AnalyzerMulti as "analyzer_multi_t"
    participant Scheduler as "scheduler_tmpl_t"
    participant Analyzer as "analyzer_tmpl_t"
    participant Tool as "analysis_tool_tmpl_t"
    
    Launcher->>AnalyzerMulti: create with tools[]
    AnalyzerMulti->>AnalyzerMulti: init_scheduler()
    AnalyzerMulti->>Scheduler: create scheduler_t
    AnalyzerMulti->>Analyzer: create analyzer_t workers
    
    loop For each worker thread
        Analyzer->>Scheduler: get_stream(worker_index)
        Scheduler-->>Analyzer: memtrace_stream_t
        Analyzer->>Tool: initialize_stream(stream)
        
        loop Until end of stream
            Scheduler->>Analyzer: next_record()
            Analyzer->>Tool: process_memref(memref)
            Tool-->>Analyzer: success/failure
        end
        
        Analyzer->>Tool: print_results()
    end
    
    AnalyzerMulti->>Tool: aggregate results
```

### analyzer_multi_t
The `analyzer_multi_t` class (specialized from `analyzer_multi_tmpl_t`) is the main entry point. It handles:
- Creating and initializing the `scheduler_t` [clients/drcachesim/analyzer_multi.cpp:86-97]().
- Managing worker threads for parallel analysis.
- Creating and configuring analysis tools based on options [clients/drcachesim/analyzer_multi.cpp:134-268]().
- Loading external tools via `create_external_tool` [clients/drcachesim/analyzer_multi.cpp:100-132]().

### analyzer_t
The `analyzer_t` class (specialized from `analyzer_tmpl_t`) represents a single worker that processes a trace stream.
- **`run()`**: Launches the analysis process [clients/drcachesim/analyzer.h:128-130]().
- **`record_is_timestamp()`**: Helper to identify timestamp markers [clients/drcachesim/analyzer.cpp:125-130]().
- **`create_wait_marker()`**: Creates a core-wait marker for the scheduler [clients/drcachesim/analyzer.cpp:140-148]().

**Sources:** [clients/drcachesim/analyzer.cpp:89-215](), [clients/drcachesim/analyzer_multi.cpp:74-180](), [clients/drcachesim/analyzer.h:100-164]()

## Built-in Analysis Tools

DrMemtrace provides several built-in analysis tools. These are instantiated via factory functions defined in `analyzer_multi.cpp`.

| Tool Name | Class Name | Description |
|-----------|------------|-------------|
| `cache_simulator` | `cache_simulator_t` | Simulates multi-level cache hierarchies [clients/drcachesim/simulator/cache_simulator.cpp:87-97]() |
| `TLB_simulator` | `tlb_simulator_t` | Simulates translation lookaside buffers [clients/drcachesim/simulator/tlb_simulator.cpp:45-55]() |
| `basic_counts` | `basic_counts_t` | Counts instructions, loads, stores, and markers [clients/drcachesim/tools/basic_counts.cpp:68-72]() |
| `invariant_checker` | `invariant_checker_t` | Validates trace correctness and scheduling [clients/drcachesim/analyzer_multi.cpp:135-179]() |
| `view` | `view_t` | Displays raw trace records with disassembly [clients/drcachesim/tools/view.cpp:73-85]() |
| `opcode_mix` | `opcode_mix_t` | Analyzes instruction opcode distribution [clients/drcachesim/tools/opcode_mix.cpp:55-65]() |
| `record_filter` | `record_filter_t` | Filters or transforms trace records [clients/drcachesim/tools/filter/record_filter.cpp:120-129]() |

**Sources:** [clients/drcachesim/CMakeLists.txt:165-182](), [clients/drcachesim/analyzer_multi.cpp:134-268](), [clients/drcachesim/common/options.h:39-56]()

## Cache and TLB Simulators

### Cache Simulator Architecture
The `cache_simulator_t` models a hierarchy consisting of private L1 instruction and data caches and a shared Last-Level Cache (LLC) [clients/drcachesim/simulator/cache_simulator.cpp:101-105]().

- **`cache_t`**: Represents a single cache level [clients/drcachesim/simulator/cache.h:48-60]().
- **Replacement Policies**: Supports LRU, FIFO, LFU, and RRIP via `create_cache_replacement_policy` [clients/drcachesim/simulator/cache_simulator.cpp:129-131]().
- **Coherence**: Optional snooping via `snoop_filter_t` [clients/drcachesim/simulator/cache_simulator.cpp:144-146]().

### TLB Simulator
The `tlb_simulator_t` uses a similar architecture to simulate L1 and L2 TLBs. It supports virtual-to-physical address translation if physical addresses are present in the trace or provided via a `v2p_file` [clients/drcachesim/simulator/simulator.cpp:93-110]().

**Sources:** [clients/drcachesim/simulator/cache_simulator.cpp:87-175](), [clients/drcachesim/simulator/simulator.cpp:54-110](), [clients/drcachesim/simulator/cache.cpp:45-100]()

## Invariant Checker and Interval Analysis

### Invariant Checker
The `invariant_checker_t` validates that a trace follows expected rules [clients/drcachesim/analyzer_multi.cpp:179-182]():
- PC continuity and valid branch targets.
- Monotonic timestamps within a shard.
- Proper thread exit markers.
- Correctness of scheduling markers (CPU ID switches).

### Interval Analysis
The framework supports breaking analysis into discrete intervals based on instruction counts or time [clients/drcachesim/analyzer.h:125-127]().
- **`generate_interval_snapshot()`**: Tools capture their current state [clients/drcachesim/analysis_tool.h:234-234]().
- **`analyzer_tool_shard_data_t`**: Stores interval state snapshots generated by tools for each shard [clients/drcachesim/analyzer.h:139-164]().

**Sources:** [clients/drcachesim/analyzer.h:139-178](), [clients/drcachesim/analysis_tool.h:213-299](), [clients/drcachesim/tools/invariant_checker.cpp:119-150]()

## Configuration and Options

Analysis tools are configured via `droption_t` objects defined in `options.cpp`.

| Option | Code Symbol | Description |
|--------|-------------|-------------|
| `-tool` | `op_tool` | Selects which analysis tool to run [clients/drcachesim/common/options.cpp:335-340]() |
| `-indir` | `op_indir` | Input directory for offline traces [clients/drcachesim/common/options.cpp:86-95]() |
| `-jobs` | `op_jobs` | Number of parallel worker threads [clients/drcachesim/common/options.cpp:120-128]() |
| `-cores` | `op_num_cores` | Number of cores for simulators [clients/drcachesim/common/options.cpp:202-205]() |

**Sources:** [clients/drcachesim/common/options.cpp:56-350](), [clients/drcachesim/common/options.h:94-175]()

---

# Page: Platform-Specific Implementation Details

# Platform-Specific Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/dispatch.c](core/dispatch.c)
- [core/dynamo.c](core/dynamo.c)
- [core/globals.h](core/globals.h)
- [core/os_shared.h](core/os_shared.h)
- [core/synch.c](core/synch.c)
- [core/unix/os.c](core/unix/os.c)
- [core/unix/os_exports.h](core/unix/os_exports.h)
- [core/unix/os_private.h](core/unix/os_private.h)
- [core/unix/os_public.h](core/unix/os_public.h)
- [core/unix/signal.c](core/unix/signal.c)
- [core/unix/signal_macos.c](core/unix/signal_macos.c)
- [core/unix/signal_private.h](core/unix/signal_private.h)
- [core/win32/callback.c](core/win32/callback.c)
- [core/win32/os.c](core/win32/os.c)
- [core/win32/os_exports.h](core/win32/os_exports.h)
- [core/win32/os_private.h](core/win32/os_private.h)
- [core/win32/syscall.c](core/win32/syscall.c)
- [core/win32/syscallx.h](core/win32/syscallx.h)

</details>



This page explores the critical platform-specific implementation components of DynamoRIO, focusing on how DynamoRIO achieves cross-platform compatibility while addressing unique platform requirements. The platform-specific details documented here serve as a foundation for understanding how DynamoRIO operates across different operating systems and architectures. For information about OS abstraction layer architecture, see [Core Runtime Architecture](#2) and for detailed platform-specific API implementations, see [Unix and Linux Components](#5.1) and [Windows Components](#5.2).

## OS Abstraction Layer

DynamoRIO's ability to function across diverse platforms relies on its carefully designed OS abstraction layer, which isolates platform-specific functionality while presenting a uniform interface to the rest of the system.

### Abstraction Architecture

The following diagram illustrates how the core engine interacts with the OS abstraction layer to interface with platform-specific implementations.

**OS Abstraction Layer Interface**
```mermaid
graph TD
    subgraph "DynamoRIO Core Components"
        direction TB
        CoreEngine["d_r_dispatch()"]
        CodeCache["fcache_t"]
        Instrumentation["dr_register_event()"]
        FragmentManager["fragment_t"]
    end

    subgraph "OS Abstraction Layer" 
        direction TB
        ThreadMgmt["os_thread_init()"]
        MemoryMgmt["os_raw_mem_alloc()"]
        SignalExcept["main_signal_handler()"]
        TLSImpl["os_tls_init()"]
        SyscallInt["handle_system_call()"]
    end

    subgraph "Platform-Specific Implementations"
        direction TB
        UnixImpl["core/unix/os.c"]
        WindowsImpl["core/win32/os.c"]
    end

    CoreEngine --> ThreadMgmt
    CoreEngine --> MemoryMgmt
    CoreEngine --> SignalExcept
    CodeCache --> MemoryMgmt
    Instrumentation --> TLSImpl
    FragmentManager --> MemoryMgmt
    
    ThreadMgmt --> UnixImpl
    ThreadMgmt --> WindowsImpl
    
    MemoryMgmt --> UnixImpl
    MemoryMgmt --> WindowsImpl
    
    SignalExcept --> UnixImpl
    SignalExcept --> WindowsImpl
    
    TLSImpl --> UnixImpl
    TLSImpl --> WindowsImpl
    
    SyscallInt --> UnixImpl
    SyscallInt --> WindowsImpl
```

Sources:
- [core/unix/os.c:41-42]()
- [core/win32/os.c:39-40]()
- [core/os_shared.h:54-100]()
- [core/dispatch.c:131-133]()

### Key Abstraction Components

The OS abstraction layer provides unified interfaces for several critical platform-dependent functionalities defined in `core/os_shared.h`.

| Component | Purpose | Unix Implementation | Windows Implementation |
|-----------|---------|---------------------|------------------------|
| Thread Management | Initialize and track thread state | `os_thread_init` [core/unix/os.c:933]() | `os_thread_init` [core/win32/os.c:1658]() |
| Memory Management | Raw memory allocation | `os_raw_mem_alloc` [core/unix/os.c:151]() | `os_raw_mem_alloc` [core/win32/os.c:149]() |
| Signal/Exception | OS-specific fault handling | `main_signal_handler` [core/unix/signal.c:39]() | `KiUserExceptionDispatcher` [core/win32/callback.c:130]() |
| TLS Management | Thread-local storage setup | `os_tls_init` [core/unix/os.c:65]() | `os_tls_init` [core/win32/os.c:146]() |

Sources:
- [core/os_shared.h:55-151]()
- [core/unix/os.c:65-933]()
- [core/win32/os.c:146-1658]()

## Platform Detection and Initialization

DynamoRIO detects the underlying platform during initialization in `d_r_os_init` and configures its components accordingly.

### Platform Detection Flow

```mermaid
flowchart TD
    Init["d_r_os_init()"] --> CheckOS["Detect OS Version"]
    CheckOS --> IsUnix{"Is UNIX?"}
    IsUnix -->|Yes| UnixInit["Initialize Signals\nSet up TLS segments"]
    IsUnix -->|No| WinInit["Initialize NTDLL imports\nSet up PEB isolation"]
    
    UnixInit --> SyscallDetect["Detect Syscall Method\n(int 0x80/syscall/sysenter)"]
    WinInit --> VersionDetect["Detect Windows Build\n(e.g., Win10 1803)"]
    
    VersionDetect --> SyscallTable["Load syscall table\nfrom syscallx.h"]
```

Sources:
- [core/unix/os.c:836-975]()
- [core/win32/os.c:113-122]()
- [core/win32/syscall.c:88-97]()
- [core/os_shared.h:55-56]()

## Signal and Exception Handling

Signal handling is one of the most platform-divergent aspects. Unix platforms use a signal queue and mask emulation, while Windows uses callback interception for exceptions.

### Signal/Exception Delivery
Unix signals are intercepted via the `main_signal_handler` defined in `core/unix/signal.c`. Windows exceptions are intercepted by hooking `KiUserExceptionDispatcher` in `core/win32/callback.c`.

For details, see [Signal and Exception Handling](#5.3).

Sources:
- [core/unix/signal.c:39-40]()
- [core/win32/callback.c:130-131]()

## System Call Interception

Interception mechanisms vary by platform. Unix relies heavily on intercepting the `syscall` or `int 0x80` instructions within the code cache. Windows uses a combination of `ntdll.dll` hooks and landing pads for system call wrappers.

### Syscall Architecture Mapping

**Syscall Interception Code Mapping**
```mermaid
graph LR
    subgraph "Unix Space"
        USyscall["syscall instr"] --> UHandler["handle_system_call()"]
        UHandler --> USig["signal.c"]
    end

    subgraph "Windows Space"
        WSyscall["Nt* Wrapper"] --> WPad["Landing Pad"]
        WPad --> WHook["syscall.c"]
        WHook --> WTable["syscalls table"]
    end

    UHandler --- [core/unix/os.c:41]()
    WHook --- [core/win32/syscall.c:37]()
    WTable --- [core/win32/syscallx.h:1]()
```

For details, see [System Call Interception](#5.4).

Sources:
- [core/unix/os.c:41-42]()
- [core/win32/syscall.c:37-49]()
- [core/win32/syscallx.h:1-20]()

## Thread-Local Storage (TLS)

DynamoRIO must maintain its own TLS while remaining transparent to the application's TLS.

| Platform | Architecture | DR TLS Mechanism |
|----------|--------------|------------------|
| Linux | x86-64 | `SEG_GS` segment register [core/unix/os_exports.h:83-84]() |
| Linux | x86-32 | `SEG_FS` segment register [core/unix/os_exports.h:91-92]() |
| Windows | x86/x64 | TEB (Thread Environment Block) slots [core/win32/os.c:146-150]() |
| ARM64 | Linux | `TPIDRRO_EL0` register [core/unix/os_exports.h:112-113]() |

Sources:
- [core/unix/os_exports.h:69-131]()
- [core/win32/os.c:146-150]()

## Child Pages

- [Unix and Linux Components](#5.1) — Detail Unix-specific signal handling, clone/fork interception, TLS management, and safe read infrastructure.
- [Windows Components](#5.2) — Explain Windows-specific syscall interception, callback/APC handling, thread interception via `LdrInitializeThunk`, and `ntdll` imports.
- [Signal and Exception Handling](#5.3) — Document `main_signal_handler` flow, fault translation, context recreation, and cross-platform exception delivery.
- [System Call Interception](#5.4) — Explain syscall interception mechanisms (landing pads, trampolines), version detection, and pre/post syscall events.

---

# Page: Unix and Linux Components

# Unix and Linux Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/drlibc/drlibc_module_elf.c](core/drlibc/drlibc_module_elf.c)
- [core/drlibc/drlibc_unix.c](core/drlibc/drlibc_unix.c)
- [core/drlibc/drlibc_unix.h](core/drlibc/drlibc_unix.h)
- [core/unix/injector.c](core/unix/injector.c)
- [core/unix/loader.c](core/unix/loader.c)
- [core/unix/memcache.c](core/unix/memcache.c)
- [core/unix/memcache.h](core/unix/memcache.h)
- [core/unix/memquery.c](core/unix/memquery.c)
- [core/unix/memquery.h](core/unix/memquery.h)
- [core/unix/memquery_emulate.c](core/unix/memquery_emulate.c)
- [core/unix/memquery_linux.c](core/unix/memquery_linux.c)
- [core/unix/memquery_macos.c](core/unix/memquery_macos.c)
- [core/unix/module.c](core/unix/module.c)
- [core/unix/module.h](core/unix/module.h)
- [core/unix/module_elf.c](core/unix/module_elf.c)
- [core/unix/module_elf.h](core/unix/module_elf.h)
- [core/unix/module_macho.c](core/unix/module_macho.c)
- [core/unix/module_private.h](core/unix/module_private.h)
- [core/unix/os.c](core/unix/os.c)
- [core/unix/os_exports.h](core/unix/os_exports.h)
- [core/unix/os_private.h](core/unix/os_private.h)
- [core/unix/os_public.h](core/unix/os_public.h)
- [core/unix/signal.c](core/unix/signal.c)
- [core/unix/signal_linux.c](core/unix/signal_linux.c)
- [core/unix/signal_macos.c](core/unix/signal_macos.c)
- [core/unix/signal_private.h](core/unix/signal_private.h)
- [suite/tests/api/static_maps_mixup.c](suite/tests/api/static_maps_mixup.c)
- [suite/tests/api/static_maps_mixup_novars.templatex](suite/tests/api/static_maps_mixup_novars.templatex)
- [suite/tests/api/static_maps_mixup_yesvars.templatex](suite/tests/api/static_maps_mixup_yesvars.templatex)
- [suite/tests/common/conflict.c](suite/tests/common/conflict.c)
- [suite/tests/common/ops.c](suite/tests/common/ops.c)
- [suite/tests/common/recurse.c](suite/tests/common/recurse.c)
- [suite/tests/linux/exit.c](suite/tests/linux/exit.c)
- [suite/tests/linux/fork.c](suite/tests/linux/fork.c)
- [suite/tests/linux/fork.expect](suite/tests/linux/fork.expect)
- [suite/tests/linux/longjmp.c](suite/tests/linux/longjmp.c)
- [suite/tests/linux/syscall_pwait.cpp](suite/tests/linux/syscall_pwait.cpp)
- [suite/tests/linux/syscall_pwait.template](suite/tests/linux/syscall_pwait.template)
- [suite/tests/pthreads/pthreads.c](suite/tests/pthreads/pthreads.c)

</details>



## Purpose and Scope

This page documents Unix and Linux-specific implementation components of DynamoRIO's runtime system, covering:

- **Signal handling**: Interception, translation, and delivery of synchronous faults and asynchronous signals.
- **Thread management**: `clone` and `fork` system call interception, thread lifecycle management.
- **TLS (Thread-Local Storage) management**: Segment register manipulation and TLS base coordination.
- **Safe read infrastructure**: Fault handling mechanisms for safe memory access during initialization and runtime.
- **System call interception**: Platform-specific syscall handling on Unix platforms.

For general OS abstraction concepts, see [OS Abstraction Layer](#2.5). For Windows-specific implementations, see [Windows Components](#5.2). For cross-platform signal and exception delivery, see [Signal and Exception Handling](#5.3).

---

## Signal Handling Architecture

DynamoRIO intercepts all signals on Unix systems to maintain control flow and provide application transparency.

### Main Signal Handler Flow

The core signal handler `main_signal_handler()` processes all signals, determining their type and routing them appropriately:

```mermaid
graph TB
    Kernel["Kernel Signal Delivery"]
    MainHandler["main_signal_handler()<br/>signal.c:275"]
    DetermineType["Classify Signal Type"]
    
    Kernel -->|"sig, siginfo, ucxt"| MainHandler
    MainHandler --> DetermineType
    
    DetermineType -->|"Sync fault<br/>SIGSEGV/SIGBUS/SIGILL"| HandleFault["execute_handler_from_cache()<br/>signal.c:292"]
    DetermineType -->|"Async signal<br/>SIGALRM/SIGUSR1"| HandleAsync["handle_alarm()<br/>or reroute_to_unmasked_thread()"]
    DetermineType -->|"SUSPEND_SIGNAL"| HandleSuspend["handle_suspend_signal()<br/>signal.c:320"]
    DetermineType -->|"NUDGESIG_SIGNUM"| HandleNudge["handle_nudge_signal()<br/>signal.c:324"]
    
    HandleFault --> Translate["recreate_app_state()<br/>translate.c"]
    HandleAsync --> QueueSignal["Add to sigpending_t queue"]
    HandleSuspend --> WaitResume["Wait at safe spot<br/>KSYNCH_TYPE suspended"]
    HandleNudge --> ProcessNudge["process_nudge()"]
    
    Translate --> DeliverApp["Deliver to app handler<br/>or execute default action"]
    QueueSignal --> DeliverLater["Deliver at safe point"]
```

Sources: [core/unix/signal.c:275-324](), [core/unix/signal_private.h:67-69]()

### Signal Frame Structures

DynamoRIO uses platform-specific signal frame layouts. The RT signal frame (`sigframe_rt_t`) is used for `SA_SIGINFO` handlers:

```mermaid
graph LR
    subgraph "Linux x86-64"
        L64_1["pretcode"]
        L64_2["kernel_ucontext_t uc"]
        L64_3["kernel_siginfo_t info"]
        L64_4["fpstate/xstate at end<br/>for AVX alignment"]
    end
    
    subgraph "Linux ARM/AArch64"
        ARM_1["kernel_siginfo_t info"]
        ARM_2["kernel_ucontext_t uc<br/>includes VFP/NEON state"]
    end
    
    subgraph "MacOS x64"
        MAC_1["__darwin_mcontext_avx64 mc"]
        MAC_2["kernel_siginfo_t info"]
        MAC_3["__darwin_ucontext64 uc"]
    end
```

Sources: [core/unix/signal_private.h:154-202](), [core/unix/os_public.h:58-92]()

### Signal Interception and App Handler Recording

DynamoRIO intercepts `sigaction` to record application handlers and install its own:

| System Call | Handler Function | Purpose |
|-------------|-----------------|---------|
| `rt_sigaction`/`sigaction` | `handle_sigaction()` | Record app handler in `sighand->action[sig]`, install `main_signal_handler` |
| `rt_sigprocmask`/`sigprocmask` | `handle_sigprocmask()` | Track app signal mask, enforce DR's mask requirements |
| `sigaltstack` | `handle_sigaltstack()` | Track app alternate stack in `app_sigstack` |
| `rt_sigreturn`/`sigreturn` | `handle_sigreturn()` | Translate context on return from signal handler |

Sources: [core/unix/signal.c:360-372](), [core/unix/os_private.h:329-347]()

### Signal Queueing for Delayed Delivery

Signals arriving during unsafe periods (e.g., DR is holding locks) are queued in `sigpending_t` structures:

```mermaid
graph TB
    SigArrive["Signal Arrives"]
    SafeCheck["Check safe_to_deliver"]
    
    SigArrive --> SafeCheck
    SafeCheck -->|"Safe: in cache"| Immediate["execute_handler_from_cache()<br/>Deliver immediately"]
    SafeCheck -->|"Unsafe: in DR"| Queue["Add to dcontext->signal_field->sigpending[sig]"]
    
    Queue --> NextDispatch["Next d_r_dispatch() entry"]
    NextDispatch --> CheckPending["receive_pending_signal()"]
    CheckPending --> DeliverPending["Dequeue and deliver"]
    DeliverPending --> Immediate
    
    Immediate --> ExecuteHandler["App signal handler execution"]
    ExecuteHandler --> Sigreturn["handle_sigreturn()"]
    Sigreturn --> RestoreDR["Restore DR context"]
```

Key data structures:
- `sigpending_t`: Stores `sigframe_rt_t`, access address, delivery flags [core/unix/signal_private.h:337-356]().
- `thread_sig_info_t`: Per-thread signal state including pending queue, mask, signal stack [core/unix/signal_private.h:448-535]().

Sources: [core/unix/signal.c:2500-2600](), [core/unix/signal_private.h:337-391]()

---

## Thread Management and Clone/Fork Interception

### Clone System Call Interception

Linux thread creation via `clone()` or `clone3()` is intercepted to initialize threads under DynamoRIO control:

```mermaid
graph TB
    AppClone["App: pthread_create()<br/>or raw clone() syscall"]
    PreSyscall["pre_system_call()<br/>os.c:5000-6000<br/>SYS_clone/SYS_clone3"]
    
    AppClone --> PreSyscall
    PreSyscall --> CreateRecord["create_clone_record()<br/>signal.c:781-856"]
    
    CreateRecord --> AllocDstack["Allocate dstack<br/>DYNAMORIO_STACK_SIZE"]
    AllocDstack --> BuildRecord["Build clone_record_t<br/>on dstack"]
    BuildRecord --> ModifyArgs["Modify syscall args:<br/>- child stack -> dstack<br/>- continuation -> dynamorio_clone"]
    
    ModifyArgs --> DoSyscall["Execute clone syscall"]
    
    DoSyscall --> ChildPath["Child Thread"]
    DoSyscall --> ParentPath["Parent Thread"]
    
    ChildPath --> DynCloneAsm["dynamorio_clone<br/>arch/x86/x86.asm or arch/arm/arm.s"]
    DynCloneAsm --> NewThreadSetup["new_thread_setup()<br/>os.c:1800-2000"]
    NewThreadSetup --> InitDcontext["Initialize dcontext, TLS, signals"]
    InitDcontext --> RestoreAppStack["Switch to app stack<br/>app_thread_xsp from clone_record"]
    RestoreAppStack --> EnterCache["fcache_enter at continuation_pc"]
    
    ParentPath --> PostSyscall["post_system_call()<br/>Add child to all_threads"]
```

Key structures and functions:

| Component | Purpose | Location |
|-----------|---------|----------|
| `clone_record_t` | Stores parent state for child init (dstack, app stack, continuation PC, TLS bases, signal state) | [core/unix/signal_private.h:198-244]() |
| `create_clone_record()` | Allocates dstack and populates clone record | [core/unix/signal.c:781-856]() |
| `dynamorio_clone` | Assembly trampoline child executes first | [core/arch/x86/x86.asm]() or [core/arch/arm/arm.s]() |
| `new_thread_setup()` | Initializes dcontext for new thread | [core/unix/os.c:1800-2000]() |

Sources: [core/unix/signal.c:781-856](), [core/unix/signal_private.h:198-244](), [core/unix/os.c:1800-2000]()

### Clone3 Extended Arguments

Linux 5.3+ introduced `clone3` with a `clone3_syscall_args_t` structure:

```mermaid
graph LR
    subgraph "SYS_clone3 Handling"
        AppArgs["App's clone_args:<br/>- flags 64-bit<br/>- stack, stack_size<br/>- parent_tid, child_tid<br/>- tls, set_tid, set_tid_size<br/>- cgroup"]
        DrArgs["DR's clone_args<br/>Modified copy"]
        
        AppArgs -->|"Copy and modify<br/>stack -> dstack"| DrArgs
        DrArgs -->|"Pass to kernel"| Kernel["Kernel creates child"]
        AppArgs -->|"Pointer saved in<br/>clone_record->app_clone_args"| RestoreChild["Child restores<br/>app_clone_args pointer"]
    end
```

Sources: [core/unix/signal.c:813-831](), [core/unix/include/clone3.h]()

### Fork and Execve Handling

Fork creates a process copy requiring state reset in the child:

```mermaid
sequenceDiagram
    participant App
    participant Parent as "Parent Thread"
    participant Kernel
    participant Child as "Child Process"
    
    App->>Parent: fork()/vfork()
    Parent->>Parent: handle_pre_fork()<br/>Save fork_threads list<br/>in os_thread_data_t
    Parent->>Kernel: SYS_fork/SYS_vfork
    
    Kernel-->>Parent: Returns child PID
    Kernel-->>Child: Returns 0
    
    Parent->>Parent: post_system_call()<br/>Clear fork_threads
    
    Child->>Child: post_system_call() detects fork
    Child->>Child: os_fork_init()<br/>- Reset all threads except self<br/>- Reinit signal handlers<br/>- Reset TLS, heap, locks
    Child->>Child: Continue as new process
```

For `execve`, DynamoRIO re-initializes itself in the new image. The environment variable `DYNAMORIO_VAR_EXECVE` signals post-execve state [core/unix/os.c:272-289](). `handle_execve_post()` rebuilds the module list and re-instruments.

Sources: [core/unix/os.c:2200-2350](), [core/unix/signal.c:3800-3900](), [core/unix/os.c:272-289]()

### Thread-Local Data: os_thread_data_t

Each Unix thread maintains `os_thread_data_t` [core/unix/os_private.h:140-202]():

| Field | Purpose |
|-------|---------|
| `stack_base`, `stack_top` | App stack bounds from `/proc/self/maps` at thread creation |
| `suspend_lock`, `suspended`, `resumed` | Thread suspension coordination (`KSYNCH_TYPE`) |
| `terminate`, `terminated` | Thread termination state flags |
| `priv_lib_tls_base`, `dr_tls_base` | TLS segment base addresses for `LIB_SEG_TLS` and `SEG_TLS` |
| `app_thread_areas` (x86) | App's GDT/LDT entries for `set_thread_area`/`arch_prctl` |

Sources: [core/unix/os_private.h:140-202]()

---

## TLS (Thread-Local Storage) Management

DynamoRIO maintains separate TLS for itself while preserving application TLS state.

### TLS Register Assignment by Platform

```mermaid
graph TB
    subgraph "x86 Linux"
        x86_dr["DR TLS Register:<br/>fs 32-bit / gs 64-bit<br/>SEG_TLS"]
        x86_app["App Lib TLS Register:<br/>gs 32-bit / fs 64-bit<br/>LIB_SEG_TLS"]
        x86_impl["Implementation:<br/>GDT/LDT entries<br/>set_thread_area/arch_prctl"]
    end
    
    subgraph "ARM/AArch64 Linux"
        arm_dr["DR TLS:<br/>Stored in tcbhead_t->private<br/>or stolen GPR in cache"]
        arm_app["App Lib TLS:<br/>TPIDRURW/TPIDR_EL0<br/>LIB_SEG_TLS"]
        arm_impl["Implementation:<br/>Kernel doesn't preserve<br/>alternate register"]
    end
    
    subgraph "MacOS x64"
        mac_shared["Shared GS register"]
        mac_slots["pthread_t TLS slots<br/>DR uses slot 6<br/>DR_TLS_BASE_SLOT"]
        mac_impl["Implementation:<br/>DR_TLS_BASE_OFFSET<br/>offset from pthread_t"]
    end
```

Detailed register assignment [core/unix/os_exports.h:76-164]():

| Platform | DR TLS Register (`SEG_TLS`) | App Lib TLS Register (`LIB_SEG_TLS`) | DR TLS Storage |
|----------|--------------------------|-----------------------------------|----------------|
| Linux x86-32 | `%fs` | `%gs` | GDT entry via `set_thread_area` |
| Linux x86-64 | `%gs` | `%fs` | Segment base via `arch_prctl(ARCH_SET_GS)` |
| Linux ARM | `tcbhead_t->private` | `TPIDRURW` | Stored in libc TLS structure |
| Linux AArch64 | `tcbhead_t->private` | `TPIDR_EL0` | Stored in libc TLS structure |
| MacOS x64 | `%gs` slot 6 | `%gs` other slots | Pthread TLS slot at offset `DR_TLS_BASE_OFFSET` |
| MacOS AArch64 | `TPIDRRO_EL0` slot 6 | `TPIDRRO_EL0` other slots | Pthread TLS slot at offset `DR_TLS_BASE_OFFSET` |

Sources: [core/unix/os_exports.h:76-164]()

### TLS Initialization and Context Switching

```mermaid
sequenceDiagram
    participant ThreadInit as "Thread Init"
    participant TLSSetup as "TLS Setup"
    participant EnterCache as "Enter Cache"
    participant ExitCache as "Exit Cache"
    
    ThreadInit->>TLSSetup: os_tls_init(dcontext)
    TLSSetup->>TLSSetup: Allocate os_local_state_t
    TLSSetup->>TLSSetup: os_set_dr_tls_base()<br/>Set SEG_TLS to DR base
    TLSSetup->>TLSSetup: os_get_app_tls_base(LIB_SEG_TLS)<br/>Read app lib TLS base
    TLSSetup->>TLSSetup: Store in os_thread_data->priv_lib_tls_base
    
    Note over EnterCache: Entering code cache
    EnterCache->>EnterCache: os_switch_lib_tls(dcontext, to_app=true)
    EnterCache->>EnterCache: Restore app's LIB_SEG_TLS base<br/>from priv_lib_tls_base
    EnterCache->>EnterCache: fcache_enter()
    
    Note over ExitCache: Exiting code cache
    ExitCache->>ExitCache: Cache exit to d_r_dispatch
    ExitCache->>ExitCache: os_switch_lib_tls(dcontext, to_app=false)
    ExitCache->>ExitCache: Restore DR's LIB_SEG_TLS base<br/>from dr_tls_base
```

Sources: [core/unix/os.c:1500-1800](), [core/unix/os.c:2600-2800](), [core/unix/os_exports.h:216-275]()

---

## Safe Read Infrastructure

DynamoRIO needs to safely read potentially invalid memory addresses without crashing.

### Early Signal Handler for Initialization

Before the first thread's full initialization, DynamoRIO sets up minimal crash handlers to enable safe reads:

```mermaid
graph LR
    subgraph "d_r_os_init Phase"
        OSInit["d_r_os_init()<br/>os.c:938"]
        SigInit["d_r_signal_init()<br/>signal.c:623"]
        SetupEarly["signal_info_init_sigaction(&init_info)<br/>Install SIGSEGV, SIGBUS handlers"]
        UnblockCrash["unblock_all_signals() for crash signals"]
        
        OSInit --> SigInit
        SigInit --> SetupEarly
        SetupEarly --> UnblockCrash
    end
    
    subgraph "First Thread Init"
        ThreadInit["dynamo_thread_init()<br/>dynamo.c:682"]
        CleanupEarly["unset_initial_crash_handlers()<br/>signal.c:603"]
        FullSigInit["signal_thread_init(dcontext)<br/>Full signal state"]
        
        ThreadInit --> CleanupEarly
        CleanupEarly --> FullSigInit
    end
```

Sources: [core/unix/signal.c:623-658](), [core/unix/os.c:936-1059](), [core/dynamo.c:682]()

### Safe Read Mechanism: d_r_safe_read()

The safe read facility uses `TRY`/`EXCEPT` macros to catch faults:

```mermaid
sequenceDiagram
    participant Caller
    participant SafeRead as "d_r_safe_read()"
    participant TryBlock as "TRY { memcpy }"
    participant SigHandler as "main_signal_handler()"
    participant ExceptBlock as "EXCEPT { }"
    
    Caller->>SafeRead: d_r_safe_read(src, size, dst)
    SafeRead->>SafeRead: Set dcontext->thread_record->dcontext
    SafeRead->>TryBlock: TRY { memcpy(dst, src, size) }
    
    alt Memory is readable
        TryBlock->>TryBlock: memcpy succeeds
        TryBlock->>SafeRead: Continue
        SafeRead->>Caller: return true
    else Memory causes fault
        TryBlock->>SigHandler: SIGSEGV/SIGBUS delivered
        SigHandler->>SigHandler: is_safe_read_pc(pc)<br/>Check if in TRY block
        SigHandler->>ExceptBlock: Jump to EXCEPT
        ExceptBlock->>SafeRead: Continue after TRY
        SafeRead->>Caller: return false
    end
```

Sources: [core/unix/os.c:4200-4300](), [core/unix/signal.c:1500-1600]()

---

## System Call Interception

DynamoRIO intercepts system calls to maintain control over thread and process operations.

### System Call Execution Flow

```mermaid
graph TB
    CacheExec["App Code in Cache"]
    SyscallInstr["syscall/int 0x80/svc instr"]
    PreHandler["pre_system_call()<br/>os.c:5000-6000"]
    ModifyArgs["Modify args if needed<br/>e.g., clone, sigaction"]
    DoSyscall["dynamorio_syscall() or do_syscall()<br/>Execute kernel syscall"]
    PostHandler["post_system_call()<br/>os.c:6500-7500"]
    ProcessResult["Process result<br/>Handle fork, clone, exec"]
    SetNext["Set dcontext->next_tag"]
    
    CacheExec --> SyscallInstr
    SyscallInstr -->|"Exit to DR"| PreHandler
    PreHandler --> ModifyArgs
    ModifyArgs --> DoSyscall
    DoSyscall -->|"Kernel result"| PostHandler
    PostHandler --> ProcessResult
    ProcessResult --> SetNext
    SetNext --> Dispatch["d_r_dispatch()"]
```

Sources: [core/unix/os.c:5000-7500](), [core/synch.c:255-308]()

---

## Key Data Structures Summary

### thread_sig_info_t

Per-thread signal handling state [core/unix/signal_private.h:448-535]():

```c
typedef struct _thread_sig_info_t {
    handler_shared_t *sighand;          // Shared handler table
    kernel_sigset_t app_sigblocked;     // App signal mask
    mutex_t sigblocked_lock;            // Protects app_sigblocked
    stack_t app_sigstack;               // App alternate stack
    stack_t sigstack;                   // DR's signal stack (SIGSTACK_SIZE)
    sigpending_t *sigpending[SIGARRAY_SIZE];  // Pending signal queues
    int num_pending[SIGARRAY_SIZE];
    struct itimerval app_itimer[NUM_ITIMERS];  // Interval timers
    special_heap_t *sigheap;            // Heap for signal structures
    bool fully_initialized;
} thread_sig_info_t;
```

Sources: [core/unix/signal_private.h:448-535]()

### os_thread_data_t

Unix-specific thread-local data [core/unix/os_private.h:140-202]():

```c
typedef struct _os_thread_data_t {
    app_pc stack_base, stack_top;       // App stack bounds
    mutex_t suspend_lock;               // Suspension coordination
    int suspend_count;
    KSYNCH_TYPE suspended, wakeup, resumed;  // Suspension events
    sig_full_cxt_t *suspended_sigcxt;
    bool terminate;
    KSYNCH_TYPE terminated;
    KSYNCH_TYPE detached;
    void *priv_lib_tls_base;           // LIB_SEG_TLS base
    void *dr_tls_base;                 // SEG_TLS base
    void *app_thread_areas;            // x86: GDT/LDT entries
} os_thread_data_t;
```

Sources: [core/unix/os_private.h:140-202]()

### clone_record_t

Data passed from parent to child during clone [core/unix/signal_private.h:198-244]():

```c
typedef struct _clone_record_t {
    byte *dstack;                      // New thread's dstack
    reg_t app_thread_xsp;              // App stack pointer to restore
    app_pc continuation_pc;            // Where to continue in cache
    thread_id_t caller_id;
    int clone_sysnum;                  // SYS_clone or SYS_clone3
    uint64 clone_flags;                // CLONE_* flags
    clone3_syscall_args_t *app_clone_args;  // For clone3 only
    thread_sig_info_t info;            // Signal state to inherit
    void *app_lib_tls_base;            // TLS base for child (ARM)
    reg_t for_dynamorio_clone[4];      // Workspace for asm trampoline
} clone_record_t;
```

Sources: [core/unix/signal_private.h:198-244]()

---

# Page: Windows Components

# Windows Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/arch/pre_inject_asm.asm](core/arch/pre_inject_asm.asm)
- [core/dispatch.c](core/dispatch.c)
- [core/dynamo.c](core/dynamo.c)
- [core/globals.h](core/globals.h)
- [core/loader_shared.c](core/loader_shared.c)
- [core/module_list.c](core/module_list.c)
- [core/module_shared.h](core/module_shared.h)
- [core/os_shared.h](core/os_shared.h)
- [core/perscache.c](core/perscache.c)
- [core/synch.c](core/synch.c)
- [core/unix/include/android_linker.h](core/unix/include/android_linker.h)
- [core/unix/loader_android.c](core/unix/loader_android.c)
- [core/unix/loader_linux.c](core/unix/loader_linux.c)
- [core/unix/tls.h](core/unix/tls.h)
- [core/unix/tls_linux_x86.c](core/unix/tls_linux_x86.c)
- [core/win32/callback.c](core/win32/callback.c)
- [core/win32/drwinapi/advapi32_redir.c](core/win32/drwinapi/advapi32_redir.c)
- [core/win32/drwinapi/drwinapi.c](core/win32/drwinapi/drwinapi.c)
- [core/win32/drwinapi/drwinapi.h](core/win32/drwinapi/drwinapi.h)
- [core/win32/drwinapi/kernel32_file.c](core/win32/drwinapi/kernel32_file.c)
- [core/win32/drwinapi/kernel32_lib.c](core/win32/drwinapi/kernel32_lib.c)
- [core/win32/drwinapi/kernel32_mem.c](core/win32/drwinapi/kernel32_mem.c)
- [core/win32/drwinapi/kernel32_proc.c](core/win32/drwinapi/kernel32_proc.c)
- [core/win32/drwinapi/kernel32_redir.c](core/win32/drwinapi/kernel32_redir.c)
- [core/win32/drwinapi/kernel32_redir.h](core/win32/drwinapi/kernel32_redir.h)
- [core/win32/drwinapi/ntdll_redir.c](core/win32/drwinapi/ntdll_redir.c)
- [core/win32/drwinapi/ntdll_redir.h](core/win32/drwinapi/ntdll_redir.h)
- [core/win32/events.mc](core/win32/events.mc)
- [core/win32/inject.c](core/win32/inject.c)
- [core/win32/loader.c](core/win32/loader.c)
- [core/win32/module.c](core/win32/module.c)
- [core/win32/module_shared.c](core/win32/module_shared.c)
- [core/win32/ntdll.c](core/win32/ntdll.c)
- [core/win32/ntdll.h](core/win32/ntdll.h)
- [core/win32/ntdll_imports.c](core/win32/ntdll_imports.c)
- [core/win32/ntdll_imports.def](core/win32/ntdll_imports.def)
- [core/win32/ntdll_imports_x64.def](core/win32/ntdll_imports_x64.def)
- [core/win32/ntdll_types.h](core/win32/ntdll_types.h)
- [core/win32/os.c](core/win32/os.c)
- [core/win32/os_exports.h](core/win32/os_exports.h)
- [core/win32/os_private.h](core/win32/os_private.h)
- [core/win32/pre_inject.c](core/win32/pre_inject.c)
- [core/win32/syscall.c](core/win32/syscall.c)
- [core/win32/syscallx.h](core/win32/syscallx.h)
- [suite/tests/client-interface/fibers.c](suite/tests/client-interface/fibers.c)

</details>



This page documents the Windows-specific implementation details of DynamoRIO's core runtime. It covers system call interception, asynchronous event handling (callbacks, APCs, exceptions), thread management via `LdrInitializeThunk`, and the custom private loader for Windows.

For cross-platform abstractions, see the OS Abstraction Layer (page 2.5). For signal/exception handling logic that applies to both Windows and Unix, see [Signal and Exception Handling](#5.3). For system call interception mechanisms in general, see [System Call Interception](#5.4).

## Windows Version Detection and Compatibility

DynamoRIO maintains compatibility across multiple Windows versions by detecting the OS version at startup and selecting the appropriate system call number tables and behavior adaptations.

### Version Detection Mechanism

The version detection occurs in `windows_version_init()` [core/win32/os.c:573-814](), which:
- Reads the PEB (Process Environment Block) to get major/minor version and service pack.
- Reads registry values for build number, edition, and release ID.
- Detects specific Windows 10 updates by checking for newly-added syscall exports in `ntdll.dll`.
- Selects the appropriate syscall number array based on detected version and architecture.

```mermaid
graph TB
    subgraph "Version Detection Flow"
        PEB["PEB->OSMajorVersion<br/>PEB->OSMinorVersion<br/>PEB->OSCSDVersion"]
        REG["Registry Values<br/>CurrentBuild<br/>EditionId<br/>ReleaseId"]
        EXPORT["ntdll.dll Exports<br/>NtAllocateVirtualMemoryEx<br/>NtCallEnclave<br/>etc."]
        
        PEB --> DETECT["windows_version_init()"]
        REG --> DETECT
        EXPORT --> DETECT
        
        DETECT --> SELECT["Select syscalls array"]
        SELECT --> W10_1803["windows_10_1803_x64_syscalls"]
        SELECT --> W10_1709["windows_10_1709_x64_syscalls"]
        SELECT --> W10["windows_10_x64_syscalls"]
        SELECT --> W81["windows_81_x64_syscalls"]
        SELECT --> W8["windows_8_x64_syscalls"]
        SELECT --> W7["windows_7_x64_syscalls"]
    end
```

**Sources:** [core/win32/os.c:573-814](), [core/win32/syscall.c:112-141]()

### Supported Versions

Version constants and global version state are defined in the core:
- `os_version`, `os_service_pack_major`, `os_build_number` [core/win32/os.c:113-116]().
- System call tables for specific builds like `windows_10_1803_x64_syscalls` [core/win32/syscall.c:112-121]().

**Sources:** [core/win32/os.c:113-120](), [core/win32/syscall.c:112-141]()

## System Call Interception

Windows system call interception is more complex than on Linux due to multiple syscall invocation methods and version-specific syscall number changes.

### System Call Number Tables

DynamoRIO maintains comprehensive syscall number tables for each Windows version and architecture combination. These are defined as arrays in `core/win32/syscall.c`:

```mermaid
graph LR
    subgraph "Syscall Tables"
        NAMES["syscall_names[]<br/>(NtAllocateVirtualMemory, etc.)"]
        
        W10_1803_X64["windows_10_1803_x64_syscalls"]
        W10_1803_WOW["windows_10_1803_wow64_syscalls"]
        W10_1803_X86["windows_10_1803_x86_syscalls"]
        
        PTR["syscalls (global pointer)"]
    end
    
    NAMES -.index.-> W10_1803_X64
    NAMES -.index.-> W10_1803_WOW
    NAMES -.index.-> W10_1803_X86
    
    W10_1803_X64 --> PTR
    W10_1803_WOW --> PTR
    W10_1803_X86 --> PTR
    
    PTR --> RUNTIME["Runtime syscall lookup<br/>syscalls[SYS_AllocateVirtualMemory]"]
```

The `syscalls` global pointer [core/win32/syscall.c:49]() is set during initialization to point to the version-appropriate array. Syscall names are defined via the `SYSCALL` macro in `syscallx.h` [core/win32/syscall.c:88-97]().

**Sources:** [core/win32/syscall.c:49-141](), [core/win32/os_private.h:158-196]()

### System Call Invocation Methods

Windows supports multiple system call invocation mechanisms:
- `int_syscall_address` [core/win32/syscall.c:59]() - Points to `int 2e; ret` in `ntdll` for compatibility.
- `sysenter_ret_address` [core/win32/syscall.c:65]() - Fake return address for `sysenter`.
- `KiFastSystemCallRet_address` [core/win32/syscall.c:67]() - Actual return point from kernel.
- `wow64_syscall_call_tgt` [core/win32/os.c:131]() - WOW64 syscall dispatch target for Windows 10.

**Sources:** [core/win32/syscall.c:59-67](), [core/win32/os.c:131]()

### System Call Trampolines

DynamoRIO creates trampolines for system call wrappers in `ntdll.dll` to intercept all system calls. The trampolines are stored in the interception code buffer.

```mermaid
graph TB
    subgraph "Syscall Trampoline Architecture"
        APP["Application Code"]
        WRAPPER["ntdll!NtAllocateVirtualMemory<br/>(syscall wrapper)"]
        TRAMPOLINE["Syscall Trampoline<br/>(in interception_code buffer)"]
        HANDLER["DynamoRIO Syscall Handler<br/>pre_system_call()<br/>post_system_call()"]
        KERNEL["Windows Kernel"]
        
        APP -->|"call"| WRAPPER
        WRAPPER -->|"jmp (hooked)"| TRAMPOLINE
        TRAMPOLINE -->|"clean call"| HANDLER
        HANDLER -->|"execute"| KERNEL
        KERNEL -->|"return"| HANDLER
        HANDLER -->|"resume"| TRAMPOLINE
        TRAMPOLINE -->|"ret"| APP
    end
```

The interception code buffer is a static array `interception_code_array` [core/win32/callback.c:96]() of size `INTERCEPTION_CODE_SIZE`.

Key variables in `core/win32/callback.c`:
- `interception_code` [core/win32/callback.c:103]() - Base pointer to the interception buffer.
- `syscall_trampolines_start` [core/win32/callback.c:116]() - Start of the syscall trampoline region.

**Sources:** [core/win32/callback.c:96-117](), [core/win32/os_private.h:88]()

## Asynchronous Event Handling

Windows delivers asynchronous events (callbacks, APCs, exceptions) to user-mode applications via special dispatcher routines in `ntdll.dll`. DynamoRIO intercepts these dispatchers.

### Dispatcher Interception Overview

The interception points are stored as global variables in `core/win32/callback.c`:
- `callback_pc` [core/win32/callback.c:106]() - `KiUserCallbackDispatcher` hook.
- `apc_pc` [core/win32/callback.c:107]() - `KiUserApcDispatcher` hook.
- `exception_pc` [core/win32/callback.c:108]() - `KiUserExceptionDispatcher` hook.
- `raise_exception_pc` [core/win32/callback.c:109]() - `KiRaiseUserExceptionDispatcher` hook.

DynamoRIO uses the `GET_NTDLL` macro to resolve these addresses [core/win32/callback.c:123-132]().

**Sources:** [core/win32/callback.c:106-132]()

### Callback and APC Setup

The `callback_setup()` function [core/win32/callback.c:74-75]() is used to prepare a thread context for executing an intercepted callback or APC. This ensures that the framework maintains control when the kernel transitions back to user mode.

For APCs, DynamoRIO provides special handling during detach:
- `init_apc_go_native` [core/win32/callback.c:141]() - Flag to signal APCs should execute natively.

**Sources:** [core/win32/callback.c:74-75](), [core/win32/callback.c:141]()

## Thread Interception via LdrInitializeThunk

DynamoRIO must intercept thread creation to take control of new threads before they execute application code.

### Thread Takeover Mechanism

On Windows, new threads typically start at `LdrInitializeThunk`. DynamoRIO hooks this location:
- `ldr_init_pc` [core/win32/callback.c:105]() - The trampoline address for `LdrInitializeThunk`.
- `thread_attach_takeover` [core/win32/callback.c:135]() - A generated code routine for taking over native threads.

```mermaid
graph TB
    subgraph "Thread Interception Code Entities"
        LDR["ntdll!LdrInitializeThunk"]
        HOOK["ldr_init_pc (callback.c)"]
        TAKEOVER["thread_attach_takeover (callback.c)"]
        DISPATCH["d_r_dispatch (dispatch.c)"]
        
        LDR -->|"hooked"| HOOK
        HOOK --> TAKEOVER
        TAKEOVER --> DISPATCH
    end
```

**Sources:** [core/win32/callback.c:105-135](), [core/dispatch.c:131-161]()

## Private Library Loader

DynamoRIO implements a custom private loader for Windows to ensure transparency and isolation of client libraries and DR's own dependencies.

### Loader Initialization and PEB Isolation

The loader isolates the application's PEB (Process Environment Block) by making a copy for use by private libraries [core/win32/loader.c:183-191]().
- `private_peb` [core/win32/loader.c:142]() - Pointer to the isolated PEB.
- `os_loader_init_prologue()` [core/win32/loader.c:172-191]() - Initializes the private loader, including PEB isolation.

### Module Management

The loader maintains its own list of modules:
- `modlist` [core/loader_shared.c:53]() - Global list of private modules.
- `privload_lock` [core/loader_shared.c:61]() - Recursive lock protecting the private loader state.
- `modlist_areas` [core/loader_shared.c:81]() - VM area vector tracking private library memory.

**Sources:** [core/win32/loader.c:142-191](), [core/loader_shared.c:53-81]()

### TLS and PE Entry Points

The loader handles thread-local storage (TLS) for private libraries:
- `os_privmod_data_t` [core/win32/loader.c:85-91]() - Structure tracking TLS callbacks and data for a private module.
- `privload_call_entry()` [core/loader_shared.c:100-122]() - Invokes the PE entry point (DllMain) for private libraries.

**Sources:** [core/win32/loader.c:85-91](), [core/loader_shared.c:100-122]()

## WOW64 Support

WOW64 (Windows 32-bit on Windows 64-bit) requires special handling for transitions:
- `wow64_syscall_stack_array` [core/win32/os.c:100-101]() - A dedicated stack used for the final syscall in WOW64 to avoid races.
- `os_terminate_wow64_stack()` [core/win32/os_private.h:143]() - Helper to manage the termination stack.

**Sources:** [core/win32/os.c:85-104](), [core/win32/os_private.h:143]()

## Summary of Key Windows Components

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| Syscall Dispatch | `d_r_dispatch` | Central control loop [core/dispatch.c:131]() |
| Interception Buffer | `interception_code_array` | Static buffer for hooks [core/win32/callback.c:96]() |
| TLS Management | `tls_dcontext_offs` | Slot for thread-local dcontext [core/win32/os.c:150]() |
| Private Loader | `privload_lock` | Synchronization for module loading [core/loader_shared.c:61]() |
| Version State | `os_version` | Cached Windows version info [core/win32/os.c:113]() |

**Sources:** [core/dispatch.c:131](), [core/win32/callback.c:96](), [core/win32/os.c:113-150](), [core/loader_shared.c:61]()

---

# Page: Signal and Exception Handling

# Signal and Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/unix/include/sigcontext.h](core/unix/include/sigcontext.h)
- [core/unix/os.c](core/unix/os.c)
- [core/unix/os_exports.h](core/unix/os_exports.h)
- [core/unix/os_private.h](core/unix/os_private.h)
- [core/unix/os_public.h](core/unix/os_public.h)
- [core/unix/signal.c](core/unix/signal.c)
- [core/unix/signal_linux_aarch64.c](core/unix/signal_linux_aarch64.c)
- [core/unix/signal_linux_arm.c](core/unix/signal_linux_arm.c)
- [core/unix/signal_linux_x86.c](core/unix/signal_linux_x86.c)
- [core/unix/signal_macos.c](core/unix/signal_macos.c)
- [core/unix/signal_private.h](core/unix/signal_private.h)
- [ext/drwrap/drwrap_asm_aarch64.asm](ext/drwrap/drwrap_asm_aarch64.asm)
- [suite/tests/api/static_signal.c](suite/tests/api/static_signal.c)
- [suite/tests/api/static_signal.expect](suite/tests/api/static_signal.expect)
- [suite/tests/client-interface/avx512ctx-shared.h](suite/tests/client-interface/avx512ctx-shared.h)
- [suite/tests/client-interface/execfault.c](suite/tests/client-interface/execfault.c)
- [suite/tests/linux/bad-signal-stack.c](suite/tests/linux/bad-signal-stack.c)
- [suite/tests/linux/sigcontext.c](suite/tests/linux/sigcontext.c)
- [suite/tests/linux/sigcontext.templatex](suite/tests/linux/sigcontext.templatex)
- [suite/tests/linux/signal-base.h](suite/tests/linux/signal-base.h)
- [suite/tests/linux/sigplain-base.h](suite/tests/linux/sigplain-base.h)
- [suite/tests/security-common/selfmod.c](suite/tests/security-common/selfmod.c)
- [suite/tests/security-common/selfmod.template](suite/tests/security-common/selfmod.template)

</details>



## Purpose and Scope

This page documents DynamoRIO's signal and exception handling system, which intercepts and manages asynchronous events (Unix signals, Windows exceptions/APCs/callbacks) across different platforms. The system must transparently deliver these events to application handlers while maintaining control over execution and properly translating state between the code cache and application contexts.

For system call interception details, see [System Call Interception](#5.4). For general OS abstraction layer information, see [OS Abstraction Layer](#2.5).

---

## Architecture Overview

DynamoRIO intercepts all signals (Unix) and exceptions/APCs/callbacks (Windows) to maintain control during asynchronous events. The handler must:
1. Detect whether the event occurred in code cache or native code.
2. Translate code cache addresses to application addresses (fault translation).
3. Recreate proper application contexts.
4. Deliver the event to application handlers or execute default actions.
5. Resume execution under DynamoRIO control.

### Signal Handling Flow Architecture
Title: Signal and Exception Handling Data Flow
```mermaid
graph TB
    subgraph "Application Execution"
        APP["Application Code"]
        CACHE["Code Cache Execution"]
        APP -->|instrumented| CACHE
    end
    
    subgraph "OS Kernel"
        SIGNAL["Signal/Exception Delivery"]
    end
    
    subgraph "DynamoRIO Signal/Exception System"
        INTERCEPT["Signal/Exception Interceptor"]
        MAIN_HANDLER["main_signal_handler (Unix)<br/>KiUserExceptionDispatcher (Win)"]
        TRANSLATE["Fault Translation<br/>recreate_app_state()"]
        DELIVER["Event Delivery<br/>execute_handler_from_cache()<br/>execute_handler_from_dispatch()"]
        DEFAULT["Default Action<br/>execute_default_from_cache()"]
    end
    
    subgraph "Application Handlers"
        APP_HANDLER["Application Signal/Exception Handler"]
    end
    
    SIGNAL -->|intercept| INTERCEPT
    INTERCEPT -->|entry point| MAIN_HANDLER
    MAIN_HANDLER -->|fault in cache?| TRANSLATE
    TRANSLATE -->|app handler registered?| DELIVER
    TRANSLATE -->|no handler| DEFAULT
    DELIVER -->|invoke| APP_HANDLER
    APP_HANDLER -->|return| CACHE
    DEFAULT -->|terminate/ignore| APP
    
    CACHE -.->|fault/signal| SIGNAL
```

**Sources:** [core/unix/signal.c:275-340](), [core/translate.c:1-100]()

---

## Unix Signal Handling

### Signal Interception and Registration

DynamoRIO registers a single handler (`main_signal_handler`) for all intercepted signals during initialization. Signal interception is controlled by options such as `intercept_all_signals`.

### Signal Metadata and Delivery Path
Title: Unix Signal Metadata and Registration
```mermaid
graph LR
    subgraph "Initialization"
        INIT["signal_thread_init()"]
        REGISTER["sigaction_syscall()"]
    end
    
    subgraph "Signal Metadata Structures"
        INFO["thread_sig_info_t"]
        SIGHAND["sighandler_t"]
        ACTIONS["action[MAX_SIGNUM]"]
        MASK["app_sigblocked"]
    end
    
    subgraph "Signal Delivery Path"
        KERNEL["Kernel Signal Delivery"]
        TRAMPOLINE["Signal Trampoline"]
        HANDLER["main_signal_handler()"]
    end
    
    INIT -->|initialize| INFO
    INIT -->|register| REGISTER
    INFO -->|contains| SIGHAND
    SIGHAND -->|stores| ACTIONS
    SIGHAND -->|stores| MASK
    
    KERNEL -->|invoke| TRAMPOLINE
    TRAMPOLINE -->|call| HANDLER
```

**Key Data Structures:**

| Structure | Location | Purpose |
|-----------|----------|---------|
| `thread_sig_info_t` | [core/unix/signal_private.h:59-125]() | Per-thread signal handling state. |
| `_kernel_sigaction_t` | [core/unix/signal_private.h:108-120]() | Kernel signal action structure. |
| `kernel_ucontext_t` | [core/unix/signal_private.h:154-190]() | Kernel's notion of ucontext (differs from glibc). |

**Sources:** [core/unix/signal.c:689-758](), [core/unix/signal_private.h:59-241]()

---

### main_signal_handler Flow

The `main_signal_handler` is the central entry point for all Unix signals and follows a complex decision tree to handle different scenarios.

Title: main_signal_handler Execution Flow
```mermaid
graph TB
    START["main_signal_handler(sig, siginfo, ucxt)"]
    GET_DC["get_thread_private_dcontext()"]
    CHECK_INIT["dcontext initialized?"]
    
    SAVE_STATE["Save signal frame to mcontext"]
    TRANSLATE["Fault in code cache?"]
    RECREATE["recreate_app_state()<br/>translate to app PC"]
    
    CHECK_HANDLER["Application handler<br/>registered?"]
    SYNC_FAULT["Synchronous fault?<br/>SIGSEGV/SIGILL/etc"]
    
    EXEC_HANDLER["execute_handler_from_cache()<br/>or execute_handler_from_dispatch()"]
    EXEC_DEFAULT["execute_default_from_cache()<br/>or execute_default_from_dispatch()"]
    
    SPECIAL["handle_suspend_signal()<br/>handle_nudge_signal()<br/>handle_alarm()"]
    
    RETURN["Return to application or<br/>enter d_r_dispatch()"]
    
    START --> GET_DC
    GET_DC --> CHECK_INIT
    CHECK_INIT -->|no| SPECIAL
    CHECK_INIT -->|yes| SAVE_STATE
    SAVE_STATE --> TRANSLATE
    TRANSLATE -->|yes| RECREATE
    TRANSLATE -->|no| RECREATE
    RECREATE --> CHECK_HANDLER
    CHECK_HANDLER -->|yes| EXEC_HANDLER
    CHECK_HANDLER -->|no| SYNC_FAULT
    SYNC_FAULT -->|yes| EXEC_DEFAULT
    SYNC_FAULT -->|no| SPECIAL
    EXEC_HANDLER --> RETURN
    EXEC_DEFAULT --> RETURN
    SPECIAL --> RETURN
```

**Sources:** [core/unix/signal.c:275-340](), [core/translate.c:1-50]()

---

### Signal Frame and Floating Point State

DynamoRIO preserves the complete kernel signal frame to enable transparent delivery to application handlers. On x86, it must handle `xsave` and `xrestore` alignment and dynamically size `kernel_xstate_t` [core/unix/signal_linux_x86.c:57-58]().

On ARM, DynamoRIO handles a kernel bug where the VFP frame might be offset if `CONFIG_IWMMXT` is enabled but hardware is absent [core/unix/signal_linux_arm.c:85-98](). It uses `vfp_is_offset` to track this [core/unix/signal_linux_arm.c:101]().

**Signal Frame Components:**

| Field | Type | Purpose |
|-------|------|---------|
| `uc_mcontext` | `sigcontext_t` | Full CPU context at signal time [core/unix/signal_private.h:159](). |
| `uc_sigmask` | `kernel_sigset_t` | Signal mask at time of delivery [core/unix/signal_private.h:160](). |
| `fpstate` | `kernel_fpstate_t*` | Floating point/SIMD state [core/unix/include/sigcontext.h:163](). |

**Sources:** [core/unix/signal_private.h:154-190](), [core/unix/include/sigcontext.h:96-166](), [core/unix/signal_linux_x86.c:190-210]()

---

### Synchronous vs Asynchronous Signals

DynamoRIO distinguishes between synchronous (fault-like) and asynchronous (interrupt-like) signals.

**Synchronous Signals (Faults):**
- `SIGSEGV`, `SIGBUS`, `SIGILL`, `SIGFPE`, `SIGTRAP`.
- Tracked via `can_always_delay[]` array, where these are marked `false` [core/unix/signal.c:135](), [core/unix/signal_macos.c:85-119]().
- Require fault translation if they occur in the code cache.

**Asynchronous Signals:**
- `SIGALRM`, `SIGINT`, `SIGTERM`, `SIGUSR1/2`.
- Marked `true` in `can_always_delay[]` [core/unix/signal_macos.c:85-119]().
- Can be delayed or rerouted to other threads.

**Sources:** [core/unix/signal.c:135-145](), [core/unix/signal_macos.c:85-119]()

---

## Windows Exception Handling

On Windows, DynamoRIO intercepts exceptions through the kernel exception dispatcher (`KiUserExceptionDispatcher`) and APCs through `KiUserApcDispatcher`.

**Interception Points:**
- `exception_pc`: Trampoline for exception dispatcher.
- `apc_pc`: Trampoline for APC dispatcher.
- `callback_pc`: Trampoline for user-mode callback dispatcher.

**Sources:** [core/win32/os.c:1-100](), [core/unix/os.c:70-100]() (Note: Windows implementation details are in `core/win32/`, but logic parallels Unix signal interception).

---

## Fault Translation

Fault translation converts code cache addresses back to original application addresses when exceptions/signals occur in instrumented code.

### Translation Process
Title: PC Translation Logic
```mermaid
graph TB
    FAULT["Fault at cache_pc"]
    LOOKUP["fragment_lookup(cache_pc)"]
    FRAGMENT["fragment_t found"]
    TAG["Get fragment->tag (app PC)"]
    
    CHECK_INLINE["Check if inline stub"]
    DECODE["Decode instructions"]
    OFFSET["Calculate offset in fragment"]
    TRANSLATE["Translate to app_pc"]
    
    MC["Update mcontext_t"]
    DELIVER["Ready for delivery"]
    
    FAULT --> LOOKUP
    LOOKUP --> FRAGMENT
    FRAGMENT --> TAG
    TAG --> CHECK_INLINE
    CHECK_INLINE -->|not inline| DECODE
    CHECK_INLINE -->|inline stub| TRANSLATE
    DECODE --> OFFSET
    OFFSET --> TRANSLATE
    TRANSLATE --> MC
    MC --> DELIVER
```

**Key Functions:**
- `recreate_app_state()`: Main entry point for rebuilding application state [core/translate.c:1-50]().
- `sigcontext_to_mcontext_simd()`: Architecture-specific SIMD state translation [core/unix/signal_macos.c:152-185](), [core/unix/signal_linux_arm.c:104-115]().

**Sources:** [core/translate.c:1-100](), [core/unix/signal_macos.c:152-185](), [core/unix/signal_linux_arm.c:104-115]()

---

## Context Recreation

Context recreation builds a proper application context (register state, flags, PC) for delivery to application handlers.

**Cross-platform Field Access:**
DynamoRIO uses macros like `SC_XIP`, `SC_XSP`, and `SC_XFLAGS` to abstract away OS-specific naming (e.g., `__ss.__rip` on macOS vs `rip` on Linux) [core/unix/os_public.h:95-187]().

| Macro | x86_64 (Linux) | AArch64 (Linux) |
|-------|----------------|-----------------|
| `SC_XIP` | `rip` | `pc` |
| `SC_XSP` | `rsp` | `sp` |
| `SC_XAX` | `rax` | `regs[0]` (as `SC_R0`) |
| `SC_LR` | N/A | `regs[30]` |

**Sources:** [core/unix/os_public.h:95-187](), [core/unix/signal_private.h:154-190]()

---

## Signal/Exception Delivery

### Delivery to Application Handlers

DynamoRIO delivers signals/exceptions to application handlers while maintaining control over execution.

Title: Signal Delivery and Sigreturn Interception
```mermaid
graph TB
    START["Ready to deliver event"]
    CHECK_HANDLER["Application handler<br/>registered?"]
    
    FROM_CACHE["execute_handler_from_cache()"]
    FROM_DISPATCH["execute_handler_from_dispatch()"]
    
    BUILD_FRAME["Build signal/exception frame<br/>on app stack"]
    SETUP_CONTEXT["Set context for handler entry"]
    
    NATIVE["Execute handler natively"]
    RETURN["Handler returns"]
    
    SIGRET_UNIX["sigreturn syscall (Unix)"]
    CONTINUE_WIN["NtContinue (Windows)"]
    
    INTERCEPT["Intercept return"]
    RESUME["Resume under DR control"]
    
    START --> CHECK_HANDLER
    CHECK_HANDLER -->|from cache| FROM_CACHE
    CHECK_HANDLER -->|from dispatch| FROM_DISPATCH
    
    FROM_CACHE --> BUILD_FRAME
    FROM_DISPATCH --> BUILD_FRAME
    
    BUILD_FRAME --> SETUP_CONTEXT
    SETUP_CONTEXT --> NATIVE
    NATIVE --> RETURN
    
    RETURN -->|Unix| SIGRET_UNIX
    RETURN -->|Windows| CONTINUE_WIN
    
    SIGRET_UNIX --> INTERCEPT
    CONTINUE_WIN --> INTERCEPT
    INTERCEPT --> RESUME
```

**Key Mechanisms:**
- **App Stack Usage**: If the app registered an alternate stack (`sigaltstack`), DR uses it via `USE_APP_SIGSTACK` [core/unix/signal.c:184-187]().
- **Restorer**: On Linux x86, the kernel uses a `restorer` field in `sigaction` to return from the handler [core/unix/signal_private.h:112]().

**Sources:** [core/unix/signal.c:176-187](), [core/unix/signal_private.h:108-120](), [core/unix/os.c:147-164]()

---

## Special Signal/Exception Scenarios

### DynamoRIO Internal Signals

DynamoRIO uses internal signals for thread management:
- `SUSPEND_SIGNAL`: Used to suspend threads for synchronization [core/unix/os_private.h:105-106]().
- `NUDGESIG_SIGNUM`: Used for external "nudge" notifications.

When a thread is suspended, its state is saved in `suspended_sigcxt` within `os_thread_data_t` [core/unix/os_private.h:174]().

**Sources:** [core/unix/os_private.h:140-202](), [core/unix/signal.c:138-142]()

---

### Self-Modifying Code

Self-modifying code triggers faults (e.g., `SIGSEGV` or `SIGILL`) if the code cache is not synchronized with the original application memory. DynamoRIO intercepts these faults, flushes the affected fragments, and re-translates the execution point [suite/tests/security-common/selfmod.c:91-104]().

**Sources:** [suite/tests/security-common/selfmod.c:91-104](), [core/unix/signal.c:77-79]()

---

# Page: System Call Interception

# System Call Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/samples/cbr.c](api/samples/cbr.c)
- [api/samples/strace.c](api/samples/strace.c)
- [core/dispatch.c](core/dispatch.c)
- [core/dynamo.c](core/dynamo.c)
- [core/globals.h](core/globals.h)
- [core/os_shared.h](core/os_shared.h)
- [core/synch.c](core/synch.c)
- [core/unix/include/close_range.h](core/unix/include/close_range.h)
- [core/unix/include/syscall.h](core/unix/include/syscall.h)
- [core/unix/include/syscall_linux_arm.h](core/unix/include/syscall_linux_arm.h)
- [core/unix/include/syscall_linux_uapi.h](core/unix/include/syscall_linux_uapi.h)
- [core/unix/include/syscall_linux_x86.h](core/unix/include/syscall_linux_x86.h)
- [core/unix/os.c](core/unix/os.c)
- [core/unix/os_exports.h](core/unix/os_exports.h)
- [core/unix/os_private.h](core/unix/os_private.h)
- [core/unix/os_public.h](core/unix/os_public.h)
- [core/unix/signal.c](core/unix/signal.c)
- [core/unix/signal_macos.c](core/unix/signal_macos.c)
- [core/unix/signal_private.h](core/unix/signal_private.h)
- [core/unix/stackdump.c](core/unix/stackdump.c)
- [core/win32/callback.c](core/win32/callback.c)
- [core/win32/os.c](core/win32/os.c)
- [core/win32/os_exports.h](core/win32/os_exports.h)
- [core/win32/os_private.h](core/win32/os_private.h)
- [core/win32/syscall.c](core/win32/syscall.c)
- [core/win32/syscallx.h](core/win32/syscallx.h)
- [suite/tests/client-interface/abort.c](suite/tests/client-interface/abort.c)
- [suite/tests/client-interface/cbr-retarget.c](suite/tests/client-interface/cbr-retarget.c)
- [suite/tests/client-interface/cbr.dll.c](suite/tests/client-interface/cbr.dll.c)
- [suite/tests/client-interface/cbr2.dll.c](suite/tests/client-interface/cbr2.dll.c)
- [suite/tests/client-interface/cbr3.c](suite/tests/client-interface/cbr3.c)
- [suite/tests/client-interface/cbr3.dll.c](suite/tests/client-interface/cbr3.dll.c)
- [suite/tests/client-interface/cbr4.c](suite/tests/client-interface/cbr4.c)
- [suite/tests/client-interface/cbr4.dll.c](suite/tests/client-interface/cbr4.dll.c)
- [suite/tests/client-interface/flush.c](suite/tests/client-interface/flush.c)
- [suite/tests/client-interface/flush.dll.c](suite/tests/client-interface/flush.dll.c)
- [suite/tests/client-interface/flush.template](suite/tests/client-interface/flush.template)
- [suite/tests/client-interface/strace.c](suite/tests/client-interface/strace.c)
- [suite/tests/client-interface/strace.dll.c](suite/tests/client-interface/strace.dll.c)
- [suite/tests/client-interface/strace.template](suite/tests/client-interface/strace.template)
- [suite/tests/client-interface/syscall.dll.c](suite/tests/client-interface/syscall.dll.c)

</details>



## Purpose and Scope

This page describes DynamoRIO's system call interception mechanisms, which enable DR to observe and potentially modify all system calls made by the application. System call interception is essential for maintaining control over the application, as system calls represent direct interaction with the kernel that could otherwise bypass DR's instrumentation.

For information about signal and exception handling (which uses separate mechanisms), see [5.3](). For callback and APC interception on Windows, see the callback handling in [5.2]().

## Architecture Overview

System call interception differs significantly between Windows and Unix platforms due to fundamental differences in how system calls are invoked:

- **Windows**: System calls go through `ntdll.dll` wrappers, allowing DR to intercept at the wrapper level using trampolines and landing pads.
- **Unix/Linux**: System calls use direct instructions (`int 0x80`, `syscall`, `sysenter`), requiring instruction-level interception or vsyscall/vdso hooking.

### Interception Control Flow

The following diagram bridges the high-level interception logic to the specific code entities responsible for the transition from application space to DynamoRIO control.

**System Call Entry and Dispatch Logic**
```mermaid
graph TB
    subgraph "Application Space"
        APP_CODE["Application Code"]
        NTDLL_WRAP["ntdll.dll Wrappers<br/>(NtCreateFile, etc)"]
        SYSCALL_INSTR["Direct Syscall Instruction<br/>(syscall/sysenter/int 0x80)"]
    end

    subgraph "Interception Layer (Code Entity Space)"
        TRAMP["DR Trampolines<br/>(syscall_trampolines_start)"]
        LANDING["Landing Pads<br/>(interception_code_array)"]
        OS_HOOK["OS Hooks<br/>(vsyscall_syscall_end_pc)"]
    end

    subgraph "DR Runtime (Code Entity Space)"
        PRE_EVENT["Pre-Syscall Dispatcher<br/>handle_pre_system_call"]
        POST_EVENT["Post-Syscall Dispatcher<br/>handle_post_system_call"]
        DISPATCH["Main Loop<br/>d_r_dispatch"]
    end

    APP_CODE --> NTDLL_WRAP
    NTDLL_WRAP --> TRAMP
    TRAMP --> LANDING
    LANDING --> PRE_EVENT
    
    APP_CODE --> SYSCALL_INSTR
    SYSCALL_INSTR --> OS_HOOK
    OS_HOOK --> PRE_EVENT
    
    PRE_EVENT -->|"Execute Syscall"| KERNEL["Kernel"]
    KERNEL --> POST_EVENT
    POST_EVENT --> DISPATCH
```

Sources: [core/win32/callback.c:89-117](), [core/unix/os.c:411-436](), [core/dispatch.c:131-160]()

## Windows System Call Interception

### Trampoline and Landing Pad Architecture

Windows uses a two-stage interception approach to maintain compatibility and avoid issues with self-protection. DR redirects the beginning of `ntdll.dll` system call wrappers to landing pads located near the DynamoRIO library.

- `interception_code_array`: A 4KB-aligned static buffer used to house the landing pads and interception logic [core/win32/callback.c:96]().
- **Landing Pads**: These are intermediate jump targets. They are placed in a static array rather than the heap to ensure they are within reach of relative jumps from the `ntdll` hooks [core/win32/callback.c:89-95]().
- **Interception Buffer**: This region is write-protected after initialization to prevent application tampering [core/win32/callback.c:94]().

Sources: [core/win32/callback.c:89-117](), [core/win32/callback.c:103-118]()

### System Call Number Detection

Because Windows system call numbers change between service packs and OS versions, DynamoRIO maintains a complex detection system.

**Detection Mechanisms**
```mermaid
graph LR
    SYSCALL_C["core/win32/syscall.c"]
    SYSCALLX_H["core/win32/syscallx.h"]
    
    subgraph "Static Mapping"
        W10_X64["windows_10_1803_x64_syscalls"]
        W10_WOW["windows_10_1803_wow64_syscalls"]
    end
    
    subgraph "Dynamic Detection"
        UNKNOWN["windows_unknown_syscalls"]
    end

    SYSCALLX_H -->|"Macro Expansion"| W10_X64
    SYSCALLX_H -->|"Macro Expansion"| W10_WOW
    SYSCALL_C -->|"Wrapper Parsing"| UNKNOWN
```

- **Static Tables**: Generated via `syscallx.h` macros for known OS versions [core/win32/syscall.c:88-97]().
- **Dynamic Wrapper Reading**: To support unknown Windows versions, DR parses the `ntdll` wrappers at runtime to extract the system call number from the `mov eax, <imm>` instruction [core/win32/syscall.c:99-105]().
- **Sygate Compatibility**: DR handles specialized return addresses for verification-heavy environments using `sysenter_ret_address` and `KiFastSystemCallRet_address` [core/win32/syscall.c:63-68]().

Sources: [core/win32/syscall.c:49-76](), [core/win32/syscall.c:112-141](), [core/win32/syscallx.h:1-47]()

## Unix System Call Interception

### Direct Instruction and vdso Handling

On Unix, system calls are intercepted by catching the execution of instructions like `syscall` or `int 0x80` within the code cache, or by hooking the kernel-provided vdso/vsyscall pages.

- `vsyscall_page_start`: Marks the start of the vsyscall page [core/unix/os.c:123]().
- `vsyscall_syscall_end_pc`: Tracks the PC immediately following a syscall instruction to manage control flow return [core/unix/os.c:125]().
- **vdso Hooking**: Modern Linux kernels provide the `[vdso]` mapping. DR identifies this via `/proc/self/maps` and hooks the entry points to ensure transparency [core/unix/os.c:89-100]().

Sources: [core/unix/os.c:121-130](), [core/unix/os.c:41-50]()

### System Call Exit Linkstubs

When a fragment in the code cache contains a system call, DR uses specialized linkstubs to handle the exit and transition back to the DR runtime.

- `LINK_NI_SYSCALL_ALL`: A flag used in `dcontext->last_exit->flags` to indicate the thread exited due to a system call [core/dispatch.c:116-117]().
- `EXIT_REASON_NI_SYSCALL_INT_0x81/0x82`: Specific exit reasons for non-ignorable system calls on x86 [core/dispatch.c:119-121]().

Sources: [core/dispatch.c:113-123]()

## System Call Event Model

### Pre and Post Syscall Events

DynamoRIO provides a structured event model for clients to monitor system calls.

| Event Type | Registration Function | Code Location |
|:---|:---|:---|
| Filter | `dr_register_filter_syscall_event` | `api/docs/intro.dox` |
| Pre-Syscall | `dr_register_pre_syscall_event` | `core/dispatch.c` |
| Post-Syscall | `dr_register_post_syscall_event` | `core/dispatch.c` |

**Dispatch Handling Flow**
1. **Entry**: The thread exits the cache and enters `d_r_dispatch` [core/dispatch.c:132]().
2. **Identification**: `exited_due_to_ni_syscall` checks if the exit was for a system call [core/dispatch.c:114]().
3. **Post-Processing**: `handle_post_system_call` is invoked to trigger client callbacks and update DR state [core/dispatch.c:93]().
4. **Context Recovery**: On Unix/x86, `os_clone_post` may be called if the syscall was a thread creation [core/dispatch.c:143]().

Sources: [core/dispatch.c:88-123](), [core/dispatch.c:131-160]()

### Special System Call Handling

Certain system calls require DR to perform internal state updates to remain transparent:

- **Memory Mapping**: `mmap`, `munmap`, and `mprotect` trigger updates to DR's virtual memory area (VMA) tracking [core/unix/os.c:54-66]().
- **Thread Creation**: `clone` or `NtCreateThread` require DR to initialize a new `dcontext_t` for the child thread [core/unix/os.c:123-130]().
- **Process Termination**: `NtTerminateProcess` or `exit_group` triggers the `dynamo_detaching_flag` or cleanup sequences [core/win32/os.c:128]().

Sources: [core/unix/os.c:51-70](), [core/win32/os.c:123-130](), [core/dispatch.c:142-144]()

## Data Structures and Variables

Key variables used in the interception infrastructure:

- `interception_code`: Pointer to the base of the allocated interception buffer [core/win32/callback.c:103]().
- `syscall_trampolines_start`: Start address of the generic syscall interception stubs [core/win32/callback.c:116]().
- `wow64_syscall_stack`: A dedicated stack used for making system calls from the WOW64 layer to avoid application stack corruption [core/win32/os.c:103]().
- `initstack_mutex`: A spinlock used when threads are transitioning between application and DR stacks [core/dynamo.c:172]().

Sources: [core/win32/callback.c:103-118](), [core/win32/os.c:96-105](), [core/dynamo.c:169-174]()

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CTestConfig.cmake](CTestConfig.cmake)
- [api/docs/bt.dox](api/docs/bt.dox)
- [api/docs/intro.dox](api/docs/intro.dox)
- [api/docs/release.dox](api/docs/release.dox)
- [api/docs/samples.dox](api/docs/samples.dox)
- [api/samples/CMakeLists.txt](api/samples/CMakeLists.txt)
- [api/samples/ssljack.c](api/samples/ssljack.c)
- [core/CMakeLists.txt](core/CMakeLists.txt)
- [make/DynamoRIOConfig.cmake.in](make/DynamoRIOConfig.cmake.in)
- [make/copy.bat](make/copy.bat)
- [make/package.cmake](make/package.cmake)
- [make/policies.cmake](make/policies.cmake)
- [make/utils.cmake](make/utils.cmake)
- [make/utils_exposed.cmake](make/utils_exposed.cmake)
- [suite/nightly.cmake](suite/nightly.cmake)
- [suite/runsuite.cmake](suite/runsuite.cmake)
- [suite/runsuite_common_post.cmake](suite/runsuite_common_post.cmake)
- [suite/runsuite_common_pre.cmake](suite/runsuite_common_pre.cmake)
- [suite/runsuite_wrapper.pl](suite/runsuite_wrapper.pl)
- [suite/tests/CMakeLists.txt](suite/tests/CMakeLists.txt)

</details>



This page describes DynamoRIO's CMake-based build system and test infrastructure. It covers how the project is configured, compiled, tested, and packaged for distribution across multiple platforms and architectures.

For information about using DynamoRIO in your own projects, see the client API documentation. For information about the CI/CD pipeline configuration files themselves (.yml files), see the repository root.

## Overview

DynamoRIO uses CMake (minimum version 3.14) as its build system generator and CTest for test execution [CMakeLists.txt:48-50](). The build system supports multiple platforms (Windows, Linux, macOS, Android) and architectures (x86, x64, ARM, AArch64, RISC-V) [api/docs/intro.dox:43-53]().

The test infrastructure is organized around `runsuite.cmake`, which orchestrates multiple build configurations and test runs [suite/runsuite.cmake:34-43](). For continuous integration, `runsuite_wrapper.pl` wraps the test suite and provides additional CI-specific functionality like output parsing and failure analysis [suite/runsuite_wrapper.pl:33-44]().

**Key Components:**
- **CMakeLists.txt**: Root build configuration [CMakeLists.txt:1-120]()
- **suite/runsuite.cmake**: Test suite orchestration [suite/runsuite.cmake:1-100]()
- **suite/runsuite_wrapper.pl**: CI wrapper script [suite/runsuite_wrapper.pl:1-100]()
- **make/package.cmake**: Package generation [make/package.cmake:1-50]()
- **make/DynamoRIOConfig.cmake.in**: Exported configuration for clients [make/DynamoRIOConfig.cmake.in:1-110]()

## CMake Build System Architecture

```mermaid
graph TB
    subgraph "Build System Entry Points"
        ROOT["CMakeLists.txt<br/>Root configuration"]
        CORE_CMAKE["core/CMakeLists.txt<br/>Core library"]
        SAMPLES_CMAKE["api/samples/CMakeLists.txt<br/>Sample clients"]
    end
    
    subgraph "Configuration and Utilities"
        POLICIES["make/policies.cmake<br/>CMake policy settings"]
        UTILS["make/utils.cmake<br/>Build utilities"]
        UTILS_EXPOSED["make/utils_exposed.cmake<br/>Exported utilities"]
    end
    
    subgraph "Generated Files"
        CONFIG_H["configure.h<br/>C preprocessor config"]
        DR_CONFIG["DynamoRIOConfig.cmake<br/>Export configuration"]
        AARCH64_GEN["AArch64 codec headers<br/>dr_ir_opcodes_aarch64.h"]
        RISCV64_GEN["RISC-V codec headers<br/>dr_ir_opcodes_riscv64.h"]
    end
    
    subgraph "Build Outputs"
        DYNAMORIO_LIB["dynamorio.dll/so<br/>Core library"]
        DRRUN["drrun<br/>Launcher tool"]
        SAMPLES["Sample clients<br/>bbcount, memtrace, etc"]
    end
    
    ROOT -->|includes| POLICIES
    ROOT -->|includes| UTILS
    ROOT -->|adds subdirectory| CORE_CMAKE
    
    CORE_CMAKE -->|builds| DYNAMORIO_LIB
    CORE_CMAKE -->|generates| AARCH64_GEN
    CORE_CMAKE -->|generates| RISCV64_GEN
    
    SAMPLES_CMAKE -->|builds| SAMPLES
    
    ROOT -->|exports| DR_CONFIG
    DR_CONFIG -->|includes| UTILS_EXPOSED
```

**Sources:** [CMakeLists.txt:48-140](), [core/CMakeLists.txt:66-114](), [make/DynamoRIOConfig.cmake.in:32-110]()

### Root CMakeLists.txt Configuration

The root `CMakeLists.txt` handles project-wide configuration, including policy setup via `make/policies.cmake` [CMakeLists.txt:52](). It manages architecture detection and sets global variables like `X64` or `DEBUG` [CMakeLists.txt:122-130]().

**Key Variables Set:**
- `X64`: Set if building for 64-bit architectures [make/utils.cmake:126-128]().
- `DEBUG`: Enables assertions and logging [CMakeLists.txt:69-73]().
- `CMAKE_BUILD_TYPE`: Standard CMake build type (Debug, Release, RelWithDebInfo) [CMakeLists.txt:114-120]().

**Sources:** [CMakeLists.txt:48-131](), [make/utils.cmake:114-131]()

### Build Options and Configuration

The build system exposes numerous options through CMake cache variables:

**Major Options:**
- `BUILD_PACKAGE`: Build for packaging purposes, performing glibc checks [CMakeLists.txt:163]().
- `DISABLE_FORMAT_CHECKS`: Disable clang-format and style checks [CMakeLists.txt:124-131]().
- `OPTIMIZE_SAMPLES`: Build samples with optimizations to increase clean call inlining [api/samples/CMakeLists.txt:112-115]().

**Sources:** [CMakeLists.txt:124-163](), [api/samples/CMakeLists.txt:112-120]()

### Generated Files and Code Generation

Several files are generated during the build configuration:

1. **AArch64 Codec Files**: Opcode and ISA feature headers generated via `make/CMake_aarch64_gen_codec.cmake` [core/CMakeLists.txt:66-89]().
2. **RISC-V Codec Files**: Opcode and macro headers generated via `make/CMake_riscv64_gen_codec.cmake` [core/CMakeLists.txt:91-114]().
3. **Windows Event Files**: Generated via `make/CMake_events.cmake` [core/CMakeLists.txt:47-58]().
4. **Export Configuration**: `DynamoRIOConfig.cmake` is generated from a template to support `find_package()` [make/DynamoRIOConfig.cmake.in:32-56]().

**Sources:** [core/CMakeLists.txt:47-114](), [make/DynamoRIOConfig.cmake.in:32-56]()

## Test Suite Infrastructure

The test suite is built on CTest and uses a multi-layered script approach for flexibility and reusability.

```mermaid
graph TB
    subgraph "Test Suite Entry Points"
        RUNSUITE_WRAPPER["runsuite_wrapper.pl<br/>CI driver script"]
        CTEST_CMD["ctest -S runsuite.cmake"]
    end
    
    subgraph "Core Test Scripts"
        RUNSUITE_CMAKE["runsuite.cmake<br/>Main test orchestration"]
        COMMON_PRE["runsuite_common_pre.cmake<br/>Setup and arg parsing"]
    end
    
    subgraph "Configuration"
        TEST_ARGS["Script arguments:<br/>automated_ci, long, debug_only"]
        BASE_CACHE["Base cache variables:<br/>BUILD_TESTS<br/>TEST_LONG"]
    end
    
    subgraph "Test Execution"
        CTEST_TEST["ctest_test()<br/>Run test suite"]
        MAIN_RUN_LIST["main_run_list<br/>suite/tests/CMakeLists.txt"]
    end
    
    RUNSUITE_WRAPPER -->|executes| CTEST_CMD
    CTEST_CMD -->|includes| COMMON_PRE
    COMMON_PRE -->|processes| TEST_ARGS
    
    RUNSUITE_CMAKE -->|includes| COMMON_PRE
    RUNSUITE_CMAKE -->|configures| MAIN_RUN_LIST
    MAIN_RUN_LIST -->|defines runs| CTEST_TEST
```

**Sources:** [suite/runsuite_wrapper.pl:159-160](), [suite/runsuite.cmake:43-56](), [suite/tests/CMakeLists.txt:102-142]()

### Test Suite Script Arguments

The test scripts accept various arguments to control behavior:

- `automated_ci`: Enable CI-specific behaviors [suite/runsuite.cmake:57-58]().
- `long`: Run extended test suite [suite/runsuite_common_pre.cmake:125-127]().
- `debug_only`: Only build debug configurations [suite/runsuite.cmake:78-79]().
- `32_only` / `64_only`: Limit architecture builds [suite/runsuite_common_pre.cmake:135-140]().

**Sources:** [suite/runsuite.cmake:56-85](), [suite/runsuite_common_pre.cmake:88-144]()

### Runtime Option Testing

DynamoRIO tests are run with various runtime options defined in `suite/tests/CMakeLists.txt`. The `main_run_list` contains combinations such as `-code_api`, `-opt_memory`, and `-thread_private` [suite/tests/CMakeLists.txt:102-135](). Tests are filtered by OS and architecture (e.g., `WIN::`, `LIN::`, `X86::`) [suite/tests/CMakeLists.txt:89-96]().

**Sources:** [suite/tests/CMakeLists.txt:74-142]()

## Continuous Integration Wrapper

The `runsuite_wrapper.pl` script provides CI-specific functionality, acting as a driver for automated CI [suite/runsuite_wrapper.pl:33-35]().

### Wrapper Responsibilities

1. **Output Handling**: Uses a tee mechanism to provide incremental output and avoid CI timeouts [suite/runsuite_wrapper.pl:87-89]().
2. **Package Support**: Can trigger package builds via `make/package.cmake` [suite/runsuite_wrapper.pl:121-147]().
3. **Failure Analysis**: Maintains ignore lists for known flaky tests on different platforms (e.g., AArch64) [suite/runsuite_wrapper.pl:178-200]().

**Sources:** [suite/runsuite_wrapper.pl:87-169]()

## Package Generation

Package generation is handled by `make/package.cmake` and CPack. The distribution includes the core DynamoRIO libraries (debug and release for 32/64-bit), header files, and sample clients [api/docs/release.dox:56-92]().

### Client Build Integration

External projects use `DynamoRIOConfig.cmake` to integrate. The primary functions provided are:
- `configure_DynamoRIO_client()`: For building DR clients [make/DynamoRIOConfig.cmake.in:55]().
- `configure_DynamoRIO_standalone()`: For using DR as a standalone library [make/DynamoRIOConfig.cmake.in:65]().
- `use_DynamoRIO_extension()`: To link with extensions like `drmgr` or `drx` [api/samples/CMakeLists.txt:158-160]().

**Sources:** [make/DynamoRIOConfig.cmake.in:34-124](), [api/samples/CMakeLists.txt:155-170]()

---

For details on the build system, see [CMake Build System](#6.1).
For details on the test suite, see [Test Suite Infrastructure](#6.2).
For details on CI, see [Continuous Integration](#6.3).
For details on packaging, see [Package Generation](#6.4).

---

# Page: CMake Build System

# CMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [api/docs/API.doxy](api/docs/API.doxy)
- [api/docs/CMakeLists.txt](api/docs/CMakeLists.txt)
- [api/docs/CMake_doxyfile.cmake](api/docs/CMake_doxyfile.cmake)
- [api/docs/CMake_rundoxygen.cmake](api/docs/CMake_rundoxygen.cmake)
- [api/docs/bt.dox](api/docs/bt.dox)
- [api/docs/intro.dox](api/docs/intro.dox)
- [api/docs/release.dox](api/docs/release.dox)
- [api/docs/samples.dox](api/docs/samples.dox)
- [api/samples/CMakeLists.txt](api/samples/CMakeLists.txt)
- [api/samples/ssljack.c](api/samples/ssljack.c)
- [clients/drcachesim/tests/allasm-scattergather-basic-counts-aarch64.templatex](clients/drcachesim/tests/allasm-scattergather-basic-counts-aarch64.templatex)
- [clients/drcachesim/tests/allasm_scattergather_aarch64.asm](clients/drcachesim/tests/allasm_scattergather_aarch64.asm)
- [clients/drcachesim/tests/burst_replaceall.cpp](clients/drcachesim/tests/burst_replaceall.cpp)
- [clients/drcachesim/tests/offline-allasm-scattergather-basic-counts-aarch64.templatex](clients/drcachesim/tests/offline-allasm-scattergather-basic-counts-aarch64.templatex)
- [clients/drcachesim/tests/offline-burst_replaceall.templatex](clients/drcachesim/tests/offline-burst_replaceall.templatex)
- [clients/drcachesim/tests/scattergather-aarch64.templatex](clients/drcachesim/tests/scattergather-aarch64.templatex)
- [core/CMakeLists.txt](core/CMakeLists.txt)
- [ext/drx/scatter_gather_aarch64.c](ext/drx/scatter_gather_aarch64.c)
- [ext/drx/scatter_gather_shared.c](ext/drx/scatter_gather_shared.c)
- [ext/drx/scatter_gather_shared.h](ext/drx/scatter_gather_shared.h)
- [make/DynamoRIOConfig.cmake.in](make/DynamoRIOConfig.cmake.in)
- [make/cpp2asm_support.cmake](make/cpp2asm_support.cmake)
- [make/policies.cmake](make/policies.cmake)
- [make/utils.cmake](make/utils.cmake)
- [make/utils_exposed.cmake](make/utils_exposed.cmake)
- [suite/tests/CMakeLists.txt](suite/tests/CMakeLists.txt)
- [suite/tests/client-interface/drx-scattergather-aarch64.cpp](suite/tests/client-interface/drx-scattergather-aarch64.cpp)
- [suite/tests/client-interface/drx-scattergather-aarch64.templatex](suite/tests/client-interface/drx-scattergather-aarch64.templatex)

</details>



## Purpose and Scope

This document describes DynamoRIO's CMake-based build system, including its structure, configuration options, target definitions, and the mechanisms for building the core runtime, clients, tools, and extensions. It covers how the build system detects platforms and architectures, generates code, sets compiler flags, and exports targets for external projects.

For information about running the test suite, see [Test Suite Infrastructure](#6.2). For package creation, see [Package Generation](#6.4).

## Build System Structure

The DynamoRIO build system is organized as a hierarchy of CMake files, with the root [CMakeLists.txt:1-3000]() orchestrating the overall build and subdirectories containing component-specific build logic.

```mermaid
graph TB
    ROOT["CMakeLists.txt<br/>(Root)"]
    POLICIES["make/policies.cmake<br/>(CMake Policies)"]
    UTILS["make/utils.cmake<br/>(Utility Functions)"]
    
    CORE_CMAKE["core/CMakeLists.txt<br/>(Core Library)"]
    TOOLS_CMAKE["tools/CMakeLists.txt<br/>(drrun, drconfig, etc.)"]
    LIB_UTILS["libutil/CMakeLists.txt<br/>(drconfiglib, drfrontendlib)"]
    API_CMAKE["api/samples/CMakeLists.txt<br/>(Sample Clients)"]
    CLIENTS_CMAKE["clients/*/CMakeLists.txt<br/>(drcov, etc.)"]
    
    EVENTS_CMAKE["make/CMake_events.cmake<br/>(Event Log Generation)"]
    AARCH64_GEN["make/CMake_aarch64_gen_codec.cmake<br/>(AArch64 Code Gen)"]
    RISCV64_GEN["make/CMake_riscv64_gen_codec.cmake<br/>(RISC-V Code Gen)"]
    
    CONFIG_IN["make/DynamoRIOConfig.cmake.in<br/>(External Project Support)"]
    CONFIG_H["make/configure.cmake.h<br/>(Configuration Header)"]
    
    ROOT --> POLICIES
    ROOT --> UTILS
    ROOT --> CONFIG_H
    ROOT --> CORE_CMAKE
    ROOT --> TOOLS_CMAKE
    ROOT --> LIB_UTILS
    ROOT --> API_CMAKE
    ROOT --> CLIENTS_CMAKE
    
    CORE_CMAKE --> EVENTS_CMAKE
    CORE_CMAKE --> AARCH64_GEN
    CORE_CMAKE --> RISCV64_GEN
    
    ROOT --> CONFIG_IN
```

**Key Build Files:**

| File | Purpose |
|------|---------|
| `CMakeLists.txt` | Root build configuration, options, platform detection [CMakeLists.txt:1-121]() |
| `core/CMakeLists.txt` | Core `dynamorio` library build [core/CMakeLists.txt:1-40]() |
| `make/DynamoRIOConfig.cmake.in` | Exported configuration for external projects [make/DynamoRIOConfig.cmake.in:1-110]() |
| `make/utils.cmake` | Internal utility functions [make/utils.cmake:1-33]() |
| `make/utils_exposed.cmake` | Utility functions exposed to clients [make/utils.cmake:33-34]() |
| `make/policies.cmake` | CMake policy settings [CMakeLists.txt:52-53]() |

Sources: [CMakeLists.txt:1-121](), [core/CMakeLists.txt:1-40](), [make/DynamoRIOConfig.cmake.in:1-110](), [make/utils.cmake:1-34]()

## Configuration Options and Variables

The build system defines numerous configuration options that control what gets built and how. These are set via CMake cache variables.

### Core Configuration Options

```mermaid
graph TB
    subgraph "User-Visible Options"
        DEBUG["DEBUG<br/>(Build with asserts/logging)"]
        BUILD_PACKAGE["BUILD_PACKAGE<br/>(Package build checks)"]
        TEST_SUITE["TEST_SUITE<br/>(Running official tests)"]
        ANNOTATIONS["ANNOTATIONS<br/>(Annotation support)"]
    end
    
    subgraph "Developer Options"
        INTERNAL["INTERNAL<br/>(Internal features)"]
        KSTATS["KSTATS<br/>(Profiling)"]
        CALLPROF["CALLPROF<br/>(Caller profiling)"]
        PROFILE["PROFILE<br/>(Profiling build)"]
    end
    
    subgraph "Platform Options"
        VMKERNEL["VMKERNEL<br/>(Target VMkernel)"]
        DR_COPY_TO_DEVICE["DR_COPY_TO_DEVICE<br/>(Copy to Android device)"]
        DR_DEVICE_BASEDIR["DR_DEVICE_BASEDIR<br/>(Android target dir)"]
    end
    
    subgraph "Build Behavior"
        GENERATE_PDBS["GENERATE_PDBS<br/>(Windows debug info)"]
        SET_PREFERRED_BASE["SET_PREFERRED_BASE<br/>(Preferred load address)"]
        DISABLE_WARNINGS["DISABLE_WARNINGS<br/>(Suppress warnings)"]
    end
    
    DEBUG --> INTERNAL
    DEBUG --> KSTATS
    INTERNAL --> KSTATS
```

Sources: [CMakeLists.txt:156-163](), [api/samples/CMakeLists.txt:34-36](), [make/utils.cmake:79-83](), [make/utils.cmake:100-111]()

### Platform and Architecture Detection

The build system automatically detects the target platform and architecture, setting variables used throughout the build.

```mermaid
graph LR
    subgraph "Platform Detection"
        UNIX_CHECK{"UNIX?"}
        APPLE_CHECK{"APPLE?"}
        WIN32_CHECK{"WIN32?"}
        ANDROID_CHECK{"ANDROID?"}
        
        UNIX_CHECK -->|Yes| APPLE_CHECK
        APPLE_CHECK -->|Yes| MACOS["MACOS=1"]
        APPLE_CHECK -->|No| LINUX_CHECK{"LINUX"}
        LINUX_CHECK -->|Yes| LINUX["LINUX=1"]
        LINUX_CHECK --> ANDROID_CHECK
        ANDROID_CHECK -->|Yes| ANDROID["ANDROID=1"]
        
        UNIX_CHECK -->|No| WIN32_CHECK
        WIN32_CHECK -->|Yes| WINDOWS["WINDOWS=1"]
    end
    
    subgraph "Architecture Detection"
        ARCH_CHECK{"CMAKE_SYSTEM_PROCESSOR"}
        ARCH_CHECK -->|"arm64/aarch64"| AARCH64["AARCH64=1<br/>X64=1"]
        ARCH_CHECK -->|"arm"| ARM["ARM=1<br/>X64=0"]
        ARCH_CHECK -->|"riscv64"| RISCV64["RISCV64=1<br/>X64=1"]
        ARCH_CHECK -->|"x86_64/i686"| X86["X86=1<br/>X64=0 or 1"]
    end
    
    subgraph "Derived Variables"
        AARCHXX["AARCHXX<br/>(ARM OR AARCH64)"]
        ARCH_NAME["ARCH_NAME<br/>(x86/arm/aarch64/riscv64)"]
    end
    
    AARCH64 --> AARCHXX
    ARM --> AARCHXX
    AARCH64 --> ARCH_NAME
    ARM --> ARCH_NAME
```

**Key Platform Variables:**

| Variable | Meaning |
|----------|---------|
| `UNIX` | Building on Unix-like system [CMakeLists.txt:142-148]() |
| `APPLE` | Building for macOS [CMakeLists.txt:144-145]() |
| `ANDROID` | Building for Android [make/utils.cmake:63-64]() |
| `WIN32` | Building for Windows [core/CMakeLists.txt:56-58]() |
| `AARCH64` | Target is AArch64 [core/CMakeLists.txt:66-67]() |
| `RISCV64` | Target is RISC-V 64-bit [core/CMakeLists.txt:91-92]() |
| `X64` | Target is 64-bit [make/utils.cmake:126-128]() |

Sources: [CMakeLists.txt:142-148](), [core/CMakeLists.txt:56-92](), [make/utils.cmake:63-128]()

## Core Library Build

The `dynamorio` shared library is built in `core/CMakeLists.txt`. It includes core runtime sources, architecture-specific code, OS-specific implementations, and generated assembly.

### Core Library Target Definition

```mermaid
graph TB
    subgraph "Source Categories"
        CORE_SRCS["CORE_SRCS<br/>(options.c, dynamo.c, fragment.c, etc.)"]
        ARCH_SRCS["ARCH_SRCS<br/>(arch/*, decode, encode, mangle)"]
        OS_SRCS["OS_SRCS<br/>(unix/* or win32/*)"]
    end
    
    subgraph "Generated Sources"
        ARCH_ASM["arch_core_asm_tgt<br/>(x86.asm/aarch64.asm)"]
        EVENTS["generate_events<br/>(Windows event log)"]
        AARCH64_CODEC["gen_aarch64_codec<br/>(codec.py output)"]
        RISCV64_CODEC["gen_riscv64_codec<br/>(codec.py output)"]
    end
    
    subgraph "Build Targets"
        DYNAMORIO["dynamorio<br/>(Shared Library)"]
        DRLIBC["drlibc<br/>(Static Library)"]
        DRMEMFUNCS["drmemfuncs<br/>(Static Library)"]
    end
    
    CORE_SRCS --> DYNAMORIO
    ARCH_SRCS --> DYNAMORIO
    OS_SRCS --> DYNAMORIO
    ARCH_ASM --> DYNAMORIO
    EVENTS --> DYNAMORIO
    AARCH64_CODEC --> DYNAMORIO
    RISCV64_CODEC --> DYNAMORIO
    
    DRLIBC --> DYNAMORIO
    DRMEMFUNCS --> DYNAMORIO
```

Sources: [core/CMakeLists.txt:38-146]()

## Code Generation

The build system generates source code and headers at build time for several components.

### Architecture-Specific Code Generation

**AArch64 Code Generation:**
[core/CMakeLists.txt:66-81]() sets up AArch64 code generation:
- Includes `CMake_aarch64_gen_codec.cmake` [core/CMakeLists.txt:68]()
- Creates `gen_aarch64_codec` custom target [core/CMakeLists.txt:69]()
- Exports generated `opcode_api.h` to `dr_ir_opcodes_aarch64.h` [core/CMakeLists.txt:74-80]()

**RISC-V Code Generation:**
[core/CMakeLists.txt:91-114]() sets up RISC-V code generation:
- Includes `CMake_riscv64_gen_codec.cmake` [core/CMakeLists.txt:93]()
- Creates `gen_riscv64_codec` custom target [core/CMakeLists.txt:94]()
- Exports generated headers like `dr_ir_opcodes_riscv64.h` [core/CMakeLists.txt:99-114]()

Sources: [core/CMakeLists.txt:66-114]()

## Assembly Source Handling

DynamoRIO includes platform-specific assembly files that require special processing via a custom C preprocessor and assembler pipeline.

[make/cpp2asm_support.cmake:135-162]() provides the infrastructure:
1. **Preprocessor:** Uses `CMAKE_C_COMPILER` with flags like `/EP` (MSVC) or `-xc` (Unix) to process `.asm` files [make/cpp2asm_support.cmake:135-162]().
2. **Assembler:** Invokes `ml64.exe` (Windows), `gas` (Unix), or `nasm` (macOS) [make/cpp2asm_support.cmake:172-174]().

[core/CMakeLists.txt:119-127]() uses this for core assembly:
```cmake
add_asm_target(arch/${DR_HOST_ARCH_NAME}/${DR_HOST_ARCH_NAME}.asm
  arch_core_asm_src arch_core_asm_tgt "_core" "" "${asm_deps}")
```

Sources: [make/cpp2asm_support.cmake:135-174](), [core/CMakeLists.txt:119-127]()

## Client Build System

Clients are built as shared libraries. The build system provides `DynamoRIOConfig.cmake` to simplify client development for external projects.

### Client Build Functions

| Function | Purpose |
|----------|---------|
| `configure_DynamoRIO_client()` | Configures a target as a DR client [make/DynamoRIOConfig.cmake.in:55-56]() |
| `configure_DynamoRIO_standalone()` | Configures a target as a standalone app using DR [make/DynamoRIOConfig.cmake.in:64-65]() |
| `configure_DynamoRIO_decoder()` | Configures to use the static decoder library [make/DynamoRIOConfig.cmake.in:79-80]() |
| `use_DynamoRIO_extension()` | Links a DR extension (e.g., `drx`, `drmgr`) [api/samples/CMakeLists.txt:158-160]() |

### Example: Sample Client Build
[api/samples/CMakeLists.txt:155-170]() demonstrates the `add_sample_client` function:
```cmake
function (add_sample_client name source_file_list extension_list)
  add_library(${name} SHARED ${source_file_list})
  configure_DynamoRIO_client(${name})
  foreach (ext ${extension_list})
    use_DynamoRIO_extension(${name} ${ext})
  endforeach (ext)
endfunction ()
```

Sources: [make/DynamoRIOConfig.cmake.in:55-80](), [api/samples/CMakeLists.txt:155-170]()

## External Project Integration

External projects use `find_package(DynamoRIO)` to import the build system.

```mermaid
graph TB
    subgraph "External Project CMakeLists.txt"
        FIND_PKG["find_package(DynamoRIO)"]
        ADD_LIB["add_library(myclient SHARED myclient.c)"]
        CONFIG_CLIENT["configure_DynamoRIO_client(myclient)"]
    end
    
    subgraph "DynamoRIOConfig.cmake"
        DIR_VAR["DynamoRIO_DIR<br/>(Path to cmake/)"]
        GLOBAL_FLAGS["configure_DynamoRIO_global()<br/>(Sets CFLAGS/CXXFLAGS)"]
        INC_DIRS["DynamoRIO_INCLUDE_DIRS"]
    end
    
    FIND_PKG --> DIR_VAR
    ADD_LIB --> CONFIG_CLIENT
    CONFIG_CLIENT --> GLOBAL_FLAGS
    GLOBAL_FLAGS --> INC_DIRS
```

Sources: [make/DynamoRIOConfig.cmake.in:38-56](), [make/DynamoRIOConfig.cmake.in:140-148]()

## Compiler Flags and Options

The build system carefully manages compiler flags to ensure transparency and efficiency.

**Windows-Specific Flags:**
[api/samples/CMakeLists.txt:139-148]() sets specific flags for Windows clients:
- `/GS-`: Disable stack protection to avoid dependencies on `___security_cookie`.
- `/wd4100`, `/wd4127`, `/wd4054`: Disable common warnings.
- `-D_CRT_SECURE_NO_WARNINGS`: Suppress CRT security warnings.

**Optimization:**
[api/samples/CMakeLists.txt:112-119]() defines `OPTIMIZE_SAMPLES` (default ON) which applies `/O2` (Windows) or `-O2` (Unix) to increase clean call inlining.

Sources: [api/samples/CMakeLists.txt:112-148](), [make/utils.cmake:100-111]()

## Installation and Export

The build system uses `DR_install` and `install_subdirs` to organize the release package.

[make/utils.cmake:133-160]() defines `install_subdirs`:
- Installs libraries to `tgt_lib`.
- Installs binaries to `tgt_bin`.
- Preserves debug information by matching `*.debug`, `*.pdb`, and `*.dSYM` files [make/utils.cmake:141-157]().

[api/docs/CMakeLists.txt:94-150]() handles documentation generation via Doxygen, which is then installed as part of the package [api/docs/CMakeLists.txt:148-150]().

Sources: [make/utils.cmake:133-160](), [api/docs/CMakeLists.txt:94-150]()

---

# Page: Test Suite Infrastructure

# Test Suite Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CTestConfig.cmake](CTestConfig.cmake)
- [clients/drcachesim/tests/CMakeLists.txt](clients/drcachesim/tests/CMakeLists.txt)
- [clients/drcachesim/tests/burst_maps.cpp](clients/drcachesim/tests/burst_maps.cpp)
- [clients/drcachesim/tests/burst_static.cpp](clients/drcachesim/tests/burst_static.cpp)
- [clients/drcachesim/tests/filter-no-d.templatex](clients/drcachesim/tests/filter-no-d.templatex)
- [clients/drcachesim/tests/filter-no-i.templatex](clients/drcachesim/tests/filter-no-i.templatex)
- [clients/drcachesim/tests/offline-burst_client.templatex](clients/drcachesim/tests/offline-burst_client.templatex)
- [clients/drcachesim/tests/offline-burst_maps.templatex](clients/drcachesim/tests/offline-burst_maps.templatex)
- [clients/drcachesim/tests/offline-burst_noreach.templatex](clients/drcachesim/tests/offline-burst_noreach.templatex)
- [clients/drcachesim/tests/offline-burst_static.templatex](clients/drcachesim/tests/offline-burst_static.templatex)
- [clients/drcachesim/tests/offline-filter-no-d.templatex](clients/drcachesim/tests/offline-filter-no-d.templatex)
- [clients/drcachesim/tests/offline-filter-no-i.templatex](clients/drcachesim/tests/offline-filter-no-i.templatex)
- [clients/drcachesim/tests/offline-filter.templatex](clients/drcachesim/tests/offline-filter.templatex)
- [clients/drcachesim/tests/offline-multiproc.templatex](clients/drcachesim/tests/offline-multiproc.templatex)
- [clients/drcachesim/tests/offline-simple.templatex](clients/drcachesim/tests/offline-simple.templatex)
- [libutil/config.c](libutil/config.c)
- [libutil/config.h](libutil/config.h)
- [libutil/detach.c](libutil/detach.c)
- [libutil/mfapi.h](libutil/mfapi.h)
- [libutil/processes.h](libutil/processes.h)
- [libutil/utils.c](libutil/utils.c)
- [libutil/utils.h](libutil/utils.h)
- [make/copy.bat](make/copy.bat)
- [make/package.cmake](make/package.cmake)
- [suite/nightly.cmake](suite/nightly.cmake)
- [suite/runsuite.cmake](suite/runsuite.cmake)
- [suite/runsuite_common_post.cmake](suite/runsuite_common_post.cmake)
- [suite/runsuite_common_pre.cmake](suite/runsuite_common_pre.cmake)
- [suite/runsuite_wrapper.pl](suite/runsuite_wrapper.pl)
- [suite/tests/runmulti.cmake](suite/tests/runmulti.cmake)
- [suite/tests/tools.c](suite/tests/tools.c)
- [suite/tests/tools.h](suite/tests/tools.h)

</details>



## Purpose and Scope

The test suite infrastructure provides a comprehensive testing framework for building and validating DynamoRIO across multiple platforms, architectures, and build configurations. This system orchestrates compilation, test execution, result collection, and failure analysis for both local development and continuous integration (CI) environments.

For information about the CMake build system configuration, see [CMake Build System](#6.1). For CI-specific workflows and automation, see [Continuous Integration](#6.3). For package creation, see [Package Generation](#6.4).

## System Architecture

The test suite infrastructure consists of three main layers: a wrapper script for CI integration, a CTest-based orchestration layer, and a configuration/reporting layer.

### Test Suite Components Diagram

```mermaid
graph TB
    subgraph "Entry Points"
        WRAPPER["runsuite_wrapper.pl (CI Driver)"]
        DIRECT["Direct CTest Invocation"]
    end
    
    subgraph "Orchestration Layer"
        RUNSUITE["runsuite.cmake (Main Test Suite)"]
        NIGHTLY["nightly.cmake (Nightly Runs)"]
        PACKAGE["package.cmake (Package Builds)"]
    end
    
    subgraph "Common Infrastructure"
        PRE["runsuite_common_pre.cmake (Setup & Arg Parsing)"]
        POST["runsuite_common_post.cmake (Result Summarization)"]
        TESTBUILD["testbuild_ex (Build & Test Executor)"]
    end
    
    subgraph "Build System"
        CMAKE["CMake Configuration"]
        CTEST["CTest Test Runner"]
        BUILDS["Build Directories (build_debug-internal-32, etc.)"]
    end
    
    subgraph "Test Management"
        TESTS["Test Executables"]
        LABELS["Test Labels (RUN_IN_RELEASE, AMD_X32_DENYLIST)"]
        KNOWN_FAILS["Known Failures Lists (ignore_failures_32/64)"]
    end
    
    subgraph "Validation"
        FORMAT["clang-format-diff (Code Formatting)"]
        PRECOMMIT["Pre-commit Checks (Tabs, NOCHECKIN)"]
    end
    
    subgraph "Results"
        XML["XML Result Files (*Test.xml, *Build.xml)"]
        SUMMARY["results.txt (Failure Summary)"]
        CDASH["CDash Server (Optional Upload)"]
    end
    
    WRAPPER -->|invokes| RUNSUITE
    DIRECT -->|invokes| RUNSUITE
    DIRECT -->|invokes| NIGHTLY
    DIRECT -->|invokes| PACKAGE
    
    RUNSUITE -->|includes| PRE
    NIGHTLY -->|includes| PRE
    PACKAGE -->|includes| PRE
    
    PRE -->|configures| TESTBUILD
    TESTBUILD -->|creates| BUILDS
    TESTBUILD -->|uses| CMAKE
    TESTBUILD -->|uses| CTEST
    
    BUILDS -->|runs| TESTS
    TESTS -->|filtered by| LABELS
    
    RUNSUITE -->|performs| FORMAT
    RUNSUITE -->|performs| PRECOMMIT
    
    TESTBUILD -->|generates| XML
    RUNSUITE -->|includes| POST
    NIGHTLY -->|includes| POST
    PACKAGE -->|includes| POST
    POST -->|processes| XML
    POST -->|produces| SUMMARY
    
    WRAPPER -->|parses| XML
    WRAPPER -->|checks| KNOWN_FAILS
    WRAPPER -->|reports| SUMMARY
    
    POST -->|optionally submits to| CDASH
```

**Sources:** [suite/runsuite_wrapper.pl:1-170](), [suite/runsuite.cmake:1-160](), [suite/runsuite_common_pre.cmake:1-144](), [suite/runsuite_common_post.cmake:1-87]()

## Core Components

### runsuite.cmake - Main Test Suite Orchestrator

The `runsuite.cmake` script is the primary entry point for test suite execution. It defines build configurations, performs pre-commit validation, and coordinates test execution. [suite/runsuite.cmake:34-43]().

| Configuration | Architecture | Debug/Release | Internal/External | Purpose |
|--------------|--------------|---------------|-------------------|---------|
| debug-internal-32 | 32-bit | Debug | Internal | Development testing |
| debug-internal-64 | 64-bit | Debug | Internal | Development testing |
| release-external-32 | 32-bit | Release | External | Public API testing |
| release-external-64 | 64-bit | Release | External | Public API testing |
| aarch64-debug-internal | AArch64 | Debug | Internal | AArch64 cross-compilation |
| riscv64-debug-internal | RISC-V 64-bit | Debug | Internal | RISC-V cross-compilation |

**Key variables and options:** [suite/runsuite.cmake:47-85]()

- `arg_automated_ci`: Enables CI-specific behavior.
- `arg_long`: Runs extended test suite with additional configurations.
- `TEST_LONG`: Controls whether the long test suite is enabled [suite/runsuite.cmake:148-160]().
- `build_tests`: Cache variable `BUILD_TESTS:BOOL=ON` [suite/runsuite.cmake:99-99]().
- `AUTOMATED_TESTING`: Disables interactive prompts for CI [suite/runsuite.cmake:137-138]().

**Sources:** [suite/runsuite.cmake:34-160]()

### testbuild_ex Function - Build and Test Executor

The `testbuild_ex()` function is the core workhorse defined in `runsuite_common_pre.cmake`. It configures, builds, and tests a single build configuration. [suite/runsuite_common_pre.cmake:32-56]().

```mermaid
graph TD
    START["testbuild_ex Invocation"]
    SKIP_CHECK{"Skip build? (bitwidth/platform)"}
    PRELOAD["Load Preload File (arg_preload/arg_preload64)"]
    ENV_SETUP["Set Environment Vars (_DR_set_VS_bitwidth_env_vars)"]
    CACHE["Write Initial Cache (base_cache)"]
    CONFIGURE["ctest_configure (Generate Build Files)"]
    BUILD["ctest_build (Compile Sources)"]
    TEST{"Run Tests? (run_tests)"}
    RUN_TESTS["ctest_test (Execute Tests)"]
    PACKAGE{"Add to Package? (add_to_package)"}
    END["Return last_build_dir"]
    
    START --> SKIP_CHECK
    SKIP_CHECK -->|Skip| END
    SKIP_CHECK -->|Continue| PRELOAD
    PRELOAD --> ENV_SETUP
    ENV_SETUP --> CACHE
    CACHE --> CONFIGURE
    CONFIGURE -->|Success| BUILD
    CONFIGURE -->|Failure| END
    BUILD -->|Success| TEST
    BUILD -->|Failure| END
    TEST -->|Yes| RUN_TESTS
    TEST -->|No| PACKAGE
    RUN_TESTS --> PACKAGE
    PACKAGE --> END
```

**Function logic:**
- It manages environment variables for Visual Studio via `_DR_set_VS_bitwidth_env_vars` [suite/runsuite_common_pre.cmake:161-161]().
- It handles architecture-specific skips (e.g., skipping 64-bit on 32-bit platforms) [suite/runsuite_common_pre.cmake:84-85]().

**Sources:** [suite/runsuite_common_pre.cmake:32-161]()

### runsuite_wrapper.pl - CI Integration Layer

The Perl wrapper script provides CI-specific functionality including output teeing, known failure management, and exit code translation. [suite/runsuite_wrapper.pl:33-43]().

```mermaid
graph TD
    START["runsuite_wrapper.pl"]
    PARSE["Parse ARGV (automated_ci, package, etc.)"]
    PLATFORM["Detect Platform ($Config{archname})"]
    FORK{"Windows?"}
    FORK_CHILD["Fork Child (for stdout tee)"]
    NO_FORK["Use runsuite_output.txt"]
    
    TARGET{"CI_TARGET == package?"}
    RUN_PACKAGE["ctest -S make/package.cmake"]
    RUN_TESTS["ctest -S suite/runsuite.cmake"]
    
    COLLECT["Collect Output ($res)"]
    PARSE_RESULTS["Parse RESULTS section"]
    MATCH_KNOWN["Match against ignore lists"]
    
    EXIT_CODE["Exit with failure count"]
    
    START --> PARSE
    PARSE --> PLATFORM
    PLATFORM --> FORK
    FORK -->|No| FORK_CHILD
    FORK -->|Yes| NO_FORK
    FORK_CHILD --> TARGET
    NO_FORK --> TARGET
    TARGET -->|Yes| RUN_PACKAGE
    TARGET -->|No| RUN_TESTS
    RUN_PACKAGE --> COLLECT
    RUN_TESTS --> COLLECT
    COLLECT --> PARSE_RESULTS
    PARSE_RESULTS --> MATCH_KNOWN
    MATCH_KNOWN --> EXIT_CODE
```

**Known failure management:**
The wrapper maintains platform-specific logic to filter out known flaky tests or expected failures to ensure CI remains "green" despite known issues. [suite/runsuite_wrapper.pl:121-169]().

**Sources:** [suite/runsuite_wrapper.pl:33-176]()

## Build Configuration System

### Configuration Variables

DynamoRIO's test suite uses a hierarchical cache variable system to configure builds. The `base_cache` is applied to all builds. [suite/runsuite.cmake:132-146]().

**Key cache variables:**
- `BUILD_NUMBER`: Used in package builds [make/package.cmake:164-164]().
- `BUILD_PACKAGE`: Set to `ON` for package generation [make/package.cmake:166-166]().
- `VERSION_NUMBER`: Custom version string [make/package.cmake:179-179]().
- `AUTOMATED_TESTING`: Disables message boxes and interactive prompts [suite/runsuite.cmake:137-138]().

### Cross-Compilation Support

Cross-compilation is enabled via toolchain files (e.g., `toolchain-aarch64.cmake`) and environment variables. [make/package.cmake:104-120]().

**Sources:** [make/package.cmake:104-180](), [suite/runsuite.cmake:59-70]()

## Pre-Commit Validation

The test suite performs several validation checks before running builds:

### Code Formatting and Content Checks

The script `runsuite.cmake` contains logic to check for formatting errors and forbidden patterns. [suite/runsuite.cmake:49-55]().

- **`arg_require_format`**: If set, the suite fails if code is not formatted according to `clang-format` [suite/runsuite.cmake:76-77]().
- **NOCHECKIN**: The suite searches for `NOCHECKIN` markers in the diff to prevent accidental commits of debug code.
- **Tabs**: Checks for forbidden tab characters in source files.

**Sources:** [suite/runsuite.cmake:49-85]()

## Test Management and Filtering

### Test Labels

CTest labels control which tests run in different scenarios: [suite/runsuite.cmake:38-42]().

| Label | Purpose | Usage |
|-------|---------|-------|
| `OSX` | Tests validated on macOS | `INCLUDE_LABEL OSX` [suite/runsuite.cmake:41-41]() |
| `AMD_X32_DENYLIST` | Tests excluded on AMD x86-32 | `EXCLUDE_LABEL AMD_X32_DENYLIST` [suite/runsuite.cmake:95-95]() |
| `RUN_SUDO_TESTS` | Tests requiring root privileges | Enabled via `RUN_SUDO_TESTS:BOOL=ON` [suite/runsuite.cmake:142-143]() |

### Flaky Test Handling

The suite can be configured to skip flaky tests using `SKIP_FLAKY_TESTS:BOOL=ON`. [suite/runsuite.cmake:157-157]().

**Sources:** [suite/runsuite.cmake:38-160]()

## Result Processing and Reporting

### Result Summarization

The `runsuite_common_post.cmake` script processes XML result files generated by CTest. [suite/runsuite_common_post.cmake:32-39]().

```mermaid
graph TD
    START["runsuite_common_post.cmake"]
    GLOB["file(GLOB all_xml ...)"]
    LOOP["For each XML file"]
    READ["file(READ ${xml} string)"]
    ERR_CHECK{"Match <Error>?"}
    WARN_CHECK{"Match warning treated as error?"}
    REPORT["Append to results.txt"]
    
    START --> GLOB
    GLOB --> LOOP
    LOOP --> READ
    READ --> ERR_CHECK
    ERR_CHECK -->|Yes| REPORT
    ERR_CHECK -->|No| WARN_CHECK
    WARN_CHECK -->|Yes| REPORT
    WARN_CHECK -->|No| LOOP
    REPORT --> LOOP
```

**Implementation details:**
- It identifies build errors by searching for `<Error>` tags or "warning treated as error" strings [suite/runsuite_common_post.cmake:117-117]().
- It generates a summary in `results.txt` [suite/runsuite_common_post.cmake:89-90]().

**Sources:** [suite/runsuite_common_post.cmake:32-144]()

## Package Building

The `package.cmake` script creates release packages by building multiple configurations and combining them. [make/package.cmake:32-34]().

**Package Configuration logic:**
- It supports building both 32-bit and 64-bit components in a single package [make/package.cmake:55-56]().
- It can invoke sub-project package scripts (e.g., Dr. Memory) via the `invoke=` argument [make/package.cmake:57-57]().
- It sets `BUILD_PACKAGE:BOOL=ON` to trigger installation logic [make/package.cmake:166-166]().

**Sources:** [make/package.cmake:32-180]()

## Nightly Regression Testing

The `nightly.cmake` script provides configuration for automated nightly runs. [suite/nightly.cmake:34-54]().

- It uses `ctest_run_script` to invoke `runsuite.cmake` with specific arguments like `nightly` and `long` [suite/nightly.cmake:63-63]().
- It defines a `site` name for reporting to the CDash dashboard [suite/nightly.cmake:63-63]().

**Sources:** [suite/nightly.cmake:32-64](), [CTestConfig.cmake:33-54]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/are-format-checks-disabled/action.yml](.github/actions/are-format-checks-disabled/action.yml)
- [.github/workflows/ci-aarchxx-cross.yml](.github/workflows/ci-aarchxx-cross.yml)
- [.github/workflows/ci-aarchxx.yml](.github/workflows/ci-aarchxx.yml)
- [.github/workflows/ci-clang-format.yml](.github/workflows/ci-clang-format.yml)
- [.github/workflows/ci-docs.yml](.github/workflows/ci-docs.yml)
- [.github/workflows/ci-osx.yml](.github/workflows/ci-osx.yml)
- [.github/workflows/ci-package.yml](.github/workflows/ci-package.yml)
- [.github/workflows/ci-riscv64.yml](.github/workflows/ci-riscv64.yml)
- [.github/workflows/ci-windows.yml](.github/workflows/ci-windows.yml)
- [.github/workflows/ci-x86.yml](.github/workflows/ci-x86.yml)
- [CTestConfig.cmake](CTestConfig.cmake)
- [api/docs/download.dox](api/docs/download.dox)
- [api/docs/new_release.dox](api/docs/new_release.dox)
- [make/copy.bat](make/copy.bat)
- [make/package.cmake](make/package.cmake)
- [make/version.txt](make/version.txt)
- [suite/nightly.cmake](suite/nightly.cmake)
- [suite/runsuite.cmake](suite/runsuite.cmake)
- [suite/runsuite_common_post.cmake](suite/runsuite_common_post.cmake)
- [suite/runsuite_common_pre.cmake](suite/runsuite_common_pre.cmake)
- [suite/runsuite_wrapper.pl](suite/runsuite_wrapper.pl)

</details>



This document describes the continuous integration (CI) system used by DynamoRIO to automatically build, test, and package the codebase across multiple platforms and architectures. The CI system ensures code quality by validating changes before they are merged and creates regular package builds for distribution.

The CI system is built around the [suite/runsuite_wrapper.pl]() Perl script, which orchestrates the execution of [suite/runsuite.cmake]() across multiple build configurations. GitHub Actions workflows in [.github/workflows/]() trigger these scripts on code changes, scheduled runs, and manual dispatches.

For information about the test infrastructure itself, see page 6.2. For information about the build system, see page 6.1.

Sources: [suite/runsuite_wrapper.pl:1-618](), [suite/runsuite.cmake:1-653]()

## Overview of CI Architecture

The DynamoRIO CI system uses GitHub Actions for running automated builds and tests. The system is composed of multiple workflow YAML files in [.github/workflows/]() that handle different platforms, architectures, and build types. Each workflow invokes the [suite/runsuite_wrapper.pl]() script, which serves as a build-and-test driver.

### CI Workflow and Script Architecture

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflows"
        GH_TRIGGER[["Code Change\n(Push/PR/Merge)"]]
        CI_X86[".github/workflows/ci-x86.yml\nLinux x86/x64"]
        CI_WINDOWS[".github/workflows/ci-windows.yml\nWindows x86/x64"]
        CI_OSX[".github/workflows/ci-osx.yml\nmacOS x64"]
        CI_AARCHXX[".github/workflows/ci-aarchxx.yml\nAArch64 Native"]
        CI_AARCHXX_CROSS[".github/workflows/ci-aarchxx-cross.yml\nARM/AArch64 Cross-compile"]
        CI_RISCV64[".github/workflows/ci-riscv64.yml\nRISCV64 Cross-compile"]
        CI_CLANG[".github/workflows/ci-clang-format.yml\nCode Style Check"]
        
        CRON_TRIGGER[["Weekly Cron\n(Package/Docs)"]]
        CI_PACKAGE[".github/workflows/ci-package.yml\nPackage Builds"]
        CI_DOCS[".github/workflows/ci-docs.yml\nDocumentation"]
        
        GH_TRIGGER --> CI_X86
        GH_TRIGGER --> CI_WINDOWS
        GH_TRIGGER --> CI_OSX
        GH_TRIGGER --> CI_AARCHXX
        GH_TRIGGER --> CI_AARCHXX_CROSS
        GH_TRIGGER --> CI_RISCV64
        GH_TRIGGER --> CI_CLANG
        
        CRON_TRIGGER --> CI_PACKAGE
        CRON_TRIGGER --> CI_DOCS
    end
    
    subgraph "Build and Test Scripts"
        RUNSUITE_WRAPPER["suite/runsuite_wrapper.pl\nCI Driver"]
        RUNSUITE["suite/runsuite.cmake\nTest Suite Controller"]
        RUNSUITE_PRE["suite/runsuite_common_pre.cmake\nEnvironment Setup"]
        RUNSUITE_POST["suite/runsuite_common_post.cmake\nResult Summarization"]
        PACKAGE_CMAKE["make/package.cmake\nPackage Builder"]
        
        RUNSUITE_WRAPPER -->|"Executes via ctest -S"| RUNSUITE
        RUNSUITE -->|"include()"| RUNSUITE_PRE
        RUNSUITE -->|"include()"| RUNSUITE_POST
        CI_PACKAGE -->|"Executes via ctest -S"| PACKAGE_CMAKE
        PACKAGE_CMAKE -->|"include()"| RUNSUITE_PRE
        PACKAGE_CMAKE -->|"include()"| RUNSUITE_POST
    end
    
    CI_X86 -->|"perl runsuite_wrapper.pl automated_ci"| RUNSUITE_WRAPPER
    CI_WINDOWS -->|"perl runsuite_wrapper.pl automated_ci"| RUNSUITE_WRAPPER
    CI_OSX -->|"perl runsuite_wrapper.pl automated_ci"| RUNSUITE_WRAPPER
    CI_AARCHXX -->|"perl runsuite_wrapper.pl automated_ci"| RUNSUITE_WRAPPER
    CI_AARCHXX_CROSS -->|"perl runsuite_wrapper.pl automated_ci"| RUNSUITE_WRAPPER
    CI_RISCV64 -->|"perl runsuite_wrapper.pl automated_ci"| RUNSUITE_WRAPPER
```

Sources: [suite/runsuite_wrapper.pl:1-100](), [suite/runsuite.cmake:32-44](), [suite/runsuite_common_pre.cmake:32-60](), [suite/runsuite_common_post.cmake:32-87](), [make/package.cmake:32-220]()

## CI Triggers and Workflow

The DynamoRIO CI system is triggered by several events:

1. **Code Changes**: Push to master, pull requests, and merge group operations trigger the main CI workflows.
2. **Weekly Schedule**: A cron job runs every Saturday at 2:00 AM UTC to create cronbuild packages [.github/workflows/ci-package.yml:40-41]().
3. **Manual Triggers**: All workflows can be triggered manually via GitHub Actions' `workflow_dispatch` mechanism [.github/workflows/ci-package.yml:43-52]().

### Pre-commit Validation

Before running the full test suite, the CI system performs several code quality checks in `runsuite.cmake`:

1. **Source File Checks**: Verifies there are no tabs, trailing whitespace, or "NOCHECKIN" in modified files [suite/runsuite.cmake:303-335]().
2. **Clang Format**: Ensures code changes follow the project's formatting rules using `clang-format-diff` [suite/runsuite.cmake:262-300]().

```mermaid
flowchart TD
    subgraph "Pre-commit Validation"
        GIT_DIFF["Generate Git Diff\nWith Modified Files"]
        FORMAT_CHECK["Run clang-format-diff"]
        TABS_CHECK["Check for Tabs"]
        SPACE_CHECK["Check for Trailing Spaces"]
        NOCHECKIN_CHECK["Check for NOCHECKIN"]
        
        GIT_DIFF --> FORMAT_CHECK
        GIT_DIFF --> TABS_CHECK
        GIT_DIFF --> SPACE_CHECK
        GIT_DIFF --> NOCHECKIN_CHECK
        
        FORMAT_CHECK --"Passed"--> CONTINUE["Continue to Build & Test"]
        TABS_CHECK --"Passed"--> CONTINUE
        SPACE_CHECK --"Passed"--> CONTINUE
        NOCHECKIN_CHECK --"Passed"--> CONTINUE
        
        FORMAT_CHECK --"Failed"--> FAIL["Fail CI\nWith Error Message"]
        TABS_CHECK --"Failed"--> FAIL
        SPACE_CHECK --"Failed"--> FAIL
        NOCHECKIN_CHECK --"Failed"--> FAIL
    end
```

Sources: [suite/runsuite.cmake:246-335]()

## Build Matrix

DynamoRIO's CI system tests across a comprehensive matrix of platforms, architectures, and build configurations.

### Platform and Architecture Matrix

| Platform | Architectures | Test Types | CI Workflow File | Runner Image |
|----------|---------------|------------|------------------|--------------|
| Linux | x86 (32-bit) | Build & Test | [.github/workflows/ci-x86.yml]() | ubuntu-22.04 |
| Linux | x86-64 (64-bit) | Build & Test | [.github/workflows/ci-x86.yml]() | ubuntu-22.04 |
| Linux | x86-64 with Alpine/musl | Build Only | [.github/workflows/ci-x86.yml]() | ubuntu-22.04 |
| Linux | ARM (32-bit) | Cross-compilation & QEMU Tests | [.github/workflows/ci-aarchxx-cross.yml]() | ubuntu-22.04 |
| Linux | AArch64 (64-bit) | Cross-compilation & QEMU Tests | [.github/workflows/ci-aarchxx-cross.yml]() | ubuntu-22.04 |
| Linux | AArch64 (64-bit) | Native Build & Test | [.github/workflows/ci-aarchxx.yml]() | ah-ubuntu_24_04 |
| Linux | AArch64 (64-bit) with SVE | Native Build & Test | [.github/workflows/ci-aarchxx.yml]() | ah-ubuntu_24_04 |
| Linux | RISC-V (64-bit) | Cross-compilation & QEMU Tests | [.github/workflows/ci-riscv64.yml]() | ubuntu-22.04 |
| Android | ARM (32-bit) | Cross-compilation | [.github/workflows/ci-aarchxx-cross.yml]() | ubuntu-22.04 |
| Android | AArch64 (64-bit) | Cross-compilation | [.github/workflows/ci-aarchxx-cross.yml]() | ubuntu-22.04 |
| Windows | x86 (32-bit) | Build & Test | [.github/workflows/ci-windows.yml]() | windows-2022 |
| Windows | x86-64 (64-bit) | Build & Test | [.github/workflows/ci-windows.yml]() | windows-2022 |
| macOS | x86-64 (64-bit) | Build & Test | [.github/workflows/ci-osx.yml]() | macos-15-intel |

Sources: [.github/workflows/ci-x86.yml:62-156](), [.github/workflows/ci-windows.yml:60-112](), [.github/workflows/ci-osx.yml:57-97](), [.github/workflows/ci-aarchxx.yml:52-151](), [.github/workflows/ci-aarchxx-cross.yml:58-164](), [.github/workflows/ci-riscv64.yml:61-123]()

### Build Configurations

For each supported platform/architecture, `runsuite.cmake` defines multiple build configurations using the `testbuild_ex()` function.

```mermaid
flowchart TB
    subgraph "Standard Build Matrix"
        NO_CROSS{"Cross-compile only?"}
        NO_CROSS -->|"No"| DEBUG_INT_32["debug-internal-32\nDEBUG:BOOL=ON\nINTERNAL:BOOL=ON\nBUILD_TESTS:BOOL=ON"]
        NO_CROSS -->|"No"| DEBUG_INT_64["debug-internal-64\nDEBUG:BOOL=ON\nINTERNAL:BOOL=ON\nBUILD_TESTS:BOOL=ON"]
        NO_CROSS -->|"No"| RELEASE_EXT_32["release-external-32\nDEBUG:BOOL=OFF\nINTERNAL:BOOL=OFF"]
        NO_CROSS -->|"No"| RELEASE_EXT_64["release-external-64\nDEBUG:BOOL=OFF\nINTERNAL:BOOL=OFF\nBUILD_TESTS:BOOL=ON\nINCLUDE_LABEL RUN_IN_RELEASE"]
    end
    
    subgraph "Cross-compilation Builds"
        CROSS_ARM["arm-debug-internal\narm-release-external\nCMAKE_TOOLCHAIN_FILE=toolchain-arm32.cmake"]
        CROSS_AARCH64["aarch64-debug-internal\naarch64-release-external\nCMAKE_TOOLCHAIN_FILE=toolchain-aarch64.cmake"]
        CROSS_ANDROID_ARM["arm-android-debug-internal\narm-android-release-external\nCMAKE_TOOLCHAIN_FILE=toolchain-android-gcc.cmake"]
        CROSS_ANDROID_AARCH64["aarch64-android-debug-internal\naarch64-android-release-external\nCMAKE_TOOLCHAIN_FILE=toolchain-android-llvm.cmake"]
        CROSS_RISCV64["riscv64-debug-internal\nriscv64-release-external\nCMAKE_TOOLCHAIN_FILE=toolchain-riscv64.cmake"]
    end
```

#### Standard Build Configurations

The primary configurations invoked by `runsuite.cmake` are:

1. **debug-internal-32** [suite/runsuite.cmake:349-354]():
   - 32-bit debug build with internal assertions and logging.
   - Used for "make install" to populate paths for cross-architecture tests.

2. **debug-internal-64** [suite/runsuite.cmake:362-368]():
   - 64-bit debug build with internal assertions.
   - Uses `TEST_32BIT_PATH` from 32-bit build for cross-architecture tests.

3. **release-external-32** [suite/runsuite.cmake:382-386]():
   - 32-bit release build exposing only public APIs.

4. **release-external-64** [suite/runsuite.cmake:396-402]():
   - 64-bit release build with `INCLUDE_LABEL RUN_IN_RELEASE` test filter.

Sources: [suite/runsuite.cmake:345-628](), [suite/runsuite_common_pre.cmake:538-730]()

## CI Execution Flow

The continuous integration process follows this execution flow, involving multiple CMake scripts and the wrapper script:

### Overall Execution Sequence

```mermaid
sequenceDiagram
    participant GitHub as GitHub Actions
    participant Wrapper as runsuite_wrapper.pl
    participant CTest as CTest (ctest -S)
    participant RunSuite as runsuite.cmake
    participant Pre as runsuite_common_pre.cmake
    participant TestBuild as testbuild_ex()
    participant Post as runsuite_common_post.cmake
    
    GitHub->>Wrapper: perl runsuite_wrapper.pl automated_ci
    Wrapper->>Wrapper: Fork child process (Unix)<br/>Lines 93-96
    
    Wrapper->>CTest: ctest -S runsuite.cmake,automated_ci
    CTest->>RunSuite: Execute as CMake script
    RunSuite->>Pre: include(runsuite_common_pre.cmake)<br/>Line 43
    
    Pre->>Pre: Parse CTEST_SCRIPT_ARG<br/>Lines 88-144
    
    RunSuite->>RunSuite: Git diff for pre-commit checks<br/>Lines 188-244
    RunSuite->>RunSuite: Run clang-format-diff<br/>Lines 262-300
    
    loop For each build config
        RunSuite->>TestBuild: testbuild_ex(name, is64, cache, ...)<br/>Lines 349-428
        TestBuild->>TestBuild: ctest_configure()<br/>Line 642
        TestBuild->>TestBuild: ctest_build()<br/>Line 669
        TestBuild->>TestBuild: ctest_test(INCLUDE_LABEL, EXCLUDE_LABEL)<br/>Line 692+
    end
    
    RunSuite->>Post: include(runsuite_common_post.cmake)<br/>Line 652
    
    CTest-->>Wrapper: Return exit code
    Wrapper->>Wrapper: Parse results.txt output<br/>Lines 238-610
    Wrapper->>GitHub: Exit with status code
```

Sources: [suite/runsuite_wrapper.pl:93-169](), [suite/runsuite.cmake:32-652](), [suite/runsuite_common_pre.cmake:32-730]()

### The `runsuite_wrapper.pl` Script

The [suite/runsuite_wrapper.pl]() script serves as the main entry point for CI execution. It acts as a wrapper around `ctest -S` invocations of [suite/runsuite.cmake]() and [make/package.cmake](), providing critical failure detection and output streaming capabilities.

#### Script Architecture and Responsibilities

```mermaid
flowchart TD
    START["runsuite_wrapper.pl Execution"] --> PARSE_ARGS["Parse Arguments\nLines 64-85"]
    PARSE_ARGS --> DETECT_ENV["Detect Environment\nLines 51-60\n$is_CI, $is_aarchxx, etc."]
    
    DETECT_ENV --> FORK_DECISION{"Windows Native Perl?"}
    FORK_DECISION -->|"No"| FORK_CHILD["Fork Child Process\nLines 93-96"]
    FORK_DECISION -->|"Yes"| NO_FORK["Use tee to File\nLines 98-99"]
    
    FORK_CHILD --> PARENT_TEE["Parent: Tee stdout\nLines 100-120"]
    
    subgraph "Child Process or Direct Execution"
        EXECUTE --> PACKAGE_CHECK{"Package Build?"}
        PACKAGE_CHECK -->|"Yes"| PACKAGE_CMD["Execute package.cmake\nLines 121-154"]
        PACKAGE_CHECK -->|"No"| TEST_CMD["Execute runsuite.cmake\nLines 155-169"]
    end
    
    PARENT_TEE --> PARSE_OUTPUT["Parse Captured Output\nLines 171-176"]
    PARSE_OUTPUT --> ANALYZE_RESULTS["Analyze Results\nLines 237-610"]
    ANALYZE_RESULTS --> RETURN_CODE["Return Exit Code\nLine 617"]
```

Sources: [suite/runsuite_wrapper.pl:33-617]()

## Test Result Handling

The CI system has sophisticated handling for test failures to allow development to continue while known issues are being addressed.

### Known Failure Management

The [suite/runsuite_wrapper.pl:267-605]() script maintains platform-specific hash tables that define which test failures to ignore:

```perl
# Windows 32-bit known failures [suite/runsuite_wrapper.pl:276-321]
%ignore_failures_32 = (
    'code_api|client.drsyms-test' => 1,  # i#5195
    'code_api|win32.earlythread' => 1,   # i#4131
);

# Windows 64-bit known failures [suite/runsuite_wrapper.pl:323-403]
%ignore_failures_64 = (
    'code_api|api.symtest' => 1,         # i#1472
    'code_api|client.drwrap-test' => 1,  # i#7529
);
```

The failure handling logic [suite/runsuite_wrapper.pl:575-604]() parses the test name and checks if it or its base name exists in the ignore hash for the current architecture.

### Flaky Test Marking

Tests can also be marked as flaky using the `_FLAKY` suffix in their test name [suite/runsuite_wrapper.pl:595-598](). These tests are tracked but do not count toward failure totals that break the CI build.

Sources: [suite/runsuite_wrapper.pl:267-605]()

## Package Building Process

DynamoRIO's package building process is run on a weekly schedule through the [.github/workflows/ci-package.yml]() workflow, using [make/package.cmake]() to orchestrate the builds.

### Package Build Architecture

```mermaid
flowchart TD
    subgraph "Triggers"
        CRON[["Weekly Cron Trigger\nSaturday 2:00 AM UTC"]] 
        MANUAL[["Manual Trigger\nworkflow_dispatch"]]
    end
    
    CRON --> CI_PACKAGE["ci-package.yml"]
    MANUAL --> CI_PACKAGE
    
    CI_PACKAGE --> PARALLEL_BUILDS["Parallel Package Jobs"]
    
    subgraph "Parallel Package Jobs"
        LINUX_X86["Linux x86/x64\nrunsuite_wrapper.pl"]
        LINUX_AARCH64["Linux AArch64\nrunsuite_wrapper.pl"]
        WINDOWS["Windows x86/x64\nrunsuite_wrapper.pl"]
    end
    
    LINUX_X86 --> UPLOAD["Upload Artifacts\nDynamoRIO-*.tar.gz / .zip"]
    LINUX_AARCH64 --> UPLOAD
    WINDOWS --> UPLOAD
```

The `package.cmake` script handles architecture-specific toolchains, such as AArch64 [make/package.cmake:104-120]() and Android [make/package.cmake:121-133](), by setting `CMAKE_TOOLCHAIN_FILE` based on environment variables.

Sources: [.github/workflows/ci-package.yml:31-140](), [make/package.cmake:32-274]()

## Documentation Building

Documentation is built and deployed through the [.github/workflows/ci-docs.yml]() workflow. This process builds the Doxygen docs on Linux and syncs them to the `dynamorio.github.io` repository [/.github/workflows/ci-docs.yml:130-142]().

Sources: [.github/workflows/ci-docs.yml:31-147]()

---

# Page: Package Generation

# Package Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/are-format-checks-disabled/action.yml](.github/actions/are-format-checks-disabled/action.yml)
- [.github/workflows/ci-aarchxx-cross.yml](.github/workflows/ci-aarchxx-cross.yml)
- [.github/workflows/ci-aarchxx.yml](.github/workflows/ci-aarchxx.yml)
- [.github/workflows/ci-clang-format.yml](.github/workflows/ci-clang-format.yml)
- [.github/workflows/ci-docs.yml](.github/workflows/ci-docs.yml)
- [.github/workflows/ci-osx.yml](.github/workflows/ci-osx.yml)
- [.github/workflows/ci-package.yml](.github/workflows/ci-package.yml)
- [.github/workflows/ci-riscv64.yml](.github/workflows/ci-riscv64.yml)
- [.github/workflows/ci-windows.yml](.github/workflows/ci-windows.yml)
- [.github/workflows/ci-x86.yml](.github/workflows/ci-x86.yml)
- [CTestConfig.cmake](CTestConfig.cmake)
- [api/docs/download.dox](api/docs/download.dox)
- [api/docs/new_release.dox](api/docs/new_release.dox)
- [make/copy.bat](make/copy.bat)
- [make/package.cmake](make/package.cmake)
- [make/version.txt](make/version.txt)
- [suite/nightly.cmake](suite/nightly.cmake)
- [suite/runsuite.cmake](suite/runsuite.cmake)
- [suite/runsuite_common_post.cmake](suite/runsuite_common_post.cmake)
- [suite/runsuite_common_pre.cmake](suite/runsuite_common_pre.cmake)
- [suite/runsuite_wrapper.pl](suite/runsuite_wrapper.pl)

</details>



This document describes DynamoRIO's package generation system, which creates distributable release artifacts containing compiled binaries, libraries, headers, and documentation. Package generation is implemented as a CMake/CTest script that automates multi-configuration builds and uses CPack to create platform-specific installers.

For information about the build system itself, see [6.1 CMake Build System](). For information about continuous integration, see [6.3 Continuous Integration]().

## Overview

Package generation in DynamoRIO produces complete distribution packages suitable for end users and developers. The system:

- Builds multiple configurations (32-bit, 64-bit, debug, release) in a single invocation.
- Generates version numbers from git commit dates or hardcoded defaults in [make/version.txt]().
- Creates platform-specific package formats (TGZ on Linux, ZIP on Windows).
- Includes all necessary runtime files, development headers, and documentation.
- Supports integration with Dr. Memory for combined tool packages.
- Validates build artifacts for distribution requirements (glibc version checks, etc.).

The primary entry point is [make/package.cmake](), which is invoked through CTest's script mode.

Sources: [make/package.cmake:32-43](), [suite/runsuite_wrapper.pl:121-154]()

## Package Build Invocation

### Basic Usage

```mermaid
graph TB
    INVOKE["ctest -S package.cmake,<args>"]
    PARSE["parse_arguments()"]
    SETUP["setup_build_dir()"]
    BUILD32["testbuild_ex(..., arg_32bit=TRUE)"]
    BUILD64["testbuild_ex(..., arg_64bit=TRUE)"]
    CPACK["run CPack generators"]
    OUTPUT["Package artifacts in outdir"]
    
    INVOKE --> PARSE
    PARSE --> SETUP
    SETUP --> BUILD32
    SETUP --> BUILD64
    BUILD32 --> CPACK
    BUILD64 --> CPACK
    CPACK --> OUTPUT
```

**Package Generation Workflow**

The packaging script is invoked via CTest script mode:

```bash
ctest -S make/package.cmake,build=1234;version=11.90.0;outdir=/path/to/output
```

**Required Arguments:**
- `build`: Build number (integer) [make/package.cmake:49]().

**Optional Arguments:**
- `version`: Version string (defaults to major.minor from [make/version.txt]()) [make/package.cmake:52]().
- `ubuild`: Unique build number (defaults to `build` value) [make/package.cmake:51]().
- `outdir`: Output directory for packages (defaults to current directory) [make/package.cmake:53]().
- `cacheappend`: Additional CMake cache entries to append [make/package.cmake:54]().
- `no64` / `32_only`: Skip 64-bit builds [make/package.cmake:55]().
- `no32` / `64_only`: Skip 32-bit builds [make/package.cmake:56]().
- `invoke`: Path to another package script (e.g., Dr. Memory) [make/package.cmake:57]().
- `copy_docs`: Copy documentation to output directory [make/package.cmake:62]().

Sources: [make/package.cmake:48-101]()

### CI Integration

```mermaid
graph LR
    CI_TRIGGER["CI: CI_TARGET=package"]
    WRAPPER["runsuite_wrapper.pl"]
    VERSION_PARSE["Parse VERSION_NUMBER env"]
    ARGS_BUILD["Build args string"]
    INVOKE_PKG["ctest -S package.cmake,args"]
    
    CI_TRIGGER --> WRAPPER
    WRAPPER --> VERSION_PARSE
    VERSION_PARSE --> ARGS_BUILD
    ARGS_BUILD --> INVOKE_PKG
```

**CI Package Build Flow**

The CI system invokes package builds through [suite/runsuite_wrapper.pl]():

1. Detects `$ENV{'CI_TARGET'} eq 'package'` [suite/runsuite_wrapper.pl:121]().
2. Extracts build number from `$ENV{'VERSION_NUMBER'}` using regex `/-(\d+)$/` [suite/runsuite_wrapper.pl:124-126]().
3. Constructs argument string with `build=`, `version=`, and optional `copy_docs` [suite/runsuite_wrapper.pl:132-139]().
4. Can invoke Dr. Memory packaging via `invoke=` argument [suite/runsuite_wrapper.pl:145]().
5. Executes `ctest -VV -S "${osdir}/../make/package.cmake${args}"` [suite/runsuite_wrapper.pl:147]().

Sources: [suite/runsuite_wrapper.pl:121-154](), [.github/workflows/ci-package.yml:120-133]()

## Version Number Management

### Version Determination

```mermaid
graph TB
    READ_FILE["Read make/version.txt"]
    ENV_CHECK{"VERSION_NUMBER env set?"}
    GIT_LOG["git log -n 1 --format=%ct"]
    GIT_DAYS["Divide by seconds/day"]
    COMPOSE["VERSION_NUMBER=Major.Minor.Patch"]
    
    READ_FILE --> ENV_CHECK
    ENV_CHECK -->|No| GIT_LOG
    GIT_LOG --> GIT_DAYS
    GIT_DAYS --> COMPOSE
    ENV_CHECK -->|Yes| COMPOSE
```

**Version Number Computation**

Version numbers follow the format `MAJOR.MINOR.PATCHLEVEL`:

- **Major.Minor**: Read from [make/version.txt]() [ .github/workflows/ci-package.yml:109]().
- **Patchlevel**: Computed automatically in CI based on the number of days since the UNIX epoch for the latest git commit [ .github/workflows/ci-package.yml:111]().

In manual triggers via GitHub Actions, the version and build number can be provided as inputs [ .github/workflows/ci-package.yml:43-54]().

Sources: [ .github/workflows/ci-package.yml:99-118](), [make/version.txt:1]()

## Multi-Configuration Builds

### Build Matrix

```mermaid
graph TB
    PACKAGE_START["package.cmake entry"]
    
    subgraph "32-bit Builds"
        BUILD32_DEBUG["testbuild_ex(debug=ON, 32bit=ON)"]
        BUILD32_RELEASE["testbuild_ex(debug=OFF, 32bit=ON)"]
    end
    
    subgraph "64-bit Builds"
        BUILD64_DEBUG["testbuild_ex(debug=ON, 64bit=ON)"]
        BUILD64_RELEASE["testbuild_ex(debug=OFF, 64bit=ON)"]
    end
    
    INSTALL_ALL["Install to shared exports/"]
    CPACK_RUN["CPack: package exports/"]
    
    PACKAGE_START --> BUILD32_DEBUG
    PACKAGE_START --> BUILD32_RELEASE
    PACKAGE_START --> BUILD64_DEBUG
    PACKAGE_START --> BUILD64_RELEASE
    
    BUILD32_DEBUG --> INSTALL_ALL
    BUILD32_RELEASE --> INSTALL_ALL
    BUILD64_DEBUG --> INSTALL_ALL
    BUILD64_RELEASE --> INSTALL_ALL
    
    INSTALL_ALL --> CPACK_RUN
```

**Multi-Configuration Build Process**

The packaging script builds multiple configurations to be merged into a single distribution:

1. **32-bit/64-bit**: Controlled by `arg_no32` and `arg_no64` [make/package.cmake:84-91]().
2. **Debug/Release**: Each bitwidth is typically built in both `Debug` and `RelWithDebInfo` modes.
3. **Cross-Compilation**: Supports AArch64, ARM, and Android via toolchain files [make/package.cmake:104-133]().

The `BUILD_PACKAGE` CMake variable is set to `ON` for these builds to enable package-specific logic [make/package.cmake:166]().

Sources: [make/package.cmake:162-183](), [suite/runsuite.cmake:71-85]()

## CPack Integration

### CPack Configuration

CPack is used to aggregate the results of the various builds into a single archive.

**Platform-Specific Generators:**
- **Linux**: Generates `.tar.gz` archives [ .github/workflows/ci-package.yml:139]().
- **Windows**: Generates `.zip` archives.

**Automation via runsuite.cmake:**
The `arg_package` flag in `runsuite.cmake` indicates that a package should be built from the resulting build directories [suite/runsuite.cmake:71-75](). When `arg_automated_ci` is active during a package build, `BUILD_TESTS` is disabled to keep the package clean of test binaries [suite/runsuite.cmake:125-128]().

Sources: [suite/runsuite.cmake:115-133](), [make/package.cmake:32-43]()

## CI Workflow for Release Artifacts

### GitHub Actions: ci-package.yml

The `ci-package` workflow automates the creation of release artifacts:

- **Schedule**: Runs weekly (Saturdays at 2 AM) [ .github/workflows/ci-package.yml:41]().
- **Jobs**:
    - `linux-x86`: Builds a combined 32-bit and 64-bit Linux package [ .github/workflows/ci-package.yml:64]().
    - `linux-aarch64`: Builds an AArch64 Linux package [ .github/workflows/ci-package.yml:143]().
    - `windows-x86`: Builds a Windows package (typically via a separate Windows runner).
- **Documentation**: The `ci-docs` workflow specifically handles building and deploying Doxygen documentation to the `dynamorio.github.io` repository [ .github/workflows/ci-docs.yml:130-138]().

Sources: [ .github/workflows/ci-package.yml:37-54](), [ .github/workflows/ci-docs.yml:36-55]()

## Dr. Memory Integration

DynamoRIO packages often include Dr. Memory. This is handled via the `invoke` argument in `package.cmake`:

1. The CI environment clones the `drmemory` repository [ .github/workflows/ci-package.yml:78]().
2. The `runsuite_wrapper.pl` script adds the `invoke` parameter pointing to `drmemory/package.cmake` [suite/runsuite_wrapper.pl:145]().
3. This allows the DynamoRIO packaging process to trigger the Dr. Memory packaging process, resulting in a unified tool suite.

Sources: [suite/runsuite_wrapper.pl:140-146](), [make/package.cmake:39-42]()

## Versioning Data Flow

```mermaid
graph LR
    V_FILE["make/version.txt"]
    GIT_COMMIT["git log (commit timestamp)"]
    GHA_INPUT["GHA workflow_dispatch inputs"]
    
    V_FILE --> VERSION_LOGIC["Get Version Step (CI)"]
    GIT_COMMIT --> VERSION_LOGIC
    GHA_INPUT --> VERSION_LOGIC
    
    VERSION_LOGIC --> ENV_VAR["VERSION_NUMBER Env Var"]
    ENV_VAR --> RUNSUITE["runsuite_wrapper.pl"]
    RUNSUITE --> PKG_CMAKE["package.cmake"]
```

Sources: [ .github/workflows/ci-package.yml:99-118](), [suite/runsuite_wrapper.pl:121-136]()

## Build Tooling Association

```mermaid
graph TD
    subgraph "Scripting Space"
        WRAPPER["runsuite_wrapper.pl"]
        RUNSUITE["runsuite.cmake"]
        PKG_CMAKE["package.cmake"]
    end

    subgraph "CMake Entity Space"
        B_PKG["BUILD_PACKAGE (BOOL)"]
        V_NUM["VERSION_NUMBER (STRING)"]
        B_NUM["BUILD_NUMBER (STRING)"]
        CPACK_PROJ["cpack_project_name"]
    end

    WRAPPER -- "invokes" --> PKG_CMAKE
    PKG_CMAKE -- "includes" --> RUNSUITE_PRE["runsuite_common_pre.cmake"]
    PKG_CMAKE -- "sets" --> B_PKG
    PKG_CMAKE -- "sets" --> V_NUM
    PKG_CMAKE -- "sets" --> B_NUM
    RUNSUITE -- "sets" --> CPACK_PROJ
```

Sources: [make/package.cmake:142-168](), [suite/runsuite.cmake:35](), [suite/runsuite_wrapper.pl:147]()

---

# Page: Developer Reference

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

# Page: Configuration and Options System

# Configuration and Options System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/config.c](core/config.c)
- [core/config.h](core/config.h)
- [core/fcache.c](core/fcache.c)
- [core/heap.c](core/heap.c)
- [core/heap.h](core/heap.h)
- [core/lib/globals_shared.h](core/lib/globals_shared.h)
- [core/options.c](core/options.c)
- [core/optionsx.h](core/optionsx.h)
- [core/win32/inject_shared.c](core/win32/inject_shared.c)
- [core/win32/inject_shared.h](core/win32/inject_shared.h)
- [make/configure.cmake.h](make/configure.cmake.h)

</details>



## Purpose and Scope

The Configuration and Options System provides a centralized mechanism for defining, parsing, storing, and accessing runtime configuration parameters throughout DynamoRIO. This system uses a novel multi-include pattern in [core/optionsx.h]() to define options once and automatically generate the necessary data structures, parsing code, default values, and access patterns.

The system supports both compile-time internal options (only visible in `INTERNAL` builds) and external options (always visible). Options can be static (set once at startup) or dynamic (modifiable at runtime).

---

## Architecture Overview

The options system is built around three key components:

1. **Option Definitions** ([core/optionsx.h]()): A single declarative file that defines all options using macros.
2. **Option Management** ([core/options.c]()): Parsing, validation, and synchronization logic.
3. **Option Access** ([core/lib/globals_shared.h]()): Macros for safe, lock-protected access to option values.

```mermaid
graph TB
    subgraph "Option Definition Layer"
        OPTIONSX["optionsx.h<br/>Single source of truth"]
    end
    
    subgraph "Generated Components"
        STRUCT["options_t structure<br/>(in globals.h)"]
        DEFAULTS["default_internal_options<br/>const struct"]
        TRAITS["option_traits[]<br/>metadata array"]
        PARSING["Parsing logic<br/>(in options.c)"]
    end
    
    subgraph "Access Layer"
        DYNAMO_OPT["DYNAMO_OPTION(opt)<br/>Lock-protected access"]
        INTERNAL_OPT["INTERNAL_OPTION(opt)<br/>Internal-only access"]
    end
    
    subgraph "Storage"
        RUNTIME_OPTS["dynamo_options<br/>Global runtime options"]
        TEMP_OPTS["temp_options<br/>Temporary parse buffer"]
        LOCK["options_lock<br/>Read-write lock"]
    end
    
    subgraph "Usage Sites"
        HEAP["heap.c<br/>DYNAMO_OPTION(initial_heap_unit_size)"]
        FCACHE["fcache.c<br/>FCACHE_OPTION(cache_bb_max)"]
        OTHERS["...other modules"]
    end
    
    OPTIONSX -->|"included with<br/>OPTION_COMMAND macro"| STRUCT
    OPTIONSX -->|"included with<br/>OPTION_COMMAND macro"| DEFAULTS
    OPTIONSX -->|"included with<br/>OPTION_COMMAND macro"| TRAITS
    OPTIONSX -->|"included with<br/>OPTION_COMMAND macro"| PARSING
    
    STRUCT --> RUNTIME_OPTS
    STRUCT --> TEMP_OPTS
    DEFAULTS --> RUNTIME_OPTS
    
    DYNAMO_OPT --> RUNTIME_OPTS
    INTERNAL_OPT --> RUNTIME_OPTS
    DYNAMO_OPT -.checks.-> LOCK
    
    HEAP --> DYNAMO_OPT
    FCACHE --> DYNAMO_OPT
    OTHERS --> DYNAMO_OPT
    
    LOCK -.protects.-> RUNTIME_OPTS
    LOCK -.protects.-> TEMP_OPTS
```

**Sources:** [core/optionsx.h:44-59](), [core/options.c:129-154](), [core/lib/globals_shared.h:349-380]()

---

## The Multi-Include Pattern

The core innovation of the options system is the multi-include pattern in `optionsx.h`. This file is included multiple times with different macro definitions to generate different artifacts from the same declarations.

### How the Pattern Works

The file uses `OPTION_COMMAND` macros that are redefined before each include:

```mermaid
graph LR
    subgraph "optionsx.h Structure"
        MACRO1["OPTION_COMMAND(type, name, default_value,<br/>command_line_option, statement,<br/>description, dynamic_flag, pcache)"]
    end
    
    subgraph "Include 1: Structure Definition"
        DEF1["#define OPTION_COMMAND(...) type name;"]
        INC1["#include 'optionsx.h'"]
        RESULT1["→ Generates options_t fields"]
    end
    
    subgraph "Include 2: Default Values"
        DEF2["#define OPTION_COMMAND(...) default_value,"]
        INC2["#include 'optionsx.h'"]
        RESULT2["→ Generates default_internal_options"]
    end
    
    subgraph "Include 3: Metadata Array"
        DEF3["#define OPTION_COMMAND(...)<br/>{'{'}#name, offsetof(...){'}'}"]
        INC3["#include 'optionsx.h'"]
        RESULT3["→ Generates option_traits[] array"]
    end
    
    subgraph "Include 4: Parsing Logic"
        DEF4["#define OPTION_COMMAND(...) statement;"]
        INC4["#include 'optionsx.h'"]
        RESULT4["→ Executes option-specific code"]
    end
    
    MACRO1 --> DEF1
    MACRO1 --> DEF2
    MACRO1 --> DEF3
    MACRO1 --> DEF4
```

**Sources:** [core/optionsx.h:44-59](), [core/options.c:139-231]()

### Option Definition Macros

The system provides several convenience macros that expand to `OPTION_COMMAND`:

| Macro | Purpose | Dynamic | Pcache Effect |
|-------|---------|---------|---------------|
| `OPTION_DEFAULT(type, name, value, desc)` | Standard option with default | STATIC | OP_PCACHE_NOP |
| `DYNAMIC_OPTION_DEFAULT(type, name, value, desc)` | Runtime-modifiable option | DYNAMIC | OP_PCACHE_NOP |
| `PC_OPTION_DEFAULT(type, name, value, desc)` | Affects global persistent cache | STATIC | OP_PCACHE_GLOBAL |
| `PCL_OPTION_DEFAULT(type, name, value, desc)` | Affects local persistent cache | STATIC | OP_PCACHE_LOCAL |
| `OPTION_INTERNAL(type, name, desc)` | Internal-only option | STATIC | OP_PCACHE_NOP |
| `OPTION_ALIAS(new, real, value, flag, pcache)` | Alias for another option | varies | varies |

**Sources:** [core/optionsx.h:71-126]()

---

## Option Types and Structures

### Data Structures

The system uses `options_t` to store all configurable parameters. Metadata about each option is stored in `option_t`.

```mermaid
classDiagram
    class options_t {
        +bool dynamic_options
        +uint stats_logmask
        +pathstring_t logdir
        +liststring_t client_lib
        +...hundreds of fields
    }
    
    class option_t {
        +const char* name
        +uint offset
        +uint size
        +option_type_t type
        +op_pcache_t affects_pcache
        +option_modifier_t modifier
    }
    
    class option_type_t {
        <<enumeration>>
        OPTION_TYPE_bool
        OPTION_TYPE_uint
        OPTION_TYPE_uint_size
        OPTION_TYPE_uint_time
        OPTION_TYPE_uint_addr
        OPTION_TYPE_pathstring_t
        OPTION_TYPE_liststring_t
    }
    
    class option_modifier_t {
        <<enumeration>>
        OPTION_MOD_STATIC
        OPTION_MOD_DYNAMIC
    }
    
    options_t "1" --o "1" dynamo_options : "global instance"
    options_t "1" --o "1" temp_options : "parse buffer"
    options_t "1" --o "1" default_internal_options : "const defaults"
    
    option_t "1" --o "*" option_traits : "metadata array"
    option_t --> option_type_t
    option_t --> option_modifier_t
```

**Sources:** [core/options.c:110-137](), [core/options.c:149-151](), [core/options.c:203-228]()

### Option Types

Each option has a type that determines parsing rules from command-line strings.

| Type | C Type | Parsing Rules |
|------|--------|---------------|
| `bool` | `bool` | `-opt` or `-no_opt` |
| `uint` | `uint` | Decimal or hex with `0x` |
| `uint_size` | `ptr_uint_t` | Number + suffix (B/K/M/G) |
| `uint_time` | `uint` | Number + suffix (s/m), default ms |
| `uint_addr` | `ptr_uint_t` | Hex address with `0x` prefix |
| `pathstring_t` | `char[]` | Quoted path string |
| `liststring_t` | `char[]` | Semicolon-separated, append by default |

**Sources:** [core/options.c:110-127](), [core/optionsx.h:66-68]()

---

## Accessing Options

### Access Macros

DynamoRIO provides two primary macros for accessing options:

**`DYNAMO_OPTION(opt)`** - Thread-safe access with lock assertions. It ensures that the `options_lock` is held (at least for reading) when accessing the global `dynamo_options` structure.

**`INTERNAL_OPTION(opt)`** - Internal-only option access. In `INTERNAL` builds, this is equivalent to `DYNAMO_OPTION`. In release builds, it resolves to a compile-time constant `DEFAULT_INTERNAL_OPTION_VALUE`.

**Sources:** [core/lib/globals_shared.h:349-380]()

### Usage Examples

**Heap allocation sizes:**
The heap manager uses options to define unit sizes.
```c
// From heap.c
static const uint BLOCK_SIZES[] = { ... };
// heap.c uses DYNAMO_OPTION(initial_heap_unit_size) and others
```
**Sources:** [core/heap.c:104-143](), [core/heap.h:165-166]()

**Code cache configuration:**
The fcache manager uses `FCACHE_OPTION` as a shorthand for `dynamo_options.o`.
```c
// From fcache.c
#define FCACHE_OPTION(o) dynamo_options.o

// Usage
#define MIN_EMPTY_HOLE(cache) \
    MAX(((cache)->is_trace ? 64U : ...), MIN_FCACHE_SLOT_SIZE(cache))
```
**Sources:** [core/fcache.c:68-125]()

---

## Option Parsing and Management

### Parsing Flow

The function `set_dynamo_options_common` (aliased or called via `set_dynamo_options`) processes the option string.

```mermaid
sequenceDiagram
    participant Init as options_init()
    participant Parse as set_dynamo_options()
    participant Validate as check_param_bounds()
    participant Lock as options_lock
    
    Init->>Lock: Acquire write lock
    Init->>Parse: Parse option string
    
    loop For each word in option string
        Parse->>Parse: Match against option_traits[]
        
        alt Boolean option
            Parse->>Parse: set_bool_opt()
        else Non-boolean option
            Parse->>Parse: set_nonbool_opt()
        end
        
        Parse->>Parse: Execute OPTION_COMMAND statement block
    end
    
    Parse-->>Init: Return status
    Init->>Validate: check_param_bounds()
    Init->>Lock: Release write lock
```

**Sources:** [core/options.c:367-783]()

### Special Parsing Features

**`liststring_t` Append Behavior:**
The `liststring_t` type (assumed to contain `;`-separated values) appends new specifications to the existing string if multiple instances of the option are provided on the command line.
**Sources:** [core/optionsx.h:66-68]()

---

## Runtime Option Updates

Options marked as `DYNAMIC` can be modified externally while the process is running. This is controlled by the `dynamic_options` option itself.

**Sources:** [core/optionsx.h:55-57](), [core/optionsx.h:94-98]()

### Synchronization Mechanism

Dynamic updates typically happen through `synchronize_dynamic_options()`. This involves:
1. Acquiring a write lock on `options_lock`.
2. Parsing the new configuration into `temp_options`.
3. Copying only the `DYNAMIC` fields from `temp_options` to `dynamo_options`.
4. Executing the associated `statement` block for each updated option.

**Sources:** [core/options.c:203-231](), [core/optionsx.h:61-64]()

---

## Configuration Files and Registry

DynamoRIO looks for configuration in several places depending on the platform and build:

1. **Environment Variables:** e.g., `DYNAMORIO_OPTIONS`.
2. **Config Files:** Located in `/etc/dynamorio` (Global) or `~/.dynamorio` (Local) on Unix. On Windows, they are often in the `USERPROFILE/dynamorio` directory.
3. **Registry (Windows):** If `PARAMS_IN_REGISTRY` is defined, parameters are looked up in the Windows Registry.

**Sources:** [core/config.c:48-70](), [core/config.h:81-111](), [core/win32/inject_shared.h:55-123]()

### Config Variable Search
The system searches for variables defined in `config_var[]`, including:
- `DYNAMORIO_VAR_OPTIONS`
- `DYNAMORIO_VAR_LOGDIR`
- `DYNAMORIO_VAR_HOME`

**Sources:** [core/config.c:127-132]()

---

## Summary of Key Files

| File | Purpose | Key Contents |
|------|---------|--------------|
| [core/optionsx.h]() | Option definitions | All `OPTION_COMMAND` macro definitions |
| [core/lib/globals_shared.h]() | Access macros | `DYNAMO_OPTION`, `INTERNAL_OPTION`, `IF_DEBUG` |
| [core/options.c]() | Implementation | Parsing logic, `option_traits`, dynamic updates |
| [core/config.c]() | Platform config | Config file and environment variable handling |
| [core/heap.c]() | Usage example | Uses options for memory management parameters |

**Sources:** [core/optionsx.h:1-126](), [core/lib/globals_shared.h:121-144](), [core/options.c:109-231](), [core/config.c:1-182]()

---

# Page: Adding New Instruction Set Architectures

# Adding New Instruction Set Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/arch/riscv64/emit_utils.c](core/arch/riscv64/emit_utils.c)
- [core/arch/riscv64/mangle.c](core/arch/riscv64/mangle.c)
- [core/ir/aarch64/codec.py](core/ir/aarch64/codec.py)
- [core/ir/aarch64/codec_v81.txt](core/ir/aarch64/codec_v81.txt)
- [core/ir/aarch64/codecsort.py](core/ir/aarch64/codecsort.py)
- [core/ir/riscv64/codec.c](core/ir/riscv64/codec.c)
- [core/ir/riscv64/codec.h](core/ir/riscv64/codec.h)
- [core/ir/riscv64/codec.py](core/ir/riscv64/codec.py)
- [core/ir/riscv64/isl/README.md](core/ir/riscv64/isl/README.md)
- [core/ir/riscv64/isl/rv32c.txt](core/ir/riscv64/isl/rv32c.txt)
- [core/ir/riscv64/isl/rv64c.txt](core/ir/riscv64/isl/rv64c.txt)
- [core/ir/riscv64/isl/rvc.txt](core/ir/riscv64/isl/rvc.txt)
- [core/ir/riscv64/isl/v.txt](core/ir/riscv64/isl/v.txt)
- [core/ir/riscv64/isl/xtheadcmo.txt](core/ir/riscv64/isl/xtheadcmo.txt)
- [core/ir/riscv64/isl/xtheadsync.txt](core/ir/riscv64/isl/xtheadsync.txt)
- [core/ir/riscv64/trie.h](core/ir/riscv64/trie.h)
- [core/lib/mcxtx_api.h](core/lib/mcxtx_api.h)
- [make/CMake_aarch64_gen_codec.cmake](make/CMake_aarch64_gen_codec.cmake)
- [make/CMake_riscv64_gen_codec.cmake](make/CMake_riscv64_gen_codec.cmake)
- [make/aarch64_check_codec_order.py](make/aarch64_check_codec_order.py)
- [suite/tests/api/ir_aarch64_v81.c](suite/tests/api/ir_aarch64_v81.c)
- [suite/tests/api/ir_aarch64_v82.expect](suite/tests/api/ir_aarch64_v82.expect)
- [suite/tests/api/ir_riscv64.c](suite/tests/api/ir_riscv64.c)
- [suite/tests/api/ir_riscv64.expect](suite/tests/api/ir_riscv64.expect)
- [tools/arm_macros_gen.pl](tools/arm_macros_gen.pl)

</details>



This page provides a comprehensive guide for extending DynamoRIO to support new instruction set architectures (ISAs) or ISA extensions. It covers the codec generation system, operand and instruction pattern definitions, test data formats, and the workflow for generating encoding/decoding functions.

## ISA Support Architecture

DynamoRIO uses a code generation approach for instruction encoding and decoding. The codec system takes human-readable definitions of operands and instruction patterns and generates C functions for encode/decode operations.

### Codec Generation System Architecture

```mermaid
graph TB
    subgraph "Input Space (Natural Language/Spec)"
        OpndDefs["opnd_defs.txt<br/>Operand type definitions"]
        CodecTxt["codec_*.txt<br/>Instruction patterns"]
        ISLFiles["isl/*.txt<br/>(RISC-V specific)"]
    end
    
    subgraph "Code Entity Space (Generators)"
        CodecPy["codec.py<br/>Python generator"]
        CheckOrder["aarch64_check_codec_order.py<br/>Validation"]
        ArmMacroGen["arm_macros_gen.pl<br/>Macro generator"]
    end
    
    subgraph "Generated Code Space"
        OpndDecode["opnd_decode_funcs.h<br/>Operand decoders"]
        OpndEncode["opnd_encode_funcs.h<br/>Operand encoders"]
        DecodeGen["decode_gen_*.h<br/>Instruction decoders"]
        EncodeGen["encode_gen_*.h<br/>Instruction encoders"]
        InstrTrie["instr_info_trie.h<br/>(RISC-V specific)"]
    end
    
    subgraph "Runtime Implementation"
        CodecC["codec.c<br/>Core encode/decode logic"]
        MangleC["mangle.c<br/>ISA-specific mangling"]
        EmitUtilsC["emit_utils.c<br/>Stub generation"]
    end
    
    OpndDefs --> CodecPy
    CodecTxt --> CodecPy
    ISLFiles --> CodecPy
    
    CodecPy --> OpndDecode
    CodecPy --> OpndEncode
    CodecPy --> DecodeGen
    CodecPy --> EncodeGen
    CodecPy --> InstrTrie
    
    OpndDecode --> CodecC
    OpndEncode --> CodecC
    DecodeGen --> CodecC
    EncodeGen --> CodecC
    InstrTrie --> CodecC
    
    CheckOrder -.validates.-> CodecC
```
Sources: [core/ir/aarch64/codec.py:34-43](), [core/ir/riscv64/codec.py:32-37](), [make/CMake_aarch64_gen_codec.cmake:89-110]()

## Operand Type Definitions

Operand types define how instruction operands are represented in the binary encoding. In AArch64, these are defined in `opnd_defs.txt` using a bit mask notation.

### Operand Definition Format
Each operand type is specified with a 32-bit mask showing how bits are used:
- `x`: Bit is read by decoder and generated by encoder.
- `-`: Bit is ignored.
- `^`: High soft bits (allowed to vary by spec but default to 1). [core/ir/aarch64/codec.py:93-95]()

### RISC-V Field Definitions
RISC-V uses a Python-based enum `Field` in `codec.py` to define operand fields like `RD`, `RS1`, and `RS2`. [core/ir/riscv64/codec.py:106-190]()

| Field Name | Bit Range | Purpose |
|------------|-----------|---------|
| `RD` | `inst[11:7]` | Output register |
| `RS1` | `inst[19:15]` | First input register |
| `RS2` | `inst[24:20]` | Second input register |

Sources: [core/ir/aarch64/codec.py:69-95](), [core/ir/riscv64/codec.py:135-189]()

## Instruction Pattern Definitions

Instruction patterns map binary encodings to DynamoRIO opcodes.

### AArch64 Patterns
Defined in `codec_<version>.txt` files. Each line follows:
`<pattern> <nzcv_rw> <enum> <feat> <opcode> <dsts> : <srcs>`

- **Pattern**: 32-bit string of `0`, `1`, `x`.
- **NZCV**: Specifies if the instruction reads/writes condition flags. [core/ir/aarch64/codec.py:57-62]()

### RISC-V ISA Extensions
RISC-V categorizes instructions by extension using the `riscv64_isa_ext_t` enum. [core/ir/riscv64/codec.h:53-88]()
- `RISCV64_ISA_EXT_RV64I`: Base integer ISA.
- `RISCV64_ISA_EXT_V`: Vector extension.
- `RISCV64_ISA_EXT_C`: Compressed instructions.

Sources: [core/ir/aarch64/codec.py:88-100](), [core/ir/riscv64/codec.h:53-88]()

## Implementation Hooks

Adding an ISA requires implementing architecture-specific logic for mangling and code emission.

### Code Mangling (`mangle.c`)
The `mangle.c` file handles instruction transformation for transparency. Key functions include:
- `insert_push_all_registers`: Saves machine state before clean calls. [core/arch/riscv64/mangle.c:74-78]()
- `insert_clear_eflags`: Architecture-specific flag clearing. [core/arch/riscv64/mangle.c:67-72]()

### Emit Utilities (`emit_utils.c`)
Handles the generation of exit stubs and fragment linking.
- `insert_exit_stub_other_flags`: Emits code for exit stubs (e.g., saving registers to TLS slots). [core/arch/riscv64/emit_utils.c:113-116]()
- `get_target_pc_slot`: Calculates the address for the jump target in a stub. [core/arch/riscv64/emit_utils.c:99-106]()

Sources: [core/arch/riscv64/mangle.c:74-189](), [core/arch/riscv64/emit_utils.c:72-116]()

## Testing Infrastructure

New ISAs must be validated using IR tests and disassembly expectations.

### IR Tests
IR tests (e.g., `ir_riscv64.c`) use `INSTR_CREATE_*` macros to build instructions and verify their encoding. [suite/tests/api/ir_riscv64.c:53-61]()

### Disassembly Expectation Format
The `.expect` files define the canonical disassembly for a sequence of bytes.
```text
lb     (a1)[1byte] -> a0
lbu    -1(a1)[1byte] -> zero
lh     +2047(a1)[2byte] -> a0
```
Sources: [suite/tests/api/ir_riscv64.c:53-100](), [suite/tests/api/ir_riscv64.expect:1-10]()

## Codec Validation Tools

DynamoRIO provides scripts to ensure codec consistency.

### AArch64 Order Validation
`aarch64_check_codec_order.py` verifies that:
1. Operand patterns in `opnd_defs.txt` are sorted. [make/aarch64_check_codec_order.py:93-97]()
2. The order in `opnd_defs.txt` matches the C implementation in `codec.c`. [make/aarch64_check_codec_order.py:101-105]()

### Codec Sorting
`codecsort.py` automatically reorders instructions in `codec_<version>.txt` by opcode and assigns unique enum values. [core/ir/aarch64/codecsort.py:80-113]()

**Validation Workflow**
```mermaid
graph LR
    subgraph "Validation Script (aarch64_check_codec_order.py)"
        CheckOrder["check()"]
        FilterLines["filter_lines()"]
    end
    
    subgraph "Source Files"
        OpndDefs["opnd_defs.txt"]
        CodecC["codec.c"]
    end
    
    OpndDefs --> FilterLines
    CodecC --> FilterLines
    FilterLines --> CheckOrder
    CheckOrder -- "Mismatch Error" --> Developer
```
Sources: [make/aarch64_check_codec_order.py:44-83](), [core/ir/aarch64/codecsort.py:118-132]()

## Working with ARM/Thumb (32-bit)

For ARM 32-bit (A32/T32), the framework uses Perl-based generation.

### ARM Macro Generation
`arm_macros_gen.pl` extracts signature information from decoding tables to construct `INSTR_CREATE_*` macros. [tools/arm_macros_gen.pl:33-39]()

Key features:
- Handles Thumb (`T32`) vs ARM (`A32`) differences based on filename. [tools/arm_macros_gen.pl:75-76]()
- Collapses operand types to simplify macro signatures. [tools/arm_macros_gen.pl:103-105]()

Sources: [tools/arm_macros_gen.pl:1-53](), [tools/arm_macros_gen.pl:72-105]()

---

# Page: Creating Client Tools

# Creating Client Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [api/docs/bt.dox](api/docs/bt.dox)
- [api/docs/intro.dox](api/docs/intro.dox)
- [api/docs/release.dox](api/docs/release.dox)
- [api/docs/samples.dox](api/docs/samples.dox)
- [api/samples/CMakeLists.txt](api/samples/CMakeLists.txt)
- [api/samples/bbbuf.c](api/samples/bbbuf.c)
- [api/samples/bbcount.c](api/samples/bbcount.c)
- [api/samples/bbsize.c](api/samples/bbsize.c)
- [api/samples/countcalls.c](api/samples/countcalls.c)
- [api/samples/div.c](api/samples/div.c)
- [api/samples/inc2add.c](api/samples/inc2add.c)
- [api/samples/inline.c](api/samples/inline.c)
- [api/samples/inscount.cpp](api/samples/inscount.cpp)
- [api/samples/instrace_simple.c](api/samples/instrace_simple.c)
- [api/samples/instrace_x86.c](api/samples/instrace_x86.c)
- [api/samples/instrcalls.c](api/samples/instrcalls.c)
- [api/samples/memtrace_simple.c](api/samples/memtrace_simple.c)
- [api/samples/memtrace_x86.c](api/samples/memtrace_x86.c)
- [api/samples/memval_simple.c](api/samples/memval_simple.c)
- [api/samples/opcodes.c](api/samples/opcodes.c)
- [api/samples/prefetch.c](api/samples/prefetch.c)
- [api/samples/ssljack.c](api/samples/ssljack.c)
- [api/samples/stats.c](api/samples/stats.c)
- [core/CMakeLists.txt](core/CMakeLists.txt)
- [core/arch/aarch64/emit_utils.c](core/arch/aarch64/emit_utils.c)
- [core/arch/aarchxx/mangle.c](core/arch/aarchxx/mangle.c)
- [core/arch/arch.c](core/arch/arch.c)
- [core/arch/arch.h](core/arch/arch.h)
- [core/arch/arch_exports.h](core/arch/arch_exports.h)
- [core/arch/arm/emit_utils.c](core/arch/arm/emit_utils.c)
- [core/arch/emit_utils_shared.c](core/arch/emit_utils_shared.c)
- [core/arch/interp.c](core/arch/interp.c)
- [core/arch/mangle_shared.c](core/arch/mangle_shared.c)
- [core/arch/x86/emit_utils.c](core/arch/x86/emit_utils.c)
- [core/arch/x86/mangle.c](core/arch/x86/mangle.c)
- [core/lib/dr_config.h](core/lib/dr_config.h)
- [core/lib/dr_inject.h](core/lib/dr_inject.h)
- [core/lib/instrument.c](core/lib/instrument.c)
- [core/lib/instrument.h](core/lib/instrument.h)
- [core/translate.c](core/translate.c)
- [core/win32/injector.c](core/win32/injector.c)
- [libutil/CMakeLists.txt](libutil/CMakeLists.txt)
- [libutil/dr_config.c](libutil/dr_config.c)
- [libutil/dr_frontend.h](libutil/dr_frontend.h)
- [libutil/dr_frontend_common.c](libutil/dr_frontend_common.c)
- [libutil/dr_frontend_private.h](libutil/dr_frontend_private.h)
- [libutil/dr_frontend_unix.c](libutil/dr_frontend_unix.c)
- [libutil/dr_frontend_win.c](libutil/dr_frontend_win.c)
- [make/DynamoRIOConfig.cmake.in](make/DynamoRIOConfig.cmake.in)
- [make/policies.cmake](make/policies.cmake)
- [make/utils.cmake](make/utils.cmake)
- [make/utils_exposed.cmake](make/utils_exposed.cmake)
- [suite/tests/CMakeLists.txt](suite/tests/CMakeLists.txt)
- [suite/tests/client-interface/abort.dll.c](suite/tests/client-interface/abort.dll.c)
- [suite/tests/client-interface/memval-test.c](suite/tests/client-interface/memval-test.c)
- [suite/tests/client-interface/memval-test.expect](suite/tests/client-interface/memval-test.expect)
- [suite/tests/client-interface/retaddr.c](suite/tests/client-interface/retaddr.c)
- [suite/tests/libutil/frontend_test.c](suite/tests/libutil/frontend_test.c)
- [suite/tests/libutil/frontend_test.template](suite/tests/libutil/frontend_test.template)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/drdeploy.c](tools/drdeploy.c)

</details>



This document provides a comprehensive guide to developing custom client tools for the DynamoRIO dynamic binary instrumentation framework. It covers the architecture of client tools, the process of creating them, and best practices for implementation. For information about adding support for new CPU architectures, see [7.2 Adding New Instruction Set Architectures]().

## DynamoRIO Client Architecture

DynamoRIO's client interface allows for powerful binary analysis and instrumentation without modifying application source code. Clients are shared libraries that use the DynamoRIO API to register for events and manipulate application code at runtime.

```mermaid
graph TD
    ["Target Application Process"] --> ["DynamoRIO Core Engine"]
    ["DynamoRIO Core Engine"] --> ["Code Cache Management"]
    ["DynamoRIO Core Engine"] --> ["Event System"]
    ["Event System"] --> ["Client API"]
    ["Client API"] --> ["Client Tool Library"]
    
    subgraph "Client Implementation"
        ["Client Tool Library"] --> ["dr_client_main(client_id, argc, argv)"]
        ["dr_client_main(client_id, argc, argv)"] --> ["Register Event Callbacks"]
        ["Register Event Callbacks"] --> ["Event Callback Functions"]
    end
    
    subgraph "DynamoRIO Core"
        ["Code Cache Management"]
        ["Event System"]
        ["Client API"]
    end
```

Sources: [core/lib/instrument.c:86-89](), [core/lib/instrument.c:194-282]()

### Event-Based Instrumentation Model

DynamoRIO uses an event-based model where clients register callbacks for events such as basic block creation, thread initialization, and module loading.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant DR as "DynamoRIO Core"
    participant Client as "Client Tool"
    
    App->>DR: Execute code
    DR->>DR: Intercept execution
    DR->>DR: Build basic block
    DR->>Client: Call basic_block_event callback
    Client->>Client: Analyze/instrument code
    Client->>DR: Return instrumented code
    DR->>DR: Cache modified code
    DR->>App: Execute modified code
```

Sources: [core/lib/instrument.c:149-191](), [core/lib/instrument.c:223-302]()

## Creating a New Client Tool

### Basic Structure of a Client Tool

Every DynamoRIO client must have the following components:

1. A `dr_client_main` (or legacy `dr_init`) function as the entry point [core/lib/instrument.c:87-88]().
2. Registration for desired events using `dr_register_*_event` functions [core/lib/instrument.c:158-161]().
3. Callback functions to handle the events.

Here's the basic structure of a client tool:

```c
#include "dr_api.h"

DR_EXPORT void 
dr_client_main(client_id_t id, int argc, const char *argv[]) {
    /* Initialize client */
    
    /* Register for events */
    dr_register_bb_event(event_basic_block);
    dr_register_thread_init_event(event_thread_init);
    dr_register_thread_exit_event(event_thread_exit);
}

/* Callback implementations */
static dr_emit_flags_t
event_basic_block(void *drcontext, void *tag, instrlist_t *bb,
                 bool for_trace, bool translating) {
    /* Analyze and instrument the basic block */
    return DR_EMIT_DEFAULT;
}
```

Sources: [core/lib/instrument.c:87-88](), [core/lib/instrument.c:223-246]()

### Building a Client Tool with CMake

To build a client tool, create a `CMakeLists.txt` file that uses DynamoRIO's CMake configuration functions. The key function is `configure_DynamoRIO_client()`, which sets up compilation flags, include paths, and linking for client libraries [make/DynamoRIOConfig.cmake.in:53-56]().

#### Basic Client CMake Configuration

```cmake
cmake_minimum_required(VERSION 3.14)
project(my_client)

# Locate the DynamoRIO installation
find_package(DynamoRIO)

# Create the client as a shared library
add_library(my_client SHARED my_client.c)

# Configure as a DynamoRIO client
configure_DynamoRIO_client(my_client)

# Link with DynamoRIO extensions
use_DynamoRIO_extension(my_client drmgr)
```

The `configure_DynamoRIO_client()` function performs several critical steps:
1. Sets appropriate compiler flags for client compilation (e.g., `/GS-` on Windows) [api/samples/CMakeLists.txt:139-148]().
2. Adds DynamoRIO header directories to include paths.
3. Links against the DynamoRIO library.
4. Optionally sets up RPATH for finding shared libraries [make/DynamoRIOConfig.cmake.in:163-167]().

#### CMake Functions for Client Building

| Function | Purpose |
|----------|---------|
| `configure_DynamoRIO_client(target)` | Configures a shared library as a DynamoRIO client [make/DynamoRIOConfig.cmake.in:53-56]() |
| `configure_DynamoRIO_static_client(target)` | Configures a client for static linking into an application [make/DynamoRIOConfig.cmake.in:97-99]() |
| `use_DynamoRIO_extension(target extension)` | Links a client with a DynamoRIO extension library [api/samples/CMakeLists.txt:158-160]() |
| `configure_DynamoRIO_standalone(target)` | Configures an executable that uses DynamoRIO as a library [make/DynamoRIOConfig.cmake.in:61-65]() |
| `configure_DynamoRIO_decoder(target)` | Configures a tool to use only the static decoder library [make/DynamoRIOConfig.cmake.in:76-81]() |

Sources: [make/DynamoRIOConfig.cmake.in:34-124](), [api/samples/CMakeLists.txt:155-170]()

#### Client Build Configuration Options

Before calling `configure_DynamoRIO_client()`, you can set optional variables to customize the build:

- `DynamoRIO_RPATH`: If ON, creates a `.drpath` text file on Windows/Android containing search paths for the loader [make/DynamoRIOConfig.cmake.in:163-175]().
- `DynamoRIO_VISATT`: If ON, explicitly marks required client exports as visible on Linux [make/DynamoRIOConfig.cmake.in:176-182]().
- `DynamoRIO_REG_COMPATIBILITY`: Requests old `REG_` enum symbols instead of `DR_REG_` [make/DynamoRIOConfig.cmake.in:184-190]().

Sources: [make/DynamoRIOConfig.cmake.in:162-195]()

## Advanced Client Tool Development

### Clean Call Implementation

DynamoRIO allows clients to insert "clean calls" to C functions from the instrumented code. The core manages the context switch between the application state and the client's analysis routine [core/arch/mangle_shared.c:82-115]().

The function `insert_get_mcontext_base` is used to retrieve the base of the machine context for spills during clean calls [core/arch/mangle_shared.c:118-130]().

```mermaid
graph LR
    ["Application Execution"] --> ["Save App Context (priv_mcontext_t)"]
    ["Save App Context (priv_mcontext_t)"] --> ["Switch to DynamoRIO Stack"]
    ["Switch to DynamoRIO Stack"] --> ["Execute Client Analysis Routine"]
    ["Execute Client Analysis Routine"] --> ["Restore App Context"]
    ["Restore App Context"] --> ["Resume Application"]
```

Sources: [core/arch/mangle_shared.c:82-115](), [core/arch/mangle_shared.c:118-130]()

### Thread-Local Storage

For thread-specific data, DynamoRIO provides thread-local storage (TLS) functionality. The `spill_state_t` structure maintains scratch space for registers like `xax`, `xbx`, etc., in TLS [core/arch/arch_exports.h:150-167]().

In architecture-specific implementations (e.g., AArch64 or RISC-V), specialized slots like `reg_stolen` are maintained in TLS to preserve application state while DynamoRIO uses a physical register [core/arch/arch_exports.h:158-166]().

Sources: [core/arch/arch_exports.h:150-173](), [core/arch/arch.c:108-126]()

## Deploying and Running Client Tools

After building a client tool, you need to deploy and run it. DynamoRIO provides tools for this: `drrun` for execution and `drconfig` for configuration.

### Deployment Tools

- **drrun**: A launcher that runs applications under DynamoRIO with specified clients [tools/drdeploy.c:138-150]().
- **drconfig**: A tool to register/unregister processes for running under DynamoRIO [tools/drdeploy.c:159-167]().
- **drinject**: A low-level injector tool [tools/drdeploy.c:130-131]().

Sources: [tools/drdeploy.c:125-151](), [tools/drdeploy.c:159-180]()

### Client Deployment Flow

```mermaid
graph TD
    ["drrun command"] --> ["drinjectlib/drconfiglib"]
    ["drinjectlib/drconfiglib"] --> ["Process Injection"]
    ["Process Injection"] --> ["DynamoRIO Core Init"]
    ["DynamoRIO Core Init"] --> ["Load Client DLL/SO"]
    ["Load Client DLL/SO"] --> ["Execute dr_client_main"]
```

Sources: [tools/drdeploy.c:67-70](), [core/lib/instrument.c:83-89]()

## Real-World Example: Creating a Memory Tracer

Let's examine the structure of a memory tracer client based on the provided samples.

1. **Initialization**: The client registers for basic block events in `dr_client_main`.
2. **Instrumentation**: For each instruction in a basic block, the client checks if it reads or writes memory [api/samples/memtrace_x86.c]().
3. **Clean Call**: If a memory access is found, a clean call is inserted to log the address and size.

The `dr_mcontext_t` structure is used to access register values during these analysis routines [api/docs/release.dox:129-131]().

Sources: [api/samples/CMakeLists.txt:155-161](), [api/docs/release.dox:129-131]()

## Best Practices for Client Tool Development

### 1. Performance and Inlining
Use the `OPTIMIZE_SAMPLES` option in CMake to build clients with optimizations (e.g., `/O2` on Windows), which increases the likelihood of clean call inlining [api/samples/CMakeLists.txt:112-120]().

### 2. Register Management
Avoid using registers directly; use the `drreg` extension to reserve and manage registers for instrumentation code to avoid corrupting application state.

### 3. Debugging
Use the debug version of the DynamoRIO library to enable assertion messages that diagnose API usage errors [api/docs/release.dox:64-68]().

Sources: [api/samples/CMakeLists.txt:112-123](), [api/docs/release.dox:64-68]()

---

# Page: Self-Protection and Security

# Self-Protection and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/fcache.c](core/fcache.c)
- [core/heap.c](core/heap.c)
- [core/heap.h](core/heap.h)
- [core/lib/globals_shared.h](core/lib/globals_shared.h)
- [core/native_exec.c](core/native_exec.c)
- [core/native_exec.h](core/native_exec.h)
- [core/options.c](core/options.c)
- [core/optionsx.h](core/optionsx.h)
- [core/unix/native_elf.c](core/unix/native_elf.c)
- [make/configure.cmake.h](make/configure.cmake.h)
- [suite/tests/api/static_signal.c](suite/tests/api/static_signal.c)
- [suite/tests/api/static_signal.expect](suite/tests/api/static_signal.expect)
- [suite/tests/client-interface/execfault.c](suite/tests/client-interface/execfault.c)
- [suite/tests/common/nativeexec.appdll.c](suite/tests/common/nativeexec.appdll.c)
- [suite/tests/common/nativeexec.c](suite/tests/common/nativeexec.c)
- [suite/tests/common/nativeexec.template](suite/tests/common/nativeexec.template)
- [suite/tests/common/nativeexec_exenative.expect](suite/tests/common/nativeexec_exenative.expect)
- [suite/tests/linux/bad-signal-stack.c](suite/tests/linux/bad-signal-stack.c)
- [suite/tests/linux/signal-base.h](suite/tests/linux/signal-base.h)
- [suite/tests/linux/sigplain-base.h](suite/tests/linux/sigplain-base.h)
- [suite/tests/security-common/selfmod.c](suite/tests/security-common/selfmod.c)
- [suite/tests/security-common/selfmod.template](suite/tests/security-common/selfmod.template)

</details>



## Purpose and Scope

This document describes DynamoRIO's self-protection mechanisms that prevent the application under instrumentation from corrupting or manipulating DynamoRIO's internal state. These protections ensure the integrity and reliability of the runtime system itself.

This page covers:
- Memory protection schemes for DynamoRIO's data and code (`SELFPROT`)
- Thread synchronization mechanisms that maintain consistency during operations
- Protected buffers for interception code and native execution management
- Stack and TLS isolation techniques

For information about transparency features that hide DynamoRIO from application observation, see the transparency documentation. For security enforcement mechanisms that DynamoRIO can apply to applications (like attack detection), see the program shepherding documentation.

---

## Overview of Self-Protection Strategy

DynamoRIO operates in the same address space as the application and must protect its own data structures, code, and control flow from both inadvertent and malicious modifications. The core strategy involves multiple layers of protection:

1. **Memory Protection**: Different categories of DynamoRIO data are protected with read-only permissions and selectively made writable only when needed.
2. **Code Isolation**: Critical interception code and trampolines are isolated in protected buffers.
3. **Thread Synchronization**: Safe spots and synchronization mechanisms ensure consistent state during multi-threaded operations.
4. **Stack Separation**: DynamoRIO uses separate stacks (`dstack`) isolated from application stacks.
5. **Register Protection**: On Unix, segment registers are stolen and protected from application access.

Sources: [core/heap.c:70-102](), [core/optionsx.h:1152-1175]()

---

## Data Section Protection (SELFPROT)

### Protection Levels

DynamoRIO divides its writable data into protection categories, each with different access patterns. These are controlled via the `SELFPROT` options.

```mermaid
graph TB
    subgraph "DynamoRIO Data Sections"
        NEVER["NEVER_PROTECTED_SECTION<br/>Always writable"]
        RARE["RARELY_PROTECTED_SECTION<br/>Protected, rarely modified"]
        FREQ["FREQ_PROTECTED_SECTION<br/>Protected, frequently modified"]
        CXTSW["CXTSW_PROTECTED_SECTION<br/>Protected, modified on context switches"]
    end
    
    subgraph "Protection Mechanism"
        LOCK["datasec_lock[section]"]
        WRITABLE["datasec_writable_* counter"]
        MPROTECT["OS memory protection<br/>(mprotect/VirtualProtect)"]
    end
    
    RARE --> LOCK
    FREQ --> LOCK
    CXTSW --> LOCK
    LOCK --> WRITABLE
    WRITABLE --> MPROTECT
    
    subgraph "Usage Pattern"
        INIT["Initialization:<br/>writable=1 (unprotected)"]
        RUNNING["Normal Operation:<br/>writable=0 (protected)"]
        MODIFY["Modification:<br/>writable++ (temporarily writable)"]
    end
    
    INIT --> RUNNING
    RUNNING --> MODIFY
    MODIFY --> RUNNING
```

**Protection Categories (defined via macros in globals.h):**

| Section | Typical Contents | Access Pattern |
|---------|------------------|----------------|
| Never Protected | Locks, atomic variables, initstack | Always writable |
| Rarely Protected | Configuration, rarely-changed globals | Modified during init/options changes |
| Frequently Protected | Thread counts, fragment tables | Modified during common operations |
| Context Switch Protected | Locks used during context switches | Modified during thread sync operations |

In the codebase, variables are explicitly marked using macros such as `DECLARE_NEVERPROT_VAR`. For example, heap statistics are kept in never-protected memory to allow updates without frequent protection changes.

Sources: [core/heap.c:151-157](), [core/optionsx.h:1152-1175]()

---

## Code Cache and Fragment Protection

The code cache (`fcache`) stores instrumented code and must be protected differently than data sections since it requires execute permissions but should not be writable during execution.

```mermaid
graph TB
    subgraph "Code Cache Areas"
        BBCACHE["Basic Block Cache<br/>RX permissions"]
        TRACECACHE["Trace Cache<br/>RX permissions"]
        COARSE["Coarse-Grain Units<br/>RX permissions"]
    end
    
    subgraph "Protection Mechanism"
        VMCODE["vmcode heap allocation<br/>Initially RWX"]
        EMIT["Emission Phase<br/>Write instrumented code"]
        FINALIZE["Finalization<br/>Change to RX"]
    end
    
    VMCODE --> EMIT
    EMIT --> BBCACHE
    EMIT --> TRACECACHE
    EMIT --> COARSE
    EMIT --> FINALIZE
    
    subgraph "Memory Safety"
        BOUNDS["Bounds Checking<br/>is_vmm_reserved_address()"]
        FLUSH["Flush Operations<br/>Require synchronization"]
        RESET["Reset/Delete<br/>Controlled deallocation"]
    end
    
    BBCACHE --> BOUNDS
    TRACECACHE --> BOUNDS
    BOUNDS --> FLUSH
    FLUSH --> RESET
```

**Key Protection Features:**

1. **Controlled Emission**: Code is written to the cache only through controlled emission routines. The cache manager (`fcache.c`) ensures that slots are aligned and headers are correctly initialized.
2. **Execute-Only After Creation**: Once a fragment is created, the cache memory transitions from RWX (during construction) to RX (during execution).
3. **Reachability**: On x64, the heap manager ensures that the `vmcode` region is reachable from other regions via 32-bit offsets.
4. **Self-Modification Detection**: DynamoRIO tracks writable executable regions. If the application modifies its own code, DynamoRIO detects the write and flushes corresponding fragments.

Sources: [core/fcache.c:136-155](), [core/heap.h:103-114](), [suite/tests/security-common/selfmod.c:51-66]()

---

## Native Execution and Retakeover Security

When DynamoRIO allows modules to run natively (via `native_exec`), it must maintain a way to retake control when the application calls back into instrumented code or returns from a native call.

### Native Execution Interception (ELF/Unix)

```mermaid
graph LR
    subgraph "Native Module Interception"
        direction TB
        PLT["PLT/GOT Hooking<br/>_dl_runtime_resolve intercept"]
        RETSTUB["Return Stubs<br/>back_from_native_retstubs"]
        MSR["MSR/Segment Intercepts<br/>Maintain DR TLS while native"]
    end
    
    subgraph "Code Entities"
        TABLE["native_ret_table<br/>generic_table_t"]
        STUB_HEAP["plt_stub_heap<br/>app_pc"]
        RESOLVE["app_dl_runtime_resolve<br/>app_pc"]
    end
    
    PLT --> RESOLVE
    RETSTUB --> TABLE
    TABLE --> STUB_HEAP
```

**Protection Strategy for Native Execution:**
- **Return Stubs**: DR replaces return addresses on the stack with pointers to `back_from_native_retstubs`. This ensures that when a native function returns, it returns to DR's control.
- **PLT Hooking**: For ELF modules, DR intercepts `_dl_runtime_resolve` to catch new cross-module calls.
- **Stack Integrity**: DR maintains a `native_ret_table` to map return stubs back to the original application return targets.

Sources: [core/native_exec.c:58-77](), [core/unix/native_elf.c:85-113](), [core/native_exec.h:120-126]()

---

## Thread Synchronization and Safe Spots

DynamoRIO must synchronize threads during critical operations like flushing, detaching, and suspending. The synchronization mechanisms prevent race conditions that could corrupt DR state.

### Safe Spot Synchronization

Threads can only be synchronized at "safe spots" where DR state is consistent:
- In the dispatch loop (`d_r_dispatch`).
- At fragment exits before entering dispatch.
- During system calls (when at safe syscall points).

The synchronization process uses a `pending_synch_count` mechanism to signal threads to stop at the next safe spot.

Sources: [core/heap.h:214-220](), [core/native_exec.c:199-210]()

---

## Stack Protection and Isolation

DynamoRIO uses separate stacks to isolate its execution from the application stack, preventing stack-based attacks and ensuring consistent operation.

### Stack Isolation Architecture

```mermaid
graph TB
    subgraph "Application Stack"
        APPSTACK["Application Stack<br/>Used by app code"]
    end
    
    subgraph "DynamoRIO Stacks"
        DSTACK["DStack (per-thread)<br/>Used during DR execution"]
        INITSTACK["d_r_initstack (global)<br/>Used during init"]
        SIGSTACK["Signal Stack (Unix)<br/>ALT_STACK_SIZE"]
    end
    
    APPSTACK -.->|"Context switch"| DSTACK
    DSTACK -.->|"Context switch"| APPSTACK
    
    subgraph "Protection Mechanisms"
        VMM["VMM Management<br/>VMM_STACK flag"]
        GUARD["Guard Pages<br/>Detect overflow"]
        NOEXEC["NX Protection<br/>Stack not executable"]
    end
    
    DSTACK --> VMM
    VMM --> GUARD
    SIGSTACK --> GUARD
```

**Key Features:**
- **VMM Management**: Stacks are allocated through the virtual memory manager with the `VMM_STACK` flag.
- **Signal Stacks**: On Unix, DR uses `sigaltstack` to ensure signal handlers run on a DR-controlled stack (`ALT_STACK_SIZE`), preventing them from using the application stack or overflowing the `dstack`.
- **Guard Pages**: The VMM can add guard pages to detect stack overflows.

Sources: [core/heap.h:117-132](), [suite/tests/linux/signal-base.h:63-71](), [suite/tests/linux/signal-base.h:122-130]()

---

## System Call Interception and Signal Security

DynamoRIO monitors system calls and signals to prevent the application from bypassing DR's control or corrupting its environment.

### Signal Handling Security (Unix)

DynamoRIO intercepts signals to ensure they are delivered correctly to the application while protecting DR's own signal handlers.

| Component | Role |
|-----------|------|
| `signal_handler` | Main entry point for signal delivery; checks if signal occurred in DR or app code. |
| `sigaltstack` | Ensures handlers run on a dedicated stack. |
| `ucontext_t` | Used to capture and restore machine state during signal delivery. |

DR also handles cases where the application tries to set a new signal stack while already on one, returning `EPERM` to maintain stack integrity.

Sources: [suite/tests/linux/signal-base.h:110-130](), [suite/tests/linux/signal-base.h:197-215]()

---

## Summary of Protection Mechanisms

| Protection Type | Mechanism | Purpose | Key Entities |
|----------------|-----------|---------|-----------|
| Data Section | Memory protection + locks | Prevent app writes to DR data | `SELFPROT` options, `datasec_lock` |
| Code Cache | RX permissions, VMM tracking | Prevent cache corruption | `fcache.c`, `is_vmm_reserved_address` |
| Native Exec | Return stubs + PLT hooks | Maintain control during native runs | `back_from_native_retstubs`, `native_ret_table` |
| Thread Synch | Safe spots + locks | Consistent multi-thread state | `pending_synch_count`, `d_r_dispatch` |
| Stack | Separate allocations | Isolate DR from app stack | `VMM_STACK`, `sigaltstack` |
| System Calls | Interception + validation | Prevent control flow bypass | `pre_system_call`, `post_system_call` |

Sources: [core/heap.h:117-132](), [core/native_exec.c:58-77](), [core/optionsx.h:1152-1175]()

---

# Page: DynamoRIO Extensions (Ext)

# DynamoRIO Extensions (Ext)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/docs/images/drbbdup_image.svg](api/docs/images/drbbdup_image.svg)
- [api/samples/hot_bbcount.c](api/samples/hot_bbcount.c)
- [api/samples/signal.c](api/samples/signal.c)
- [api/samples/syscall.c](api/samples/syscall.c)
- [api/samples/wrap.c](api/samples/wrap.c)
- [clients/drcachesim/tests/burst_reattach.cpp](clients/drcachesim/tests/burst_reattach.cpp)
- [clients/drcachesim/tests/offline-burst_reattach.templatex](clients/drcachesim/tests/offline-burst_reattach.templatex)
- [ext/drbbdup/CMakeLists.txt](ext/drbbdup/CMakeLists.txt)
- [ext/drbbdup/drbbdup.c](ext/drbbdup/drbbdup.c)
- [ext/drbbdup/drbbdup.dox](ext/drbbdup/drbbdup.dox)
- [ext/drbbdup/drbbdup.h](ext/drbbdup/drbbdup.h)
- [ext/drcontainers/drcontainers.dox](ext/drcontainers/drcontainers.dox)
- [ext/drcontainers/drtable.c](ext/drcontainers/drtable.c)
- [ext/drcontainers/drtable.h](ext/drcontainers/drtable.h)
- [ext/drcontainers/drvector.c](ext/drcontainers/drvector.c)
- [ext/drcontainers/drvector.h](ext/drcontainers/drvector.h)
- [ext/drcontainers/hashtable.c](ext/drcontainers/hashtable.c)
- [ext/drcontainers/hashtable.h](ext/drcontainers/hashtable.h)
- [ext/drext.h](ext/drext.h)
- [ext/drmgr/drmgr.c](ext/drmgr/drmgr.c)
- [ext/drmgr/drmgr.dox](ext/drmgr/drmgr.dox)
- [ext/drmgr/drmgr.h](ext/drmgr/drmgr.h)
- [ext/droption/droption.dox](ext/droption/droption.dox)
- [ext/droption/droption.h](ext/droption/droption.h)
- [ext/drreg/drreg.c](ext/drreg/drreg.c)
- [ext/drreg/drreg.dox](ext/drreg/drreg.dox)
- [ext/drreg/drreg.h](ext/drreg/drreg.h)
- [ext/drutil/drutil.c](ext/drutil/drutil.c)
- [ext/drutil/drutil.h](ext/drutil/drutil.h)
- [ext/drwrap/drwrap.c](ext/drwrap/drwrap.c)
- [ext/drwrap/drwrap.dox](ext/drwrap/drwrap.dox)
- [ext/drwrap/drwrap.h](ext/drwrap/drwrap.h)
- [ext/drwrap/drwrap_asm_arm.asm](ext/drwrap/drwrap_asm_arm.asm)
- [ext/drwrap/drwrap_asm_x86.asm](ext/drwrap/drwrap_asm_x86.asm)
- [ext/drx/drx.c](ext/drx/drx.c)
- [ext/drx/drx.h](ext/drx/drx.h)
- [ext/drx/drx_time_scale.c](ext/drx/drx_time_scale.c)
- [suite/tests/client-interface/drbbdup-analysis-test.dll.c](suite/tests/client-interface/drbbdup-analysis-test.dll.c)
- [suite/tests/client-interface/drbbdup-no-encode-test.dll.c](suite/tests/client-interface/drbbdup-no-encode-test.dll.c)
- [suite/tests/client-interface/drbbdup-no-encode-test.expect](suite/tests/client-interface/drbbdup-no-encode-test.expect)
- [suite/tests/client-interface/drbbdup-nonzero-test.dll.c](suite/tests/client-interface/drbbdup-nonzero-test.dll.c)
- [suite/tests/client-interface/drbbdup-nonzero-test.expect](suite/tests/client-interface/drbbdup-nonzero-test.expect)
- [suite/tests/client-interface/drbbdup-test.dll.c](suite/tests/client-interface/drbbdup-test.dll.c)
- [suite/tests/client-interface/drbbdup-test.expect](suite/tests/client-interface/drbbdup-test.expect)
- [suite/tests/client-interface/drcontainers-test.dll.c](suite/tests/client-interface/drcontainers-test.dll.c)
- [suite/tests/client-interface/drmgr-test.c](suite/tests/client-interface/drmgr-test.c)
- [suite/tests/client-interface/drmgr-test.dll.c](suite/tests/client-interface/drmgr-test.dll.c)
- [suite/tests/client-interface/drmgr-test.templatex](suite/tests/client-interface/drmgr-test.templatex)
- [suite/tests/client-interface/drreg-cross.dll.c](suite/tests/client-interface/drreg-cross.dll.c)
- [suite/tests/client-interface/drreg-cross.expect](suite/tests/client-interface/drreg-cross.expect)
- [suite/tests/client-interface/drreg-test-shared.h](suite/tests/client-interface/drreg-test-shared.h)
- [suite/tests/client-interface/drreg-test.c](suite/tests/client-interface/drreg-test.c)
- [suite/tests/client-interface/drreg-test.dll.c](suite/tests/client-interface/drreg-test.dll.c)
- [suite/tests/client-interface/drutil-test.dll.c](suite/tests/client-interface/drutil-test.dll.c)
- [suite/tests/client-interface/drwrap-test.appdll.c](suite/tests/client-interface/drwrap-test.appdll.c)
- [suite/tests/client-interface/drwrap-test.dll.c](suite/tests/client-interface/drwrap-test.dll.c)
- [suite/tests/client-interface/drwrap-test.template](suite/tests/client-interface/drwrap-test.template)
- [suite/tests/client-interface/drx-test.dll.c](suite/tests/client-interface/drx-test.dll.c)
- [suite/tests/client-interface/drx-test.templatex](suite/tests/client-interface/drx-test.templatex)
- [suite/tests/client-interface/drx_sleep_scale-test.cpp](suite/tests/client-interface/drx_sleep_scale-test.cpp)
- [suite/tests/client-interface/drx_sleep_scale-test.templatex](suite/tests/client-interface/drx_sleep_scale-test.templatex)
- [suite/tests/client-interface/drx_time_scale-test.c](suite/tests/client-interface/drx_time_scale-test.c)
- [suite/tests/client-interface/drx_time_scale-test.templatex](suite/tests/client-interface/drx_time_scale-test.templatex)
- [suite/tests/client-interface/drx_timeout_scale-test.cpp](suite/tests/client-interface/drx_timeout_scale-test.cpp)
- [suite/tests/client-interface/drx_timeout_scale-test.templatex](suite/tests/client-interface/drx_timeout_scale-test.templatex)
- [suite/tests/client-interface/drxmgr-test.dll.c](suite/tests/client-interface/drxmgr-test.dll.c)
- [suite/tests/client-interface/option_parse.dll.cpp](suite/tests/client-interface/option_parse.dll.cpp)
- [suite/tests/client-interface/option_parse.expect](suite/tests/client-interface/option_parse.expect)

</details>



The DynamoRIO Extension library ecosystem, located in the `ext/` directory, provides high-level APIs that simplify common instrumentation tasks. These extensions build upon the core DynamoRIO API to provide structured management of instrumentation passes, register allocation, function wrapping, and various utility data structures.

## Core Extension APIs: drmgr, drreg, and drutil

The core extensions form the foundation for most modern DynamoRIO clients by coordinating multiple instrumentation components and managing hardware resources.

*   **drmgr (Multi-Instrumentation Manager):** Acts as a mediator for combining multiple instrumentation passes. It replaces the standard basic block event with a multi-stage event model (app2app, analysis, insertion, etc.) and provides priority-based ordering [ext/drmgr/drmgr.c:33-35](). It also manages thread-local storage (TLS) fields to prevent conflicts between different extensions [ext/drmgr/drmgr.h:63-67]().
*   **drreg (Register Management):** A mediator for selecting, preserving, and using registers among multiple instrumentation components [ext/drreg/drreg.c:33-36](). It automates the spilling and restoring of General Purpose Registers (GPRs) and arithmetic flags (`aflags`) [ext/drreg/drreg.c:88-110]().
*   **drutil (Instrumentation Utilities):** Provides routines for complex tasks like obtaining the memory address accessed by an instruction across different architectures (x86, ARM, RISC-V) [ext/drutil/drutil.c:182-197]().

For details, see [Core Extension APIs: drmgr, drreg, drutil](#8.1).

### Extension Interaction Model
This diagram illustrates how a client interacts with the core extensions to instrument an application.

```mermaid
graph TD
    Client["Client Tool"] -->|Register Events| DRMGR["drmgr (Multi-Stage BB Event)"]
    DRMGR -->|App2App Phase| X["App-to-App Transform"]
    DRMGR -->|Analysis Phase| A["Analysis (Read-only)"]
    DRMGR -->|Insertion Phase| I["Instrumentation Insertion"]
    I -->|Reserve Reg| DRREG["drreg (Reg Allocator)"]
    I -->|Get Mem Addr| DRUTIL["drutil (Address Calc)"]
    DRREG -->|Spill/Restore| CC["Code Cache"]
```
**Sources:** [ext/drmgr/drmgr.h:121-152](), [ext/drreg/drreg.c:33-36](), [ext/drutil/drutil.c:182-187]().

---

## Function Wrapping and Symbol Access

Extensions in this category allow clients to intercept application execution at the function level and correlate binary addresses with source-level information.

*   **drwrap (Function Wrapping):** Provides the ability to wrap or replace application functions [ext/drwrap/drwrap.c:24-25](). It supports "pre" and "post" callbacks for function entry and exit, allowing clients to inspect or modify arguments and return values [ext/drwrap/drwrap.c:163-179]().
*   **drsyms (Symbol Access):** (Covered in child pages) Provides a cross-platform API for looking up symbols in ELF, DWARF, and PDB formats.
*   **drcovlib (Code Coverage):** Provides a library for collecting and managed code coverage data (drcov format).

For details, see [Function Wrapping, Symbol Access, and Coverage](#8.2).

---

## Utility Extensions: drx, drbbdup, and drcontainers

These extensions provide common programming utilities and advanced code manipulation patterns.

*   **drx (Extension Utilities):** A collection of miscellaneous routines, including atomic counter updates [ext/drx/drx.h:175-178](), "soft kills" for monitoring process termination [ext/drx/drx.h:184-187](), and instruction note range reservation [ext/drx/drx.c:155-156]().
*   **drbbdup (BB Duplication):** Duplicates basic blocks to allow different instrumentation to be executed based on runtime conditions (e.g., different "cases" for a single block) [ext/drbbdup/drbbdup.c:58-61]().
*   **droption (Option Parsing):** A C++ library for parsing command-line options for both the client and the tool frontend [ext/droption/droption.h:70-79]().
*   **drcontainers (Data Structures):** Provides thread-safe and DynamoRIO-compatible implementations of common data structures like hashtables (`hashtable_t`) [ext/drcontainers/hashtable.h:50-55]() and vectors (`drvector_t`) [ext/drcontainers/drvector.h:48-52]().

For details, see [Utility Extensions: drx, drbbdup, droption, drcontainers](#8.3).

---

## Advanced Extensions

These extensions provide specialized functionality for system-level introspection and hardware-assisted tracing.

*   **drsyscall:** (Covered in child pages) Provides system call parameter introspection and modification.
*   **drcallstack:** (Covered in child pages) Walks the application callstack.
*   **drpttracer:** (Covered in child pages) Interfaces with Intel PT (Processor Trace) for high-performance hardware tracing.
*   **drx_time_scale:** Scales time-related system calls (e.g., `nanosleep`, `epoll_wait`) to facilitate deterministic replay or analysis of time-sensitive applications [ext/drx/drx_time_scale.c:33-35]().

For details, see [Advanced Extensions: drsyscall, drcallstack, drstatecmp, drpttracer](#8.4).

### Extension Entity Mapping
This diagram maps high-level Extension concepts to their primary C structures and initialization functions.

```mermaid
graph LR
    subgraph "Logic Space"
        BB_Manager["Multi-Instrumentation"]
        Reg_Alloc["Register Spilling"]
        Func_Wrap["Function Interception"]
        Options["Command Line Parsing"]
    end

    subgraph "Code Entity Space"
        BB_Manager --- drmgr_init["drmgr_init()"]
        BB_Manager --- cb_entry_t["cb_entry_t"]
        Reg_Alloc --- drreg_init["drreg_init()"]
        Reg_Alloc --- per_thread_t["per_thread_t (drreg)"]
        Func_Wrap --- drwrap_init["drwrap_init()"]
        Func_Wrap --- wrap_entry_t["wrap_entry_t"]
        Options --- droption_t["droption_t<T>"]
    end
```
**Sources:** [ext/drmgr/drmgr.c:108-131](), [ext/drreg/drreg.c:117-129](), [ext/drwrap/drwrap.c:163-179](), [ext/droption/droption.h:143-160]().

**Sources:**
- [ext/drreg/drreg.c:33-129]()
- [ext/drwrap/drwrap.c:24-179]()
- [ext/drmgr/drmgr.c:33-131]()
- [ext/drmgr/drmgr.h:33-152]()
- [ext/drx/drx.c:33-156]()
- [ext/drx/drx.h:175-187]()
- [ext/drutil/drutil.c:182-197]()
- [ext/droption/droption.h:70-160]()
- [ext/drbbdup/drbbdup.c:58-61]()
- [ext/drcontainers/hashtable.h:50-55]()
- [ext/drcontainers/drvector.h:48-52]()
- [ext/drx/drx_time_scale.c:33-35]()

---

# Page: Core Extension APIs: drmgr, drreg, drutil

# Core Extension APIs: drmgr, drreg, drutil

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ext/CMakeLists.txt](ext/CMakeLists.txt)
- [ext/drcontainers/CMakeLists.txt](ext/drcontainers/CMakeLists.txt)
- [ext/drmgr/CMakeLists.txt](ext/drmgr/CMakeLists.txt)
- [ext/drmgr/drmgr.c](ext/drmgr/drmgr.c)
- [ext/drmgr/drmgr.dox](ext/drmgr/drmgr.dox)
- [ext/drmgr/drmgr.h](ext/drmgr/drmgr.h)
- [ext/drreg/drreg.c](ext/drreg/drreg.c)
- [ext/drreg/drreg.dox](ext/drreg/drreg.dox)
- [ext/drreg/drreg.h](ext/drreg/drreg.h)
- [ext/drsyms/CMakeLists.txt](ext/drsyms/CMakeLists.txt)
- [ext/drutil/CMakeLists.txt](ext/drutil/CMakeLists.txt)
- [ext/drutil/drutil.c](ext/drutil/drutil.c)
- [ext/drutil/drutil.h](ext/drutil/drutil.h)
- [ext/drwrap/CMakeLists.txt](ext/drwrap/CMakeLists.txt)
- [ext/drx/CMakeLists.txt](ext/drx/CMakeLists.txt)
- [suite/tests/client-interface/drmgr-test.c](suite/tests/client-interface/drmgr-test.c)
- [suite/tests/client-interface/drmgr-test.dll.c](suite/tests/client-interface/drmgr-test.dll.c)
- [suite/tests/client-interface/drmgr-test.templatex](suite/tests/client-interface/drmgr-test.templatex)
- [suite/tests/client-interface/drreg-test-shared.h](suite/tests/client-interface/drreg-test-shared.h)
- [suite/tests/client-interface/drreg-test.c](suite/tests/client-interface/drreg-test.c)
- [suite/tests/client-interface/drreg-test.dll.c](suite/tests/client-interface/drreg-test.dll.c)
- [suite/tests/client-interface/drutil-test.dll.c](suite/tests/client-interface/drutil-test.dll.c)
- [suite/tests/client-interface/drx-test.templatex](suite/tests/client-interface/drx-test.templatex)

</details>



These core extensions provide essential infrastructure for complex DynamoRIO clients. `drmgr` manages multi-component instrumentation coordination through a priority-based event system. `drreg` provides a sophisticated register management and spill-slot arbitration system, ensuring multiple instrumentation passes do not conflict over hardware registers. `drutil` offers utilities for common instrumentation tasks, such as calculating effective memory addresses.

## 1. drmgr: Multi-Instrumentation Manager

`drmgr` (DynamoRIO Multi-instrumentation Manager) is designed to coordinate multiple independent instrumentation components or "passes" within a single client [ext/drmgr/drmgr.c:33-35](). It replaces standard DynamoRIO events (like `dr_register_bb_event`) with a multi-stage callback system that ensures deterministic ordering and data sharing between analysis and insertion phases [ext/drmgr/drmgr.h:59-114]().

### 1.1. Basic Block Instrumentation Stages
`drmgr` divides basic block processing into five distinct stages, allowing components to perform transformations or analysis at the appropriate time [ext/drmgr/drmgr.h:121-130]():

1.  **app2app**: Transformations on the original application code (e.g., removing instructions) [ext/drmgr/drmgr.h:122-123]().
2.  **Analysis**: Non-destructive examination of the instruction list. Data can be passed to the next stage via a `user_data` pointer [ext/drmgr/drmgr.h:133-145]().
3.  **Insertion**: The primary stage for inserting instrumentation (meta-instructions) [ext/drmgr/drmgr.h:164-165]().
4.  **instru2instru**: Transformations on the already-instrumented code [ext/drmgr/drmgr.h:122-123]().
5.  **meta_instru**: Final pass for transformations on meta-instructions [ext/drmgr/drmgr.h:122-123]().

### 1.2. Implementation and Data Flow
The core of `drmgr` is a set of priority-sorted lists of callbacks [ext/drmgr/drmgr.c:101-131](). When a basic block event occurs, `drmgr` iterates through these lists, executing all registered `app2app` callbacks, then all `analysis` callbacks, and finally iterating through the instructions to trigger `insertion` callbacks [ext/drmgr/drmgr.c:108-130]().

#### Data Flow Diagram: Basic Block Stages
The following diagram illustrates how `drmgr` manages the flow of a basic block through different client components.

```mermaid
graph TD
    subgraph "drmgr_bb_event_handler"
        A["app2app stage"] --> B["analysis stage"]
        B --> C["insertion stage (per instruction)"]
        C --> D["instru2instru stage"]
        D --> E["meta_instru stage"]
    end

    subgraph "Code Entities"
        F["drmgr_xform_cb_t"] -.-> A
        G["drmgr_analysis_cb_t"] -.-> B
        H["drmgr_insertion_cb_t"] -.-> C
        I["cb_entry_t"] -- "Stores" --> F
        I -- "Stores" --> G
    end

    B -- "user_data pointer" --> C
```
Sources: [ext/drmgr/drmgr.h:121-165](), [ext/drmgr/drmgr.c:108-131]()

## 2. drreg: Register Management

`drreg` coordinates register usage to prevent conflicts between different instrumentation components. It automates the process of finding "dead" registers, spilling "live" registers to Thread Local Storage (TLS), and restoring them when no longer needed [ext/drreg/drreg.c:33-36]().

### 2.1. Register Reservation Logic
When a client calls `drreg_reserve_register()`, `drreg` performs the following steps:
1.  **Liveness Analysis**: Checks if the requested register (or any available GPR) is "dead" at the current instruction [ext/drreg/drreg.c:84-87]().
2.  **Spilling**: If no dead register is found, it selects a live register and inserts "meta" spill code to save its value into a TLS slot [ext/drreg/drreg.c:109-110]().
3.  **State Tracking**: Updates the `per_thread_t` structure to track which registers are currently held by which instrumentation components [ext/drreg/drreg.c:117-130]().

### 2.2. AFLAGS Management
Arithmetic flags (aflags) are treated as a special "register" alias [ext/drreg/drreg.c:80](). `drreg` provides `drreg_reserve_aflags()` to preserve flags across instrumentation that might modify them (e.g., `cmp` or `add` instructions) [ext/drreg/drreg.c:156-157]().

#### System Entity Mapping: drreg Internals
This diagram maps the logical concepts of register management to the internal C structures.

```mermaid
classDiagram
    class per_thread_t {
        +instr_t* cur_instr
        +reg_info_t reg[DR_NUM_GPR_REGS]
        +reg_info_t aflags
        +reg_id_t slot_use[MAX_SPILLS]
        +int live_idx
    }
    class reg_info_t {
        +drvector_t live
        +bool in_use
        +bool native
        +reg_id_t xchg
        +int slot
    }
    per_thread_t "1" *-- "many" reg_info_t : tracks
    
    class drreg_operations {
        +drreg_reserve_register()
        +drreg_unreserve_register()
        +drreg_get_app_value()
        +drreg_restore_app_values()
    class drreg_status_t {
        <<enumeration>>
        DRREG_SUCCESS
        DRREG_ERROR_OUT_OF_SLOTS
        DRREG_ERROR_REG_CONFLICT
    }
```
Sources: [ext/drreg/drreg.c:88-130](), [ext/drreg/drreg.h:59-72]()

## 3. drutil: Memory Reference Utilities

`drutil` provides helper functions for common instrumentation patterns, specifically focusing on memory address calculation and manipulation [ext/drutil/drutil.c:7-26]().

### 3.1. Address Calculation
The primary function `drutil_insert_get_mem_addr()` (and its extended version `drutil_insert_get_mem_addr_ex()`) inserts code to calculate the effective address of a memory operand [ext/drutil/drutil.c:183-197](). This is complex on architectures like x86 due to various addressing modes (base, index, scale, displacement) and segment registers.

### 3.2. Implementation Details
*   **x86**: The implementation handles `SIB` bytes, `RIP`-relative addressing, and special cases like `lea` or `xlat` [ext/drutil/drutil.c:161-164]().
*   **RISC (ARM/AArch64/RISC-V)**: Focuses on base-plus-offset or base-plus-shifted-register modes [ext/drutil/drutil.c:165-170]().
*   **Floating Point**: Provides `drutil_opnd_mem_size_in_bytes()` to handle complex memory operand sizes, including `XSAVE` areas [ext/drutil/drutil.c:135-138]().

| Function | Purpose |
| :--- | :--- |
| `drutil_insert_get_mem_addr` | Inserts instructions to compute an app memory operand's effective address into a register. |
| `drutil_opnd_mem_size_in_bytes` | Returns the size of a memory operand, handling platform-specific extensions. |
| `drutil_expand_rep_string` | (x86 only) Expands a `rep` string instruction into a loop for easier instrumentation. |

Sources: [ext/drutil/drutil.c:183-206](), [ext/drutil/drutil.h:1-100]()

## 4. Integration and Usage
The three extensions are frequently used together. `drmgr` provides the framework, `drreg` manages the registers needed for the instrumentation, and `drutil` performs the specific calculations.

### Typical Data Flow in a Client
1.  **Initialization**: Client calls `drmgr_init()`, `drreg_init()`, and `drutil_init()`.
2.  **Registration**: Client registers a `drmgr` insertion event with a specific priority.
3.  **Instrumentation**:
    *   `drreg_reserve_register()` is called to get a scratch register.
    *   `drutil_insert_get_mem_addr()` is called to calculate a target address.
    *   The scratch register is used for analysis (e.g., passed to a clean call).
    *   `drreg_unreserve_register()` is called to release the register.

Sources: [suite/tests/client-interface/drreg-test.dll.c:71-91](), [suite/tests/client-interface/drmgr-test.dll.c:140-155]()

---

# Page: Function Wrapping, Symbol Access, and Coverage

# Function Wrapping, Symbol Access, and Coverage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/samples/signal.c](api/samples/signal.c)
- [api/samples/syscall.c](api/samples/syscall.c)
- [api/samples/wrap.c](api/samples/wrap.c)
- [clients/drcachesim/tests/burst_replace.cpp](clients/drcachesim/tests/burst_replace.cpp)
- [clients/drcachesim/tests/offline-rseq.templatex](clients/drcachesim/tests/offline-rseq.templatex)
- [clients/drcachesim/tests/raw2trace-simple.templatex](clients/drcachesim/tests/raw2trace-simple.templatex)
- [clients/drcachesim/tests/raw2trace_io.cpp](clients/drcachesim/tests/raw2trace_io.cpp)
- [clients/drcachesim/tracer/raw2trace_directory.cpp](clients/drcachesim/tracer/raw2trace_directory.cpp)
- [clients/drcachesim/tracer/raw2trace_directory.h](clients/drcachesim/tracer/raw2trace_directory.h)
- [clients/drcachesim/tracer/raw2trace_launcher.cpp](clients/drcachesim/tracer/raw2trace_launcher.cpp)
- [clients/drcov/drcov.c](clients/drcov/drcov.c)
- [clients/drcov/postprocess/drcov2lcov.cpp](clients/drcov/postprocess/drcov2lcov.cpp)
- [ext/drcovlib/drcovlib.c](ext/drcovlib/drcovlib.c)
- [ext/drcovlib/drcovlib.dox](ext/drcovlib/drcovlib.dox)
- [ext/drcovlib/drcovlib.h](ext/drcovlib/drcovlib.h)
- [ext/drcovlib/modules.c](ext/drcovlib/modules.c)
- [ext/drext.h](ext/drext.h)
- [ext/drsyms/drsyms.dox](ext/drsyms/drsyms.dox)
- [ext/drsyms/drsyms.h](ext/drsyms/drsyms.h)
- [ext/drsyms/drsyms_dwarf.c](ext/drsyms/drsyms_dwarf.c)
- [ext/drsyms/drsyms_elf.c](ext/drsyms/drsyms_elf.c)
- [ext/drsyms/drsyms_macho.c](ext/drsyms/drsyms_macho.c)
- [ext/drsyms/drsyms_obj.h](ext/drsyms/drsyms_obj.h)
- [ext/drsyms/drsyms_pecoff.c](ext/drsyms/drsyms_pecoff.c)
- [ext/drsyms/drsyms_private.h](ext/drsyms/drsyms_private.h)
- [ext/drsyms/drsyms_unix_common.c](ext/drsyms/drsyms_unix_common.c)
- [ext/drsyms/drsyms_unix_frontend.c](ext/drsyms/drsyms_unix_frontend.c)
- [ext/drsyms/drsyms_windows.c](ext/drsyms/drsyms_windows.c)
- [ext/drsyms/libelftc-macho/HOWTOBUILD](ext/drsyms/libelftc-macho/HOWTOBUILD)
- [ext/drsyms/libelftc-macho/lib64/libdwarf.a](ext/drsyms/libelftc-macho/lib64/libdwarf.a)
- [ext/drsyms/libelftc-macho/lib64/libelftc.a](ext/drsyms/libelftc-macho/lib64/libelftc.a)
- [ext/drsyms/libelftc-macho/libelftc-macho.patch](ext/drsyms/libelftc-macho/libelftc-macho.patch)
- [ext/drwrap/drwrap.c](ext/drwrap/drwrap.c)
- [ext/drwrap/drwrap.dox](ext/drwrap/drwrap.dox)
- [ext/drwrap/drwrap.h](ext/drwrap/drwrap.h)
- [ext/drwrap/drwrap_asm_arm.asm](ext/drwrap/drwrap_asm_arm.asm)
- [ext/drwrap/drwrap_asm_x86.asm](ext/drwrap/drwrap_asm_x86.asm)
- [suite/tests/client-interface/drmodtrack-test.dll.cpp](suite/tests/client-interface/drmodtrack-test.dll.cpp)
- [suite/tests/client-interface/drsyms-test.appdll.cpp](suite/tests/client-interface/drsyms-test.appdll.cpp)
- [suite/tests/client-interface/drsyms-test.cpp](suite/tests/client-interface/drsyms-test.cpp)
- [suite/tests/client-interface/drsyms-test.dll.cpp](suite/tests/client-interface/drsyms-test.dll.cpp)
- [suite/tests/client-interface/drsyms-test.templatex](suite/tests/client-interface/drsyms-test.templatex)
- [suite/tests/client-interface/drsyms-testgcc.templatex](suite/tests/client-interface/drsyms-testgcc.templatex)
- [suite/tests/client-interface/drwrap-test-detach.cpp](suite/tests/client-interface/drwrap-test-detach.cpp)
- [suite/tests/client-interface/drwrap-test.appdll.c](suite/tests/client-interface/drwrap-test.appdll.c)
- [suite/tests/client-interface/drwrap-test.dll.c](suite/tests/client-interface/drwrap-test.dll.c)
- [suite/tests/client-interface/drwrap-test.template](suite/tests/client-interface/drwrap-test.template)

</details>



This section documents the DynamoRIO extensions responsible for intercepting function calls, performing symbol lookups across various binary formats, and collecting code coverage data. These components—`drwrap`, `drsyms`, and `drcovlib`—provide the foundation for high-level analysis tools like Dr. Memory and `drcov`.

## 1. Function Wrapping and Replacing (drwrap)

The `drwrap` extension allows clients to intercept function calls by "wrapping" them with pre- and post-call callbacks, or completely replacing an application function with a custom implementation [ext/drwrap/drwrap.h:23-30](). It handles the complexities of stack management, register state preservation, and transparently returning to the original execution flow.

### 1.1 Implementation Architecture
`drwrap` operates by instrumenting the entry point of a target function. For wrapping, it redirects execution to a trampoline that saves the return address and invokes user-defined callbacks [ext/drwrap/drwrap.c:6-22]().

#### Data Flow: Wrapping a Function
The following diagram illustrates the lifecycle of a wrapped function call.

**Figure 1: drwrap Execution Flow**
```mermaid
graph TD
    subgraph "Application Space"
        A["Call to Wrapped Function"] --> B["Function Entry Point"]
        F["Function Return"] --> G["Original Return Address"]
    end

    subgraph "drwrap Logic"
        B --> C["pre_cb Callback"]
        C --> D["Original Function Body"]
        D --> E["post_cb Callback"]
        E --> F
    end

    subgraph "State Management"
        C -.-> |"user_data"| E
        C -.-> |"dr_mcontext_t"| MC["Machine Context"]
    end
```
**Sources:** [ext/drwrap/drwrap.c:162-201](), [ext/drwrap/drwrap.h:40-106]()

### 1.2 Key API Functions
*   `drwrap_wrap()`: Registers pre- and post-callbacks for a specific function address [ext/drwrap/drwrap.h:203-215]().
*   `drwrap_replace()`: Replaces an entire function with another [ext/drwrap/drwrap.h:164-173]().
*   `drwrap_get_mcontext()`: Retrieves the register state within a callback [ext/drwrap/drwrap.h:460-465]().
*   `drwrap_get_arg()`: Accesses function arguments in a calling-convention-agnostic manner [ext/drwrap/drwrap.h:476-485]().

### 1.3 Control Inversion
For advanced use cases (e.g., integration with `drbbdup`), `drwrap` supports a control inversion mode where the client manually invokes the wrapping instrumentation via `drwrap_invoke_insert()` [ext/drwrap/drwrap.h:88-106]().

---

## 2. Symbol Access Library (drsyms)

`drsyms` provides a unified interface for symbol lookup and address-to-line mapping across different platforms and formats, including Windows PDB, ELF symtab, Mach-O symtab, and DWARF [ext/drsyms/drsyms.h:34-42]().

### 2.1 Platform Support and Implementation
The extension uses a backend-specific approach to handle different binary formats:
*   **Windows**: Primarily uses `dbghelp.dll` for PDB files [ext/drsyms/drsyms_windows.c:37-58](). It also supports PECOFF for MinGW/Cygwin DWARF symbols [ext/drsyms/drsyms_windows.c:121-129]().
*   **Unix (Linux/macOS)**: Uses bundled `libelf`, `libdwarf`, and `libelftc` to parse ELF/Mach-O and DWARF data [ext/drsyms/drsyms.dox:84-88]().

**Figure 2: drsyms Component Mapping**
```mermaid
classDiagram
    class "drsyms_API" {
        +drsym_init()
        +drsym_lookup_address()
        +drsym_enumerate_symbols()
    }
    class "drsyms_windows.c" {
        +load_module()
        +unload_module()
        -symbol_lock
    }
    class "drsyms_unix_common.c" {
        +drsym_obj_mod_init()
    }
    class "dbghelp.dll" {
        <<Library>>
        +SymFromAddr()
        +SymGetLineFromAddr64()
    }

    "drsyms_API" --> "drsyms_windows.c" : Windows Backend
    "drsyms_API" --> "drsyms_unix_common.c" : Unix Backend
    "drsyms_windows.c" --> "dbghelp.dll" : Calls
```
**Sources:** [ext/drsyms/drsyms_windows.c:1-129](), [ext/drsyms/drsyms.h:1-118]()

### 2.2 Core Data Structures
*   `drsym_info_t`: Stores symbol names, file paths, and line numbers [ext/drsyms/drsyms.h:137-172]().
*   `mod_entry_t`: (Internal) Tracks loaded modules and their associated symbol data (PDB base or PECOFF data) [ext/drsyms/drsyms_windows.c:121-129]().

### 2.3 Search Paths
On Windows, `drsyms` honors the `_NT_SYMBOL_PATH` environment variable [ext/drsyms/drsyms.dox:99-105](). On Linux, it searches standard locations like `/usr/lib/debug` [ext/drsyms/drsyms.dox:91-94]().

---

## 3. Code Coverage Library (drcovlib)

`drcovlib` is a library for collecting basic block execution coverage. It is the core engine behind the `drcov` tool [ext/drcovlib/drcovlib.h:33-49]().

### 3.1 Coverage Collection and Output
The library tracks which basic blocks are executed and maps them back to their originating modules.

**Figure 3: drcovlib Data Flow**
```mermaid
graph LR
    subgraph "Instrumentation"
        BB["Basic Block Event"] --> TR["Module Tracker"]
        TR --> BUF["Thread-Local Buffer"]
    end

    subgraph "Output (drcovlib_exit)"
        BUF --> LOG["Binary Log (.log)"]
        LOG --> PROC["drcov2lcov Post-processor"]
        PROC --> LCOV["LCOV Text Format"]
    end
```
**Sources:** [ext/drcovlib/drcovlib.h:106-150](), [ext/drcovlib/modules.c:128-182]()

### 3.2 Module Tracking
`drcovlib` maintains a `module_table_t` to map code addresses to unique module IDs, which are then stored in the coverage log to minimize file size [ext/drcovlib/modules.c:47-71]().

*   `bb_entry_t`: Represents a single executed basic block, containing its start offset from the module base, size, and module ID [ext/drcovlib/drcovlib.h:142-150]().
*   `module_entry_t`: Stores metadata for a loaded module, including its preferred base and segment information [ext/drcovlib/modules.c:47-62]().

### 3.3 Post-processing
The `drcov2lcov` tool converts the raw binary logs into the standard LCOV format. It uses `drsyms` to resolve the addresses in the log to source file names and line numbers [clients/drcov/postprocess/drcov2lcov.cpp:33-47]().

| Feature | Description |
| :--- | :--- |
| **Log Format** | Binary by default, supports text mode via `DRCOVLIB_DUMP_AS_TEXT` [ext/drcovlib/drcovlib.h:70](). |
| **Threading** | Supports process-wide or thread-private coverage files [ext/drcovlib/drcovlib.h:78](). |
| **Filtering** | `drcov2lcov` allows filtering by module name or source path [clients/drcov/postprocess/drcov2lcov.cpp:151-167](). |

**Sources:** [ext/drcovlib/drcovlib.h:1-171](), [ext/drcovlib/modules.c:1-125](), [clients/drcov/postprocess/drcov2lcov.cpp:1-105]()

---

# Page: Utility Extensions: drx, drbbdup, droption, drcontainers

# Utility Extensions: drx, drbbdup, droption, drcontainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/docs/images/drbbdup_image.svg](api/docs/images/drbbdup_image.svg)
- [api/samples/hot_bbcount.c](api/samples/hot_bbcount.c)
- [clients/drcachesim/tests/allasm-scattergather-basic-counts-aarch64.templatex](clients/drcachesim/tests/allasm-scattergather-basic-counts-aarch64.templatex)
- [clients/drcachesim/tests/allasm_scattergather_aarch64.asm](clients/drcachesim/tests/allasm_scattergather_aarch64.asm)
- [clients/drcachesim/tests/burst_reattach.cpp](clients/drcachesim/tests/burst_reattach.cpp)
- [clients/drcachesim/tests/offline-allasm-scattergather-basic-counts-aarch64.templatex](clients/drcachesim/tests/offline-allasm-scattergather-basic-counts-aarch64.templatex)
- [clients/drcachesim/tests/offline-burst_reattach.templatex](clients/drcachesim/tests/offline-burst_reattach.templatex)
- [clients/drcachesim/tests/scattergather-aarch64.templatex](clients/drcachesim/tests/scattergather-aarch64.templatex)
- [ext/drbbdup/CMakeLists.txt](ext/drbbdup/CMakeLists.txt)
- [ext/drbbdup/drbbdup.c](ext/drbbdup/drbbdup.c)
- [ext/drbbdup/drbbdup.dox](ext/drbbdup/drbbdup.dox)
- [ext/drbbdup/drbbdup.h](ext/drbbdup/drbbdup.h)
- [ext/drcontainers/drcontainers.dox](ext/drcontainers/drcontainers.dox)
- [ext/drcontainers/drtable.c](ext/drcontainers/drtable.c)
- [ext/drcontainers/drtable.h](ext/drcontainers/drtable.h)
- [ext/drcontainers/drvector.c](ext/drcontainers/drvector.c)
- [ext/drcontainers/drvector.h](ext/drcontainers/drvector.h)
- [ext/drcontainers/hashtable.c](ext/drcontainers/hashtable.c)
- [ext/drcontainers/hashtable.h](ext/drcontainers/hashtable.h)
- [ext/droption/droption.dox](ext/droption/droption.dox)
- [ext/droption/droption.h](ext/droption/droption.h)
- [ext/drx/drx.c](ext/drx/drx.c)
- [ext/drx/drx.h](ext/drx/drx.h)
- [ext/drx/drx_buf.c](ext/drx/drx_buf.c)
- [ext/drx/drx_time_scale.c](ext/drx/drx_time_scale.c)
- [ext/drx/scatter_gather_aarch64.c](ext/drx/scatter_gather_aarch64.c)
- [ext/drx/scatter_gather_shared.c](ext/drx/scatter_gather_shared.c)
- [ext/drx/scatter_gather_shared.h](ext/drx/scatter_gather_shared.h)
- [make/cpp2asm_support.cmake](make/cpp2asm_support.cmake)
- [suite/tests/client-interface/drbbdup-analysis-test.dll.c](suite/tests/client-interface/drbbdup-analysis-test.dll.c)
- [suite/tests/client-interface/drbbdup-no-encode-test.dll.c](suite/tests/client-interface/drbbdup-no-encode-test.dll.c)
- [suite/tests/client-interface/drbbdup-no-encode-test.expect](suite/tests/client-interface/drbbdup-no-encode-test.expect)
- [suite/tests/client-interface/drbbdup-nonzero-test.dll.c](suite/tests/client-interface/drbbdup-nonzero-test.dll.c)
- [suite/tests/client-interface/drbbdup-nonzero-test.expect](suite/tests/client-interface/drbbdup-nonzero-test.expect)
- [suite/tests/client-interface/drbbdup-test.dll.c](suite/tests/client-interface/drbbdup-test.dll.c)
- [suite/tests/client-interface/drbbdup-test.expect](suite/tests/client-interface/drbbdup-test.expect)
- [suite/tests/client-interface/drcontainers-test.dll.c](suite/tests/client-interface/drcontainers-test.dll.c)
- [suite/tests/client-interface/drreg-cross.dll.c](suite/tests/client-interface/drreg-cross.dll.c)
- [suite/tests/client-interface/drreg-cross.expect](suite/tests/client-interface/drreg-cross.expect)
- [suite/tests/client-interface/drx-scattergather-aarch64.cpp](suite/tests/client-interface/drx-scattergather-aarch64.cpp)
- [suite/tests/client-interface/drx-scattergather-aarch64.templatex](suite/tests/client-interface/drx-scattergather-aarch64.templatex)
- [suite/tests/client-interface/drx-test.dll.c](suite/tests/client-interface/drx-test.dll.c)
- [suite/tests/client-interface/drx_buf-test-shared.h](suite/tests/client-interface/drx_buf-test-shared.h)
- [suite/tests/client-interface/drx_buf-test.c](suite/tests/client-interface/drx_buf-test.c)
- [suite/tests/client-interface/drx_buf-test.dll.c](suite/tests/client-interface/drx_buf-test.dll.c)
- [suite/tests/client-interface/drx_sleep_scale-test.cpp](suite/tests/client-interface/drx_sleep_scale-test.cpp)
- [suite/tests/client-interface/drx_sleep_scale-test.templatex](suite/tests/client-interface/drx_sleep_scale-test.templatex)
- [suite/tests/client-interface/drx_time_scale-test.c](suite/tests/client-interface/drx_time_scale-test.c)
- [suite/tests/client-interface/drx_time_scale-test.templatex](suite/tests/client-interface/drx_time_scale-test.templatex)
- [suite/tests/client-interface/drx_timeout_scale-test.cpp](suite/tests/client-interface/drx_timeout_scale-test.cpp)
- [suite/tests/client-interface/drx_timeout_scale-test.templatex](suite/tests/client-interface/drx_timeout_scale-test.templatex)
- [suite/tests/client-interface/drxmgr-test.dll.c](suite/tests/client-interface/drxmgr-test.dll.c)
- [suite/tests/client-interface/option_parse.dll.cpp](suite/tests/client-interface/option_parse.dll.cpp)
- [suite/tests/client-interface/option_parse.expect](suite/tests/client-interface/option_parse.expect)

</details>



This section documents the DynamoRIO utility extensions provided in the `ext/` directory. These libraries offer common routines for instrumentation management, code duplication, option parsing, and efficient data structures tailored for use within the DynamoRIO runtime environment.

## 1. drx: DynamoRIO eXtension Utilities

The `drx` library provides a collection of miscellaneous utility routines that simplify common instrumentation tasks. It depends internally on `drmgr` and `drreg` to manage instruction notes and register spilling [ext/drx/drx.c:42-47]().

### 1.1 Key Features and Implementation
*   **Instruction Note Management**: `drx` allows clients to reserve ranges in the `note` field of `instr_t` structures to avoid conflicts between different extensions [ext/drx/drx.h:102-113]().
*   **Counter Updates**: `drx_insert_counter_update` provides a cross-platform way to insert code that increments a memory-resident counter. It supports 64-bit counters and atomic updates using the `DRX_COUNTER_LOCK` flag [ext/drx/drx.h:134-178]().
*   **Soft Kills**: This feature allows clients to receive events when a process is terminated by another process (e.g., via `TerminateProcess` on Windows or `kill` on Unix), ensuring that exit callbacks are executed [ext/drx/drx.h:184-205]().
*   **Scatter/Gather Expansion**: On x86 and AArch64, `drx` can expand complex scatter and gather instructions into a sequence of scalar loads/stores. This is critical for tools that need to analyze individual memory references within a vector instruction [ext/drx/drx.c:75-77](), [ext/drx/scatter_gather_aarch64.c:34-36]().
*   **Time Scaling**: Recent additions include utilities to scale system call timeouts and sleeps, which is useful for simulating different execution speeds [ext/drx/drx_time_scale.c:33-38]().

### 1.2 Buffer Management (`drx_buf`)
`drx_buf` provides high-performance trace buffers. It manages circular or linear buffers and handles the complexities of spilling registers to save data into these buffers without invoking clean calls [ext/drx/drx_buf.c:110-115]().

**Data Flow: drx Instrumentation**

Title: drx Instrumentation Data Flow
```mermaid
graph TD
    A["Client Call: drx_insert_counter_update"] --> B["drreg_reserve_aflags"]
    B --> C["Instruction Generation (ADD/INC)"]
    C --> D["drreg_unreserve_aflags"]
    D --> E["instrlist_meta_preinsert"]
    
    F["Scatter/Gather Instruction"] --> G["drx_expand_scatter_gather"]
    G --> H["Split BB into Scalar Loops"]
    H --> I["Per-Element Memory Callbacks"]
```
Sources: [ext/drx/drx.c:131-187](), [ext/drx/drx.h:134-178](), [ext/drx/scatter_gather_aarch64.c:158-180]()

## 2. drbbdup: Basic Block Duplication

`drbbdup` is a powerful extension that duplicates basic blocks to allow different instrumentation for the same code depending on runtime conditions. This avoids the overhead of conditional branches inside the instrumentation itself by creating multiple "cases" of a block in the code cache [ext/drbbdup/drbbdup.c:58-61]().

### 2.1 Architecture and Dispatch
The extension uses a dispatcher at the start of the basic block to select which version (case) to execute based on a "runtime encoding" [ext/drbbdup/drbbdup.c:100-103]().

*   **Manager Table**: A hashtable (global or thread-private) tracks `drbbdup_manager_t` structures for each basic block, storing the defined cases and their encodings [ext/drbbdup/drbbdup.c:106-121]().
*   **Dynamic Case Generation**: If `enable_dynamic_handling` is set, `drbbdup` can identify new runtime encodings and trigger a flush to generate a new specialized version of the block [ext/drbbdup/drbbdup.c:108-118]().
*   **Analysis Callbacks**: It provides separate analysis phases: `drbbdup_analyze_orig_t` (once per BB) and `drbbdup_analyze_case_t` (per case) [ext/drbbdup/drbbdup.h:114-150]().

Title: drbbdup Dispatch Mechanism
```mermaid
graph LR
    subgraph "Code Cache Fragment"
        D["Dispatcher (Cmp Encoding)"] -- "Case 0" --> C0["Instrumented BB (Default)"]
        D -- "Case 1" --> C1["Instrumented BB (Case 1)"]
        D -- "Unknown" --> CC["Clean Call: drbbdup_handle_new_case"]
    end
    
    CC --> F["dr_delay_flush_region"]
    F --> G["Regenerate BB with New Case"]
```
Sources: [ext/drbbdup/drbbdup.c:106-121](), [ext/drbbdup/drbbdup.c:172-175](), [ext/drbbdup/drbbdup.h:78-99]()

## 3. droption: Option Parsing

`droption` is a C++ library providing command-line argument parsing for DynamoRIO clients and frontends. It supports various data types including `int`, `bool`, `std::string`, and a specialized `bytesize_t` for memory sizes (supporting 'K', 'M', 'G' suffixes) [ext/droption/droption.h:119-135]().

### 3.1 Scopes and Flags
Options are categorized by `droption_scope_t`:
*   `DROPTION_SCOPE_CLIENT`: Options parsed by the client inside the tool [ext/droption/droption.h:75]().
*   `DROPTION_SCOPE_FRONTEND`: Options intended for the standalone frontend [ext/droption/droption.h:76]().

Flags like `DROPTION_FLAG_ACCUMULATE` allow multiple instances of the same option to be appended into a single string, while `DROPTION_FLAG_SWEEP` collects all unknown options [ext/droption/droption.h:84-113]().

Sources: [ext/droption/droption.h:74-113](), [suite/tests/client-interface/option_parse.dll.cpp:54-83]()

## 4. drcontainers: Data Structures

`drcontainers` provides efficient data structures designed for use in a multi-threaded, low-level runtime environment.

### 4.1 Hashtable (`hashtable_t`)
The hashtable extension provides a synchronized or unsynchronized map.
*   **Key Types**: Supports `HASH_INTPTR`, `HASH_STRING` (case-sensitive/insensitive), and `HASH_CUSTOM` [ext/drcontainers/hashtable.h:58-70]().
*   **Memory Management**: Clients can provide custom allocation/free functions via `hashtable_global_config` [ext/drcontainers/hashtable.h:116-122]().
*   **Addressing**: Uses closed addressing (chaining) [ext/drcontainers/hashtable.h:158]().

### 4.2 Vector (`drvector_t`) and Table (`drtable_t`)
*   **drvector**: A dynamic array implementation [ext/drcontainers/drvector.h]().
*   **drtable**: A table structure optimized for fixed-size entries, often used for mapping IDs to metadata [ext/drcontainers/drtable.h]().

Title: drcontainers Entity Mapping
```mermaid
classDiagram
    class hashtable_t {
        +hash_entry_t** table
        +hash_type_t hashtype
        +hashtable_config_t config
        +hashtable_lookup(key)
        +hashtable_add(key, payload)
    }
    class hash_entry_t {
        +void* key
        +void* payload
        +hash_entry_t* next
    }
    class drvector_t {
        +void** array
        +uint entries
        +uint capacity
    }
    hashtable_t *-- hash_entry_t : contains
```
Sources: [ext/drcontainers/hashtable.h:72-104](), [ext/drcontainers/hashtable.c:157-184](), [ext/drcontainers/drvector.h]()

---

# Page: Advanced Extensions: drsyscall, drcallstack, drstatecmp, drpttracer

# Advanced Extensions: drsyscall, drcallstack, drstatecmp, drpttracer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/drcachesim/drpt2trace/CMakeLists.txt](clients/drcachesim/drpt2trace/CMakeLists.txt)
- [clients/drcachesim/drpt2trace/drir.h](clients/drcachesim/drpt2trace/drir.h)
- [clients/drcachesim/drpt2trace/drpt2trace.cpp](clients/drcachesim/drpt2trace/drpt2trace.cpp)
- [clients/drcachesim/drpt2trace/elf_loader.cpp](clients/drcachesim/drpt2trace/elf_loader.cpp)
- [clients/drcachesim/drpt2trace/libipt/CMakeLists.txt](clients/drcachesim/drpt2trace/libipt/CMakeLists.txt)
- [clients/drcachesim/drpt2trace/pt2ir.cpp](clients/drcachesim/drpt2trace/pt2ir.cpp)
- [clients/drcachesim/drpt2trace/pt2ir.h](clients/drcachesim/drpt2trace/pt2ir.h)
- [clients/drcachesim/tests/offline-kernel-simple.templatex](clients/drcachesim/tests/offline-kernel-simple.templatex)
- [clients/drcachesim/tracer/kcore_copy.cpp](clients/drcachesim/tracer/kcore_copy.cpp)
- [clients/drcachesim/tracer/kcore_copy.h](clients/drcachesim/tracer/kcore_copy.h)
- [clients/drcachesim/tracer/syscall_pt_trace.cpp](clients/drcachesim/tracer/syscall_pt_trace.cpp)
- [clients/drcachesim/tracer/syscall_pt_trace.h](clients/drcachesim/tracer/syscall_pt_trace.h)
- [core/unix/include/linux_stat.h](core/unix/include/linux_stat.h)
- [ext/drmf/common/asm_utils_aarch64.asm](ext/drmf/common/asm_utils_aarch64.asm)
- [ext/drpttracer/drpttracer.c](ext/drpttracer/drpttracer.c)
- [ext/drpttracer/drpttracer.dox](ext/drpttracer/drpttracer.dox)
- [ext/drpttracer/drpttracer.h](ext/drpttracer/drpttracer.h)
- [ext/drsyscall/CMakeLists.txt](ext/drsyscall/CMakeLists.txt)
- [ext/drsyscall/drsyscall.h](ext/drsyscall/drsyscall.h)
- [ext/drsyscall/drsyscall_record.h](ext/drsyscall/drsyscall_record.h)
- [ext/drsyscall/drsyscall_record_lib.c](ext/drsyscall/drsyscall_record_lib.c)
- [ext/drsyscall/drsyscall_record_lib.h](ext/drsyscall/drsyscall_record_lib.h)
- [ext/drsyscall/drsyscall_record_viewer.c](ext/drsyscall/drsyscall_record_viewer.c)
- [ext/drsyscall/linux_defines.h](ext/drsyscall/linux_defines.h)
- [ext/drsyscall/table_linux.c](ext/drsyscall/table_linux.c)
- [suite/tests/client-interface/attach-memory-dump-syscall-test.dll.c](suite/tests/client-interface/attach-memory-dump-syscall-test.dll.c)
- [suite/tests/client-interface/drpttracer_SUDO-test.dll.c](suite/tests/client-interface/drpttracer_SUDO-test.dll.c)
- [suite/tests/client-interface/drsyscall-record-lib-test.c](suite/tests/client-interface/drsyscall-record-lib-test.c)
- [suite/tests/client-interface/drsyscall-record-lib-test.expect](suite/tests/client-interface/drsyscall-record-lib-test.expect)
- [suite/tests/client-interface/syscall-records-test.dll.c](suite/tests/client-interface/syscall-records-test.dll.c)
- [suite/tests/linux/syscall-records.c](suite/tests/linux/syscall-records.c)
- [suite/tests/linux/syscall-records.templatex](suite/tests/linux/syscall-records.templatex)

</details>



This page provides a technical deep dive into the advanced extensions provided by DynamoRIO. These extensions simplify complex tasks such as system call parameter introspection, callstack walking, machine state comparison for side-channel analysis, and hardware-accelerated instruction tracing using Intel Processor Trace (PT).

## 1. drsyscall: System Call Introspection

`drsyscall` provides a platform-independent API for identifying system calls and introspecting their parameters. It abstracts away the differences between system call numbers and argument layouts across different operating systems (Windows, Linux, macOS) and architectures.

### 1.1 Implementation and Data Flow
The extension maintains internal tables mapping system call numbers to metadata, including parameter counts and types (e.g., `CSTRING`, `DRSYS_TYPE_CSTRARRAY`). It utilizes `drmgr` to hook into the system call event stream.

**Key Components:**
*   **System Call Tables:** OS-specific files like `table_linux.c` [ext/drsyscall/table_linux.c:42-42]() and `table_windows_ntoskrnl.c` define the schema for every known system call.
*   **Parameter Iteration:** The API allows clients to iterate through arguments without manually calculating stack offsets or register mappings.
*   **Record/Replay Support:** Recent additions include `drsyscall_record_lib`, which provides structures for serializing system call inputs and outputs for offline analysis.

### 1.2 System Call Recording Architecture
The following diagram illustrates how `drsyscall` captures and serializes system call data using the `syscall_record_t` structure.

**drsyscall Recording Data Flow**
```mermaid
graph TD
    subgraph "Client Space"
        A["dr_client_main"] --> B["drsys_init"]
        B --> C["drmgr_register_pre_syscall_event"]
        B --> D["drmgr_register_post_syscall_event"]
    end

    subgraph "drsyscall Extension"
        E["event_pre_syscall"] --> F["drsyscall_write_pre_syscall_records"]
        G["event_post_syscall"] --> H["drsyscall_write_post_syscall_records"]
        
        F --> I["drsyscall_write_param_record"]
        F --> J["drsyscall_write_memarg_record"]
    end

    subgraph "Data Structures"
        K["syscall_record_t"]
        L["DRSYS_PRECALL_PARAM"]
        M["DRSYS_MEMORY_CONTENT"]
    end

    I --> K
    J --> K
    K -.-> L
    K -.-> M
```
Sources: [ext/drsyscall/drsyscall_record.h:86-147](), [ext/drsyscall/drsyscall_record_lib.c:135-175](), [suite/tests/client-interface/syscall-records-test.dll.c:140-171]()

### 1.3 Key Functions and Types
| Entity | Description | File |
|:---|:---|:---|
| `syscall_record_t` | Packed structure representing a syscall event, parameter, or memory content. | [ext/drsyscall/drsyscall_record.h:86-147]() |
| `drsys_init()` | Initializes the extension and identifies the underlying OS version. | [ext/drsyscall/drsyscall.h:160-160]() |
| `drsyscall_iterate_records()` | Iterates over a serialized stream of syscall records using a callback. | [ext/drsyscall/drsyscall_record_lib.c:48-50]() |
| `syscall_info_t` | Internal metadata structure for syscall argument counts and types. | [ext/drsyscall/table_linux.c:42-42]() |

Sources: [ext/drsyscall/drsyscall_record.h:49-66](), [ext/drsyscall/drsyscall_record_lib.h:80-92](), [ext/drsyscall/table_linux.c:42-90]()

---

## 2. drpttracer: Intel PT Tracing

`drpttracer` is an extension that enables hardware-accelerated instruction tracing via Intel Processor Trace (PT). It manages the setup of the PT hardware, handles the circular trace buffers, and provides the raw data to the client.

### 2.1 Trace Collection Lifecycle
1.  **Initialization:** The client calls `drpttracer_init()` to check for hardware support.
2.  **Session Start:** `drpttracer_create_handle()` allocates the PT metadata and data buffers.
3.  **Collection:** Hardware writes packets (TIP, TNT, FUP) directly to physical memory.
4.  **Buffer Management:** The extension handles the `perf_event` interface on Linux to collect the trace data.
5.  **Stop and Dump:** The client stops tracing and retrieves the raw PT buffer for offline decoding.

### 2.2 pt2ir: PT Decoding and Conversion
Because raw PT traces only contain control-flow changes, they must be "decoded" by following the execution path through the original binary instructions. The `pt2ir_t` class [clients/drcachesim/drpt2trace/pt2ir.h:82-91]() manages this process using `libipt`.

**PT to IR Conversion Logic**
```mermaid
graph LR
    subgraph "Input"
        A["Raw PT Buffer"]
        B["Binary Image (ELF/kcore)"]
    end

    subgraph "pt2ir_t Logic"
        C["pt_insn_decoder"]
        D["pt_insn_next"]
        E["pt2ir_t::convert"]
    end

    subgraph "Output"
        F["DynamoRIO IR (instr_t)"]
        G["memtrace (trace_entry_t)"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```
Sources: [clients/drcachesim/drpt2trace/pt2ir.h:95-131](), [clients/drcachesim/drpt2trace/pt2ir.cpp:105-144](), [clients/drcachesim/drpt2trace/drpt2trace.cpp:83-104]()

### 2.3 Kernel Tracing and kcore
For kernel-space PT tracing, `drpttracer` and associated tools use `/proc/kcore` to provide the instruction bytes needed for decoding. The `kcore_copy_t` class [clients/drcachesim/tracer/kcore_copy.h:49-50]() is responsible for extracting relevant kernel segments.

Sources: [clients/drcachesim/tracer/kcore_copy.cpp:52-85](), [clients/drcachesim/tracer/kcore_copy.cpp:200-206]()

---

## 3. drcallstack: Callstack Walking

`drcallstack` provides a robust mechanism for walking the application's callstack. It is designed to handle various optimization levels, including frame-pointer omission (FPO) on Windows and DWARF/EH-frame based unwinding on Linux.

### 3.1 Unwinding Process
The extension uses a combination of strategies:
1.  **Frame Pointer:** Standard `EBP/RBP` chain walking.
2.  **Symbolic Unwinding:** Uses `drsyms` to access debug information for more accurate walks when frame pointers are missing.
3.  **Scan-based Unwinding:** A fallback mechanism that scans the stack for return addresses.

---

## 4. drstatecmp: Machine State Comparison

`drstatecmp` is a specialized extension used to detect non-deterministic behavior or side-channel vulnerabilities by comparing the machine state (registers and memory) across multiple executions or at specific instrumentation points.

### 4.1 Comparison Mechanism
*   **State Capture:** The extension captures a snapshot of the `dr_mcontext_t` at a specified instruction.
*   **Check-pointing:** It supports saving state to a buffer and comparing it against a "gold" state.
*   **Divergence Detection:** It reports exactly which registers or memory locations differ between two execution runs.

---

## 5. Integration with drcachesim

These advanced extensions are heavily utilized by `drcachesim` (DrMemtrace) for its offline and kernel-tracing workflows.

| Tool Component | Extension Used | Purpose |
|:---|:---|:---|
| `drpt2trace` | `drpttracer` / `libipt` | Converts raw PT hardware traces into standard memory traces. |
| `syscall_pt_trace` | `drsyscall` | Identifies syscall boundaries to synchronize PT traces with thread execution. |
| `raw2trace` | `drsyscall` | Uses recorded syscall memory to populate trace entries for data the tracer couldn't see directly. |

Sources: [clients/drcachesim/drpt2trace/drpt2trace.cpp:33-39](), [clients/drcachesim/tracer/kcore_copy.cpp:44-48](), [ext/drsyscall/drsyscall_record_lib.c:79-124]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/drcachesim/common/memref.h](clients/drcachesim/common/memref.h)
- [clients/drcachesim/common/memtrace_stream.h](clients/drcachesim/common/memtrace_stream.h)
- [clients/drcachesim/common/trace_entry.h](clients/drcachesim/common/trace_entry.h)
- [clients/drcachesim/scheduler/scheduler.cpp](clients/drcachesim/scheduler/scheduler.cpp)
- [clients/drcachesim/scheduler/scheduler.h](clients/drcachesim/scheduler/scheduler.h)
- [clients/drcachesim/scheduler/scheduler_dynamic.cpp](clients/drcachesim/scheduler/scheduler_dynamic.cpp)
- [clients/drcachesim/scheduler/scheduler_fixed.cpp](clients/drcachesim/scheduler/scheduler_fixed.cpp)
- [clients/drcachesim/scheduler/scheduler_impl.cpp](clients/drcachesim/scheduler/scheduler_impl.cpp)
- [clients/drcachesim/scheduler/scheduler_impl.h](clients/drcachesim/scheduler/scheduler_impl.h)
- [clients/drcachesim/scheduler/scheduler_replay.cpp](clients/drcachesim/scheduler/scheduler_replay.cpp)
- [clients/drcachesim/tests/invariant_checker_test.cpp](clients/drcachesim/tests/invariant_checker_test.cpp)
- [clients/drcachesim/tests/memref_gen.h](clients/drcachesim/tests/memref_gen.h)
- [clients/drcachesim/tests/raw2trace_unit_tests.cpp](clients/drcachesim/tests/raw2trace_unit_tests.cpp)
- [clients/drcachesim/tests/scheduler_launcher.cpp](clients/drcachesim/tests/scheduler_launcher.cpp)
- [clients/drcachesim/tests/scheduler_unit_tests.cpp](clients/drcachesim/tests/scheduler_unit_tests.cpp)
- [clients/drcachesim/tools/invariant_checker.cpp](clients/drcachesim/tools/invariant_checker.cpp)
- [clients/drcachesim/tools/invariant_checker.h](clients/drcachesim/tools/invariant_checker.h)
- [clients/drcachesim/tracer/instru.cpp](clients/drcachesim/tracer/instru.cpp)
- [clients/drcachesim/tracer/instru.h](clients/drcachesim/tracer/instru.h)
- [clients/drcachesim/tracer/instru_offline.cpp](clients/drcachesim/tracer/instru_offline.cpp)
- [clients/drcachesim/tracer/instru_online.cpp](clients/drcachesim/tracer/instru_online.cpp)
- [clients/drcachesim/tracer/raw2trace.cpp](clients/drcachesim/tracer/raw2trace.cpp)
- [clients/drcachesim/tracer/raw2trace.h](clients/drcachesim/tracer/raw2trace.h)
- [clients/drcachesim/tracer/tracer.cpp](clients/drcachesim/tracer/tracer.cpp)
- [core/arch/aarch64/emit_utils.c](core/arch/aarch64/emit_utils.c)
- [core/arch/aarchxx/mangle.c](core/arch/aarchxx/mangle.c)
- [core/arch/arch.c](core/arch/arch.c)
- [core/arch/arch.h](core/arch/arch.h)
- [core/arch/arch_exports.h](core/arch/arch_exports.h)
- [core/arch/arm/emit_utils.c](core/arch/arm/emit_utils.c)
- [core/arch/emit_utils_shared.c](core/arch/emit_utils_shared.c)
- [core/arch/interp.c](core/arch/interp.c)
- [core/arch/mangle_shared.c](core/arch/mangle_shared.c)
- [core/arch/x86/emit_utils.c](core/arch/x86/emit_utils.c)
- [core/arch/x86/mangle.c](core/arch/x86/mangle.c)
- [core/dispatch.c](core/dispatch.c)
- [core/dynamo.c](core/dynamo.c)
- [core/fcache.c](core/fcache.c)
- [core/globals.h](core/globals.h)
- [core/heap.c](core/heap.c)
- [core/heap.h](core/heap.h)
- [core/ir/aarch64/codec.c](core/ir/aarch64/codec.c)
- [core/ir/aarch64/codec.h](core/ir/aarch64/codec.h)
- [core/ir/aarch64/codec_sve.txt](core/ir/aarch64/codec_sve.txt)
- [core/ir/aarch64/codec_sve2.txt](core/ir/aarch64/codec_sve2.txt)
- [core/ir/aarch64/codec_v80.txt](core/ir/aarch64/codec_v80.txt)
- [core/ir/aarch64/codec_v82.txt](core/ir/aarch64/codec_v82.txt)
- [core/ir/aarch64/instr_create_api.h](core/ir/aarch64/instr_create_api.h)
- [core/ir/aarch64/opnd_defs.txt](core/ir/aarch64/opnd_defs.txt)
- [core/lib/globals_shared.h](core/lib/globals_shared.h)
- [core/lib/instrument.c](core/lib/instrument.c)
- [core/lib/instrument.h](core/lib/instrument.h)
- [core/options.c](core/options.c)
- [core/optionsx.h](core/optionsx.h)
- [core/os_shared.h](core/os_shared.h)
- [core/synch.c](core/synch.c)
- [core/translate.c](core/translate.c)
- [core/win32/callback.c](core/win32/callback.c)
- [core/win32/os.c](core/win32/os.c)
- [core/win32/os_exports.h](core/win32/os_exports.h)
- [core/win32/os_private.h](core/win32/os_private.h)
- [core/win32/syscall.c](core/win32/syscall.c)
- [core/win32/syscallx.h](core/win32/syscallx.h)
- [make/configure.cmake.h](make/configure.cmake.h)
- [suite/tests/api/dis-a64-sve.txt](suite/tests/api/dis-a64-sve.txt)
- [suite/tests/api/dis-a64-sve2.txt](suite/tests/api/dis-a64-sve2.txt)
- [suite/tests/api/dis-a64.txt](suite/tests/api/dis-a64.txt)
- [suite/tests/api/ir_aarch64.h](suite/tests/api/ir_aarch64.h)
- [suite/tests/api/ir_aarch64_sve.c](suite/tests/api/ir_aarch64_sve.c)
- [suite/tests/api/ir_aarch64_sve2.c](suite/tests/api/ir_aarch64_sve2.c)
- [suite/tests/api/ir_aarch64_v80.c](suite/tests/api/ir_aarch64_v80.c)
- [suite/tests/api/ir_aarch64_v82.c](suite/tests/api/ir_aarch64_v82.c)

</details>



This page provides definitions and technical details for codebase-specific terms, jargon, and domain concepts used within DynamoRIO.

## Core Runtime Terms

### Basic Block (BB)
A sequence of instructions ending in a single control transfer instruction. In DynamoRIO, basic blocks are the fundamental unit of instrumentation and caching.
*   **Implementation**: Represented during instrumentation as an `instrlist_t`.
*   **Data Flow**: The core decodes app code into a `instrlist_t`, passes it to the client's BB event, and then encodes it into the code cache.
*   **Code Pointers**: [core/lib/instrument.c:151-163](), [core/dispatch.c:120-150]().

### Code Cache
A memory region where DynamoRIO stores "mangled" and instrumented versions of the original application code. Execution spent in the code cache is what allows DR to maintain control while achieving high performance.
*   **Implementation**: Managed via `fcache_t` structures and fragmented into `fragment_t` units.
*   **Code Pointers**: [core/win32/os.c:44-44](), [core/dynamo.c:46-46]().

### dcontext_t
The "DynamoRIO Context" structure. It is the primary thread-local structure containing all state for a single managed thread, including its register spill slots, thread-local heap, and dispatch state.
*   **Implementation**: Defined in `globals.h`. It is passed to almost every internal function as `dcontext`.
*   **Code Pointers**: [core/dynamo.c:152-162](), [core/win32/os.c:150-150]().

### Dispatch
The central loop that manages the transition between the DynamoRIO runtime and the code cache.
*   **Key Function**: `d_r_dispatch()` handles context switching, looking up fragments in the hashtable, and entering the cache.
*   **Code Pointers**: [core/dispatch.c:10-100](), [core/win32/os.c:53-53]().

### Fragment
A single unit of code in the code cache, typically corresponding to a basic block or a trace.
*   **Implementation**: Defined by the `fragment_t` structure.
*   **Code Pointers**: [core/win32/os.c:43-43](), [core/dynamo.c:45-45]().

## Instrumentation & IR Terms

### Clean Call
A mechanism to call a C/C++ function from the code cache while transparently saving and restoring all machine state (registers, flags, etc.).
*   **Implementation**: Managed via `dr_insert_clean_call`. Internally uses mangling to prepare the stack and registers.
*   **Code Pointers**: [core/lib/instrument.c:155-165](), [core/arch/mangle_shared.c:50-100]().

### IR (Instruction Representation)
The architecture-independent representation of instructions used by clients to inspect and modify code.
*   **Key Entities**: `instr_t` (a single instruction) and `opnd_t` (an operand).
*   **Code Pointers**: [core/lib/instrument.c:46-48](), [core/ir/aarch64/codec.c:48-50]().

### Mangling
The process of modifying application instructions to maintain architectural transparency and control flow. For example, changing a `ret` instruction into a jump back to the DR `dispatch` loop.
*   **Code Pointers**: [core/arch/mangle_shared.c:10-50](), [core/arch/aarchxx/mangle.c:1-100]().

## DrMemtrace & Simulation Terms

### Analysis Tool
A component in the `drcachesim` framework that processes memory traces (e.g., cache simulators, TLB simulators).
*   **Implementation**: Inherits from `analysis_tool_t`.
*   **Code Pointers**: [clients/drcachesim/tools/invariant_checker.cpp:49-53](), [clients/drcachesim/tools/invariant_checker.h:1-50]().

### Raw2Trace
The post-processing phase that converts "raw" offline trace files (containing control flow changes and memory addresses) into a final "cooked" trace containing every instruction executed.
*   **Key Class**: `raw2trace_t`.
*   **Code Pointers**: [clients/drcachesim/tracer/raw2trace.cpp:162-170](), [clients/drcachesim/tracer/raw2trace.h:1-100]().

### Scheduler
The component responsible for mapping recorded software threads onto simulated CPUs/cores during trace analysis.
*   **Key Class**: `scheduler_tmpl_t`.
*   **Code Pointers**: [clients/drcachesim/scheduler/scheduler.h:89-105](), [clients/drcachesim/scheduler/scheduler.cpp:1-100]().

## Architectural Components Diagram

This diagram bridges the natural language concepts of the "Code Cache" and "Instrumentation" to the specific code entities that implement them.

### Code Execution Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        AppCode["Original App Code"]
        BB["Basic Block"]
        InstrIR["Instruction IR"]
        MangledCode["Mangled/Instrumented Code"]
        Cache["Code Cache"]
    end

    subgraph "Code Entity Space"
        decode["decode() in decode.c"]
        instrlist["instrlist_t in instrlist.h"]
        event_bb["dr_register_bb_event() in instrument.c"]
        mangle["mangle_subroutine() in mangle.c"]
        encode["encode() in encode.c"]
        fcache["fcache_t in fcache.c"]
    end

    AppCode --> decode
    decode --> instrlist
    instrlist --> event_bb
    event_bb --> mangle
    mangle --> encode
    encode --> fcache
    fcache --> Cache
    Cache --> MangledCode
```
**Sources:** [core/lib/instrument.c:1-100](), [core/dispatch.c:1-50](), [core/arch/arch.c:1-100]()

## Memory Tracing (DrMemtrace) System Diagram

This diagram maps the logical trace processing pipeline to the C++ classes and files in the `drcachesim` extension.

### Trace Processing Pipeline
```mermaid
graph LR
    subgraph "Trace Generation"
        Tracer["Tracer Client"] -- "raw data" --> RawFile["raw_file_t"]
    end

    subgraph "Post-Processing"
        RawFile --> raw2trace["raw2trace_t in raw2trace.cpp"]
        raw2trace --> CookedTrace["trace_entry_t in trace_entry.h"]
    end

    subgraph "Analysis"
        CookedTrace --> sched["scheduler_tmpl_t in scheduler.h"]
        sched --> Tool["analysis_tool_t in analysis_tool.h"]
    end

    subgraph "Code Pointers"
        tracer_cpp["tracer.cpp"]
        raw2trace_cpp["raw2trace.cpp"]
        scheduler_h["scheduler.h"]
        analyzer_cpp["analyzer.cpp"]
    end

    Tracer -.-> tracer_cpp
    raw2trace -.-> raw2trace_cpp
    sched -.-> scheduler_h
```
**Sources:** [clients/drcachesim/tracer/tracer.cpp:34-74](), [clients/drcachesim/tracer/raw2trace.cpp:41-49](), [clients/drcachesim/scheduler/scheduler.h:89-145](), [clients/drcachesim/tools/invariant_checker.cpp:49-55]()

## Glossary Table

| Term | Definition | Key File/Structure |
| :--- | :--- | :--- |
| **ASLR** | Address Space Layout Randomization handling. | `core/win32/aslr.c` |
| **Clean Call** | Calling C functions from instrumented code. | `dr_insert_clean_call` |
| **dcontext** | Thread-local state container. | `dcontext_t` in `globals.h` |
| **DRBBDUP** | Extension for duplicating basic blocks. | `drbbdup.h` |
| **DRMGR** | Extension for managing multi-client events. | `drmgr.h` |
| **Fcache** | The memory management for the code cache. | `fcache_t` |
| **L0 Filter** | Level 0 filter for memory traces. | `BBDUP_MODE_L0_FILTER` |
| **Options** | Runtime configuration flags. | `core/optionsx.h` |
| **Redzone** | Sentinel area at the end of a trace buffer. | [clients/drcachesim/tracer/tracer.cpp:128-132]() |
| **TLS** | Thread Local Storage. | `tls_seg`, `tls_offs` |

**Sources:** [core/optionsx.h:1-100](), [core/win32/os.c:60-64](), [clients/drcachesim/tracer/tracer.cpp:125-135](), [core/lib/instrument.c:1-50]()