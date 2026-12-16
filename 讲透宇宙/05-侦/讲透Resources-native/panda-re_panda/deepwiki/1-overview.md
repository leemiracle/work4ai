<!-- source: DeepWiki mcp.deepwiki.com · repo panda-re/panda · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [Makefile.objs](Makefile.objs)
- [Makefile.target](Makefile.target)
- [configure](configure)
- [cpu-exec-common.c](cpu-exec-common.c)
- [cpu-exec.c](cpu-exec.c)
- [cpus.c](cpus.c)
- [cputlb.c](cputlb.c)
- [crypto/Makefile.objs](crypto/Makefile.objs)
- [crypto/random-platform.c](crypto/random-platform.c)
- [default-configs/sparc-softmmu.mak](default-configs/sparc-softmmu.mak)
- [docs/qemu-ga-ref.texi](docs/qemu-ga-ref.texi)
- [docs/qemu-qmp-ref.texi](docs/qemu-qmp-ref.texi)
- [docs/qemu_logo.pdf](docs/qemu_logo.pdf)
- [exec.c](exec.c)
- [hw/i386/kvmvapic.c](hw/i386/kvmvapic.c)
- [hw/net/vmware_utils.h](hw/net/vmware_utils.h)
- [include/exec/cpu-all.h](include/exec/cpu-all.h)
- [include/exec/cpu-common.h](include/exec/cpu-common.h)
- [include/exec/cpu-defs.h](include/exec/cpu-defs.h)
- [include/exec/cputlb.h](include/exec/cputlb.h)
- [include/exec/exec-all.h](include/exec/exec-all.h)
- [include/exec/memory-internal.h](include/exec/memory-internal.h)
- [include/exec/memory.h](include/exec/memory.h)
- [include/exec/ram_addr.h](include/exec/ram_addr.h)
- [include/exec/user/abitypes.h](include/exec/user/abitypes.h)
- [include/qemu/typedefs.h](include/qemu/typedefs.h)
- [include/qom/cpu.h](include/qom/cpu.h)
- [memory.c](memory.c)
- [qemu-doc.texi](qemu-doc.texi)
- [qemu-img-cmds.hx](qemu-img-cmds.hx)
- [qemu-img.c](qemu-img.c)
- [qemu-img.texi](qemu-img.texi)
- [qemu-options.hx](qemu-options.hx)
- [qemu-tech.texi](qemu-tech.texi)
- [qom/cpu.c](qom/cpu.c)
- [rules.mak](rules.mak)
- [softmmu_template.h](softmmu_template.h)
- [tcg/tci/README](tcg/tci/README)
- [tests/.gitignore](tests/.gitignore)
- [tests/Makefile.include](tests/Makefile.include)
- [tests/prom-env-test.c](tests/prom-env-test.c)
- [tests/tcg/README](tests/tcg/README)
- [translate-all.c](translate-all.c)
- [translate-all.h](translate-all.h)
- [ui/spice-core.c](ui/spice-core.c)
- [user-exec.c](user-exec.c)
- [vl.c](vl.c)

</details>



PANDA (Platform for Architecture-Neutral Dynamic Analysis) is a dynamic analysis framework built on top of QEMU that provides powerful capabilities for analyzing software execution. PANDA extends QEMU with a flexible plugin architecture, robust record and replay functionality, and extensive instrumentation hooks that enable sophisticated dynamic analysis across multiple CPU architectures.

## Purpose and Scope

This document provides a high-level overview of the PANDA system architecture, explaining its core components and how they interact with QEMU. It covers the fundamental design of PANDA, its execution model, and the key features that enable dynamic analysis. For more detailed information about specific components, refer to the following related wiki pages:

