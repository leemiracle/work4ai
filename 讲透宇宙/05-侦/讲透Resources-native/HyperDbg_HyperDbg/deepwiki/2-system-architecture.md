<!-- source: DeepWiki mcp.deepwiki.com · repo HyperDbg/HyperDbg · page 2 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [hyperdbg/hyperdbg.sln](hyperdbg/hyperdbg.sln)
- [hyperdbg/include/SDK/headers/Constants.h](hyperdbg/include/SDK/headers/Constants.h)

</details>



## Purpose and Scope

This document describes the high-level system architecture of HyperDbg, including the layered component structure, inter-component dependencies, and communication mechanisms. It covers the organization of user-mode libraries, kernel-mode drivers, and the hypervisor layer, along with their relationships and interactions.

For information about specific debugging modes and their workflows, see [Debugging Modes](#3). For details on the command interface and processing pipeline, see [Command Interface](#4). For the hypervisor's VMX implementation details, see [Hypervisor Layer (VMM)](#2.3).

---

## Architectural Overview

HyperDbg employs a multi-layered architecture that spans three privilege levels: user-mode, kernel-mode, and VMX root mode (hypervisor). This design allows the debugger to intercept and analyze system behavior using hardware virtualization features while maintaining a modular, extensible codebase.

### High-Level Component Layers

```mermaid
graph TB
    subgraph "User Mode"
        CLI["hyperdbg-cli.exe<br/>Command Line Interface"]
        LIBHYPERDBG["libhyperdbg.dll<br/>SDK Library"]
        SCRIPT_ENGINE["script-engine.lib<br/>Script Compiler"]
        SYMBOL_PARSER["symbol-parser.lib<br/>Symbol Resolution"]
        KDSERIAL["kdserial.lib<br/>Serial Communication"]
    end
    
    subgraph "Kernel Mode"
        HYPERKD["hyperkd.sys<br/>Kernel Debugger Driver"]
        HYPERLOG["hyperlog.sys<br/>Message Logging"]
        HYPERTRACE["hypertrace.sys<br/>LBR/BTS Tracing"]
        HYPEREVADE["hyperevade.sys<br/>Transparency Layer"]
    end
    
    subgraph "VMX Root Mode"
        HYPERHV["hyperhv.dll<br/>Hypervisor Core"]
        EPT["EPT Manager"]
        VMEXIT["VM-Exit Dispatcher"]
        HOOKS["Hook Engine"]
    end
    
    CLI --> LIBHYPERDBG
    LIBHYPERDBG --> SCRIPT_ENGINE
    LIBHYPERDBG --> SYMBOL_PARSER
    LIBHYPERDBG --> KDSERIAL
    LIBHYPERDBG -->|"IOCTL"| HYPERKD
    
    HYPERKD --> HYPERLOG
    HYPERKD --> HYPERTRACE
    HYPERKD --> HYPERHV
    
    HYPERHV --> HYPEREVADE
    HYPERHV --> EPT
    HYPERHV --> VMEXIT
    HYPERHV --> HOOKS
```

Sources: [hyperdbg/hyperdbg.sln:1-337](), [README.md:155-162]()

The architecture follows a clear separation of concerns:
- **User Mode**: Provides the command interface, SDK, scripting, and symbol resolution
- **Kernel Mode**: Implements the debugger driver, logging, tracing, and transparency features
- **VMX Root**: Contains the hypervisor core with EPT management, VM-exit handling, and hooking mechanisms

---

## User-Mode Components

The user-mode layer consists of the command-line interface, core SDK library, and supporting libraries for scripting, symbol resolution, and communication.

### Component Structure

| Component | Project File | Purpose |
|-----------|-------------|---------|
| `hyperdbg-cli.exe` | [hyperdbg/hyperdbg-cli/hyperdbg-cli.vcxproj]() | Primary command-line interface for users |
| `libhyperdbg.dll` | [hyperdbg/libhyperdbg/libhyperdbg.vcxproj]() | Core SDK exposing debugger functionality |
| `script-engine.lib` | [hyperdbg/script-engine/script-engine.vcxproj]() | Compiles scripts to intermediate representation |
| `symbol-parser.lib` | [hyperdbg/symbol-parser/symbol-parser.vcxproj]() | Resolves PDB symbols and type information |
| `kdserial.lib` | [hyperdbg/kdserial/kdserial.vcxproj]() | Serial/TCP/named pipe communication |

### Dependency Graph

```mermaid
graph LR
    CLI["hyperdbg-cli"]
    LIB["libhyperdbg"]
    SCRIPT["script-engine"]
    SYMBOL["symbol-parser"]
    KDSERIAL["kdserial"]
    PDBEX["pdbex"]
    
    CLI --> LIB
    CLI --> KDSERIAL
    CLI --> SCRIPT
    
    LIB --> SCRIPT
    LIB --> SYMBOL
    
    SCRIPT --> SYMBOL
    SYMBOL --> PDBEX
```

Sources: [hyperdbg/hyperdbg.sln:6-44]()

### Library Responsibilities

**libhyperdbg.dll** serves as the primary SDK interface, exposing functions prefixed with `hyperdbg_u_*` for VMM control, debugging operations, and event management. It orchestrates communication with the kernel driver via IOCTL calls and manages remote debugging sessions.

**script-engine.lib** parses the HyperDbg scripting language (a C-like syntax) and generates a `SYMBOL_BUFFER` intermediate representation that can be executed in VMX root mode. The parse tables are generated using Python scripts and support LL1/LALR1 grammars.

**symbol-parser.lib** wraps Microsoft's DbgHelp API to provide symbol loading from local PDB files or the Microsoft Symbol Server. It maintains a `g_LoadedModules` vector containing `SYMBOL_LOADED_MODULE_DETAILS` structures with base addresses and PDB paths.

**kdserial.lib** implements the packet-based communication protocol for remote debugging, supporting serial ports, TCP sockets, and named pipes. Packets use the `DEBUGGER_REMOTE_PACKET` structure with checksum validation.

Sources: [hyperdbg/hyperdbg.sln:22-44](), [include/SDK/Headers/Constants.h:323]()

---

## Kernel-Mode Components

The kernel-mode layer implements the core debugger driver and specialized modules for logging, tracing, and transparency.

### Driver Architecture

```mermaid
graph TB
    HYPERKD["hyperkd.sys<br/>Main Debugger Driver"]
    HYPERLOG["hyperlog.sys<br/>Message Tracing"]
    HYPERTRACE["hypertrace.sys<br/>LBR/BTS Tracing"]
    HYPERHV["hyperhv.dll<br/>Hypervisor Module"]
    HYPEREVADE["hyperevade.sys<br/>Anti-Detection"]
    
    HYPERKD --> HYPERLOG
    HYPERKD --> HYPERTRACE
    HYPERKD --> HYPERHV
    HYPERHV --> HYPEREVADE
    
    HYPERKD -->|"IRP"| USERMODE["User Mode<br/>libhyperdbg"]
    HYPERLOG -->|"Logs"| BUFFER["Log Buffers"]
```

Sources: [hyperdbg/hyperdbg.sln:88-96]()

### Component Details

**hyperkd.sys** is the main kernel-mode driver that:
- Processes IOCTL requests from user-mode applications
- Manages event registration and action execution
- Coordinates with the hypervisor for VM-exit handling
- Implements breakpoint management and single-stepping
- Handles debugger mode packet communication

**hyperlog.sys** provides VMX root-compatible message tracing with:
- Pre-allocated circular buffers (regular and priority)
- Buffer size: `LogBufferSize = MaximumPacketsCapacity * (PacketChunkSize + sizeof(BUFFER_HEADER))`
- Non-blocking writes suitable for VMX root mode
- IRP-based delivery to user mode

**hypertrace.sys** implements Intel Last Branch Record (LBR) and Branch Trace Store (BTS) functionality for execution tracing.

**hyperevade.sys** (formerly part of hyperhv) contains transparency mechanisms to resist anti-debugging and anti-hypervisor detection techniques, controlled by the `g_CheckForFootprints` global flag.

Sources: [CHANGELOG.md:12-14](), [include/SDK/Headers/Constants.h:156-209]()

---

## Hypervisor Layer

The hypervisor layer operates in VMX root mode and provides the core virtualization and interception capabilities.

### Hypervisor Components

```mermaid
graph TB
    HYPERHV["hyperhv.dll<br/>Hypervisor Core"]
    
    subgraph "Memory Virtualization"
        EPT_MGR["EPT Manager<br/>Multiple EPTP"]
        EPT_HOOKS["EPT Hook Engine<br/>Hidden Breakpoints"]
        MONITOR["Memory Monitor<br/>R/W/X Interception"]
    end
    
    subgraph "Execution Control"
        VMEXIT["VM-Exit Dispatcher<br/>VmmCallbackTriggerEvents"]
        EVENTS["Event System<br/>Condition/Action"]
        INJECT["Interrupt Injection<br/>NMI/Exception"]
    end
    
    subgraph "System Hooks"
        SYSCALL["SYSCALL/SYSRET<br/>EFER Disable"]
        MSR["MSR Intercept<br/>RDMSR/WRMSR"]
        CPUID["CPUID Hook"]
        IO["I/O Port Hook"]
    end
    
    HYPERHV --> EPT_MGR
    HYPERHV --> VMEXIT
    
    EPT_MGR --> EPT_HOOKS
    EPT_MGR --> MONITOR
    
    VMEXIT --> EVENTS
    VMEXIT --> SYSCALL
    VMEXIT --> MSR
    VMEXIT --> CPUID
    VMEXIT --> IO
    
    EVENTS --> INJECT
```

Sources: [hyperdbg/hyperdbg.sln:14-19](), [README.md:107-123]()

### Key Hypervisor Features

**Multiple EPTP Model**: Introduced in v0.6.0, HyperDbg maintains per-core EPT tables with three configurations:
- Normal EPTP: Standard execution
- User-Disabled EPTP: Prevents user-mode execution (used for MBEC)
- Kernel-Disabled EPTP: Prevents kernel-mode execution

This model enables fine-grained memory monitoring and user-mode debugging capabilities.

**EPT Hook Engine**: Provides two types of EPT-based hooks:
- `!epthook`: Classic hidden breakpoints (0xCC-free)
- `!epthook2`: Inline hooks (detours-style)
- Pre-allocated pool: `MAXIMUM_NUMBER_OF_INITIAL_PREALLOCATED_EPT_HOOKS = 5`

**VM-Exit Dispatcher**: The `VmmCallbackTriggerEvents` function routes VM-exits to registered event handlers, evaluating conditions and executing actions in the script engine.

**SYSCALL/SYSRET Hooks**: Disables the `EFER.SCE` bit to cause `#UD` exceptions on SYSCALL/SYSRET instructions, allowing interception without VMCS-based exits. Includes Intel CET (Control-flow Enforcement Technology) support for shadow stack and IBT.

Sources: [CHANGELOG.md:415](), [include/SDK/Headers/Constants.h:256-260]()

---

## Communication Mechanisms

HyperDbg uses different communication mechanisms depending on the debugging mode and configuration.

### Communication Architecture

```mermaid
graph TB
    subgraph "Local Communication"
        USERAPP["User Application"]
        IOCTL["IOCTL Interface"]
        IRP["IRP Messages"]
        HYPERKD_LOCAL["hyperkd.sys"]
        
        USERAPP -->|"DeviceIoControl"| IOCTL
        IOCTL --> HYPERKD_LOCAL
        HYPERKD_LOCAL -->|"IRP_MJ_READ"| IRP
        IRP --> USERAPP
    end
    
    subgraph "Remote Communication"
        DEBUGGER["Debugger Machine"]
        SERIAL["Serial/COM"]
        TCP["TCP Socket<br/>Port 50000"]
        NAMEDPIPE["Named Pipe"]
        DEBUGGEE["Debuggee Machine<br/>hyperkd.sys"]
        
        DEBUGGER --> SERIAL
        DEBUGGER --> TCP
        DEBUGGER --> NAMEDPIPE
        
        SERIAL -->|"DEBUGGER_REMOTE_PACKET"| DEBUGGEE
        TCP -->|"DEBUGGER_REMOTE_PACKET"| DEBUGGEE
        NAMEDPIPE -->|"Local Debug"| DEBUGGEE
    end
```

Sources: [include/SDK/Headers/Constants.h:317-330]()

### IOCTL Interface

User-mode applications communicate with `hyperkd.sys` using IOCTL codes defined in [include/SDK/Headers/Ioctls.h](). The driver processes these requests in its `IRP_MJ_DEVICE_CONTROL` handler.

Key IOCTL operations include:
- Event registration and management
- Memory read/write operations
- Register manipulation
- Script execution
- VMM control (load/unload)

### Remote Debugging Protocol

Remote debugging uses a packet-based protocol with the following characteristics:

- **Packet Indicator**: `INDICATOR_OF_HYPERDBG_PACKET = 0x4859504552444247` ("HYPERDBG")
- **Default Port**: `DEFAULT_PORT = "50000"` for TCP connections
- **Buffer Size**: `COMMUNICATION_BUFFER_SIZE = PacketChunkSize + 0x100`
- **End-of-Buffer Markers**: 
  - Serial: `0x00 0x80 0xEE 0xFF`
  - TCP: `0x10 0x20 0x33 0x44`

The protocol supports checksum validation and handles both request/response patterns and asynchronous event delivery.

Sources: [include/SDK/Headers/Constants.h:415-443]()

### Message Tracing System

The message tracing system uses a dual-buffer approach:

| Buffer Type | Capacity | Purpose |
|-------------|----------|---------|
| Regular | `MaximumPacketsCapacity = 1000` | Standard log messages |
| Priority | `MaximumPacketsCapacityPriority = 50` | Critical/priority messages |

Each packet is `PacketChunkSize = 4096` bytes (one page). The buffers are circular and lock-free, suitable for VMX root mode operation.

Messages are tagged with operation codes (`OPERATION_LOG_INFO_MESSAGE`, `OPERATION_LOG_WARNING_MESSAGE`, etc.) and delivered to user mode via IRP completion.

Sources: [include/SDK/Headers/Constants.h:156-209]()

---

## Build System and Project Dependencies

The Visual Studio solution file defines the build order and inter-project dependencies.

### Project Dependency Tree

```mermaid
graph TB
    CLI["hyperdbg-cli"]
    TEST["hyperdbg-test"]
    
    LIB["libhyperdbg"]
    SCRIPT["script-engine"]
    SYMBOL["symbol-parser"]
    KDSERIAL["kdserial"]
    PDBEX["pdbex"]
    
    HYPERKD["hyperkd"]
    HYPERHV["hyperhv"]
    HYPERLOG["hyperlog"]
    HYPERTRACE["hypertrace"]
    HYPEREVADE["hyperevade"]
    
    CLI --> LIB
    CLI --> KDSERIAL
    CLI --> SCRIPT
    
    TEST --> LIB
    
    LIB --> SCRIPT
    LIB --> SYMBOL
    
    SCRIPT --> SYMBOL
    SYMBOL --> PDBEX
    
    HYPERKD --> HYPERHV
    HYPERKD --> HYPERLOG
    HYPERKD --> HYPERTRACE
    
    HYPERHV --> KDSERIAL
    HYPERHV --> HYPEREVADE
    
    HYPEREVADE --> HYPERLOG
```

Sources: [hyperdbg/hyperdbg.sln:1-337]()

### Build Configurations

The solution defines two build configurations:
- **debug|x64**: Debug build with optimizations disabled
- **release|x64**: Release build with optimizations enabled

Note: As of v0.15.0.0, the `hyperhv` project has build optimizations enabled even in debug builds for performance reasons.

### External Dependencies

HyperDbg incorporates several external libraries:

| Library | Location | Purpose |
|---------|----------|---------|
| Zydis | [include/zydis/]() | x86/x64 instruction disassembler |
| Keystone | [include/keystone/]() | Multi-architecture assembler |
| pdbex | [hyperdbg/dependencies/pdbex/]() | Advanced PDB parsing |

These are included as Git submodules and must be cloned with `git clone --recursive`.

Sources: [hyperdbg/hyperdbg.sln:184-204](), [README.md:45-48](), [CHANGELOG.md:71]()

---

## Version and Build Information

HyperDbg maintains version information in [include/SDK/Headers/Constants.h:19-153]():

```
VERSION_MAJOR = 0
VERSION_MINOR = 18
VERSION_PATCH = 0
```

The build system generates compile-time version strings:
- `CompleteVersion[]`: e.g., "v0.18.0"
- `BuildVersion[]`: Date/time stamp (e.g., "20260216.1415")
- `BuildSignature[]`: Combined version and timestamp

These constants are used for version checking between debugger and debuggee to ensure compatibility.

Sources: [include/SDK/Headers/Constants.h:19-153](), [CHANGELOG.md:7-9]()

---

## Module Import/Export System

HyperDbg uses a structured import/export system to define interfaces between components.

### Import Headers

User-mode imports are located in [include/SDK/Imports/User/]():
- `HyperDbgLibImports.h`: Functions exported by `libhyperdbg.dll`
- `HyperDbgScriptImports.h`: Functions exported by `script-engine.lib`
- `HyperDbgSymImports.h`: Functions exported by `symbol-parser.lib`

Kernel-mode imports are located in [include/SDK/imports/kernel/]():
- `HyperDbgVmmImports.h`: Functions exported by `hyperhv.dll`
- `HyperDbgHyperLogImports.h`: Functions exported by `hyperlog.sys`
- `HyperDbgHyperLogIntrinsics.h`: Intrinsics for VMX root logging
- `HyperDbgHyperTrace.h`: Functions exported by `hypertrace.sys`
- `HyperDbgHyperEvade.h`: Functions exported by `hyperevade.sys`

This separation allows each component to clearly define its public API while maintaining implementation encapsulation.

Sources: [hyperdbg/hyperdbg.sln:168-183]()

---

## Pool Tag and Memory Management

HyperDbg uses a consistent pool tag for kernel memory allocations:

```c
#define POOLTAG 0x48444247 // [H]yper[DBG] (HDBG)
```

This tag appears in all kernel memory allocations and can be used with tools like PoolMon to track memory usage.

Sources: [include/SDK/Headers/Constants.h:407-411]()

---

