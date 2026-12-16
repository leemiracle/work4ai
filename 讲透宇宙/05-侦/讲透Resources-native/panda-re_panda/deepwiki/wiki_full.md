# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block.c](block.c)
- [block/backup.c](block/backup.c)
- [block/block-backend.c](block/block-backend.c)
- [block/commit.c](block/commit.c)
- [block/curl.c](block/curl.c)
- [block/gluster.c](block/gluster.c)
- [block/io.c](block/io.c)
- [block/iscsi.c](block/iscsi.c)
- [block/linux-aio.c](block/linux-aio.c)
- [block/mirror.c](block/mirror.c)
- [block/nfs.c](block/nfs.c)
- [block/qapi.c](block/qapi.c)
- [block/rbd.c](block/rbd.c)
- [block/ssh.c](block/ssh.c)
- [block/stream.c](block/stream.c)
- [block/win32-aio.c](block/win32-aio.c)
- [blockdev.c](blockdev.c)
- [blockjob.c](blockjob.c)
- [cpu-exec-common.c](cpu-exec-common.c)
- [cpu-exec.c](cpu-exec.c)
- [cpus.c](cpus.c)
- [cputlb.c](cputlb.c)
- [docs/qmp-intro.txt](docs/qmp-intro.txt)
- [docs/qmp-spec.txt](docs/qmp-spec.txt)
- [exec.c](exec.c)
- [hmp-commands.hx](hmp-commands.hx)
- [hmp.c](hmp.c)
- [hmp.h](hmp.h)
- [hw/i386/kvmvapic.c](hw/i386/kvmvapic.c)
- [hw/net/vmware_utils.h](hw/net/vmware_utils.h)
- [include/block/block.h](include/block/block.h)
- [include/block/block_int.h](include/block/block_int.h)
- [include/block/blockjob.h](include/block/blockjob.h)
- [include/block/blockjob_int.h](include/block/blockjob_int.h)
- [include/block/qapi.h](include/block/qapi.h)
- [include/exec/cpu-all.h](include/exec/cpu-all.h)
- [include/exec/cpu-common.h](include/exec/cpu-common.h)
- [include/exec/cpu-defs.h](include/exec/cpu-defs.h)
- [include/exec/cputlb.h](include/exec/cputlb.h)
- [include/exec/exec-all.h](include/exec/exec-all.h)
- [include/exec/memory-internal.h](include/exec/memory-internal.h)
- [include/exec/memory.h](include/exec/memory.h)
- [include/exec/ram_addr.h](include/exec/ram_addr.h)
- [include/exec/user/abitypes.h](include/exec/user/abitypes.h)
- [include/monitor/monitor.h](include/monitor/monitor.h)
- [include/qemu/typedefs.h](include/qemu/typedefs.h)
- [include/qom/cpu.h](include/qom/cpu.h)
- [include/sysemu/block-backend.h](include/sysemu/block-backend.h)
- [memory.c](memory.c)
- [monitor.c](monitor.c)
- [qapi-schema.json](qapi-schema.json)
- [qapi/block-core.json](qapi/block-core.json)
- [qapi/block.json](qapi/block.json)
- [qapi/common.json](qapi/common.json)
- [qapi/event.json](qapi/event.json)
- [qapi/introspect.json](qapi/introspect.json)
- [qapi/rocker.json](qapi/rocker.json)
- [qapi/trace.json](qapi/trace.json)
- [qemu-doc.texi](qemu-doc.texi)
- [qemu-img-cmds.hx](qemu-img-cmds.hx)
- [qemu-img.c](qemu-img.c)
- [qemu-img.texi](qemu-img.texi)
- [qemu-options.hx](qemu-options.hx)
- [qemu-tech.texi](qemu-tech.texi)
- [qmp.c](qmp.c)
- [qom/cpu.c](qom/cpu.c)
- [scripts/qapi-introspect.py](scripts/qapi-introspect.py)
- [softmmu_template.h](softmmu_template.h)
- [stubs/Makefile.objs](stubs/Makefile.objs)
- [tcg/tci/README](tcg/tci/README)
- [tests/qemu-iotests/045](tests/qemu-iotests/045)
- [tests/qemu-iotests/045.out](tests/qemu-iotests/045.out)
- [tests/qemu-iotests/057](tests/qemu-iotests/057)
- [tests/qemu-iotests/057.out](tests/qemu-iotests/057.out)
- [tests/tcg/README](tests/tcg/README)
- [tests/test-blockjob-txn.c](tests/test-blockjob-txn.c)
- [tests/test-blockjob.c](tests/test-blockjob.c)
- [translate-all.c](translate-all.c)
- [translate-all.h](translate-all.h)
- [ui/spice-core.c](ui/spice-core.c)
- [user-exec.c](user-exec.c)
- [vl.c](vl.c)

</details>



