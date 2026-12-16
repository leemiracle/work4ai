<!-- source: DeepWiki mcp.deepwiki.com · repo qilingframework/qiling · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING](COPYING)
- [CREDITS.md](CREDITS.md)
- [ChangeLog](ChangeLog)
- [README.md](README.md)
- [TODO](TODO)
- [qiling/__init__.py](qiling/__init__.py)
- [qiling/arch/ppc_const.py](qiling/arch/ppc_const.py)
- [qiling/arch/utils.py](qiling/arch/utils.py)
- [qiling/const.py](qiling/const.py)
- [qiling/core.py](qiling/core.py)
- [qiling/core_hooks.py](qiling/core_hooks.py)
- [qiling/core_struct.py](qiling/core_struct.py)
- [qiling/os/linux/syscall.py](qiling/os/linux/syscall.py)
- [qiling/os/linux/thread.py](qiling/os/linux/thread.py)
- [qiling/os/posix/syscall/sched.py](qiling/os/posix/syscall/sched.py)
- [qiling/utils.py](qiling/utils.py)
- [qltool](qltool)
- [qltui.py](qltui.py)

</details>



This page explains the high-level architecture of the Qiling Framework and how its components interact to provide advanced binary emulation capabilities. This document focuses on the core structure and relationships between major components. For information about specific subsystems, see:

