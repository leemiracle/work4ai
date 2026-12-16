<!-- source: DeepWiki mcp.deepwiki.com · repo panda-re/panda · page 2 Architecture · fetched 2026-11-16 -->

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