This page describes the high-level architecture of PANDA (Platform for Architecture-Neutral Dynamic Analysis), which extends QEMU (Quick Emulator) to enable dynamic analysis of system execution. The document covers the major components of the system and how they interact. For information about specific analysis techniques, see [Analysis Techniques](#11.3).

## Overview

PANDA/QEMU's architecture consists of several interconnected subsystems that work together to provide full system emulation with dynamic analysis capabilities:

```mermaid
graph TD
    subgraph "Core Infrastructure"
        BuildSystem["Build System<br/>(configure, Makefile)"]
        Monitor["Monitor System<br/>(QMP/HMP interfaces)"]
    end

    subgraph "Execution Engine"
        SystemInit["System Emulator Initialization<br/>(vl.c)"]
        CPUExec["CPU Execution & Memory<br/>(exec.c, cpu-exec.c)"]
        TCG["Tiny Code Generator"]
        KVM["KVM Acceleration"]
    end

    subgraph "I/O Subsystem"
        BlockDev["Block Device Layer<br/>(block.c)"]
        BlockFormat["Block Device Formats"]
        Console["Console & Display"]
    end

    subgraph "PANDA Extensions"
        PANDACore["PANDA Core"]
        Callbacks["Callback System"]
        Plugins["Plugin Architecture"]
        Recording["Record & Replay"]
    end

    BuildSystem --> SystemInit
    SystemInit --> CPUExec
    CPUExec --> TCG
    CPUExec --> KVM
    SystemInit --> BlockDev
    SystemInit --> Console
    BlockDev --> BlockFormat
    SystemInit --> Monitor
    
    PANDACore --> CPUExec
    PANDACore --> Callbacks
    Callbacks --> Plugins
    PANDACore --> Recording
```

Sources: [vl.c:1-192](), [exec.c:1-68](), [block.c:1-46](), [cpu-exec.c:1-51]()

## System Initialization

The emulation system starts in `vl.c`, which contains the main function and initializes all the core components.

Key initialization steps include:
- Processing command-line options
- Setting up the machine type and memory
- Initializing CPUs and devices
- Starting the main loop

```mermaid
flowchart TD
    MainFunc["main() function"]
    ParseOpts["Process command-line options"]
    InitMachine["Initialize machine type"]
    SetupCPU["Setup CPU"]
    InitDevices["Initialize devices"]
    MainLoop["Main loop execution"]

    MainFunc --> ParseOpts
    ParseOpts --> InitMachine
    InitMachine --> SetupCPU
    SetupCPU --> InitDevices
    InitDevices --> MainLoop
```

Sources: [vl.c:600-615](), [vl.c:636-766]()

## Execution Engine

The execution engine is the core of QEMU/PANDA, responsible for translating and executing guest code on the host CPU.

### Translation and Execution Process

```mermaid
flowchart LR
    subgraph "Translation & Execution"
        direction LR
        GuestCode["Guest Code"]
        TBFetch["Translation Block Fetch<br/>(cpu-exec.c)"]
        DynamicTranslation["Dynamic Translation<br/>(translate-all.c)"]
        TCGOperations["TCG Operations"]
        HostCodeGen["Host Code Generation"]
        Execution["Code Execution<br/>(cpu_tb_exec)"]
        
        GuestCode --> TBFetch
        TBFetch -->|"TB not found"| DynamicTranslation
        TBFetch -->|"TB found"| Execution
        DynamicTranslation --> TCGOperations
        TCGOperations --> HostCodeGen
        HostCodeGen --> Execution
        Execution --> TBFetch
    end
    
    subgraph "PANDA Instrumentation"
        BeforeBlockExec["Before Block Execute<br/>Callback"]
        AfterBlockExec["After Block Execute<br/>Callback"]
        
        Execution -->|"Hook"| BeforeBlockExec
        BeforeBlockExec --> Execution
        Execution -->|"Hook"| AfterBlockExec
    end
```

Sources: [cpu-exec.c:158-232](), [translate-all.c:1-50]()

The execution engine works as follows:

1. **Translation Block Management**: Guest code is divided into Translation Blocks (TBs)
2. **Dynamic Binary Translation**: Each TB is translated to host code using TCG
3. **Execution**: The translated code is executed
4. **Instrumentation**: PANDA adds callbacks at various points in this process

PANDA extends the execution pipeline with callbacks that allow plugins to analyze and modify execution. The main instrumentation points include:

- Before block translation
- After block translation
- Before block execution
- After block execution

Sources: [cpu-exec.c:700-874]()

## Memory Management System

The memory subsystem handles all aspects of memory emulation, including address spaces, memory regions, and memory access.

```mermaid
graph TD
    subgraph "Memory Architecture"
        AddressSpace["AddressSpace<br/>(address-spaces.h)"]
        MemoryRegion["MemoryRegion<br/>(memory.h)"]
        RAMBlock["RAMBlock"]
        TLB["Translation Lookaside Buffer"]
        
        AddressSpace --> MemoryRegion
        MemoryRegion --> RAMBlock
        AddressSpace --> TLB
    end
    
    subgraph "Memory Region Types"
        RAM["RAM"]
        ROM["ROM"]
        MMIO["Memory-Mapped I/O"]
        IOPort["I/O Port"]
    end
    
    MemoryRegion --> RAM
    MemoryRegion --> ROM
    MemoryRegion --> MMIO
    MemoryRegion --> IOPort
    
    subgraph "Memory Operations"
        Translation["Address Translation<br/>(memory.c)"]
        MemAccess["Memory Access<br/>(memory.c)"]
        
        TLB --> Translation
        Translation --> MemAccess
    end
```

Sources: [memory.c:52-136](), [exec.c:155-199](), [memory.h:50-150]()

Key components of the memory system:

1. **AddressSpace**: Represents an address space (system memory, I/O)
2. **MemoryRegion**: Represents a contiguous chunk of memory with specific properties
3. **RAMBlock**: Represents actual host memory allocated for emulation
4. **TLB**: Caches address translations for performance

The memory system also provides listeners for memory events, which PANDA uses for its memory instrumentation.

Sources: [memory.c:104-127](), [exec.c:647-705]()

## Block Device Subsystem

The block device subsystem emulates storage devices like hard disks and optical drives.

```mermaid
graph TD
    subgraph "Block Device Layers"
        BlockBackend["BlockBackend<br/>(block-backend.c)"]
        BlockDriverState["BlockDriverState<br/>(block.c)"]
        AIOContext["AIOContext"]
        
        BlockBackend --> BlockDriverState
        BlockDriverState --> AIOContext
    end
    
    subgraph "Protocol Drivers"
        File["File"]
        ISCSI["iSCSI<br/>(iscsi.c)"]
        HTTP["HTTP"]
    end
    
    subgraph "Format Drivers"
        Raw["Raw"]
        QCOW2["QCOW2"]
        VMDK["VMDK"]
    end
    
    BlockDriverState --> FormatDriver["Format Driver"]
    BlockDriverState --> ProtocolDriver["Protocol Driver"]
    
    ProtocolDriver --> File
    ProtocolDriver --> ISCSI
    ProtocolDriver --> HTTP
    
    FormatDriver --> Raw
    FormatDriver --> QCOW2
    FormatDriver --> VMDK
```

Sources: [blockdev.c:52-118](), [block.c:60-107](), [iscsi.c:51-64]()

Block device architecture components:

1. **BlockBackend**: Front-end for devices to interact with storage
2. **BlockDriverState**: Core state of a block device
3. **Protocol Drivers**: Handle access to underlying storage (file, network)
4. **Format Drivers**: Handle disk image formats (raw, qcow2, etc.)

The block device system has a layered architecture allowing various formats to be used on top of different storage types.

Sources: [block.c:221-278](), [block_int.h:52-135]()

## Monitor and Management Interface

The monitor system provides a command interface to control QEMU/PANDA during execution.

```mermaid
graph TD
    subgraph "Monitor Interfaces"
        HMP["Human Monitor Protocol<br/>(monitor.c)"]
        QMP["QEMU Machine Protocol<br/>(qmp.c)"]
        Commands["Monitor Commands<br/>(hmp-commands.hx)"]
    end
    
    subgraph "Monitor Functionality"
        VMControl["VM Control"]
        BlockOps["Block Operations"]
        DeviceManagement["Device Management"]
        Debugging["Debugging"]
    end
    
    HMP --> Commands
    QMP --> Commands
    Commands --> VMControl
    Commands --> BlockOps
    Commands --> DeviceManagement
    Commands --> Debugging
```

Sources: [monitor.c:184-211](), [hmp.c:46-64](), [qmp.c:1-30]()

The monitor system supports two interfaces:

1. **Human Monitor Protocol (HMP)**: Text-based interface for human interaction
2. **QEMU Machine Protocol (QMP)**: JSON-based protocol for programmatic control

This allows both human operators and automated tools to control and query the emulator.

Sources: [monitor.c:252-333](), [qapi-schema.json:98-115]()

## PANDA Extensions

PANDA extends QEMU with dynamic analysis capabilities through a plugin-based architecture and record/replay functionality.

```mermaid
graph TD
    subgraph "PANDA Core Components"
        Callbacks["Callback System"]
        RecordReplay["Record & Replay<br/>(rr_log.h)"]
        PluginSystem["Plugin Framework"]
    end
    
    subgraph "Integration Points"
        TCGHooks["TCG Translation Hooks"]
        CPUHooks["CPU Execution Hooks<br/>(cpu-exec.c)"]
        MemHooks["Memory Access Hooks<br/>(memory.c)"]
    end
    
    subgraph "Analysis Techniques"
        Taint["Taint Analysis"]
        Callstack["Callstack Tracking"]
        OSIntrospection["OS Introspection"]
    end
    
    Callbacks --> TCGHooks
    Callbacks --> CPUHooks
    Callbacks --> MemHooks
    
    PluginSystem --> Taint
    PluginSystem --> Callstack
    PluginSystem --> OSIntrospection
    
    RecordReplay --> CPUHooks
```

Sources: [cpu-exec.c:39-51](), [exec.c:646-704](), [vl.c:151-157]()

Key PANDA extensions:

1. **Callback System**: Provides hooks at various points in emulation
2. **Plugin Architecture**: Allows analysis tools to be developed as loadable modules
3. **Record and Replay**: Non-deterministic events during execution can be recorded and exactly replayed

PANDA callbacks are registered at specific points in the QEMU execution pipeline, allowing plugins to intercept and analyze execution without modifying QEMU core code.

Sources: [cpu-exec.c:297-323](), [cpus.c:56-79]()

## Runtime Control Flow

The overall runtime control flow in PANDA/QEMU combines several layers of execution:

```mermaid
flowchart TD
    subgraph "QEMU Main Loop"
        MainLoop["Main Loop<br/>(vl.c)"] 
        IOLoop["I/O Event Loop"]
        CPUSThread["CPUs Thread<br/>(cpus.c)"]
    end
    
    subgraph "CPU Execution"
        RunState["Run State Management<br/>(vl.c)"]
        CPUExec["CPU Execute<br/>(cpu-exec.c)"]
        TBExec["Translation Block Execute"]
    end
    
    subgraph "PANDA Analysis"
        Callbacks["PANDA Callbacks"]
        Plugins["PANDA Plugins"]
        Recording["Recording/Replay"]
    end
    
    MainLoop --> IOLoop
    MainLoop --> CPUSThread
    CPUSThread --> RunState
    RunState --> CPUExec
    CPUExec --> TBExec
    
    CPUExec --> Callbacks
    Callbacks --> Plugins
    CPUExec --> Recording
```

Sources: [vl.c:636-766](), [cpus.c:234-324](), [cpu-exec.c:669-775]()

The runtime system follows this flow:

1. QEMU's main loop handles I/O events and manages the CPUs thread
2. The CPUs thread executes each CPU in turn based on current run state
3. Each CPU executes translation blocks of guest code
4. PANDA callbacks are triggered during execution to perform analysis
5. Record and replay functionality captures or replays non-deterministic events

Sources: [vl.c:735-790](), [cpus.c:267-324]()

## Configuration System

QEMU/PANDA provides a rich configuration system that allows customization of the emulated system through command-line options and configuration files.

Key configuration components:
- Command-line option processing in `vl.c`
- Machine type configuration
- Device configuration
- PANDA plugin configuration

Sources: [vl.c:216-379](), [qemu-options.hx:30-46]()

## Summary

The PANDA/QEMU architecture provides a flexible system for full-system emulation with extensive support for dynamic analysis through its plugin system. The key innovations in PANDA are:

1. A comprehensive callback system integrated with QEMU's core
2. Record and replay functionality for deterministic analysis
3. Plugin-based architecture that enables modular analysis tools
4. Integration points at various levels (execution, memory, I/O)

This architecture enables sophisticated dynamic analysis of software systems while maintaining compatibility with QEMU's emulation capabilities.

---

# Page: System Initialization

# System Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qemu-doc.texi](qemu-doc.texi)
- [qemu-img-cmds.hx](qemu-img-cmds.hx)
- [qemu-img.c](qemu-img.c)
- [qemu-img.texi](qemu-img.texi)
- [qemu-options.hx](qemu-options.hx)
- [qemu-tech.texi](qemu-tech.texi)
- [tcg/tci/README](tcg/tci/README)
- [tests/tcg/README](tests/tcg/README)
- [ui/spice-core.c](ui/spice-core.c)
- [vl.c](vl.c)

</details>



This page explains how QEMU/PANDA initializes when started, including command-line option parsing, system state setup, memory allocation, machine creation, and the main loop initialization. Understanding the system initialization process is essential for developers who want to modify QEMU or add new features to PANDA.

For information about execution after initialization, see [Execution Engine](#2.2).

## Overview of System Initialization Process

QEMU/PANDA's initialization process begins with parsing command-line arguments, setting up the system environment, creating and configuring the machine, and finally entering the main loop. The initialization flow is primarily handled in the `vl.c` file, which contains the main function and related initialization routines.

```mermaid
flowchart TD
    subgraph "System Initialization Flow"
        Start["Program Start"]
        ParseArgs["Parse Command Line Arguments"]
        SetupModules["Setup Modules"]
        ConfigureSystem["Configure System Components"]
        AllocateMemory["Allocate Memory"]
        SetupCPU["Setup CPU"]
        CreateMachine["Create and Initialize Machine"]
        InitDevices["Initialize Devices"]
        SetupNetworking["Setup Networking"]
        SetupBlockDevices["Setup Block Devices"]
        InitMainLoop["Initialize Main Loop"]
        Enter["Enter Main Loop"]
        
        Start --> ParseArgs
        ParseArgs --> SetupModules
        SetupModules --> ConfigureSystem
        ConfigureSystem --> AllocateMemory
        AllocateMemory --> SetupCPU
        SetupCPU --> CreateMachine
        CreateMachine --> InitDevices
        InitDevices --> SetupNetworking
        SetupNetworking --> SetupBlockDevices
        SetupBlockDevices --> InitMainLoop
        InitMainLoop --> Enter
    end
```

Sources: [vl.c:1-150](), [vl.c:600-800]()

## Command-Line Argument Processing

QEMU/PANDA has an extensive command-line option system for configuring the emulator. The system uses option lists (`QemuOptsList`) to define and parse various categories of options.

### Option Lists Structure

```mermaid
classDiagram
    class QemuOptsList {
        +char* name
        +QemuOptDesc* desc
        +QTAILQ_HEAD head
        +bool merge_lists
        +char* implied_opt_name
    }
    
    class QemuOptDesc {
        +char* name
        +QemuOptType type
        +char* help
    }
    
    QemuOptsList "1" --> "*" QemuOptDesc : contains
```

Sources: [vl.c:302-347](), [vl.c:349-382](), [vl.c:384-414]()

### Major Option Categories

The system defines several categories of options for different aspects of the emulator:

| Option Category | Purpose | Defined In |
|-----------------|---------|------------|
| `qemu_machine_opts` | Machine model configuration | [vl.c:349-362]() |
| `qemu_accel_opts` | Acceleration options (KVM, TCG) | [vl.c:364-382]() |
| `qemu_boot_opts` | Boot options | [vl.c:384-414]() |
| `qemu_rtc_opts` | RTC configuration | [vl.c:302-318]() |
| `qemu_mem_opts` | Memory configuration | [vl.c:507-527]() |
| `qemu_name_opts` | VM name settings | [vl.c:480-505]() |
| `qemu_icount_opts` | Instruction counting options | [vl.c:529-556]() |

Sources: [vl.c:302-556](), [qemu-options.hx:10-139]()

### Command-Line Parsing

The command-line parsing process handles both standard options and machine-specific options. It converts these options into configuration structures that guide the initialization of various components.

```mermaid
flowchart LR
    subgraph "Command Line Parsing"
        Args["Command Line Arguments"] --> StdOpts["Standard Options Parsing"]
        Args --> MachineOpts["Machine Options Parsing"]
        Args --> DeviceOpts["Device Options Parsing"]
        
        StdOpts --> |"populate"| ConfigStructs["Configuration Structures"]
        MachineOpts --> |"populate"| ConfigStructs
        DeviceOpts --> |"populate"| ConfigStructs
        
        ConfigStructs --> |"guide"| SystemInit["System Initialization"]
    end
```

Sources: [vl.c:600-650](), [qemu-options.hx:15-146]()

## System State Management

QEMU/PANDA uses a state machine approach to manage the running state of the emulator. This is implemented through the `RunState` enumeration and a set of valid state transitions.

### RunState Transitions

```mermaid
stateDiagram-v2
    [*] --> RUN_STATE_PRELAUNCH: System Initialization
    
    RUN_STATE_PRELAUNCH --> RUN_STATE_RUNNING: Start Execution
    RUN_STATE_PRELAUNCH --> RUN_STATE_INMIGRATE: Begin Migration
    
    RUN_STATE_RUNNING --> RUN_STATE_PAUSED: Pause
    RUN_STATE_RUNNING --> RUN_STATE_SHUTDOWN: Shutdown
    RUN_STATE_RUNNING --> RUN_STATE_SUSPENDED: Suspend
    RUN_STATE_RUNNING --> RUN_STATE_WATCHDOG: Watchdog Event
    RUN_STATE_RUNNING --> RUN_STATE_GUEST_PANICKED: Guest Panic
    RUN_STATE_RUNNING --> RUN_STATE_DEBUG: Enter Debug
    RUN_STATE_RUNNING --> RUN_STATE_INTERNAL_ERROR: Internal Error
    RUN_STATE_RUNNING --> RUN_STATE_IO_ERROR: I/O Error
    
    RUN_STATE_PAUSED --> RUN_STATE_RUNNING: Resume
    RUN_STATE_DEBUG --> RUN_STATE_RUNNING: Continue
    
    RUN_STATE_SHUTDOWN --> [*]: Complete Shutdown
```

Sources: [vl.c:636-764]()

### State Transition Validation

The system carefully validates state transitions to ensure integrity:

```c
void runstate_set(RunState new_state)
{
    assert(new_state < RUN_STATE__MAX);

    if (current_run_state == new_state) {
        return;
    }

    if (!runstate_valid_transitions[current_run_state][new_state]) {
        error_report("invalid runstate transition: '%s' -> '%s'",
                     RunState_lookup[current_run_state],
                     RunState_lookup[new_state]);
        abort();
    }
    trace_runstate_set(new_state);
    current_run_state = new_state;
}
```

Sources: [vl.c:768-785]()

## Memory and Machine Initialization

Memory allocation and machine initialization are critical steps in the startup process. The system allocates memory based on command-line options and configures the machine model with the specified parameters.

### Memory Allocation

Memory allocation is controlled by several parameters:
- `ram_size`: Total amount of guest RAM
- `mem_path`: Path for backing storage (if used)
- `mem_prealloc`: Whether to preallocate memory

```mermaid
flowchart TD
    subgraph "Memory Initialization"
        MemOpts["Memory Options"] --> ParseSize["Parse Memory Size"]
        ParseSize --> AllocRAM["Allocate RAM"]
        
        AllocRAM --> |"mem_prealloc=1"| Prealloc["Preallocate Memory"]
        AllocRAM --> |"mem_prealloc=0"| LazyAlloc["Lazy Allocation"]
        
        Prealloc --> MemReady["Memory Ready"]
        LazyAlloc --> MemReady
        
        MemReady --> MachineInit["Machine Initialization"]
    end
```

Sources: [vl.c:197-204](), [qemu-options.hx:292-319]()

### Machine Creation

Machine creation involves selecting a machine type and configuring it according to user specifications. The system supports various machine types (PC, ARM, PowerPC, etc.) with different capabilities.

```mermaid
flowchart LR
    subgraph "Machine Initialization"
        MachineOpts["Machine Options"] --> SelectMachine["Select Machine Type"]
        SelectMachine --> CreateMachine["Create Machine Instance"]
        
        CreateMachine --> InitCPU["Initialize CPUs"]
        CreateMachine --> InitMMU["Initialize MMU"]
        CreateMachine --> InitDevices["Initialize Core Devices"]
        
        InitCPU --> MachReady["Machine Ready"]
        InitMMU --> MachReady
        InitDevices --> MachReady
    end
```

Sources: [vl.c:349-362](), [qemu-options.hx:30-85]()

## Device Initialization

Device initialization sets up both default devices and user-specified devices. Default devices are created based on the machine type, while user-specified devices are created according to command-line options.

### Default Devices

Default devices are controlled by a set of flags that determine which standard components should be added:

```c
static struct {
    const char *driver;
    int *flag;
} default_list[] = {
    { .driver = "isa-serial",           .flag = &default_serial    },
    { .driver = "isa-parallel",         .flag = &default_parallel  },
    { .driver = "isa-fdc",              .flag = &default_floppy    },
    { .driver = "floppy",               .flag = &default_floppy    },
    { .driver = "ide-cd",               .flag = &default_cdrom     },
    // ... other default devices
};
```

Sources: [vl.c:278-300]()

### Device Creation Process

```mermaid
flowchart TD
    subgraph "Device Initialization"
        DevOpts["Device Options"] --> ParseOpts["Parse Device Options"]
        DefaultDevs["Default Device List"] --> CheckDefaults["Check Default Flags"]
        
        ParseOpts --> CreateUserDevs["Create User-Specified Devices"]
        CheckDefaults --> |"flag enabled"| CreateDefaultDevs["Create Default Devices"]
        
        CreateUserDevs --> DevicesReady["Devices Ready"]
        CreateDefaultDevs --> DevicesReady
    end
```

Sources: [vl.c:267-277](), [vl.c:1206-1243]()

## Main Loop Setup and Entry

The final step of system initialization is setting up and entering the main loop, which handles events and executes the virtual machine.

### Main Loop Components

```mermaid
flowchart TB
    subgraph "Main Loop Setup"
        InitEvents["Initialize Event Handling"] --> InitTimers["Initialize Timers"]
        InitTimers --> SetupSignals["Setup Signal Handlers"]
        SetupSignals --> CreateThreads["Create Worker Threads"]
        
        CreateThreads --> MainLoopReady["Main Loop Ready"]
        MainLoopReady --> EnterLoop["Enter Main Loop"]
    end
```

Sources: [vl.c:96-122](), [vl.c:825-872]()

### PANDA Extensions to Initialization

PANDA extends the QEMU initialization process with additional components for dynamic analysis:

```mermaid
flowchart LR
    subgraph "PANDA Initialization Extensions"
        QEMUInit["QEMU Initialization"] --> PANDAArgs["Process PANDA Arguments"]
        PANDAArgs --> LoadPlugins["Load PANDA Plugins"]
        LoadPlugins --> SetRRMode["Set Record/Replay Mode"]
        
        SetRRMode --> |"if enabled"| LoadSnapshot["Load Snapshot"]
        SetRRMode --> |"if enabled"| StartRecording["Start Recording"]
        
        LoadSnapshot --> PANDAReady["PANDA Ready"]
        StartRecording --> PANDAReady
    end
```

Sources: [vl.c:151-174]()

## Shutdown and Cleanup

QEMU/PANDA has a structured shutdown process to ensure clean termination and resource cleanup:

```mermaid
flowchart TD
    subgraph "Shutdown Process"
        ShutdownReq["Shutdown Request"] --> NotifyClients["Notify Clients"]
        NotifyClients --> StopCPUs["Stop CPUs"]
        StopCPUs --> CloseDevices["Close Devices"]
        CloseDevices --> FreeMemory["Free Memory"]
        
        FreeMemory --> |"PANDA specific"| UnloadPlugins["Unload PANDA Plugins"]
        UnloadPlugins --> PANDACleanup["PANDA Cleanup"]
        
        PANDACleanup --> ExitProcess["Exit Process"]
    end
```

Sources: [vl.c:616-619](), [vl.c:255-260]()

## Conclusion

The initialization system in QEMU/PANDA is a complex, multi-stage process that prepares all the components needed for system emulation. It handles command-line options, configures the virtual hardware, sets up memory and devices, and prepares the execution environment before entering the main execution loop.

Understanding this initialization process is crucial for developers who want to extend QEMU or PANDA with new features, as it provides the foundation for all subsequent operations of the emulator.

---

# Page: Execution Engine

# Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu-exec-common.c](cpu-exec-common.c)
- [cpu-exec.c](cpu-exec.c)
- [cpus.c](cpus.c)
- [cputlb.c](cputlb.c)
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
- [include/sysemu/kvm.h](include/sysemu/kvm.h)
- [kvm-all.c](kvm-all.c)
- [kvm-stub.c](kvm-stub.c)
- [memory.c](memory.c)
- [qom/cpu.c](qom/cpu.c)
- [softmmu_template.h](softmmu_template.h)
- [tcg-runtime.c](tcg-runtime.c)
- [tcg/README](tcg/README)
- [tcg/aarch64/tcg-target.h](tcg/aarch64/tcg-target.h)
- [tcg/arm/tcg-target.h](tcg/arm/tcg-target.h)
- [tcg/i386/tcg-target.h](tcg/i386/tcg-target.h)
- [tcg/mips/tcg-target.h](tcg/mips/tcg-target.h)
- [tcg/optimize.c](tcg/optimize.c)
- [tcg/ppc/tcg-target.h](tcg/ppc/tcg-target.h)
- [tcg/s390/tcg-target.h](tcg/s390/tcg-target.h)
- [tcg/sparc/tcg-target.h](tcg/sparc/tcg-target.h)
- [tcg/tcg-op.c](tcg/tcg-op.c)
- [tcg/tcg-op.h](tcg/tcg-op.h)
- [tcg/tcg-opc.h](tcg/tcg-opc.h)
- [tcg/tcg-runtime.h](tcg/tcg-runtime.h)
- [tcg/tcg.c](tcg/tcg.c)
- [tcg/tcg.h](tcg/tcg.h)
- [tcg/tci/tcg-target.h](tcg/tci/tcg-target.h)
- [tci.c](tci.c)
- [translate-all.c](translate-all.c)
- [translate-all.h](translate-all.h)
- [user-exec.c](user-exec.c)

</details>



The Execution Engine is the core subsystem of PANDA/QEMU responsible for translating guest code into host code and executing it efficiently. This page documents how guest instructions are dynamically translated, optimized, cached, and executed. It also explains how the execution engine handles memory operations, exceptions, and accelerated execution through KVM. For information about memory management, see [Memory Management](#2.3).

## Overview

The PANDA/QEMU execution engine uses dynamic binary translation to convert guest architecture instructions to host architecture instructions at runtime. It operates on blocks of code (Translation Blocks or TBs), which are cached and reused to optimize performance.

```mermaid
flowchart LR
    subgraph "Execution Engine Components"
        TCG["Tiny Code Generator (TCG)"]
        CPU["CPU Execution Loop"]
        TBCache["Translation Block Cache"]
        KVM["KVM Acceleration (Optional)"]
        MemSys["Memory Subsystem"]
    end

    GuestCode["Guest Code"] --> CPU
    CPU --> TBCache
    TBCache -- "Cache Miss" --> TCG
    TBCache -- "Cache Hit" --> Execution["Host Code Execution"]
    TCG --> TBCache
    CPU -- "Acceleration" --> KVM
    KVM --> CPU
    Execution -- "Memory Access" --> MemSys
    Execution --> CPU
    
    subgraph "PANDA Extensions"
        BlockCallbacks["Block Execution Callbacks"]
        TransCallbacks["Translation Callbacks"]
    end
    
    CPU -- "Before/After Block" --> BlockCallbacks
    TCG -- "Before/After Translation" --> TransCallbacks
```

Sources: [cpu-exec.c:157-252](), [translate-all.c:265-370](), [exec.c:118-131](), [kvm-all.c:301-345]()

## Translation Process

### Translation Blocks (TBs)

A Translation Block (TB) is the basic unit of translation in QEMU. It represents a block of guest code that has been translated into host code. Each TB contains:

- The translated host code
- The original guest PC
- Metadata for TB linking and invalidation

The lifecycle of a TB includes creation, execution, possible linking with other TBs, and eventually invalidation when the corresponding guest memory is modified.

Sources: [translate-all.c:307-344](), [include/exec/exec-all.h:71-84]()

### Translation Flow

```mermaid
flowchart TD
    PC["Guest Program Counter"] --> TBLookup["TB Cache Lookup (tb_find)"]
    TBLookup -- "Hit" --> Execute["Execute Translation Block"]
    
    TBLookup -- "Miss" --> PANDABeforeTrans["panda_callbacks_before_block_translate"]
    PANDABeforeTrans --> Translate["Generate Translation Block (tb_gen_code)"]
    
    subgraph "Translation Process"
        Disassemble["Disassemble Guest Code (gen_intermediate_code)"]
        TCGOps["Generate TCG Operations"]
        Optimize["Optimize TCG Operations"]
        HostGen["Generate Host Code"]
    end
    
    Translate --> Disassemble
    Disassemble --> TCGOps
    TCGOps --> Optimize
    Optimize --> HostGen
    HostGen --> StoreTB["Store TB in Cache"]
    
    StoreTB --> PANDAAfterTrans["panda_callbacks_after_block_translate"]
    PANDAAfterTrans --> Execute
    
    Execute --> NextPC["Next PC Determination"]
    NextPC -- "Direct Jump" --> TBChain["TB Chaining (tb_add_jump)"]
    NextPC -- "Indirect Jump" --> PC
    TBChain -- "Next Block" --> Execute
```

Sources: [translate-all.c:364-387](), [cpu-exec.c:395-466](), [tcg/tcg.c:425-450]()

### 1. Translation Block Lookup

When the CPU needs to execute code at a particular guest PC, it first looks up the address in the TB cache:

```c
static inline TranslationBlock *tb_find(CPUState *cpu, 
                                        TranslationBlock *last_tb,
                                        int tb_exit)
```

If a valid TB is found, it can be executed directly. Otherwise, a new TB must be generated.

Sources: [cpu-exec.c:392-466]()

### 2. Dynamic Code Generation

When a TB is not found in the cache, the system creates a new one through these steps:

- **Target-specific frontend**: Disassembles guest instructions and converts them to TCG operations
- **TCG middle-end**: Performs optimization on the intermediate representation
- **TCG backend**: Generates host-specific code from TCG operations

The entry point for this process is:

```c
TranslationBlock *tb_gen_code(CPUState *cpu, target_ulong pc, 
                           target_ulong cs_base, uint32_t flags, int cflags)
```

Sources: [translate-all.c:265-297](), [tcg/tcg.c:426-465]()

### 3. TB Optimization and Caching

Once generated, TBs are stored in a cache for reuse. The system uses several caching strategies:

- A hash table for PC-based lookups
- A "jmp cache" for fast lookups on recently used TBs
- TB linking ("chaining") for direct jumps between blocks

Sources: [exec/tb-hash.h:37-55](), [cpu-exec.c:406-435]()

## Execution Pipeline

The execution engine executes translated code through the following process:

### 1. Main CPU Execution Loop

The main execution function is `cpu_exec()`, which manages the CPU execution state, handles interrupts and exceptions, and calls into the TB execution system.

Sources: [cpus.c:873-968](), [cpu-exec.c:673-818]()

### 2. TB Execution

Once a TB is retrieved or generated, it's executed using:

```c
static inline tcg_target_ulong cpu_tb_exec(CPUState *cpu, TranslationBlock *itb)
```

This function:
- Calls into the translated code
- Processes the execution result (which may indicate an exception, interrupt, or normal completion)
- Handles callbacks for instrumentation (especially important in PANDA)

Sources: [cpu-exec.c:158-252]()

### 3. Exception and Interrupt Handling

During execution, exceptions and interrupts are processed through dedicated handlers:

```c
static inline bool cpu_handle_exception(CPUState *cpu, int *ret)
static inline bool cpu_handle_interrupt(CPUState *cpu, TranslationBlock **last_tb)
```

These functions determine how to process hardware events and whether to exit the current execution loop.

Sources: [cpu-exec.c:490-571](), [cpu-exec.c:573-638]()

## Memory Access Mechanism

### TLB and Memory Operations

Memory accesses from the translated code go through the Translation Lookaside Buffer (TLB) for address translation:

```mermaid
flowchart TD
    GuestVA["Guest Virtual Address"] --> TLBLookup["TLB Lookup (tlb_find_page)"]
    TLBLookup -- "Hit" --> PhysAddr["Physical Address"]
    TLBLookup -- "Miss" --> MMU["MMU Page Table Walk"]
    MMU --> UpdateTLB["Update TLB (tlb_set_page)"]
    UpdateTLB --> PhysAddr
    
    PhysAddr --> RAMCheck["Check Memory Type"]
    RAMCheck -- "RAM Access" --> DirectAccess["Direct Host Memory Access"]
    RAMCheck -- "MMIO/ROM/etc." --> SlowPath["Slow Path (io_mem_read/write)"]
    
    SlowPath --> DeviceEmulation["Device Emulation Code"]
    DirectAccess --> MemoryResult["Access Result"]
    DeviceEmulation --> MemoryResult
```

Sources: [cputlb.c:553-613](), [cputlb.c:1158-1247](), [memory.c:434-480]()

### Memory Operation Handling

The memory system is organized into memory regions (RAM, ROM, MMIO, etc.), each with specific access handlers. Key functions include:

- `address_space_translate()`: Translates addresses through the memory hierarchy
- `address_space_rw()`: Performs read/write operations on memory
- `io_mem_read/write()`: Handles non-RAM memory access (devices, etc.)

Sources: [memory.c:496-535](), [exec.c:499-535](), [memory.c:434-480]()

## Acceleration Options

### Software MMU (TCG Default)

By default, QEMU/PANDA uses software memory management with TCG-translated code. This provides high flexibility for instrumentation but at some performance cost.

Sources: [softmmu_template.h:1-23]()

### KVM Acceleration

When available, QEMU can use KVM (Kernel-based Virtual Machine) to accelerate execution by running guest code directly on the hardware:

```mermaid
flowchart LR
    CPUExec["CPU Execution (cpu_exec)"]
    KVMCheck["KVM Available Check"]
    
    subgraph "KVM Mode"
        KVMRun["kvm_cpu_exec"]
        KVMExit["Process KVM Exit"]
    end
    
    subgraph "TCG Mode"
        TBFind["Find/Generate TB"]
        TBExec["Execute TB"]
    end
    
    CPUExec --> KVMCheck
    KVMCheck -- "Yes" --> KVMRun
    KVMCheck -- "No" --> TBFind
    KVMRun --> KVMExit
    KVMExit -- "Handle Exit" --> CPUExec
    KVMExit -- "Unsupported" --> TBFind
    TBFind --> TBExec
    TBExec --> CPUExec
```

KVM integration is managed through functions like:
- `kvm_cpu_exec()`: Main entry point for KVM execution
- `kvm_init_vcpu()`: Initialize a virtual CPU for KVM
- `kvm_handle_exit()`: Process a KVM exit (I/O, MMIO, etc.)

Sources: [kvm-all.c:301-345](), [kvm-all.c:983-1049]()

## PANDA Extensions to the Execution Engine

PANDA extends QEMU's execution engine with a comprehensive callback system for dynamic analysis:

### Callback Mechanisms

PANDA provides several key instrumentation points in the execution engine:

1. **Translation Callbacks**:
   - `panda_callbacks_before_block_translate`
   - `panda_callbacks_after_block_translate`

2. **Execution Callbacks**:
   - `panda_callbacks_before_block_exec`
   - `panda_callbacks_after_block_exec`

3. **CPU State Management**:
   - `panda_callbacks_cpu_restore_state`

These callbacks allow plugins to inspect and modify the execution process at critical points.

Sources: [cpu-exec.c:187-188](), [cpu-exec.c:223-224](), [translate-all.c:425-428]()

### Record and Replay

PANDA adds record and replay capabilities that allow deterministic recording and playback of execution:

- Recording mode captures non-deterministic inputs
- Replay mode ensures the same execution path is followed
- Special handling during replay to maintain consistency

Sources: [cpu-exec.c:581-589](), [exec.c:646-671]()

## Summary

The Execution Engine is the heart of PANDA/QEMU, responsible for translating guest code to host code and efficiently executing it. It combines dynamic binary translation through TCG with advanced caching strategies and optional hardware acceleration through KVM. PANDA extends this system with extensive instrumentation capabilities for dynamic analysis.

Understanding the execution engine is crucial for effective use of PANDA, particularly when developing plugins that need to interact with or analyze the execution process.

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu-exec-common.c](cpu-exec-common.c)
- [cpu-exec.c](cpu-exec.c)
- [cpus.c](cpus.c)
- [cputlb.c](cputlb.c)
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
- [qom/cpu.c](qom/cpu.c)
- [softmmu_template.h](softmmu_template.h)
- [translate-all.c](translate-all.c)
- [translate-all.h](translate-all.h)
- [user-exec.c](user-exec.c)

</details>



This page documents PANDA's memory management architecture, which is derived from QEMU's memory subsystem. Memory management in PANDA is responsible for emulating the guest's physical memory, handling address translation, and providing access to memory contents for analysis plugins.

## Overview

PANDA's memory management system handles the representation, organization, and access of guest system memory. It provides abstractions for:

- Managing host memory that represents guest physical RAM
- Representing the memory hierarchy (RAM, ROM, device memory, etc.)
- Translating between guest virtual addresses and guest physical addresses
- Providing efficient memory access through caching mechanisms
- Supporting memory instrumentation for analysis

```mermaid
graph TD
    subgraph "Memory Management Components"
        AS["AddressSpace"] --> |"has root"| MR["MemoryRegion"]
        CPUAS["CPUAddressSpace"] --> |"references"| AS
        CPU["CPUState"] --> |"has"| CPUAS
        MR --> |"can contain"| MR
        MR --> |"can point to"| RAM["RAMBlock"]
        RAM --> |"host memory"| Host["Host Memory Pointer"]
        AS --> |"uses"| ASD["AddressSpaceDispatch"]
        ASD --> |"maps to"| MRS["MemoryRegionSection"]
        MRS --> |"refers to"| MR
        CPU --> |"accesses via"| TLB["TLB Cache"]
        TLB --> |"fast path to"| RAM
    end
```

Sources: [include/exec/memory.h:263-280](), [include/exec/ram_addr.h:26-42](), [exec.c:186-197](), [exec.c:225-231]()

## Core Components

### Address Spaces

An `AddressSpace` represents a complete guest physical address space. Multiple address spaces may exist in a system, such as:

- `address_space_memory`: Main system memory
- `address_space_io`: x86 I/O port address space

Each address space has a root `MemoryRegion` that defines the layout of the address space.

```c
struct AddressSpace {
    /* Pointer to the root memory region */
    MemoryRegion *root;
    /* Current flattened view of memory regions */
    struct FlatView *current_map;
    /* Dispatch structure for address translation */
    struct AddressSpaceDispatch *dispatch;
    /* Listeners for memory events */
    QTAILQ_HEAD(memory_listeners_as, MemoryListener) listeners;
    /* ... other fields ... */
};
```

Each CPU has one or more associated address spaces accessible through the `CPUAddressSpace` structure.

Sources: [include/exec/memory.h:263-281](), [exec.c:91-93](), [exec.c:673-712]()

### Memory Regions

`MemoryRegion` is the fundamental building block used to model physical memory, I/O devices, and other memory-mapped resources. Memory regions form a tree, where container regions hold child regions.

Types of memory regions include:

| Type | Description | Implementation |
|------|-------------|----------------|
| RAM | Random access memory | Backed by a RAMBlock |
| ROM | Read-only memory | Backed by a RAMBlock with readonly flag |
| MMIO | Memory-mapped I/O | Uses callbacks for access |
| Container | Contains other regions | Organizes the memory hierarchy |
| Alias | Points to a portion of another region | Mapping shortcut |
| IOMMU | Translation for device isolation | Special translation logic |

```mermaid
graph TD
    subgraph "Memory Region Types"
        MR["MemoryRegion"] --> RAM["RAM Region\n.ram = true"]
        MR --> ROM["ROM Region\n.rom_device = true"]
        MR --> MMIO["MMIO Region\n.ops = callbacks"]
        MR --> Container["Container Region"]
        MR --> Alias["Alias Region\n.alias = target"]
        RAM --> |"backed by"| RAMBlock["RAMBlock\nhost memory"]
        ROM --> |"backed by"| RAMBlock
        MMIO --> |"uses"| Callbacks["read/write callbacks"]
        Container --> |"contains"| Subregions["Child Regions"]
        Alias --> |"points to"| Target["Target Region"]
    end
```

Sources: [include/exec/memory.h:183-224](), [memory.c:324-379]()

### RAMBlocks

RAMBlocks represent contiguous chunks of host memory that back RAM regions. They contain:

- Pointer to the host memory (`host`)
- Reference to the associated memory region (`mr`)
- Length information and offset within the global RAM space
- Flags for properties (shared, prealloc, etc.)

```c
struct RAMBlock {
    struct MemoryRegion *mr;
    uint8_t *host;          /* Host memory pointer */
    ram_addr_t offset;      /* Offset within global RAM */
    ram_addr_t used_length; /* Currently used length */
    ram_addr_t max_length;  /* Maximum possible length */
    /* ... other fields ... */
};
```

Sources: [include/exec/ram_addr.h:26-42](), [exec.c:1095-1134]()

## Memory Layout and Mapping

### Memory Hierarchy

Memory regions form a tree structure with:
- Root regions for each address space
- Container regions as branches
- Leaf regions for actual memory (RAM, ROM, MMIO)

When memory regions are added, removed, or modified, the system rebuilds a "flattened" view of the memory hierarchy.

```mermaid
graph TD
    subgraph "Example Memory Hierarchy"
        Root["System Memory\nRoot Container"] --> RAM["RAM\n0-640K"]
        Root --> VGAHole["VGA Hole\n640K-1MB"]
        Root --> HighRAM["High RAM\n1MB+"]
        Root --> MMIO["MMIO Devices"]
        MMIO --> VGA["VGA MMIO"]
        MMIO --> NIC["Network Card"]
        MMIO --> Storage["Storage Controller"]
    end
```

Sources: [memory.c:323-357](), [memory.c:414-463]()

### Flattened View

For efficiency, PANDA/QEMU creates a "flattened" view of the memory hierarchy called a `FlatView`. This converts the tree into a sorted array of non-overlapping `FlatRange` structures, each mapping to a `MemoryRegionSection`.

```c
struct FlatView {
    FlatRange *ranges;   /* Array of memory ranges */
    unsigned nr;         /* Number of ranges */
};

struct FlatRange {
    MemoryRegion *mr;
    hwaddr offset_in_region;
    AddrRange addr;     /* Address range covered */
    uint8_t dirty_log_mask;
    bool romd_mode;
    bool readonly;
};
```

The flattened view is used to quickly map a physical address to the corresponding memory region.

Sources: [memory.c:214-235](), [memory.c:273-340]()

## Address Translation

### CPU Address Translation

Address translation in PANDA follows these steps:

1. **Guest Virtual → Guest Physical**: Uses TLB for caching common translations
2. **Guest Physical → Memory Region**: Uses the AddressSpaceDispatch
3. **Memory Region → Host Memory**: Maps to RAMBlock or callbacks

```mermaid
flowchart TD
    subgraph "Address Translation Path"
        GuestVA["Guest Virtual Address"] --> TLBLookup["TLB Lookup"]
        TLBLookup --> |"Hit"| GuestPA["Guest Physical Address"]
        TLBLookup --> |"Miss"| PTWalk["Page Table Walk"]
        PTWalk --> UpdateTLB["Update TLB"]
        UpdateTLB --> GuestPA
        GuestPA --> ASDispatch["AddressSpaceDispatch Lookup"]
        ASDispatch --> MemSection["MemoryRegionSection"]
        MemSection --> |"RAM/ROM"| RAMAccess["Host RAM Access"]
        MemSection --> |"MMIO"| MMIOAccess["MMIO Callback"]
    end
```

Sources: [exec.c:372-535](), [cputlb.c:243-382](), [softmmu_template.h:107-273]()

### Translation Cache (TLB)

The Translation Lookaside Buffer (TLB) caches recent address translations to avoid costly page table walks. PANDA/QEMU implements this as arrays in the CPU state:

```c
/* TLB entry for a physical page */
typedef struct CPUTLBEntry {
    /* bit 31 to TARGET_PAGE_BITS : virtual address
       bit TARGET_PAGE_BITS-1..0  : Nonzero for accesses that should not
                                     go directly to RAM.  */
    target_ulong addr_read;
    target_ulong addr_write;
    target_ulong addr_code;
    /* Addend to virtual address to get host address.  IO accesses
       use the corresponding iotlb value.  */
    uintptr_t addend;
} CPUTLBEntry;
```

Each CPU has separate TLBs for different memory access types (read, write, code) and different privilege levels or contexts.

Sources: [exec.c:125-154](), [cputlb.c:124-382]()

### Dynamic Memory Translation

For efficiency, memory translation uses a fast path via the TLB and a slow path for TLB misses:

1. **TLB Hit**: Directly access host memory using the TLB addend
2. **TLB Miss**: Trigger a page table walk to find the translation
   - Emulates the guest MMU's page table traversal
   - Updates the TLB with the new translation
   - May trigger page faults if access is invalid
3. **Special Handling**: 
   - MMIO regions execute callbacks instead of direct memory access
   - ROM regions enforce read-only access
   - IOMMU regions add an additional translation layer

Sources: [softmmu_template.h:107-273](), [cputlb.c:243-547]()

## Memory Access

### Read and Write Operations

PANDA provides several methods to access memory:

| Function | Description |
|----------|-------------|
| `cpu_physical_memory_read/write` | Access physical memory |
| `cpu_memory_rw_debug` | Direct memory access for debugging |
| `cpu_stb/h/w/q` and `cpu_ldub/sw/uw/l/q` | TCG helpers for memory access |
| `memory_region_dispatch_read/write` | Low-level memory region access |
| `MemoryRegionOps` callbacks | Device-specific read/write handlers |

These operations follow a common pattern:
1. Translate the address
2. Check permissions
3. Perform the read/write on host memory or call device callback

Sources: [softmmu_template.h:107-273](), [memory.c:403-557]()

### Memory Callbacks

Memory operations can be intercepted using memory listeners, which register callbacks for memory events:

```c
struct MemoryListener {
    void (*region_add)(MemoryListener *listener, MemoryRegionSection *section);
    void (*region_del)(MemoryListener *listener, MemoryRegionSection *section);
    void (*log_start)(MemoryListener *listener, MemoryRegionSection *section);
    void (*log_stop)(MemoryListener *listener, MemoryRegionSection *section);
    /* ... other callbacks ... */
};
```

These listeners are used for:
- Dirty memory tracking
- Migration
- Device emulation
- PANDA plugins for memory analysis

Sources: [include/exec/memory.h:232-258](), [memory.c:104-153]()

## PANDA Memory Instrumentation

PANDA extends QEMU's memory system with analysis capabilities:

### Memory Callbacks

PANDA provides callbacks for memory operations, allowing plugins to analyze or modify memory accesses:

```mermaid
flowchart TD
    subgraph "PANDA Memory Callbacks"
        Load["Load Operation"] --> BeforeLoad["panda_callbacks_before_mem_read"]
        BeforeLoad --> DoLoad["Execute Load"]
        DoLoad --> AfterLoad["panda_callbacks_after_mem_read"]
        
        Store["Store Operation"] --> BeforeStore["panda_callbacks_before_mem_write"]
        BeforeStore --> DoStore["Execute Store"]
        DoStore --> AfterStore["panda_callbacks_after_mem_write"]
    end
```

These callbacks enable powerful analyses like taint tracking, memory fuzzing, and semantic gap bridging.

Sources: [exec.c:646-671](), [softmmu_template.h:644-754]()

### Memory Region Tracking

PANDA adds memory region tracking capabilities to monitor when memory regions are added or removed from an address space:

```c
static void rr_mem_region_added_cb(MemoryListener *listener, MemoryRegionSection *section) {
    if (!rr_in_record()) return;
    RR_mem_type mtype = rr_mem_region_type(section->mr);
    rr_mem_region_change_record(section->offset_within_address_space, 
                               int128_get64(section->size),
                               section->mr->name, mtype, true);
}
```

This allows PANDA to maintain an accurate map of memory during recording and replay.

Sources: [exec.c:646-671](), [exec.c:701-703]()

## Advanced Topics

### Memory Region Operations

Memory regions that represent device memory (MMIO) implement access through callbacks:

```c
struct MemoryRegionOps {
    uint64_t (*read)(void *opaque, hwaddr addr, unsigned size);
    void (*write)(void *opaque, hwaddr addr, uint64_t data, unsigned size);
    MemTxResult (*read_with_attrs)(void *opaque, hwaddr addr, uint64_t *data,
                                  unsigned size, MemTxAttrs attrs);
    MemTxResult (*write_with_attrs)(void *opaque, hwaddr addr, uint64_t data,
                                   unsigned size, MemTxAttrs attrs);
    /* ... other fields ... */
};
```

These callbacks allow devices to implement their own behavior when memory is accessed.

Sources: [include/exec/memory.h:101-165](), [memory.c:428-557]()

### IOMMU Support

PANDA/QEMU supports IOMMUs, which provide address translation for devices:

```c
struct MemoryRegionIOMMUOps {
    IOMMUTLBEntry (*translate)(MemoryRegion *iommu, hwaddr addr, bool is_write);
    uint64_t (*get_min_page_size)(MemoryRegion *iommu);
    void (*notify_flag_changed)(MemoryRegion *iommu,
                              IOMMUNotifierFlag old_flags,
                              IOMMUNotifierFlag new_flags);
};
```

IOMMUs create a secondary translation layer for DMA operations, allowing guest OS to implement device isolation.

Sources: [include/exec/memory.h:167-178](), [exec.c:465-496]()

### Dirty Memory Tracking

PANDA/QEMU tracks memory modifications through dirty page logging:

```c
/* Mark a range of pages as dirty */
static inline void memory_region_set_dirty(MemoryRegion *mr, hwaddr addr,
                                         hwaddr length)
{
    /* ... */
}
```

This tracking is used for:
- Migration (to send only changed pages)
- Display updates (for graphical consoles)
- PANDA analysis (to track memory modifications)

Sources: [include/exec/ram_addr.h:74-114](), [exec.c:1135-1193]()

## Important Memory Functions

Key functions for working with memory in PANDA:

| Function | Purpose |
|----------|---------|
| `memory_region_init` | Initialize a new memory region |
| `memory_region_add_subregion` | Add a child region to a container |
| `tlb_flush` | Invalidate the TLB cache |
| `cpu_physical_memory_rw` | Read/write guest physical memory |
| `cpu_virtual_to_physical` | Translate guest virtual address to physical |
| `panda_physical_memory_rw` | PANDA helper for accessing physical memory |
| `panda_virtual_memory_rw` | PANDA helper for accessing virtual memory |

Sources: [include/exec/memory.h:303-326](), [exec.c:77-713](), [cputlb.c:143-154]()

## Conclusion

Memory management in PANDA provides a flexible system for representing and accessing guest memory. It handles the complex tasks of memory representation, address translation, and efficient access, while providing instrumentation hooks for analysis. Understanding this subsystem is crucial for developing PANDA plugins that analyze guest memory or modify memory behavior.

For memory analysis plugins, refer to the [PANDA Plugin Architecture](#11.1) documentation for details on how to use the memory callbacks in plugin development.

---

# Page: Building and Configuration

# Building and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [Makefile.objs](Makefile.objs)
- [Makefile.target](Makefile.target)
- [configure](configure)
- [crypto/Makefile.objs](crypto/Makefile.objs)
- [crypto/random-platform.c](crypto/random-platform.c)
- [default-configs/sparc-softmmu.mak](default-configs/sparc-softmmu.mak)
- [docs/qemu-ga-ref.texi](docs/qemu-ga-ref.texi)
- [docs/qemu-qmp-ref.texi](docs/qemu-qmp-ref.texi)
- [docs/qemu_logo.pdf](docs/qemu_logo.pdf)
- [rules.mak](rules.mak)
- [tests/.gitignore](tests/.gitignore)
- [tests/Makefile.include](tests/Makefile.include)
- [tests/prom-env-test.c](tests/prom-env-test.c)

</details>



This page provides instructions for building PANDA (Platform for Architecture-Neutral Dynamic Analysis) from source code and explains the available configuration options. If you're looking for information about PANDA's architecture, see [Architecture](#2).

## Building PANDA from Source

PANDA's build system is based on QEMU's with modifications to support dynamic analysis capabilities. This section explains how to build PANDA from source.

### Build Prerequisites

Before building PANDA, make sure you have the following dependencies installed:

| Category | Dependencies |
|----------|-------------|
| Build tools | gcc/g++, make, pkg-config, git |
| Libraries | zlib, glib, pixman, libtool |
| Optional | llvm (for LLVM plugins), protobuf (for record/replay) |

#### Installing Dependencies on Ubuntu/Debian

```bash
sudo apt-get update
sudo apt-get install build-essential git
sudo apt-get install zlib1g-dev libglib2.0-dev libpixman-1-dev libtool
sudo apt-get install llvm-11-dev libprotobuf-dev protobuf-compiler
```

For other distributions, use the appropriate package manager and package names.

Sources: [configure:1-500]()

### Basic Build Process

PANDA uses a standard autotools-like build process with a configure script followed by make:

```bash
git clone https://github.com/panda-re/panda.git
cd panda
./configure --target-list="x86_64-softmmu" --enable-llvm
make -j$(nproc)
```

This builds PANDA for the x86_64 architecture. After the build completes, you will find executables in the current directory named `panda-system-<target>` (e.g., `panda-system-x86_64`).

Sources: [Makefile:382-390](), [Makefile.target:15-25]()

### Build System Overview

The following diagram illustrates PANDA's build system architecture:

```mermaid
graph TD
    subgraph "Configuration Phase"
        Configure["./configure script"]
        ConfigOpts["Configuration Options"]
        HostDetect["Host System Detection"]
        
        Configure --> ConfigOpts
        Configure --> HostDetect
        
        ConfigOpts --> GenConfigFiles["Generate Config Files"]
        HostDetect --> GenConfigFiles
        
        GenConfigFiles --> ConfigHostMak["config-host.mak"]
        GenConfigFiles --> ConfigHostH["config-host.h"]
        GenConfigFiles --> ConfigTargetMak["config-target.mak"]
    end
    
    subgraph "Build Phase"
        MainMake["Makefile"]
        RulesMak["rules.mak"]
        MakeObjs["Makefile.objs"]
        MakeTarget["Makefile.target"]
        PandaMake["panda/Makefile.panda"]
        
        ConfigHostMak --> MainMake
        ConfigHostH --> MainMake
        ConfigTargetMak --> MakeTarget
        
        MainMake --> RulesMak
        MainMake --> MakeObjs
        MainMake --> MakeTarget
        MainMake --> PandaMake
        
        MakeTarget --> BinaryOutput["panda-system-* binary"]
        PandaMake --> PluginsBuild["PANDA Plugins"]
    end
```

Sources: [Makefile:1-50](), [Makefile.target:1-40](), [rules.mak:1-30]()

## Configuration Options

PANDA's `configure` script supports numerous options to customize the build. Some of the most important options are:

### Target Architecture Options

| Option | Description |
|--------|-------------|
| `--target-list` | Comma-separated list of targets to build (e.g., `x86_64-softmmu,i386-softmmu`) |
| `--cpu` | Specify the host CPU to optimize for |
| `--enable-debug` | Build with debugging information |

### PANDA-specific Options

| Option | Description |
|--------|-------------|
| `--enable-llvm` | Enable LLVM support for JIT and plugins |
| `--with-llvm=PATH` | Path to LLVM installation (default: `/usr/lib/llvm-11`) |
| `--extra-plugins-path=PATH` | Additional path to look for plugins |
| `--disable-panda` | Build regular QEMU without PANDA extensions |

### General Build Options

| Option | Description |
|--------|-------------|
| `--prefix=PATH` | Installation prefix (default: `/usr/local`) |
| `--extra-cflags=FLAGS` | Additional compiler flags |
| `--extra-ldflags=FLAGS` | Additional linker flags |
| `--enable-werror` | Treat compiler warnings as errors |

Sources: [configure:854-1327](), [configure:427-453]()

## The Configure Script

The configure script is the starting point of the build process. It performs the following tasks:

1. Detects the host system and available tools
2. Processes command-line options
3. Checks for required and optional dependencies
4. Generates configuration files for the build

```mermaid
flowchart TD
    subgraph "Configure Script Flow"
        Start["./configure [options]"] --> DetectHost["Detect Host System"]
        DetectHost --> CheckCompilers["Check Compilers"]
        CheckCompilers --> CheckLibs["Check Libraries"]
        CheckLibs --> ProcessOpts["Process Options"]
        ProcessOpts --> GenConfig["Generate Configuration"]
        GenConfig --> End["Exit"]
    end
    
    subgraph "Generated Files"
        GenConfig --> ConfigHost["config-host.mak"]
        GenConfig --> ConfigHeader["config-host.h"]
        GenConfig --> MakeVars["Build Variables"]
    end
```

The configure script creates several configuration files:

- `config-host.mak`: Make variables for the build system
- `config-host.h`: C header with feature defines
- `config-target.mak`: Target-specific configurations
- `config-devices.mak`: Device configurations

Sources: [configure:500-600](), [configure:1385-1435]()

## Building PANDA Plugins

PANDA has a powerful plugin system for extending its functionality. Plugins are built as shared libraries (`.so` files) that can be loaded at runtime.

The build system automatically builds plugins defined in the `panda/plugins` directory:

```mermaid
graph TD
    subgraph "Plugin Build Process"
        PluginDir["panda/plugins/*/"] --> MakePanda["panda/Makefile.panda"]
        MakePanda --> CompileObj["Compile Plugin Objects"]
        CompileObj --> LinkSO["Link Shared Object"]
        LinkSO --> PluginSO["panda_*.so"]
        
        PluginSO --> Install["Install Plugin"]
    end
```

Plugins can depend on each other and specify additional compiler flags in their makefiles.

Sources: [Makefile.target:86-90](), [Makefile:312-315]()

## Installation

After building, you can install PANDA and its plugins with:

```bash
make install
```

This installs:
- PANDA binaries to `$PREFIX/bin/`
- Plugins to `$PREFIX/lib/panda/$TARGET_ARCH/`
- Support files to `$PREFIX/share/panda/`

The default installation prefix is `/usr/local` but can be changed with the `--prefix` option to configure.

Sources: [Makefile:655-689](), [Makefile.target:257-298]()

## Advanced Configuration

### Cross-Compilation

To cross-compile PANDA for a different architecture:

```bash
./configure --cross-prefix=aarch64-linux-gnu- --target-list="aarch64-softmmu"
make
```

### Custom Compiler Flags

Add custom compiler flags with:

```bash
./configure --extra-cflags="-O3 -march=native" --extra-ldflags="-static"
```

Sources: [configure:435-447](), [rules.mak:70-99]()

### Building Specific Targets

Build only specific targets with:

```bash
# Configure with multiple targets
./configure --target-list="x86_64-softmmu,i386-softmmu,arm-softmmu"

# Build just one target
make -C x86_64-softmmu
```

## Troubleshooting

### Common Build Issues

| Issue | Solution |
|-------|----------|
| Missing dependencies | Install required packages mentioned in prerequisites |
| LLVM version mismatch | Use `--with-llvm=/path/to/llvm` to specify LLVM path |
| Compiler errors | Check compiler version (GCC 5+ recommended) |
| Make errors | Try running make with `-j1` to see detailed errors |

### Debugging the Build Process

To see what the build is doing, use:

```bash
make V=1
```

This shows the full commands being executed.

Sources: [rules.mak:132-138]()

## Summary

Building PANDA involves:
1. Installing prerequisites
2. Running `./configure` with appropriate options
3. Running `make` to build the binaries and plugins
4. Optionally, installing with `make install`

The build system is modular and allows for extensive customization through configure options and make targets.

---

# Page: CPU Emulation

# CPU Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu-exec-common.c](cpu-exec-common.c)
- [cpu-exec.c](cpu-exec.c)
- [cpus.c](cpus.c)
- [cputlb.c](cputlb.c)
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
- [qom/cpu.c](qom/cpu.c)
- [softmmu_template.h](softmmu_template.h)
- [tcg-runtime.c](tcg-runtime.c)
- [tcg/README](tcg/README)
- [tcg/aarch64/tcg-target.h](tcg/aarch64/tcg-target.h)
- [tcg/arm/tcg-target.h](tcg/arm/tcg-target.h)
- [tcg/i386/tcg-target.h](tcg/i386/tcg-target.h)
- [tcg/mips/tcg-target.h](tcg/mips/tcg-target.h)
- [tcg/optimize.c](tcg/optimize.c)
- [tcg/ppc/tcg-target.h](tcg/ppc/tcg-target.h)
- [tcg/s390/tcg-target.h](tcg/s390/tcg-target.h)
- [tcg/sparc/tcg-target.h](tcg/sparc/tcg-target.h)
- [tcg/tcg-op.c](tcg/tcg-op.c)
- [tcg/tcg-op.h](tcg/tcg-op.h)
- [tcg/tcg-opc.h](tcg/tcg-opc.h)
- [tcg/tcg-runtime.h](tcg/tcg-runtime.h)
- [tcg/tcg.c](tcg/tcg.c)
- [tcg/tcg.h](tcg/tcg.h)
- [tcg/tci/tcg-target.h](tcg/tci/tcg-target.h)
- [tci.c](tci.c)
- [translate-all.c](translate-all.c)
- [translate-all.h](translate-all.h)
- [user-exec.c](user-exec.c)

</details>



## Overview

This page documents the CPU emulation subsystem of PANDA/QEMU, which is responsible for executing guest CPU instructions on the host system. CPU emulation is the core of the entire virtualization/emulation system, translating guest code to run on the host architecture while maintaining architectural correctness and the proper CPU state.

The CPU emulation system supports multiple architectures (x86, ARM, MIPS, etc.) through architecture-specific implementations that build on a common framework. This document focuses on the common elements and mechanisms shared across architectures rather than architecture-specific details.

For information about memory management and address space handling, see [Memory Management](#2.3). For details on device emulation and how it interacts with CPUs, see [Machine Models](#6).

## CPU State and Classes

At the heart of CPU emulation is the representation of CPU state. QEMU/PANDA uses an object-oriented approach with two primary structures:

- `CPUState`: Runtime state of a CPU instance
- `CPUClass`: Functions and metadata that define CPU behavior

```mermaid
classDiagram
    class Object {
        +ObjectClass *class
    }
    
    class DeviceClass {
        +realize()
        +unrealize()
    }
    
    class CPUClass {
        +reset()
        +do_interrupt()
        +set_pc()
        +synchronize_from_tb()
        +debug_excp_handler()
        +tcg_ops
    }
    
    class Device {
        +realized
    }
    
    class CPUState {
        +CPUArchState *env_ptr
        +int cpu_index
        +uint32_t interrupt_request
        +bool halted
        +TranslationBlock *current_tb
        +AddressSpace *as
        +void *tcg_as_listener
        +CPUAddressSpace *cpu_ases
    }
    
    class ArchCPU {
        +CPUArchState arch_state
        +architecture-specific registers
    }
    
    Object <|-- Device
    Device <|-- CPUState
    CPUState <|-- ArchCPU
    DeviceClass <|-- CPUClass
    CPUClass <|-- ArchCPUClass
```

Sources: [include/qom/cpu.h:140-206](include/qom/cpu.h:140-206), [include/qom/cpu.h:52-63](include/qom/cpu.h:52-63)

### Key State Components

Every CPU contains:

1. **Architecture-specific state** (`env_ptr`): Points to architecture-specific register state
2. **Address spaces**: Memory spaces (instruction/data) accessible to the CPU
3. **Execution state**: Information about the current execution (current TB, interrupt status)
4. **Synchronization primitives**: For handling multi-threading and halting

Additional information is stored in various lists:

- `struct CPUTailQ cpus`: Global list of all CPUs
- `__thread CPUState *current_cpu`: Current executing CPU in the current thread

Sources: [exec.c:115-118](exec.c:115-118)

## CPU Lifecycle

### Initialization and Realization

CPU instantiation follows this process:

1. Memory allocation and type initialization (via QOM)
2. Common initialization via `cpu_exec_initfn()`
3. Architecture-specific initialization
4. CPU "realization" via `cpu_exec_realizefn()`
5. Registration in global CPU list

```c
void cpu_exec_initfn(CPUState *cpu)
{
    cpu->as = NULL;
    cpu->num_ases = 0;
    /* Set up memory regions */
    /* Initialize JIT-related properties */
}

void cpu_exec_realizefn(CPUState *cpu, Error **errp)
{
    cpu_list_add(cpu);  // Add to global CPU list
    /* Register CPU state for migration */
}
```

Sources: [exec.c:715-767](exec.c:715-767)

### CPU Address Space Setup

Each CPU may have multiple address spaces (e.g., separate instruction and data spaces on some architectures):

```c
void cpu_address_space_init(CPUState *cpu, AddressSpace *as, int asidx)
{
    /* Associate the address space with the CPU */
    if (asidx == 0) {
        cpu->as = as;  // Convenience pointer for the first address space
    }
    
    /* Set up listeners for memory events */
    newas->tcg_as_listener.commit = tcg_commit;
    memory_listener_register(&newas->tcg_as_listener, as);
}
```

Sources: [exec.c:673-712](exec.c:673-712)

## Execution Pipeline

The heart of CPU emulation is the execution loop. The main entry point is `cpu_exec()` in [cpu-exec.c](cpu-exec.c), which handles the execution of guest code.

```mermaid
flowchart TD
    subgraph "Main Execution Loop"
        cpu_exec["cpu_exec()"] --> check_halt["Check if halted"]
        check_halt --> handle_interrupt["Check for interrupts"]
        handle_interrupt --> find_tb["Find Translation Block (TB)"]
        find_tb -->|"TB found in cache"| execute_tb["Execute TB"]
        find_tb -->|"TB not found"| translate["Translate guest code"]
        translate --> execute_tb
        execute_tb --> handle_exception["Handle exceptions"]
        handle_exception --> check_done["More to execute?"]
        check_done -->|"No"| exit_loop["Return from cpu_exec"]
        check_done -->|"Yes"| handle_interrupt
    end
```

Sources: [cpu-exec.c:762-877](cpu-exec.c:762-877)

### Translation Block Management

A Translation Block (TB) represents a block of guest code translated to host code:

```c
struct TranslationBlock {
    target_ulong pc;        /* Starting guest PC */
    target_ulong cs_base;   /* Code segment base (x86) */
    uint32_t flags;         /* CPU state flags */
    uint16_t size;          /* Size of the block in bytes */
    uint16_t icount;        /* Number of instructions */
    uint32_t cflags;        /* Compilation flags */
    
    /* JIT related fields */
    void *tc_ptr;           /* Pointer to translated code */
    uint8_t *tc_search;     /* Search data */
    struct TranslationBlock *jmp_next[2]; /* Next TBs in execution chain */
};
```

The TB lifecycle includes:
1. **Creation**: When guest code needs to be executed
2. **Caching**: In hash tables for future reuse
3. **Execution**: Direct execution of translated code
4. **Invalidation**: When code is modified

Sources: [translate-all.c:298-371](translate-all.c:298-371), [cpu-exec.c:392-466](cpu-exec.c:392-466)

### Executing a Translation Block

The execution of a TB is handled by `cpu_tb_exec()` which:
1. Prepares the CPU state
2. Executes the translated host code
3. Processes the execution result
4. Updates the CPU state

```c
static inline tcg_target_ulong cpu_tb_exec(CPUState *cpu, TranslationBlock *itb)
{
    CPUArchState *env = cpu->env_ptr;
    uintptr_t ret;
    
    /* Signal that we're about to execute this block */
    panda_callbacks_before_block_exec(cpu, itb);
    
    /* Execute the translated code */
    ret = tcg_qemu_tb_exec(env, itb->tc_ptr);
    
    /* Signal the block has completed execution */
    panda_callbacks_after_block_exec(cpu, itb, (uint8_t)(ret & TB_EXIT_MASK));
    
    return ret;
}
```

Sources: [cpu-exec.c:158-252](cpu-exec.c:158-252)

### Exception and Interrupt Handling

The CPU emulation system handles various exceptions and interrupts:

1. **Hardware interrupts**: External events (timers, I/O)
2. **Exceptions**: Generated by the guest code (faults, traps)
3. **Internal exceptions**: Used for TB chaining and control flow

```mermaid
flowchart TD
    interrupt["Interrupt Request"] --> cpu_state["Set in CPUState:
    cpu->interrupt_request |= type"]
    cpu_state --> check["Checked in cpu_handle_interrupt()"]
    check --> |"Interrupt present"| handle["Call architecture-specific
    cc->cpu_exec_interrupt()"]
    handle --> exit["Exit current TB execution"]
```

Sources: [cpu-exec.c:573-665](cpu-exec.c:573-665)

## Code Translation Process

QEMU/PANDA uses a Just-In-Time (JIT) compilation approach through the Tiny Code Generator (TCG) to translate guest instructions to host instructions.

```mermaid
flowchart LR
    guest["Guest Code"] --> front["Front-end Translation
    (Architecture-specific)"]
    front --> tcg_ir["TCG Intermediate
    Representation"]
    tcg_ir --> optimize["TCG Optimization"]
    optimize --> backend["Back-end Translation
    (Host-specific)"]
    backend --> host["Host Code"]
```

Sources: [tcg/tcg.c:255-427](tcg/tcg.c:255-427), [translate-all.c:426-593](translate-all.c:426-593)

### TCG Intermediate Representation

TCG uses a simple register-based intermediate representation:

```c
/* TCG operation types */
typedef enum TCGOpcode {
    INDEX_op_mov_i32,
    INDEX_op_add_i32,
    INDEX_op_sub_i32,
    INDEX_op_mul_i32,
    /* ... and many more operations ... */
    INDEX_op_qemu_ld_i32,  /* Memory load */
    INDEX_op_qemu_st_i32,  /* Memory store */
} TCGOpcode;
```

Operations are combined into a sequence that represents the behavior of the guest code. This intermediate representation abstracts away the differences between guest and host architectures.

Sources: [tcg/tcg-opc.h](tcg/tcg-opc.h), [tcg/tcg-op.h](tcg/tcg-op.h)

### Host Code Generation

The final step is generating host machine code for the translated block:

1. The TCG IR is processed by the target-specific backend
2. Register allocation maps virtual registers to physical registers
3. Host instructions are emitted according to the IR
4. The resulting code block is made executable

Sources: [tcg/tcg.c:428-608](tcg/tcg.c:428-608)

## Memory Access

CPU emulation includes emulating memory access operations. QEMU/PANDA uses a sophisticated memory access model to handle:

1. Virtual-to-physical address translation 
2. Memory-mapped I/O
3. Memory access permissions
4. Access size and alignment

```mermaid
flowchart TD
    load_store["CPU Load/Store Instruction"] --> tlb["TLB Lookup"]
    tlb --> |"TLB Hit for RAM"| ram_access["Direct RAM Access"]
    tlb --> |"TLB Hit for MMIO"| mmio_slow["MMIO Handler Call"]
    tlb --> |"TLB Miss"| page_walk["Page Table Walk"]
    page_walk --> tlb_fill["TLB Fill"]
    tlb_fill --> tlb
    
    ram_access --> finish["Complete Operation"]
    mmio_slow --> device["Device Emulation"]
    device --> finish
```

Sources: [cputlb.c](cputlb.c), [softmmu_template.h](softmmu_template.h)

### TLB (Translation Lookaside Buffer)

The TLB caches virtual-to-physical address translations to speed up memory access:

- Each CPU has its own TLB
- Entries can be invalidated individually or in bulk
- Guest page tables are consulted on TLB misses

```c
/* Key TLB operations */
void tlb_flush(CPUState *cpu);                   /* Flush entire TLB */
void tlb_flush_page(CPUState *cpu, target_ulong addr); /* Flush a single page */
```

Sources: [include/exec/exec-all.h:110-229](include/exec/exec-all.h:110-229)

## PANDA Extensions

PANDA extends QEMU's CPU emulation with extensive instrumentation capabilities through its callback system.

```mermaid
flowchart TD
    subgraph "TB Lifecycle"
        find_tb["Find TB"] --> |"not found"| tb_translate["TB Translation"]
        tb_translate --> tb_execute["TB Execution"]
        find_tb --> |"found"| tb_execute
    end
    
    subgraph "PANDA Callbacks"
        before_translate["before_block_translate()"]
        after_translate["after_block_translate()"]
        before_execute["before_block_exec()"]
        after_execute["after_block_exec()"]
    end
    
    find_tb -.-> before_translate
    before_translate -.-> tb_translate
    tb_translate -.-> after_translate
    after_translate -.-> before_execute
    before_execute -.-> tb_execute
    tb_execute -.-> after_execute
```

These callbacks allow PANDA plugins to:
1. Modify code during translation
2. Monitor and instrument execution
3. Track memory accesses
4. Analyze CPU state changes

Sources: [cpu-exec.c:425-428](cpu-exec.c:425-428), [cpu-exec.c:187-223](cpu-exec.c:187-223)

## Summary

CPU emulation in QEMU/PANDA provides a foundation for system emulation through:

1. **Architecture Abstraction**: Supporting multiple guest/host architectures
2. **Dynamic Translation**: Converting guest instructions to host instructions on-the-fly
3. **Precise State Management**: Maintaining and manipulating CPU state
4. **Extensibility**: Enabling analysis and instrumentation through PANDA callbacks

This system balances performance and correctness, allowing for both efficient virtualization and detailed analysis of guest systems.

---

# Page: x86 Architecture Support

# x86 Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/sysemu/kvm.h](include/sysemu/kvm.h)
- [kvm-all.c](kvm-all.c)
- [kvm-stub.c](kvm-stub.c)

</details>



This document details PANDA's support for x86 architecture emulation. It covers the CPU emulation, memory model, and hardware-assisted virtualization capabilities specific to x86 and x86_64 processors. For information about other architectures like ARM, see [ARM Architecture Support](#4.2).

## Overview of x86 Support in PANDA

PANDA provides comprehensive support for x86 architecture emulation, enabling dynamic analysis of x86 binaries and systems. The x86 architecture support in PANDA allows for emulation of:

- 32-bit (i386) and 64-bit (x86_64) CPU modes
- Full memory management including segmentation and paging
- Hardware-assisted virtualization via KVM when available
- Precise interrupt and I/O handling

Sources: [include/sysemu/kvm.h:357-359]()

## x86 CPU Emulation

PANDA's x86 CPU emulation implements the complete x86 instruction set and register state, maintaining cycle-accurate behavior for analysis.

### CPU State Representation

```mermaid
classDiagram
    class "CPUX86State" {
        +uint32_t regs[8]
        +uint64_t xmm_regs[16]
        +uint64_t efer
        +uint32_t cr[5]
        +SegmentCache segs[6]
        +SegmentCache ldt
        +SegmentCache tr
        +SegmentCache gdt
        +SegmentCache idt
        +uint32_t msr_ia32_misc_enable
        +FloatValue fpregs[8]
    }
    class "X86CPU" {
        +CPUX86State env
        +uint64_t msr_tsc_deadline
        +uint64_t tsc_khz
    }
    class "CPUState" {
        +int kvm_fd
        +struct kvm_run *kvm_run
    }
    "X86CPU" --|> "CPUState"
    "X86CPU" *-- "CPUX86State"
```

The x86 CPU state includes:
- General purpose registers (EAX, EBX, ECX, EDX, ESI, EDI, EBP, ESP)
- Segment registers (CS, DS, ES, FS, GS, SS)
- Control registers (CR0, CR2, CR3, CR4)
- EFLAGS register
- Extended registers (MMX, SSE, AVX)
- Special registers and MSRs

Sources: [include/sysemu/kvm.h:357-359]()

### Execution Modes

The x86 emulation supports all standard execution modes:

| Mode | Description | Key Features |
|------|-------------|-------------|
| Real Mode | 16-bit mode | 20-bit addressing, no memory protection |
| Protected Mode | 32-bit mode | Segment-based memory protection, paging |
| Long Mode | 64-bit mode | Flat memory model, 64-bit addressing |

Sources: [kvm-all.c:1950-1976]()

## Hardware-Assisted Virtualization with KVM

PANDA can leverage the Kernel-based Virtual Machine (KVM) to significantly accelerate x86 emulation when running on x86 hosts.

### KVM Integration Architecture

```mermaid
flowchart TD
    subgraph "PANDA/QEMU Layer"
        CPUState["CPUState"]
        KVMState["KVMState"]
        X86CPU["X86CPU"]
        MemoryRegion["MemoryRegion"]
    end
    
    subgraph "KVM Interface"
        KVM_RUN["KVM_RUN ioctl"]
        KVM_SET_REGS["KVM_SET_REGS ioctl"]
        KVM_GET_REGS["KVM_GET_REGS ioctl"]
        KVM_SET_SREGS["KVM_SET_SREGS ioctl"]
        KVM_SET_MSRS["KVM_SET_MSRS ioctl"]
        KVM_MMU["Memory Management"]
        KVM_IRQ["Interrupt Handling"]
    end
    
    subgraph "Hardware Layer"
        VT_x["Intel VT-x / AMD-V"]
        APIC["Local APIC"]
        EPT["Extended Page Tables"]
    end
    
    CPUState --> KVM_RUN
    X86CPU --> KVM_SET_REGS
    X86CPU --> KVM_GET_REGS
    X86CPU --> KVM_SET_SREGS
    X86CPU --> KVM_SET_MSRS
    MemoryRegion --> KVM_MMU
    KVMState --> KVM_IRQ
    
    KVM_RUN --> VT_x
    KVM_MMU --> EPT
    KVM_IRQ --> APIC
```

When KVM is available, PANDA leverages hardware virtualization extensions (Intel VT-x or AMD-V) to execute x86 code directly on the host CPU. This provides significant performance improvements while still allowing for instrumentation and analysis.

Sources: [kvm-all.c:1954-2105]()

### KVM Initialization and Execution Flow

The key steps for KVM-accelerated x86 execution:

1. Initialize KVM subsystem (`kvm_init`)
2. Create KVM virtual CPUs 
3. Set up CPU state and memory mappings
4. Execute guest code using `kvm_cpu_exec`
5. Handle VM exits for I/O, memory accesses, and instrumentation

During execution, PANDA synchronizes the CPU state between the emulator and KVM to ensure analysis callbacks receive accurate state information.

Sources: [kvm-all.c:1564-1789](), [kvm-all.c:1954-2105]()

### Handling VM Exits

```mermaid
flowchart LR
    KVMRun["kvm_cpu_exec()"]
    VMExit["VM Exit"]
    HandleIO["I/O Exit"]
    HandleMMIO["MMIO Exit"]
    HandleIRQ["IRQ Window Exit"]
    HandleDebug["Debug Exit"]
    PANDACallback["PANDA Callback"]

    KVMRun --> VMExit
    VMExit --> HandleIO
    VMExit --> HandleMMIO
    VMExit --> HandleIRQ
    VMExit --> HandleDebug
    HandleIO --> PANDACallback
    HandleMMIO --> PANDACallback
    HandleDebug --> PANDACallback
    PANDACallback --> KVMRun
```

When a VM exit occurs, PANDA processes the exit reason and invokes appropriate callbacks:

- I/O exits: Used for port I/O operations
- MMIO exits: Used for memory-mapped I/O
- IRQ window exits: Used for interrupt delivery
- Debug exits: Used for breakpoints and single-stepping

Sources: [kvm-all.c:2028-2092]()

## x86 Memory Management

### Address Translation

```mermaid
flowchart TD
    VirtualAddress["Virtual Address"]
    SegmentTranslation["Segment Translation"]
    LinearAddress["Linear Address"]
    PagingUnit["Paging Unit"]
    TLB["Translation Lookaside Buffer"]
    PhysicalAddress["Physical Address"]
    RamBlock["RAM Block"]
    MMIO["MMIO Handler"]
    
    VirtualAddress --> SegmentTranslation
    SegmentTranslation --> LinearAddress
    LinearAddress --> PagingUnit
    PagingUnit --> TLB
    TLB --> PhysicalAddress
    PhysicalAddress --> RamBlock
    PhysicalAddress --> MMIO
```

The x86 architecture uses a two-stage address translation process:

1. **Segment Translation**: Converts virtual addresses to linear addresses using segment registers
2. **Paging**: Translates linear addresses to physical addresses

PANDA emulates this complete process to maintain accurate memory access behavior.

Sources: [kvm-all.c:351-384]()

### Memory Protection

PANDA supports all x86 memory protection mechanisms:

- Page-level protection bits (Read/Write/Execute)
- Segment-level protection
- Ring-level privilege checks
- Alignment checks

These protections are critical for accurate analysis of security-related behaviors.

Sources: [kvm-all.c:351-363]()

## x86 Interrupt Handling

### Interrupt Routing Architecture

```mermaid
flowchart TD
    Application["Guest Application"]
    GuestKernel["Guest Kernel"]
    GuestIDT["Guest IDT"]
    
    EmulatedIOAPIC["Emulated I/O APIC"]
    EmulatedPIC["Emulated PIC"]
    EmulatedLAPIC["Emulated Local APIC"]
    
    KVIOAPIC["KVM I/O APIC"]
    KVPIC["KVM PIC"]
    KVLAPIC["KVM Local APIC"]
    
    IRQRouting["IRQ Routing Table"]
    GSI["Global System Interrupts"]
    
    Application --> GuestIDT
    GuestKernel --> GuestIDT
    
    subgraph "Emulated Mode"
        GuestIDT --> EmulatedLAPIC
        EmulatedIOAPIC --> EmulatedLAPIC
        EmulatedPIC --> EmulatedLAPIC
    end
    
    subgraph "KVM Accelerated Mode"
        IRQRouting --> GSI
        GSI --> KVIOAPIC
        GSI --> KVPIC
        KVIOAPIC --> KVLAPIC
        KVPIC --> KVLAPIC
        KVLAPIC --> GuestIDT
    end
```

Interrupts are a critical part of x86 system emulation. PANDA supports both emulated interrupt controllers and KVM-accelerated interrupt delivery.

Sources: [kvm-all.c:991-1007](), [kvm-all.c:1492-1533]()

### MSI Support

Modern x86 systems use Message Signaled Interrupts (MSI) for device-to-CPU communication. PANDA provides full MSI support through:

- MSI route configuration
- MSI message delivery
- MSI-X tables

This enables accurate analysis of modern device interactions.

Sources: [kvm-all.c:1208-1250](), [include/sysemu/kvm.h:460-479]()

## Debugging Features

PANDA includes several x86-specific debugging capabilities:

| Feature | Description |
|---------|-------------|
| Hardware Breakpoints | Uses x86 debug registers |
| Software Breakpoints | Uses INT3 instruction |
| Single-stepping | Instruction-by-instruction execution |
| MSR tracing | Monitor and intercept Model-Specific Register access |
| Memory watchpoints | Monitor specific memory regions |

Sources: [include/sysemu/kvm.h:385-407]()

## PANDA Extensions for x86

PANDA extends the basic x86 emulation with additional capabilities for dynamic analysis:

### Translation Block Instrumentation

```mermaid
flowchart LR
    GuestCode["x86 Guest Code"]
    Fetch["Fetch Block"]
    Translate["Translate to TCG"]
    Instrument["PANDA Instrumentation"]
    Compile["Compile to Host Code"]
    Execute["Execute"]
    
    GuestCode --> Fetch
    Fetch --> Translate
    Translate --> Instrument
    Instrument --> Compile
    Compile --> Execute
    Execute --> Fetch
```

PANDA inserts instrumentation callbacks into translated x86 code to enable:

- Memory access tracking
- Instruction execution monitoring
- Control flow analysis
- Taint tracking

Sources: [kvm-all.c:1975-2024]()

### KVM-PANDA Integration

When using KVM acceleration, PANDA ensures all analysis callbacks are still invoked by:

1. Synchronizing CPU state before/after KVM execution
2. Handling VM exits for instrumented operations
3. Forcing exits when needed for analysis

This architecture provides both performance and extensive analysis capabilities.

Sources: [kvm-all.c:1862-1897]()

## Using x86 Architecture in PANDA

### Configuration Options

When running PANDA with x86 architecture, several options control the behavior:

| Option | Description |
|--------|-------------|
| `-cpu` | CPU model (core2duo, Nehalem, etc.) |
| `-enable-kvm` | Enable KVM acceleration |
| `-no-kvm` | Disable KVM (use TCG only) |
| `-m` | Memory size |
| `-smp` | Number of CPU cores |

### Architecture-Specific Callbacks

PANDA plugins can register for x86-specific callbacks including:

- Hardware-assisted paging events
- CPUID instruction execution
- MSR read/write operations
- VMCS shadow accesses (for KVM-specific analysis)

These callbacks allow for targeted analysis of x86-specific behaviors.

Sources: [include/sysemu/kvm.h:327-345]()

## Limitations and Considerations

When working with x86 architecture in PANDA, be aware of the following:

1. **KVM Limitations**: Some analysis techniques may be limited when using KVM acceleration
2. **CPU Model Differences**: Different x86 CPU models expose different features
3. **Real Mode Emulation**: Real mode has specific limitations and edge cases
4. **Hardware-Dependent Features**: Some advanced x86 features may depend on host CPU capabilities

Understanding these limitations is important for developing accurate analysis tools.

---

# Page: ARM Architecture Support

# ARM Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/intc/arm_gicv3_its_common.c](hw/intc/arm_gicv3_its_common.c)
- [include/hw/intc/arm_gicv3_its_common.h](include/hw/intc/arm_gicv3_its_common.h)

</details>



This page documents the ARM architecture emulation capabilities within PANDA. It covers how ARM processors are emulated, including CPU modes, instruction sets, memory management, and interrupt handling. For x86 architecture support, see [x86 Architecture Support](#4.1).

## Overview of ARM Support

PANDA inherits and extends QEMU's ARM processor emulation, supporting multiple ARM architecture versions from ARMv5 through ARMv8 (AArch64). This enables dynamic analysis of ARM binaries and full system emulation of ARM-based devices.

```mermaid
graph TD
    subgraph "ARM Architecture Support"
        ARMCPUEmulation["ARM CPU Emulation"]
        InstructionSets["Instruction Sets<br>ARM, Thumb, Thumb-2, A64"]
        CPUModes["CPU Modes<br>User, FIQ, IRQ, Supervisor, etc."]
        ExceptionLevels["Exception Levels<br>EL0-EL3 (ARMv8)"]
        MemoryMgmt["Memory Management<br>MMU, TLB"]
        InterruptCtrl["Interrupt Controllers<br>GIC, NVIC"]
    end

    ARMCPUEmulation --> InstructionSets
    ARMCPUEmulation --> CPUModes
    ARMCPUEmulation --> ExceptionLevels
    ARMCPUEmulation --> MemoryMgmt
    ARMCPUEmulation --> InterruptCtrl
```

Sources: No specific file sources since this is a high-level overview based on the general PANDA architecture.

## ARM CPU Models Supported

PANDA supports a range of ARM CPU models that can be selected at runtime. These models implement different architecture versions and feature sets.

| CPU Model | Architecture | Features |
|-----------|--------------|----------|
| arm926    | ARMv5TE      | Basic ARM CPU with MMU |
| arm1176   | ARMv6        | TrustZone, Thumb |
| cortex-a8 | ARMv7-A      | NEON, VFPv3, TrustZone |
| cortex-a9 | ARMv7-A      | NEON, VFPv3, SMP |
| cortex-a15| ARMv7-A      | NEON, VFPv4, Virtualization |
| cortex-a53| ARMv8-A      | AArch64, NEON, Crypto |
| cortex-a57| ARMv8-A      | AArch64, NEON, Crypto |

Sources: No specific file sources since this is a list of supported CPU models in QEMU/PANDA.

## ARM Instruction Set Architecture

ARM processors support multiple instruction sets, which are emulated through QEMU's dynamic binary translation mechanism.

```mermaid
flowchart LR
    subgraph "ARM Instruction Execution"
        ARMCode["ARM Guest Code"]
        ThumbCode["Thumb Guest Code"]
        A64Code["A64 Guest Code<br>(AArch64)"]
        
        TCGTranslation["TCG Translation Layer"]
        
        HostCode["Host Machine Code"]
        
        ARMCode --> TCGTranslation
        ThumbCode --> TCGTranslation
        A64Code --> TCGTranslation
        
        TCGTranslation --> HostCode
    end
    
    subgraph "PANDA ARM Analysis"
        BeforeBlockExec["Before Block Execute<br>Callback"]
        InstructionExec["Instruction Execute<br>Callback"]
        AfterBlockExec["After Block Execute<br>Callback"]
        
        TCGTranslation --> BeforeBlockExec
        BeforeBlockExec --> HostCode
        HostCode --> InstructionExec
        HostCode --> AfterBlockExec
    end
```

Sources: No specific file sources for this general representation of instruction emulation.

### Key Instruction Set Features

* **ARM (32-bit)**: The original 32-bit fixed-width instruction set
* **Thumb**: 16-bit compressed instruction set for improved code density
* **Thumb-2**: Extension of Thumb with 32-bit instructions for better performance
* **A64**: The 64-bit instruction set used in AArch64 mode
* **NEON**: SIMD (Single Instruction Multiple Data) extension for media and signal processing
* **VFP**: Vector Floating Point extension

## ARM CPU Modes and Exception Levels

ARM processors operate in different privilege modes, which control access to system resources.

### ARMv7 and Earlier (32-bit)

```mermaid
graph TD
    subgraph "ARM CPU Modes"
        User["User Mode<br>(Unprivileged)"]
        System["System Mode<br>(Privileged)"]
        
        subgraph "Exception Modes"
            Supervisor["Supervisor<br>(OS Kernel)"]
            IRQ["IRQ<br>(Interrupt Handling)"]
            FIQ["FIQ<br>(Fast Interrupt)"]
            Abort["Abort<br>(Memory Faults)"]
            Undefined["Undefined<br>(Illegal Instructions)"]
            Monitor["Monitor<br>(TrustZone)"]
        end
    end
    
    User -->|"SVC Instruction"| Supervisor
    User -->|"IRQ"| IRQ
    User -->|"FIQ"| FIQ
    User -->|"Memory Fault"| Abort
    User -->|"Illegal Instruction"| Undefined
    User -->|"SMC Instruction"| Monitor
```

### ARMv8 (AArch64)

```mermaid
graph TD
    subgraph "ARMv8 Exception Levels"
        EL0["EL0<br>(Applications)"]
        EL1["EL1<br>(OS Kernel)"]
        EL2["EL2<br>(Hypervisor)"]
        EL3["EL3<br>(Secure Monitor)"]
    end
    
    EL0 -->|"Exception"| EL1
    EL1 -->|"Virtualization"| EL2
    EL2 -->|"Secure Monitor Call"| EL3
```

Sources: No specific file sources for the ARM mode structure description.

## ARM Memory Management

ARM processors include Memory Management Units (MMUs) that provide virtual memory support. PANDA emulates these MMUs for accurate system behavior.

### Key MMU Features

* Virtual-to-physical address translation
* Memory access permissions
* Memory domains (in older ARM versions)
* Memory types (cacheable, bufferable, etc.)
* Translation Lookaside Buffers (TLBs)

### Memory Access Instrumentation

PANDA provides callbacks for memory access events, allowing analysis of ARM code memory behavior:

```mermaid
flowchart TD
    subgraph "Memory Access Flow"
        ARMLoad["ARM Load Instruction"]
        ARMStore["ARM Store Instruction"]
        
        MMUTranslation["MMU Translation<br>Virtual to Physical"]
        
        PhysicalMemory["Physical Memory Access"]
        
        ARMLoad --> MMUTranslation
        ARMStore --> MMUTranslation
        
        MMUTranslation -->|"Translation OK"| PhysicalMemory
        MMUTranslation -->|"Translation Fault"| DataAbort["Data Abort Exception"]
    end
    
    subgraph "PANDA Instrumentation Points"
        VirtMemCB["Virtual Memory<br>Callbacks"]
        PhysMemCB["Physical Memory<br>Callbacks"]
        
        MMUTranslation --> VirtMemCB
        PhysicalMemory --> PhysMemCB
    end
```

Sources: No specific file sources for the memory management description.

## ARM Interrupt Handling

### Generic Interrupt Controller (GIC)

ARM systems use the Generic Interrupt Controller (GIC) for managing and distributing interrupts. PANDA supports different GIC versions, including GICv3.

```mermaid
flowchart TD
    subgraph "ARM Interrupt Architecture"
        InterruptSources["Interrupt Sources<br>Peripherals, Timers, etc."]
        
        subgraph "GIC"
            Distributor["GIC Distributor<br>Interrupt Routing"]
            CPUInterface["GIC CPU Interface<br>Per-CPU Delivery"]
            ITS["Interrupt Translation<br>Service (GICv3)"]
            Redistributor["GIC Redistributor<br>(GICv3)"]
        end
        
        ARMCPU["ARM CPU Core"]
        
        InterruptSources --> Distributor
        InterruptSources --> ITS
        
        ITS --> Redistributor
        Distributor --> CPUInterface
        Redistributor --> CPUInterface
        
        CPUInterface --> ARMCPU
    end
```

### GICv3 Interrupt Translation Service (ITS)

The GICv3 architecture introduced the Interrupt Translation Service (ITS) to support message-based interrupts, particularly for PCIe Message Signaled Interrupts (MSI).

```mermaid
flowchart LR
    subgraph "GICv3 ITS Architecture"
        MSISources["MSI Sources<br>PCIe Devices"]
        
        subgraph "ITS Component"
            ITSTranslator["ITS Translator<br>DeviceID/EventID → IntID"]
            ITSCommand["ITS Command Queue<br>Command Processing"]
            ITSTables["ITS Tables<br>Device/Collection Tables"]
        end
        
        Redistributor["GIC Redistributor"]
        CPUInterface["GIC CPU Interface"]
        
        MSISources -->|"MSI Write"| ITSTranslator
        ITSTranslator -->|"Command"| ITSCommand
        ITSCommand --> ITSTables
        ITSTables -->|"Translated Interrupt"| Redistributor
        Redistributor --> CPUInterface
    end
```

Sources: [hw/intc/arm_gicv3_its_common.c]()), [include/hw/intc/arm_gicv3_its_common.h]())

## Using ARM Architecture in PANDA

To use ARM architecture in PANDA, you need to specify the appropriate CPU model and machine type when starting PANDA.

### Basic Usage

```
# Run PANDA with ARM virt machine and cortex-a15 CPU
./panda-system-arm -M virt -cpu cortex-a15 -m 1024 -kernel zImage -initrd rootfs.cpio -append "console=ttyAMA0"
```

### Recording and Analysis

```
# Record ARM execution
./panda-system-arm -M virt -cpu cortex-a15 -m 1024 -kernel zImage -initrd rootfs.cpio -append "console=ttyAMA0" -record arm_record

# Replay with analysis plugin
./panda-system-arm -replay arm_record -panda 'callstack_instr;my_analysis_plugin'
```

### ARM-Specific Callbacks

PANDA provides several callback types that are particularly useful for ARM analysis:

| Callback Type | Description |
|---------------|-------------|
| `PANDA_CB_INSN_TRANSLATE` | Triggered during instruction translation |
| `PANDA_CB_INSN_EXEC` | Triggered for each instruction execution |
| `PANDA_CB_VIRT_MEM_*` | Virtual memory read/write operations |
| `PANDA_CB_PHYS_MEM_*` | Physical memory read/write operations |
| `PANDA_CB_CPU_RESTORE_STATE` | When CPU state is restored after exception |

Sources: No specific file sources for the usage examples.

## ARM Architecture Versions

PANDA supports different ARM architecture versions through its CPU models.

| Architecture | Key Features | Support Level |
|--------------|--------------|--------------|
| ARMv5        | Basic 32-bit ARM, Thumb, DSP extensions | Full |
| ARMv6        | Unaligned access, SIMD instructions | Full |
| ARMv7-A      | NEON, Virtualization, Multiprocessing | Full |
| ARMv8-A      | AArch64 (64-bit execution state), Enhanced NEON | Full |

Sources: No specific file sources for the architecture versions table.

---

# Page: Block Device Subsystem

# Block Device Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block.c](block.c)
- [block/backup.c](block/backup.c)
- [block/block-backend.c](block/block-backend.c)
- [block/commit.c](block/commit.c)
- [block/curl.c](block/curl.c)
- [block/gluster.c](block/gluster.c)
- [block/io.c](block/io.c)
- [block/iscsi.c](block/iscsi.c)
- [block/linux-aio.c](block/linux-aio.c)
- [block/mirror.c](block/mirror.c)
- [block/nfs.c](block/nfs.c)
- [block/rbd.c](block/rbd.c)
- [block/ssh.c](block/ssh.c)
- [block/stream.c](block/stream.c)
- [block/win32-aio.c](block/win32-aio.c)
- [blockjob.c](blockjob.c)
- [include/block/block.h](include/block/block.h)
- [include/block/block_int.h](include/block/block_int.h)
- [include/block/blockjob.h](include/block/blockjob.h)
- [include/block/blockjob_int.h](include/block/blockjob_int.h)
- [include/sysemu/block-backend.h](include/sysemu/block-backend.h)
- [tests/test-blockjob-txn.c](tests/test-blockjob-txn.c)
- [tests/test-blockjob.c](tests/test-blockjob.c)

</details>



The QEMU/PANDA Block Device Subsystem provides the infrastructure for accessing, managing, and manipulating block storage such as disk images and other storage media. This subsystem enables the emulation of disk devices by handling various storage formats (like qcow2, raw), access protocols (like file, iSCSI, RBD), and supporting operations such as reading, writing, snapshot management, and more complex operations like backup and mirroring.

For information on specific block device formats, see [Block Device Formats](#5.1).

## Architecture Overview

The block subsystem is organized in a layered architecture:

```mermaid
graph TD
    subgraph "User Interface"
        DeviceModel["Device Model"]
    end
    
    subgraph "Management Interface"
        BlockBackend["BlockBackend (blk_*)"]
    end
    
    subgraph "Storage Abstraction"
        BlockDriverState["BlockDriverState (bdrv_*)"]
    end
    
    subgraph "Drivers"
        FormatDriver["Format Driver (qcow2, raw, etc.)"]
        ProtocolDriver["Protocol Driver (file, iscsi, etc.)"]
    end
    
    subgraph "Physical Storage"
        Storage["Storage (files, network, etc.)"]
    end
    
    DeviceModel --> BlockBackend
    BlockBackend --> BlockDriverState
    BlockDriverState --> FormatDriver
    FormatDriver --> ProtocolDriver
    ProtocolDriver --> Storage
```

Sources: [block/block_int.h:511-881](), [sysemu/block-backend.h:31-93](), [block/block-backend.c:31-71]()

The key components are:

1. **BlockBackend (BLK)**: High-level interface used by device models and block jobs
2. **BlockDriverState (BDS)**: Core structure representing a block device node
3. **BlockDriver**: Implementation of specific formats and protocols
4. **Block Jobs**: Long-running operations like backup, streaming, mirroring

## Block Device Node Hierarchy

Block devices form a tree-like structure with parent-child relationships:

```mermaid
graph TD
    VM["Virtual Machine"] --> |"reads/writes"| QCow2["qcow2 Image (format)"]
    QCow2 --> |"reads/writes"| File["File (protocol)"]
    QCow2 --> |"reads"| BackingQCow2["Backing qcow2 (format)"]
    BackingQCow2 --> |"reads/writes"| BackingFile["Backing File (protocol)"]
```

Sources: [block/block_int.h:511-881](), [block/block.c:70-88]()

This example demonstrates:
- A VM using a qcow2 image
- The qcow2 image stored in a file
- The qcow2 image having a backing file (another qcow2 image)
- The backing image stored in another file

## Core Data Structures

### BlockDriverState

The `BlockDriverState` (BDS) is the central structure representing a node in the block device tree:

```mermaid
graph TD
    BDS["BlockDriverState (bs)"] --> Driver["BlockDriver (drv)"]
    BDS --> FileChild["file (BdrvChild)"]
    BDS --> BackingChild["backing (BdrvChild)"]
    BDS --> Children["children (list)"]
    BDS --> Parents["parents (list)"]
    BDS --> Options["options (QDict)"]
    BDS --> OpenFlags["open_flags"]
    BDS --> TotalSectors["total_sectors"]
```

Sources: [block/block_int.h:511-881](), [block/block.c:61-245]()

Important fields include:
- `drv`: Pointer to the block driver implementation
- `file`/`backing`: Child nodes in the hierarchy
- `children`/`parents`: Lists of child/parent relationships
- `options`: Configuration options for the node
- `open_flags`: Flags indicating how the node was opened
- `total_sectors`: Size of the device in sectors

### BlockBackend

The `BlockBackend` provides a higher-level interface used by device models:

```mermaid
graph TD
    BB["BlockBackend (blk)"] --> Root["root (BdrvChild)"]
    BB --> DevModel["dev (Device Model)"]
    BB --> DevOps["dev_ops (BlockDevOps)"]
    BB --> Stats["stats (BlockAcctStats)"]
    BB --> ErrorPolicy["on_read/write_error"]
    BB --> Perm["perm/shared_perm"]
```

Sources: [sysemu/block-backend.h:31-93](), [block/block-backend.c:31-71]()

Key aspects:
- `root`: Connection to the top BlockDriverState
- `dev`: The device model using this backend
- `dev_ops`: Callbacks for the device model
- `stats`: I/O statistics
- `on_read_error`/`on_write_error`: Error handling policies
- `perm`/`shared_perm`: Permissions and shareable permissions

### BdrvChild

The `BdrvChild` structure represents parent-child relationships between BDSes:

```mermaid
graph TD
    BdrvChild["BdrvChild"] --> BS["bs (BlockDriverState)"]
    BdrvChild --> Name["name"]
    BdrvChild --> Role["role (BdrvChildRole)"]
    BdrvChild --> Perm["perm (permissions)"]
    BdrvChild --> SharedPerm["shared_perm"]
```

Sources: [block/block_int.h:484-503](), [block/block.c:710-830]()

This structure handles:
- Reference to the child BDS
- Name and role of the relationship
- Permissions requested from the child
- Permissions that can be shared with others

## Block Drivers

Block drivers implement the actual I/O operations and are divided into two main categories:

```mermaid
graph TD
    BlockDriver["BlockDriver"] --> FormatOps["Format Operations"]
    BlockDriver --> ProtocolOps["Protocol Operations"]
    
    FormatOps --> BDRVOpen["bdrv_open"]
    FormatOps --> BDRVClose["bdrv_close"]
    FormatOps --> BDRVReadWrite["bdrv_co_readv/writev"]
    
    ProtocolOps --> BDRVFileOpen["bdrv_file_open"]
    ProtocolOps --> BDRVPRead["bdrv_co_preadv"]
    ProtocolOps --> BDRVPWrite["bdrv_co_pwritev"]
```

Sources: [block/block_int.h:85-376](), [block/block.c:222-279]()

The `BlockDriver` structure contains function pointers for operations like:
- Opening and closing devices
- Reading and writing data
- Getting device information
- Handling snapshots
- Format-specific operations

### Protocol Drivers

Protocol drivers handle access to different storage backends:

| Protocol | Description | Source |
|----------|-------------|--------|
| **file** | Local file access | [block/block.c:510-556]() |
| **iscsi** | iSCSI target access | [block/iscsi.c:52-91]() |
| **rbd** | Ceph/RADOS Block Device | [block/rbd.c:93-99]() |
| **nfs** | Network File System | [block/nfs.c:93-104]() |
| **gluster** | GlusterFS | [block/gluster.c:51-57]() |
| **ssh** | Secure Shell | [block/ssh.c:29-60]() |
| **curl** | HTTP/HTTPS/FTP | [block/curl.c:95-143]() |

### Format Drivers

Format drivers handle different disk image formats:

| Format | Description |
|--------|-------------|
| **raw** | Raw disk image |
| **qcow2** | QEMU Copy-On-Write version 2 |
| **vmdk** | VMware disk image |
| **vdi** | VirtualBox disk image |

Sources: [block/block_int.h:85-376](), [block/block.c:222-279]()

## I/O Operations

The flow of an I/O operation through the layers:

```mermaid
sequenceDiagram
    participant Device as "Device Model"
    participant Backend as "BlockBackend"
    participant BDS as "BlockDriverState"
    participant Format as "Format Driver"
    participant Protocol as "Protocol Driver"
    
    Device->>Backend: blk_pread/blk_pwrite
    Backend->>BDS: bdrv_pread/bdrv_pwrite
    Note over BDS: Request tracking
    BDS->>Format: Format Driver read/write
    Format->>Protocol: Protocol Driver read/write
    Protocol-->>Format: Result
    Format-->>BDS: Result
    BDS-->>Backend: Result
    Backend-->>Device: Result
```

Sources: [block/io.c:385-565](), [block/block-backend.c:680-858]()

The I/O path includes:
1. Request from device model to BlockBackend
2. BlockBackend to BlockDriverState
3. Request tracking and handling in BDS
4. Format driver processing
5. Protocol driver accessing storage
6. Results propagating back up the chain

### Coroutine I/O Functions

The primary I/O functions are implemented using coroutines for asynchronous operation:

| Function | Description |
|----------|-------------|
| `bdrv_co_preadv` | Read data from a position |
| `bdrv_co_pwritev` | Write data to a position |
| `bdrv_co_pwrite_zeroes` | Efficiently write zeros |
| `bdrv_co_pdiscard` | Discard/trim regions |

Sources: [block/io.c:280-423]()

## Block Jobs

Block jobs are long-running operations on block devices:

```mermaid
graph TD
    subgraph "Block Job Base"
        BlockJob["BlockJob"]
    end
    
    subgraph "Block Job Types"
        Backup["Backup"]
        Stream["Stream"]
        Commit["Commit"]
        Mirror["Mirror"]
    end
    
    BlockJob --> Backup
    BlockJob --> Stream
    BlockJob --> Commit
    BlockJob --> Mirror
    
    Backup --> |"copies data"| Target["Target Device"]
    Stream --> |"flattens image chain"| TopImage["Top Image"]
    Commit --> |"pushes changes to backing"| BackingFile["Backing File"]
    Mirror --> |"syncs to"| MirrorTarget["Mirror Target"]
```

Sources: [blockjob.c:44-54](), [block/backup.c:32-77](), [block/stream.c:34-41](), [block/commit.c:36-47](), [block/mirror.c:38-77]()

Each job type serves a specific purpose:
1. **Backup**: Copy data from source to target device
2. **Stream**: Pull data from backing files into the top image
3. **Commit**: Push data from top image into a backing file
4. **Mirror**: Create a synchronized copy of a device

Jobs run asynchronously using coroutines and can be monitored, paused, and cancelled through a common API.

## Special Block Operations

### Read/Write with Copy-on-Read

Copy-on-read is a feature that copies data from backing files to the active layer when reading:

```c
bs->copy_on_read++;  // Enable copy-on-read
bs->copy_on_read--;  // Disable copy-on-read
```

Sources: [block/io.c:130-139]()

### Discard/TRIM

Discard operations inform the storage that blocks are no longer in use:

```c
bdrv_co_pdiscard(bs, offset, count);
```

Sources: [block/io.c:416-418](), [block/block-backend.c:937-966]()

### Zero Write

Zero write operations efficiently write zeros to a range of blocks:

```c
bdrv_co_pwrite_zeroes(bs, offset, count, flags);
```

Sources: [block/io.c:413-415](), [block/block-backend.c:909-934]()

## Error Handling

The block subsystem provides sophisticated error handling through error policies:

| Policy | Description |
|--------|-------------|
| **stop** | Stop the VM on error |
| **report** | Report the error to the guest |
| **ignore** | Ignore the error |
| **enospc** | Special handling for no space errors |

Sources: [block/block-backend.c:1116-1158](), [block/iscsi.c:210-252]()

Error policies can be set per-device:

```c
blk->on_read_error = BLOCKDEV_ON_ERROR_STOP;
blk->on_write_error = BLOCKDEV_ON_ERROR_ENOSPC;
```

## Block Device Creation and Management

Block devices can be created and managed through various interfaces:

### Opening a Device

```c
BlockBackend *blk = blk_new_open(filename, reference, options, flags, errp);
BlockDriverState *bs = bdrv_open(filename, reference, options, flags, errp);
```

Sources: [block/block.c:256-395](), [block/block-backend.c:156-226]()

### Creating a New Image

```c
int bdrv_create(BlockDriver *drv, const char* filename, QemuOpts *opts, Error **errp);
int bdrv_create_file(const char *filename, QemuOpts *opts, Error **errp);
```

Sources: [block/block.c:331-395]()

### Permission Management

Block nodes have a permission system that controls access:

```mermaid
graph TD
    Perm["Permissions (BLK_PERM_*)"] --> Read["CONSISTENT_READ"]
    Perm --> Write["WRITE"]
    Perm --> Resize["RESIZE"]
    Perm --> GraphMod["GRAPH_MOD"]
```

Sources: [block/block.h:192-225]()

## Asynchronous I/O

The block subsystem supports asynchronous I/O through:

### Coroutines

Coroutines provide cooperative multitasking for asynchronous operations:

```c
coroutine_fn bdrv_co_preadv(BdrvChild *child, int64_t offset, int64_t bytes, QEMUIOVector *qiov, BdrvRequestFlags flags);
```

Sources: [block/io.c:137-219]()

### AioContext

AioContext provides an event loop for asynchronous operations:

```c
AioContext *bdrv_get_aio_context(BlockDriverState *bs);
void bdrv_set_aio_context(BlockDriverState *bs, AioContext *new_context);
```

Sources: [block/io.c:562-578]()

### BlockAIOCB

Callbacks for I/O completion:

```c
BlockAIOCB *bdrv_aio_readv(BdrvChild *child, int64_t sector_num, QEMUIOVector *iov, int nb_sectors, BlockCompletionFunc *cb, void *opaque);
```

Sources: [block/linux-aio.c:31-47](), [block/win32-aio.c:16-47]()

## Conclusion

The Block Device Subsystem is a central component of QEMU/PANDA, providing a flexible and powerful framework for handling storage. It supports various formats and protocols, offers sophisticated error handling, and enables complex operations through block jobs. Understanding this subsystem is crucial for working with storage in QEMU/PANDA.

Sources: [block/block_int.h](), [block/block.h](), [block/block.c](), [block/io.c](), [sysemu/block-backend.h](), [block/block-backend.c]()

---

# Page: Block Device Formats

# Block Device Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block/parallels.c](block/parallels.c)
- [block/qcow.c](block/qcow.c)
- [block/qcow2-cache.c](block/qcow2-cache.c)
- [block/qcow2-cluster.c](block/qcow2-cluster.c)
- [block/qcow2-refcount.c](block/qcow2-refcount.c)
- [block/qcow2-snapshot.c](block/qcow2-snapshot.c)
- [block/qcow2.c](block/qcow2.c)
- [block/qcow2.h](block/qcow2.h)
- [block/qed-check.c](block/qed-check.c)
- [block/qed-cluster.c](block/qed-cluster.c)
- [block/qed-table.c](block/qed-table.c)
- [block/qed.c](block/qed.c)
- [block/qed.h](block/qed.h)
- [block/sheepdog.c](block/sheepdog.c)
- [block/vdi.c](block/vdi.c)
- [block/vhdx-endian.c](block/vhdx-endian.c)
- [block/vhdx-log.c](block/vhdx-log.c)
- [block/vhdx.c](block/vhdx.c)
- [block/vhdx.h](block/vhdx.h)
- [block/vmdk.c](block/vmdk.c)
- [block/vpc.c](block/vpc.c)
- [block/vvfat.c](block/vvfat.c)

</details>



## Introduction
Block device formats in QEMU/PANDA define how virtual disk image data is structured, stored, and managed. Each format has specific characteristics, features, and trade-offs. This document provides an overview of the major virtual disk formats supported by QEMU, exploring their structure, capabilities, and implementation details.

## Overview of Supported Formats

QEMU supports several block device formats, each with its own strengths and use cases:

| Format | Description | Key Features |
|--------|-------------|--------------|
| **QCOW2** | QEMU Copy-On-Write version 2, QEMU's native format | Snapshots, compression, encryption, backing files |
| **VMDK** | VMware's Virtual Machine Disk format | Compatibility with VMware products, multiple variants |
| **VHD/VHDX** | Microsoft's Virtual Hard Disk formats | Used by Hyper-V and Virtual PC |
| **VDI** | VirtualBox Disk Image format | Used by Oracle VirtualBox |
| **QED** | QEMU Enhanced Disk format | Simpler design than QCOW2 with focus on resilience |
| **Parallels** | Format used by Parallels virtualization | Sparse allocation, snapshots |
| **Raw** | Simple sector-by-sector copy of a disk | Best performance, limited features |

## Common Concepts Across Formats

### Sparse Allocation
Most disk image formats support sparse allocation, where only blocks containing actual data consume physical storage. This allows virtual disks to appear larger than their actual size on the host filesystem.

### Copy-On-Write
Many formats utilize copy-on-write (COW) mechanisms where modifications to existing data write to new blocks rather than overwriting existing ones. This is crucial for implementing snapshots and backing files efficiently.

### Backing Files
A backing file is a read-only base image that another image can reference. The active image only stores the differences from the backing file, saving space and enabling image layering.

### Snapshots
Snapshots preserve a disk's state at a specific point in time. Internal snapshots are stored within the image file itself, while external snapshots are separate files that reference the base image.

## QCOW2 Format

### Structure Overview

The QCOW2 format uses a sophisticated metadata structure to track disk contents:

```mermaid
graph TD
    Header["Header (512 bytes)"]
    L1Table["L1 Table - maps virtual address regions to L2 tables"]
    L2Tables["L2 Tables - map virtual addresses to data clusters"]
    RefcountTable["Refcount Table - tracks block usage"]
    RefcountBlocks["Refcount Blocks"]
    DataClusters["Data Clusters - contain actual disk content"]
    SnapshotTable["Snapshot Table"]

    Header --> L1Table
    Header --> RefcountTable
    Header --> SnapshotTable
    L1Table --> L2Tables
    L2Tables --> DataClusters
    RefcountTable --> RefcountBlocks
    RefcountBlocks -.-> DataClusters
```

### Header Structure

The QCOW2 header contains metadata about the disk image format and layout:

```mermaid
classDiagram
    class QCowHeader {
        uint32_t magic
        uint32_t version
        uint64_t backing_file_offset
        uint32_t backing_file_size
        uint32_t cluster_bits
        uint64_t size
        uint32_t crypt_method
        uint32_t l1_size
        uint64_t l1_table_offset
        uint64_t refcount_table_offset
        uint32_t refcount_table_clusters
        uint32_t nb_snapshots
        uint64_t snapshots_offset
        uint64_t incompatible_features
        uint64_t compatible_features
        uint64_t autoclear_features
        uint32_t refcount_order
        uint32_t header_length
    }
```

### Addressing and Data Access

QCOW2 uses a two-level table structure to map virtual disk addresses to physical file offsets:

1. The L1 table contains pointers to L2 tables
2. L2 tables contain pointers to data clusters

To read or write data:
1. Extract the L1 index from the virtual address using `(offset >> (cluster_bits + l2_bits))`
2. Look up the L2 table offset in the L1 table
3. Extract the L2 index using `(offset >> cluster_bits) & (l2_size - 1)`
4. Look up the cluster offset in the L2 table
5. Access data at the cluster offset plus the intra-cluster offset

### Reference Counting

QCOW2 maintains reference counts for each cluster to support features like snapshots and copy-on-write operations. The reference counting system consists of:

1. A refcount table that points to refcount blocks
2. Refcount blocks that contain actual reference counts for clusters

When a cluster's reference count drops to zero, it can be reused.

### Features and Capabilities

- **Lazy refcounts**: Improves performance by delaying refcount updates (compatible feature)
- **Corruption resistance**: Tracks corrupted state to prevent further damage (incompatible feature)
- **Snapshots**: Internal snapshots stored within the image file
- **Compression**: Supports transparent zlib compression of data clusters
- **Encryption**: AES encryption for data security

Sources: [block/qcow2.c:1-1036](), [block/qcow2.h:1-100](), [block/qcow2-cluster.c:1-200](), [block/qcow2-refcount.c:1-100]()

## VMDK Format

### Structure Overview

VMware's VMDK format comes in several variants with different storage characteristics:

```mermaid
graph TD
    Header["Header (VMDK3 or VMDK4)"]
    DescriptorFile["Descriptor File (metadata, optional)"]
    GrainDir["Grain Directory (L1)"]
    GrainTables["Grain Tables (L2)"]
    Grains["Data Grains"]

    Header --> DescriptorFile
    Header --> GrainDir
    GrainDir --> GrainTables
    GrainTables --> Grains
```

### Format Variants

VMDK supports several disk types:
- **Monolithic Sparse**: Single file with sparse allocation
- **Monolithic Flat**: Single file with all space preallocated
- **Split Sparse**: Multiple 2GB sparse files
- **Split Flat**: Multiple 2GB flat files
- **Streaming Optimized**: Compressed format for distribution

### Header Structures

VMDK uses different headers depending on the format version:

```mermaid
classDiagram
    class VMDK3Header {
        uint32_t version
        uint32_t flags
        uint32_t disk_sectors
        uint32_t granularity
        uint32_t l1dir_offset
        uint32_t l1dir_size
        uint32_t file_sectors
        uint32_t cylinders
        uint32_t heads
        uint32_t sectors_per_track
    }
    
    class VMDK4Header {
        uint32_t version
        uint32_t flags
        uint64_t capacity
        uint64_t granularity
        uint64_t desc_offset
        uint64_t desc_size
        uint32_t num_gtes_per_gt
        uint64_t rgd_offset
        uint64_t gd_offset
        uint64_t grain_offset
        uint16_t compressAlgorithm
    }
```

### Internal Structure

VMDK uses a two-level table system similar to QCOW2:
- The **Grain Directory** (L1 table) points to grain tables
- **Grain Tables** (L2 tables) point to actual data grains
- **Data Grains** (typically 64KB) contain the disk content

Sources: [block/vmdk.c:1-200](), [block/vmdk.c:500-800]()

## VHD Format

### Structure Overview

Microsoft's VHD format has a simpler structure than QCOW2 or VMDK:

```mermaid
graph TD
    Footer["Footer (at end of file)"]
    DynamicHeader["Dynamic Disk Header (for dynamic disks)"]
    BAT["Block Allocation Table"]
    Blocks["Data Blocks with Sector Bitmaps"]

    Footer --> DynamicHeader
    DynamicHeader --> BAT
    BAT --> Blocks
```

### Header Structure

```mermaid
classDiagram
    class VHDFooter {
        char creator[8]
        uint32_t features
        uint32_t version
        uint64_t data_offset
        uint32_t timestamp
        uint64_t original_size
        uint64_t current_size
        uint16_t cylinders
        uint8_t heads
        uint8_t sectors_per_track
        uint32_t type
        QemuUUID uuid
    }
```

### Disk Types

VHD supports three primary disk types:
- **Fixed**: All space preallocated
- **Dynamic**: Space allocated on demand
- **Differencing**: Changes tracked relative to a parent disk

### Data Organization

In dynamic and differencing disks:
1. The Block Allocation Table (BAT) contains the sector offsets of data blocks
2. Each data block begins with a bitmap indicating which sectors in the block contain data
3. Data is stored in fixed-size blocks (typically 2MB)

Sources: [block/vpc.c:1-200](), [block/vpc.c:400-600]()

## VHDX Format

VHDX is Microsoft's newer virtual disk format, designed to overcome VHD limitations.

### Structure Overview

```mermaid
graph TD
    FileID["File Identifier (64KB)"]
    Headers["Headers (Primary and Backup, 64KB each)"]
    RegionTable["Region Table (64KB)"]
    Metadata["Metadata Region"]
    BAT["BAT Region"]
    LogRegion["Log Region"]
    DataBlocks["Data Blocks"]

    FileID --> Headers
    Headers --> RegionTable
    RegionTable --> Metadata
    RegionTable --> BAT
    RegionTable --> LogRegion
    BAT --> DataBlocks
```

### Key Features

- Support for virtual disks up to 64TB
- Improved performance with large sector size support
- Better resilience against corruption with journaling
- Larger block sizes for dealing with large data files
- Explicit block state tracking for zero, unmapped, and data blocks

### Data Resilience

VHDX includes several features to enhance resilience:
- Redundant headers
- Metadata checksum validation
- Log entries for crash-consistent updates
- Support for live resizing

Sources: [block/vhdx.c:1-200](), [block/vhdx.h:1-100](), [block/vhdx-log.c:1-100]()

## VDI Format

VirtualBox Disk Image (VDI) format is the native format of Oracle VirtualBox.

### Structure Overview

```mermaid
graph TD
    Header["Header with disk information"]
    BlockMap["Block Map Array"]
    DataBlocks["Data Blocks"]

    Header --> BlockMap
    BlockMap --> DataBlocks
```

### Key Features

- Supports dynamic (sparse) and fixed (preallocated) allocation
- Relatively simple format with straightforward mapping
- Block-based allocation similar to VHD
- No native compression or encryption

Sources: [block/vdi.c:1-200]()

## QED Format

QEMU Enhanced Disk (QED) was designed as a simpler alternative to QCOW2.

### Structure Overview

```mermaid
graph TD
    Header["Header"]
    L1Table["L1 Table"]
    L2Tables["L2 Tables"]
    DataClusters["Data Clusters"]

    Header --> L1Table
    L1Table --> L2Tables
    L2Tables --> DataClusters
```

### Key Features

- Simplified design compared to QCOW2
- Better resilience against corruption
- Support for backing files
- No built-in encryption or compression
- Two-level addressing similar to QCOW2 but with simpler metadata

Sources: [block/qed.c:1-200](), [block/qed.h:1-100]()

## Performance and Use Case Considerations

### Performance Characteristics

| Format | Random I/O | Sequential I/O | Features | Space Efficiency |
|--------|------------|----------------|----------|------------------|
| Raw    | Excellent  | Excellent      | Limited  | Poor (unless filesystem sparse) |
| QCOW2  | Good       | Good           | Excellent| Excellent        |
| VMDK   | Good       | Good           | Very Good| Very Good        |
| VHD    | Good       | Good           | Good     | Good             |
| VHDX   | Very Good  | Very Good      | Very Good| Very Good        |
| QED    | Very Good  | Good           | Basic    | Good             |

### Use Case Recommendations

- **Development/Testing**: QCOW2 (best feature set for snapshots, flexible image management)
- **Production**: Raw (best performance) or QCOW2 with tuned options
- **VMware Integration**: VMDK
- **Hyper-V Integration**: VHD/VHDX
- **VirtualBox Integration**: VDI
- **Large Disks (>2TB)**: VHDX or QCOW2
- **Nested Virtualization**: Format matching the host virtualization platform

Sources: [block/qcow2.c:800-1000](), [block/vmdk.c:900-1000](), [block/vpc.c:700-800]()

## Common Implementation Patterns

When implementing block device format support, QEMU follows these common patterns:

```mermaid
graph TD
    Probe["Format Probe - detect signature"]
    Open["Open - initialize state and read header"]
    ReadWrite["Read/Write Operations - address translation"]
    Flush["Flush - ensure data is on disk"]
    Close["Close - cleanup resources"]
    
    Probe --> Open
    Open --> ReadWrite
    ReadWrite --> Flush
    Flush --> Close
```

Most format implementations include:
1. A probe function to identify the format from a signature
2. An open function to initialize state and read metadata
3. Read/write functions that handle address translation
4. Cache management for performance
5. Snapshot and backing file handling if supported

Sources: [block/qcow2.c:67-100](), [block/vmdk.c:154-208](), [block/vpc.c:180-208]()

---

# Page: Machine Models

# Machine Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/core/machine.c](hw/core/machine.c)
- [hw/i386/pc.c](hw/i386/pc.c)
- [hw/i386/pc_piix.c](hw/i386/pc_piix.c)
- [hw/i386/pc_q35.c](hw/i386/pc_q35.c)
- [hw/intc/xics.c](hw/intc/xics.c)
- [hw/intc/xics_kvm.c](hw/intc/xics_kvm.c)
- [hw/intc/xics_spapr.c](hw/intc/xics_spapr.c)
- [hw/mem/pc-dimm.c](hw/mem/pc-dimm.c)
- [hw/pci-host/pam.c](hw/pci-host/pam.c)
- [hw/pci-host/piix.c](hw/pci-host/piix.c)
- [hw/pci-host/q35.c](hw/pci-host/q35.c)
- [hw/pci/pcie_host.c](hw/pci/pcie_host.c)
- [hw/ppc/spapr.c](hw/ppc/spapr.c)
- [hw/ppc/spapr_cpu_core.c](hw/ppc/spapr_cpu_core.c)
- [hw/ppc/spapr_events.c](hw/ppc/spapr_events.c)
- [hw/ppc/spapr_hcall.c](hw/ppc/spapr_hcall.c)
- [hw/ppc/spapr_iommu.c](hw/ppc/spapr_iommu.c)
- [hw/ppc/spapr_pci.c](hw/ppc/spapr_pci.c)
- [hw/ppc/spapr_pci_vfio.c](hw/ppc/spapr_pci_vfio.c)
- [hw/ppc/spapr_rtas.c](hw/ppc/spapr_rtas.c)
- [hw/ppc/spapr_vio.c](hw/ppc/spapr_vio.c)
- [include/hw/boards.h](include/hw/boards.h)
- [include/hw/i386/pc.h](include/hw/i386/pc.h)
- [include/hw/mem/pc-dimm.h](include/hw/mem/pc-dimm.h)
- [include/hw/pci-host/pam.h](include/hw/pci-host/pam.h)
- [include/hw/pci-host/q35.h](include/hw/pci-host/q35.h)
- [include/hw/pci-host/spapr.h](include/hw/pci-host/spapr.h)
- [include/hw/pci/pcie_host.h](include/hw/pci/pcie_host.h)
- [include/hw/ppc/spapr.h](include/hw/ppc/spapr.h)
- [include/hw/ppc/spapr_cpu_core.h](include/hw/ppc/spapr_cpu_core.h)
- [include/hw/ppc/spapr_vio.h](include/hw/ppc/spapr_vio.h)
- [include/hw/ppc/xics.h](include/hw/ppc/xics.h)
- [include/sysemu/numa.h](include/sysemu/numa.h)
- [numa.c](numa.c)
- [stubs/qmp_pc_dimm_device_list.c](stubs/qmp_pc_dimm_device_list.c)

</details>



## Introduction and Purpose

This page documents the machine models in QEMU/PANDA, explaining their architecture, configuration, and relationship to the greater emulation system. Machine models provide complete hardware system emulation, defining the virtual hardware architecture presented to guest operating systems. For information about specific CPU models, see [CPU Emulation](#4).

## Overview of Machine Models

Machine models in QEMU/PANDA represent complete virtual computer systems with various components such as CPUs, memory, buses, and peripherals. Each machine model is implemented as a class derived from `MachineClass` with a corresponding runtime state structure.

### Machine Class Hierarchy

```mermaid
classDiagram
    ObjectClass <|-- MachineClass
    MachineClass <|-- PCMachineClass
    MachineClass <|-- sPAPRMachineClass
    
    class MachineClass {
        +char* family
        +char* name
        +char* desc
        +void init(MachineState*)
        +void reset()
        +int max_cpus
        +ram_addr_t default_ram_size
    }
    
    class PCMachineClass {
        +bool pci_enabled
        +bool kvmclock_enabled
        +unsigned acpi_data_size
        +bool gigabyte_align
    }
    
    class sPAPRMachineClass {
        +bool dr_lmb_enabled
        +bool use_ohci_by_default
        +char* tcg_default_cpu
    }
```

Sources: [include/hw/boards.h:99-154](). [include/hw/i386/pc.h:117-154](). [include/hw/ppc/spapr.h:23-48]().

### Machine State Structure

```mermaid
classDiagram
    Object <|-- MachineState
    MachineState <|-- PCMachineState
    MachineState <|-- sPAPRMachineState
    
    class MachineState {
        +char* accel
        +ram_addr_t ram_size
        +ram_addr_t maxram_size
        +char* kernel_filename
        +char* kernel_cmdline
        +char* initrd_filename
        +char* cpu_model
        +CPUArchIdList* possible_cpus
    }
    
    class PCMachineState {
        +MemoryHotplugState hotplug_memory
        +HotplugHandler* acpi_dev
        +ram_addr_t below_4g_mem_size
        +ram_addr_t above_4g_mem_size
        +PCIBus* bus
    }
    
    class sPAPRMachineState {
        +VIOsPAPRBus* vio_bus
        +uint32_t htab_shift
        +hwaddr rma_size
        +MemoryHotplugState hotplug_memory
        +uint32_t nr_servers
        +ICPState* icps
    }
```

Sources: [include/hw/boards.h:149-189](). [include/hw/i386/pc.h:41-85](). [include/hw/ppc/spapr.h:50-100]().

## Supported Machine Types

QEMU/PANDA supports several machine architectures, each implementing hardware specific to a particular platform.

### PC-based Machines

PC machines emulate standard x86 PC hardware platforms. There are two main variations:

1. **i440FX-based PC** (`pc-i440fx-*`): Classic PC architecture with i440FX northbridge and PIIX southbridge
2. **Q35-based PC** (`pc-q35-*`): Modern PC with Q35 MCH (Memory Controller Hub) and ICH9 southbridge

```mermaid
graph TD
    subgraph "PC Machine Architecture"
        PCMachine["PC Machine State"]
        CPUs["x86 CPUs"]
        MemCtrl["Memory Controller (i440FX/Q35)"]
        PCI["PCI Bus"]
        ISA["ISA Bus"]
        
        PCMachine --> CPUs
        PCMachine --> MemCtrl
        MemCtrl --> PCI
        PCI --> ISA
        
        PCI --> PCI_Devices["PCI Devices:
        - VGA
        - Network
        - Storage
        - etc."]
        
        ISA --> ISA_Devices["ISA Devices:
        - Serial
        - Parallel
        - RTC
        - etc."]
    end
```

Sources: [hw/i386/pc_piix.c:65-303](). [hw/i386/pc_q35.c:55-277]().

### PowerPC pSeries (sPAPR)

The sPAPR machine emulates IBM POWER hardware running logical partitions (LPARs) based on the sPAPR (Simplified PAPR) specification.

```mermaid
graph TD
    subgraph "sPAPR Machine Architecture"
        sPAPR["sPAPR Machine State"]
        PowerCPUs["PowerPC CPUs"]
        XICS["XICS Interrupt Controller"]
        VIO["VIO Bus (Virtual I/O)"]
        
        sPAPR --> PowerCPUs
        sPAPR --> XICS
        sPAPR --> VIO
        
        sPAPR --> PHBs["PCI Host Bridges (PHBs)"]
        PHBs --> PCIBus["PCI Buses"]
        PCIBus --> PCIDevs["PCI Devices"]
        
        VIO --> VIODevs["VIO Devices:
        - Storage
        - Network
        - Serial"]
    end
```

Sources: [hw/ppc/spapr.c:927-1049](). [hw/ppc/spapr_pci.c:75-143]().

## Machine Model Initialization

When QEMU starts, it selects, creates, and initializes a machine based on user configuration. The initialization process involves setting up all components needed for the emulated machine.

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Main as "main()"
    participant MC as "MachineClass"
    participant MS as "MachineState"
    participant CPU as "CPU Initialization"
    participant Mem as "Memory Setup"
    participant Dev as "Device Creation"
    
    CLI->>Main: Parse options
    Main->>MC: Select machine type
    Main->>MS: Create machine instance
    MS->>CPU: Initialize CPUs
    Note over CPU: Create and configure CPUs
    MS->>Mem: Configure memory regions
    Note over Mem: Set up RAM, ROM, MMIO
    MS->>Dev: Create and connect devices
    Note over Dev: PCI/ISA buses, controllers, etc.
    Dev->>MS: Devices initialized
    MS->>Main: Machine ready
```

Sources: [hw/i386/pc_piix.c:65-303](). [hw/ppc/spapr.c:927-1049]().

### PC Machine Initialization 

PC machines initialize in a specific sequence:

1. Memory allocation and segmentation (below/above 4G)
2. CPU initialization
3. PCI host bridge setup (i440FX or Q35)
4. ISA bus creation
5. Interrupt controller initialization
6. Basic PC devices (PIT, RTC, etc.)
7. Storage controller setup (IDE/SATA)
8. Other devices (network, etc.)

Sources: [hw/i386/pc_piix.c:65-303](). [hw/i386/pc.c:436-498]().

### sPAPR Machine Initialization

sPAPR machines follow a different initialization path:

1. Real-mode area (RMA) setup
2. CPU initialization
3. XICS interrupt controller setup
4. Device tree creation
5. Virtual I/O bus setup
6. PCI host bridges (PHBs) creation
7. RTAS (Run-Time Abstraction Services) setup

Sources: [hw/ppc/spapr.c:927-1049](). [hw/ppc/spapr_hcall.c:77-215]().

## Memory Organization in Machine Models

Different machine types organize memory differently based on the hardware they emulate.

### PC Memory Layout

```mermaid
graph TD
    subgraph "PC Memory Layout"
        RAMTotal["Total RAM"]
        
        RAM_below["RAM below 4G"]
        RAM_above["RAM above 4G (if any)"]
        
        MMIO["Memory-Mapped I/O"]
        ACPI["ACPI Tables"]
        BIOS["BIOS/Firmware"]
        
        RAMTotal --- RAM_below
        RAMTotal --- RAM_above
        RAM_below --- MMIO
        RAM_below --- ACPI
        RAM_below --- BIOS
    end
```

Sources: [hw/i386/pc_piix.c:118-147](). [hw/i386/pc_q35.c:87-115]().

### sPAPR Memory Layout

```mermaid
graph TD
    subgraph "sPAPR Memory Layout"
        RAMTotal["Total RAM"]
        
        RMA["Real Mode Area (RMA)"]
        HTAB["Hash Page Table"]
        MMIO["Memory-Mapped I/O"]
        
        RAMTotal --- RMA
        RAMTotal --- HTAB
        RAMTotal --- MMIO
        
        RMA --- FW["Firmware (SLOF)"]
    end
```

Sources: [hw/ppc/spapr.c:284-298](). [hw/ppc/spapr.c:331-379]().

## NUMA Support

Machine models can emulate NUMA (Non-Uniform Memory Access) systems with multiple memory nodes.

```mermaid
graph TD
    Machine["Machine State"]
    NUMA0["NUMA Node 0"]
    NUMA1["NUMA Node 1"]
    CPU0["CPUs 0-3"]
    CPU1["CPUs 4-7"]
    MEM0["Memory Region 0"]
    MEM1["Memory Region 1"]
    
    Machine --> NUMA0
    Machine --> NUMA1
    NUMA0 --> CPU0
    NUMA0 --> MEM0
    NUMA1 --> CPU1
    NUMA1 --> MEM1
```

Sources: [numa.c:56-94](). [hw/i386/pc_piix.c:774-796](). [hw/ppc/spapr.c:305-379]().

## Machine Model Configuration

Machine models are configured through various parameters:

### Common Configuration Properties

| Parameter | Description | Used In |
|-----------|-------------|---------|
| `max_cpus` | Maximum number of CPUs | All machines |
| `ram_size` | Total RAM size | All machines |
| `boot_order` | Boot device order | All machines |
| `kernel_filename` | Direct kernel boot file | All machines |
| `kernel_cmdline` | Kernel command line | All machines |
| `initrd_filename` | Initial RAM disk | All machines |

### PC-Specific Configuration Properties

| Parameter | Description |
|-----------|-------------|
| `max_ram_below_4g` | Maximum RAM below 4GB address |
| `vmport` | VM port support (VMware compatibility) |
| `smm` | System Management Mode |
| `acpi` | ACPI support |

### sPAPR-Specific Configuration Properties

| Parameter | Description |
|-----------|-------------|
| `rma_size` | Real Mode Area size |
| `use_ohci_by_default` | Use USB-OHCI instead of XHCI |
| `kvm_type` | KVM acceleration type |

Sources: [include/hw/boards.h:149-189](). [include/hw/i386/pc.h:87-96](). [include/hw/ppc/spapr.h:50-100]().

## Machine Model Registration Process

Machine models are registered with the type system using a macro-based pattern:

```mermaid
graph TD
    DEFINE_MACHINE["DEFINE_MACHINE macro"]
    type_init["type_init() registration"]
    type_register["type_register_static()"]
    ObjectClass["ObjectClass creation"]
    MachineClass["MachineClass initialization"]
    
    DEFINE_MACHINE --> type_init
    type_init --> type_register
    type_register --> ObjectClass
    ObjectClass --> MachineClass
```

Sources: [include/hw/boards.h:191-206](). [hw/i386/pc_piix.c:419-429](). [hw/i386/pc_q35.c:279-288]().

## Different Machine Versions

Each machine type has multiple versions for compatibility:

```mermaid
graph LR
    subgraph "PC i440FX Machines"
        pc2.5["pc-i440fx-2.5"]
        pc2.6["pc-i440fx-2.6"]
        pc2.7["pc-i440fx-2.7"]
        pc2.8["pc-i440fx-2.8"]
        pc2.9["pc-i440fx-2.9 (alias: pc)"]
    end
    
    subgraph "PC Q35 Machines"
        q2.5["pc-q35-2.5"]
        q2.6["pc-q35-2.6"]
        q2.7["pc-q35-2.7"]
        q2.8["pc-q35-2.8"]
        q2.9["pc-q35-2.9 (alias: q35)"]
    end
```

Sources: [hw/i386/pc_piix.c:440-548](). [hw/i386/pc_q35.c:304-366]().

## Machine Features and Compatibility

Machine models implement feature compatibility based on their version number, allowing newer QEMU versions to maintain compatibility with older machine types.

```mermaid
graph TD
    Machine["Machine Type Definition"]
    VersionFeatures["Version-specific Features"]
    CompatProps["Compat Properties Array"]
    
    Machine --> VersionFeatures
    Machine --> CompatProps
    
    CompatProps --> SetProps["SET_MACHINE_COMPAT Macro"]
    SetProps --> PCCompatArray["PC_COMPAT_x_y Array"]
```

Sources: [include/hw/i386/pc.h:376-832](). [hw/i386/pc_piix.c:440-548]().

## Device Discovery and Hotplug

Machine models provide mechanisms for device discovery and hotplug:

- PC machines use ACPI tables for device discovery and hotplug
- sPAPR machines use the device tree for discovery and RTAS calls for hotplug

```mermaid
graph TD
    subgraph "PC Device Discovery"
        PCMachine["PC Machine"]
        ACPI["ACPI Tables"]
        PCIe["PCIe Hotplug"]
        MemHotplug["Memory Hotplug"]
        PCMachine --> ACPI
        ACPI --> PCIe
        ACPI --> MemHotplug
    end
    
    subgraph "sPAPR Device Discovery"
        sPAPRMachine["sPAPR Machine"]
        DeviceTree["Device Tree"]
        DRC["Dynamic Reconfiguration Connectors"]
        RTAS["RTAS Calls"]
        sPAPRMachine --> DeviceTree
        sPAPRMachine --> DRC
        DRC --> RTAS
    end
```

Sources: [hw/mem/pc-dimm.c:1-32](). [hw/ppc/spapr.c:331-379](). [hw/ppc/spapr.c:585-703]().

## Summary

Machine models in QEMU/PANDA define complete virtual hardware platforms for guest operating systems. They coordinate the initialization and interaction of CPUs, memory, and devices. Each machine type provides a different set of emulated hardware components based on real-world systems.

---

# Page: PC System Emulation

# PC System Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/memory-hotplug.txt](docs/memory-hotplug.txt)
- [docs/specs/acpi_mem_hotplug.txt](docs/specs/acpi_mem_hotplug.txt)
- [docs/specs/acpi_nvdimm.txt](docs/specs/acpi_nvdimm.txt)
- [hw/acpi/acpi_interface.c](hw/acpi/acpi_interface.c)
- [hw/acpi/aml-build.c](hw/acpi/aml-build.c)
- [hw/acpi/bios-linker-loader.c](hw/acpi/bios-linker-loader.c)
- [hw/acpi/nvdimm.c](hw/acpi/nvdimm.c)
- [hw/arm/virt-acpi-build.c](hw/arm/virt-acpi-build.c)
- [hw/arm/virt.c](hw/arm/virt.c)
- [hw/core/machine.c](hw/core/machine.c)
- [hw/i386/acpi-build.c](hw/i386/acpi-build.c)
- [hw/i386/pc.c](hw/i386/pc.c)
- [hw/i386/pc_piix.c](hw/i386/pc_piix.c)
- [hw/i386/pc_q35.c](hw/i386/pc_q35.c)
- [hw/mem/Makefile.objs](hw/mem/Makefile.objs)
- [hw/mem/nvdimm.c](hw/mem/nvdimm.c)
- [hw/mem/pc-dimm.c](hw/mem/pc-dimm.c)
- [hw/pci-host/pam.c](hw/pci-host/pam.c)
- [hw/pci-host/piix.c](hw/pci-host/piix.c)
- [hw/pci-host/q35.c](hw/pci-host/q35.c)
- [hw/pci/pcie_host.c](hw/pci/pcie_host.c)
- [include/hw/acpi/acpi-defs.h](include/hw/acpi/acpi-defs.h)
- [include/hw/acpi/acpi_dev_interface.h](include/hw/acpi/acpi_dev_interface.h)
- [include/hw/acpi/aml-build.h](include/hw/acpi/aml-build.h)
- [include/hw/acpi/bios-linker-loader.h](include/hw/acpi/bios-linker-loader.h)
- [include/hw/arm/virt.h](include/hw/arm/virt.h)
- [include/hw/boards.h](include/hw/boards.h)
- [include/hw/i386/pc.h](include/hw/i386/pc.h)
- [include/hw/mem/nvdimm.h](include/hw/mem/nvdimm.h)
- [include/hw/mem/pc-dimm.h](include/hw/mem/pc-dimm.h)
- [include/hw/pci-host/pam.h](include/hw/pci-host/pam.h)
- [include/hw/pci-host/q35.h](include/hw/pci-host/q35.h)
- [include/hw/pci/pcie_host.h](include/hw/pci/pcie_host.h)
- [include/sysemu/numa.h](include/sysemu/numa.h)
- [numa.c](numa.c)
- [stubs/pc_madt_cpu_entry.c](stubs/pc_madt_cpu_entry.c)
- [stubs/qmp_pc_dimm_device_list.c](stubs/qmp_pc_dimm_device_list.c)

</details>



This page describes the PC system emulation component in PANDA/QEMU, which provides a complete emulation of PC hardware, including chipsets, buses, devices, and their interconnections. The PC system emulation implements two main machine types: the traditional i440FX/PIIX-based PCs and the more modern Q35/ICH9-based PCs. 

The emulated PC hardware provides a platform for running various operating systems including Windows, Linux, and others. This page focuses on the implementation of the PC hardware emulation itself, not on the CPU cores (covered in [CPU Emulation](#4)) or individual devices.

## PC System Architecture

The PC system emulation is built around several key components that work together to provide a complete emulated system:

```mermaid
graph TD
    subgraph "Machine Types"
        MachineClass["MachineClass"]
        PCMachineClass["PCMachineClass"]
        I440FXMachine["i440FX Machines<br>(Traditional PC)"]
        Q35Machine["Q35 Machines<br>(Modern PC)"]
        
        MachineClass --> PCMachineClass
        PCMachineClass --> I440FXMachine
        PCMachineClass --> Q35Machine
    end

    subgraph "System Components"
        PCMachineState["PCMachineState"]
        Memory["RAM Memory<br>- below_4g_mem_size<br>- above_4g_mem_size"]
        CPUs["CPUs<br>- boot_cpus"]
        ACPI["ACPI Tables<br>- acpi_build_enabled"]
        GSI["Interrupt Routing<br>- gsi"]
        FWCfg["Firmware Config<br>- fw_cfg"]
        
        PCMachineState --> Memory
        PCMachineState --> CPUs
        PCMachineState --> ACPI
        PCMachineState --> GSI
        PCMachineState --> FWCfg
    end

    subgraph "Chipsets"
        i440fx["i440FX PCI Host Bridge"]
        piix["PIIX3/4 Southbridge"]
        q35["Q35 MCH (Host Bridge)"]
        ich9["ICH9 LPC/Southbridge"]
        
        i440fx --> piix
        q35 --> ich9
    end

    subgraph "Buses"
        PCIBus["PCI Bus"]
        ISABus["ISA Bus"]
        
        PCIBus --> ISABus
    end

    I440FXMachine --> i440fx
    Q35Machine --> q35
    PCMachineState --> PCIBus
```

Sources: [include/hw/i386/pc.h:36-85](), [hw/i386/pc_piix.c:32-64](), [hw/i386/pc_q35.c:30-54]()

### PCMachineState and PCMachineClass

The core structures that define a PC machine are:

- `PCMachineClass`: Contains class-level properties and methods shared by all PC machines
- `PCMachineState`: Contains instance-specific state for a PC machine

```mermaid
classDiagram
    MachineClass <|-- PCMachineClass
    MachineState <|-- PCMachineState
    
    class PCMachineClass {
        +bool pci_enabled
        +bool kvmclock_enabled
        +bool has_acpi_build
        +uint acpi_data_size
        +bool legacy_cpu_hotplug
        +has_reserved_memory
        +gigabyte_align
        +get_hotplug_handler()
    }
    
    class PCMachineState {
        +MemoryHotplugState hotplug_memory
        +HotplugHandler *acpi_dev
        +ISADevice *rtc
        +PCIBus *bus
        +FWCfgState *fw_cfg
        +qemu_irq *gsi
        +uint64_t max_ram_below_4g
        +bool acpi_build_enabled
        +bool smbus
        +bool sata
        +bool pit
        +ram_addr_t below_4g_mem_size
        +ram_addr_t above_4g_mem_size
        +uint16_t boot_cpus
        +AddressSpace *ioapic_as
    }
```

Sources: [include/hw/i386/pc.h:36-85](), [include/hw/i386/pc.h:98-154]()

## Machine Types

QEMU provides several PC machine types, each emulating different generations of PC hardware and maintaining compatibility with previous QEMU versions.

### i440FX-based Machines

The traditional PC type using the i440FX chipset and PIIX southbridge, which has been in QEMU from the beginning:

- **pc-i440fx-2.X**: Multiple versions for backward compatibility 
- **pc** (alias): By default points to a specific version (e.g., pc-i440fx-2.8)

The i440FX machine is defined in [hw/i386/pc_piix.c]() and initialized by the `pc_init_1` function.

### Q35-based Machines

More modern PC type using Intel's Q35 MCH and ICH9 southbridge, introduced later to QEMU:

- **pc-q35-2.X**: Multiple versions for backward compatibility
- **q35** (alias): By default points to a specific version (e.g., pc-q35-2.9)

The Q35 machine is defined in [hw/i386/pc_q35.c]() and initialized by the `pc_q35_init` function.

### Machine Type Definition Pattern

Both machine types follow the same pattern, defined with macros:

```
DEFINE_I440FX_MACHINE(v2_9, "pc-i440fx-2.9", NULL, pc_i440fx_2_9_machine_options);
DEFINE_Q35_MACHINE(v2_9, "pc-q35-2.9", NULL, pc_q35_2_9_machine_options);
```

Sources: [hw/i386/pc_piix.c:419-448](), [hw/i386/pc_q35.c:279-311]()

## Memory Layout

PC machines in QEMU have a specific memory layout that reflects real PC architecture, with considerations for legacy and modern compatibility.

### Memory Regions

```mermaid
graph TD
    subgraph "Physical Address Space"
        RAM["System RAM<br>(Split at 4GB boundary)"]
        Below4G["RAM below 4G<br>(pcms->below_4g_mem_size)"]
        Above4G["RAM above 4G<br>(pcms->above_4g_mem_size)"]
        
        RAM --> Below4G
        RAM --> Above4G
        
        subgraph "Reserved Memory Regions"
            BIOS["BIOS/Firmware<br>(typically at top of 4GB)"]
            ACPI["ACPI Tables<br>(pcmc->acpi_data_size)"]
            PCI_CFG["PCI Configuration Space"]
            PCI_MMIO["PCI MMIO Space"]
            VGA["VGA Memory<br>(0xA0000-0xBFFFF)"]
            ROM["ROM/Option ROMs<br>(0xC0000-0xDFFFF)"]
        end
    end
    
    Below4G --> BIOS
    Below4G --> ACPI
    Below4G --> PCI_CFG
    Below4G --> PCI_MMIO
    Below4G --> VGA
    Below4G --> ROM
```

Sources: [hw/i386/pc_piix.c:83-146](), [hw/i386/pc_q35.c:80-115]()

### Memory Split Calculation

The memory split calculation is a key part of system initialization:

1. Calculate the amount of memory to place below the 4GB boundary
   - Determined by `max_ram_below_4g` property and machine type  
   - For old machines (non-gigabyte-aligned): 3.5G (0xe0000000)
   - For new machines (gigabyte-aligned): 3G (0xc0000000)

2. Split the machine's total RAM between below and above 4GB regions:
   ```
   if (machine->ram_size >= lowmem) {
       pcms->above_4g_mem_size = machine->ram_size - lowmem;
       pcms->below_4g_mem_size = lowmem;
   } else {
       pcms->above_4g_mem_size = 0;
       pcms->below_4g_mem_size = machine->ram_size;
   }
   ```

Sources: [hw/i386/pc_piix.c:83-146](), [hw/i386/pc_q35.c:80-115]()

## Chipset Implementation

PC system emulation in QEMU revolves around the chipset, which connects CPU, memory, and devices.

### i440FX + PIIX Implementation

The traditional chipset consisting of:

- **i440FX**: PCI host bridge (northbridge) connecting to CPU and memory
- **PIIX3/PIIX4**: Southbridge providing ISA bridge, IDE, USB, etc.

```mermaid
graph TD
    i440fx["i440FX PCI Host Bridge<br>(I440FX_PCI_DEVICE)"]
    piix3["PIIX3 PCI-to-ISA Bridge<br>(Type 'PIIX3')"]
    piix4pm["PIIX4 PM<br>(Type 'PIIX4_PM')"]
    piix3ide["PIIX3 IDE<br>(pci_piix3_ide_init)"]
    piix3usb["PIIX3 USB<br>(piix3-usb-uhci)"]
    
    i440fx --> piix3
    piix3 --> piix4pm
    piix3 --> piix3ide
    piix3 --> piix3usb
    
    subgraph "PCI Bus (address 0)"
        i440fx
        piix3["PIIX3 (devicefn 1)"]
        piix3usb["USB (devicefn 2)"]
        piix4pm["PM (devicefn 3)"]
    end
    
    subgraph "ISA Bus"
        isa_devices["ISA Devices<br>- RTC<br>- PIT<br>- PIC<br>- Keyboard/Mouse<br>- Serial/Parallel"]
    end
    
    piix3 --> isa_devices
```

Sources: [hw/i386/pc_piix.c:194-297](), [hw/pci-host/piix.c]()

### Q35 + ICH9 Implementation

The modern chipset consisting of:

- **Q35 MCH**: Memory Controller Hub (northbridge) with integrated PCIe controller
- **ICH9**: I/O Controller Hub (southbridge) with LPC, SATA, USB, etc.

```mermaid
graph TD
    q35["Q35 Host Bridge<br>(Q35_HOST_DEVICE)"]
    ich9lpc["ICH9 LPC<br>(ICH9_LPC_DEVICE)"]
    ich9ahci["ICH9 AHCI<br>(ich9-ahci)"]
    ich9usb["ICH9 USB/EHCI<br>(ich9-usb-ehci)"]
    
    q35 --> ich9lpc
    q35 --> ich9ahci
    q35 --> ich9usb
    
    subgraph "PCIe Bus (root address 0)"
        q35
        ich9lpc["ICH9 LPC (devicefn 1f.0)"]
        ich9ahci["SATA (devicefn 1f.2)"]
        ich9usb["USB (devicefn 1d.7/1a.7/1d.0)"]
    end
    
    subgraph "ISA Bus (via LPC)"
        isa_devices["ISA Devices<br>- RTC<br>- PIT<br>- PIC<br>- Keyboard/Mouse<br>- Serial"]
    end
    
    ich9lpc --> isa_devices
```

Sources: [hw/i386/pc_q35.c:162-276](), [hw/pci-host/q35.c]()

## PC Initialization Process

The initialization of a PC system follows a specific sequence to set up all components correctly.

```mermaid
flowchart TD
    start["PC Machine Initialization"]
    
    subgraph "Memory Setup"
        mem_calc["Calculate RAM Split<br>(below/above 4G)"]
        mem_init["Initialize Memory Regions"]
    end
    
    subgraph "CPU Setup"
        cpu_init["Initialize CPUs<br>(pc_cpus_init)"]
        tsc_init["Setup TSC/KVM Clock"]
    end
    
    subgraph "Bus & Chipset Setup"
        chipset_init["Create Host Bridge<br>(i440fx_init or q35_host_device_init)"] 
        pci_init["Initialize PCI Bus"]
        isa_init["Initialize ISA Bus"]
        irq_init["Setup IRQ Routing<br>(i8259, ioapic)"]
    end
    
    subgraph "Basic Devices"
        rtc_init["Create RTC"]
        pit_init["Create PIT"]
        pic_init["Setup PIC"]
        kbd_init["Setup Keyboard/Mouse"]
        vga_init["Initialize VGA"]
    end
    
    subgraph "Storage & I/O"
        ide_init["IDE/AHCI Controller"]
        usb_init["USB Controller"]
        net_init["Network Devices"]
    end
    
    subgraph "ACPI Setup"
        acpi_init["Initialize ACPI PM"]
        acpi_build["Build ACPI Tables"]
    end
    
    start --> mem_calc --> mem_init
    mem_init --> cpu_init --> tsc_init
    tsc_init --> chipset_init --> pci_init --> isa_init --> irq_init
    irq_init --> rtc_init --> pit_init --> pic_init --> kbd_init --> vga_init
    vga_init --> ide_init --> usb_init --> net_init
    net_init --> acpi_init --> acpi_build
```

Sources: [hw/i386/pc_piix.c:65-303](), [hw/i386/pc_q35.c:55-276]()

## ACPI Support

PC machines include ACPI (Advanced Configuration and Power Interface) support, which provides the guest OS with information about hardware configuration and power management capabilities.

### ACPI Tables Generation

```mermaid
graph TD
    acpi_build["acpi_build_tables()"]
    
    subgraph "Standard ACPI Tables"
        rsdp["RSDP<br>(Root System Description Pointer)"]
        rsdt["RSDT<br>(Root System Description Table)"]
        xsdt["XSDT<br>(Extended System Description Table)"]
        fadt["FADT<br>(Fixed ACPI Description Table)"]
        facs["FACS<br>(Firmware ACPI Control Structure)"]
        dsdt["DSDT<br>(Differentiated System Description Table)"]
        madt["MADT<br>(Multiple APIC Description Table)"]
        ssdt["SSDT<br>(Secondary System Description Table)"]
    end
    
    subgraph "Optional Tables"
        mcfg["MCFG<br>(PCI Express Configuration)"]
        srat["SRAT<br>(System Resource Affinity Table)"]
        hpet["HPET<br>(High Precision Event Timer)"]
        waet["WAET<br>(Windows ACPI Emulated Devices)"]
    end
    
    acpi_build --> rsdp
    rsdp --> rsdt
    rsdp --> xsdt
    rsdt --> fadt
    rsdt --> madt
    rsdt --> other_tables["Other Tables"]
    xsdt --> fadt
    xsdt --> madt
    xsdt --> other_tables
    fadt --> facs
    fadt --> dsdt
    
    other_tables --> mcfg
    other_tables --> srat
    other_tables --> hpet
    other_tables --> waet
```

Sources: [hw/i386/acpi-build.c]()

### DSDT Generation

The DSDT (Differentiated System Description Table) is the most complex ACPI table, containing AML (ACPI Machine Language) code that describes the system devices and their properties:

1. **PCI Devices and Buses**: Enumerating PCI slots and their interrupt routing
2. **ISA Devices**: Standard PC devices on the ISA bus
3. **CPU Information**: Processor objects and power states
4. **Memory Information**: Memory regions and hotplug capabilities
5. **System Methods**: Methods for system power management and device control

Sources: [hw/i386/acpi-build.c:473-636](), [hw/acpi/aml-build.c](), [hw/acpi/aml-build.h]()

## NUMA Support

PC system emulation includes NUMA (Non-Uniform Memory Access) support, allowing the emulation of systems with multiple memory nodes:

### NUMA Configuration

NUMA settings are passed through the PC machine state:

```c
PCMachineState {
    uint64_t numa_nodes;
    uint64_t *node_mem;
}
```

The NUMA configuration includes:

1. **Node Memory Assignment**: Allocating portions of system memory to specific NUMA nodes
2. **CPU Affinity**: Assigning CPUs to specific NUMA nodes
3. **Distance Tables**: Defining access latencies between nodes

### NUMA Information in ACPI

NUMA information is exposed to the guest through:

1. **SRAT Table**: System Resource Affinity Table, which defines:
   - Memory ranges assigned to each node
   - CPUs assigned to each node

2. **NUMA Firmware Configuration**: Information passed through fw_cfg to the guest:
   ```c
   numa_fw_cfg[0] = cpu_to_le64(nb_numa_nodes);
   // CPU -> Node mapping
   numa_fw_cfg[apic_id + 1] = cpu_to_le64(j);
   // Node memory sizes
   numa_fw_cfg[pcms->apic_id_limit + 1 + i] = cpu_to_le64(numa_info[i].node_mem);
   ```

Sources: [hw/i386/pc.c:747-802](), [numa.c](), [hw/acpi-build.c:2172-2286]()

## Advanced Features

PC system emulation supports several advanced features that go beyond basic PC functionality.

### Memory Hotplug

Memory hotplug allows adding memory to a running system:

1. **ACPI Memory Devices**: Memory slots represented as ACPI devices
2. **PCDIMMs**: Special device type representing pluggable memory modules
3. **Memory Address Ranges**: Managing dynamic memory ranges 

Sources: [hw/mem/pc-dimm.c](), [hw/acpi-build.c:1631-1750]()

### NVDIMM Support

Non-Volatile DIMMs (persistent memory) are supported through:

1. **NFIT Table**: NVDIMM Firmware Interface Table in ACPI
2. **DSM Methods**: Device-specific methods for NVDIMM control
3. **Label Storage**: Area for NVDIMM namespace metadata

Sources: [hw/acpi/nvdimm.c]()

### PCI Hotplug

PCI hotplug allows adding or removing PCI devices at runtime:

1. **ACPI Hotplug Controller**: Virtual controller for managing PCI slots
2. **Slot Notifications**: ACPI events for device presence changes
3. **Resources Management**: Dynamic assignment of PCI resources

Sources: [hw/i386/acpi-build.c:473-636]()

---

# Page: PowerPC System Emulation

# PowerPC System Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/intc/xics.c](hw/intc/xics.c)
- [hw/intc/xics_kvm.c](hw/intc/xics_kvm.c)
- [hw/intc/xics_spapr.c](hw/intc/xics_spapr.c)
- [hw/ppc/spapr.c](hw/ppc/spapr.c)
- [hw/ppc/spapr_cpu_core.c](hw/ppc/spapr_cpu_core.c)
- [hw/ppc/spapr_events.c](hw/ppc/spapr_events.c)
- [hw/ppc/spapr_hcall.c](hw/ppc/spapr_hcall.c)
- [hw/ppc/spapr_iommu.c](hw/ppc/spapr_iommu.c)
- [hw/ppc/spapr_pci.c](hw/ppc/spapr_pci.c)
- [hw/ppc/spapr_pci_vfio.c](hw/ppc/spapr_pci_vfio.c)
- [hw/ppc/spapr_rtas.c](hw/ppc/spapr_rtas.c)
- [hw/ppc/spapr_vio.c](hw/ppc/spapr_vio.c)
- [include/hw/pci-host/spapr.h](include/hw/pci-host/spapr.h)
- [include/hw/ppc/spapr.h](include/hw/ppc/spapr.h)
- [include/hw/ppc/spapr_cpu_core.h](include/hw/ppc/spapr_cpu_core.h)
- [include/hw/ppc/spapr_vio.h](include/hw/ppc/spapr_vio.h)
- [include/hw/ppc/xics.h](include/hw/ppc/xics.h)

</details>



This document provides detailed information about the PowerPC (PPC) system emulation within PANDA/QEMU, focusing on the IBM pSeries Logical Partition (sPAPR) platform. This emulation environment replicates PowerPC-based servers running in logical partitions, which is the virtualization technology used by IBM Power systems.

For information about specific CPU models, see [PowerPC CPU Emulation](#4).

## Overview

The PowerPC system emulation in PANDA/QEMU implements the sPAPR (Simplified Platform Architecture for PowerPC Reference) platform. This platform provides a complete virtualized environment for running operating systems designed for PowerPC processors, primarily focusing on the POWER architecture variants used in IBM servers.

The sPAPR platform emulation includes:

- PowerPC CPU emulation with support for various CPU models
- Interrupt management through XICS (eXternal Interrupt Controller Subsystem)
- Memory management with hash page tables
- Virtual I/O devices via the VIO bus
- PCI device support via the sPAPR PCI Host Bridge (PHB)
- Hypervisor calls (H_* hypercalls) and Run-Time Abstraction Services (RTAS)

### sPAPR Machine Architecture

```mermaid
graph TB
    subgraph "sPAPR Machine State"
        spapr["sPAPRMachineState"]
        htab["Hash Page Table (HTAB)"]
        rma["Real Mode Area (RMA)"]
        rtas["RTAS Blob"]
    end

    subgraph "CPU Subsystem"
        cpus["PowerPC CPUs"]
        cores["sPAPR CPU Cores"]
    end

    subgraph "Interrupt Subsystem"
        xics["XICS Fabric"]
        ics["ICS (Source)"]
        icp["ICP (Presentation)"]
    end

    subgraph "I/O Subsystem"
        vio["VIO Bus"]
        phbs["PCI Host Bridges (PHBs)"]
        tcet["TCE Tables (IOMMU)"]
    end

    spapr --> htab
    spapr --> rma
    spapr --> rtas
    spapr --> cpus
    spapr --> xics
    spapr --> vio
    spapr --> phbs

    xics --> ics
    xics --> icp
    cpus --> cores
    phbs --> tcet

    icp --> cpus
    ics --> icp
```

Sources: [include/hw/ppc/spapr.h:53-100](), [hw/ppc/spapr.c:53-103]()

## Key Components and Subsystems

### Machine Initialization and State

The sPAPR machine state is represented by the `sPAPRMachineState` structure, which extends the generic `MachineState`. It contains all the state required to emulate a PowerPC sPAPR machine, including:

- VIO bus for virtual I/O devices
- List of PCI Host Bridges (PHBs)
- Interrupt controller state (ICS)
- Hash Page Table (HTAB) for address translation
- Real Mode Area (RMA) configuration
- RTAS (Run-Time Abstraction Services) blob

The machine initialization process involves setting up these various components and creating a device tree that describes the hardware to the guest operating system.

Sources: [include/hw/ppc/spapr.h:53-100](), [hw/ppc/spapr.c:925-1049]()

### CPU Emulation

PowerPC CPUs in sPAPR are organized into CPU cores. The `sPAPRCPUCore` class represents a multi-threaded CPU core, while the individual PowerPC CPU threads are instances of `PowerPCCPU`. 

The initialization of CPUs involves:

1. Setting the time-base frequency (512 MHz for sPAPR)
2. Enabling PAPR mode in the CPU
3. Setting up interrupt controller connections
4. Registering reset handlers

PowerPC CPUs in sPAPR start in a halted state. CPU 0 is typically started by the machine initialization code, while other CPUs are explicitly started by the guest OS using RTAS calls.

```mermaid
graph TD
    subgraph "CPU Core and Thread Hierarchy"
        Core["sPAPRCPUCore"]
        Thread0["PowerPCCPU Thread 0"]
        Thread1["PowerPCCPU Thread 1"]
        ThreadN["PowerPCCPU Thread N"]
    end

    subgraph "CPU Initialization Flow"
        Init["spapr_cpu_init()"]
        TB["Set Timebase Frequency"]
        PAPR["Enable PAPR Mode"]
        Compat["Set Compatibility Mode"]
        XICS["Setup XICS"]
        Reset["Register Reset Handler"]
    end

    Core --> Thread0
    Core --> Thread1
    Core --> ThreadN

    Init --> TB
    TB --> PAPR
    PAPR --> Compat
    Compat --> XICS
    XICS --> Reset
```

Sources: [hw/ppc/spapr_cpu_core.c:62-87](), [hw/ppc/spapr_cpu_core.c:158-219]()

### Memory Management

sPAPR implements a memory model with several key components:

1. **Real Mode Area (RMA)**: A portion of memory that is directly accessible by the guest in real mode
2. **Hash Page Table (HTAB)**: Used for address translation in PowerPC
3. **TCE Tables**: Function as an IOMMU for DMA operations from I/O devices

Memory regions are exposed to the guest through the device tree. The sPAPR implementation also supports memory hotplug capabilities, allowing memory to be added to or removed from a running guest.

```mermaid
graph TD
    subgraph "Memory Architecture"
        RAM["System RAM"]
        RMA["Real Mode Area (RMA)"]
        HTAB["Hash Page Table (HTAB)"]
        HP["Hotplug Memory Region"]
    end

    subgraph "Address Translation"
        VA["Virtual Address"]
        EA["Effective Address"]
        RA["Real Address"]
        PA["Physical Address"]
    end

    subgraph "DMA Operations"
        IODev["I/O Device"]
        TCE["TCE Table (IOMMU)"]
        MemReg["Memory Region"]
    end

    RAM --> RMA
    RAM --> HTAB
    RAM --> HP

    VA --> EA
    EA --> HTAB
    HTAB --> RA
    RA --> PA

    IODev --> TCE
    TCE --> MemReg
```

Sources: [hw/ppc/spapr.c:284-298](), [hw/ppc/spapr.c:331-379](), [hw/ppc/spapr_iommu.c:112-139]()

### Interrupt Management (XICS)

The XICS (eXternal Interrupt Controller Subsystem) is the interrupt management system used in sPAPR machines. It consists of two main components:

1. **ICS (Interrupt Controller Source)**: Manages interrupt sources and their priorities
2. **ICP (Interrupt Controller Presentation)**: CPU-side controller that presents interrupts to each CPU

The XICS system supports both legacy interrupts for PCI devices and MSI (Message Signaled Interrupts). It can be implemented either in software (QEMU) or via hardware acceleration using KVM.

```mermaid
graph LR
    subgraph "Interrupt Sources"
        PCI["PCI Devices"]
        VIO["VIO Devices"]
        IPI["Inter-Processor Interrupts"]
    end

    subgraph "XICS Components"
        ICS["ICS (Source Controller)"]
        ICP0["ICP for CPU 0"]
        ICP1["ICP for CPU 1"]
        ICPN["ICP for CPU N"]
    end

    subgraph "CPUs"
        CPU0["CPU 0"]
        CPU1["CPU 1"]
        CPUN["CPU N"]
    end

    PCI --> ICS
    VIO --> ICS
    IPI --> ICS

    ICS --> ICP0
    ICS --> ICP1
    ICS --> ICPN

    ICP0 --> CPU0
    ICP1 --> CPU1
    ICPN --> CPUN
```

Sources: [hw/intc/xics.c:136-296](), [hw/intc/xics_spapr.c:39-172](), [include/hw/ppc/xics.h:136-192]()

### I/O Subsystems

#### VIO Bus

The VIO (Virtual I/O) bus is a simplified I/O system for sPAPR machines. It provides a way to connect virtual devices directly without requiring PCI emulation. VIO devices communicate with the system through:

1. **CRQ (Command/Response Queue)**: For command and response messages
2. **TCE Tables**: For DMA operations

Common VIO devices include network adapters, storage controllers, and serial ports.

#### PCI Subsystem

The PCI subsystem is implemented through the sPAPR PCI Host Bridge (PHB). Each PHB provides:

1. **Memory windows** for PCI configuration, I/O, and memory spaces
2. **DMA windows** for DMA operations from PCI devices
3. **MSI support** for interrupt handling
4. **EEH (Enhanced Error Handling)** for error recovery

The PHB translates between PCI and PowerPC address spaces and provides IOMMU functionality for DMA operations.

```mermaid
graph TD
    subgraph "I/O Subsystems"
        VIOBus["VIO Bus"]
        PCIBuses["PCI Buses"]
    end

    subgraph "VIO Devices"
        VIONet["VIO Network"]
        VIOBlk["VIO Block Storage"]
        VIOSerial["VIO Serial"]
    end

    subgraph "PCI Subsystem"
        PHB["sPAPR PCI Host Bridge (PHB)"]
        PCIBus["PCI Bus"]
        PCIDev["PCI Devices"]
    end

    subgraph "Memory Mappings"
        IOWin["I/O Window"]
        MemWin["Memory Window"]
        TCETab["TCE Tables (IOMMU)"]
    end

    VIOBus --> VIONet
    VIOBus --> VIOBlk
    VIOBus --> VIOSerial

    PCIBuses --> PHB
    PHB --> PCIBus
    PCIBus --> PCIDev

    PHB --> IOWin
    PHB --> MemWin
    PHB --> TCETab
```

Sources: [hw/ppc/spapr_pci.c:753-809](), [hw/ppc/spapr_vio.c:73-86](), [include/hw/pci-host/spapr.h:47-90]()

### Hypervisor Interface

The sPAPR hypervisor interface consists of two main components:

1. **H_* Hypercalls**: Direct function calls to the hypervisor for operations like memory management, interrupt control, and I/O operations
2. **RTAS (Run-Time Abstraction Services)**: Platform management functions exposed through a standardized interface

These interfaces allow the guest operating system to interact with the virtualized hardware and perform management operations.

#### Hypercalls

Hypercalls are implemented through the `KVMPPC_H_*` or `H_*` functions. Common operations include:

- Memory management (H_ENTER, H_REMOVE, etc.)
- CPU control (H_CPPR, H_IPI, etc.)
- I/O operations (H_REGISTER_VPA, H_LOGICAL_CI_LOAD, etc.)
- System control (H_CEDE, H_RESET, etc.)

#### RTAS

RTAS provides platform management functions such as:

- Power management (power-off, reboot)
- Error reporting and handling
- Device configuration
- Hot-plug events

```mermaid
graph TD
    subgraph "Guest OS"
        App["Application"]
        Kernel["OS Kernel"]
    end

    subgraph "Hypervisor Interface"
        Hypercalls["H_* Hypercalls"]
        RTAS["RTAS Functions"]
    end

    subgraph "sPAPR Implementation"
        HCall["spapr_hypercall()"]
        RtasCall["spapr_rtas_call()"]
        Events["RTAS Events"]
    end

    App --> Kernel
    Kernel --> Hypercalls
    Kernel --> RTAS

    Hypercalls --> HCall
    RTAS --> RtasCall
    RtasCall --> Events
```

Sources: [hw/ppc/spapr_hcall.c:77-149](), [hw/ppc/spapr_rtas.c:89-228](), [include/hw/ppc/spapr.h:379-385]()

## Device Tree and Firmware Interface

The sPAPR machine exposes its hardware configuration to the guest through a flattened device tree (FDT). This device tree describes all the hardware components and their properties, including:

- CPUs and their characteristics
- Memory layout
- Interrupt controllers
- I/O devices
- Hypervisor interfaces

The device tree is constructed during machine initialization and is passed to the guest operating system. It serves as the primary means for the guest to discover the available hardware.

```mermaid
graph TD
    subgraph "Device Tree Construction"
        FDT["Flattened Device Tree (FDT)"]
        CPUNodes["CPU Nodes"]
        MemNodes["Memory Nodes"]
        VDevNodes["vdevice Nodes"]
        InterruptNodes["Interrupt Controller Nodes"]
        RTASNode["RTAS Node"]
    end

    subgraph "Device Tree Population Functions"
        PopulateCPU["spapr_populate_cpus_dt_node()"]
        PopulateMem["spapr_populate_memory()"]
        PopulateVIO["spapr_dt_vdevice()"]
        PopulateXICS["spapr_dt_xics()"]
        PopulateRTAS["spapr_dt_rtas()"]
    end

    FDT --> CPUNodes
    FDT --> MemNodes
    FDT --> VDevNodes
    FDT --> InterruptNodes
    FDT --> RTASNode

    PopulateCPU --> CPUNodes
    PopulateMem --> MemNodes
    PopulateVIO --> VDevNodes
    PopulateXICS --> InterruptNodes
    PopulateRTAS --> RTASNode
```

Sources: [hw/ppc/spapr.c:925-1049](), [hw/ppc/spapr.c:549-583](), [hw/ppc/spapr.c:776-843]()

## sPAPR Features and Extensions

### Dynamic Reconfiguration

sPAPR supports dynamic reconfiguration of hardware components, including:

- CPU hot-plug and hot-unplug
- Memory hot-plug and hot-unplug
- PCI device hot-plug and hot-unplug

This is implemented through RTAS calls and events that notify the guest about hardware changes.

### EEH (Enhanced Error Handling)

EEH provides a mechanism for handling and recovering from PCI errors. It includes:

- Error detection and reporting
- Device isolation
- Error recovery procedures

This functionality is particularly important for maintaining system reliability in enterprise environments.

### MSI and MSIX Support

Message Signaled Interrupts (MSI and MSI-X) are supported for PCI devices. This allows for more efficient interrupt handling compared to traditional pin-based interrupts.

### KVM Acceleration

When running on a PowerPC host with KVM, the sPAPR emulation can leverage hardware acceleration for better performance. This includes:

- Hardware-assisted CPU virtualization
- MMU virtualization
- Interrupt controller virtualization

## Table of Key Data Structures

| Data Structure | Description | Source File |
|----------------|-------------|-------------|
| `sPAPRMachineState` | Main state structure for the sPAPR machine | include/hw/ppc/spapr.h |
| `sPAPRCPUCore` | Represents a CPU core with multiple threads | include/hw/ppc/spapr_cpu_core.h |
| `PowerPCCPU` | Individual PowerPC CPU instance | target/ppc/cpu.h |
| `ICPState` | Interrupt Controller Presentation state | include/hw/ppc/xics.h |
| `ICSState` | Interrupt Controller Source state | include/hw/ppc/xics.h |
| `sPAPRPHBState` | PCI Host Bridge state | include/hw/pci-host/spapr.h |
| `VIOsPAPRDevice` | Virtual I/O device for sPAPR | include/hw/ppc/spapr_vio.h |
| `sPAPRTCETable` | Translation Control Entry table (IOMMU) | include/hw/ppc/spapr.h |

Sources: [include/hw/ppc/spapr.h:53-100](), [include/hw/ppc/xics.h:68-81](), [include/hw/pci-host/spapr.h:47-90](), [include/hw/ppc/spapr_vio.h:47-70]()

## PowerPC sPAPR Execution Flow

The following diagram illustrates the typical execution flow in a PowerPC sPAPR machine, from initialization to runtime operation:

```mermaid
sequenceDiagram
    participant Machine as "sPAPR Machine"
    participant CPU as "PowerPC CPU"
    participant MMU as "Memory Management"
    participant XICS as "Interrupt System"
    participant IO as "I/O Subsystem"
    participant Guest as "Guest OS"

    Machine->>Machine: spapr_init()
    Machine->>CPU: spapr_cpu_init()
    Machine->>MMU: Set up HTAB, RMA
    Machine->>XICS: xics_system_init()
    Machine->>IO: spapr_vio_init(), spapr_create_phb()
    Machine->>Machine: spapr_build_fdt()
    Machine->>CPU: Start CPU 0

    CPU->>Guest: Boot process begins
    Guest->>CPU: H_* hypercalls
    Guest->>XICS: Interrupt management
    Guest->>IO: I/O operations
    Guest->>MMU: Memory operations

    Note over Guest,IO: Runtime operation

    IO->>XICS: Generate interrupts
    XICS->>CPU: Deliver interrupts
    CPU->>Guest: Handle interrupts
    Guest->>CPU: Process and return
```

Sources: [hw/ppc/spapr.c:925-1049](), [hw/ppc/spapr_cpu_core.c:62-87](), [hw/intc/xics.c:136-296]()

## Conclusion

PowerPC sPAPR system emulation in PANDA/QEMU provides a comprehensive environment for running PowerPC operating systems. It implements all the necessary components of the IBM pSeries platform, including CPU emulation, memory management, interrupt handling, and I/O subsystems.

The implementation supports a wide range of features, from basic CPU operations to advanced capabilities like dynamic reconfiguration and enhanced error handling. It can leverage KVM for hardware acceleration when running on compatible hosts, providing better performance for PowerPC virtualization.

Understanding the sPAPR architecture is essential for developing or debugging PowerPC operating systems, as well as for extending the PANDA/QEMU emulation capabilities for PowerPC systems.

---

# Page: Monitor and Management

# Monitor and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block/qapi.c](block/qapi.c)
- [blockdev.c](blockdev.c)
- [docs/qmp-intro.txt](docs/qmp-intro.txt)
- [docs/qmp-spec.txt](docs/qmp-spec.txt)
- [hmp-commands.hx](hmp-commands.hx)
- [hmp.c](hmp.c)
- [hmp.h](hmp.h)
- [include/block/qapi.h](include/block/qapi.h)
- [include/monitor/monitor.h](include/monitor/monitor.h)
- [monitor.c](monitor.c)
- [qapi-schema.json](qapi-schema.json)
- [qapi/block-core.json](qapi/block-core.json)
- [qapi/block.json](qapi/block.json)
- [qapi/common.json](qapi/common.json)
- [qapi/event.json](qapi/event.json)
- [qapi/introspect.json](qapi/introspect.json)
- [qapi/rocker.json](qapi/rocker.json)
- [qapi/trace.json](qapi/trace.json)
- [qmp.c](qmp.c)
- [scripts/qapi-introspect.py](scripts/qapi-introspect.py)
- [stubs/Makefile.objs](stubs/Makefile.objs)
- [tests/qemu-iotests/045](tests/qemu-iotests/045)
- [tests/qemu-iotests/045.out](tests/qemu-iotests/045.out)
- [tests/qemu-iotests/057](tests/qemu-iotests/057)
- [tests/qemu-iotests/057.out](tests/qemu-iotests/057.out)

</details>



This page documents the monitoring and management interfaces in PANDA/QEMU which enable users and external applications to control and interact with the VM. This covers both the human-oriented and machine-oriented interfaces, their implementation, and how they work together to provide monitoring and control capabilities.

## Overview of Monitoring Interfaces

PANDA/QEMU provides two primary interfaces for monitoring and controlling the emulation:

1. **Human Monitor Protocol (HMP)**: A text-based interface designed for human interaction, with commands like `info`, `stop`, `cont`, etc.

2. **QEMU Machine Protocol (QMP)**: A JSON-based protocol designed for programmatic interaction, providing structured commands, responses, and events.

Both interfaces share underlying infrastructure but serve different purposes and operate differently.

```mermaid
graph TD
    subgraph "External Clients"
        Human["Human User"]
        Program["Program/Script"]
    end

    subgraph "Monitor Interfaces"
        HMP["Human Monitor Protocol\n(Text-based)"]
        QMP["QEMU Machine Protocol\n(JSON-based)"]
    end

    subgraph "Core Components"
        MonSys["Monitor Subsystem"]
        CmdExec["Command Execution"]
        EventSys["Event System"]
    end

    subgraph "QEMU/PANDA VM"
        BlockDev["Block Devices"]
        CPUs["CPUs"]
        Devices["Devices"]
        VM["VM State"]
    end

    Human --> HMP
    Program --> QMP
    HMP --> MonSys
    QMP --> MonSys
    MonSys --> CmdExec
    MonSys --> EventSys
    CmdExec --> BlockDev
    CmdExec --> CPUs
    CmdExec --> Devices
    CmdExec --> VM
    EventSys --> QMP
```

Sources: [monitor.c:1-211]()), [qmp.c:1-100]()), [hmp.c:1-50]())

## Core Monitor Architecture

The monitor system is implemented around several key data structures:

1. **Monitor Structure**: Represents a single monitor instance
2. **Command Tables**: Store available commands
3. **Monitor Lists**: Track all active monitors
4. **Event System**: Handle asynchronous notifications

### Monitor Structure

The `Monitor` struct (defined in monitor.c) encapsulates a single monitor connection:

```mermaid
classDiagram
    class Monitor {
        CharBackend chr
        int flags
        QemuMutex out_lock
        QString* outbuf
        ReadLineState* rs
        MonitorQMP qmp
        CPUState* mon_cpu
        mon_cmd_t* cmd_table
    }

    class MonitorQMP {
        JSONMessageParser parser
        QmpCommandList* commands
    }

    Monitor "1" --> "1" MonitorQMP: contains
    Monitor "1" --> "1" ReadLineState: HMP state
    Monitor "1" --> "1" CharBackend: I/O channel
```

The `Monitor` structure contains:

- Character device backend (`CharBackend chr`) for I/O
- Flags indicating monitor type and capabilities (`int flags`)
- Monitor output buffer (`QString *outbuf`)
- Readline state for command editing (`ReadLineState *rs`)
- QMP state for JSON-based interaction (`MonitorQMP qmp`)
- Command table pointer (`mon_cmd_t *cmd_table`)

Sources: [monitor.c:189-211]())

### Monitor Registration and Initialization

A global list `mon_list` tracks all active monitors. New monitors are initialized with:

1. `monitor_init()` - Creates and initializes a monitor connected to a character device
2. `monitor_data_init()` - Sets up the monitor data structure
3. For QMP monitors, `monitor_init_qmp_commands()` registers available commands

Sources: [monitor.c:217-221]()), [monitor.c:577-584]()), [monitor.c:1008-1033]())

## Human Monitor Protocol (HMP)

HMP provides a text-based interface for interactive use, using structures and facilities similar to a command-line shell.

### HMP Command Structure

HMP commands are defined in the `mon_cmd_t` structure and organized into command tables:

```c
typedef struct mon_cmd_t {
    const char *name;          // Command name
    const char *args_type;     // Argument type string
    const char *params;        // Human-readable parameters
    const char *help;          // Help text
    void (*cmd)(Monitor *mon, const QDict *qdict); // Handler function
    struct mon_cmd_t *sub_table; // Subcommands (if applicable)
    void (*command_completion)(ReadLineState *rs, int nb_args, const char *str);
} mon_cmd_t;
```

HMP commands are processed by:
1. Reading input line with readline
2. Parsing the command and its arguments
3. Looking up the command in the command table
4. Executing the command handler function

Sources: [monitor.c:123-135]()), [hmp-commands.hx:1-20]())

### Command Examples

Common HMP commands include:

- `info` - Provides information about various subsystems
- `stop`, `cont` - Control VM execution
- `device_add`, `device_del` - Manage devices
- `snapshot_blkdev` - Manage disk snapshots

Sources: [hmp-commands.hx:20-500]()), [hmp.c:52-140]())

## QEMU Machine Protocol (QMP)

QMP is a JSON-based protocol for programmatic control of QEMU/PANDA. It provides structured commands, responses, and events.

### Protocol Structure

QMP communication follows this pattern:

1. Initial greeting when a client connects
2. Capability negotiation with `qmp_capabilities` command
3. Command/response interactions
4. Asynchronous events from QEMU to client

```mermaid
sequenceDiagram
    participant Client
    participant QMP
    
    QMP->>Client: Initial greeting {"QMP": {"version": {...}}}
    Client->>QMP: {"execute": "qmp_capabilities"}
    QMP->>Client: {"return": {}}
    
    loop Command/Response
        Client->>QMP: {"execute": "command", "arguments": {...}}
        QMP->>Client: {"return": {...}}
    end
    
    loop Asynchronous
        QMP->>Client: {"event": "EVENT_NAME", "data": {...}}
    end
```

Sources: [qapi-schema.json:94-115]()), [monitor.c:390-401]()), [qmp.c:1-40]())

### QMP Commands and Events

QMP commands are defined in QAPI schema files and registered in the QMP command list. When a command is received:

1. The JSON is parsed into a `QDict`
2. The command is looked up in the command registry
3. Arguments are validated
4. The command handler is called
5. The response is formatted as JSON and sent back

Events follow a similar path in reverse, with events generated by QEMU being formatted as JSON and sent to connected QMP clients.

Sources: [qapi-schema.json:94-230]()), [monitor.c:402-524]()), [qapi/event.json:1-50]())

## Event System

The monitor provides an event system for asynchronous notifications:

### Event Generation and Delivery

1. Events are generated by various subsystems using `qmp_event_set_func_emit`
2. Events are optionally rate-limited to prevent flooding
3. Events are formatted as JSON and delivered to QMP clients

```mermaid
flowchart TD
    A["Subsystem (Block, CPU, etc.)"] --> B["Generate Event"]
    B --> C["Event Rate Limiting"]
    C --> D{"Rate Limit\nExceeded?"}
    D -- "Yes" --> E["Queue Event"]
    D -- "No" --> F["Format as JSON"]
    E --> G["Timer Expiry"]
    G --> F
    F --> H["Deliver to QMP Clients"]
```

Important events include:
- VM state changes (`SHUTDOWN`, `RESET`, `STOP`, `RESUME`)
- Device changes (`DEVICE_DELETED`)
- Block device events
- Error notifications

Sources: [monitor.c:402-524]()), [qapi/event.json:8-230]())

## Block Device Management

The monitor system provides commands for managing block devices, both through HMP and QMP.

### Block Device Information

The `query-block` command in QMP and `info block` in HMP retrieve information about block devices:

```mermaid
classDiagram
    class BlockInfo {
        string device
        bool removable
        bool locked
        BlockDeviceInfo inserted
        BlockDeviceIoStatus io-status
    }

    class BlockDeviceInfo {
        string file
        string node-name
        bool ro
        string drv
        string backing_file
        BlockdevCacheInfo cache
        ImageInfo image
    }

    BlockInfo "1" --> "0..1" BlockDeviceInfo: inserted
    BlockDeviceInfo "1" --> "1" ImageInfo: image
```

Sources: [qapi/block-core.json:456-556]()), [block/qapi.c:37-154]())

### Block Device Operations

Common block device operations include:
- Getting information (`query-block`)
- Creating and managing snapshots
- Resizing block devices
- Committing changes

Sources: [blockdev.c:250-290]()), [block/qapi.c:155-250]())

## Practical Usage

### HMP Examples:

```
info block               # Display information about block devices
stop                     # Pause VM execution
cont                     # Resume VM execution
device_add ...           # Add a device
savevm my_snapshot       # Create a VM snapshot
```

### QMP Examples:

```json
{"execute": "query-status"}
{"execute": "stop"}
{"execute": "cont"}
{"execute": "device_add", "arguments": {...}}
{"execute": "query-block"}
```

Sources: [hmp-commands.hx:380-450]()), [qapi-schema.json:300-500]())

## PANDA-Specific Extensions

PANDA extends the standard QEMU monitor with additional commands for record/replay and plugin management:

- Record/replay commands: `begin_record`, `end_record`, `begin_replay`, `end_replay`
- Plugin commands: `panda_load_plugin`, `panda_unload_plugin`, `panda_list_plugins`, `panda_plugin_cmd`

PANDA also provides a special Monitor instance accessible via `panda_mon` for internal use by PANDA systems.

Sources: [hmp.h:142-153]()), [monitor.c:231-232]())

This comprehensive overview provides the key information needed to understand and work with the monitor and management interfaces in PANDA/QEMU. For more details on specific commands, refer to the QAPI schema files and HMP command definitions.

---

# Page: User Mode Emulation

# User Mode Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bsd-user/bsd-mman.h](bsd-user/bsd-mman.h)
- [bsd-user/bsdload.c](bsd-user/bsdload.c)
- [bsd-user/elfload.c](bsd-user/elfload.c)
- [bsd-user/freebsd/strace.list](bsd-user/freebsd/strace.list)
- [bsd-user/main.c](bsd-user/main.c)
- [bsd-user/mmap.c](bsd-user/mmap.c)
- [bsd-user/qemu.h](bsd-user/qemu.h)
- [bsd-user/signal.c](bsd-user/signal.c)
- [bsd-user/strace.c](bsd-user/strace.c)
- [bsd-user/syscall.c](bsd-user/syscall.c)
- [bsd-user/syscall_defs.h](bsd-user/syscall_defs.h)
- [bsd-user/uaccess.c](bsd-user/uaccess.c)
- [include/exec/user/thunk.h](include/exec/user/thunk.h)
- [linux-user/elfload.c](linux-user/elfload.c)
- [linux-user/flatload.c](linux-user/flatload.c)
- [linux-user/ioctls.h](linux-user/ioctls.h)
- [linux-user/linux_loop.h](linux-user/linux_loop.h)
- [linux-user/linuxload.c](linux-user/linuxload.c)
- [linux-user/main.c](linux-user/main.c)
- [linux-user/mmap.c](linux-user/mmap.c)
- [linux-user/qemu.h](linux-user/qemu.h)
- [linux-user/signal.c](linux-user/signal.c)
- [linux-user/strace.c](linux-user/strace.c)
- [linux-user/strace.list](linux-user/strace.list)
- [linux-user/syscall.c](linux-user/syscall.c)
- [linux-user/syscall_defs.h](linux-user/syscall_defs.h)
- [linux-user/syscall_types.h](linux-user/syscall_types.h)
- [linux-user/target_flat.h](linux-user/target_flat.h)
- [linux-user/uaccess.c](linux-user/uaccess.c)
- [linux-user/vm86.c](linux-user/vm86.c)
- [thunk.c](thunk.c)

</details>



User Mode Emulation is a core feature of QEMU and PANDA that allows user-space applications compiled for one architecture to run on a different host architecture. Unlike full system emulation, which emulates an entire computer system including hardware, user mode emulation focuses solely on executing foreign binaries by translating system calls, handling signals, and managing memory access between the target program and the host system.

This page describes the architecture and implementation of user mode emulation in PANDA, covering how it loads and executes programs, handles system calls, and manages memory for target applications.

## Architecture Overview

User mode emulation consists of several interrelated components that work together to run foreign binaries:

```mermaid
graph TD
    subgraph "Program Execution Flow"
        Binary["Binary Loader"]
        CPUInit["CPU Initialization"]
        ExecLoop["Execution Loop"]
        Signals["Signal Handling"]
        Syscalls["System Call Translation"]
        Memory["Memory Management"]
        
        Binary --> CPUInit
        CPUInit --> ExecLoop
        ExecLoop --> |"Exception"| Signals
        ExecLoop --> |"System Call"| Syscalls
        ExecLoop --> |"Memory Access"| Memory
        Signals --> ExecLoop
        Syscalls --> ExecLoop
        Memory --> ExecLoop
    end
    
    subgraph "Host System"
        HostOS["Host OS Services"]
        Syscalls --> HostOS
        HostOS --> Signals
    end
```

Sources: [linux-user/main.c](), [linux-user/syscall.c](), [linux-user/signal.c](), [linux-user/mmap.c]()

## Binary Loading and Initialization

The binary loading process is the first step in user mode emulation:

1. The executable file (typically ELF format) is parsed and loaded into memory
2. Memory segments for code, data, heap, and stack are allocated
3. The CPU state is initialized with appropriate register values
4. The entry point is set to begin execution

```mermaid
flowchart TD
    BinaryFile["Target Binary File"]
    LoadExec["Load Executable"]
    ParseELF["Parse ELF Headers"]
    MapSegments["Map Memory Segments"]
    SetupArgs["Setup Arguments & Environment"]
    InitCPU["Initialize CPU State"]
    StartExec["Start Execution"]
    
    BinaryFile --> LoadExec
    LoadExec --> ParseELF
    ParseELF --> MapSegments
    MapSegments --> SetupArgs
    SetupArgs --> InitCPU
    InitCPU --> StartExec
    
    subgraph "Memory Layout"
        Code["Code Segment"]
        Data["Data Segment"]
        BSS["BSS Segment"]
        Heap["Heap"]
        Stack["Stack"]
        
        MapSegments --> Code
        MapSegments --> Data
        MapSegments --> BSS
        MapSegments --> Heap
        MapSegments --> Stack
    end
```

Sources: [linux-user/elfload.c](), [linux-user/linuxload.c](), [linux-user/flatload.c]()

### Key Data Structures for Binary Loading

The binary loading process populates several important data structures:

- `struct linux_binprm`: Holds information needed during binary loading
- `struct image_info`: Contains details about the loaded binary such as segment addresses
- `TaskState`: Represents the state of a running process

Sources: [linux-user/qemu.h:32-63](), [linux-user/qemu.h:96-153]()

## CPU Execution Loop

The core of user mode emulation is the CPU execution loop, which executes target code, handles exceptions, and processes system calls and signals.

```mermaid
flowchart LR
    Start["Start Execution"]
    Exec["CPU Execute Block"]
    Exception["Exception Handler"]
    SysCall["System Call Handler"]
    Signal["Signal Handler"]
    NextBlock["Next Block"]
    Exit["Exit"]
    
    Start --> Exec
    
    Exec --> |"No Exception"| NextBlock
    Exec --> |"Syscall"| SysCall
    Exec --> |"Signal"| Signal
    Exec --> |"Other Exception"| Exception
    
    SysCall --> |"Return"| NextBlock
    Signal --> |"Return"| NextBlock
    Exception --> |"Return"| NextBlock
    Exception --> |"Cannot Handle"| Exit
    
    NextBlock --> Exec
```

Architecture-specific implementations of the CPU loop handle different exceptions, traps, and system call conventions. For example, on ARM:

```mermaid
flowchart TD
    Start["CPU Loop Start"]
    Exec["Execute Instructions"]
    Trap["Trap/Exception"]
    
    Start --> Exec
    Exec --> |"Exception"| Trap
    
    subgraph "ARM Exception Types"
        SWI["EXCP_SWI (Syscall)"]
        DABORT["EXCP_DATA_ABORT"]
        UNDEF["EXCP_UDEF (Undefined Instruction)"]
        BKPT["EXCP_BKPT (Breakpoint)"]
    end
    
    Trap --> SWI
    Trap --> DABORT
    Trap --> UNDEF
    Trap --> BKPT
    
    SWI --> |"Handle Syscall"| Exec
    DABORT --> |"Handle Memory Exception"| Exec
    UNDEF --> |"Handle Invalid Instruction"| Exec
    BKPT --> |"Handle Breakpoint"| Exec
```

Sources: [linux-user/main.c:559-779]() for ARM implementation, [linux-user/main.c:202-371]() for x86 implementation

## System Call Handling

System calls provide the interface between user applications and the operating system. In user mode emulation, target system calls must be translated to equivalent host system calls.

```mermaid
flowchart TD
    TargetSyscall["Target System Call"]
    Translate["Translate System Call"]
    ConvertArgs["Convert Arguments"]
    HostSyscall["Host System Call"]
    ConvertResult["Convert Result"]
    ReturnResult["Return Result to Target"]
    
    TargetSyscall --> Translate
    Translate --> ConvertArgs
    ConvertArgs --> HostSyscall
    HostSyscall --> ConvertResult
    ConvertResult --> ReturnResult
    
    subgraph "Syscall Translation Process"
        SyscallTable["System Call Mapping Table"]
        ArgConversion["Argument Type Conversion"]
        AddrTranslation["Address Translation"]
        ErrnoMap["Error Code Mapping"]
        
        Translate --> SyscallTable
        ConvertArgs --> ArgConversion
        ConvertArgs --> AddrTranslation
        ConvertResult --> ErrnoMap
    end
```

The system call handling code is extensive, with most of the logic in `do_syscall()` function. Each target system call is mapped to a host system call, with appropriate argument and result conversions.

Sources: [linux-user/syscall.c](), [linux-user/syscall_defs.h]()

### Errno Handling

One important aspect of system call translation is error code handling. Different operating systems and architectures may use different error codes, so these need to be translated between target and host:

```c
static inline int host_to_target_errno(int err)
{
    if (err >= 0 && err < ERRNO_TABLE_SIZE &&
        host_to_target_errno_table[err]) {
        return host_to_target_errno_table[err];
    }
    return err;
}
```

Sources: [linux-user/syscall.c:806-813]()

## Memory Management

Memory management in user mode emulation involves translating between target and host virtual addresses and managing memory protection.

```mermaid
flowchart LR
    TargetAddr["Target Virtual Address"]
    Translation["Address Translation"]
    HostAddr["Host Virtual Address"]
    
    TargetAddr --> Translation
    Translation --> HostAddr
    
    subgraph "Translation Functions"
        G2H["g2h() - Guest to Host"]
        H2G["h2g() - Host to Guest"]
        
        G2H --> Translation
        H2G --> Translation
    end
    
    subgraph "Memory Operations"
        MMAP["mmap"]
        BRK["brk"]
        PROTECT["mprotect"]
        
        MMAP --> Translation
        BRK --> Translation
        PROTECT --> Translation
    end
```

The `mmap` system call is particularly important as it handles memory allocation for the target application. The implementation in `target_mmap()` translates between target and host memory regions.

Sources: [linux-user/mmap.c](), [linux-user/syscall.c:1050-1107]() for the `do_brk` implementation

### Guest Base

User mode emulation can use a "guest base" address to separate the target address space from the host address space. This allows target programs to use addresses that might conflict with the host, by offsetting the entire target address space.

```mermaid
flowchart TB
    subgraph "Without Guest Base"
        direction TB
        Host1["Host Address Space"]
        Target1["Target Address Space"]
        
        Host1 --- |"Overlap"| Target1
    end
    
    subgraph "With Guest Base"
        direction TB
        Host2["Host Address Space"]
        Target2["Target Address Space"]
        GuestBase["Guest Base"]
        
        Target2 --- GuestBase
        GuestBase --- |"Offset"| Host2
    end
```

Sources: [linux-user/main.c:49-52](), [linux-user/mmap.c]()

## Signal Handling

Signal handling translates signals between the host and target, ensuring that signals are properly delivered to the target application.

```mermaid
flowchart TD
    HostSignal["Host Signal"]
    TranslateSignal["Translate Signal Number"]
    ConvertSiginfo["Convert Signal Information"]
    QueueSignal["Queue Signal for Target"]
    DeliverSignal["Deliver Signal to Target"]
    
    HostSignal --> TranslateSignal
    TranslateSignal --> ConvertSiginfo
    ConvertSiginfo --> QueueSignal
    QueueSignal --> DeliverSignal
    
    subgraph "Signal Conversion"
        SigTable["Signal Mapping Table"]
        SigInfoConv["siginfo_t Conversion"]
        SigMaskConv["Signal Mask Conversion"]
        
        TranslateSignal --> SigTable
        ConvertSiginfo --> SigInfoConv
        ConvertSiginfo --> SigMaskConv
    end
```

The `host_signal_handler()` function is called when the host receives a signal, and then translates and queues it for delivery to the target.

Sources: [linux-user/signal.c:630-684]()

## Operating System Support

User mode emulation has different implementations for different target operating systems:

| Target OS | Implementation Directory | Key Files |
|-----------|--------------------------|-----------|
| Linux     | linux-user/             | syscall.c, signal.c, mmap.c |
| FreeBSD   | bsd-user/              | freebsd/syscall.c, signal.c, mmap.c |
| OpenBSD   | bsd-user/              | openbsd/syscall.c, signal.c |

Each implementation handles the specific system calls, signal numbers, and other OS-specific details of the target operating system.

Sources: [linux-user/](), [bsd-user/]()

## Architecture Support

User mode emulation supports multiple target architectures, with architecture-specific code handling the details of each:

```mermaid
flowchart TD
    UserMode["User Mode Emulation"]
    
    UserMode --> ARM["ARM Implementation"]
    UserMode --> X86["x86 Implementation"]
    UserMode --> MIPS["MIPS Implementation"]
    UserMode --> PowerPC["PowerPC Implementation"]
    UserMode --> SPARC["SPARC Implementation"]
    UserMode --> Other["Other Architectures"]
    
    subgraph "Architecture-Specific Components"
        RegState["Register State"]
        SyscallConv["System Call Conventions"]
        ExceptionHandling["Exception Handling"]
        MemoryModel["Memory Model"]
        
        ARM --> RegState
        ARM --> SyscallConv
        ARM --> ExceptionHandling
        ARM --> MemoryModel
    end
```

The CPU initialization and execution loop are implemented differently for each architecture to handle architecture-specific details. For example, ARM and x86 have separate implementations in main.c.

Sources: [linux-user/main.c:374-857](), [linux-user/elfload.c:114-540]()

## Summary

User mode emulation in PANDA provides a powerful way to run binaries compiled for different architectures and operating systems. By translating system calls, handling signals, and managing memory, it creates a compatible environment for target applications without the overhead of full system emulation.

The implementation is modular, with architecture-specific and OS-specific components that handle the details of each target platform. This flexibility allows PANDA to support a wide range of target applications across different architectures and operating systems.

---

# Page: Display and Input

# Display and Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/baum.c](backends/baum.c)
- [backends/msmouse.c](backends/msmouse.c)
- [backends/testdev.c](backends/testdev.c)
- [hw/bt/hci-csr.c](hw/bt/hci-csr.c)
- [include/sysemu/char.h](include/sysemu/char.h)
- [include/ui/console.h](include/ui/console.h)
- [spice-qemu-char.c](spice-qemu-char.c)
- [ui/cocoa.m](ui/cocoa.m)
- [ui/console.c](ui/console.c)
- [ui/curses.c](ui/curses.c)
- [ui/curses_keys.h](ui/curses_keys.h)
- [ui/gtk.c](ui/gtk.c)
- [ui/sdl.c](ui/sdl.c)
- [ui/x_keymap.h](ui/x_keymap.h)

</details>



This page documents the display and input subsystems in PANDA/QEMU, which handle graphical output rendering and user input processing. These components create the interface between the emulated system and the host user, facilitating visual output from the guest and enabling user interaction via keyboard, mouse, and other input methods.

For information about record and replay of these interactions, see [PANDA Extensions](#11).

## Architecture Overview

The display and input architecture in PANDA/QEMU follows a modular design with clearly separated components for display management, rendering, and input handling.

```mermaid
graph TD
    subgraph "Guest System"
        GuestOS["Guest OS"]
        GfxHardware["Emulated Graphics Hardware"]
        InputDevices["Emulated Input Devices"]
    end

    subgraph "QEMU/PANDA Core"
        DisplayState["DisplayState<br/>(Central Manager)"]
        QemuConsole["QemuConsole<br/>(Console Instances)"]
        DisplaySurface["DisplaySurface<br/>(Rendering Surface)"]
        InputHandler["Input Event System"]
    end

    subgraph "UI Backends"
        DCL["DisplayChangeListener<br/>(UI Backend Interface)"]
        GTK["GTK UI"]
        SDL["SDL UI"]
        Cocoa["Cocoa UI (macOS)"]
        Curses["Curses UI (text)"]
        VNC["VNC Server"]
    end

    GuestOS --> GfxHardware
    GuestOS --> InputDevices
    
    GfxHardware --> QemuConsole
    InputDevices <-- InputHandler
    
    DisplayState --> QemuConsole
    QemuConsole --> DisplaySurface
    
    DisplayState --> DCL
    
    DCL --> GTK
    DCL --> SDL
    DCL --> Cocoa
    DCL --> Curses
    DCL --> VNC
    
    GTK --> InputHandler
    SDL --> InputHandler
    Cocoa --> InputHandler
    Curses --> InputHandler
    VNC --> InputHandler
```

Sources:
- [ui/console.h:168-177]()
- [ui/console.c:117-166]()
- [ui/gtk.c:130-183]()

## Display Subsystem

The display subsystem is responsible for rendering the visual output of the emulated system to the host. It consists of several key components:

### DisplayState

The `DisplayState` is the central manager of the display subsystem. It maintains a list of display change listeners and handles display refreshing.

```c
struct DisplayState {
    QEMUTimer *gui_timer;
    uint64_t last_update;
    uint64_t update_interval;
    bool refreshing;
    bool have_gfx;
    bool have_text;
    QLIST_HEAD(, DisplayChangeListener) listeners;
};
```

The DisplayState manages refresh timers and coordinates updates across all consoles.

### QemuConsole

A `QemuConsole` represents a single display output from the emulated system. QEMU supports multiple console types:

- `GRAPHIC_CONSOLE`: For graphical output (framebuffer)
- `TEXT_CONSOLE`: For text-based consoles
- `TEXT_CONSOLE_FIXED_SIZE`: For text consoles with fixed dimensions

Each console has its own display surface and can be connected to a specific device (like a video card) in the emulated system.

### DisplaySurface

The `DisplaySurface` is the actual drawing surface where graphics are rendered. It wraps a pixman image, which handles the pixel data and format conversions.

```c
struct DisplaySurface {
    pixman_format_code_t format;
    pixman_image_t *image;
    uint8_t flags;
    /* Additional OpenGL-related fields may be present */
};
```

### Update Flow

The display update process follows a specific flow from guest graphics changes to host display:

```mermaid
sequenceDiagram
    participant GuestHW as "Guest Graphics Hardware"
    participant Console as "QemuConsole"
    participant Surface as "DisplaySurface"
    participant DCL as "DisplayChangeListener"
    participant UI as "UI Backend"
    
    GuestHW->>Console: graphic_hw_update()
    Console->>Surface: Update surface data
    Console->>DCL: dpy_gfx_update(x,y,w,h)
    DCL->>UI: Backend-specific rendering
    UI->>UI: Render to host window
```

Sources:
- [ui/console.c:257-265]()
- [ui/console.c:442-494]()
- [ui/console.h:126-144]()

## DisplayChangeListener Interface

The `DisplayChangeListener` (DCL) is the key interface that connects the QEMU core display system to various UI backends. Each backend (GTK, SDL, Cocoa, etc.) implements this interface to handle display updates.

```c
struct DisplayChangeListenerOps {
    const char *dpy_name;

    void (*dpy_refresh)(DisplayChangeListener *dcl);
    void (*dpy_gfx_update)(DisplayChangeListener *dcl, int x, int y, int w, int h);
    void (*dpy_gfx_switch)(DisplayChangeListener *dcl, DisplaySurface *new_surface);
    bool (*dpy_gfx_check_format)(DisplayChangeListener *dcl, pixman_format_code_t format);

    /* Text console support */
    void (*dpy_text_cursor)(DisplayChangeListener *dcl, int x, int y);
    void (*dpy_text_resize)(DisplayChangeListener *dcl, int w, int h);
    void (*dpy_text_update)(DisplayChangeListener *dcl, int x, int y, int w, int h);

    /* Mouse handling */
    void (*dpy_mouse_set)(DisplayChangeListener *dcl, int x, int y, int on);
    void (*dpy_cursor_define)(DisplayChangeListener *dcl, QEMUCursor *cursor);

    /* Optional OpenGL support */
    /* ... OpenGL-related functions ... */
};
```

This interface handles:
- Graphics updates and surface switching
- Text console rendering and cursor positioning
- Mouse cursor display and positioning
- Optional OpenGL acceleration for rendering

Sources:
- [ui/console.h:183-226]()
- [ui/gtk.c:642-650]()
- [ui/sdl.c:75-100]()

## Input Subsystem

The input subsystem handles keyboard, mouse, and other input devices, translating host input events into a format the guest can understand.

### Input Event Flow

```mermaid
flowchart LR
    subgraph "Host System"
        HostEvent["Host Input Event"]
    end
    
    subgraph "UI Backend"
        EventCapture["Event Capture<br/>(GTK/SDL/Cocoa)"]
        KeyMapping["Key Mapping"]
    end
    
    subgraph "QEMU Core"
        InputQueue["Input Event Queue"]
        EventProcessing["Event Processing"]
    end
    
    subgraph "Guest System"
        GuestDevice["Guest Input Device"]
        GuestOS["Guest OS"]
    end
    
    HostEvent --> EventCapture
    EventCapture --> KeyMapping
    KeyMapping --> InputQueue
    InputQueue --> EventProcessing
    EventProcessing --> GuestDevice
    GuestDevice --> GuestOS
```

### Keyboard Input Handling

Keyboard input is processed in several stages:

1. The UI backend (GTK, SDL, etc.) captures native key events
2. These are mapped to QEMU key codes using backend-specific mapping tables
3. QEMU key codes are translated to guest-specific key codes
4. Events are queued and sent to the appropriate guest device

Each UI backend has its own key mapping implementation:
- GTK uses a mapping function in `gtk.c`
- SDL implements mapping in `sdl.c`
- Cocoa defines a mapping table in `cocoa.m`
- Curses provides text-mode mapping in `curses_keys.h`

Sources:
- [ui/gtk.c:1102-1157]()
- [ui/sdl.c:312-359]()
- [ui/cocoa.m:79-211]()

### Mouse Input Handling

Mouse input handling depends on whether the guest expects absolute coordinates (like touchscreens) or relative movements:

- **Absolute mode**: Cursor positions are mapped directly to guest coordinates
- **Relative mode**: Mouse movements are translated to relative deltas

The system also supports pointer grabbing (capturing the mouse within the QEMU window) for relative mode.

#### Pointer Grabbing

Pointer grabbing is essential for relative mouse mode, as it allows capturing mouse movements even when the cursor would otherwise leave the window.

```mermaid
stateDiagram-v2
    [*] --> Ungrabbed
    Ungrabbed --> Grabbed: User clicks in window<br/>or explicit grab request
    Grabbed --> Ungrabbed: User presses<br/>host key combination
    
    state Grabbed {
        [*] --> RelativeMode
        [*] --> AbsoluteMode
        RelativeMode: Mouse movements sent as deltas
        AbsoluteMode: Mouse positions mapped to coordinates
    }
```

Each UI backend implements its own pointer grabbing mechanism:
- GTK: `gd_grab_pointer` and `gd_ungrab_pointer`
- SDL: `sdl_grab_start` and `sdl_grab_end`
- Cocoa: `grabMouse` and `ungrabMouse`

Sources:
- [ui/gtk.c:194-197]()
- [ui/gtk.c:877-985]()
- [ui/sdl.c:417-454]()
- [ui/cocoa.m:251-269]()

## UI Backends

PANDA/QEMU supports multiple UI backends, each providing a different user experience:

### GTK Backend

GTK provides a full-featured graphical interface with:
- Menu bar with VM controls
- Support for multiple tabs/windows
- Clipboard integration
- Scaling and zoom options
- Fullscreen mode

The GTK backend implements the DisplayChangeListener interface with functions like `gd_update`, `gd_refresh`, and `gd_mouse_set`.

### SDL Backend

SDL offers a lighter-weight alternative focused on performance:
- Direct hardware acceleration
- Fullscreen support
- Simple interface without many GUI elements
- Cross-platform compatibility

### Cocoa Backend (macOS)

The Cocoa backend provides native macOS integration:
- Native macOS look and feel
- macOS-specific keyboard handling
- Retina display support
- Native window management

### Curses Backend

Curses offers a text-based interface for terminal environments:
- Works in terminal-only environments
- Text-based display with limited graphics capabilities
- Keyboard-focused interface
- Low bandwidth requirements

### VNC Backend

QEMU can also export displays via VNC:
- Remote access to VM displays
- Password protection
- Multiple client connections
- Works headlessly (without a local display)

Sources:
- [ui/gtk.c]()
- [ui/sdl.c]()
- [ui/cocoa.m]()
- [ui/curses.c]()

## Display Console Management

QEMU can manage multiple consoles for different display outputs from the guest:

```mermaid
classDiagram
    class DisplayState {
        +QEMUTimer* gui_timer
        +QLIST_HEAD listeners
        +refresh()
        +update()
    }
    
    class QemuConsole {
        +int index
        +console_type_t type
        +DisplaySurface* surface
        +GraphicHwOps* hw_ops
        +update()
        +resize()
    }
    
    class DisplayChangeListener {
        +DisplayChangeListenerOps* ops
        +DisplayState* ds
        +QemuConsole* con
    }
    
    DisplayState "1" --> "*" QemuConsole: manages
    DisplayState "1" --> "*" DisplayChangeListener: notifies
    DisplayChangeListener "*" --> "1" QemuConsole: monitors
```

Key functions for console management:
- `qemu_console_lookup_by_index`: Find a console by its index
- `console_select`: Switch the active console
- `graphic_hw_update`: Trigger a display update
- `dpy_gfx_update`: Update a specific region of the display

Sources:
- [ui/console.c:181-191]()
- [ui/console.h:386-410]()

## Programmatic Interface

The display and input subsystems provide APIs for programmatic interaction:

### Display API

| Function | Purpose |
|----------|---------|
| `qemu_console_lookup_by_index` | Get a console by its index |
| `graphic_hw_update` | Update the display for a console |
| `graphic_hw_invalidate` | Mark the entire console as needing redraw |
| `dpy_gfx_update` | Update a specific region of the display |

### Input API

| Function | Purpose |
|----------|---------|
| `qemu_input_event_send_key_qcode` | Send a key event using QEMU key code |
| `qemu_input_queue_btn` | Queue a mouse button event |
| `qemu_input_queue_abs` | Queue an absolute mouse position event |
| `qemu_input_queue_rel` | Queue a relative mouse movement event |
| `qemu_input_event_sync` | Process all queued input events |

Sources:
- [ui/console.h:381-410]()
- [ui/input.h]()

## Special Character Devices

Special character devices provide additional input/output capabilities:

### Braille Device

The Baum Braille device allows connecting QEMU to braille displays using the BrlAPI:
- Provides accessibility for visually impaired users
- Translates screen content to braille cells
- Handles specialized braille input

### Microsoft Serial Mouse

The Microsoft Serial Mouse emulation allows guest systems to interact with a virtual serial mouse:
- Emulates a Microsoft serial mouse protocol device
- Translates host mouse input to the serial protocol
- Useful for older operating systems without modern mouse support

Sources:
- [backends/baum.c]()
- [backends/msmouse.c]()

## Conclusion

The display and input subsystems in PANDA/QEMU provide a flexible and extensible architecture for interaction with emulated systems. The modular design allows for multiple UI backends, each catering to different use cases and platforms.

These subsystems are critical for both normal QEMU usage and for PANDA's dynamic analysis capabilities, as they provide the primary interface for users to interact with and observe the behavior of emulated systems.

---

# Page: Migration Subsystem

# Migration Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch_init.c](arch_init.c)
- [block/snapshot.c](block/snapshot.c)
- [docs/migration.txt](docs/migration.txt)
- [include/block/snapshot.h](include/block/snapshot.h)
- [include/migration/migration.h](include/migration/migration.h)
- [include/migration/postcopy-ram.h](include/migration/postcopy-ram.h)
- [include/migration/vmstate.h](include/migration/vmstate.h)
- [include/qemu/queue.h](include/qemu/queue.h)
- [include/sysemu/arch_init.h](include/sysemu/arch_init.h)
- [include/sysemu/sysemu.h](include/sysemu/sysemu.h)
- [migration/block.c](migration/block.c)
- [migration/migration.c](migration/migration.c)
- [migration/postcopy-ram.c](migration/postcopy-ram.c)
- [migration/ram.c](migration/ram.c)
- [migration/savevm.c](migration/savevm.c)
- [migration/trace-events](migration/trace-events)
- [migration/vmstate.c](migration/vmstate.c)
- [trace-events](trace-events)

</details>



The Migration Subsystem provides functionality for transferring the execution of a virtual machine (VM) from one QEMU/PANDA instance to another while minimizing downtime. This capability is critical for load balancing, hardware maintenance, and high availability in virtualized environments.

## Architecture Overview

The migration subsystem is built around several key components that work together to efficiently transfer VM state between hosts.

```mermaid
graph TD
    subgraph "Source VM"
        MigState["MigrationState\nmigrate_get_current()"]
        SaveVM["SaveVM Handlers\nregister_savevm()"]
        RAMMigration["RAM Migration\nram_save_queue_pages()"]
        BlockMigration["Block Migration\nblk_mig_active()"]
        PostcopySource["Postcopy Source\npostcopy_ram_supported_by_host()"]
        QEMUFile["QEMUFile Interface\nqemu_fopen_ops()"]
    end
    
    subgraph "Transport Mechanisms"
        TCP["TCP Migration\ntcp_start_outgoing_migration()"]
        Unix["Unix Socket Migration\nunix_start_outgoing_migration()"]
        Exec["Exec Migration\nexec_start_outgoing_migration()"]
        FD["FD Migration\nfd_start_outgoing_migration()"]
    end
    
    subgraph "Destination VM"
        MIS["MigrationIncomingState\nmigration_incoming_get_current()"]
        LoadVM["LoadVM Handlers\nqemu_loadvm_state()"]
        RAMLoad["RAM Loading\nqemu_get_buffer()"]
        BlockLoad["Block Loading\nblk_mig_active()"]
        PostcopyDest["Postcopy Destination\npostcopy_ram_incoming_init()"]
        DQFile["QEMUFile Interface\nqemu_fopen_ops()"]
    end
    
    MigState --> SaveVM
    MigState --> RAMMigration
    MigState --> BlockMigration
    MigState --> PostcopySource
    
    SaveVM --> QEMUFile
    RAMMigration --> QEMUFile
    BlockMigration --> QEMUFile
    PostcopySource --> QEMUFile
    
    QEMUFile --> TCP
    QEMUFile --> Unix
    QEMUFile --> Exec
    QEMUFile --> FD
    
    TCP --> DQFile
    Unix --> DQFile
    Exec --> DQFile
    FD --> DQFile
    
    DQFile --> MIS
    MIS --> LoadVM
    MIS --> RAMLoad
    MIS --> BlockLoad
    MIS --> PostcopyDest
```

Sources: [migration/migration.c](), [migration/savevm.c](), [migration/ram.c](), [migration/block.c](), [migration/postcopy-ram.c](), [include/migration/migration.h]()

### Core Components

1. **MigrationState**: Structure that tracks migration progress and parameters on the source VM.
2. **MigrationIncomingState**: Structure that manages incoming migration on the destination VM.
3. **QEMUFile**: Provides an abstraction layer for data transfer, independent of the transport mechanism.
4. **SaveVM/LoadVM**: Framework for saving and loading device state.
5. **RAM Migration**: Handles memory state transfer with various optimizations.
6. **Block Migration**: Handles disk state transfer.
7. **Postcopy Migration**: Specialized migration technique that transfers execution before completing data transfer.

## Migration State Machine

The migration process is managed by a state machine, with transitions handled by the `migrate_set_state()` function.

```mermaid
stateDiagram-v2
    [*] --> NONE: "Initial state"
    NONE --> SETUP: "migrate_set_state()"
    SETUP --> ACTIVE: "migrate_set_state()"
    ACTIVE --> COMPLETED: "migrate_set_state()"
    ACTIVE --> FAILED: "migrate_set_state()"
    ACTIVE --> CANCELLED: "migrate_set_state()"
    ACTIVE --> POSTCOPY_ACTIVE: "migrate_set_state()"
    POSTCOPY_ACTIVE --> COMPLETED: "migrate_set_state()"
    POSTCOPY_ACTIVE --> FAILED: "migrate_set_state()"
```

Sources: [migration/migration.c:943-949]()

| State | Description |
|-------|-------------|
| NONE | No migration in progress |
| SETUP | Migration initiated, preparing resources |
| ACTIVE | Actively transferring data (precopy phase) |
| POSTCOPY_ACTIVE | VM running on destination, pages transferred on demand |
| COMPLETED | Migration successfully completed |
| FAILED | Migration failed |
| CANCELLED | Migration was cancelled |

## Migration Types

QEMU supports several transport mechanisms for migration:

| Type | Description | Implementation |
|------|-------------|----------------|
| TCP | Uses TCP sockets | `tcp_start_outgoing_migration()` |
| Unix | Uses Unix domain sockets | `unix_start_outgoing_migration()` |
| Exec | Uses the stdin/stdout of a process | `exec_start_outgoing_migration()` |
| FD | Uses a provided file descriptor | `fd_start_outgoing_migration()` |
| RDMA | Uses RDMA for high performance | `rdma_start_outgoing_migration()` |

Sources: [migration/migration.c:313-335](), [include/migration/migration.h:229-250]()

## Migration Process Flow

The overall migration process follows this sequence:

```mermaid
flowchart TD
    Start([Start Migration]) --> InitMigState[Initialize MigrationState]
    InitMigState --> SetupChannel["Setup Migration Channel\nmigrate_fd_connect()"] 
    SetupChannel --> SaveVMHeader["Save VM Header\nqemu_savevm_state_begin()"]
    SaveVMHeader --> IterativeCopy["Iterative Copy\nqemu_savevm_state_iterate()"]
    
    IterativeCopy --> ConvergeCheck{"Convergence?\nram_bytes_remaining()"}
    ConvergeCheck -- No --> ThrottleCheck{"Need Throttling?\nAutoconverge"}
    ThrottleCheck -- Yes --> Throttle["Throttle VM\nmig_throttle_guest_down()"]
    Throttle --> IterativeCopy
    ThrottleCheck -- No --> IterativeCopy
    
    ConvergeCheck -- Yes --> Downtime["Pause VM\nvm_stop(RUN_STATE_SAVE_VM)"]
    Downtime --> FinalCopy["Final Copy\nqemu_savevm_state_complete_precopy()"]
    FinalCopy --> SwitchExecution["Switch Execution\nprocess_incoming_migration_co()"]
    SwitchExecution --> End([End Migration])
    
    ConvergeCheck -- "Use Postcopy" --> StartPostcopy["Start Postcopy\nqemu_savevm_send_postcopy_advise()"]
    StartPostcopy --> TransferMinState["Transfer Minimal State"]
    TransferMinState --> SwitchToDestination["Switch to Destination\nqemu_savevm_send_postcopy_run()"]
    SwitchToDestination --> ServeFaults["Serve Page Faults\nmigrate_send_rp_req_pages()"]
    ServeFaults --> BackgroundTransfer["Background Transfer\nram_postcopy_send_discard_bitmap()"]
    BackgroundTransfer --> End
```

Sources: [migration/migration.c:919-937](), [migration/migration.c:967-982](), [migration/ram.c]()

## Migration Techniques

### Precopy Migration

The traditional migration approach:

1. VM continues running on the source, accumulating changes to memory
2. Memory pages are iteratively copied to the destination
3. Dirty page tracking identifies pages that changed since the last iteration
4. When the rate of dirty pages becomes manageable, the VM is briefly paused
5. Final dirty pages are transferred
6. Execution resumes on the destination

Sources: [migration/ram.c:540-562](), [migration/ram.c:617-639]()

### Postcopy Migration

An alternative approach that reduces downtime:

1. VM runs on the source while initial setup occurs
2. Minimal state is transferred to destination
3. VM is paused on source and immediately resumed on destination
4. When the destination accesses a memory page not yet transferred, it generates a fault
5. Fault handler requests the missing page from the source
6. Pages are also proactively transferred in the background

Postcopy dramatically reduces migration downtime but at the cost of increased risk - if the migration fails midway, VM state recovery may be impossible.

Sources: [migration/postcopy-ram.c:196-206](), [migration/postcopy-ram.c:410-472]()

## Implementation Details

### Key Data Structures

#### MigrationState (for outgoing migration)

```c
struct MigrationState {
    int state;                     // Current migration state
    size_t bytes_xfer;             // Bytes transferred so far
    size_t xfer_limit;             // Transfer limit per iteration
    MigrationParameters parameters; // Migration parameters
    uint64_t ram_bytes_remaining;  // RAM bytes still to transfer
    QEMUFile *to_dst_file;         // Output file for migration data
    bool enabled_capabilities[MIGRATION_CAPABILITY__MAX]; // Enabled capabilities
    bool start_postcopy;           // Flag to trigger postcopy
    Error *error;                  // Error information if migration fails
    // ... other fields
};
```

Sources: [include/migration/migration.h:143-204]()

#### MigrationIncomingState (for incoming migration)

```c
struct MigrationIncomingState {
    QEMUFile *from_src_file;      // Input file for migration data
    int state;                    // Current migration state
    QemuEvent main_thread_load_event; // Synchronization event
    size_t largest_page_size;     // Largest guest page size
    QEMUFile *to_src_file;        // Return path file
    QemuMutex rp_mutex;           // Mutex for return path
    bool have_fault_thread;       // Whether postcopy fault thread is running
    QemuThread fault_thread;      // Thread handling postcopy faults
    QemuThread listen_thread;     // Thread listening for migration commands
    int userfault_fd;             // File descriptor for userfault
    // ... other fields
};
```

Sources: [include/migration/migration.h:87-126]()

### Device State Migration

QEMU devices register their state with the SaveVM subsystem using one of two methods:

#### Traditional Method

```c
int register_savevm(DeviceState *dev,
                   const char *idstr,
                   int instance_id,
                   int version_id,
                   SaveStateHandler *save_state,
                   LoadStateHandler *load_state,
                   void *opaque);
```

#### VMState Method

```c
int vmstate_register_with_alias_id(DeviceState *dev,
                                  int instance_id,
                                  const VMStateDescription *vmsd,
                                  void *opaque,
                                  int alias_id,
                                  int required_for_version);
```

The VMState system provides a declarative approach to describing device state using structure definitions.

Sources: [migration/savevm.c:595-645](), [migration/savevm.c:688-736](), [include/migration/vmstate.h:93-233]()

### RAM Migration Optimizations

RAM migration implements several key optimizations:

1. **Dirty Page Tracking**: Only transfers pages modified since the last iteration
2. **Compression**: Compresses pages to reduce bandwidth usage
3. **XBZRLE** (XOR-Based Zero Run-Length Encoding): Efficiently transfers incremental changes
4. **Zero Page Optimization**: Avoids transferring pages filled with zeros
5. **Page Skipping**: Skips identical pages between iterations

Sources: [migration/ram.c:540-562](), [migration/ram.c:439-530]()

### Block Device Migration

Block device migration works similarly to RAM migration:

1. Initial identification of all allocated blocks
2. Iterative transfer of dirty blocks
3. Final transfer of remaining dirty blocks

Block migration can be configured to:
- Transfer all block devices
- Skip shared storage
- Use an incremental approach

Sources: [migration/block.c:257-339](), [migration/block.c:376-458]()

## Configuration Parameters

Migration behavior can be tuned with various parameters:

| Parameter | Description | Default | Function |
|-----------|-------------|---------|----------|
| compress_level | Compression level (0-9) | 1 | `qmp_migrate_set_parameters()` |
| compress_threads | Number of compression threads | 8 | `qmp_migrate_set_parameters()` |
| decompress_threads | Number of decompression threads | 2 | `qmp_migrate_set_parameters()` |
| cpu_throttle_initial | Initial CPU throttle percentage | 20 | `qmp_migrate_set_parameters()` |
| cpu_throttle_increment | CPU throttle increment | 10 | `qmp_migrate_set_parameters()` |
| max_bandwidth | Maximum bandwidth (bytes/s) | 32 MB/s | `qmp_migrate_set_parameters()` |
| downtime_limit | Maximum downtime allowed (ms) | 300 | `qmp_migrate_set_parameters()` |

Sources: [migration/migration.c:816-915](), [migration/migration.c:99-108]()

## Migration Capabilities

Migration capabilities can be enabled or disabled using `qmp_migrate_set_capabilities()`:

| Capability | Description |
|------------|-------------|
| xbzrle | Use XOR-Based Zero Run-Length Encoding for RAM |
| auto-converge | Automatically throttle CPU to increase convergence |
| postcopy-ram | Enable postcopy RAM migration |
| compress | Enable compression of migrated pages |
| events | Send migration events to monitor |
| zero-blocks | Skip zero blocks during migration |

Sources: [migration/migration.c:764-814](), [migration/migration.c:585-613]()

## Return Path

Migration uses a return path for communication from destination to source:

```mermaid
graph TD
    subgraph "Source VM"
        RPThread["Return Path Thread\nsource_return_path_thread"]
        MigState["MigrationState"]
    end
    
    subgraph "Destination VM"
        MIS["MigrationIncomingState"]
        PostCopyFaultHandler["Postcopy Fault Handler\npostcopy_ram_fault_thread"]
    end
    
    PostCopyFaultHandler -- "Request Missing Page\nmigrate_send_rp_req_pages()" --> RPThread
    RPThread -- "Send Requested Page" --> MIS
    MIS -- "Wake Fault Handler" --> PostCopyFaultHandler
```

Sources: [migration/migration.c:517-542](), [migration/migration.c:544-555]()

## Common Migration Commands

| Command | Function | Purpose |
|---------|----------|---------|
| MIG_CMD_PING | `qemu_savevm_send_ping()` | Request PONG response from destination |
| MIG_CMD_OPEN_RETURN_PATH | `qemu_savevm_send_open_return_path()` | Create return communication channel |
| MIG_CMD_POSTCOPY_ADVISE | `qemu_savevm_send_postcopy_advise()` | Signal intent to use postcopy |
| MIG_CMD_POSTCOPY_LISTEN | `qemu_savevm_send_postcopy_listen()` | Tell destination to prepare for postcopy |
| MIG_CMD_POSTCOPY_RUN | `qemu_savevm_send_postcopy_run()` | Start running on destination |
| MIG_CMD_POSTCOPY_RAM_DISCARD | `qemu_savevm_send_postcopy_ram_discard()` | Inform about pages to discard |

Sources: [include/sysemu/sysemu.h:89-104](), [migration/savevm.c:852-926]()

## Error Handling and Recovery

The migration process includes several error handling mechanisms:

1. Error detection at each stage of migration with proper cleanup
2. Ability to cancel migration in progress
3. Timeout handling for stuck or non-converging migrations
4. Automatic throttling (auto-converge) to handle high page dirty rates

However, postcopy migration presents special challenges since VM execution has been moved to the destination before all state has been transferred. A failure during postcopy can result in an unrecoverable VM state.

Sources: [migration/migration.c:985-995](), [migration/migration.c:997-1025]()

## Migration Performance Considerations

Several factors affect migration performance:

1. **Available Bandwidth**: Sets the upper limit for migration speed
2. **Memory Write Rate**: Higher write rates make convergence harder
3. **Page Redundancy**: Deduplication and zero page optimizations help
4. **Block Device Size**: Larger disks take longer to migrate
5. **Compression Efficiency**: Trade-off between CPU usage and bandwidth

The choice between precopy and postcopy migration depends on specific requirements:
- Precopy: Safer but may have longer total migration time
- Postcopy: Minimal downtime but higher risk if migration fails

Sources: [migration/ram.c:425-438](), [migration/ram.c:588-639]()

Sources: [migration/migration.c](), [migration/savevm.c](), [migration/ram.c](), [migration/block.c](), [migration/postcopy-ram.c](), [include/migration/migration.h]()

---

# Page: PANDA Extensions

# PANDA Extensions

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



PANDA (Platform for Architecture-Neutral Dynamic Analysis) extends QEMU with comprehensive dynamic analysis capabilities. This page explains the core extension mechanisms that PANDA adds to QEMU, focusing on the plugin architecture, callback system, record and replay functionality, and instrumentation capabilities.

## Core Architecture

PANDA extends QEMU by adding analysis capabilities at key points in the emulation process. It maintains the basic execution model of QEMU while introducing hooks and extensions that allow for sophisticated dynamic analysis.

```mermaid
flowchart TD
    subgraph "QEMU Core"
        QEMUCore["QEMU Emulation Core"]
        CPUExec["CPU Execution"]
        MemOps["Memory Operations"]
        TCG["TCG Translation"]
        Devices["Device Emulation"]
    end

    subgraph "PANDA Extensions"
        PANDACore["PANDA Core"]
        PluginSystem["Plugin System"]
        Callbacks["Callback Framework"]
        RecordReplay["Record & Replay"]
        LLVM["LLVM Support (Optional)"]
    end

    QEMUCore --- PANDACore
    CPUExec --- Callbacks
    MemOps --- Callbacks
    TCG --- Callbacks
    
    PANDACore --> PluginSystem
    PANDACore --> Callbacks
    PANDACore --> RecordReplay
    PANDACore --> LLVM
    
    subgraph "Analysis Plugins"
        TaintAnalysis["Taint Analysis"]
        CallstackAnalysis["Callstack Analysis"]
        MemoryAnalysis["Memory Analysis"]
        OSIntrospection["OS Introspection"]
    end
    
    PluginSystem --> TaintAnalysis
    PluginSystem --> CallstackAnalysis
    PluginSystem --> MemoryAnalysis
    PluginSystem --> OSIntrospection
```

Sources: [vl.c:151-167](), [exec.c:646-704](), [cpu-exec.c:37-48]()

## Plugin Architecture

The plugin architecture is the foundation of PANDA's extensibility. Plugins are dynamically loadable modules that implement specific analysis techniques using PANDA's callback interfaces.

```mermaid
flowchart LR
    subgraph "PANDA Core"
        PluginAPI["Plugin API"]
        PluginManager["Plugin Manager"]
        CallbackRegistration["Callback Registration"]
    end
    
    subgraph "Plugin Loading Process"
        LoadPlugin["panda_load_plugin()"]
        RegisterCallbacks["Register Callbacks"]
        InitPlugin["Plugin Initialization"]
        RunAnalysis["Run Analysis"]
        UnloadPlugin["panda_unload_plugins()"]
    end
    
    PluginManager -->|"Manages"| LoadPlugin
    LoadPlugin -->|"1. Load Plugin"| RegisterCallbacks
    RegisterCallbacks -->|"2. Register"| CallbackRegistration
    RegisterCallbacks -->|"3. Initialize"| InitPlugin
    InitPlugin -->|"4. Execute"| RunAnalysis
    RunAnalysis -.->|"5. Cleanup"| UnloadPlugin
    
    subgraph "Plugin Examples"
        Taint["Taint Analysis"]
        Syscalls["Syscall Tracing"]
        MemTrace["Memory Tracing"]
        CustomAnalysis["Custom Analysis"]
    end
    
    PluginAPI -.->|"Extends"| Taint
    PluginAPI -.->|"Extends"| Syscalls
    PluginAPI -.->|"Extends"| MemTrace
    PluginAPI -.->|"Extends"| CustomAnalysis
```

PANDA's plugin system is implemented with the following key functions:

- `panda_load_plugin`: Loads a plugin from disk and initializes it
- `panda_unload_plugins`: Unloads all registered plugins
- `panda_plugin_path`: Retrieves the path to a plugin

Plugins in PANDA are dynamically loadable modules (.so files) that register callbacks to intercept execution at various points. Each plugin typically focuses on a specific analysis capability.

Sources: [vl.c:153-155](), [Makefile.target:280-293](), [configure:269-284]()

## Callback System

The callback system is the central mechanism for extending QEMU's functionality in PANDA. It allows plugins to register callbacks at various points in the emulation process, enabling interception and analysis without modifying QEMU's core.

```mermaid
flowchart TD
    subgraph "QEMU Execution Points"
        BlockTranslation["Block Translation"]
        BlockExecution["Block Execution"]
        Instruction["Instruction Execution"]
        MemoryOp["Memory Operations"]
        ExceptionHandling["Exception Handling"]
        VirtualDevice["Virtual Device I/O"]
    end
    
    subgraph "PANDA Callback Types"
        BeforeBlockExec["before_block_exec"]
        AfterBlockExec["after_block_exec"]
        BeforeBlockTranslate["before_block_translate"]
        AfterBlockTranslate["after_block_translate"]
        MemoryRead["mem_read"]
        MemoryWrite["mem_write"]
        VMShutdown["vm_shutdown"]
        MachineInit["machine_init"]
    end
    
    BlockTranslation -->|"Intercept"| BeforeBlockTranslate
    BlockTranslation -->|"Intercept"| AfterBlockTranslate
    BlockExecution -->|"Intercept"| BeforeBlockExec
    BlockExecution -->|"Intercept"| AfterBlockExec
    MemoryOp -->|"Intercept"| MemoryRead
    MemoryOp -->|"Intercept"| MemoryWrite
    
    subgraph "Callback Registration"
        RegisterCallback["Register Callback"]
        CallbackDispatch["Callback Dispatcher"]
        InvokeCallback["Invoke Callback"]
    end
    
    BeforeBlockExec -->|"Triggers"| CallbackDispatch
    AfterBlockExec -->|"Triggers"| CallbackDispatch
    MemoryRead -->|"Triggers"| CallbackDispatch
    MemoryWrite -->|"Triggers"| CallbackDispatch
    
    CallbackDispatch -->|"Calls"| InvokeCallback
    RegisterCallback -->|"Adds to"| CallbackDispatch
```

The callback system is implemented in PANDA with the following functions:

- `panda_callbacks_after_machine_init`: Executes registered callbacks after the machine is initialized
- `panda_callbacks_pre_shutdown`: Executes registered callbacks before VM shutdown
- `panda_callbacks_main_loop_wait`: Executes registered callbacks during the main loop wait

Callbacks can be registered at various points in the execution flow, including:

- Before/after translation block execution
- Before/after translation block translation
- Memory read/write operations
- Machine initialization/shutdown
- Main loop iterations

Sources: [vl.c:157-159](), [cpu-exec.c:187-188](), [exec.c:646-704]()

## Record and Replay

Record and replay is a fundamental feature of PANDA that enables deterministic analysis. It records a VM execution trace and allows exact replay of that execution, making it possible to perform complex analyses consistently.

```mermaid
flowchart LR
    subgraph "Recording Phase"
        RecordStart["Start Recording"]
        NondeterministicEvents["Track Nondeterministic Events"]
        LogEvents["Log Events to Trace"]
        RecordStop["Stop Recording"]
    end
    
    subgraph "Replay Phase"
        ReplayStart["Start Replay"]
        LoadTrace["Load Execution Trace"]
        ReplayExecution["Replay Execution"]
        ReplayStop["Stop Replay"]
    end
    
    subgraph "Analysis During Replay"
        PluginAnalysis["Plugin Analysis"]
        TaintTracking["Taint Tracking"]
        InstructionTracing["Instruction Tracing"]
        CustomInstrumentation["Custom Instrumentation"]
    end
    
    RecordStart --> NondeterministicEvents
    NondeterministicEvents --> LogEvents
    LogEvents --> RecordStop
    
    RecordStop -.->|"Trace File"| LoadTrace
    
    ReplayStart --> LoadTrace
    LoadTrace --> ReplayExecution
    ReplayExecution --> ReplayStop
    
    ReplayExecution -->|"Enables"| PluginAnalysis
    PluginAnalysis --> TaintTracking
    PluginAnalysis --> InstructionTracing
    PluginAnalysis --> CustomInstrumentation
    
    subgraph "Recorded Events"
        Interrupts["Interrupts"]
        InputEvents["Input Events"]
        TimerEvents["Timer Events"]
        DeviceIO["Device I/O"]
    end
    
    NondeterministicEvents -->|"Captures"| Interrupts
    NondeterministicEvents -->|"Captures"| InputEvents
    NondeterministicEvents -->|"Captures"| TimerEvents
    NondeterministicEvents -->|"Captures"| DeviceIO
```

Record and replay in PANDA is implemented with the following key components:

- `rr_log_all.h`: Header file containing record and replay definitions
- `rr_log.h`: Core record and replay functionality
- Global variables like `replay_name` and `panda_snap_name` for managing recording state

The record and replay system works by:

1. Recording all non-deterministic events during execution (e.g., interrupts, device I/O)
2. Storing these events in a log file
3. During replay, the system reads the log file and reintroduces the recorded events at the same points in execution
4. This ensures that replay executes exactly the same instruction sequence as the recording

Sources: [vl.c:169-173](), [cpu-exec.c:187-188](), [panda/rr/rr_log_all.h]()

## LLVM Support

PANDA includes optional LLVM support which provides more sophisticated analysis capabilities by leveraging LLVM's intermediate representation (IR) and optimization framework.

```mermaid
flowchart TB
    subgraph "PANDA TCG/LLVM Integration"
        TCG["TCG (Tiny Code Generator)"]
        LLVMTranslator["TCG to LLVM Translator"]
        LLVMOptimization["LLVM Optimization"]
        LLVMExecution["LLVM JIT Execution"]
    end
    
    subgraph "Analysis Capabilities"
        DataflowAnalysis["Dataflow Analysis"]
        StaticAnalysis["Static Analysis on IR"]
        DynamicInstrumentation["Dynamic Instrumentation"]
        PreciseTaint["Precise Taint Tracking"]
    end
    
    TCG -->|"Translates to"| LLVMTranslator
    LLVMTranslator -->|"Generates"| LLVMOptimization
    LLVMOptimization -->|"Compiles"| LLVMExecution
    
    LLVMOptimization -->|"Enables"| DataflowAnalysis
    LLVMOptimization -->|"Enables"| StaticAnalysis
    LLVMExecution -->|"Supports"| DynamicInstrumentation
    LLVMExecution -->|"Supports"| PreciseTaint
    
    subgraph "Configuration"
        ConfigLLVM["CONFIG_LLVM flag"]
        GenerateLLVM["generate_llvm flag"]
        ExecuteLLVM["execute_llvm flag"]
    end
    
    ConfigLLVM -->|"Enables"| LLVMTranslator
    GenerateLLVM -->|"Controls"| LLVMTranslator
    ExecuteLLVM -->|"Controls"| LLVMExecution
```

LLVM support in PANDA is controlled by:

- `CONFIG_LLVM`: Configuration flag that enables LLVM support
- `generate_llvm`: Flag that controls whether LLVM IR is generated
- `execute_llvm`: Flag that controls whether LLVM execution is used

LLVM integration allows more sophisticated analyses by:

1. Translating TCG operations to LLVM IR
2. Applying LLVM optimizations to the IR
3. Instrumenting the IR for analysis
4. Using LLVM's JIT capabilities for execution

Sources: [cpu-exec.c:42-48](), [cpu-exec.c:204-217](), [configure:270-273]()

## Memory Instrumentation

PANDA provides comprehensive memory instrumentation capabilities, allowing precise tracking and analysis of all memory accesses within the guest system.

```mermaid
flowchart LR
    subgraph "Memory Access Types"
        ReadAccess["Read Access"]
        WriteAccess["Write Access"]
        Execution["Code Execution"]
    end
    
    subgraph "Memory Callbacks"
        MemRead["mem_read"]
        MemWrite["mem_write"]
        PhysMemAccess["phys_mem_access"]
        VirtMemAccess["virt_mem_access"]
    end
    
    subgraph "Analysis Capabilities"
        TaintPropagation["Taint Propagation"]
        UseDef["Use-Def Tracking"]
        ShadowMemory["Shadow Memory"]
        MemoryWatching["Memory Watching"]
    end
    
    ReadAccess -->|"Triggers"| MemRead
    WriteAccess -->|"Triggers"| MemWrite
    ReadAccess -->|"Triggers"| PhysMemAccess
    WriteAccess -->|"Triggers"| PhysMemAccess
    ReadAccess -->|"Triggers"| VirtMemAccess
    WriteAccess -->|"Triggers"| VirtMemAccess
    
    MemRead -->|"Enables"| TaintPropagation
    MemWrite -->|"Enables"| TaintPropagation
    MemRead -->|"Supports"| UseDef
    MemWrite -->|"Supports"| UseDef
    PhysMemAccess -->|"Supports"| ShadowMemory
    VirtMemAccess -->|"Supports"| MemoryWatching
```

Memory instrumentation in PANDA:

- Captures all memory read and write operations
- Provides physical and virtual memory address translations
- Enables taint tracking by following data flow through memory
- Allows monitoring specific memory regions for accesses

The memory callback system includes:

- Memory read/write callbacks at the TCG level
- Physical memory access callbacks
- Virtual memory access callbacks with address translation

Sources: [exec.c:646-704](), [memory.c:34-36](), [cputlb.c]()

## Putting It All Together: Analysis Workflow

A typical workflow for using PANDA for dynamic analysis involves:

```mermaid
sequenceDiagram
    participant User as "User"
    participant PANDA as "PANDA System"
    participant Plugins as "Analysis Plugins"
    participant RecReplay as "Record/Replay"
    participant VM as "Guest VM"
    
    User->>PANDA: Start PANDA with target VM
    User->>PANDA: Load analysis plugins
    
    alt Recording Mode
        User->>RecReplay: Begin recording
        RecReplay->>VM: Start VM execution
        VM->>RecReplay: Generate execution trace
        VM-->>PANDA: VM execution completes
        RecReplay->>User: Save execution trace
    else Replay Mode
        User->>RecReplay: Load execution trace
        User->>Plugins: Configure analysis
        RecReplay->>VM: Replay execution
        VM->>Plugins: Trigger analysis callbacks
        Plugins->>Plugins: Perform analysis
        Plugins-->>User: Analysis results
    end
```

Sources: [vl.c:151-173](), [cpu-exec.c:187-198](), [memory.c:34-39]()

## Plugin Types and Examples

PANDA supports various types of plugins for different analysis purposes:

| Plugin Type | Purpose | Example Plugins |
|-------------|---------|----------------|
| Instrumentation | Basic instrumentation and monitoring | syscalls2, asidstory |
| Taint Analysis | Tracking information flow | taint2, tstringsearch |
| System Introspection | OS-level understanding | osi, wintrospection |
| Record/Replay | Managing execution recording | replaymovie |
| Memory Analysis | Analyzing memory access | memsavep, memstrings |
| Network Analysis | Analyzing network traffic | network, netstats |

Plugin development follows a consistent pattern:

1. Register callbacks for events of interest
2. Process data in callback handlers
3. Optionally expose plugin-specific APIs
4. Clean up resources when unloaded

Sources: [Makefile.target:280-297](), [vl.c:153-155]()

## Conclusion

PANDA Extensions provide a powerful framework for dynamic analysis by extending QEMU with a plugin architecture, comprehensive callback system, record and replay functionality, and fine-grained instrumentation capabilities. These extensions enable sophisticated analyses that would be difficult or impossible with standard QEMU, making PANDA a valuable tool for security researchers, reverse engineers, and system analysts.

For information about specific analysis techniques implemented using PANDA, see [Analysis Techniques](#11.3). For details about the plugin architecture, see [Plugin Architecture](#11.1). For more on record and replay functionality, see [Recording and Replay](#11.2).

---

# Page: Plugin Architecture

# Plugin Architecture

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
- [qom/cpu.c](qom/cpu.c)
- [rules.mak](rules.mak)
- [softmmu_template.h](softmmu_template.h)
- [tests/.gitignore](tests/.gitignore)
- [tests/Makefile.include](tests/Makefile.include)
- [tests/prom-env-test.c](tests/prom-env-test.c)
- [translate-all.c](translate-all.c)
- [translate-all.h](translate-all.h)
- [user-exec.c](user-exec.c)

</details>



This document explains PANDA's plugin architecture, which provides a framework for extending PANDA's dynamic analysis capabilities through modular plugins. PANDA (Platform for Architecture-Neutral Dynamic Analysis) is built on QEMU and allows for the recording and replaying of full system executions with the ability to analyze execution via plugins.

## Plugin System Overview

PANDA plugins are modular components that extend PANDA's functionality by hooking into various parts of the emulation process. They allow users to implement custom analysis capabilities, such as taint analysis, instruction tracing, or memory monitoring, without modifying PANDA's core.

The plugin architecture consists of:

1. **Plugin Management System**: Handles loading, initializing, and unloading plugins
2. **Callback Framework**: Allows plugins to register for notifications at specific points in execution
3. **Plugin API**: Provides interfaces for plugins to interact with PANDA and each other

```mermaid
graph TD
    subgraph "PANDA Core"
        QEMU["QEMU Core"]
        PandaCore["PANDA Core Extensions"]
        CallbackEngine["Callback System"]
        RR["Record & Replay"]
        PlugMgr["Plugin Manager"]
    end

    subgraph "Plugin Types"
        InlineAnalysis["Inline Analysis Plugins"]
        Logging["Logging/Tracing Plugins"]
        Taint["Taint Analysis Plugins"]
        Callstack["Callstack Tracking Plugins"]
        OSIntro["OS-Introspection Plugins"]
    end

    QEMU --> PandaCore
    PandaCore --> CallbackEngine
    PandaCore --> RR
    PandaCore --> PlugMgr

    PlugMgr --> InlineAnalysis
    PlugMgr --> Logging
    PlugMgr --> Taint
    PlugMgr --> Callstack
    PlugMgr --> OSIntro

    InlineAnalysis -->|"Register for"| CallbackEngine
    Logging -->|"Register for"| CallbackEngine
    Taint -->|"Register for"| CallbackEngine
    Callstack -->|"Register for"| CallbackEngine
    OSIntro -->|"Register for"| CallbackEngine
```

Sources: [Makefile.target:226-234](), [exec.c:77-78](), [cpu-exec.c:187-224]()

## Plugin Compilation and Loading

PANDA plugins are compiled as shared libraries (`.so` files on Linux) that are loaded dynamically at runtime. The build system demonstrates this clearly:

```mermaid
flowchart TD
    SourceCode["Plugin Source Code"]
    Build["Compile as Shared Library"]
    Library["panda_plugin.so"]
    Installation["Install in Target Directory"]
    Loading["Dynamic Loading"]
    Initialization["Plugin Initialization"]
    Registration["Callback Registration"]
    
    SourceCode --> Build
    Build --> Library
    Library --> Installation
    Library --> Loading
    Loading --> Initialization
    Initialization --> Registration
```

The Makefile shows how plugins are compiled and installed:

```makefile
$(PANDA_PROG): LDFLAGS+=-shared
$(PANDA_PROG): $(panda-all-obj-y) $(COMMON_LDADDS)
    $(call LINK, $(filter-out %.mak, $^))

for p in $(PANDA_PLUGINS) $(EXTRA_PANDA_PLUGINS); do \
    $(INSTALL_LIB) panda/plugins/panda_$$p.so "$(DESTDIR)$(libdir)/panda/$(TARGET_NAME)"; \
    chrpath -r "$(libdir)/panda/$(TARGET_NAME)" "$(DESTDIR)$(libdir)/panda/$(TARGET_NAME)/panda_$$p.so" >/dev/null; \
    # ... additional installation steps for plugin files ...
done
```

When PANDA starts, it loads the specified plugins using dynamic loading mechanisms (like `dlopen`), initializes them, and allows them to register callbacks.

Sources: [Makefile.target:231-297](), [Makefile:412-419]()

## Callback System

The callback system is the core of PANDA's plugin architecture. It allows plugins to register functions to be called at specific points during execution. PANDA maintains a registry of callbacks and invokes them when triggered.

```mermaid
sequenceDiagram
    participant PANDA as "PANDA Core"
    participant PM as "Plugin Manager"
    participant Plugin as "Plugin"
    participant CR as "Callback Registry"
    participant Exec as "Execution Engine"
    
    Note over PANDA,Plugin: Plugin Loading Phase
    PANDA->>PM: Load plugin
    PM->>Plugin: Call init function
    Plugin->>CR: Register callbacks
    
    Note over PANDA,Exec: Execution Phase
    Exec->>CR: before_block_exec
    CR->>Plugin: Call before_block_exec callback
    Exec->>Exec: Execute block
    Exec->>CR: after_block_exec 
    CR->>Plugin: Call after_block_exec callback
```

From the code, we can see the callback system in action:

```c
// In cpu-exec.c
if (!panda_exit_loop)
    panda_callbacks_before_block_exec(cpu, itb);

// ... execution of the block ...

exitCode = (uint8_t)tb_exit;
panda_callbacks_after_block_exec(cpu, itb, exitCode);
```

This shows that PANDA calls registered callbacks before and after executing a block of code. Plugins can also influence execution by setting flags like `panda_exit_loop`.

Sources: [cpu-exec.c:187-224](), [translate-all.c:79-80]()

## Available Callback Types

PANDA provides a rich set of callback points for plugins. Based on the provided code, we can identify several important callback points:

| Callback Type | Description | Invocation Point |
|---------------|-------------|-----------------|
| `before_block_exec` | Called before a block executes | `cpu-exec.c`, before executing a TB |
| `after_block_exec` | Called after a block executes | `cpu-exec.c`, after executing a TB |
| Memory callbacks | For memory reads/writes | During memory operations |
| Translation callbacks | During code translation | During the translation process |

Plugins can register for these callbacks to hook into different parts of the emulation process.

Sources: [cpu-exec.c:187-224](), [exec.c:646-670]()

## Plugin Interaction with PANDA

Plugins interact with PANDA through several mechanisms:

1. **Callback Functions**: Plugins register callback functions that PANDA calls at specific points
2. **Control Flags**: Plugins can set flags like `panda_exit_loop` to influence execution
3. **PANDA API**: Plugins can call PANDA functions to access and modify emulator state

```mermaid
graph TD
    subgraph "PANDA Core"
        CB["Callback System"]
        RR["Record & Replay"]
        Mem["Memory Subsystem"]
        CPU["CPU State"]
        Exec["Execution Engine"]
    end
    
    subgraph "Plugin"
        Init["Plugin_init()"]
        CallbackFuncs["Callback Functions"]
        Analysis["Analysis Logic"]
    end
    
    Init -->|"Registers"| CallbackFuncs
    CallbackFuncs -->|"Hook into"| CB
    CallbackFuncs -->|"Access"| CPU
    CallbackFuncs -->|"Access"| Mem
    CallbackFuncs -->|"Control"| Exec
    CallbackFuncs --> Analysis
    Analysis -->|"Uses"| RR
```

Sources: [cpu-exec.c:187-224](), [exec.c:77-78]()

## Plugin Development Workflow

Developing a PANDA plugin typically involves these steps:

1. **Create the plugin structure** with necessary initialization functions
2. **Implement callback functions** for events of interest
3. **Build the plugin** as a shared library
4. **Load the plugin** when running PANDA

Basic plugin template structure:

```c
// Required PANDA headers
#include "panda/plugin.h"

// Plugin initialization function
bool init_plugin(void *self) {
    // Register callbacks
    panda_cb pcb;
    
    // Register for before_block_exec
    pcb.before_block_exec = my_before_block_callback;
    panda_register_callback(self, PANDA_CB_BEFORE_BLOCK_EXEC, pcb);
    
    // Register for after_block_exec
    pcb.after_block_exec = my_after_block_callback;
    panda_register_callback(self, PANDA_CB_AFTER_BLOCK_EXEC, pcb);
    
    return true; // Initialization successful
}

// Plugin cleanup function
void uninit_plugin(void *self) {
    // Cleanup code
}

// Callback implementation
int my_before_block_callback(CPUState *cpu, TranslationBlock *tb) {
    // Analysis code
    return 0;
}

int my_after_block_callback(CPUState *cpu, TranslationBlock *tb, uint8_t exit_code) {
    // Analysis code
    return 0;
}
```

Sources: [Makefile.target:231-297](), [cpu-exec.c:187-224]()

## Plugin Dependencies and Interactions

Plugins can depend on each other and interact in various ways:

1. **Plugin Dependencies**: Plugins can require other plugins to be loaded
2. **Shared Data**: Plugins can share data through PANDA's API
3. **Plugin Chaining**: Output from one plugin can be used as input to another

```mermaid
graph TD
    subgraph "Core Plugins"
        OSI["OS Introspection"]
        Syscalls["Syscalls2"]
    end
    
    subgraph "Analysis Plugins"
        Taint["Taint Analysis"]
        FileTracker["File Tracker"]
        NetTracker["Network Tracker"]
    end
    
    subgraph "Output Plugins"
        Logger["Logger"]
        Visualizer["Visualizer"]
    end
    
    OSI --> Syscalls
    Syscalls --> FileTracker
    Syscalls --> NetTracker
    FileTracker --> Taint
    NetTracker --> Taint
    Taint --> Logger
    Taint --> Visualizer
```

Sources: [Makefile.target:279-293]()

## Conclusion

PANDA's plugin architecture provides a flexible and powerful way to extend its functionality. Through the callback system, plugins can hook into various parts of the emulation process to perform custom analyses. The modular design allows developers to create specialized plugins that can be composed together to build complex analysis pipelines.

For detailed plugin development instructions and API documentation, refer to the PANDA documentation and example plugins in the repository.

Sources: [cpu-exec.c:187-224](), [Makefile.target:231-297](), [exec.c:77-78]()

---

# Page: Recording and Replay

# Recording and Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block.c](block.c)
- [block/backup.c](block/backup.c)
- [block/block-backend.c](block/block-backend.c)
- [block/commit.c](block/commit.c)
- [block/curl.c](block/curl.c)
- [block/gluster.c](block/gluster.c)
- [block/io.c](block/io.c)
- [block/iscsi.c](block/iscsi.c)
- [block/linux-aio.c](block/linux-aio.c)
- [block/mirror.c](block/mirror.c)
- [block/nfs.c](block/nfs.c)
- [block/rbd.c](block/rbd.c)
- [block/ssh.c](block/ssh.c)
- [block/stream.c](block/stream.c)
- [block/win32-aio.c](block/win32-aio.c)
- [blockjob.c](blockjob.c)
- [cpu-exec-common.c](cpu-exec-common.c)
- [cpu-exec.c](cpu-exec.c)
- [cpus.c](cpus.c)
- [cputlb.c](cputlb.c)
- [exec.c](exec.c)
- [hw/i386/kvmvapic.c](hw/i386/kvmvapic.c)
- [hw/net/vmware_utils.h](hw/net/vmware_utils.h)
- [include/block/block.h](include/block/block.h)
- [include/block/block_int.h](include/block/block_int.h)
- [include/block/blockjob.h](include/block/blockjob.h)
- [include/block/blockjob_int.h](include/block/blockjob_int.h)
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
- [include/sysemu/block-backend.h](include/sysemu/block-backend.h)
- [memory.c](memory.c)
- [qom/cpu.c](qom/cpu.c)
- [softmmu_template.h](softmmu_template.h)
- [tests/test-blockjob-txn.c](tests/test-blockjob-txn.c)
- [tests/test-blockjob.c](tests/test-blockjob.c)
- [translate-all.c](translate-all.c)
- [translate-all.h](translate-all.h)
- [user-exec.c](user-exec.c)

</details>



PANDA's Record and Replay system enables deterministic analysis of system execution by capturing the non-deterministic aspects of guest execution and faithfully reproducing them during replay. This capability is essential for dynamic analysis, allowing researchers to repeatedly analyze the same execution sequence with different analysis tools, debug complex system behaviors, and investigate security vulnerabilities with precision.

For information about the plugin system that can be used with record/replay, see [Plugin Architecture](#11.1). For analysis techniques that can leverage record/replay, see [Analysis Techniques](#11.3).

## System Architecture

PANDA's record and replay system is integrated with QEMU's execution engine, intercepting and logging non-deterministic events during recording and supplying the recorded values during replay.

### Record and Replay Architecture

```mermaid
graph TD
    subgraph "QEMU Execution Engine"
        CPU["CPU Execution<br>(cpu-exec.c)"]
        Memory["Memory Subsystem<br>(memory.c)"]
        IO["I/O Subsystem<br>(block.c, etc.)"]
    end
    
    subgraph "PANDA Record/Replay System"
        RRManager["RR Manager<br>(rr_log.h)"]
        RRLog["RR Log<br>(rr_log.c)"]
        Checkpoints["Checkpoint System"]
    end
    
    subgraph "PANDA Analysis Framework"
        Plugins["PANDA Plugins"]
        Callbacks["Callback Interface<br>(cb-support.h)"]
    end
    
    CPU -- "Non-deterministic events" --> RRManager
    Memory -- "Memory changes" --> RRManager
    IO -- "I/O events" --> RRManager
    
    RRManager -- "Record" --> RRLog
    RRLog -- "Replay" --> RRManager
    RRManager <--> Checkpoints
    
    CPU <-- "Execution control" --> Callbacks
    RRManager -- "Sync" --> Callbacks
    Callbacks <--> Plugins
```

Sources: [cpu-exec.c:37-41](), [exec.c:647-704](), [panda/rr/rr_log.h]()

The record and replay system consists of several key components:

1. **RR Manager**: Coordinates the recording and replaying of execution, interfacing with QEMU's CPU, memory, and I/O subsystems
2. **RR Log**: Stores the recorded non-deterministic events
3. **Checkpoint System**: Creates and manages execution checkpoints for efficient replay
4. **Callback Interface**: Allows PANDA plugins to interact with the record/replay system

## Recording Process

During recording, PANDA captures all sources of non-determinism that would affect the execution path of the guest system. This includes:

### Recording Workflow

```mermaid
sequenceDiagram
    participant Guest as "Guest System"
    participant CPU as "CPU Execution"
    participant RR as "RR Manager"
    participant Log as "RR Log"
    participant Mem as "Memory System"
    
    Note over Guest,Mem: Recording Mode
    
    Guest->>CPU: Execute instruction
    
    alt Non-deterministic event occurs
        CPU->>RR: Notify event
        RR->>Log: Record event details
        RR->>CPU: Continue execution
    else Memory operation
        CPU->>Mem: Access memory
        Mem->>RR: Track memory region changes
        RR->>Log: Record if needed
    end

    CPU->>RR: Next instruction
    
    Note over RR: Periodically create checkpoints
```

Sources: [exec.c:648-670](), [cpu-exec.c:502-568](), [cpu-exec.c:587-608]()

The recording process captures several types of non-deterministic events:

1. **Interrupts**: External interrupts are recorded when they occur
2. **Memory changes**: Memory region additions and deletions are tracked
3. **I/O operations**: Results of I/O operations are recorded
4. **CPU exceptions**: Non-deterministic CPU exceptions are logged

## Replay Process

During replay, PANDA re-executes the guest system while ensuring that all non-deterministic events occur exactly as they did during recording.

### Replay Workflow

```mermaid
sequenceDiagram
    participant Guest as "Guest System"
    participant CPU as "CPU Execution"
    participant RR as "RR Manager"
    participant Log as "RR Log"
    
    Note over Guest,Log: Replay Mode
    
    Guest->>CPU: Execute instruction
    
    alt Time to inject non-deterministic event
        CPU->>RR: Check for events
        RR->>Log: Query log
        Log->>RR: Return recorded event
        RR->>CPU: Inject event
    else Normal execution
        CPU->>RR: Check instruction count
        RR->>CPU: Continue execution
    end
    
    CPU->>RR: Next instruction

    Note over CPU: Can set breakpoints at specific instruction counts
```

Sources: [cpu-exec.c:573-580](), [cpu-exec.c:894-949]()

Key aspects of the replay process:

1. **Deterministic execution**: The system re-executes code exactly as it was recorded
2. **Event injection**: Recorded non-deterministic events are injected at the correct point in execution
3. **Memory consistency**: Memory state is reconstructed to match the recorded execution
4. **Instruction counting**: The system tracks instruction counts to ensure precise replay

## Checkpoint System

PANDA's record and replay system includes a checkpoint mechanism that creates periodic snapshots of the system state.

```mermaid
graph LR
    subgraph "Execution Timeline"
        Start["Start"] --> CP1["Checkpoint 1"]
        CP1 --> CP2["Checkpoint 2"]
        CP2 --> CP3["Checkpoint 3"]
        CP3 --> End["End"]
    end
    
    subgraph "Checkpoint Operations"
        RStart["Replay from Start"] -.-> Start
        RCP["Replay from Checkpoint"] -.-> CP1
        Rev["Reverse Execution"] -.-> CP2
        Jump["Jump to Point"] -.-> CP3
    end
```

Sources: [cpu-exec.c:1001-1045](), [exec.c:1004-1045]()

The checkpoint system enables several important capabilities:

1. **Efficient replay**: Replay can start from a checkpoint rather than the beginning
2. **Reverse execution**: Execution can be reversed by restoring to a previous checkpoint
3. **Debugging**: The system supports setting breakpoints at specific instruction counts

## Using Record and Replay

The PANDA record and replay system offers several key interfaces for controlling recording and replay:

### Functions for Checking Record/Replay Mode

- `rr_in_record()`: Checks if the system is in recording mode
- `rr_in_replay()`: Checks if the system is in replay mode

### Functions for Record/Replay Control

- `rr_do_begin_record()`: Begins recording guest execution
- `rr_do_end_record()`: Ends recording and finalizes the log
- `rr_do_begin_replay()`: Begins replaying from a log
- `rr_do_end_replay()`: Ends replay

### Breakpoint Functions

- `cpu_rr_breakpoint_insert()`: Inserts a breakpoint at a specific instruction count
- `cpu_breakpoint_remove_by_instr()`: Removes a breakpoint specified by instruction count

Sources: [exec.c:921-949](), [cpu-exec.c:894-977]()

## Handling Non-Deterministic Events

PANDA's record and replay system handles various sources of non-determinism to ensure faithful replay:

| Event Type | Recording Behavior | Replay Behavior |
|------------|-------------------|-----------------|
| Interrupts | Records occurrence and timing | Injects at same instruction count |
| Exceptions | Records details of exception | Reproduces exception state |
| Memory Changes | Tracks region additions/deletions | Ensures consistent memory view |
| I/O Results | Records results of I/O operations | Returns recorded results |

Sources: [cpu-exec.c:573-608](), [exec.c:647-704]()

## Integration with PANDA Plugins

PANDA plugins can leverage the record and replay system to perform complex analyses on recorded executions:

1. **Callback Registration**: Plugins can register callbacks that are triggered during recording and replay
2. **Deterministic Analysis**: Multiple analysis plugins can be run on the same execution replay
3. **Time Travel**: Plugins can request to replay from specific points or move backward in execution

The callback system, integrated with record/replay, includes hooks like:

- `panda_callbacks_before_block_exec`
- `panda_callbacks_after_block_exec`
- `panda_callbacks_before_block_translate`
- `panda_callbacks_after_block_translate`

Sources: [cpu-exec.c:185-226](), [translate-all.c:81-82]()

## Example: Reverse Execution Support

The record and replay system includes support for reverse execution, which is particularly useful for debugging:

```mermaid
graph TD
    subgraph "Forward Execution"
        Start["Start"] --> CP1["Checkpoint 1"]
        CP1 --> CP2["Checkpoint 2"]
        CP2 --> Current["Current Point"]
    end
    
    subgraph "Reverse Operations"
        RevStep["Reverse Step"] --> |"1. Find nearest checkpoint"| CP2
        CP2 --> |"2. Replay to instruction before target"| PrevInstr["Previous Instruction"]
        
        RevCont["Reverse Continue"] --> |"1. Find previous breakpoint"| BP["Breakpoint"]
        BP --> |"2. Replay from checkpoint"| BP
    end
```

Sources: [cpu-exec.c:1001-1045](), [exec.c:921-940]()

The reverse execution process:

1. Identifies the closest checkpoint before the target instruction
2. Restores to that checkpoint
3. Replays forward to the desired instruction
4. For reverse-continue, replays until hitting a previous breakpoint

## Limitations and Considerations

While PANDA's record and replay system provides powerful capabilities, there are some important considerations:

1. **Performance Impact**: Recording adds overhead due to logging non-deterministic events
2. **Log Size**: For long-running executions, log files can become large
3. **External Devices**: Some external device interactions may be difficult to record faithfully
4. **Time-Sensitive Operations**: Operations that depend on real-world timing may behave differently in replay

Sources: [cpus.c:497-522](), [cpu-exec.c:573-608]()

## Summary

PANDA's Record and Replay system provides a powerful foundation for deterministic analysis of system execution. By capturing and reproducing non-deterministic events, it enables precise, repeatable analysis of guest behavior, which is essential for debugging, security analysis, and other forms of system investigation. The integration with PANDA's plugin architecture allows for sophisticated analyses to be performed on recorded executions, making it a cornerstone capability of the PANDA platform.

---

# Page: Analysis Techniques

# Analysis Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu-exec-common.c](cpu-exec-common.c)
- [cpu-exec.c](cpu-exec.c)
- [cpus.c](cpus.c)
- [cputlb.c](cputlb.c)
- [exec.c](exec.c)
- [hw/i386/kvmvapic.c](hw/i386/kvmvapic.c)
- [hw/intc/arm_gicv3_its_common.c](hw/intc/arm_gicv3_its_common.c)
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
- [include/hw/intc/arm_gicv3_its_common.h](include/hw/intc/arm_gicv3_its_common.h)
- [include/qemu/typedefs.h](include/qemu/typedefs.h)
- [include/qom/cpu.h](include/qom/cpu.h)
- [include/sysemu/kvm.h](include/sysemu/kvm.h)
- [kvm-all.c](kvm-all.c)
- [kvm-stub.c](kvm-stub.c)
- [memory.c](memory.c)
- [qom/cpu.c](qom/cpu.c)
- [softmmu_template.h](softmmu_template.h)
- [translate-all.c](translate-all.c)
- [translate-all.h](translate-all.h)
- [user-exec.c](user-exec.c)

</details>



This page describes the various dynamic analysis techniques provided by PANDA (Platform for Architecture-Neutral Dynamic Analysis). PANDA extends QEMU with a powerful plugin architecture and dynamic analysis capabilities that allow researchers and security analysts to observe and analyze the runtime behavior of software without modifying the target system.

For information about the plugin architecture itself, see [Plugin Architecture](#11.1). For record and replay functionality, see [Recording and Replay](#11.2).

## Callback System

The core of PANDA's analysis capabilities is its comprehensive callback system. This system allows plugins to register functions that are called at specific points during execution, enabling fine-grained observation and manipulation of guest system state.

```mermaid
flowchart TD
    subgraph "Execution Pipeline"
        GuestCode["Guest Code"]
        TB["Translation Block"]
        TCG["TCG Operations"]
        HostCode["Host Code"]
        Execution["Code Execution"]
        
        GuestCode --> TB
        TB --> TCG
        TCG --> HostCode
        HostCode --> Execution
        Execution -->|"Next Block"| GuestCode
    end
    
    subgraph "PANDA Callback Points"
        BT["before_block_translate"]
        AT["after_block_translate"]
        BE["before_block_exec"]
        AE["after_block_exec"]
        MI["mem_read/write"]
        
        BT -.->|"Hook"| TB
        TB -.->|"Hook"| AT
        BE -.->|"Hook"| Execution
        Execution -.->|"Hook"| AE
        MI -.->|"Hook"| Execution
    end
```

The callback system enables various analysis techniques by providing hooks at critical points in code execution:

### Block Execution Callbacks

PANDA provides callbacks before and after the execution of each translation block (a basic block of guest code that QEMU translates to host code):

- `before_block_exec`: Called before a translation block is executed
- `after_block_exec`: Called after a translation block has executed, with information about the exit reason

These callbacks allow plugins to monitor, analyze, or manipulate the execution flow at basic block granularity.

Sources: [cpu-exec.c:187-188](), [cpu-exec.c:223]()

### Block Translation Callbacks

PANDA also provides callbacks during the translation process:

- `before_block_translate`: Called before a block is translated from guest code to TCG operations
- `after_block_translate`: Called after translation is complete

These callbacks are particularly useful for analysis techniques that need to instrument the code during the translation process.

Sources: [translate-all.c:425-428]()

### Memory Access Callbacks

Memory access callbacks allow plugins to intercept and analyze memory reads and writes:

- `mem_read`: Called when the guest reads from memory
- `mem_write`: Called when the guest writes to memory

These callbacks are essential for techniques like taint analysis, memory forensics, and detecting memory corruption bugs.

### System Call/API Callbacks

PANDA can intercept system calls or API functions, providing callbacks:

- `insn_translate/exec`: For instruction-level callbacks
- `syscall`: For system call entry and exit

These are particularly useful for analyzing the interaction between applications and the operating system.

## Taint Analysis

PANDA includes a powerful taint analysis system that tracks the flow of data through a program. Taint analysis allows researchers to mark specific data as "tainted" and then track how that data propagates through the system, which is valuable for security analysis.

```mermaid
flowchart TD
    TaintSource["Taint Source\n(File, Network, etc.)"] --> LabelTaint["Label Data as Tainted"]
    LabelTaint --> MemoryAccess["Memory Access"]
    MemoryAccess --> PropRules["Propagation Rules"]
    PropRules --> RegTaint["Register Taint"]
    PropRules --> MemTaint["Memory Taint"]
    RegTaint --> TaintQuery["Taint Query API"]
    MemTaint --> TaintQuery
    TaintQuery --> Analysis["Analysis Results"]
```

The taint analysis system works by:

1. Labeling input data as "tainted" (e.g., from file, network, etc.)
2. Tracking taint propagation through memory and CPU operations
3. Providing a query API for plugins to check taint status

This enables a wide range of security analyses, including vulnerability discovery, privacy analysis, and reverse engineering.

## LLVM-based Analysis

PANDA can leverage LLVM for more powerful static and dynamic analysis techniques. The LLVM integration provides:

1. Improved performance for complex analyses
2. Access to LLVM's optimization and analysis capabilities
3. The ability to perform more sophisticated program analyses

```mermaid
flowchart LR
    TB["Translation Block"] --> TCG["TCG IR"]
    TCG -->|"Optional"| LLVM["LLVM IR"]
    TCG -->|"Default"| TExec["TCG Execution"]
    LLVM --> LExec["LLVM Execution"]
    LLVM --> Analysis["LLVM-based Analysis"]
```

PANDA can optionally translate TCG IR (QEMU's intermediate representation) to LLVM IR, enabling more sophisticated analyses that leverage LLVM's analysis capabilities.

Sources: [cpu-exec.c:204-213](), [translate-all.c:304-336]()

## Advanced Memory Analysis

PANDA provides several advanced memory analysis capabilities:

### Memory Mapping and Access Tracking

PANDA can track all memory mappings and memory accesses, enabling analysis of memory usage patterns, detection of memory leaks, and identification of memory corruption.

```mermaid
flowchart TD
    MemOp["Memory Operation"] --> AddrTrans["Address Translation"]
    AddrTrans --> TLB["TLB Lookup"]
    TLB -->|"Hit"| PhysAccess["Physical Memory Access"]
    TLB -->|"Miss"| PageWalk["Page Table Walk"]
    PageWalk --> PhysAccess
    PhysAccess --> MemCallbacks["Memory Callbacks"]
```

Sources: [cputlb.c](), [exec.c:498-535]()

### Shadow Memory

PANDA implements shadow memory techniques to associate metadata with memory locations, which is fundamental for implementations of taint analysis, memory safety checks, and other analyses that need to track per-byte properties.

## Execution Tracing and Analysis

PANDA enables detailed tracing of program execution, including:

1. Instruction traces
2. Basic block traces
3. Function call traces
4. Control flow analysis

This information is valuable for understanding program behavior, identifying bugs, and detecting malicious behavior.

```mermaid
flowchart TD
    subgraph "Execution Tracing"
        Exec["Program Execution"]
        Instr["Instruction Trace"]
        Block["Basic Block Trace"]
        Func["Function Call Trace"]
        Flow["Control Flow Graph"]
        
        Exec --> Instr
        Instr --> Block
        Block --> Func
        Func --> Flow
    end
    
    subgraph "Analysis Techniques"
        BugDetect["Bug Detection"]
        Vuln["Vulnerability Analysis"]
        Malware["Malware Analysis"]
        
        Flow --> BugDetect
        Flow --> Vuln
        Flow --> Malware
    end
```

Sources: [cpu-exec.c](), [translate-all.c]()

## OS-Level Introspection

PANDA provides introspection capabilities at the operating system level, allowing analysis of:

1. Process and thread information
2. File system operations
3. Network activities
4. System call patterns

This level of introspection enables detailed analysis of system behavior without modifying the target system.

```mermaid
flowchart TD
    VM["Virtual Machine"] --> Instr["Hardware Instruction Level"]
    Instr --> OSInter["OS-Level Introspection"]
    OSInter --> Proc["Process Tracking"]
    OSInter --> Files["File Operations"]
    OSInter --> Net["Network Activity"]
    OSInter --> Syscalls["System Calls"]
```

## Integration with External Tools

PANDA's analysis capabilities can be extended through integration with external analysis tools:

1. Export of execution traces to external formats
2. Integration with IDA Pro, Ghidra, and other reverse engineering tools
3. Custom data export APIs for specialized analyses

This flexibility allows researchers to combine PANDA's dynamic analysis capabilities with specialized analysis tools for comprehensive system analysis.

## Cross-Architecture Analysis

One of PANDA's key strengths is its architecture-neutral approach to dynamic analysis. The same analysis plugins can be used across different architectures (x86, ARM, MIPS, etc.) with minimal modification, enabling comparative analysis and broader applicability of analysis techniques.

Sources: [translate-all.c](), [cpu-exec.c](), [exec.c]()

## Practical Applications

PANDA's analysis techniques enable a wide range of practical applications:

| Application | Key Analysis Techniques | Example Use Case |
|-------------|------------------------|------------------|
| Vulnerability Research | Taint Analysis, Memory Analysis | Track user input through a program to identify potential buffer overflows |
| Malware Analysis | Execution Tracing, Memory Analysis | Trace malware execution without triggering anti-analysis features |
| Reverse Engineering | OS Introspection, API Monitoring | Understand proprietary protocols or file formats |
| Digital Forensics | Memory Analysis, Execution Replay | Reconstruct attack sequences from system memory captures |
| Software Testing | Execution Tracing, Bug Detection | Identify non-deterministic bugs through record and replay |

## Performance Considerations

While PANDA provides powerful analysis capabilities, different analysis techniques have varying performance impacts:

1. Basic execution tracing: Relatively low overhead (10-30%)
2. Memory access monitoring: Moderate overhead (50-200%)
3. Taint analysis: Significant overhead (10-100x slowdown)
4. Full system instrumentation: Very high overhead (can exceed 100x slowdown)

PANDA's record and replay system (see [Recording and Replay](#11.2)) helps mitigate these performance impacts by allowing heavy analyses to be performed during replay rather than during initial recording.

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MAINTAINERS](MAINTAINERS)
- [Makefile](Makefile)
- [Makefile.objs](Makefile.objs)
- [Makefile.target](Makefile.target)
- [block/Makefile.objs](block/Makefile.objs)
- [block/blkdebug.c](block/blkdebug.c)
- [block/blkverify.c](block/blkverify.c)
- [block/quorum.c](block/quorum.c)
- [configure](configure)
- [crypto/Makefile.objs](crypto/Makefile.objs)
- [crypto/random-platform.c](crypto/random-platform.c)
- [default-configs/sparc-softmmu.mak](default-configs/sparc-softmmu.mak)
- [docs/qemu-ga-ref.texi](docs/qemu-ga-ref.texi)
- [docs/qemu-qmp-ref.texi](docs/qemu-qmp-ref.texi)
- [docs/qemu_logo.pdf](docs/qemu_logo.pdf)
- [hw/net/net_rx_pkt.c](hw/net/net_rx_pkt.c)
- [hw/net/net_rx_pkt.h](hw/net/net_rx_pkt.h)
- [hw/net/net_tx_pkt.c](hw/net/net_tx_pkt.c)
- [hw/net/net_tx_pkt.h](hw/net/net_tx_pkt.h)
- [include/net/checksum.h](include/net/checksum.h)
- [include/net/eth.h](include/net/eth.h)
- [include/qemu/qdist.h](include/qemu/qdist.h)
- [net/checksum.c](net/checksum.c)
- [net/eth.c](net/eth.c)
- [rules.mak](rules.mak)
- [tests/.gitignore](tests/.gitignore)
- [tests/Makefile.include](tests/Makefile.include)
- [tests/fuzz-e1000e-test.c](tests/fuzz-e1000e-test.c)
- [tests/prom-env-test.c](tests/prom-env-test.c)
- [tests/qht-bench.c](tests/qht-bench.c)
- [tests/test-qdist.c](tests/test-qdist.c)
- [tests/test-qht-par.c](tests/test-qht-par.c)
- [util/qdist.c](util/qdist.c)

</details>



This guide provides instructions for contributing to the PANDA (Platform for Architecture-Neutral Dynamic Analysis) project. PANDA extends QEMU with additional capabilities for dynamic analysis of running systems, allowing for powerful analyses through its plugin system and record/replay functionality.

## Repository Structure

PANDA is organized as an extension to QEMU, with most PANDA-specific code residing in the `panda/` directory.

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["panda-re/panda<br/>Root directory"]
        QEMUCore["QEMU Core<br/>Files from upstream QEMU"]
        PANDACore["panda/<br/>PANDA core code"]
        Plugins["panda/plugins/<br/>Analysis plugins"]
        PyPANDA["panda/python/<br/>Python bindings"]
        
        Root --> QEMUCore
        Root --> PANDACore
        PANDACore --> Plugins
        PANDACore --> PyPANDA
    end
```

Sources: [Makefile.target:86-89](), [Makefile:313](), [.gitignore:115-174]()

## Setting Up a Development Environment

### Prerequisites

To contribute to PANDA, you'll need:

- A C/C++ development environment
- Python 3.x
- Git

### Dependencies

PANDA requires several dependencies for building:

```
build-essential
git
zlib1g-dev
libglib2.0-dev
libpixman-1-dev
libcapstone-dev
libprotobuf-dev
protobuf-compiler
python3-dev
python3-pip
```

Additional dependencies may be required for specific features like LLVM support.

### Getting the Source Code

Clone the PANDA repository:

```bash
git clone https://github.com/panda-re/panda.git
cd panda
```

Sources: [configure:1-576]()

## Building PANDA

### Configuration

PANDA uses a configure script to detect dependencies and create build files:

```bash
./configure --target-list="x86_64-softmmu" --enable-llvm
```

Common configuration options:

| Option | Description |
|--------|-------------|
| `--target-list` | Target architectures to build (e.g., `x86_64-softmmu`) |
| `--enable-llvm` | Enable LLVM JIT support |
| `--prefix` | Installation directory (default: `/usr/local`) |
| `--disable-werror` | Disable treating warnings as errors |

Sources: [configure:854-1327]()

### Building the Core

Build PANDA using make:

```bash
make -j$(nproc)
```

This builds both the QEMU binary with PANDA extensions and the libpanda shared library.

Sources: [Makefile:318-319](), [Makefile.target:220-238]()

### Building Plugins

PANDA plugins are built automatically as part of the main build process. You can specify which plugins to build:

```bash
make -j$(nproc) PANDA_PLUGINS="osi callstack_instr"
```

Plugins are built as shared libraries in `panda/plugins/` and installed to `$PREFIX/lib/panda/$TARGET_NAME/`.

Sources: [Makefile.target:275-293]()

## PANDA Architecture

PANDA extends QEMU by adding dynamic analysis capabilities through a system of callbacks and plugins.

```mermaid
graph TD
    subgraph "QEMU Infrastructure"
        CPUExec["CPU Execution<br/>Emulation core"]
        TranslationCache["Translation Cache<br/>Stores translated blocks"]
        TCG["Tiny Code Generator<br/>Dynamic binary translation"]
    end
    
    subgraph "PANDA Extensions"
        PANDACore["PANDA Core<br/>Dynamic analysis framework"]
        Callbacks["Callback System<br/>Hook system into QEMU"]
        RecordReplay["Record & Replay<br/>Execution recording"]
        PluginFramework["Plugin Framework<br/>Plugin infrastructure"]
    end
    
    subgraph "Plugin Layer"
        AnalysisPlugins["Analysis Plugins"]
        OSI["OS Introspection"]
        Taint["Taint Analysis"]
        CallStack["Callstack Tracking"]
    end
    
    CPUExec --> TranslationCache
    CPUExec --> TCG
    
    PANDACore -->|Extends| CPUExec
    PANDACore --> Callbacks
    PANDACore --> RecordReplay
    PANDACore --> PluginFramework
    
    Callbacks -->|Hooks into| CPUExec
    Callbacks -->|Hooks into| TCG
    
    PluginFramework --> AnalysisPlugins
    AnalysisPlugins --> OSI
    AnalysisPlugins --> Taint
    AnalysisPlugins --> CallStack
```

Sources: [Makefile.target:86-89](), [Makefile:313]()

## Developing PANDA Plugins

PANDA plugins are the primary way to extend PANDA with new analysis capabilities.

### Plugin Structure

Each PANDA plugin resides in its own directory under `panda/plugins/`. A basic plugin directory structure:

```
panda/plugins/my_plugin/
├── my_plugin.cpp       # Plugin implementation
├── my_plugin.h         # Plugin header
├── Makefile.plugin     # Plugin-specific build rules
└── README.md           # Plugin documentation
```

### Creating a New Plugin

1. Create a new directory for your plugin:
   ```bash
   mkdir -p panda/plugins/my_plugin
   ```

2. Create the plugin source files:
   - `my_plugin.cpp` - Main plugin implementation
   - `my_plugin.h` - Public interface (optional)
   - `Makefile.plugin` - Build configuration

3. Implement the basic plugin structure:
   ```c
   // my_plugin.cpp
   #include "panda/plugin.h"

   // For C++
   extern "C" {
   
   bool init_plugin(void *);
   void uninit_plugin(void *);
   
   }
   
   // Plugin initialization
   bool init_plugin(void *self) {
       // Register callbacks
       return true;
   }
   
   // Plugin cleanup
   void uninit_plugin(void *self) {
       // Unregister callbacks and clean up
   }
   ```

4. Create a minimal `Makefile.plugin`:
   ```makefile
   PLUGIN_NAME=my_plugin
   
   # Uncomment if your plugin has dependencies
   # PLUGIN_DEPS = another_plugin
   
   # Add C++ files (without extension)
   SRC_CXX = my_plugin
   
   # Uncomment to add protobuf support
   # PROTO_FILES = my_proto_file.proto
   
   # Include the PANDA plugin Makefile rules
   include $(PANDA_PLUGIN_DIR)/panda.plugin.mk
   ```

5. Add your plugin to the build:
   ```bash
   make -j$(nproc) PANDA_PLUGINS="my_plugin"
   ```

Sources: [Makefile.target:275-293]()

### Plugin Contribution Workflow

```mermaid
flowchart TD
    A["Identify Analysis Need"] --> B["Design Plugin Architecture"]
    B --> C["Implement Plugin"]
    C --> D["Test Plugin"]
    D --> E{Passes Tests?}
    E -->|No| C
    E -->|Yes| F["Document Plugin"]
    F --> G["Submit Pull Request"]
    G --> H["Maintainer Review"]
    H --> I{Approved?}
    I -->|No| J["Address Feedback"]
    J --> G
    I -->|Yes| K["Merge to Main Repository"]
```

Sources: [Makefile.target:275-293](), [.gitignore:115-174]()

## Testing Your Changes

### Building and Running Tests

PANDA includes tests to verify functionality:

```bash
make check
```

For testing plugins specifically, you'll typically need to run PANDA with your plugin and validate the results manually.

Sources: [tests/Makefile.include:1-177]()

### Debugging Techniques

1. **Using GDB with PANDA:**
   ```bash
   gdb --args panda-system-x86_64 -m 1G -replay my_recording
   ```

2. **Enabling debug output:**
   Set environment variables to enable debug output:
   ```bash
   PANDA_LOG=plugin.my_plugin=debug ./panda-system-x86_64 -m 1G -replay my_recording
   ```

## Contributing Process

### Making Changes

1. Create a branch for your changes:
   ```bash
   git checkout -b feature/my-new-feature
   ```

2. Make your changes, ensuring they follow the code style.

3. Test your changes thoroughly.

4. Commit your changes with descriptive messages:
   ```bash
   git commit -m "feature: Add new analysis capability to my_plugin"
   ```

### Submitting a Pull Request

1. Push your branch to GitHub:
   ```bash
   git push origin feature/my-new-feature
   ```

2. Create a pull request on GitHub with a clear description of your changes.

3. Wait for maintainer review and address any feedback.

### Code Style Guidelines

PANDA follows QEMU's code style with some additions:

- Use 4-space indentation
- Keep lines under 80 characters when possible
- Use descriptive variable and function names
- Add comments for complex code sections
- Document public API functions with doxygen-style comments

Sources: [rules.mak:1-383]()

## Additional Resources

- GitHub repository: https://github.com/panda-re/panda
- Documentation: Check the repository's `docs/` directory and plugin READMEs
- Issue tracker: Use GitHub Issues to report bugs or request features

By following these guidelines, you can contribute effectively to the PANDA project, whether by fixing bugs, adding new features, or creating analysis plugins.