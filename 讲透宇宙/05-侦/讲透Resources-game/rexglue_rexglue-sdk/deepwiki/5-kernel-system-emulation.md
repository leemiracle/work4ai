<!-- source: DeepWiki mcp.deepwiki.com · repo rexglue/rexglue-sdk · page 5 Kernel & System Emulation · fetched 2026-11-16 -->

# Kernel & System Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/kernel/init.h](include/rex/kernel/init.h)
- [include/rex/system/kernel_state.h](include/rex/system/kernel_state.h)
- [include/rex/system/xam/app_manager.h](include/rex/system/xam/app_manager.h)
- [include/rex/system/xthread.h](include/rex/system/xthread.h)
- [src/kernel/CMakeLists.txt](src/kernel/CMakeLists.txt)
- [src/kernel/kernel_init.cpp](src/kernel/kernel_init.cpp)
- [src/kernel/xboxkrnl/xboxkrnl_threading.cpp](src/kernel/xboxkrnl/xboxkrnl_threading.cpp)
- [src/system/kernel_state.cpp](src/system/kernel_state.cpp)
- [src/system/xam/app_manager.cpp](src/system/xam/app_manager.cpp)
- [src/system/xsocket.cpp](src/system/xsocket.cpp)
- [src/system/xthread.cpp](src/system/xthread.cpp)

</details>



## Purpose and Scope

The Kernel and System Emulation layer provides the core execution environment for recompiled Xbox 360 applications. It emulates the guest operating system by implementing the `xboxkrnl.exe` and `xam.xex` export libraries, managing guest threads, and maintaining the global system state. This layer acts as the bridge between the recompiled PowerPC code and the host operating system.