- [Qiling Core](#2.1)
- [Memory Management](#2.2)
- [Hooking System](#2.3)
- [Supported Architectures](#3)
- [Binary Loaders](#4)
- [OS Emulation](#5)

## System Overview

Qiling is a binary emulation framework built on top of Unicorn Engine. While Unicorn provides CPU instruction emulation, Qiling extends it with OS-level emulation, binary format loading, and advanced introspection capabilities.

The framework follows a modular design with specialized components for different aspects of emulation. Each component is designed to be extensible to support multiple architectures and operating systems.

## Core Components Diagram

```mermaid
graph TD
    subgraph "Qiling Core Structure"
        QL["Qiling Class"] --> QLMEM["Memory Manager"]
        QL --> QLARCH["Architecture Layer"]
        QL --> QLOS["OS Layer"]
        QL --> QLLDR["Loader"]
        QL --> QLHOOK["Core Hooks"]
        QL --> QLSTRUCT["Core Structs"]
        
        QLMEM --> MEM_OPS["Memory Operations"]
        MEM_OPS --> MAP["map/unmap"]
        MEM_OPS --> READ["read/write"]
        MEM_OPS --> SEARCH["search"]
        
        QLARCH --> ARCH_TYPES["Architecture Types"]
        ARCH_TYPES --> X86["x86/x86_64"]
        ARCH_TYPES --> ARM["ARM/ARM64"]
        ARCH_TYPES --> MIPS["MIPS"]
        ARCH_TYPES --> RISCV["RISCV/RISCV64"]
        ARCH_TYPES --> PPC["PowerPC"]
        
        QLOS --> OS_TYPES["OS Types"]
        OS_TYPES --> LINUX["Linux"]
        OS_TYPES --> WIN["Windows"]
        OS_TYPES --> MAC["macOS"]
        OS_TYPES --> UEFI["UEFI"]
        OS_TYPES --> DOS["DOS"]
        OS_TYPES --> QNX["QNX"]
        
        QLLDR --> LOAD_TYPES["Loader Types"]
        LOAD_TYPES --> ELF["ELF Loader"]
        LOAD_TYPES --> PE["PE Loader"]
        LOAD_TYPES --> MACHO["MachO Loader"]
        LOAD_TYPES --> UEFILDR["UEFI Loader"]
        
        QLHOOK --> HOOK_TYPES["Hook Types"]
        HOOK_TYPES --> CODE["Code Hooks"]
        HOOK_TYPES --> MEM["Memory Hooks"]
        HOOK_TYPES --> ADDR["Address Hooks"]
        
        QLSTRUCT --> STRUCT_OPS["Struct Operations"]
        STRUCT_OPS --> PACK["pack/unpack"]
    end
```

Sources: [qiling/core.py:35-775](), [qiling/const.py:10-98]()

## Component Initialization Flow

The Qiling object acts as the central coordinator for all components. When a Qiling instance is created, it initializes all necessary components based on the target architecture, OS, and binary format.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Qiling as "Qiling Class"
    participant Utils as "Utility Functions"
    participant Arch as "Architecture Layer"
    participant Memory as "Memory Manager"
    participant OS as "OS Layer"
    participant Loader as "Loader"
    participant Hooks as "Core Hooks"
    
    User->>Qiling: Qiling(argv, rootfs, ...)
    Qiling->>Utils: select_arch(archtype, ...)
    Utils->>Arch: Create architecture instance
    Arch-->>Qiling: Return architecture object
    
    Qiling->>Qiling: Initialize QlCoreStructs
    Qiling->>Qiling: Initialize QlCoreHooks
    
    Qiling->>Utils: select_loader(ostype, ...)
    Utils->>Loader: Create loader instance
    Loader-->>Qiling: Return loader object
    
    Qiling->>Utils: select_component('os', 'memory')
    Utils->>Memory: Create memory manager
    Memory-->>Qiling: Return memory manager
    
    Qiling->>Utils: select_os(ostype)
    Utils->>OS: Create OS instance
    OS-->>Qiling: Return OS object
    
    Qiling->>Loader: run()
    Loader->>Loader: Load binary into memory
    
    User->>Qiling: run()
    Qiling->>OS: run()
    OS->>Qiling: Return when emulation completes
```

Sources: [qiling/core.py:35-195](), [qiling/utils.py:296-416]()

## Execution Flow

During emulation, Qiling orchestrates the flow of execution between various components. The following diagram illustrates how components interact during the emulation process:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Qiling as "Qiling"
    participant OS as "OS Layer"
    participant Arch as "Architecture Layer"
    participant Mem as "Memory Manager"
    participant UC as "Unicorn Engine"
    participant Hooks as "Hooks"
    
    User->>Qiling: run()
    Qiling->>Qiling: Set up patching
    Qiling->>Qiling: write_exit_trap()
    Qiling->>OS: run()
    
    OS->>UC: emu_start(begin, end)
    
    loop Emulation
        UC->>Arch: Execute instruction
        
        alt Syscall encountered
            UC->>OS: Handle syscall
            OS->>Mem: Access memory if needed
            OS-->>UC: Return from syscall
        end
        
        alt Hook triggered
            UC->>Hooks: Execute hook callback
            Hooks->>User: User-defined callback
            User-->>Hooks: Return from callback
            Hooks-->>UC: Continue execution
        end
    end
    
    UC-->>OS: Emulation finished
    OS-->>Qiling: Return control
    Qiling-->>User: Return from run()
```

Sources: [qiling/core.py:561-594](), [qiling/core_hooks.py:149-300]()

## Core API

The Qiling class provides several key APIs that users interact with to control emulation:

| Category | Methods | Description |
|----------|---------|-------------|
| Emulation Control | `run()`, `emu_start()`, `emu_stop()`, `stop()` | Start, stop, and control emulation |
| Hooking | `hook_code()`, `hook_address()`, `hook_block()`, etc. | Register callbacks for various events |
| Memory | `mem.read()`, `mem.write()`, `mem.map()`, `mem.unmap()` | Access and manage memory |
| Stack | `stack_push()`, `stack_pop()`, `stack_read()`, `stack_write()` | Manipulate the stack |
| State | `save()`, `restore()` | Save and restore emulation state |
| Binary Patching | `patch()` | Modify binary code at runtime |
| Filesystem | `add_fs_mapper()`, `remove_fs_mapper()` | Map virtual paths to real files |

Sources: [qiling/core.py:200-741](), [qiling/core_hooks.py:376-608]()

## Memory Subsystem

The memory subsystem, accessible via `ql.mem`, manages memory allocation, access, and mapping. It serves as an abstraction layer over Unicorn's memory management, providing additional capabilities like memory searching, comprehensive mapping information, and permission management.

```mermaid
flowchart TD
    subgraph "Memory Management"
        MEM["QlMemoryManager"] --> MAP["map()"]
        MEM --> UNMAP["unmap()"]
        MEM --> READ["read()/write()"]
        MEM --> SEARCH["search()"]
        MEM --> MAP_INFO["map_info"]
        
        MAP --> SEGMENT["Memory Segments"]
        SEGMENT --> CODE["Code"]
        SEGMENT --> DATA["Data"]
        SEGMENT --> STACK["Stack"]
        SEGMENT --> HEAP["Heap"]
        
        MAP_INFO --> REGION["Memory Regions"]
        REGION --> ADDR["Address Range"]
        REGION --> PERM["Permissions"]
        REGION --> INFO["Region Info"]
    end
```

Sources: [qiling/core.py:202-209]()

## Hooking System

The hooking system, implemented in `QlCoreHooks`, allows interception of various events during emulation. This is essential for introspection, analysis, and dynamic modification of program behavior.

```mermaid
flowchart TD
    subgraph "Hooking System"
        HOOK["QlCoreHooks"] --> CODE["hook_code()"]
        HOOK --> BLOCK["hook_block()"]
        HOOK --> MEM["Memory Hooks"]
        HOOK --> ADDR["hook_address()"]
        HOOK --> INTR["hook_intr()"]
        
        CODE --> CODE_CB["Code Callbacks"]
        BLOCK --> BLOCK_CB["Block Callbacks"]
        
        MEM --> MEM_READ["hook_mem_read()"]
        MEM --> MEM_WRITE["hook_mem_write()"]
        MEM --> MEM_FETCH["hook_mem_fetch()"]
        MEM --> MEM_INVALID["hook_mem_invalid()"]
        
        ADDR --> ADDR_CB["Address Callbacks"]
        INTR --> INTR_CB["Interrupt Callbacks"]
    end
```

Sources: [qiling/core_hooks.py:149-400]()

## Class Hierarchy

Qiling uses a carefully designed class hierarchy to organize functionality. The main `Qiling` class inherits from `QlCoreHooks` and `QlCoreStructs` to incorporate hooking and structure handling capabilities.

```mermaid
classDiagram
    class QlCoreHooks {
        +hook_code()
        +hook_block()
        +hook_address()
        +hook_mem_read()
        +hook_mem_write()
    }
    
    class QlCoreStructs {
        +pack/unpack8/16/32/64()
    }
    
    class Qiling {
        +mem: QlMemoryManager
        +arch: QlArch
        +os: QlOs
        +loader: QlLoader
        +run()
        +emu_start()
        +emu_stop()
        +save()
        +restore()
        +patch()
    }
    
    class QlArch {
        <<abstract>>
        +regs
        +stack_push()
        +stack_pop()
    }
    
    class QlOs {
        <<abstract>>
        +run()
        +load_syscall()
    }
    
    class QlLoader {
        <<abstract>>
        +load()
        +map_memory()
    }
    
    class QlMemoryManager {
        +map()
        +unmap()
        +read()
        +write()
        +search()
    }
    
    QlCoreHooks <|-- Qiling
    QlCoreStructs <|-- Qiling
    
    Qiling *-- QlArch
    Qiling *-- QlOs
    Qiling *-- QlLoader
    Qiling *-- QlMemoryManager
```

Sources: [qiling/core.py:35-38](), [qiling/core_hooks.py:149-151](), [qiling/core_struct.py:21-22]()

## Multi-architecture and Multi-OS Support

One of Qiling's key features is its support for multiple architectures and operating systems through a flexible abstraction layer:

```mermaid
graph TD
    subgraph "Cross-Platform and Cross-Architecture Support"
        QILING["Qiling Framework"]
        
        QILING --> ARCHES["Architectures"]
        ARCHES --> X86["x86"]
        ARCHES --> X64["x86_64"]
        ARCHES --> ARM["ARM"]
        ARCHES --> ARM64["ARM64"]
        ARCHES --> MIPS["MIPS"]
        ARCHES --> RISCV["RISCV/RISCV64"]
        ARCHES --> PPC["PowerPC"]
        ARCHES --> A8086["8086"]
        
        QILING --> OSES["Operating Systems"]
        OSES --> LINUX["Linux"]
        OSES --> WIN["Windows"]
        OSES --> MAC["macOS"]
        OSES --> UEFI["UEFI"]
        OSES --> DOS["DOS"]
        OSES --> QNX["QNX"]
        OSES --> MCU["MCU"]
        OSES --> FREEBSD["FreeBSD"]
        
        QILING --> FORMATS["File Formats"]
        FORMATS --> ELF["ELF"]
        FORMATS --> PE["PE"]
        FORMATS --> MACHO["Mach-O"]
        FORMATS --> COM["COM/MBR"]
    end
```

Sources: [qiling/const.py:10-95](), [qiling/utils.py:375-416]()

## Factory Pattern for Component Creation

Qiling uses a factory pattern to create and initialize components based on the target architecture and OS. This design allows for extensibility and clean separation of concerns:

```mermaid
graph TD
    subgraph "Component Factory System"
        SELECT["selection functions"] --> ARCH["select_arch()"]
        SELECT --> OS["select_os()"]
        SELECT --> LOADER["select_loader()"]
        SELECT --> COMP["select_component()"]
        SELECT --> DEBUG["select_debugger()"]
        
        ARCH --> ARCH_MAP["Architecture Map"]
        ARCH_MAP --> ARCH_IMPL["Architecture Implementations"]
        
        OS --> OS_MAP["OS Map"]
        OS_MAP --> OS_IMPL["OS Implementations"]
        
        LOADER --> LOADER_MAP["Loader Map"]
        LOADER_MAP --> LOADER_IMPL["Loader Implementations"]
        
        COMP --> COMP_TYPES["Component Types"]
        COMP_TYPES --> COMP_IMPL["Component Implementations"]
        
        DEBUG --> DEBUG_MAP["Debugger Map"]
        DEBUG_MAP --> DEBUG_IMPL["Debugger Implementations"]
    end
```

Sources: [qiling/utils.py:296-374]()

## Thread Support

Qiling supports multi-threading for certain architectures and operating systems, enabling the emulation of thread-based programs:

```mermaid
graph TD
    subgraph "Thread Management"
        THREAD_MGR["QlLinuxThreadManagement"] --> THREADS["threads set"]
        THREAD_MGR --> CUR_THREAD["cur_thread"]
        THREAD_MGR --> MAIN_THREAD["main_thread"]
        
        THREAD_MGR --> OPS["Thread Operations"]
        OPS --> RUN["run()"]
        OPS --> STOP["stop()"]
        OPS --> ADD["add_thread()"]
        
        THREADS --> THREAD["QlLinuxThread"]
        THREAD --> THREAD_ID["thread_id"]
        THREAD --> STATUS["status"]
        THREAD --> TLS["thread-local storage"]
        THREAD --> CB["sched_cb"]
        
        THREAD --> ARCH_THREAD["Architecture-specific Threads"]
        ARCH_THREAD --> X86_THREAD["QlLinuxX86Thread"]
        ARCH_THREAD --> X64_THREAD["QlLinuxX8664Thread"]
        ARCH_THREAD --> ARM_THREAD["QlLinuxARMThread"]
        ARCH_THREAD --> ARM64_THREAD["QlLinuxARM64Thread"]
        ARCH_THREAD --> MIPS_THREAD["QlLinuxMIPS32Thread"]
    end
```

Sources: [qiling/os/linux/thread.py:29-627]()

## Summary

The Qiling Framework's core architecture is built around a modular design that abstracts architecture and OS-specific details, allowing for a consistent emulation interface across different targets. The central `Qiling` class orchestrates the interaction between components like memory management, architecture emulation, OS emulation, binary loading, and hooking.

This design enables Qiling to support a wide range of architectures, operating systems, and binary formats, making it a versatile tool for binary analysis, security research, and other applications requiring cross-platform emulation.

Sources: [qiling/core.py:35-775](), [qiling/utils.py:39-504](), [qiling/const.py:10-103]()

---