- For details about the plugin system, see [Plugin Architecture](#11.1)
- For information about record and replay functionality, see [Recording and Replay](#11.2)
- For specific analysis techniques, see [Analysis Techniques](#11.3)

## High-Level Architecture

PANDA is designed as an extension to QEMU that augments its system emulation capabilities with dynamic analysis features.

```mermaid
graph TD
    subgraph "QEMU Core"
        QCPU["CPU Emulation Engine"]
        QMem["Memory Management"]
        QIO["I/O Subsystem"]
        QDisp["Display & UI"]
    end
    
    subgraph "PANDA Extensions"
        PCore["PANDA Core"]
        PRR["Record & Replay System"]
        PCallbacks["Callback Framework"]
        PPlugins["Plugin Architecture"]
    end
    
    subgraph "Analysis Capabilities"
        Taint["Taint Analysis"]
        Introspection["OS Introspection"]
        Callstack["Callstack Tracking"]
        Custom["Custom Analysis Plugins"]
    end
    
    QCPU --> PCore
    QMem --> PCore
    QIO --> PCore
    
    PCore --> PRR
    PCore --> PCallbacks
    PCore --> PPlugins
    
    PCallbacks --> Taint
    PCallbacks --> Introspection
    PCallbacks --> Callstack
    PCallbacks --> Custom
    
    PRR -.-> PPlugins
```

Sources: [vl.c:150-167](vl.c:150-167), [cpu-exec.c:37-49](cpu-exec.c:37-49), [Makefile.target:25-28](Makefile.target:25-28)

## Execution Pipeline

PANDA instruments QEMU's execution pipeline to provide analysis capabilities at various stages of code execution. This allows for detailed monitoring and analysis of guest execution.

```mermaid
flowchart LR
    subgraph "Guest Code Execution"
        GuestCode["Guest Code"]
        TBFetch["Translation Block Fetch"]
        Translate["Dynamic Translation"]
        TCGOps["TCG Operations"]
        HostGen["Host Code Generation"]
        Execute["Code Execution"]
    end
    
    subgraph "PANDA Instrumentation"
        BeforeTrans["Before Block Translate"]
        AfterTrans["After Block Translate"]
        BeforeExec["Before Block Execute"]
        AfterExec["After Block Execute"]
        MemAccess["Memory Access"]
    end
    
    GuestCode --> TBFetch
    TBFetch -->|"TB not found"| Translate
    TBFetch -->|"TB found"| Execute
    
    Translate --> BeforeTrans
    BeforeTrans --> TCGOps
    TCGOps --> HostGen
    HostGen --> AfterTrans
    
    Execute --> BeforeExec
    BeforeExec --> |"Run code"| AfterExec
    AfterExec --> TBFetch
    
    Execute -.->|"Memory operations"| MemAccess
```

Sources: [cpu-exec.c:157-198](cpu-exec.c:157-198), [translate-all.c:79-82](translate-all.c:79-82)

## Record and Replay

One of PANDA's key features is the ability to record and deterministically replay entire system executions. This enables complex analyses to be performed offline and multiple different analyses to be run on the same execution trace.

```mermaid
flowchart TD
    subgraph "Recording Phase"
        RecordVM["VM Execution"]
        DetectNondet["Detect Non-Deterministic Events"]
        LogEvents["Log Events to File"]
    end
    
    subgraph "Replay Phase"
        ReplayVM["VM Execution"]
        ReadLog["Read Log Events"]
        InjectEvents["Inject Recorded Events"]
        AnalysisPlugins["Run Analysis Plugins"]
    end
    
    RecordVM --> DetectNondet
    DetectNondet --> LogEvents
    LogEvents --> |"Creates log file"| ReadLog
    
    ReadLog --> InjectEvents
    InjectEvents --> ReplayVM
    ReplayVM --> AnalysisPlugins
```

Sources: [vl.c:162-163](vl.c:162-163), [vl.c:170-173](vl.c:170-173), [exec.c:646-704](exec.c:646-704)

## Plugin System

PANDA's plugin architecture allows for modular and extensible analysis capabilities. Plugins can register for callbacks at various points in execution and can interact with each other to build complex analyses.

```mermaid
graph TD
    subgraph "PANDA Core"
        LoadPlugin["Plugin Loader"]
        CallbackSystem["Callback System"]
        Dispatcher["Callback Dispatcher"]
    end
    
    subgraph "Plugin Types"
        CorePlugins["Core Analysis Plugins"]
        OSIntrospection["OS Introspection"]
        TaintAnalysis["Taint Analysis"]
        CustomPlugins["Custom Plugins"]
    end
    
    subgraph "Callback Points"
        BlockCallbacks["Block Exec/Trans Callbacks"]
        InstrCallbacks["Instruction Callbacks"]
        MemCallbacks["Memory Access Callbacks"]
        AsynchronousCallbacks["Asynchronous Callbacks"]
    end
    
    LoadPlugin --> CorePlugins
    LoadPlugin --> OSIntrospection
    LoadPlugin --> TaintAnalysis
    LoadPlugin --> CustomPlugins
    
    CallbackSystem --> Dispatcher
    Dispatcher --> BlockCallbacks
    Dispatcher --> InstrCallbacks
    Dispatcher --> MemCallbacks
    Dispatcher --> AsynchronousCallbacks
    
    CorePlugins --> CustomPlugins
    OSIntrospection --> CustomPlugins
```

Sources: [vl.c:152-156](vl.c:152-156), [Makefile.target:277-298](Makefile.target:277-298)

## Memory Management

PANDA extends QEMU's memory management system to support analysis features such as taint tracking and memory access monitoring.

```mermaid
graph TD
    subgraph "QEMU Memory Architecture"
        AddressSpace["Address Space"]
        MemoryRegion["Memory Region"]
        PhysicalMemory["Physical Memory"]
        TLB["Translation Lookaside Buffer"]
    end
    
    subgraph "PANDA Memory Extensions"
        MemoryCallbacks["Memory Access Callbacks"]
        TaintTracker["Taint Tracking System"]
        RR_Mem["Record/Replay Memory State"]
    end
    
    AddressSpace --> MemoryRegion
    MemoryRegion --> PhysicalMemory
    PhysicalMemory --> TLB
    
    TLB --> MemoryCallbacks
    MemoryCallbacks --> TaintTracker
    PhysicalMemory --> RR_Mem
```

Sources: [memory.c:34-39](memory.c:34-39), [exec.c:646-671](exec.c:646-671)

## LLVM Integration

PANDA optionally supports LLVM for more advanced analysis capabilities. This provides an alternative execution backend to TCG and enables more sophisticated instrumentation.

```mermaid
flowchart TD
    subgraph "TCG Path"
        TCGTranslate["TCG Translation"]
        TCGOptimize["TCG Optimization"]
        TCGGenerate["TCG Host Code Generation"]
        TCGExecute["Execute TCG Code"]
    end
    
    subgraph "LLVM Path"
        LLVMTranslate["LLVM IR Generation"]
        LLVMOptimize["LLVM Optimization"]
        LLVMGenerate["LLVM JIT Compilation"]
        LLVMExecute["Execute LLVM Code"]
    end
    
    GuestCode["Guest Code Block"] --> TCGTranslate
    GuestCode --> LLVMTranslate
    
    TCGTranslate --> TCGOptimize
    TCGOptimize --> TCGGenerate
    TCGGenerate --> TCGExecute
    
    LLVMTranslate --> LLVMOptimize
    LLVMOptimize --> LLVMGenerate
    LLVMGenerate --> LLVMExecute
    
    TCGExecute --> Analysis["PANDA Analysis"]
    LLVMExecute --> Analysis
```

Sources: [cpu-exec.c:42-48](cpu-exec.c:42-48), [translate-all.c:75-77](translate-all.c:75-77)

## Key Components and File Organization

The PANDA system is organized into several key components:

| Component | Description | Key Files |
|-----------|-------------|-----------|
| Core System | Main PANDA framework and QEMU integration | vl.c, exec.c, memory.c |
| Execution Engine | Handles execution of guest code with analysis hooks | cpu-exec.c, translate-all.c |
| Plugin Interface | Plugin loading, management, and communication | panda/src/panda_api.o, vl.c |
| Record/Replay | System for recording and replaying executions | panda/rr/rr_log.h, panda/rr/rr_log_all.h |
| Callback Framework | Infrastructure for registering and triggering callbacks | panda/callbacks/cb-support.h |
| Memory Instrumentation | Memory access monitoring and analysis | memory.c, exec.c |
| LLVM Support | Optional LLVM-based execution and analysis | panda/tcg-llvm.h |

Sources: [Makefile.target:97-142](Makefile.target:97-142), [Makefile.objs:41-87](Makefile.objs:41-87)

## Building and Running

PANDA extends QEMU's build system to compile its additional components and plugins. The build process creates both standard QEMU binaries (`panda-system-*`) and a shared library (`libpanda-*.so`) that contains the core PANDA functionality.

```mermaid
graph TD
    Configure["./configure script"] --> ConfigFiles["Generate config files"]
    ConfigFiles --> MakefileTarget["Makefile.target"]
    ConfigFiles --> ConfigHost["config-host.h"]
    
    MakefileTarget --> BuildQEMU["Build QEMU components"]
    MakefileTarget --> BuildPANDA["Build PANDA components"]
    
    BuildQEMU --> QEMUBinary["panda-system-* binary"]
    BuildPANDA --> PANDALibrary["libpanda-*.so library"]
    
    BuildPANDA --> Plugins["Build plugins"]
    Plugins --> PluginLibraries["panda_*.so plugin libraries"]
    
    QEMUBinary --> RuntimeLink["Runtime linking"]
    PANDALibrary --> RuntimeLink
    PluginLibraries --> PluginLoading["Plugin loading"]
```

Sources: [Makefile:318-348](Makefile:318-348), [Makefile.target:221-234](Makefile.target:221-234), [configure:307-320](configure:307-320)

## Conclusion

PANDA provides a powerful framework for dynamic analysis by extending QEMU with record/replay capabilities, a flexible plugin architecture, and comprehensive instrumentation points. Its architecture-neutral approach allows analyses to be performed across multiple CPU architectures with minimal modification.

The system is designed to be extensible, allowing users to create custom plugins for specific analysis tasks while leveraging the core infrastructure for common functionality like record/replay and memory monitoring.

---