This page provides a high-level overview of the emulation architecture. For detailed technical specifications, see the following child pages:
- [KernelState & Thread Management](#5.1) — Details on the `KernelState` singleton, `XThread` lifecycles, and synchronization primitives.
- [Function Dispatcher & Calling Conventions](#5.2) — Technical details on `PPCContext` register mapping and the guest-to-host calling convention.
- [Xbox Kernel Exports (xboxkrnl)](#5.3) — Implementation details for core kernel APIs (memory, I/O, threading).
- [XAM Services](#5.4) — Overview of the Xbox Access Module, including user profiles and content management.

## Architecture Overview

The system emulation is centered around the `KernelState` class, which serves as the central authority for all emulated kernel objects and processes.

**System Emulation Entity Mapping**

```mermaid
graph TB
    subgraph "rex::system namespace (Code Entity Space)"
        KS["KernelState"]
        XT["XThread"]
        FD["FunctionDispatcher"]
        XM["XModule"]
        OT["ObjectTable"]
        AM["xam::AppManager"]
    end

    subgraph "Xbox 360 Concepts (Natural Language Space)"
        Process["Guest Process (Title/System/Idle)"]
        Thread["Guest Thread"]
        Exports["Kernel Exports (xboxkrnl/XAM)"]
        Handles["Object Handles"]
        Apps["System Applications (XGI/XMP)"]
    end

    KS -->|"manages"| Process
    XT -->|"emulates"| Thread
    FD -->|"dispatches"| Exports
    OT -->|"tracks"| Handles
    XM -->|"represents"| Process
    KS -->|"owns"| AM
    AM -->|"registers"| Apps
    
    KS --- FD
    KS --- OT
    XT --- KS
```
**Sources**: [src/system/kernel_state.cpp:53-124](), [include/rex/system/kernel_state.h:184-194](), [src/system/xthread.cpp:56-88](), [src/system/xam/app_manager.cpp:22-26]()

## KernelState & Thread Management

The `KernelState` singleton manages the global guest state, including the `ObjectTable`, `VirtualFileSystem`, and the three primary guest processes: `idle_process`, `system_process`, and `title_process` [src/system/kernel_state.cpp:113-124](). It also initializes the `KernelGuestGlobals` which contains the core object type structures and system-wide spinlocks [src/system/kernel_state.cpp:84-99]().

Guest threads are represented by the `XThread` class, which wraps a host thread and maintains a `PPCContext` for the recompiled code. `XThread` handles:
- **Thread Lifecycle**: Creation, suspension, and termination [src/system/xthread.cpp:138-145](), [src/kernel/xboxkrnl/xboxkrnl_threading.cpp:108-169]().
- **Thread Local Storage (TLS)**: Allocation and management of guest TLS slots [src/system/kernel_state.cpp:142-161]().
- **Processor Control Region (PCR)**: Each thread maintains a guest `X_KPCR` structure [include/rex/system/xthread.h:172-191]().
- **Fibers**: Support for XAPI fibers via host-side fiber switching and `FiberInfo` metadata [include/rex/system/kernel_state.h:175-182]().

For details, see [KernelState & Thread Management](#5.1).

**Sources**: [src/system/kernel_state.cpp:53-124](), [src/system/xthread.cpp:56-88](), [include/rex/system/kernel_state.h:106-133](), [include/rex/system/xthread.h:172-191]()

## Function Dispatcher & Calling Conventions

The `FunctionDispatcher` manages the execution of recompiled guest code. It is initialized by the `KernelState` and used to bridge guest address calls to host function implementations [src/system/kernel_state.cpp:64]().

Key features include:
- **Register Mapping**: Mapping PowerPC registers (r0-r31, f0-f31, etc.) to the `PPCContext` struct [include/rex/system/xthread.h:114-124]().
- **Export Thunking**: Kernel exports are implemented as C++ functions that access the guest state via the `REX_KERNEL_STATE()` macro [include/rex/system/kernel_state.h:72]().
- **Calling Context**: Thread-specific state is managed via `ThreadState` which is bound to the current host thread [include/rex/system/kernel_state.h:30]().

For details, see [Function Dispatcher & Calling Conventions](#5.2).

**Sources**: [src/system/kernel_state.cpp:64](), [include/rex/system/kernel_state.h:66-76](), [src/kernel/xboxkrnl/xboxkrnl_threading.cpp:44-78]()

## Xbox Kernel Exports (xboxkrnl)

The `rexruntime` library implements the core APIs found in `xboxkrnl.exe`. These are the primary interfaces used by guest applications for system interaction [src/kernel/CMakeLists.txt:38-57]().

| Subsystem | Key Responsibility | File Reference |
|-----------|--------------------|----------------|
| **Threading** | Thread creation (`ExCreateThread`), mutexes, and events. | [src/kernel/xboxkrnl/xboxkrnl_threading.cpp:108-169]() |
| **Memory** | Virtual memory allocation and heap management. | [src/kernel/xboxkrnl/xboxkrnl_memory.cpp]() |
| **I/O** | File system operations and asynchronous I/O completion. | [src/kernel/xboxkrnl/xboxkrnl_io.cpp]() |
| **Networking** | Socket management (`XSocket`) and Berkeley-style API. | [src/system/xsocket.cpp:36-61]() |
| **RTL/Misc** | String utilities, error handling, and runtime library functions. | [src/kernel/xboxkrnl/xboxkrnl_rtl.cpp]() |

For details, see [Xbox Kernel Exports (xboxkrnl)](#5.3).

**Sources**: [src/kernel/CMakeLists.txt:38-57](), [src/kernel/xboxkrnl/xboxkrnl_threading.cpp:108-169](), [src/system/xsocket.cpp:36-61]()

## XAM Services

The Xbox Access Module (XAM) provides high-level system services such as user profile management and content management.

- **AppManager**: Manages system applications (XMP, XGI, etc.) and UI overlays [src/system/kernel_state.cpp:67](), [src/kernel/kernel_init.cpp:26-30]().
- **ContentManager**: Handles STFS packages, DLC discovery, and save game management [src/system/kernel_state.cpp:75]().
- **UserProfiles**: Manages signed-in users and their associated metadata [src/system/kernel_state.cpp:68-69]().

For details, see [XAM Services](#5.4).

**Sources**: [src/system/kernel_state.cpp:67-76](), [src/kernel/CMakeLists.txt:5-30](), [src/kernel/kernel_init.cpp:25-35]()

## System Object Management

The kernel uses an `ObjectTable` to track guest handles and their corresponding host-side `XObject` instances.

**Object Translation Flow**

```mermaid
graph LR
    GuestHandle["Guest X_HANDLE (uint32_t)"]
    ObjTable["ObjectTable::LookupObject<T>()"]
    HostObj["XObject (XThread, XEvent, XSocket, etc.)"]
    NativePtr["XObject::GetNativeObject()"]
    GuestStruct["Guest Struct (X_KTHREAD, etc.)"]

    GuestHandle --> ObjTable
    ObjTable --> HostObj
    HostObj --> NativePtr
    NativePtr --> GuestStruct
```

Commonly emulated object types include:
- `ExThreadObjectType`: Tagged as `Thrd` [src/system/kernel_state.cpp:89]().
- `ExEventObjectType`: Tagged as `Evnt` [src/system/kernel_state.cpp:90]().
- `ExMutantObjectType`: Tagged as `Muta` [src/system/kernel_state.cpp:91]().
- `ExSemaphoreObjectType`: Tagged as `Sema` [src/system/kernel_state.cpp:92]().

**Sources**: [src/system/kernel_state.cpp:84-99](), [include/rex/system/kernel_state.h:144-154](), [src/kernel/xboxkrnl/xboxkrnl_threading.cpp:80-106](), [src/system/xsocket.cpp:36-39]()

---

