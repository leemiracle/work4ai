# Page: Overview

# Overview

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

</details>



## Introduction to Qiling Framework

Qiling is an advanced binary emulation framework designed to emulate and analyze code across multiple platforms and architectures. It allows for the execution of binary code in a sandboxed environment without requiring the native operating system, enabling cross-platform analysis capabilities.

Unlike traditional emulators that focus solely on CPU instructions, Qiling provides a comprehensive framework that understands operating systems, file formats, system calls, and dynamic libraries, making it ideal for malware analysis, vulnerability research, and binary understanding.

For detailed information about specific subsystems, refer to the following pages:
- Core Architecture details: [Core Architecture](#2)
- Hooking capabilities: [Hooking System](#2.3)
- Architecture implementation: [Supported Architectures](#3)
- OS emulation details: [OS Emulation](#5)

Sources: [README.md:13-28]()

## Key Features

Qiling provides the following key capabilities:

- Multi-platform emulation (Windows, macOS, Linux, Android, BSD, UEFI, DOS, MBR)
- Multi-architecture support (x86, x86_64, ARM, ARM64, MIPS, RISC-V, PowerPC)
- Multiple file format support (PE, Mach-O, ELF, COM, MBR)
- Kernel component support (.sys, .ko, .kext) via Demigod
- Fully configurable sandbox environment
- Fine-grained hooking at various levels (instruction/memory/syscall/etc.)
- Virtual machine state management (save/restore execution state)
- Cross-architecture debugging
- Built-in debugger with reverse debugging
- Dynamic code patching
- Python-based framework for extensibility

Sources: [README.md:13-28](), [ChangeLog:241-245]()

## Architecture Overview

Qiling is built on top of the Unicorn Engine (CPU emulator) but extends it with OS emulation, binary loading, syscall handling, and more. Here's how the components fit together:

### Core Components Diagram

```mermaid
graph TD
    subgraph "Core Components"
        QilingClass["Qiling Class"] --> MemoryManager["Memory Manager"]
        QilingClass --> ArchLayer["Architecture Layer"]
        QilingClass --> OSLayer["OS Layer"]
        QilingClass --> Loader["Binary Loader"]
        QilingClass --> Hooks["Hooking System"]
        QilingClass --> Debugger["Debugger"]
    end

    subgraph "Architecture Support"
        ArchLayer --> x86["x86/x64"]
        ArchLayer --> ARM["ARM/ARM64"]
        ArchLayer --> MIPS["MIPS"]
        ArchLayer --> RISCV["RISC-V"]
        ArchLayer --> PPC["PowerPC"]
        ArchLayer --> M["Cortex-M"]
    end

    subgraph "OS Emulation"
        OSLayer --> Windows["Windows"]
        OSLayer --> Linux["Linux"]
        OSLayer --> macOS["macOS"]
        OSLayer --> UEFI["UEFI"]
        OSLayer --> DOS["DOS"]
        OSLayer --> QNX["QNX"]
    end

    subgraph "Loaders"
        Loader --> ELF["ELF Loader"]
        Loader --> PE["PE Loader"]
        Loader --> MachO["MachO Loader"]
        Loader --> UEFILoader["UEFI Loader"]
    end

    subgraph "External Dependencies"
        UnicornEngine["Unicorn Engine"] --> CPUEmulation["CPU Emulation"]
        Capstone["Capstone"] --> Disassembly["Disassembly"]
        Keystone["Keystone"] --> Assembly["Assembly"]
    end

    QilingClass --> UnicornEngine
    QilingClass --> Capstone
    QilingClass --> Keystone
```

Sources: [README.md:13-28](), [README.md:57-60]()

### Execution Flow

The following diagram illustrates how Qiling executes a binary:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Qiling as "Qiling Framework"
    participant Loader as "Binary Loader"
    participant Memory as "Memory Manager"
    participant OS as "OS Emulation"
    participant Arch as "Architecture Layer"
    participant Unicorn as "Unicorn Engine"

    User->>Qiling: Qiling([executable_path], rootfs)
    Qiling->>Loader: Load binary
    Loader->>Memory: Map memory regions
    Loader->>Qiling: Return entry point

    User->>Qiling: run()
    Qiling->>OS: Initialize OS environment
    OS->>OS: Set up syscalls/APIs
    
    Qiling->>Unicorn: emu_start(entry_point)
    
    loop Until completion/error
        Unicorn->>Arch: Execute instructions
        
        alt Syscall/API encountered
            Unicorn->>OS: Handle syscall/API
            OS->>Memory: Access memory if needed
            OS->>Qiling: Return result
        end
        
        alt Hook triggered
            Unicorn->>Qiling: Invoke hook callback
        end
    end
    
    Unicorn->>Qiling: Return from emulation
    Qiling->>User: Return control
```

Sources: [README.md:126-136](), [README.md:142-173]()

## Cross-Platform Support

One of Qiling's key strengths is its extensive cross-platform support matrix, enabling binary analysis across different architectures and operating systems.

### Support Matrix

| Architecture | Windows | Linux | macOS | UEFI | DOS | QNX |
|--------------|---------|-------|-------|------|-----|-----|
| x86          | ✓       | ✓     | ✓     |      | ✓   |     |
| x86_64       | ✓       | ✓     | ✓     | ✓    |     |     |
| ARM          |         | ✓     |       |      |     | ✓   |
| ARM64        |         | ✓     | ✓     |      |     |     |
| MIPS         |         | ✓     |       |      |     |     |
| RISC-V       |         | ✓     |       |      |     |     |
| PowerPC      |         | ✓     |       |      |     |     |

Sources: [README.md:15-17](), [ChangeLog:137-138](), [ChangeLog:217-219](), [ChangeLog:251-252]()

## Basic Usage Example

Using Qiling is straightforward. Here's a simple example to emulate a Windows executable:

```python
from qiling import Qiling

# Initialize Qiling instance
ql = Qiling(['examples/rootfs/x86_windows/bin/x86_hello.exe'], 'examples/rootfs/x86_windows')

# Start emulation
ql.run()
```

This example:
1. Imports the `Qiling` class
2. Creates a Qiling instance with the target binary and rootfs
3. Calls `run()` to start emulation

For more advanced usage, Qiling provides extensive API for hooking, patching, debugging, and analyzing code.

Sources: [README.md:126-136](), [README.md:142-173]()

## Comparison with Similar Projects

### Qiling vs. Unicorn Engine

While Qiling is built on top of Unicorn Engine, they serve different purposes:

- **Unicorn Engine**: A CPU emulator that focuses on emulating CPU instructions and memory, without awareness of higher-level concepts like libraries, system calls, or file formats.
  
- **Qiling Framework**: A higher-level system that leverages Unicorn for CPU emulation but adds OS understanding, file format loaders, dynamic linkers, and syscall/API handlers, enabling full binary emulation.

### Qiling vs. QEMU User Mode

QEMU user mode offers similar functionality but with key differences:

- **Analysis Framework**: Qiling is a true analysis framework that allows building custom analysis tools in Python.
  
- **Instrumentation**: Qiling supports dynamic instrumentation and runtime code patching.

- **Cross-platform**: Qiling can run binaries from one OS on a different host OS (e.g., Windows PE on Linux).

- **Platform Support**: Qiling supports more platforms, including Windows, macOS, Linux, UEFI, and BSD.

Sources: [README.md:72-112]()

## Core Abstractions

The following diagram illustrates the key class relationships in Qiling:

```mermaid
classDiagram
    class Qiling {
        +run()
        +hook_code()
        +hook_address()
        +patch()
        +save()
        +restore()
    }
    
    class QlMemoryManager {
        +map()
        +unmap()
        +read()
        +write()
        +search()
    }
    
    class QlArch {
        <<abstract>>
        +regs
    }
    
    class QlOs {
        <<abstract>>
        +run()
        +set_api()
    }
    
    class QlLoader {
        <<abstract>>
        +load()
    }
    
    QlArch <|-- QlArchX86
    QlArch <|-- QlArchARM
    QlArch <|-- QlArchMIPS
    QlArch <|-- QlArchRISCV
    QlArch <|-- QlArchPPC
    
    QlOs <|-- QlOsWindows
    QlOs <|-- QlOsLinux
    QlOs <|-- QlOsMacos
    QlOs <|-- QlOsUefi
    QlOs <|-- QlOsDos
    QlOs <|-- QlOsQnx
    
    QlLoader <|-- QlLoaderELF
    QlLoader <|-- QlLoaderPE
    QlLoader <|-- QlLoaderMACHO
    
    Qiling *-- QlMemoryManager
    Qiling *-- QlArch
    Qiling *-- QlOs
    Qiling *-- QlLoader
```

Sources: [README.md:126-136](), [qiling/__init__.py:1-10](), [qiling/arch/ppc_const.py:1-130]()

This class hierarchy shows how Qiling abstracts different architectures, operating systems, and file formats through a clean inheritance-based design, allowing easy extension to support new platforms.

The `Qiling` class serves as the main entry point and orchestrates the interaction between components. Users only need to interact with this main class for most operations, making the API clean and accessible despite the complex underlying systems.

---

# Page: Core Architecture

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

# Page: Qiling Core

# Qiling Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This page provides detailed documentation on the Qiling Core system - the central orchestration mechanism of the Qiling Framework. The Qiling Core manages all aspects of binary emulation, coordinates various components, and provides the primary API for users.

For memory management details, see [Memory Management](#2.2). For information about the hooking system, see [Hooking System](#2.3).

## Overview

The Qiling Core is primarily implemented through the `Qiling` class, which serves as the central control point for the entire emulation framework. This class connects all components including the memory manager, architecture layer, OS emulation, binary loader, and debugging capabilities.

```mermaid
classDiagram
    class QlCoreStructs {
        +pack()/unpack()
        +pack64()/unpack64()
        +pack32()/unpack32()
        +pack16()/unpack16()
        +pack8()/unpack8()
    }
    
    class QlCoreHooks {
        +hook_code()
        +hook_address()
        +hook_block()
        +hook_mem_read()
        +hook_mem_write()
        +hook_intr()
    }
    
    class Qiling {
        +mem
        +arch
        +os
        +loader
        +log
        +run()
        +stop()
        +emu_start()/emu_stop()
        +save()/restore()
        +patch()
        +stack_push()/stack_pop()
    }
    
    QlCoreStructs <|-- Qiling
    QlCoreHooks <|-- Qiling
```

Sources: [qiling/core.py:34-35](qiling/core.py:34-35), [qiling/core_struct.py:21-22](qiling/core_struct.py:21-22), [qiling/core_hooks.py:150-151](qiling/core_hooks.py:150-151)

## Core Architecture

The Qiling Core manages several critical components that together enable binary emulation:

```mermaid
graph TD
    A["Qiling Core"] --> B["Memory Manager (mem)"]
    A --> C["Architecture Layer (arch)"]
    A --> D["OS Layer (os)"]
    A --> E["Loader (loader)"]
    A --> F["Logging System (log)"]
    A --> G["Hook System"]
    
    B --> B1["Memory Mapping/Unmapping"]
    B --> B2["Memory Read/Write"]
    B --> B3["Memory Search"]
    
    C --> C1["x86/x64"]
    C --> C2["ARM/ARM64"]
    C --> C3["MIPS"]
    C --> C4["Other Architectures"]
    
    D --> D1["Windows"]
    D --> D2["Linux"]
    D --> D3["macOS"]
    D --> D4["Other OS"]
    
    E --> E1["ELF Loader"]
    E --> E2["PE Loader"]
    E --> E3["MachO Loader"]
    E --> E4["UEFI Loader"]
    
    G --> G1["Code Hooks"]
    G --> G2["Memory Hooks"]
    G --> G3["Address Hooks"]
```

Sources: [qiling/core.py:201-242](qiling/core.py:201-242)

### Key Components

1. **Memory Manager** (`ql.mem`): Handles all memory operations including mapping, reading, writing, and searching.

2. **Architecture Layer** (`ql.arch`): Provides architecture-specific functionality, including register access and instruction handling for various CPU architectures like x86, ARM, MIPS, etc.

3. **OS Layer** (`ql.os`): Emulates operating system behaviors, manages syscalls, APIs, file systems, and thread management.

4. **Loader** (`ql.loader`): Loads and prepares different executable formats (ELF, PE, MachO, etc.) for emulation.

5. **Logging System** (`ql.log`): Provides configurable logging with different verbosity levels.

6. **Hook System**: Enables interception and modification of execution, memory access, and other events.

Sources: [qiling/core.py:204-252](qiling/core.py:204-252), [qiling/utils.py:297-415](qiling/utils.py:297-415)

## Initialization Process

When creating a new Qiling instance, a complex initialization process sets up all the components:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Qiling as "Qiling Class"
    participant Utils as "Utility Functions"
    participant Arch as "Architecture Layer"
    participant Loader as "Binary Loader"
    participant Memory as "Memory Manager"
    participant OS as "OS Layer"
    
    User->>Qiling: __init__(argv, rootfs, ...)
    Qiling->>Qiling: Process arguments
    
    opt Architecture/OS detection
        Qiling->>Utils: ql_guess_emu_env(path)
        Utils-->>Qiling: archtype, ostype, endian
    end
    
    Qiling->>Utils: select_arch(archtype, ...)
    Utils-->>Qiling: Architecture class
    Qiling->>Arch: Initialize architecture
    
    Qiling->>Qiling: Initialize QlCoreStructs and QlCoreHooks
    
    Qiling->>Utils: profile_setup(ostype, profile)
    Utils-->>Qiling: Configuration profile
    
    Qiling->>Utils: select_loader(ostype, libcache)
    Utils-->>Qiling: Loader class
    Qiling->>Loader: Initialize loader
    
    Qiling->>Utils: select_component('os', 'memory')
    Utils-->>Qiling: Memory Manager class
    Qiling->>Memory: Initialize memory manager
    
    Qiling->>Utils: select_os(ostype)
    Utils-->>Qiling: OS class
    Qiling->>OS: Initialize OS
    
    Qiling->>Loader: run()
    Loader->>Memory: Map memory regions
    
    Qiling->>Qiling: _init_stop_guard()
    Note over Qiling: Initialization complete
```

Sources: [qiling/core.py:35-197](qiling/core.py:35-197), [qiling/utils.py:278-415](qiling/utils.py:278-415)

### Initialization Steps:

1. **Process Arguments**: Validate input parameters like `argv`, `rootfs`, etc.
```python
# Key initialization parameters
def __init__(
    self,
    argv = [],              # Binary path and arguments
    rootfs = r'.',          # Root filesystem path
    env = {},               # Environment variables
    code = None,            # Code to execute (alternative to argv)
    ostype = None,          # OS type (auto-detected if None)
    archtype = None,        # Architecture type (auto-detected if None)
    verbose = QL_VERBOSE.DEFAULT,  # Verbosity level
    profile = None,         # Configuration profile
    multithread = False,    # Multi-threading support
    # ... and more parameters
):
```

2. **Architecture/OS Detection**: If not specified, automatically detect the binary type, architecture, and operating system.

3. **Component Selection and Initialization**:
   - Select and initialize the architecture-specific backend
   - Initialize core structures and hooks
   - Set up logging with specified verbosity
   - Load configuration profile
   - Initialize binary loader, memory manager, and OS layer

4. **Binary Loading**: Run the loader to prepare the binary for emulation.

5. **Exit Guard Setup**: Configure mechanisms to detect when emulation should terminate.

Sources: [qiling/core.py:35-197](qiling/core.py:35-197), [qiling/utils.py:278-293](qiling/utils.py:278-293)

## Runtime Control

The Qiling Core provides methods to control the emulation process:

### Running Emulation

The primary method for starting emulation is `run()`:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Qiling as "Qiling Core"
    participant Loader as "Loader"
    participant OS as "OS Layer"
    participant Unicorn as "Unicorn Engine"
    
    User->>Qiling: run(begin, end, timeout, count)
    Qiling->>Qiling: Store emulation parameters
    
    opt Debugger specified
        Qiling->>Qiling: Initialize debugger
    end
    
    Qiling->>Qiling: do_bin_patch()
    Qiling->>Qiling: write_exit_trap()
    
    Qiling->>OS: run()
    OS->>Unicorn: emu_start()
    
    loop Until completion/error
        Unicorn->>OS: Execute instructions
        OS->>OS: Handle syscalls/APIs
        
        alt Hook triggered
            Unicorn->>Qiling: Invoke hook callbacks
        end
    end
    
    Unicorn-->>OS: Emulation complete
    OS-->>Qiling: Execution return
    
    opt Debugger attached
        Qiling->>Qiling: Run debugger
    end
    
    Qiling-->>User: Return control
```

Sources: [qiling/core.py:561-592](qiling/core.py:561-592)

The `run()` method:
1. Sets emulation parameters (entry/exit points, timeout, instruction count)
2. Initializes a debugger if specified
3. Applies binary patches if any were defined
4. Sets up exit traps for clean termination
5. Delegates to the OS layer to start emulation
6. Runs the debugger if attached

### Low-level Control

For more direct control, Qiling provides lower-level methods:

```python
# Start emulation with specific parameters
def emu_start(self, begin, end, timeout=0, count=0):
    # begin: start address
    # end: end address
    # timeout: in microseconds (0 = no timeout)
    # count: max instructions (0 = no limit)
    
# Stop emulation immediately
def emu_stop(self):
    
# Stop all threads (for multi-threaded emulation)
def stop(self):
```

Sources: [qiling/core.py:726-750](qiling/core.py:726-750)

### State Management

Qiling can save and restore emulation state:

```python
# Save emulation state
def save(self, reg=True, mem=True, hw=False, fd=False, 
         cpu_context=False, os=False, loader=False, *, snapshot=None):
    # reg: register values
    # mem: memory layout and content
    # hw: hardware state (baremetal only)
    # fd: file descriptors
    # cpu_context: Unicorn CPU context
    # os: OS-specific state
    # loader: loader state
    # snapshot: file to save state to
    
# Restore emulation state
def restore(self, saved_states={}, *, snapshot=None):
    # saved_states: state dictionary from save()
    # snapshot: file to load state from
```

Sources: [qiling/core.py:609-698](qiling/core.py:609-698)

## Stack and Memory Manipulation

Qiling provides convenient methods for stack manipulation:

```python
# Push data onto stack
def stack_push(self, data):
    
# Pop data from stack
def stack_pop(self):
    
# Read from stack at offset
def stack_read(self, offset):
    
# Write to stack at offset
def stack_write(self, offset, data):
```

Sources: [qiling/core.py:709-724](qiling/core.py:709-724)

For binary patching:

```python
# Patch binary or library
def patch(self, offset, data, target=None):
    # offset: offset in target
    # data: patch data
    # target: library name (None for main binary)
```

Sources: [qiling/core.py:594-607](qiling/core.py:594-607), [qiling/core.py:503-516](qiling/core.py:503-516)

## Multi-threading Support

Qiling supports multi-threaded emulation. When enabled:

1. The framework manages multiple threads and their scheduling
2. Thread context switching is handled automatically
3. Thread-specific state (registers, TLS, etc.) is maintained

```python
# Initialize with multi-threading
ql = Qiling(["./binary"], "./rootfs", multithread=True)
```

Under the hood, threads are implemented as greenlets (using gevent) with:

```python
# Linux thread management
class QlLinuxThreadManagement:
    def __init__(self, ql):
        self.threads = set()  # Track all threads
        self._main_thread = None  # Main thread
        self._cur_thread = None  # Currently executing thread
        
    def run(self):
        # Initialize and run the main thread
        
    def stop(self):
        # Stop all threads
```

Sources: [qiling/os/linux/thread.py:537-627](qiling/os/linux/thread.py:537-627), [qiling/core.py:67-72](qiling/core.py:67-72)

## Core Properties and Configuration

Qiling Core provides numerous properties for configuration and status:

| Property | Description | Type |
|----------|-------------|------|
| `mem` | Memory manager | `QlMemoryManager` |
| `arch` | Architecture layer | `QlArch` |
| `os` | OS emulation layer | `QlOs` |
| `loader` | Binary loader | `QlLoader` |
| `log` | Logger | `Logger` |
| `verbose` | Verbosity level | `QL_VERBOSE` |
| `path` | Binary path | `str` |
| `rootfs` | Root filesystem path | `str` |
| `argv` | Command line arguments | `list` |
| `env` | Environment variables | `dict` |
| `multithread` | Multi-threading enabled | `bool` |
| `debugger` | Debugger configuration | `bool/str` |
| `emu_state` | Current emulation state | `QL_STATE` |

Sources: [qiling/core.py:199-502](qiling/core.py:199-502)

Particularly important is the `verbose` property, which controls output verbosity:

```python
# Verbosity levels (from QL_VERBOSE enum)
DISABLED = -1   # turn off all output
OFF = 0         # output only warnings
DEFAULT = 1     # output warnings and process information
DEBUG = 4       # output debug information, including syscalls
DISASM = 10     # output all assembly instructions
DUMP = 20       # output all logs, instructions and registers
```

Sources: [qiling/const.py:40-46](qiling/const.py:40-46)

## Initialization Example

Here's a complete example of initializing and using the Qiling Core:

```python
from qiling import Qiling
from qiling.const import QL_VERBOSE

# Initialize Qiling with a binary and rootfs
ql = Qiling(
    argv=["./examples/rootfs/x8664_linux/bin/x8664_hello"],
    rootfs="./examples/rootfs/x8664_linux",
    verbose=QL_VERBOSE.DEBUG
)

# Add a hook to trace execution
def trace_callback(ql, address, size):
    print(f"Executing at {address:#x}")
    
ql.hook_code(trace_callback)

# Patch a specific address
ql.patch(0x1234, b"\x90\x90")  # NOP instructions

# Run the emulation
ql.run()

# Access results
print(f"Program returned: {ql.os.exit_code}")
```

Sources: [qltool:259-320](qltool:259-320)

## Utility Functions

Qiling Core relies on several utility functions from `qiling/utils.py`:

1. **Format Detection**: `ql_guess_emu_env()` - Automatically detects binary format, architecture, and OS.

2. **Component Selection**:
   - `select_arch()` - Selects architecture implementation
   - `select_os()` - Selects OS implementation
   - `select_loader()` - Selects appropriate loader
   - `select_debugger()` - Selects debugger implementation

3. **Profile Setup**: `profile_setup()` - Loads configuration profiles.

Sources: [qiling/utils.py:278-447](qiling/utils.py:278-447)

## Conclusion

The Qiling Core serves as the central orchestration mechanism of the Qiling Framework, connecting and managing all components needed for binary emulation. Through the `Qiling` class, users can configure the emulation environment, control execution, intercept events through hooks, and analyze program behavior.

The core's modular design makes it easy to extend and adapt for different architectures, operating systems, and binary formats, making it a powerful tool for binary analysis, vulnerability research, and security testing.

Sources: [qiling/core.py:35-774](qiling/core.py:35-774)

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiling/arch/utils.py](qiling/arch/utils.py)
- [qiling/const.py](qiling/const.py)
- [qiling/core.py](qiling/core.py)
- [qiling/core_hooks.py](qiling/core_hooks.py)
- [qiling/core_struct.py](qiling/core_struct.py)
- [qiling/os/filestruct.py](qiling/os/filestruct.py)
- [qiling/os/linux/syscall.py](qiling/os/linux/syscall.py)
- [qiling/os/linux/thread.py](qiling/os/linux/thread.py)
- [qiling/os/memory.py](qiling/os/memory.py)
- [qiling/os/posix/const.py](qiling/os/posix/const.py)
- [qiling/os/posix/const_mapping.py](qiling/os/posix/const_mapping.py)
- [qiling/os/posix/filestruct.py](qiling/os/posix/filestruct.py)
- [qiling/os/posix/syscall/fcntl.py](qiling/os/posix/syscall/fcntl.py)
- [qiling/os/posix/syscall/mman.py](qiling/os/posix/syscall/mman.py)
- [qiling/os/posix/syscall/net.py](qiling/os/posix/syscall/net.py)
- [qiling/os/posix/syscall/random.py](qiling/os/posix/syscall/random.py)
- [qiling/os/posix/syscall/sched.py](qiling/os/posix/syscall/sched.py)
- [qiling/os/posix/syscall/sendfile.py](qiling/os/posix/syscall/sendfile.py)
- [qiling/os/posix/syscall/socket.py](qiling/os/posix/syscall/socket.py)
- [qiling/os/posix/syscall/stat.py](qiling/os/posix/syscall/stat.py)
- [qiling/os/posix/syscall/unistd.py](qiling/os/posix/syscall/unistd.py)
- [qiling/utils.py](qiling/utils.py)
- [qltool](qltool)
- [qltui.py](qltui.py)

</details>



## Overview

This page documents the memory management subsystem in Qiling Framework, a critical component responsible for maintaining the virtual memory address space for emulated processes. Memory management in Qiling handles memory mapping, memory access, permissions control, and heap allocation to provide a faithful emulation environment.

The memory management subsystem is primarily centered around the `QlMemoryManager` class, which provides a comprehensive set of capabilities for manipulating memory during emulation.

Sources: [qiling/os/memory.py:23-649](), [qiling/core.py:203-209]()

## Memory Manager Architecture

The memory management subsystem consists of two primary classes:

1. `QlMemoryManager` - Core memory management class that handles memory operations
2. `QlMemoryHeap` - Helper class that implements a simple heap for dynamic memory allocation

### Memory Manager Class Structure

```mermaid
classDiagram
    class Qiling {
        +mem: QlMemoryManager
    }

    class QlMemoryManager {
        -map_info: List[MapInfoEntry]
        -mmio_cbs: Dict
        -max_mem_addr: int
        -pagesize: int
        +add_mapinfo()
        +del_mapinfo()
        +change_mapinfo()
        +get_mapinfo()
        +map()
        +map_anywhere()
        +map_mmio()
        +unmap()
        +read()
        +write()
        +read_ptr()
        +write_ptr()
        +search()
        +is_available()
        +is_mapped()
        +find_free_space()
        +align()
        +align_up()
    }

    class QlMemoryHeap {
        -chunks: List[Chunk]
        -start_address: int
        -end_address: int
        -current_alloc: int
        -current_use: int
        -mem_alloc: List
        +alloc()
        +free()
        +size()
        +clear()
    }

    class Chunk {
        -inuse: bool
        -address: int
        -size: int
    }

    Qiling --> QlMemoryManager : "contains"
    QlMemoryManager ..> QlMemoryHeap : "may use"
    QlMemoryHeap o-- Chunk : "contains"
```

Sources: [qiling/os/memory.py:23-649](), [qiling/os/memory.py:651-796](), [qiling/core.py:203-209]()

### Memory Map Information

The `QlMemoryManager` tracks all mapped memory regions through the `map_info` list, which contains tuples of `MapInfoEntry` type. Each entry provides detailed information about a memory region:

```mermaid
graph TD
    subgraph "map_info list"
        MI1["MapInfoEntry 1"]
        MI2["MapInfoEntry 2"]
        MI3["MapInfoEntry 3"]
    end

    subgraph "MapInfoEntry contents"
        MIC["(range_start, range_end, permissions, range_label, is_mmio)"]
    end

    MI1 --- MIC
    MI2 --- MIC
    MI3 --- MIC
```

The `map_info` list is always kept sorted by the memory range start address, which enables efficient lookup and memory region management.

Sources: [qiling/os/memory.py:83-94](), [qiling/os/memory.py:154-182]()

## Memory Mapping Operations

### Memory Mapping Process

```mermaid
flowchart TD
    A["Memory Mapping Request"] --> B{"Is address specified?"}
    B -->|"Yes (Fixed Mapping)"| C["Check if address range is available"]
    B -->|"No (Flexible Mapping)"| D["Find free space using find_free_space()"]
    
    C -->|"Available"| F["Map memory with unicorn.mem_map()"]
    C -->|"Not Available"| G{"MAP_FIXED_NOREPLACE?"}
    
    G -->|"Yes"| H["Return -EEXIST error"]
    G -->|"No"| I["Unmap existing memory in the range"]
    I --> F
    
    D --> F
    
    F --> J["Add entry to map_info list"]
    J --> K["Set memory permissions"]
```

The memory mapping process involves several key functions:

1. `map()` - Maps memory at a specific address with specified permissions
2. `map_anywhere()` - Maps memory at any available location with specified permissions
3. `map_mmio()` - Maps memory-mapped I/O regions with read/write callbacks

Sources: [qiling/os/memory.py:600-648](), [qiling/os/posix/syscall/mman.py:76-205]()

### Memory Unmapping Process

Memory unmapping is handled by:

1. `unmap()` - Unmaps a specific memory region
2. `unmap_between()` - Unmaps any memory regions within a specified range
3. `unmap_all()` - Unmaps all memory regions

These functions update the `map_info` list and call Unicorn's `mem_unmap()` function.

Sources: [qiling/os/memory.py:426-463](), [qiling/os/posix/syscall/mman.py:18-53]()

## Memory Access Operations

### Reading and Writing Memory

The memory subsystem provides several methods for reading and writing memory:

1. Basic memory access:
   - `read()` - Read bytes from memory
   - `write()` - Write bytes to memory

2. Structured memory access:
   - `read_ptr()` - Read a pointer value from memory
   - `write_ptr()` - Write a pointer value to memory
   - `string()` - Read or write a string to memory (legacy method)

These operations utilize Unicorn's memory access functions internally.

Sources: [qiling/os/memory.py:304-388](), [qiling/os/posix/syscall/unistd.py:387-436]()

### Memory Searching

The `search()` method allows searching for byte patterns or regular expressions in memory:

```mermaid
flowchart TD
    A["search(needle, begin, end)"] --> B["Determine search boundaries"]
    B --> C["Identify relevant memory ranges"]
    C --> D["For each range, read memory"]
    D --> E["Search for pattern in memory chunk"]
    E --> F["Collect and return matched addresses"]
```

Sources: [qiling/os/memory.py:389-424]()

## Memory Management Utilities

### Address Alignment

The memory manager provides utility methods for address alignment:

1. `align(value, alignment)` - Align a value down to the specified boundary
2. `align_up(value, alignment)` - Align a value up to the specified boundary

These are commonly used to handle page boundary alignment for memory operations.

Sources: [qiling/os/memory.py:220-262]()

### Memory Availability Checking

Two key methods check memory status:

1. `is_available(addr, size)` - Check if a memory region is free and can be allocated
2. `is_mapped(addr, size)` - Check if a memory region is already fully mapped

These methods help prevent conflicts in memory allocation.

Sources: [qiling/os/memory.py:489-516]()

### Finding Free Memory

The `find_free_space()` method is used to locate available memory regions:

```mermaid
flowchart TD
    A["find_free_space(size, minaddr, maxaddr, align)"] --> B["Set boundaries for search"]
    B --> C["Calculate gaps between existing memory regions"]
    C --> D["For each gap, check if it meets requirements"]
    D --> E{"Gap large enough and meets alignment?"}
    E -->|"Yes"| F["Return aligned address within gap"]
    E -->|"No"| G["Check next gap"]
    G --> E
    D -->|"No suitable gap"| H["Raise QlOutOfMemory exception"]
```

Sources: [qiling/os/memory.py:518-588]()

## Heap Management

The `QlMemoryHeap` class provides a simple heap implementation for dynamic memory allocation:

```mermaid
flowchart TD
    A["QlMemoryHeap"] --> B["Initialization with start_address, end_address"]
    
    subgraph "Heap Operation"
        C["alloc(size)"] --> D{"Find free chunk?"}
        D -->|"Yes"| E["Mark chunk as in-use"]
        D -->|"No"| F["Create new chunk"]
        F --> G{"Exceeds current_alloc?"}
        G -->|"Yes"| H["Map additional memory"]
        G -->|"No"| I["Use existing mapped space"]
        H --> J["Mark chunk as in-use"]
        I --> J
        E --> K["Return chunk address"]
        J --> K
        
        L["free(addr)"] --> M["Find chunk at address"]
        M --> N["Mark chunk as not in-use"]
        
        O["size(addr)"] --> P["Find chunk at address"]
        P --> Q["Return chunk size"]
    end
```

The heap keeps track of allocated chunks and their usage status, recycling freed chunks when possible to minimize memory fragmentation.

Sources: [qiling/os/memory.py:651-796](), [qiling/os/posix/syscall/unistd.py:309-324]()

## System Call Integration

Qiling's memory manager integrates closely with system calls that manipulate memory:

### Memory Mapping System Calls

1. `mmap` / `mmap2` - Map memory regions:
   ```mermaid
   flowchart LR
       A["ql_syscall_mmap"] --> B["syscall_mmap_impl"]
       C["ql_syscall_mmap2"] --> B
       B --> D["Determine mapping boundaries"]
       D --> E["Check memory availability"]
       E --> F["Set up mapping content"]
       F --> G["ql.mem.map()"]
       G --> H["ql.mem.write() if data exists"]
       H --> I["ql.mem.protect() with permissions"]
   ```

2. `munmap` - Unmap memory regions:
   ```mermaid
   flowchart LR
       A["ql_syscall_munmap"] --> B["Find memory region"]
       B --> C["Check if file-backed and shared"]
       C -->|"Yes"| D["Flush changes to file"]
       C -->|"No"| E["Skip flushing"]
       D --> F["ql.mem.unmap()"]
       E --> F
   ```

3. `mprotect` - Change memory permissions:
   ```mermaid
   flowchart LR
       A["ql_syscall_mprotect"] --> B["ql.mem.protect()"]
   ```

4. `brk` - Change data segment size:
   ```mermaid
   flowchart LR
       A["ql_syscall_brk"] --> B{"New address > current brk?"}
       B -->|"Yes"| C["Map additional memory"]
       B -->|"No"| D["Unmap excess memory"]
       C --> E["Update brk_address"]
       D --> E
   ```

Sources: [qiling/os/posix/syscall/mman.py:76-228](), [qiling/os/posix/syscall/unistd.py:309-324]()

## Memory Debugging and Inspection

The memory manager provides utilities to inspect memory state:

1. `get_mapinfo()` - Get detailed information about mapped memory regions
2. `get_formatted_mapinfo()` - Get a formatted table of memory regions for display

These methods are particularly useful for debugging and understanding the memory layout during emulation.

Sources: [qiling/os/memory.py:154-207]()

## Memory State Persistence

The memory manager supports saving and restoring its state, enabling checkpointing functionality:

1. `save()` - Save memory content and mapping information
2. `restore()` - Restore memory content and mapping information from a saved state

This allows pausing and resuming emulation or exploring different execution paths from the same memory state.

Sources: [qiling/os/memory.py:264-302](), [qiling/core.py:609-698]()

## Memory-Mapped I/O (MMIO)

For hardware emulation, especially in embedded systems, the memory manager supports MMIO:

```mermaid
flowchart TD
    A["map_mmio(addr, size, read_cb, write_cb)"] --> B["Set up permissions"]
    B --> C["Register read/write callbacks"]
    C --> D["Add mapping to map_info with is_mmio=True"]
    D --> E["Store callbacks in mmio_cbs dictionary"]
```

MMIO provides a way to intercept memory reads and writes to specific memory regions, allowing emulation of hardware peripherals.

Sources: [qiling/os/memory.py:622-648]()

---

# Page: Hooking System

# Hooking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DLLX8664.txt](docs/DLLX8664.txt)
- [examples/hello_x8664_windows_customapi.py](examples/hello_x8664_windows_customapi.py)
- [examples/sality.py](examples/sality.py)
- [examples/simple_efi_x8664.py](examples/simple_efi_x8664.py)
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
- [tests/test_elf.py](tests/test_elf.py)
- [tests/test_pe.bat](tests/test_pe.bat)
- [tests/test_pe.py](tests/test_pe.py)
- [tests/test_pe_sys.py](tests/test_pe_sys.py)
- [tests/test_uefi.py](tests/test_uefi.py)
- [tests/test_windows_debugger.py](tests/test_windows_debugger.py)

</details>



The Qiling Framework provides a robust hooking system that allows users to intercept and modify the execution flow at various levels. This system is fundamental for binary analysis, debugging, instrumentation, and dynamic code modification. This page covers the core hooking mechanisms, available hook types, and their usage patterns.

For information on OS-specific API and syscall hooking, see [OS Emulation](#5).

## Overview of the Hooking System

Qiling's hooking system operates at two distinct levels:

1. **Core Hooks**: Low-level hooks that directly interface with the underlying Unicorn Engine, allowing interception of code execution, memory operations, and control flow.

2. **OS Hooks**: High-level hooks that operate at the OS abstraction layer, enabling interception of API calls and system calls.

### Hook System Architecture

```mermaid
graph TD
    subgraph "User Code"
        UserCode["User Application"]
    end
    
    subgraph "Qiling Framework"
        UserCode --> CoreHooks["Core Hooks Interface"]
        UserCode --> OSHooks["OS Hooks Interface"]
        
        CoreHooks --> |"hook_code()\nhook_address()\nhook_mem_*()"| QlCoreHooks["QlCoreHooks Implementation"]
        OSHooks --> |"set_api()\nset_syscall()"| QlOs["OS Emulation Layer"]
        
        QlCoreHooks --> UniHooks["Unicorn Hook Registration"]
        QlOs --> APICalls["API/Syscall Interception"]
    end
    
    subgraph "Unicorn Engine"
        UniHooks --> UnicornEngine["Emulation Engine"]
    end
```

Sources: [qiling/core_hooks.py:149-175](qiling/core_hooks.py:149-175), [qiling/core.py:35-48](qiling/core.py:35-48)

## Core Hook Types

Qiling Framework provides various hook types for different interception needs:

| Hook Type | Method | Purpose |
|-----------|--------|---------|
| Code Hook | `hook_code()` | Intercept instruction execution |
| Block Hook | `hook_block()` | Intercept basic block execution |
| Memory Read Hook | `hook_mem_read()` | Intercept memory read operations |
| Memory Write Hook | `hook_mem_write()` | Intercept memory write operations |
| Memory Fetch Hook | `hook_mem_fetch()` | Intercept instruction fetches |
| Memory Invalid Hook | `hook_mem_invalid()` | Intercept invalid memory accesses |
| Address Hook | `hook_address()` | Execute code when reaching specific addresses |
| Interrupt Hook | `hook_intr()` | Intercept hardware interrupts |

Sources: [qiling/core_hooks.py:376-440](qiling/core_hooks.py:376-440), [qiling/core.py:560-729](qiling/core.py:560-729)

### Hook Callback Flow

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Ql as "Qiling Instance"
    participant Ucb as "Unicorn Callback"
    participant HC as "Hook Callback"
    
    App->>Ql: "Register Hook (e.g., hook_code)"
    activate Ql
    Ql->>Ql: "Register with Unicorn Engine"
    deactivate Ql
    
    App->>Ql: "Begin Emulation (ql.run())"
    activate Ql
    Ql->>Ql: "Start Unicorn Engine"
    
    loop During Emulation
        Ucb->>Ql: "Event Triggered (e.g., instruction executed)"
        activate Ql
        Ql->>Ql: "Dispatcher (_hook_trace_cb)"
        Ql->>HC: "Call User Callback"
        activate HC
        HC-->>Ql: "Return (possibly with QL_HOOK_BLOCK)"
        deactivate HC
        alt Return includes QL_HOOK_BLOCK
            Ql->>Ql: "Skip remaining hooks of this type"
        end
        Ql-->>Ucb: "Return to Unicorn Engine"
        deactivate Ql
    end
    
    Ql-->>App: "Emulation Complete"
    deactivate Ql
```

Sources: [qiling/core_hooks.py:163-253](qiling/core_hooks.py:163-253), [qiling/const.py:77-78](qiling/const.py:77-78)

## Hook Implementation Details

The hooking system is implemented through the `QlCoreHooks` class, which the main `Qiling` class inherits from. This design provides direct access to hooking capabilities through the main Qiling instance.

### Key Components:

1. **Hook Dispatchers**: Internal callbacks that handle different types of hooks:
   - `_hook_intr_cb`: Handles interrupt hooks
   - `_hook_trace_cb`: Handles code and block hooks
   - `_hook_mem_cb`: Handles memory access hooks
   - `_hook_addr_cb`: Handles address-specific hooks

2. **Hook Storage**:
   - `_hook`: Dictionary storing non-address hooks
   - `_addr_hook`: Dictionary storing address-specific hooks
   - `_insn_hook`: Dictionary storing instruction hooks

3. **Hook Registration**:
   - `_ql_hook`: Registers hooks with the underlying Unicorn Engine
   - `ql_hook`: Public API for registering hooks with optional memory range constraints

Sources: [qiling/core_hooks.py:149-376](qiling/core_hooks.py:149-376)

## Using Core Hooks

### Code Hooks

Code hooks intercept the execution of every instruction (or within a specified address range).

```python
def my_code_hook(ql, address, size, user_data):
    # This function is called before executing each instruction
    ql.log.info(f"Executing instruction at {address:#x}, size: {size}")
    # user_data contains any data passed during hook registration

# Hook all instructions
ql.hook_code(my_code_hook)

# Hook instructions only within a specific range
ql.hook_code(my_code_hook, begin=0x1000, end=0x2000)

# Hook with user data
ql.hook_code(my_code_hook, user_data=some_data)
```

Sources: [tests/test_elf.py:119-127](tests/test_elf.py:119-127), [qiling/core_hooks.py:400-416](qiling/core_hooks.py:400-416)

### Address Hooks

Address hooks are called when execution reaches a specific address.

```python
def my_address_hook(ql, user_data=None):
    # Called when execution reaches the target address
    ql.log.info(f"Reached target address: {ql.arch.regs.arch_pc:#x}")
    # Optionally stop emulation
    ql.emu_stop()

# Hook a specific address
ql.hook_address(my_address_hook, 0x12345678)

# Hook with user data
ql.hook_address(my_address_hook, 0x12345678, user_data=some_data)
```

Sources: [tests/test_pe.py:166-180](tests/test_pe.py:166-180), [qiling/core_hooks.py:274-290](qiling/core_hooks.py:274-290)

### Memory Access Hooks

Memory hooks intercept memory access operations.

```python
def my_mem_read_hook(ql, access, address, size, value, user_data=None):
    # Called when memory is read
    ql.log.info(f"Memory read at {address:#x}, size: {size}")

def my_mem_write_hook(ql, access, address, size, value, user_data=None):
    # Called when memory is written
    ql.log.info(f"Memory write at {address:#x}, size: {size}, value: {value:#x}")

# Hook all memory reads
ql.hook_mem_read(my_mem_read_hook)

# Hook memory writes within a specific range
ql.hook_mem_write(my_mem_write_hook, begin=0x1000, end=0x2000)
```

Sources: [qiling/core_hooks.py:231-252](qiling/core_hooks.py:231-252), [tests/test_elf.py:152-159](tests/test_elf.py:152-159)

### Block Hooks

Block hooks intercept the execution of basic blocks.

```python
def my_block_hook(ql, address, size, user_data=None):
    # Called at the start of each basic block
    ql.log.info(f"Executing block at {address:#x}, size: {size}")

# Hook all basic blocks
ql.hook_block(my_block_hook)
```

Sources: [qiling/core_hooks.py:422-439](qiling/core_hooks.py:422-439), [qiling/arch/utils.py:78-79](qiling/arch/utils.py:78-79)

## OS Hooking System

The OS hooking system provides a higher-level abstraction for intercepting API calls and syscalls. It's distinct from the core hooking system and operates at the OS emulation layer.

### API and Syscall Hooking

```mermaid
graph TD
    subgraph "Hooking Phases"
        ENTER["ENTER Phase\n(Before Function Call)"]
        CALL["CALL Phase\n(Replace Function)"]
        EXIT["EXIT Phase\n(After Function Return)"]
    end
    
    subgraph "Hook Registration Methods"
        SET_API["ql.os.set_api()"]
        SET_SYSCALL["ql.os.set_syscall()"]
    end
    
    subgraph "Interception Modes"
        QL_INTERCEPT_ENTER["QL_INTERCEPT.ENTER"]
        QL_INTERCEPT_CALL["QL_INTERCEPT.CALL"]
        QL_INTERCEPT_EXIT["QL_INTERCEPT.EXIT"]
    end
    
    SET_API --> |"mode="| QL_INTERCEPT_ENTER
    SET_API --> |"mode="| QL_INTERCEPT_CALL
    SET_API --> |"mode="| QL_INTERCEPT_EXIT
    
    SET_SYSCALL --> |"mode="| QL_INTERCEPT_ENTER
    SET_SYSCALL --> |"mode="| QL_INTERCEPT_CALL
    SET_SYSCALL --> |"mode="| QL_INTERCEPT_EXIT
    
    QL_INTERCEPT_ENTER --> ENTER
    QL_INTERCEPT_CALL --> CALL
    QL_INTERCEPT_EXIT --> EXIT
```

Sources: [qiling/const.py:55-58](qiling/const.py:55-58), [tests/test_elf.py:145-147](tests/test_elf.py:145-147), [tests/test_uefi.py:104-106](tests/test_uefi.py:104-106)

### API Hook Workflow

```mermaid
sequenceDiagram
    participant Emu as "Emulation"
    participant Enter as "ENTER Hook"
    participant Call as "CALL Hook"
    participant Orig as "Original Function"
    participant Exit as "EXIT Hook"
    
    Emu->>Enter: Function called with params
    
    alt If ENTER hook exists
        Enter->>Enter: Run ENTER hook
        note over Enter: Can modify params
    end
    
    alt If CALL hook exists
        Enter->>Call: Forward to CALL hook
        Call->>Call: Execute CALL hook
        Call->>Emu: Return to emulation
    else No CALL hook
        Enter->>Orig: Call original function
        Orig->>Exit: Function returns
        
        alt If EXIT hook exists
            Exit->>Exit: Run EXIT hook
            note over Exit: Can examine/modify return value
        end
        
        Exit->>Emu: Return to emulation
    end
```

Sources: [examples/hello_x8664_windows_customapi.py:39-47](examples/hello_x8664_windows_customapi.py:39-47), [examples/simple_efi_x8664.py:32-35](examples/simple_efi_x8664.py:32-35)

### API and Syscall Hooking Examples

```python
# Replace an API function completely
@winsdkapi(cc=STDCALL, params={
    'lpFileName'            : STRING,
    'dwDesiredAccess'       : DWORD,
    'dwShareMode'           : DWORD,
    'lpSecurityAttributes'  : POINTER,
    'dwCreationDisposition' : DWORD,
    'dwFlagsAndAttributes'  : DWORD,
    'hTemplateFile'         : HANDLE
})
def hook_CreateFileA(ql, address, params):
    # Custom implementation
    return file_handle

# Register the API hook
ql.os.set_api("CreateFileA", hook_CreateFileA)

# Hook before API function execution
def my_onenter(ql, address, params):
    ql.log.info(f"Entering function with params: {params}")
    # Optionally modify params
    return address, modified_params

# Register the ENTER hook
ql.os.set_api("CopyMem", my_onenter, QL_INTERCEPT.ENTER)

# Hook after API function execution
def my_onexit(ql, address, params, retval):
    ql.log.info(f"Exiting function with return value: {retval}")
    # Optionally modify return value
    return modified_retval

# Register the EXIT hook
ql.os.set_api("LocateProtocol", my_onexit, QL_INTERCEPT.EXIT)

# Hook a system call
def my_syscall_write(ql, fd, buf, count):
    # Custom implementation
    return count

# Register the syscall hook
ql.os.set_syscall("write", my_syscall_write)
```

Sources: [tests/test_pe.py:40-74](tests/test_pe.py:40-74), [tests/test_uefi.py:66-97](tests/test_uefi.py:66-97), [tests/test_pe_sys.py:71-124](tests/test_pe_sys.py:71-124)

## Advanced Use Cases

### Blocking Other Hooks

A hook callback can return `QL_HOOK_BLOCK` to prevent the execution of subsequent hooks of the same type:

```python
def my_hook(ql, address, size, user_data):
    # Do something
    
    # Block other hooks from executing
    return QL_HOOK_BLOCK
```

Sources: [qiling/core_hooks.py:186](qiling/core_hooks.py:186), [qiling/core_hooks.py:226](qiling/core_hooks.py:226), [qiling/core_hooks.py:246](qiling/core_hooks.py:246)

### Instrumentation for Binary Analysis

```python
# Create counters for different operations
counters = {
    'instructions': 0,
    'memory_reads': 0,
    'memory_writes': 0,
    'api_calls': {}
}

def count_instructions(ql, address, size, user_data):
    counters['instructions'] += 1

def count_mem_reads(ql, access, address, size, value, user_data):
    counters['memory_reads'] += 1

def count_mem_writes(ql, access, address, size, value, user_data):
    counters['memory_writes'] += 1

def count_api_calls(ql, address, params):
    api_name = ql.loader.import_symbols[address]['name']
    if api_name not in counters['api_calls']:
        counters['api_calls'][api_name] = 0
    counters['api_calls'][api_name] += 1
    return address, params

# Register hooks
ql.hook_code(count_instructions)
ql.hook_mem_read(count_mem_reads)
ql.hook_mem_write(count_mem_writes)

# Run the emulation
ql.run()

# Print the statistics
print(f"Total instructions: {counters['instructions']}")
print(f"Memory reads: {counters['memory_reads']}")
print(f"Memory writes: {counters['memory_writes']}")
print("API calls:")
for api, count in counters['api_calls'].items():
    print(f"  {api}: {count}")
```

Sources: [tests/test_elf.py:529-570](tests/test_elf.py:529-570)

### Patching Binary Behavior

```python
def patch_conditional_jump(ql, address, size, user_data):
    # Check if this is the target conditional jump
    if address == target_jump_address:
        # Always take the branch or skip it by modifying registers or flags
        ql.arch.regs.eflags |= 0x40  # Set ZF flag
        # Alternatively, modify PC directly
        # ql.arch.regs.arch_pc = target_address

# Register the patch hook
ql.hook_code(patch_conditional_jump)
```

Sources: [qiling/core.py:593-607](qiling/core.py:593-607)

## Conclusion

The Qiling hooking system provides powerful capabilities for intercepting and modifying binary execution at multiple levels. Core hooks operate at the CPU and memory level, while OS hooks provide a higher-level abstraction for API and syscall interception. This dual-layer approach gives users flexibility in how they analyze and manipulate emulated binaries.

By properly utilizing these hooking mechanisms, users can implement sophisticated binary analysis tools, dynamic instrumentation, and runtime patching solutions.

Sources: [qiling/core_hooks.py](qiling/core_hooks.py), [qiling/core.py:558-742](qiling/core.py:558-742), [qiling/const.py:55-79](qiling/const.py:55-79)

---

# Page: Supported Architectures

# Supported Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING](COPYING)
- [CREDITS.md](CREDITS.md)
- [ChangeLog](ChangeLog)
- [README.md](README.md)
- [TODO](TODO)
- [qiling/__init__.py](qiling/__init__.py)
- [qiling/arch/arch.py](qiling/arch/arch.py)
- [qiling/arch/arm.py](qiling/arch/arm.py)
- [qiling/arch/arm64.py](qiling/arch/arm64.py)
- [qiling/arch/cortex_m.py](qiling/arch/cortex_m.py)
- [qiling/arch/mips.py](qiling/arch/mips.py)
- [qiling/arch/ppc.py](qiling/arch/ppc.py)
- [qiling/arch/ppc_const.py](qiling/arch/ppc_const.py)
- [qiling/arch/register.py](qiling/arch/register.py)
- [qiling/arch/riscv.py](qiling/arch/riscv.py)
- [qiling/arch/riscv64.py](qiling/arch/riscv64.py)
- [qiling/arch/x86.py](qiling/arch/x86.py)
- [qiling/arch/x86_const.py](qiling/arch/x86_const.py)
- [qiling/arch/x86_utils.py](qiling/arch/x86_utils.py)

</details>



This page provides a comprehensive overview of the CPU architectures supported by the Qiling Framework. It details how Qiling abstracts different architectures, the specific architectures currently implemented, and how they are integrated into the framework. For information about the architecture abstraction layer specifically, see [Architecture Abstraction Layer](#3.1).

## Architecture Overview

Qiling Framework is designed to emulate a wide range of CPU architectures, allowing users to analyze binaries across different platforms. The architecture support is a fundamental component that enables Qiling's cross-platform emulation capabilities.

At its core, Qiling leverages Unicorn Engine for CPU emulation while providing a higher-level abstraction layer to make architecture-specific details accessible through a consistent interface.

Sources: [qiling/arch/arch.py:1-138](), [README.md:15-16]()

## Architecture Abstraction

Qiling implements a hierarchical architecture abstraction system through the `QlArch` base class. This design allows the framework to handle architecture-specific functionality while presenting a unified interface to the rest of the system.

```mermaid
classDiagram
    class QlArch {
        <<abstract>>
        +type: QL_ARCH
        +bits: int
        +uc: Unicorn
        +regs: QlRegisterManager
        +stack_push()
        +stack_pop()
        +stack_read()
        +stack_write()
        +save()
        +restore()
        +disassembler: Capstone
        +assembler: Keystone
        +endian: QL_ENDIAN
    }

    QlArch <|-- QlArchIntel
    QlArchIntel <|-- QlArchA8086
    QlArchIntel <|-- QlArchX86
    QlArchIntel <|-- QlArchX8664
    
    QlArch <|-- QlArchARM
    QlArch <|-- QlArchARM64
    QlArch <|-- QlArchMIPS
    QlArch <|-- QlArchRISCV
    QlArchRISCV <|-- QlArchRISCV64
    QlArch <|-- QlArchPPC
    QlArchARM <|-- QlArchCORTEX_M
```

The diagram above illustrates the inheritance hierarchy of architecture classes in Qiling, showing how specific architecture implementations inherit from the abstract `QlArch` class.

Sources: [qiling/arch/arch.py:22-137](), [qiling/arch/x86.py:22-149](), [qiling/arch/arm.py:22-136](), [qiling/arch/arm64.py:22-81](), [qiling/arch/mips.py:21-70](), [qiling/arch/riscv.py:23-80](), [qiling/arch/riscv64.py:22-49](), [qiling/arch/cortex_m.py:67-173](), [qiling/arch/ppc.py:21-63]()

## Current Architecture Support Matrix

Qiling currently supports the following architectures:

| Architecture | Bits | Endianness | File Formats | Operating Systems |
|--------------|------|------------|--------------|-------------------|
| 8086         | 16   | Little     | COM, MBR     | DOS, MBR          |
| x86          | 32   | Little     | PE, ELF, MachO | Windows, Linux, macOS, UEFI |
| x86_64       | 64   | Little     | PE, ELF, MachO | Windows, Linux, macOS, UEFI |
| ARM          | 32   | Both       | ELF          | Linux, Android    |
| ARM64        | 64   | Little     | ELF, MachO   | Linux, Android, macOS |
| MIPS         | 32   | Both       | ELF          | Linux             |
| RISC-V       | 32/64| Little     | ELF          | Linux             |
| PowerPC      | 32   | Big        | ELF          | Linux             |
| Cortex-M     | 32   | Little     | Raw binary   | MCU firmware      |

Sources: [README.md:15-18](), [ChangeLog:133-137](), [ChangeLog:239-246]()

## Architecture Implementation Details

The following diagram shows the key components and relationships in Qiling's architecture implementation:

```mermaid
graph TD
    subgraph "Architecture Framework"
        QlArch["QlArch (Abstract Base Class)"]
        QlRegs["QlRegisterManager"]
        UC["Unicorn Engine"]
        CS["Capstone Disassembler"]
        KS["Keystone Assembler"]
        
        QlArch --> QlRegs
        QlArch --> UC
        QlArch --> CS
        QlArch --> KS
    end
    
    subgraph "Specific Architectures"
        X86["QlArchX86/X8664"]
        ARM["QlArchARM"]
        ARM64["QlArchARM64"]
        MIPS["QlArchMIPS"]
        RISCV["QlArchRISCV/RISCV64"]
        PPC["QlArchPPC"]
        CORTEXM["QlArchCORTEX_M"]
        
        QlArch --> X86
        QlArch --> ARM
        QlArch --> ARM64
        QlArch --> MIPS
        QlArch --> RISCV
        QlArch --> PPC
        ARM --> CORTEXM
    end
    
    subgraph "Architecture Features"
        RegAccess["Register Access"]
        Stack["Stack Operations"]
        MemOps["Memory Operations"]
        Disasm["Disassembly"]
        Asm["Assembly"]
        
        QlRegs --> RegAccess
        QlArch --> Stack
        QlArch --> MemOps
        CS --> Disasm
        KS --> Asm
    end
```

Sources: [qiling/arch/arch.py:22-137](), [qiling/arch/register.py:11-110]()

### Common Architectural Interface

All architecture implementations in Qiling provide the following key capabilities:

1. **CPU Emulation**: Access to Unicorn Engine for the specific architecture
2. **Register Management**: Mapping and access to architecture-specific registers
3. **Stack Operations**: Architecture-aware stack manipulation
4. **Disassembly and Assembly**: Integration with Capstone and Keystone
5. **State Management**: Save and restore CPU state

Sources: [qiling/arch/arch.py:32-137]()

## Architecture-Specific Components

### Register Management

Each architecture in Qiling has its own register set defined in the corresponding `*_const.py` files. The `QlRegisterManager` class provides a unified interface to access these registers.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant QlArch as "QlArch Subclass"
    participant QlRegMgr as "QlRegisterManager"
    participant UC as "Unicorn Engine"
    
    User->>QlArch: ql.arch.regs.eax (read register)
    QlArch->>QlRegMgr: forwards to regs.eax
    QlRegMgr->>QlRegMgr: convert "eax" to UC_X86_REG_EAX
    QlRegMgr->>UC: uc.reg_read(UC_X86_REG_EAX)
    UC-->>QlRegMgr: return register value
    QlRegMgr-->>QlArch: return register value
    QlArch-->>User: return register value
    
    User->>QlArch: ql.arch.regs.eax = 0x123 (write register)
    QlArch->>QlRegMgr: forwards to regs.eax = 0x123
    QlRegMgr->>QlRegMgr: convert "eax" to UC_X86_REG_EAX
    QlRegMgr->>UC: uc.reg_write(UC_X86_REG_EAX, 0x123)
```

Sources: [qiling/arch/register.py:11-110](), [qiling/arch/x86_const.py:57-314]()

### Endianness Handling

Qiling supports both little-endian and big-endian architectures. The endianness is determined by the `endian` property of each architecture class:

- **Little-Endian**: x86, x86_64, ARM (configurable), ARM64, RISC-V, Cortex-M
- **Big-Endian**: ARM (configurable), MIPS (configurable), PowerPC

For architectures like ARM and MIPS that can operate in both endian modes, the endianness can be configured during initialization.

Sources: [qiling/arch/arm.py:68-71](), [qiling/arch/mips.py:68-70](), [qiling/arch/x86.py:42-43](), [qiling/arch/arm64.py:56-58](), [qiling/arch/riscv.py:52-54](), [qiling/arch/cortex_m.py:100-102](), [qiling/arch/ppc.py:57-59]()

## Architecture-Specific Features

### x86/x86_64

- **Model-Specific Registers (MSR)**: Support for x86 MSRs via `QlMsrManager`
- **Segment Registers**: Proper handling of segment registers (CS, DS, SS, ES, FS, GS)
- **Extended Register Sets**: Support for extended registers (XMM, YMM, ZMM)
- **CPU Models**: Support for various x86 CPU models

Sources: [qiling/arch/x86.py:22-149](), [qiling/arch/x86_utils.py:1-192]()

### ARM/ARM64

- **Thumb Mode**: Support for ARM Thumb instruction set
- **Dynamic Mode Switching**: Runtime switching between ARM and Thumb modes
- **Coprocessor Registers**: Access to ARM coprocessor registers
- **VFP Support**: Support for Vector Floating-Point operations
- **CPU Models**: Support for various ARM CPU models

Sources: [qiling/arch/arm.py:22-136](), [qiling/arch/arm64.py:22-81]()

### MIPS

- **Endianness Support**: Support for both little-endian and big-endian MIPS
- **Register Set**: Complete MIPS register set support

Sources: [qiling/arch/mips.py:21-70]()

### RISC-V

- **32-bit and 64-bit Support**: Both RV32 and RV64 architectures
- **Floating-Point Support**: Enable floating-point operations

Sources: [qiling/arch/riscv.py:23-80](), [qiling/arch/riscv64.py:22-49]()

### Cortex-M

- **Interrupt Handling**: Support for Cortex-M interrupt mechanism
- **Handler Mode**: Support for Thread and Handler modes
- **Exception Returns**: Proper handling of exception returns
- **MCU Features**: Specialized for microcontroller execution

Sources: [qiling/arch/cortex_m.py:25-173]()

### PowerPC

- **Register Set**: Complete PowerPC register set support
- **Floating-Point Support**: Enable floating-point operations
- **Big Endian**: PowerPC big endian support

Sources: [qiling/arch/ppc.py:21-63](), [qiling/arch/ppc_const.py:1-130]()

## Adding New Architecture Support

To add support for a new architecture in Qiling, developers need to:

1. Create a new architecture class that inherits from `QlArch`
2. Implement abstract methods like `uc`, `regs`, `disassembler`, `assembler`, and `endian`
3. Define a register map for the architecture
4. Implement any architecture-specific features

The modular design of Qiling's architecture system makes it relatively straightforward to add support for new architectures.

## Architecture Selection and Initialization

When initializing Qiling, the appropriate architecture is automatically selected based on the binary format. Users can override this selection when necessary.

```python
# Example of automatic architecture selection
ql = Qiling([r'binary.exe'], r'rootfs')

# Example of specifying CPU type
from qiling.const import QL_ARCH
ql = Qiling([r'binary.exe'], r'rootfs', archtype=QL_ARCH.X86)
```

Sources: [README.md:126-135]()

## Conclusion

Qiling's architecture support is both extensive and extensible, providing emulation capabilities for a wide range of CPU architectures through a consistent interface. This architecture abstraction is a key component that enables Qiling's cross-platform binary analysis capabilities.

---

# Page: Architecture Abstraction Layer

# Architecture Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiling/arch/arch.py](qiling/arch/arch.py)
- [qiling/arch/arm.py](qiling/arch/arm.py)
- [qiling/arch/arm64.py](qiling/arch/arm64.py)
- [qiling/arch/cortex_m.py](qiling/arch/cortex_m.py)
- [qiling/arch/mips.py](qiling/arch/mips.py)
- [qiling/arch/ppc.py](qiling/arch/ppc.py)
- [qiling/arch/register.py](qiling/arch/register.py)
- [qiling/arch/riscv.py](qiling/arch/riscv.py)
- [qiling/arch/riscv64.py](qiling/arch/riscv64.py)
- [qiling/arch/x86.py](qiling/arch/x86.py)
- [qiling/arch/x86_const.py](qiling/arch/x86_const.py)
- [qiling/arch/x86_utils.py](qiling/arch/x86_utils.py)

</details>



## Purpose and Scope

The Architecture Abstraction Layer is a core component of the Qiling Framework that provides a consistent interface for working with different CPU architectures. It abstracts away architecture-specific details, allowing other components of the framework to interact with different CPU architectures (x86, ARM, MIPS, RISC-V, etc.) through a unified API. This layer enables Qiling to maintain its cross-architecture capabilities while providing clean separation of concerns.

For information about specific register details across architectures, see [Register Management](#3.2).

## Architecture Abstraction Overview

```mermaid
classDiagram
    class QlArch {
        <<abstract>>
        +type: QL_ARCH
        +bits: int
        +uc()
        +regs()
        +endian()
        +disassembler()
        +assembler()
        +stack_push()
        +stack_pop()
        +save()
        +restore()
    }

    QlArch <|-- QlArchIntel
    QlArch <|-- QlArchARM
    QlArch <|-- QlArchMIPS
    QlArch <|-- QlArchRISCV
    QlArch <|-- QlArchPPC
    QlArch <|-- QlArchCORTEX_M

    QlArchIntel <|-- QlArchX86
    QlArchIntel <|-- QlArchX8664
    QlArchIntel <|-- QlArchA8086

    QlArchARM <|-- QlArchARM64

    QlArchRISCV <|-- QlArchRISCV64

    class QlRegisterManager {
        +register_mapping
        +read()
        +write()
        +arch_pc
        +arch_sp
        +save()
        +restore()
    }

    QlArch --> QlRegisterManager: uses
```

Sources: [qiling/arch/arch.py:22-137](), [qiling/arch/register.py:11-110](), [qiling/arch/x86.py:22-149](), [qiling/arch/arm.py:22-137](), [qiling/arch/mips.py:21-70](), [qiling/arch/riscv.py:23-80](), [qiling/arch/arm64.py:22-80](), [qiling/arch/riscv64.py:22-49](), [qiling/arch/ppc.py:21-63](), [qiling/arch/cortex_m.py:67-172]()

## Base Architecture Class

The foundation of the Architecture Abstraction Layer is the `QlArch` abstract base class, which defines the interface that all architecture implementations must adhere to.

```mermaid
classDiagram
    class QlArch {
        <<abstract>>
        +type: QL_ARCH
        +bits: int
        +__init__(ql, cputype)
        +uc() Uc
        +regs() QlRegisterManager
        +pointersize() int
        +stack_push(value) int
        +stack_pop() int
        +stack_read(offset) int
        +stack_write(offset, value) void
        +save() UcContext
        +restore(saved_context) void
        +disassembler() Cs
        +assembler() Ks
        +endian() QL_ENDIAN
    }

    class QlRegisterManager {
        +register_mapping
        +uc_pc
        +uc_sp
        +read(register)
        +write(register, value)
        +arch_pc
        +arch_sp
        +save()
        +restore(context)
    }

    QlArch --> QlRegisterManager: uses
    QlArch --> "QlArchUtils": has
```

Sources: [qiling/arch/arch.py:22-137](), [qiling/arch/register.py:11-110]()

The `QlArch` class provides:

- **Abstract methods and properties** that must be implemented by architecture-specific classes:
  - `uc`: Returns the Unicorn emulator instance for the architecture
  - `regs`: Returns the register manager for the architecture
  - `disassembler`: Returns the Capstone disassembler instance
  - `assembler`: Returns the Keystone assembler instance
  - `endian`: Returns the endianness of the architecture

- **Common functionality** that works across all architectures:
  - Stack manipulation methods (`stack_push`, `stack_pop`, `stack_read`, `stack_write`)
  - CPU context management (`save`, `restore`)
  - Pointer size calculation based on architecture bits

Sources: [qiling/arch/arch.py:22-137]()

## Architecture-Specific Implementations

The Qiling Framework supports multiple architectures through specialized implementations of the `QlArch` interface.

### x86 Architecture Family

```mermaid
classDiagram
    class QlArchIntel {
        +__init__(ql, cputype)
        +uc() Uc
        +endian() QL_ENDIAN
        +msr() QlMsrManager
    }

    class QlArchA8086 {
        +type = QL_ARCH.A8086
        +bits = 16
        +regs() QlRegisterManager
        +disassembler() Cs
        +assembler() Ks
    }

    class QlArchX86 {
        +type = QL_ARCH.X86
        +bits = 32
        +regs() QlRegisterManager
        +disassembler() Cs
        +assembler() Ks
    }

    class QlArchX8664 {
        +type = QL_ARCH.X8664
        +bits = 64
        +regs() QlRegisterManager
        +disassembler() Cs
        +assembler() Ks
    }

    QlArchIntel <|-- QlArchA8086
    QlArchIntel <|-- QlArchX86
    QlArchIntel <|-- QlArchX8664
```

Sources: [qiling/arch/x86.py:22-149]()

### ARM Architecture Family

```mermaid
classDiagram
    class QlArchARM {
        +type = QL_ARCH.ARM
        +bits = 32
        +__init__(ql, cputype, endian, thumb)
        +uc() Uc
        +regs() QlRegisterManager
        +is_thumb() bool
        +endian() QL_ENDIAN
        +cpr() QlCprManager
        +effective_pc() int
        +disassembler() Cs
        +assembler() Ks
        +enable_vfp()
    }

    class QlArchARM64 {
        +type = QL_ARCH.ARM64
        +bits = 64
        +__init__(ql, cputype)
        +uc() Uc
        +regs() QlRegisterManager
        +endian() QL_ENDIAN
        +cpr() QlCpr64Manager
        +disassembler() Cs
        +assembler() Ks
        +enable_vfp()
    }

    class QlArchCORTEX_M {
        +type = QL_ARCH.CORTEX_M
        +bits = 32
        +__init__(ql, cputype)
        +uc() MultiTaskUnicorn
        +regs() QlRegisterManager
        +is_thumb() bool
        +endian() QL_ENDIAN
        +is_handler_mode() bool
        +using_psp() bool
        +init_context()
        +unicorn_exception_handler()
        +interrupt_handler()
    }

    QlArchARM <|-- QlArchARM64
    QlArchARM <|-- QlArchCORTEX_M
```

Sources: [qiling/arch/arm.py:22-137](), [qiling/arch/arm64.py:22-80](), [qiling/arch/cortex_m.py:67-172]()

### MIPS, RISC-V, and PowerPC

```mermaid
classDiagram
    class QlArchMIPS {
        +type = QL_ARCH.MIPS
        +bits = 32
        +__init__(ql, cputype, endian)
        +uc() Uc
        +regs() QlRegisterManager
        +disassembler() Cs
        +assembler() Ks
        +endian() QL_ENDIAN
    }

    class QlArchRISCV {
        +type = QL_ARCH.RISCV
        +bits = 32
        +__init__(ql, cputype)
        +uc() Uc
        +regs() QlRegisterManager
        +endian() QL_ENDIAN
        +disassembler() Cs
        +assembler() Ks
        +enable_float()
        +init_context()
        +unicorn_exception_handler()
    }

    class QlArchRISCV64 {
        +type = QL_ARCH.RISCV64
        +bits = 64
        +__init__(ql, cputype)
        +uc() Uc
        +disassembler() Cs
        +assembler() Ks
    }

    class QlArchPPC {
        +type = QL_ARCH.PPC
        +bits = 32
        +__init__(ql, cputype)
        +uc() Uc
        +regs() QlRegisterManager
        +disassembler() Cs
        +assembler() Ks
        +endian() QL_ENDIAN
        +enable_float()
    }

    QlArchRISCV <|-- QlArchRISCV64
```

Sources: [qiling/arch/mips.py:21-70](), [qiling/arch/riscv.py:23-80](), [qiling/arch/riscv64.py:22-49](), [qiling/arch/ppc.py:21-63]()

## Register Management

Each architecture implementation provides a unified register management interface through the `QlRegisterManager` class.

```mermaid
classDiagram
    class QlRegisterManager {
        +__init__(uc, regs_map, pc_reg, sp_reg)
        +register_mapping
        +uc
        +uc_pc
        +uc_sp
        +__getattr__(name)
        +__setattr__(name, value)
        +read(register)
        +write(register, value)
        +save()
        +restore(context)
        +arch_pc
        +arch_sp
    }
```

Sources: [qiling/arch/register.py:11-110]()

The `QlRegisterManager` provides:

- Attribute-style access to registers (e.g., `regs.eax = 0x1234`)
- Method-based access to registers (`read` and `write` methods)
- Special access to program counter and stack pointer registers through `arch_pc` and `arch_sp` properties
- Context saving and restoration for snapshots

Each architecture defines its register mappings from human-readable names to Unicorn engine constants, allowing for consistent access across different architectures.

Sources: [qiling/arch/register.py:11-110](), [qiling/arch/x86_const.py:57-314]()

## Component Initialization and Caching

The architecture abstraction layer makes extensive use of Python's `@cached_property` decorator to lazily initialize components when they are first accessed, improving performance and resource management.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Qiling as "Qiling Instance"
    participant QlArch as "QlArch Implementation"
    participant UC as "Unicorn Engine"
    participant Capstone as "Capstone Disassembler"
    participant Keystone as "Keystone Assembler"
    
    User->>Qiling: Create(binary_path, rootfs)
    Qiling->>QlArch: Initialize architecture
    QlArch-->>Qiling: Setup complete
    
    User->>QlArch: Access arch.regs
    QlArch->>QlArch: First access to regs?
    Note over QlArch: If first access, initialize
    QlArch->>UC: Get register map
    UC-->>QlArch: Return register map
    QlArch->>User: Return QlRegisterManager
    
    User->>QlArch: Access arch.disassembler
    QlArch->>QlArch: First access to disassembler?
    Note over QlArch: If first access, initialize
    QlArch->>Capstone: Initialize with architecture-specific mode
    Capstone-->>QlArch: Return Capstone instance
    QlArch->>User: Return disassembler
    
    User->>QlArch: Access arch.assembler
    QlArch->>QlArch: First access to assembler?
    Note over QlArch: If first access, initialize
    QlArch->>Keystone: Initialize with architecture-specific mode
    Keystone-->>QlArch: Return Keystone instance
    QlArch->>User: Return assembler
```

Sources: [qiling/arch/x86.py:26-39](), [qiling/arch/x86.py:57-76](), [qiling/arch/arm.py:34-49](), [qiling/arch/arm.py:51-63]()

## Architecture-Specific Features

Each architecture implementation provides specialized features beyond the base `QlArch` interface:

### x86 Family Features

- MSR (Model-Specific Register) support via `QlMsrManager`
- Specialized register maps for different register sizes (8-bit, 16-bit, 32-bit, 64-bit)
- Support for vector registers (XMM, YMM, ZMM)

### ARM Family Features

- Thumb mode support and switching
- Coprocessor register access via `QlCprManager`
- VFP (Vector Floating Point) enabling
- Dynamic endianness detection from CPSR register

### RISC-V Family Features

- Floating-point extension enabling
- Exception handling for illegal instructions

### Cortex-M Specific Features

- Interrupt handling with context saving/restoration
- Hard fault handling
- Handler mode detection

Sources: [qiling/arch/x86.py:45-50](), [qiling/arch/arm.py:65-67](), [qiling/arch/arm.py:132-136](), [qiling/arch/riscv.py:69-70](), [qiling/arch/cortex_m.py:104-172]()

## Integration with Unicorn, Capstone, and Keystone

The Architecture Abstraction Layer seamlessly integrates with three key components:

1. **Unicorn Engine**: Provides the core CPU emulation capabilities
2. **Capstone**: Provides disassembly capabilities for analysis and debugging
3. **Keystone**: Provides assembly capabilities for dynamic code generation

Each architecture implementation configures these components appropriately:

```mermaid
flowchart TD
    subgraph "Architecture Abstraction Layer"
        QlArch["QlArch Interface"]
        QlArchImpl["Architecture Implementation<br>(x86, ARM, MIPS, etc.)"]
    end
    
    subgraph "Core Components"
        Unicorn["Unicorn Engine<br>(CPU Emulation)"]
        Capstone["Capstone<br>(Disassembly)"]
        Keystone["Keystone<br>(Assembly)"]
    end
    
    QlArch --> QlArchImpl
    QlArchImpl --> Unicorn: "configures and uses"
    QlArchImpl --> Capstone: "configures and uses"
    QlArchImpl --> Keystone: "configures and uses"
    
    subgraph "Architecture Parameters"
        ArchType["Architecture Type<br>(x86, ARM, MIPS, etc.)"]
        Mode["Mode<br>(32-bit, 64-bit, thumb, etc.)"]
        Endian["Endianness<br>(little-endian, big-endian)"]
        CPUModel["CPU Model<br>(optional specifics)"]
    end
    
    ArchType --> QlArchImpl: "determines"
    Mode --> QlArchImpl: "configures"
    Endian --> QlArchImpl: "configures"
    CPUModel --> QlArchImpl: "configures"
```

Sources: [qiling/arch/x86.py:26-39](), [qiling/arch/x86.py:102-108](), [qiling/arch/arm.py:34-49](), [qiling/arch/arm.py:93-130]()

## Architecture-Specific Utils and Extensions

Some architectures provide additional utilities and extensions to handle special cases:

### x86 GDT and Segment Management

The x86 architecture includes special utilities for managing the Global Descriptor Table (GDT) and segments.

```mermaid
classDiagram
    class GDTManager {
        +__init__(ql, base, limit, num_entries)
        +make_entry(base, limit, access, flags) bytes
        +make_selector(idx, rpl) int
        +register_gdt_segment(index, seg_base, seg_limit, access) int
        +get_entry(index) bytes
        +set_entry(index, data) None
        +get_free_idx(start, end) int
    }
    
    class SegmentManager {
        <<abstract>>
        +__init__(arch, gdtm)
        +setup_cs_ds_ss_es(base, size) None
        +setup_fs(base, size) None
        +setup_gs(base, size) None
    }
    
    class SegmentManager86 {
        +setup_cs_ds_ss_es(base, size) None
        +setup_fs(base, size) None
        +setup_gs(base, size) None
    }
    
    class SegmentManager64 {
        +setup_cs_ds_ss_es(base, size) None
        +setup_fs(base, size) None
        +setup_gs(base, size) None
    }
    
    SegmentManager <|-- SegmentManager86
    SegmentManager <|-- SegmentManager64
    SegmentManager --> GDTManager: uses
```

Sources: [qiling/arch/x86_utils.py:12-192]()

## Practical Usage

Here's how the Architecture Abstraction Layer is typically used when emulating binaries:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Qiling as "Qiling Framework"
    participant QlArch as "QlArch Implementation"
    participant Loader as "Binary Loader"
    participant UC as "Unicorn Engine"
    
    User->>Qiling: Initialize(binary_path, rootfs)
    Qiling->>Loader: Determine architecture from binary
    Loader-->>Qiling: Return architecture info
    Qiling->>QlArch: Create appropriate architecture instance
    QlArch-->>Qiling: Return architecture instance
    
    User->>Qiling: Run()
    Qiling->>QlArch: Initialize registers, memory, etc.
    Qiling->>UC: Start emulation
    
    loop During Emulation
        UC->>QlArch: Access registers via arch.regs
        UC->>QlArch: Use arch.stack_push/pop for stack operations
    end
    
    UC-->>Qiling: Emulation complete
    Qiling-->>User: Return results
```

## Summary

The Architecture Abstraction Layer in the Qiling Framework:

1. Provides a unified interface (`QlArch`) for working with different CPU architectures
2. Abstracts architecture-specific details while exposing necessary functionality
3. Integrates with Unicorn, Capstone, and Keystone for emulation, disassembly, and assembly
4. Manages registers across all supported architectures through a consistent interface
5. Provides stack manipulation, context saving/restoration, and other common operations

This abstraction enables the Qiling Framework to maintain its cross-architecture capabilities while providing a clean separation of concerns for other components of the framework.

---

# Page: Register Management

# Register Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiling/arch/arch.py](qiling/arch/arch.py)
- [qiling/arch/arm.py](qiling/arch/arm.py)
- [qiling/arch/arm64.py](qiling/arch/arm64.py)
- [qiling/arch/cortex_m.py](qiling/arch/cortex_m.py)
- [qiling/arch/cortex_m_const.py](qiling/arch/cortex_m_const.py)
- [qiling/arch/mips.py](qiling/arch/mips.py)
- [qiling/arch/ppc.py](qiling/arch/ppc.py)
- [qiling/arch/register.py](qiling/arch/register.py)
- [qiling/arch/riscv.py](qiling/arch/riscv.py)
- [qiling/arch/riscv64.py](qiling/arch/riscv64.py)
- [qiling/arch/x86.py](qiling/arch/x86.py)
- [qiling/arch/x86_const.py](qiling/arch/x86_const.py)
- [qiling/arch/x86_utils.py](qiling/arch/x86_utils.py)
- [qiling/debugger/qdb/arch/arch.py](qiling/debugger/qdb/arch/arch.py)
- [qiling/debugger/qdb/arch/arch_arm.py](qiling/debugger/qdb/arch/arch_arm.py)
- [qiling/debugger/qdb/arch/arch_mips.py](qiling/debugger/qdb/arch/arch_mips.py)
- [qiling/debugger/qdb/arch/arch_x86.py](qiling/debugger/qdb/arch/arch_x86.py)
- [qiling/debugger/qdb/const.py](qiling/debugger/qdb/const.py)
- [qiling/debugger/qdb/context.py](qiling/debugger/qdb/context.py)
- [qiling/debugger/qdb/memory.py](qiling/debugger/qdb/memory.py)
- [qiling/debugger/qdb/misc.py](qiling/debugger/qdb/misc.py)
- [qiling/debugger/qdb/qdb.py](qiling/debugger/qdb/qdb.py)
- [qiling/debugger/qdb/render/render.py](qiling/debugger/qdb/render/render.py)
- [qiling/debugger/qdb/render/render_arm.py](qiling/debugger/qdb/render/render_arm.py)
- [qiling/debugger/qdb/render/render_x86.py](qiling/debugger/qdb/render/render_x86.py)
- [qiling/debugger/qdb/utils.py](qiling/debugger/qdb/utils.py)

</details>



## Purpose and Scope

This document explains how CPU registers are accessed and manipulated within the Qiling framework across different architectures. Register management is a core component of Qiling's architecture abstraction layer, providing a unified interface to interact with registers regardless of the underlying CPU architecture being emulated.

For information about the overall architecture abstraction layer, see [Architecture Abstraction Layer](#3.1).

## Core Register Management System

The register management system in Qiling provides a consistent way to access CPU registers across all supported architectures. It abstracts away architecture-specific details while still allowing access to architecture-specific register features.

```mermaid
classDiagram
    class QlRegisterManager {
        +__init__(uc, regs_map, pc_reg, sp_reg)
        +read(register)
        +write(register, value)
        +save()
        +restore(context)
        +arch_pc
        +arch_sp
    }
    
    class QlArch {
        <<abstract>>
        +regs
        +stack_push()
        +stack_pop()
        +stack_read()
        +stack_write()
    }
    
    QlArch --> QlRegisterManager : uses
    
    class QlArchX86 {
        +regs
        +pointersize = 4
    }
    
    class QlArchX8664 {
        +regs
        +pointersize = 8
    }
    
    class QlArchARM {
        +regs
        +is_thumb
        +endian
    }
    
    class QlArchMIPS {
        +regs
        +endian
    }
    
    QlArch <|-- QlArchX86
    QlArch <|-- QlArchX8664
    QlArch <|-- QlArchARM
    QlArch <|-- QlArchMIPS
```

Sources:
- [qiling/arch/register.py:11-110]()
- [qiling/arch/arch.py:22-138]()
- [qiling/arch/x86.py:22-149]()
- [qiling/arch/arm.py:22-137]()
- [qiling/arch/mips.py:21-71]()

### QlRegisterManager

The `QlRegisterManager` class is the core of the register management system. It provides methods to:

1. Read and write register values
2. Save and restore register contexts
3. Access the program counter and stack pointer

```python
class QlRegisterManager:
    def __init__(self, uc, regs_map, pc_reg, sp_reg):
        # Initialize the register manager with:
        # - A Unicorn engine instance (uc)
        # - A mapping of register names to Unicorn constants (regs_map)
        # - The name of the program counter register (pc_reg)
        # - The name of the stack pointer register (sp_reg)
        
    def read(self, register):
        # Read a register value
        
    def write(self, register, value):
        # Write a register value
        
    def save(self):
        # Save the current register context
        
    def restore(self, context={}):
        # Restore a previously saved register context
        
    @property
    def arch_pc(self):
        # Get the program counter
        
    @arch_pc.setter
    def arch_pc(self, value):
        # Set the program counter
        
    @property
    def arch_sp(self):
        # Get the stack pointer
        
    @arch_sp.setter
    def arch_sp(self, value):
        # Set the stack pointer
```

Sources:
- [qiling/arch/register.py:11-110]()

## Register Access Methods

The register management system provides multiple ways to access and manipulate registers, catering to different use cases and coding styles.

```mermaid
flowchart LR
    A["User Code"] --> B["Direct Attribute Access\nql.arch.regs.eax = 123"]
    A --> C["read/write Methods\nql.arch.regs.read('eax')\nql.arch.regs.write('eax', 123)"]
    A --> D["PC/SP Access\nql.arch.regs.arch_pc\nql.arch.regs.arch_sp"]
    A --> E["Context Save/Restore\ncontext = ql.arch.regs.save()\nql.arch.regs.restore(context)"]
    
    B -.-> F["QlRegisterManager"]
    C -.-> F
    D -.-> F
    E -.-> F
    
    F --> G["Unicorn Engine\nUc.reg_read(UC_X86_REG_EAX)\nUc.reg_write(UC_X86_REG_EAX, 123)"]
```

Sources:
- [qiling/arch/register.py:35-52]() (attribute access)
- [qiling/arch/register.py:53-69]() (read/write methods)
- [qiling/arch/register.py:84-110]() (PC/SP access)
- [qiling/arch/register.py:71-82]() (context save/restore)

### Direct Attribute Access

Registers can be accessed directly as attributes of the `regs` object:

```python
# Read a register
value = ql.arch.regs.eax

# Write a register
ql.arch.regs.eax = 123
```

This works because the `QlRegisterManager` class implements `__getattr__` and `__setattr__` methods that map attribute names to register values. This is the most concise and readable way to access registers in most cases.

### Read/Write Methods

For more explicit register access, especially when register names are computed at runtime, the `read` and `write` methods can be used:

```python
# Read a register
value = ql.arch.regs.read('eax')

# Write a register
ql.arch.regs.write('eax', 123)
```

These methods also accept Unicorn register constants directly, which can be useful in some advanced use cases:

```python
from unicorn.x86_const import UC_X86_REG_EAX

# Read a register using Unicorn constant
value = ql.arch.regs.read(UC_X86_REG_EAX)

# Write a register using Unicorn constant
ql.arch.regs.write(UC_X86_REG_EAX, 123)
```

### Architectural PC and SP Access

The program counter and stack pointer are commonly accessed registers, so the `QlRegisterManager` provides special properties for them:

```python
# Get the program counter
pc = ql.arch.regs.arch_pc

# Set the program counter
ql.arch.regs.arch_pc = new_address

# Get the stack pointer
sp = ql.arch.regs.arch_sp

# Set the stack pointer
ql.arch.regs.arch_sp = new_address
```

These properties map to the appropriate register for the current architecture (e.g., `eip` for x86, `rip` for x86-64, `pc` for ARM, etc.).

### Context Save and Restore

The register manager can save and restore the complete register context:

```python
# Save the current register context
context = ql.arch.regs.save()

# Restore a previously saved context
ql.arch.regs.restore(context)
```

This is particularly useful for debugging and analysis, allowing the user to preserve register state before running code and restore it later if needed.

Sources:
- [qiling/debugger/qdb/qdb.py:23-32]() (save_reg_dump decorator)
- [qiling/debugger/qdb/qdb.py:241-284]() (register access in debugger)

## Architecture-Specific Register Management

Qiling supports a wide range of CPU architectures, each with its own set of registers. Each architecture class creates a `QlRegisterManager` instance with the appropriate register mappings for that architecture.

### Register Mappings

For each architecture, a mapping is created between register names and Unicorn register constants. These mappings are defined in architecture-specific constant files (e.g., `x86_const.py`, `arm_const.py`, etc.).

```mermaid
flowchart TD
    A["Architecture Constants\n(x86_const.py, arm_const.py, etc.)"] --> B["Register Mappings\nreg_map_32 = {'eax': UC_X86_REG_EAX, ...}"]
    
    B --> C["Architecture Classes\nQlArchX86, QlArchARM, etc."]
    
    C --> D["QlRegisterManager\nregs = QlRegisterManager(uc, regs_map, pc_reg, sp_reg)"]
    
    D --> E["User Code\nql.arch.regs.eax = 123"]
```

Here's a table of supported architectures and their register mapping details:

| Architecture | PC Register | SP Register | Register Mapping Files | Notable Features |
|--------------|-------------|-------------|------------------------|------------------|
| x86          | eip         | esp         | x86_const.py          | 32-bit registers, FPU, MMX, XMM registers |
| x86-64       | rip         | rsp         | x86_const.py          | 64-bit registers, extended XMM/YMM/ZMM registers |
| ARM          | pc          | sp          | arm_const.py          | Thumb mode, CPSR flags, VFP registers |
| ARM64        | pc          | sp          | arm64_const.py        | 64-bit registers, Advanced SIMD (NEON) |
| MIPS         | pc          | sp          | mips_const.py         | Delay slots, big/little endian support |
| RISCV        | pc          | sp          | riscv_const.py        | 32-bit registers |
| RISCV64      | pc          | sp          | riscv_const.py        | 64-bit registers |
| PowerPC      | pc          | r1          | ppc_const.py          | Big endian, SPR registers |
| Cortex-M     | pc          | sp          | cortex_m_const.py     | Thumb only, interrupt handling |

Sources:
- [qiling/arch/x86.py:79-101]() (x86 registers)
- [qiling/arch/x86.py:111-142]() (x86-64 registers)
- [qiling/arch/arm.py:52-63]() (ARM registers)
- [qiling/arch/arm64.py:39-54]() (ARM64 registers)
- [qiling/arch/mips.py:40-48]() (MIPS registers)
- [qiling/arch/riscv.py:40-50]() (RISCV registers)
- [qiling/arch/cortex_m.py:74-86]() (Cortex-M registers)
- [qiling/arch/ppc.py:38-47]() (PowerPC registers)

### Architecture-Specific Features

Some architectures have special register features that require additional handling.

#### ARM Thumb Mode

ARM processors can operate in different modes, including Thumb mode, which affects how instructions are executed. The ARM register manager provides an `is_thumb` property to check and manipulate this mode:

```python
# Check if in Thumb mode
is_thumb = ql.arch.is_thumb

# The effective PC value combines the PC register with the Thumb state
effective_pc = ql.arch.effective_pc
```

Sources:
- [qiling/arch/arm.py:65-71]() (is_thumb property)
- [qiling/arch/arm.py:84-90]() (effective_pc property)

#### Endianness

Some architectures (like ARM and MIPS) can operate in either big-endian or little-endian mode. The register manager provides an `endian` property to check this:

```python
# Check the current endianness
if ql.arch.endian == QL_ENDIAN.EB:
    # Big endian
else:
    # Little endian
```

Sources:
- [qiling/arch/arm.py:69-71]() (ARM endianness)
- [qiling/arch/mips.py:68-70]() (MIPS endianness)

#### Special Register Access

Some architectures have special registers that require specific access methods:

- **x86/x86-64**: Model-Specific Registers (MSRs)
  ```python
  # Access MSRs on x86/x86-64
  ql.arch.msr.write(IA32_FS_BASE_MSR, base_address)
  value = ql.arch.msr.read(IA32_FS_BASE_MSR)
  ```

- **ARM/ARM64**: Coprocessor Registers (CPRs)
  ```python
  # Access CPRs on ARM
  ql.arch.cpr.write('c15_c0_2', value)
  cpr_value = ql.arch.cpr.read('c15_c0_2')
  ```

Sources:
- [qiling/arch/x86.py:45-50]() (x86 MSRs)
- [qiling/arch/arm.py:73-82]() (ARM CPRs)
- [qiling/arch/arm64.py:60-69]() (ARM64 CPRs)

## Using Register Management in Debugging and Analysis

The register management system plays a key role in debugging and analysis with Qiling. The built-in debugger (`QlQdb`) uses it to:

1. Display register values
2. Track register changes
3. Save and restore register state
4. Manipulate program execution

### Register Tracking in the Debugger

The debugger saves the register state before each command and displays changes to registers after execution:

```python
@save_reg_dump
def do_step_in(self, step: str = '', *args):
    # Save register state before stepping
    # Execute one instruction
    # Display register changes
```

When displaying registers, the debugger highlights registers that have changed since the last command:

```python
def context_reg(self, saved_reg_dump):
    cur_regs = self.dump_regs()
    diff_reg = self.reg_diff(cur_regs, saved_reg_dump)
    self.render_regs_dump(cur_regs, diff_reg=diff_reg)
```

Sources:
- [qiling/debugger/qdb/qdb.py:27-30]() (save_reg_dump decorator)
- [qiling/debugger/qdb/render/render.py:57-86]() (render_regs_dump method)
- [qiling/debugger/qdb/render/render_x86.py:21-35]() (context_reg method)

### Register Setting in the Debugger

The debugger allows setting register values with the `set` command:

```
Qdb> set $eax = 0x1234
```

This is implemented in the `do_set` method:

```python
def do_set(self, line: str):
    reg, val = line.split("=")
    reg_name = reg.strip().strip("$")
    reg_val = try_read_int(val.strip())
    
    setattr(self.ql.arch.regs, reg_name, reg_val)
```

Sources:
- [qiling/debugger/qdb/qdb.py:368-388]() (do_set method)

## Advanced Register Operations

Beyond basic register access, Qiling provides several advanced register operations.

### Stack Operations

The `QlArch` class provides methods for manipulating the stack using the architectural stack pointer:

```python
# Push a value onto the stack
ql.arch.stack_push(value)

# Pop a value from the stack
value = ql.arch.stack_pop()

# Read from the stack without affecting SP
value = ql.arch.stack_read(offset)

# Write to the stack without affecting SP
ql.arch.stack_write(offset, value)
```

These methods are architecture-independent, using the appropriate stack pointer and pointer size for the current architecture.

Sources:
- [qiling/arch/arch.py:52-106]() (stack operations)

### Register Context Management

The `QlArch` class also provides methods for saving and restoring the CPU context, including all registers:

```python
# Save CPU context
context = ql.arch.save()

# Restore CPU context
ql.arch.restore(context)
```

This is more comprehensive than just saving/restoring registers, as it includes the full CPU state.

Sources:
- [qiling/arch/arch.py:107-113]() (context save/restore)

## Conclusion

The register management system in Qiling provides a unified, architecture-independent interface for accessing and manipulating CPU registers. It abstracts away the differences between architectures while still providing access to architecture-specific features when needed.

Whether you're developing emulation scripts, debugging binary code, or performing security analysis, understanding how to effectively use the register management system is essential for successful work with the Qiling framework.

---

# Page: Binary Loaders

# Binary Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DLLX8664.txt](docs/DLLX8664.txt)
- [examples/hello_x8664_windows_customapi.py](examples/hello_x8664_windows_customapi.py)
- [examples/sality.py](examples/sality.py)
- [examples/simple_efi_x8664.py](examples/simple_efi_x8664.py)
- [qiling/loader/elf.py](qiling/loader/elf.py)
- [qiling/loader/loader.py](qiling/loader/loader.py)
- [qiling/loader/macho.py](qiling/loader/macho.py)
- [qiling/loader/pe.py](qiling/loader/pe.py)
- [qiling/os/freebsd/freebsd.py](qiling/os/freebsd/freebsd.py)
- [qiling/os/linux/linux.py](qiling/os/linux/linux.py)
- [qiling/os/macos/macos.py](qiling/os/macos/macos.py)
- [qiling/os/macos/syscall.py](qiling/os/macos/syscall.py)
- [qiling/os/os.py](qiling/os/os.py)
- [qiling/os/posix/posix.py](qiling/os/posix/posix.py)
- [qiling/os/windows/dlls/kernel32/libloaderapi.py](qiling/os/windows/dlls/kernel32/libloaderapi.py)
- [qiling/os/windows/dlls/kernel32/processenv.py](qiling/os/windows/dlls/kernel32/processenv.py)
- [qiling/os/windows/dlls/kernel32/winnt.py](qiling/os/windows/dlls/kernel32/winnt.py)
- [qiling/os/windows/windows.py](qiling/os/windows/windows.py)
- [tests/test_elf.py](tests/test_elf.py)
- [tests/test_pe.bat](tests/test_pe.bat)
- [tests/test_pe.py](tests/test_pe.py)
- [tests/test_pe_sys.py](tests/test_pe_sys.py)
- [tests/test_uefi.py](tests/test_uefi.py)
- [tests/test_windows_debugger.py](tests/test_windows_debugger.py)

</details>



The Binary Loaders module in the Qiling Framework is responsible for parsing and loading different executable formats into emulated memory, preparing them for execution. This component bridges the gap between static binary files on disk and their runtime representation in memory, handling tasks like parsing file formats, memory mapping, relocation, import resolution, and environment setup.

For information about actual OS emulation after loading, see [OS Emulation](#5).

## Overview of Binary Loaders

Qiling supports multiple binary formats across different architectures and operating systems. Each loader is specialized for a specific binary format but shares common functionality through the base `QlLoader` class.

```mermaid
classDiagram
    class QlLoader {
        +ql: Qiling
        +env: dict
        +argv: list
        +images: list
        +skip_exit_check: bool
        +run()
        +get_image_by_name()
        +find_containing_image()
        +save()
        +restore()
    }
    
    class Image {
        +base: int
        +end: int
        +path: str
    }
    
    QlLoader --> Image: "manages"
    
    QlLoader <|-- QlLoaderELF
    QlLoader <|-- QlLoaderPE
    QlLoader <|-- QlLoaderMACHO
    QlLoader <|-- QlLoaderUEFI
    
    class QlLoaderELF {
        +load_with_ld()
        +load_driver()
        +seg_perm_to_uc_prot()
        +lkm_get_init()
        +lkm_dynlinker()
    }
    
    class QlLoaderPE {
        +libcache: QlPeCache
        +load_dll()
        +init_teb()
        +init_peb()
        +init_ldr_data()
        +init_imports()
        +init_exports()
    }
    
    class QlLoaderMACHO {
        +dyld_path
        +kext_name
        +loadMacho()
        +loadDriver()
    }
    
    class QlLoaderUEFI {
        +load_driver()
        +load_image()
        +install_configuration_table()
    }
```

Sources: [qiling/loader/loader.py:13-64](), [qiling/loader/elf.py](), [qiling/loader/pe.py](), [qiling/loader/macho.py]()

## Common Loader Components

All Qiling loaders derive from the `QlLoader` base class, which provides:

1. **Image Management**: Tracking of loaded binaries in memory
2. **Lookup Functions**: Methods to find loaded modules by address or name
3. **State Management**: Save and restore capability for the loader state
4. **Base Functionality**: Common operations needed by all loader types

Each binary is represented as an `Image` that contains:
- Base address in memory
- End address in memory
- Original file path on host system

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Qiling as "Qiling Core"
    participant Loader as "Binary Loader"
    participant OS as "OS Layer"
    participant Mem as "Memory Manager"
    
    User->>Qiling: Initialize(path, rootfs)
    Qiling->>Loader: Determine loader type
    Loader->>Loader: Parse binary format
    Loader->>Mem: Map memory regions
    Loader->>Loader: Process relocations
    Loader->>Loader: Resolve imports
    Loader->>Qiling: Return entry point
    
    User->>Qiling: run()
    Qiling->>OS: Initialize OS components
    Qiling->>Qiling: Start emulation at entry point
```

Sources: [qiling/loader/loader.py:22-64]()

## The Loading Process

The loading process varies depending on the specific binary format, but generally follows these steps:

1. **Binary Parsing**: The binary file is parsed to extract segments, sections, and metadata
2. **Memory Mapping**: Memory regions are allocated and mapped according to the binary format
3. **Segment Loading**: Binary contents are copied into memory
4. **Relocation**: Addresses are adjusted if the binary is loaded at a base address different from its preferred one
5. **Import Resolution**: External references are resolved to their actual addresses
6. **Entry Point Determination**: The execution entry point is identified
7. **Environment Setup**: Stack, heap, and other execution environment components are initialized

## Supported Binary Formats

### ELF (Executable and Linkable Format)

The ELF loader handles binaries for Linux, FreeBSD, and other UNIX-like systems.

#### Key Features

- Supports executables, shared objects, and drivers
- Handles ELF relocations
- Sets up auxiliary vectors for program execution
- Supports interpreter loading (dynamic linker)
- Maps program segments with appropriate permissions

#### Loading Process

```mermaid
flowchart TD
    A["Parse ELF Header"] --> B["Determine ELF Type"]
    B --> C1["Executable (ET_EXEC)"]
    B --> C2["Shared Object (ET_DYN)"]
    B --> C3["Relocatable (ET_REL)"]
    
    C1 --> D["Map LOAD Segments"]
    C2 --> D
    C3 --> E["Load Driver"]
    
    D --> F["Load Interpreter\n(if present)"]
    F --> G["Setup Stack\nand Environment"]
    E --> G
    
    G --> H["Setup System Calls"]
    H --> I["Determine\nEntry Point"]
```

Sources: [qiling/loader/elf.py:68-149](), [qiling/loader/elf.py:149-285](), [qiling/loader/elf.py:423-593]()

### PE (Portable Executable)

The PE loader handles Windows executables and DLLs.

#### Key Features

- Loads Windows executables and libraries
- Resolves imports between modules
- Initializes Windows-specific structures (TEB, PEB, LDR data)
- Supports DLL loading and linking
- Handles command line and environment variables

#### Loading Process

```mermaid
flowchart TD
    A["Parse PE Header"] --> B["Determine Base Address"]
    B --> C["Map PE Sections"]
    C --> D["Initialize Windows Structures"]
    
    D --> D1["Init TEB"]
    D --> D2["Init PEB"]
    D --> D3["Init LDR Data"]
    
    D1 --> E["Load Required DLLs"]
    D2 --> E
    D3 --> E
    
    E --> F["Process Imports"]
    F --> G["Process Exports"]
    G --> H["Call DllMain\n(for DLLs)"]
```

Sources: [qiling/loader/pe.py:666-714](), [qiling/loader/pe.py:69-266](), [qiling/loader/pe.py:342-398]()

### Mach-O (Mach Object)

The Mach-O loader handles macOS and iOS binaries.

#### Key Features

- Supports macOS applications
- Handles kernel extensions (kexts)
- Sets up macOS-specific memory regions like commpage
- Supports both regular applications and drivers

#### Loading Process

```mermaid
flowchart TD
    A["Parse Mach-O Header"] --> B["Determine Binary Type"]
    B --> C1["Application"]
    B --> C2["Kernel Extension"]
    
    C1 --> D1["Load Mach-O Segments"]
    C2 --> D2["Load Driver"]
    
    D1 --> E1["Setup Dyld\n(Dynamic Linker)"]
    D2 --> E2["Setup Kernel\nEnvironment"]
    
    E1 --> F["Setup Stack\nand Environment"]
    E2 --> F
    F --> G["Determine\nEntry Point"]
```

Sources: [qiling/loader/macho.py:70-153]()

## Integration with Qiling Framework

The binary loaders are integrated with the Qiling Framework in several key ways:

1. **Memory Management**: Loaders use the memory manager to map binary sections
2. **OS Emulation**: Loaders prepare the execution environment for the OS layer
3. **Architecture Support**: Loaders handle architecture-specific requirements
4. **Function Hooking**: Loaders add hooks for API emulation and system calls

```mermaid
flowchart LR
    subgraph "Qiling Framework"
        A["User Code"] --> B["Qiling Core"]
        B --> C["Binary Loader"]
        C --> D["Memory Manager"]
        C --> E["OS Layer"]
        C --> F["Architecture Layer"]
        
        C --> C1["ELF Loader"]
        C --> C2["PE Loader"]
        C --> C3["Mach-O Loader"]
        C --> C4["UEFI Loader"]
        
        E --> E1["Linux"]
        E --> E2["Windows"]
        E --> E3["macOS"]
        E --> E4["FreeBSD"]
        
        F --> F1["x86/x64"]
        F --> F2["ARM/ARM64"]
        F --> F3["MIPS"]
        F --> F4["Others"]
    end
```

Sources: [qiling/loader/loader.py](), [qiling/os/linux/linux.py](), [qiling/os/windows/windows.py](), [qiling/os/macos/macos.py](), [qiling/os/freebsd/freebsd.py]()

## Special Features

### Dynamic Loading

All loaders support loading additional modules during execution:

- **Windows**: Uses `LoadLibrary` API to load DLLs on demand
- **Linux/UNIX**: Uses dynamic linker (`dlopen`) to load shared objects
- **macOS**: Supports framework and dylib loading

### Caching

PE loader includes a caching mechanism (`QlPeCache`) to improve performance for frequently loaded DLLs:

```python
# PE Loader caching mechanism
class QlPeCacheEntry(NamedTuple):
    ba: int                   # Base address
    data: bytearray           # Memory data
    cmdlines: Sequence        # Command line entries
    import_symbols: MutableMapping[int, dict]  # Import symbols
    import_table: MutableMapping[Union[str, int], int]  # Import table
```

Sources: [qiling/loader/pe.py:33-66](), [qiling/os/windows/dlls/kernel32/libloaderapi.py:175-191]()

### Symbol Resolution

Loaders handle symbol resolution differently:

- **ELF**: Uses ELF sections and symbol tables
- **PE**: Uses Import Address Table (IAT) and Export Table
- **Mach-O**: Uses symbol tables and binding information

Here's an example of how the PE loader resolves imported functions:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant PE as "PE Loader"
    participant IAT as "Import Address Table"
    participant DLL as "Loaded DLL"
    participant ET as "Export Table"
    
    App->>PE: Call GetProcAddress("function")
    PE->>IAT: Look up in import table
    IAT->>DLL: Find DLL that exports function
    DLL->>ET: Look up in export table
    ET->>PE: Return function address
    PE->>App: Return address to application
```

Sources: [qiling/os/windows/dlls/kernel32/libloaderapi.py:125-175](), [qiling/loader/pe.py:242-265](), [qiling/loader/elf.py:423-593]()

## Conclusion

The Binary Loaders module is a critical component of the Qiling Framework that enables the loading and preparation of different binary formats for emulation. It provides the necessary bridge between static files and their runtime representation, handling complex tasks like memory mapping, relocations, and symbol resolution.

By supporting multiple binary formats across different architectures and operating systems, the loaders provide the foundation for Qiling's versatile emulation capabilities.

---

# Page: ELF and PE Loaders

# ELF and PE Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DLLX8664.txt](docs/DLLX8664.txt)
- [examples/hello_x8664_windows_customapi.py](examples/hello_x8664_windows_customapi.py)
- [examples/sality.py](examples/sality.py)
- [examples/simple_efi_x8664.py](examples/simple_efi_x8664.py)
- [qiling/loader/elf.py](qiling/loader/elf.py)
- [qiling/loader/loader.py](qiling/loader/loader.py)
- [qiling/loader/macho.py](qiling/loader/macho.py)
- [qiling/loader/pe.py](qiling/loader/pe.py)
- [qiling/os/freebsd/freebsd.py](qiling/os/freebsd/freebsd.py)
- [qiling/os/linux/linux.py](qiling/os/linux/linux.py)
- [qiling/os/macos/macos.py](qiling/os/macos/macos.py)
- [qiling/os/macos/syscall.py](qiling/os/macos/syscall.py)
- [qiling/os/os.py](qiling/os/os.py)
- [qiling/os/posix/posix.py](qiling/os/posix/posix.py)
- [qiling/os/windows/dlls/kernel32/libloaderapi.py](qiling/os/windows/dlls/kernel32/libloaderapi.py)
- [qiling/os/windows/dlls/kernel32/processenv.py](qiling/os/windows/dlls/kernel32/processenv.py)
- [qiling/os/windows/dlls/kernel32/winnt.py](qiling/os/windows/dlls/kernel32/winnt.py)
- [qiling/os/windows/windows.py](qiling/os/windows/windows.py)
- [tests/test_elf.py](tests/test_elf.py)
- [tests/test_pe.bat](tests/test_pe.bat)
- [tests/test_pe.py](tests/test_pe.py)
- [tests/test_pe_sys.py](tests/test_pe_sys.py)
- [tests/test_uefi.py](tests/test_uefi.py)
- [tests/test_windows_debugger.py](tests/test_windows_debugger.py)

</details>



This page details the implementation of ELF (Executable and Linkable Format) and PE (Portable Executable) loaders in the Qiling Framework. These loaders are responsible for parsing binary files, loading them into memory, setting up the execution environment, and preparing them for emulation. 

For information about other binary formats like UEFI modules or Mach-O binaries, see their respective pages in the wiki.

## Loader Architecture

All loaders in Qiling extend the base `QlLoader` class, which defines common interfaces and functionality. The class hierarchy is illustrated below:

```mermaid
classDiagram
    class QlLoader {
        +images: List[Image]
        +run()
        +find_containing_image(address)
        +get_image_by_name(name)
    }
    
    class Image {
        +base: int
        +end: int
        +path: str
    }
    
    class QlLoaderELF {
        +load_with_ld()
        +load_driver()
        +seg_perm_to_uc_prot()
    }
    
    class QlLoaderPE {
        +load_dll()
        +init_imports()
        +init_teb()
        +init_peb()
    }
    
    QlLoader <|-- QlLoaderELF
    QlLoader <|-- QlLoaderPE
    QlLoader *-- Image
```

Sources:
- [qiling/loader/loader.py]()
- [qiling/loader/elf.py]()
- [qiling/loader/pe.py]()

## ELF Loader (QlLoaderELF)

The `QlLoaderELF` class handles loading ELF binaries used in Linux, FreeBSD, and other Unix-like systems. It supports various ELF types including executables, shared libraries, and kernel modules.

### ELF Loading Process

```mermaid
flowchart TD
    A["run()"] --> B{"Check Binary Type"}
    B -->|"ET_EXEC (Executable)"| C["load_with_ld() - Fixed Address"]
    B -->|"ET_DYN (Shared Library)"| D["load_with_ld() - Dynamic Address"]
    B -->|"ET_REL (Kernel Module)"| E["load_driver()"]
    
    C & D --> F["Map ELF Segments"]
    F --> G["Setup Stack & Environment"]
    G --> H{"Has Interpreter?"}
    H -->|"Yes"| I["Load Dynamic Linker"]
    H -->|"No"| J["Set Direct Entry"]
    I --> K["Set Interpreter Entry"]
    J & K --> L["Prepare Execution"]
    
    E --> M["Map Module Memory"]
    M --> N["Setup Syscall Hooks"]
    N --> O["Perform Relocations"]
    O --> L
```

Sources:
- [qiling/loader/elf.py:68-136]() - `QlLoaderELF` class and main `run()` method
- [qiling/loader/elf.py:149-394]() - `load_with_ld()` method
- [qiling/loader/elf.py:596-656]() - `load_driver()` method

### Key ELF Loading Components

#### 1. ELF Type Determination

The loader first determines the type of ELF file:
```python
elffile = ELFFile(fstream)
elftype = elffile['e_type']

if elftype == 'ET_REL':  # Relocatable (kernel modules)
    self.load_driver(elffile, top_of_stack, loadbase=0x8000000)
elif elftype == 'ET_EXEC':  # Executable
    load_address = 0
    self.load_with_ld(elffile, top_of_stack, load_address, self.argv, self.env)
elif elftype == 'ET_DYN':  # Shared object
    load_address = self.profile.getint('load_address')
    self.load_with_ld(elffile, top_of_stack, load_address, self.argv, self.env)
```

#### 2. Segment Mapping 

```mermaid
graph TD
    A["ELF File"] -->|"Parse"| B["Program Headers"]
    B -->|"Map"| C["Memory Regions"]
    C -->|"Group Adjacent"| D["Consolidated Regions"]
    D -->|"Allocate"| E["Physical Memory"]
    A -->|"Read"| F["Segment Data"]
    F -->|"Write"| E
    E -->|"Contains"| G["Text (RX)"]
    E -->|"Contains"| H["Data (RW)"]
    E -->|"Contains"| I["Read-Only Data (R)"]
```

The loader translates ELF segment permissions to Unicorn memory protections:

```python
@staticmethod
def seg_perm_to_uc_prot(perm: int) -> int:
    prot = UC_PROT_NONE
    if perm & P_FLAGS.PF_X: prot |= UC_PROT_EXEC
    if perm & P_FLAGS.PF_W: prot |= UC_PROT_WRITE
    if perm & P_FLAGS.PF_R: prot |= UC_PROT_READ
    return prot
```

It then maps segments while optimizing memory layouts:
```python
# Get list of loadable segments
load_segments = sorted(elffile.iter_segments(type='PT_LOAD'), key=lambda s: s['p_vaddr'])
# Determine memory regions to map with proper alignment and permissions
# Map the memory regions and load segment contents
```

Sources:
- [qiling/loader/elf.py:132-147]() - `seg_perm_to_uc_prot()` method
- [qiling/loader/elf.py:151-218]() - Segment mapping logic

#### 3. Dynamic Linker Support

For dynamically linked executables, the loader handles the interpreter (usually ld.so):

```python
# Determine interpreter path
interp_seg = next(elffile.iter_segments(type='PT_INTERP'), None)
interp_path = str(interp_seg.get_interp_name()) if interp_seg else ''

if interp_path:
    # Load the interpreter and set entry point to its entry
    # ...
    entry_point = interp_address + interp['e_entry']
else:
    # Direct execution, no interpreter
    entry_point = load_address + elffile['e_entry']
```

Sources:
- [qiling/loader/elf.py:233-265]() - Interpreter handling

#### 4. Stack and Environment Setup

The loader sets up program stack with:
- Command-line arguments (argv)
- Environment variables (env)
- Auxiliary vectors (auxv)

```python
# Write argc, argv, and NULL terminator
elf_table.extend(self.ql.pack(len(argv)))
for s in argv:
    new_stack = __push_str(new_stack, s)
    elf_table.extend(self.ql.pack(new_stack))
elf_table.extend(self.ql.pack(0))

# Write env and NULL terminator
for k, v in env.items():
    # ...
    new_stack = __push_bytes(new_stack, pair)
    elf_table.extend(self.ql.pack(new_stack))
elf_table.extend(self.ql.pack(0))

# Setup auxiliary vectors
auxv_entries = [
    (AUXV.AT_PHDR, elf_phdr),
    (AUXV.AT_PHENT, elf_phent),
    (AUXV.AT_PHNUM, elf_phnum),
    # ...and more
]
```

Sources:
- [qiling/loader/elf.py:275-368]() - Stack and environment setup

#### 5. Kernel Module Loading

For kernel modules (ET_REL), the loader provides specialized handling:

```python
def load_driver(self, elffile: ELFFile, stack_addr: int, loadbase: int = 0) -> None:
    # Map memory for the driver and API hooks
    self.ql.mem.map(API_HOOK_MEM, API_HOOK_SIZE, info="[api_mem]")
    self.ql.mem.map(SYSCALL_MEM, SYSCALL_SIZE, info="[syscall_mem]")
    
    # Load driver content and find init_module
    init_module = loadbase + self.lkm_get_init(elffile)
    
    # Setup syscall table and perform relocations
    rev_reloc_symbols = self.lkm_dynlinker(elffile, loadbase)
```

Sources:
- [qiling/loader/elf.py:596-656]() - `load_driver()` method
- [qiling/loader/elf.py:423-439]() - `lkm_get_init()` method
- [qiling/loader/elf.py:440-594]() - `lkm_dynlinker()` method

## PE Loader (QlLoaderPE)

The `QlLoaderPE` class handles loading PE binaries used in Windows, including both executables (.exe) and dynamic-link libraries (.dll).

### PE Loading Process

```mermaid
flowchart TD
    A["run()"] --> B{"Check Type"}
    B -->|"Executable"| C["Initialize System DLLs"]
    B -->|"Driver"| D["Load as Windows Driver"]
    
    C --> E["Setup Windows Structures"]
    E --> F["Map PE into Memory"]
    F --> G["Load Required DLLs"]
    G --> H["Resolve Imports"]
    H --> I["Set Entry Point"]
    
    D --> J["Setup Driver Environment"]
    J --> F
```

Sources:
- [qiling/loader/pe.py:666-700]() - `QlLoaderPE` class and `run()` method

### Key PE Loading Components

#### 1. Windows Structures Setup

The PE loader initializes crucial Windows structures:

```python
def init_teb(self):
    teb_struct = make_teb(self.ql.arch.bits)
    teb_addr = self.structure_last_addr
    
    teb_obj = teb_struct.volatile_ref(self.ql.mem, teb_addr)
    teb_obj.StackBase = self.stack_address + self.stack_size
    # ...and more fields
```

```python
def init_peb(self):
    peb_struct = make_peb(self.ql.arch.bits)
    peb_addr = self.structure_last_addr
    
    peb_obj = peb_struct.volatile_ref(self.ql.mem, peb_addr)
    peb_obj.ImageBaseAddress = self.pe_image_address
    # ...and more fields
```

Sources:
- [qiling/loader/pe.py:342-356]() - `init_teb()` method
- [qiling/loader/pe.py:358-376]() - `init_peb()` method
- [qiling/loader/pe.py:378-397]() - `init_ldr_data()` method

#### 2. DLL Management System

```mermaid
graph TD
    A["load_dll()"] --> B["Check if Already Loaded"]
    B -->|"Yes"| C["Return Existing Base"]
    B -->|"No"| D["Check Cache"]
    
    D -->|"Cache Hit"| E["Load from Cache"]
    D -->|"Cache Miss"| F["Parse PE with pefile"]
    
    F --> G["Find Base Address"]
    G --> H{"Base Available?"}
    H -->|"No"| I["Relocate Image"]
    H -->|"Yes"| J["Map Sections"]
    I --> J
    
    J --> K["Process Exports"]
    K --> L["Add to Loader Tables"]
    L --> M["Process Imports"]
    M --> N["Call DllMain"]
    
    E --> L
```

The PE loader has extensive DLL handling capabilities:

```python
def load_dll(self, name: str, is_driver: bool = False) -> int:
    # Check if already loaded
    dll_path, dll_name = self.__get_path_elements(name)
    image = self.get_image_by_name(dll_name, casefold=True)
    if image: return image.base
    
    # Try cache if available
    if self.libcache:
        cached = self.libcache.restore(dll_path)
        # ...
    
    # Not cached, load from scratch
    dll = pefile.PE(dll_path, fast_load=True)
    # ...map sections, process imports/exports
    
    # Call DllMain
    self.call_dll_entrypoint(dll, dll_base, dll_len, dll_name)
    
    return dll_base
```

Sources:
- [qiling/loader/pe.py:109-265]() - `load_dll()` method
- [qiling/loader/pe.py:33-66]() - `QlPeCache` class for DLL caching

#### 3. Import Resolution

The PE loader handles importing functions from DLLs:

```python
def init_imports(self, pe: pefile.PE, is_driver: bool):
    if not Process.directory_exists(pe, 'IMAGE_DIRECTORY_ENTRY_IMPORT'):
        return
        
    pe.full_load()
    
    for entry in pe.DIRECTORY_ENTRY_IMPORT:
        dll_name = entry.dll.decode().casefold()
        
        # Special handling for api-ms-win-* DLLs
        if dll_name.startswith('api-ms-win-'):
            # Redirect to system DLLs
            # ...
            
        # Load the DLL if needed
        if not redirected:
            dll_base = self.load_dll(entry.dll.decode(), is_driver)
            
        # Process each import
        for imp in unbound_imports:
            # Resolve by name or ordinal
            # Write resolved address to IAT
            self.ql.mem.write_ptr(imp.address, addr)
```

Sources:
- [qiling/loader/pe.py:466-554]() - `init_imports()` method

#### 4. DLL Initialization

When a DLL is loaded, its entry point (DllMain) is called:

```python
def call_dll_entrypoint(self, dll: pefile.PE, dll_base: int, dll_len: int, dll_name: str):
    entry_address = dll.OPTIONAL_HEADER.AddressOfEntryPoint
    
    # Skip certain DLLs known to be problematic
    blacklist = { 
        32: ('gdi32.dll',),
        64: ('gdi32.dll',)
    }[self.ql.arch.bits]
    
    if dll_name in blacklist:
        return
        
    # Setup DllMain call with DLL_PROCESS_ATTACH
    args = (
        (HINSTANCE, dll_base),  # hinstDLL
        (DWORD, 1),             # fdwReason = DLL_PROCESS_ATTACH
        (LPVOID, 0)             # lpReserved = 0
    )
    
    # Call DllMain
    fcall = self.ql.os.fcall_select(CDECL)
    fcall.call_native(entry_point, args, exit_point)
    
    try:
        self.ql.emu_start(entry_point, exit_point)
    except UcError:
        # Error handling
        # ...
```

Sources:
- [qiling/loader/pe.py:267-319]() - `call_dll_entrypoint()` method

## Comparison and Integration

Both loaders integrate with Qiling's memory management, OS emulation, and CPU emulation components:

```mermaid
graph TB
    A["Qiling Framework"] --> B["Memory Management"]
    A --> C["Loaders"]
    A --> D["OS Emulation"]
    A --> E["CPU Emulation"]
    
    C --> F["QlLoaderELF"]
    C --> G["QlLoaderPE"]
    
    F --> H["Linux/FreeBSD Binaries"]
    G --> I["Windows Binaries"]
    
    F --> J["OS: QlOsLinux/QlOsFreeBSD"]
    G --> K["OS: QlOsWindows"]
    
    J --> L["POSIX System Calls"]
    K --> M["Windows API Calls"]
    
    subgraph "OS Integration"
        J & K
    end
    
    subgraph "Memory Integration"
        F -->|"Maps Segments"| B
        G -->|"Maps Sections"| B
    end
```

Here's a comparison of key differences between the loaders:

| Feature | ELF Loader | PE Loader |
|---------|------------|-----------|
| Binary Format | ELF (Executable and Linkable Format) | PE (Portable Executable) |
| Target OS | Linux, FreeBSD, other Unix-like systems | Windows |
| Library Format | Shared objects (.so) | Dynamic-link libraries (.dll) |
| Code Segments | Program Headers (p_flags) | Section Headers (section characteristics) |
| Symbol Resolution | Dynamic linker (.interp) | IAT (Import Address Table) |
| Environment Setup | Stack with argv, envp, auxv | TEB, PEB structures |
| Memory Layout | Based on program headers | Based on section headers |
| Special Features | Kernel module support | DLL caching, TLS support |

Sources:
- [qiling/os/linux/linux.py]() - Linux OS emulation
- [qiling/os/windows/windows.py]() - Windows OS emulation
- [qiling/os/posix/posix.py]() - POSIX syscall handling

## Conclusion

The ELF and PE loaders in Qiling are sophisticated components that handle the complexities of different binary formats. They enable emulation of Linux, FreeBSD, and Windows binaries by properly loading the executables, resolving dependencies, and setting up the execution environment.

Understanding these loaders is essential for anyone working with binary emulation or extending the Qiling Framework to support new file formats or operating systems.

Sources:
- [qiling/loader/elf.py]()
- [qiling/loader/pe.py]()
- [qiling/loader/loader.py]()
- [tests/test_elf.py]()
- [tests/test_pe.py]()

---

# Page: UEFI Module Loading

# UEFI Module Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiling/loader/pe_uefi.py](qiling/loader/pe_uefi.py)
- [qiling/os/uefi/type32.py](qiling/os/uefi/type32.py)
- [qiling/os/uefi/type64.py](qiling/os/uefi/type64.py)
- [qiling/os/uefi/uefi.py](qiling/os/uefi/uefi.py)
- [qiling/profiles/freebsd.ql](qiling/profiles/freebsd.ql)
- [qiling/profiles/linux.ql](qiling/profiles/linux.ql)
- [qiling/profiles/macos.ql](qiling/profiles/macos.ql)
- [qiling/profiles/uefi.ql](qiling/profiles/uefi.ql)
- [qiling/profiles/windows.ql](qiling/profiles/windows.ql)

</details>



## Purpose and Scope

This document describes how the Qiling Framework loads and executes UEFI (Unified Extensible Firmware Interface) modules. It covers the architecture, memory layout, loading process, and execution flow of UEFI modules within the Qiling emulation environment. The document focuses specifically on the loading mechanism itself rather than the emulation of UEFI system services and protocols, which are covered in [UEFI System Services](#5.3).

## UEFI Module Loading Architecture

The UEFI module loading capability in Qiling is primarily implemented by the `QlLoaderPE_UEFI` class, which is responsible for loading, mapping, and executing UEFI modules in the emulated environment.

```mermaid
classDiagram
    class QlLoader {
        +entry_point
        +load_address
        +images
        +run()
        +load()
        +save()
        +restore()
    }
    
    class QlLoaderPE_UEFI {
        +modules
        +events
        +notify_list
        +dxe_context
        +smm_context
        +context
        +map_and_load()
        +execute_module()
        +execute_next_module()
        +install_loaded_image_protocol()
        +call_function()
        +unload_modules()
        +set_exit_hook()
    }
    
    class UefiContext {
        +heap
        +next_image_base
        +loaded_image_protocol_modules
        +protocols
        +end_of_execution_ptr
        +install_protocol()
    }
    
    class DxeContext {
        +init_heap()
        +init_stack()
    }
    
    class SmmContext {
        +smram_base
        +smram_size
        +init_heap()
        +init_stack()
    }
    
    QlLoader <|-- QlLoaderPE_UEFI
    UefiContext <|-- DxeContext
    UefiContext <|-- SmmContext
    QlLoaderPE_UEFI -- DxeContext : "creates"
    QlLoaderPE_UEFI -- SmmContext : "creates"
    QlLoaderPE_UEFI -- UefiContext : "uses"
```

Sources: [qiling/loader/pe_uefi.py:26-37](), [qiling/loader/pe_uefi.py:268-315](), [qiling/loader/pe_uefi.py:317-368]()

## UEFI Execution Environments

Qiling supports two main UEFI execution environments: DXE and SMM. Each environment has its own memory space, context, and set of protocols.

### DXE Environment

DXE (Driver Execution Environment) is the phase in the UEFI boot process where most system initialization occurs. In Qiling, the DXE environment is initialized with:

- A dedicated heap memory region
- A dedicated stack
- UEFI system tables (ST, RT, BS)
- Essential UEFI protocols

### SMM Environment

SMM (System Management Mode) is a special operating mode for system management functions. In Qiling, the SMM environment includes:

- SMRAM (System Management RAM) boundaries
- A dedicated heap within SMRAM
- A dedicated stack within SMRAM
- SMM system table (SMST)
- Essential SMM protocols

```mermaid
graph TD
    subgraph "QlLoaderPE_UEFI"
        DXE["DXE Environment"]
        SMM["SMM Environment"]
    end
    
    DXE --> DXE_Heap["DXE Heap (0x04000000, 16MB)"]
    DXE --> DXE_Stack["DXE Stack (0x05000000, 512KB)"]
    DXE --> ST["System Table (gST)"]
    DXE --> DXE_Protocols["Essential DXE Protocols"]
    
    SMM --> SMRAM["SMRAM (0x70000000, 128MB)"]
    SMM --> SMM_Heap["SMM Heap (0x77000000, 8MB)"]
    SMM --> SMM_Stack["SMM Stack (0x77ff0000, 64KB)"]
    SMM --> SMST["SMM System Table (gSmst)"]
    SMM --> SMM_Protocols["Essential SMM Protocols"]
```

Sources: [qiling/loader/pe_uefi.py:268-315](), [qiling/loader/pe_uefi.py:317-368](), [qiling/profiles/uefi.ql:1-17]()

## UEFI Module Loading Process

The UEFI module loading process involves several key steps:

1. Environment initialization (DXE and SMM)
2. Module loading and mapping
3. Execution setup
4. Module execution
5. End-of-execution handling

### Environment Initialization

When the UEFI loader starts, it initializes both DXE and SMM environments by:
- Allocating and configuring memory for heaps and stacks
- Creating system tables
- Installing essential protocols
- Setting up end-of-execution points

```mermaid
sequenceDiagram
    participant Loader as QlLoaderPE_UEFI
    participant DXE as DXE Context
    participant SMM as SMM Context
    
    Loader->>Loader: run()
    Loader->>DXE: __init_dxe_environment()
    DXE->>DXE: init_heap(heap_base, heap_size)
    DXE->>DXE: init_stack(stack_base, stack_size)
    DXE->>DXE: Configure next_image_base
    DXE->>DXE: Allocate system tables
    DXE->>DXE: Install essential protocols
    
    Loader->>SMM: __init_smm_environment()
    SMM->>SMM: Set SMRAM boundaries
    SMM->>SMM: init_heap(heap_base, heap_size)
    SMM->>SMM: init_stack(stack_base, stack_size)
    SMM->>SMM: Configure next_image_base
    SMM->>SMM: Allocate system tables
    SMM->>SMM: Install essential protocols
```

Sources: [qiling/loader/pe_uefi.py:370-412](), [qiling/loader/pe_uefi.py:268-315](), [qiling/loader/pe_uefi.py:317-368]()

### Module Loading and Mapping

For each UEFI module to be loaded, the `map_and_load` method:
1. Parses the PE (Portable Executable) format of the module
2. Determines the appropriate image base address
3. Relocates the image if necessary
4. Maps the module sections into memory
5. Installs the Loaded Image Protocol
6. Adds the module to the tracking structures

```mermaid
graph TD
    start["map_and_load()"] --> parse["Parse PE file"]
    parse --> determine_base["Determine image_base"]
    determine_base --> check_reloc{"Need relocation?"}
    check_reloc -->|"Yes"| relocate["Relocate image"]
    check_reloc -->|"No"| check_alignment
    relocate --> check_alignment{"Sections aligned to page?"}
    
    check_alignment -->|"Yes"| map_sections["Map sections separately"]
    check_alignment -->|"No"| map_whole["Map whole image"]
    
    map_sections --> install_protocol["Install Loaded Image Protocol"]
    map_whole --> install_protocol
    
    install_protocol --> update_structures["Update tracking structures"]
    update_structures --> check_exec{"Execute now?"}
    
    check_exec -->|"Yes"| execute["execute_module()"]
    check_exec -->|"No"| enqueue["Add to modules list"]
```

Sources: [qiling/loader/pe_uefi.py:78-186]()

The PE module mapping process may handle sections differently depending on the section alignment:

- If sections are aligned to page boundaries, each section is mapped separately with its own permissions
- Otherwise, the entire image is mapped as a single memory region

```
// Section-based mapping (when sections are page-aligned)
__map_sections():
    - Map header section with read permission
    - For each non-discardable section:
        - Map with appropriate permissions (read/write/execute)
        - Write section data

// Full image mapping (when sections are not page-aligned)
__map_all():
    - Map entire image at once
    - Write full memory-mapped image
```

Sources: [qiling/loader/pe_uefi.py:113-158]()

### Module Execution

The module execution process starts with the `execute_next_module` method, which:
1. Takes the next module from the queue
2. Calls hooks that run before module execution
3. Executes the module via `execute_module`

The `execute_module` method:
1. Sets the active heap to the module's context heap
2. Sets up stack and frame pointers
3. Calls the module's entry point with the correct parameters
4. Sets the end-of-execution trap

```mermaid
sequenceDiagram
    participant Loader as QlLoaderPE_UEFI
    participant OS as QlOsUefi
    participant Module as UEFI Module
    participant Trap as End-of-Execution Trap
    
    Loader->>Loader: execute_next_module()
    Loader->>OS: notify_before_module_execution()
    Loader->>Loader: execute_module(path, base, entry, context, eoe_ptr)
    
    Loader->>Loader: Set active heap to context.heap
    Loader->>Loader: Set stack and frame pointers
    
    Loader->>Module: Call entry point(ImageHandle, SystemTable)
    Note right of Module: Module executes...
    Module->>Trap: Return from entry point
    
    Trap->>OS: notify_after_module_execution()
    
    alt Protocol notifications pending
        Trap->>Loader: execute_protocol_notifications()
        Loader-->>Trap: Return to continue
    else More modules in queue
        Trap->>Loader: execute_next_module()
    else Need module unloading
        Trap->>Loader: unload_modules()
        Loader-->>Trap: Return to continue
    else No more work
        Trap->>Loader: os.stop()
    end
```

Sources: [qiling/loader/pe_uefi.py:227-256](), [qiling/loader/pe_uefi.py:257-266](), [qiling/loader/pe_uefi.py:414-448]()

### End-of-Execution Management

Qiling uses a clever mechanism to regain control after a module finishes execution. It:

1. Allocates a special memory address (`end_of_execution_ptr`)
2. Sets up a hook at this address
3. Uses this address as the return address when calling the module's entry point

When the module's entry point returns, execution jumps to this address, triggering the hook which:
- Processes post-execution notifications
- Executes protocol notifications if any
- Executes the next module or unloads modules if needed
- Stops execution if all work is complete

Sources: [qiling/loader/pe_uefi.py:414-448]()

## Memory Layout and Configuration

The memory layout for UEFI modules is defined in the UEFI profile (`uefi.ql`):

```
[DXE]
heap_address   = 0x04000000
heap_size      = 0x01000000
stack_address  = 0x05000000
stack_size     = 0x00080000
image_address  = 0x00100000

[SMM]
smram_base     = 0x70000000
smram_size     = 0x08000000
heap_address   = 0x77000000
heap_size      = 0x00800000
stack_address  = 0x77ff0000
stack_size     = 0x00010000
image_address  = 0x70100000
```

This configuration establishes:
- Separate memory regions for DXE and SMM
- Starting addresses for module loading
- Stack and heap sizes and locations

Sources: [qiling/profiles/uefi.ql:1-17]()

## Key Operations in UEFI Module Loading

### Loaded Image Protocol Installation

Every loaded module has a Loaded Image Protocol installed, which provides metadata about the image:

```python
def install_loaded_image_protocol(self, image_base: int, image_size: int):
    fields = {
        'gST'        : self.gST,
        'image_base' : image_base,
        'image_size' : image_size
    }

    descriptor = EfiLoadedImageProtocol.make_descriptor(fields)
    self.context.install_protocol(descriptor, image_base)
    
    self.context.loaded_image_protocol_modules.append(image_base)
```

Sources: [qiling/loader/pe_uefi.py:66-76]()

### Module Unloading

When unloading modules, Qiling calls their unload callbacks if set:

```python
def unload_modules(self, context: UefiContext) -> bool:
    for handle in context.loaded_image_protocol_modules:
        struct_addr = context.protocols[handle][self.loaded_image_protocol_guid]
        loaded_image_protocol = EfiLoadedImageProtocol.EFI_LOADED_IMAGE_PROTOCOL.load_from(self.ql.mem, struct_addr)
        
        unload_ptr = loaded_image_protocol.Unload.value
        
        if unload_ptr != 0:
            self.ql.log.info(f'Unloading module {handle:#x}, calling {unload_ptr:#x}')
            
            self.ql.os.fcall.call_native(unload_ptr, ((POINTER, handle),), context.end_of_execution_ptr)
            context.loaded_image_protocol_modules.remove(handle)
            
            return True
            
    return False
```

Sources: [qiling/loader/pe_uefi.py:202-225]()

## Integration with Qiling OS Layer

The UEFI module loading system integrates with the Qiling OS layer through the `QlOsUefi` class, which:
- Manages the active heap
- Provides callbacks for module execution events
- Handles error reporting and debugging

```mermaid
graph TD
    subgraph "Qiling Framework"
        QlCore["Qiling Core"] --> QlOs["QlOs"]
        QlOs --> QlOsUefi["QlOsUefi"]
        QlCore --> QlLoader["QlLoader"]
        QlLoader --> QlLoaderPE_UEFI["QlLoaderPE_UEFI"]
        
        QlOsUefi <-->|"Interaction"| QlLoaderPE_UEFI
    end
    
    subgraph "OS-Specific Components"
        QlOsUefi --> heap["Active Heap"]
        QlOsUefi --> callbacks["Module Callbacks"]
        QlOsUefi --> fcall["Function Call System"]
    end
    
    subgraph "UEFI Environment"
        QlLoaderPE_UEFI --> DXE["DXE Context"]
        QlLoaderPE_UEFI --> SMM["SMM Context"]
        QlLoaderPE_UEFI --> modules["Module Queue"]
        QlLoaderPE_UEFI --> protocols["Protocol System"]
    end
```

Sources: [qiling/os/uefi/uefi.py:22-224]()

## Summary

The UEFI Module Loading system in Qiling provides a comprehensive framework for loading and emulating UEFI modules. Key features include:

1. Support for both DXE and SMM execution environments
2. Proper PE file parsing and memory mapping
3. Managed module lifecycle (loading, execution, unloading)
4. End-of-execution hooks for flow control
5. Protocol installation and management

This system enables researchers to analyze UEFI firmware components in an isolated, controlled environment without requiring real hardware, facilitating security research and firmware analysis.

---

# Page: OS Emulation

# OS Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiling/loader/elf.py](qiling/loader/elf.py)
- [qiling/loader/loader.py](qiling/loader/loader.py)
- [qiling/loader/macho.py](qiling/loader/macho.py)
- [qiling/loader/pe.py](qiling/loader/pe.py)
- [qiling/os/freebsd/freebsd.py](qiling/os/freebsd/freebsd.py)
- [qiling/os/linux/linux.py](qiling/os/linux/linux.py)
- [qiling/os/macos/macos.py](qiling/os/macos/macos.py)
- [qiling/os/macos/syscall.py](qiling/os/macos/syscall.py)
- [qiling/os/os.py](qiling/os/os.py)
- [qiling/os/posix/posix.py](qiling/os/posix/posix.py)
- [qiling/os/utils.py](qiling/os/utils.py)
- [qiling/os/windows/const.py](qiling/os/windows/const.py)
- [qiling/os/windows/dlls/advapi32.py](qiling/os/windows/dlls/advapi32.py)
- [qiling/os/windows/dlls/kernel32/fileapi.py](qiling/os/windows/dlls/kernel32/fileapi.py)
- [qiling/os/windows/dlls/kernel32/libloaderapi.py](qiling/os/windows/dlls/kernel32/libloaderapi.py)
- [qiling/os/windows/dlls/kernel32/memoryapi.py](qiling/os/windows/dlls/kernel32/memoryapi.py)
- [qiling/os/windows/dlls/kernel32/processenv.py](qiling/os/windows/dlls/kernel32/processenv.py)
- [qiling/os/windows/dlls/kernel32/sysinfoapi.py](qiling/os/windows/dlls/kernel32/sysinfoapi.py)
- [qiling/os/windows/dlls/kernel32/tlhelp32.py](qiling/os/windows/dlls/kernel32/tlhelp32.py)
- [qiling/os/windows/dlls/kernel32/winbase.py](qiling/os/windows/dlls/kernel32/winbase.py)
- [qiling/os/windows/dlls/kernel32/winnls.py](qiling/os/windows/dlls/kernel32/winnls.py)
- [qiling/os/windows/dlls/kernel32/winnt.py](qiling/os/windows/dlls/kernel32/winnt.py)
- [qiling/os/windows/dlls/msvcrt.py](qiling/os/windows/dlls/msvcrt.py)
- [qiling/os/windows/dlls/ntdll.py](qiling/os/windows/dlls/ntdll.py)
- [qiling/os/windows/dlls/ntoskrnl.py](qiling/os/windows/dlls/ntoskrnl.py)
- [qiling/os/windows/dlls/shell32.py](qiling/os/windows/dlls/shell32.py)
- [qiling/os/windows/dlls/user32.py](qiling/os/windows/dlls/user32.py)
- [qiling/os/windows/dlls/wsock32.py](qiling/os/windows/dlls/wsock32.py)
- [qiling/os/windows/fncc.py](qiling/os/windows/fncc.py)
- [qiling/os/windows/registry.py](qiling/os/windows/registry.py)
- [qiling/os/windows/structs.py](qiling/os/windows/structs.py)
- [qiling/os/windows/utils.py](qiling/os/windows/utils.py)
- [qiling/os/windows/windows.py](qiling/os/windows/windows.py)

</details>



OS Emulation is a core component of the Qiling Framework that provides a virtual operating system environment for emulated binaries. It handles system calls, file operations, API emulation, and other operating system services that allow binaries to execute as if they were running on their native operating system. This page explains how OS emulation is implemented across different supported operating systems within the Qiling Framework.

For information about specific architectures, see [Supported Architectures](#3).

## OS Emulation Architecture

The OS emulation system is built around a hierarchy of classes that provide specialized support for different operating systems while sharing common functionality through inheritance.

```mermaid
classDiagram
    class "QlOs" {
        +run()
        +stop()
        +call()
        +set_api()
        +resolve_fcall_params()
        +utils: QlOsUtils
        +path: QlOsPath
        +fs_mapper: QlFsMapper
    }
    
    class "QlOsPosix" {
        +type = QL_OS.POSIX
        +syscall_abi: QlSyscallABI
        +set_syscall()
        +load_syscall()
        +fd: QlFileDes
    }
    
    class "QlOsLinux" {
        +type = QL_OS.LINUX
        +setup_procfs()
        +futexm: QlLinuxFutexManagement
    }
    
    class "QlOsMacos" {
        +type = QL_OS.MACOS
        +ev_manager: QlMacOSEvManager
        +policy_manager: QlMacOSPolicy
    }
    
    class "QlOsFreebsd" {
        +type = QL_OS.FREEBSD
    }
    
    class "QlOsWindows" {
        +type = QL_OS.WINDOWS
        +handle_manager: HandleManager
        +registry_manager: RegistryManager
        +hook_winapi()
    }
    
    QlOs <|-- QlOsPosix
    QlOsPosix <|-- QlOsLinux
    QlOsPosix <|-- QlOsMacos
    QlOsPosix <|-- QlOsFreebsd
    QlOs <|-- QlOsWindows
```

Sources:
- [qiling/os/os.py:24-280]()
- [qiling/os/posix/posix.py:48-266]()
- [qiling/os/linux/linux.py:26-193]()
- [qiling/os/windows/windows.py:33-222]()
- [qiling/os/macos/macos.py:24-193]()
- [qiling/os/freebsd/freebsd.py:16-42]()

## Base OS Implementation

The `QlOs` class provides foundational OS functionality that is common across all supported operating systems:

```mermaid
graph TD
    subgraph "QlOs Core Components"
        A["QlOs"] --> B["stdin/stdout/stderr\nstream management"]
        A --> C["Function call resolution"]
        A --> D["OS API hooking"]
        A --> E["Virtual filesystem mapping"]
        A --> F["Parameter resolving"]
        A --> G["Function call handling"]
    end
```

The base OS class initializes essential components:

- Standard I/O streams
- Function call mechanism
- File system mapping
- Parameter resolvers for API calls
- Utilities for OS operations

Sources:
- [qiling/os/os.py:24-146]()
- [qiling/os/os.py:160-222]()

## OS-Specific Implementations

### POSIX-Based Operating Systems

POSIX-based operating systems (Linux, macOS, FreeBSD) share common syscall handling mechanisms through the `QlOsPosix` class:

```mermaid
classDiagram
    class "QlOsPosix" {
        +syscall_abi: QlSyscallABI
        +load_syscall()
        +set_syscall()
        +fd: QlFileDes
        +pid: int
        +uid/gid/euid/egid: int
    }
    
    class "QlFileDes" {
        +__getitem__(idx)
        +__setitem__(idx, val)
        +save()/restore()
    }
    
    class "Syscall Handling" {
        +syscall_mapper
        +posix_syscall_hooks
    }
    
    QlOsPosix --> QlFileDes : uses
    QlOsPosix --> "Syscall Handling" : implements
```

Key features of POSIX emulation:

- File descriptor management
- Syscall dispatch table
- User/group ID emulation
- Process environment variables
- POSIX error handling

Sources:
- [qiling/os/posix/posix.py:48-266]()
- [qiling/os/posix/posix.py:166-254]()

#### Linux Specifics

Linux OS emulation builds on the POSIX base with Linux-specific features:

- Architecture-specific syscall handling
- Thread management
- Procfs virtual filesystem implementation
- Advanced Linux-specific APIs

Sources:
- [qiling/os/linux/linux.py:26-193]()

#### macOS Specifics

macOS OS emulation extends the POSIX base with:

- Mach-O binary support
- Event management system
- Policy management
- Kernel extension (kext) support

Sources:
- [qiling/os/macos/macos.py:24-193]()
- [qiling/loader/macho.py:17-35]()

### Windows OS Emulation

Windows OS emulation is significantly different from POSIX systems:

```mermaid
graph TD
    subgraph "QlOsWindows Components"
        A["QlOsWindows"] --> B["Handle Manager"]
        A --> C["Registry Manager"]
        A --> D["Thread Manager"]
        A --> E["Windows API Hooking"]
        A --> F["DLL Loading"]
        A --> G["PE Binary Support"]
        A --> H["Clipboard"]
    end
```

Key features of Windows emulation:

- Windows API hooking
- DLL loading and function resolution
- Registry emulation
- Handle management
- Thread and process management
- Structured exception handling

Sources:
- [qiling/os/windows/windows.py:33-222]()
- [qiling/os/windows/structs.py:16-545]()
- [qiling/loader/pe.py:68-393]()

## Syscall Handling

A core function of OS emulation is syscall handling, which translates system calls from the emulated binary to the host system or emulates them directly.

### POSIX Syscall Handling

POSIX syscalls are handled through a mapping mechanism:

```mermaid
sequenceDiagram
    participant Binary as "Emulated Binary"
    participant Arch as "Architecture Layer"
    participant Syscall as "Syscall ABI"
    participant Handler as "Syscall Handler"
    participant OS as "OS Implementation"
    
    Binary->>Arch: Execute syscall instruction
    Arch->>Syscall: Trigger syscall hook
    Syscall->>Syscall: Extract syscall ID
    Syscall->>Handler: Map ID to handler function
    Handler->>OS: Execute syscall implementation
    OS->>Handler: Return result
    Handler->>Syscall: Set return value
    Syscall->>Binary: Continue execution
```

Key components:

1. **Syscall ABI**: Extracts syscall number and parameters
2. **Syscall Mapper**: Maps syscall numbers to handler functions
3. **Syscall Hooks**: Allow intercepting syscalls before/after execution
4. **Handler Functions**: Implement the actual syscall functionality

Sources:
- [qiling/os/posix/posix.py:166-254]()
- [qiling/os/linux/linux.py:137-193]()

### Windows API Handling

Windows API calls are handled through a different mechanism:

```mermaid
sequenceDiagram
    participant Binary as "Emulated Binary"
    participant Loader as "PE Loader"
    participant Hook as "API Hook"
    participant DLL as "DLL Implementation"
    participant OS as "QlOsWindows"
    
    Binary->>Loader: Call imported API
    Loader->>Hook: Trigger API hook
    Hook->>DLL: Find API implementation
    DLL->>OS: Execute API function
    OS->>DLL: Return result
    DLL->>Hook: Set return value
    Hook->>Binary: Continue execution
```

Key components:

1. **Import Tables**: Track imported functions
2. **API Hooks**: Intercept API calls
3. **DLL Implementations**: Provide API functionality
4. **Function Call Convention**: Handle parameter passing

Sources:
- [qiling/os/windows/windows.py:172-197]()
- [qiling/os/windows/dlls/kernel32/fileapi.py:214-326]()
- [qiling/os/windows/fncc.py:17-30]()

## File System Emulation

The file system emulation component provides a virtual filesystem that maps between the host system and the emulated environment.

```mermaid
classDiagram
    class "QlOs" {
        +path: QlOsPath
        +fs_mapper: QlFsMapper
    }
    
    class "QlOsPath" {
        +virtual_to_host_path()
        +host_to_virtual_path()
        +transform_to_real_path()
        +is_safe_host_path()
    }
    
    class "QlFsMapper" {
        +open()
        +create_empty_file()
        +file_exists()
        +has_mapping()
        +add_mapping()
    }
    
    QlOs --> QlOsPath : uses
    QlOs --> QlFsMapper : uses
```

Files can be:
- Real files on the host system
- Virtual files only existing in the emulated environment
- Hybrid files with custom handlers

Sources:
- [qiling/os/os.py:45-52]()
- [qiling/os/windows/dlls/kernel32/fileapi.py:214-326]()

## API Hooking and Emulation

One of the most important aspects of OS emulation is API hooking, which allows the framework to intercept and handle API calls.

### Windows API Emulation

Windows API functions are implemented across various DLL modules:

- **kernel32.dll**: Core Windows functionality
- **advapi32.dll**: Advanced API functions
- **user32.dll**: User interface functions
- **ntdll.dll**: Native API functions
- **shell32.dll**: Shell functions

Each DLL module implements a set of API functions that can be called by the emulated binary.

Sources:
- [qiling/os/windows/dlls/kernel32/fileapi.py:214-326]()
- [qiling/os/windows/dlls/kernel32/winbase.py:17-108]()
- [qiling/os/windows/dlls/kernel32/libloaderapi.py:15-51]()
- [qiling/os/windows/dlls/ntdll.py:21-164]()
- [qiling/os/windows/dlls/user32.py:13-80]()

### POSIX API Emulation

POSIX systems implement syscalls directly instead of using API hooking:

```mermaid
flowchart TD
    A["Syscall Instruction"] --> B["Syscall Handler"]
    B --> C{"Syscall Type"}
    C -->|File Operation| D["File Handlers"]
    C -->|Process Control| E["Process Handlers"]
    C -->|Memory Management| F["Memory Handlers"]
    C -->|Network| G["Network Handlers"]
```

Sources:
- [qiling/os/posix/posix.py:166-254]()
- [qiling/os/linux/linux.py:137-193]()

## OS-Specific Features

Each OS implementation provides unique features specific to that operating system.

### Windows Features

- **Registry Emulation**: Emulates the Windows registry
- **Handle Management**: Manages Windows handles for resources
- **DLL Loading**: Loads and manages DLLs
- **Windows Structures**: Implements Windows-specific data structures

Sources:
- [qiling/os/windows/registry.py:27-265]()
- [qiling/os/windows/structs.py:16-545]()
- [qiling/os/windows/dlls/kernel32/libloaderapi.py:15-51]()

### Linux Features

- **Procfs Emulation**: Emulates the /proc filesystem
- **Linux Syscalls**: Implements Linux-specific syscalls
- **Thread Management**: Handles Linux threading

Sources:
- [qiling/os/linux/linux.py:123-135]()
- [qiling/loader/elf.py:68-209]()

### macOS Features

- **Mach Ports**: Implements Mach port mechanism
- **Kernel Extensions**: Supports loading kernel extensions
- **macOS Event Management**: Handles macOS-specific events

Sources:
- [qiling/os/macos/macos.py:24-193]()
- [qiling/loader/macho.py:17-35]()

## Integration with Loaders

OS emulation works closely with binary loaders to create a complete execution environment.

```mermaid
flowchart TD
    A["Binary File"] --> B["Loader"]
    B --> C["Parse Binary Format"]
    C --> D["Allocate Memory"]
    D --> E["Load Segments/Sections"]
    E --> F["Resolve Imports"]
    F --> G["Prepare OS Environment"]
    G --> H["Begin Execution"]
    
    subgraph "OS Emulation"
        G
        H
        I["Handle Syscalls"]
        J["Provide OS Services"]
    end
    
    H --> I
    I --> J
    J --> H
```

Each OS works with specific loader types:

- **Windows**: PE loader
- **Linux**: ELF loader
- **macOS**: Mach-O loader

Sources:
- [qiling/loader/elf.py:68-209]()
- [qiling/loader/pe.py:68-393]()
- [qiling/loader/macho.py:17-35]()
- [qiling/loader/loader.py:21-41]()

## System Call Tables

Different operating systems use different system call tables:

| OS Type | Syscall Implementation | Base File |
|---------|------------------------|-----------|
| Linux   | Linux syscall table    | qiling/os/linux/linux.py |
| Windows | Windows API table      | qiling/os/windows/windows.py |
| macOS   | macOS syscall table    | qiling/os/macos/macos.py |
| FreeBSD | FreeBSD syscall table  | qiling/os/freebsd/freebsd.py |

Each operating system maps syscall numbers to implementation functions that provide the actual functionality.

Sources:
- [qiling/os/posix/posix.py:166-254]()
- [qiling/os/windows/windows.py:172-197]()

## Cross-OS Compatibility

Qiling's OS emulation layer is designed to provide cross-platform compatibility:

```mermaid
graph TD
    subgraph "Cross-OS Compatibility"
        A["Binary for OS A"] --> B["Qiling Framework"]
        C["Binary for OS B"] --> B
        D["Binary for OS C"] --> B
        B --> E["OS A Emulation"]
        B --> F["OS B Emulation"]
        B --> G["OS C Emulation"]
        E --> H["Host System"]
        F --> H
        G --> H
    end
```

This allows binaries from different operating systems to be executed on a single host system, enabling cross-platform analysis and testing.

Sources:
- [qiling/os/os.py:24-280]()
- [qiling/os/posix/posix.py:48-266]()
- [qiling/os/windows/windows.py:33-222]()

## Conclusion

The OS Emulation system in Qiling Framework provides a flexible and powerful mechanism for emulating different operating systems. By implementing syscalls, API functions, and OS-specific features, it creates a complete virtual environment for executing binary files across different architectures and platforms.

Sources:
- [qiling/os/os.py:24-280]()
- [qiling/os/posix/posix.py:48-266]()
- [qiling/os/linux/linux.py:26-193]()
- [qiling/os/windows/windows.py:33-222]()
- [qiling/os/macos/macos.py:24-193]()
- [qiling/os/freebsd/freebsd.py:16-42]()

---

# Page: Windows Emulation

# Windows Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiling/os/utils.py](qiling/os/utils.py)
- [qiling/os/windows/clipboard.py](qiling/os/windows/clipboard.py)
- [qiling/os/windows/const.py](qiling/os/windows/const.py)
- [qiling/os/windows/dlls/advapi32.py](qiling/os/windows/dlls/advapi32.py)
- [qiling/os/windows/dlls/kernel32/fileapi.py](qiling/os/windows/dlls/kernel32/fileapi.py)
- [qiling/os/windows/dlls/kernel32/handleapi.py](qiling/os/windows/dlls/kernel32/handleapi.py)
- [qiling/os/windows/dlls/kernel32/memoryapi.py](qiling/os/windows/dlls/kernel32/memoryapi.py)
- [qiling/os/windows/dlls/kernel32/processthreadsapi.py](qiling/os/windows/dlls/kernel32/processthreadsapi.py)
- [qiling/os/windows/dlls/kernel32/synchapi.py](qiling/os/windows/dlls/kernel32/synchapi.py)
- [qiling/os/windows/dlls/kernel32/sysinfoapi.py](qiling/os/windows/dlls/kernel32/sysinfoapi.py)
- [qiling/os/windows/dlls/kernel32/tlhelp32.py](qiling/os/windows/dlls/kernel32/tlhelp32.py)
- [qiling/os/windows/dlls/kernel32/winbase.py](qiling/os/windows/dlls/kernel32/winbase.py)
- [qiling/os/windows/dlls/kernel32/winnls.py](qiling/os/windows/dlls/kernel32/winnls.py)
- [qiling/os/windows/dlls/msvcrt.py](qiling/os/windows/dlls/msvcrt.py)
- [qiling/os/windows/dlls/ntdll.py](qiling/os/windows/dlls/ntdll.py)
- [qiling/os/windows/dlls/ntoskrnl.py](qiling/os/windows/dlls/ntoskrnl.py)
- [qiling/os/windows/dlls/shell32.py](qiling/os/windows/dlls/shell32.py)
- [qiling/os/windows/dlls/user32.py](qiling/os/windows/dlls/user32.py)
- [qiling/os/windows/dlls/wsock32.py](qiling/os/windows/dlls/wsock32.py)
- [qiling/os/windows/fncc.py](qiling/os/windows/fncc.py)
- [qiling/os/windows/handle.py](qiling/os/windows/handle.py)
- [qiling/os/windows/registry.py](qiling/os/windows/registry.py)
- [qiling/os/windows/structs.py](qiling/os/windows/structs.py)
- [qiling/os/windows/thread.py](qiling/os/windows/thread.py)
- [qiling/os/windows/utils.py](qiling/os/windows/utils.py)

</details>



This page documents the Windows emulation subsystem of the Qiling Framework, which provides comprehensive emulation of Windows operating system functionality. The Windows emulation layer allows the framework to execute Windows binaries by simulating the Windows API, registry, file system, threading mechanisms, and other OS-specific behaviors.

For information about UEFI emulation, see [UEFI System Services](#5.3). For information about POSIX-based systems like Linux, see [POSIX Syscalls and File Handling](#5.2).

## Architecture Overview

The Windows emulation subsystem fits into the larger Qiling Framework as a specialized implementation within the OS Layer. It provides all the necessary components to create a simulated Windows environment that can execute Windows binaries.

### Windows Emulation Architecture Diagram

```mermaid
graph TD
    subgraph "Windows Emulation Layer"
        WinOS["Windows OS Layer"]
        WinOS --> APIHooks["API Hooking"]
        WinOS --> DLLs["DLL Emulation"]
        WinOS --> RegEmulation["Registry Emulation"]
        WinOS --> HandleMgmt["Handle Management"]
        WinOS --> ThreadMgmt["Thread Management"]
        WinOS --> FSEmulation["File System"]
        WinOS --> Clipboard["Clipboard"]
        WinOS --> WinStructs["Windows Structures"]

        APIHooks --> FNCC["Calling Conventions\n(STDCALL, CDECL, MS64)"]
        
        DLLs --> Kernel32["kernel32.dll"]
        DLLs --> Ntdll["ntdll.dll"]
        DLLs --> User32["user32.dll"]
        DLLs --> Advapi32["advapi32.dll"]
        DLLs --> MSVCRT["msvcrt.dll"]
        DLLs --> Shell32["shell32.dll"]
        DLLs --> Wsock32["wsock32.dll"]
        
        Kernel32 --> FileAPI["File API"]
        Kernel32 --> ProcessAPI["Process API"]
        Kernel32 --> SyncAPI["Synchronization API"]
        Kernel32 --> SysInfoAPI["System Info API"]
        
        RegEmulation --> RegConfig["Registry Config"]
        RegEmulation --> RegHive["Registry Hive"]
        
        HandleMgmt --> HandleMgr["Handle Manager"]
        
        ThreadMgmt --> ThreadClass["QlWindowsThread"]
        ThreadMgmt --> TLS["Thread Local Storage"]
    end
```

Sources: 
- [qiling/os/windows/utils.py]()
- [qiling/os/windows/structs.py]()
- [qiling/os/windows/fncc.py]()
- [qiling/os/windows/handle.py]()
- [qiling/os/windows/registry.py]()
- [qiling/os/windows/thread.py]()
- [qiling/os/windows/clipboard.py]()

## Windows API Emulation

The Windows emulation subsystem implements many Windows API functions by intercepting calls to DLL functions and providing equivalent functionality. This is accomplished through a hook system that maps Windows API functions to Python implementations.

### API Hooking Mechanism

```mermaid
sequenceDiagram
    participant App as "Emulated Windows App"
    participant Hook as "API Hook System"
    participant Impl as "Python Implementation"
    participant OS as "Underlying OS"
    
    App->>Hook: Call Windows API function
    Hook->>Hook: Intercept via winsdkapi decorator
    Hook->>Hook: Parse parameters
    Hook->>Impl: Call Python implementation
    Impl->>OS: Translate to host OS operations
    OS->>Impl: Return results
    Impl->>Hook: Process and format results
    Hook->>App: Return to emulated application
```

Sources:
- [qiling/os/windows/fncc.py:17-30]()

The hooking mechanism is primarily implemented through the `winsdkapi` decorator, which handles parameter parsing and calling convention selection:

```python
def winsdkapi(cc: int, params: Mapping[str, Any] = {}, passthru: bool = False):
    def decorator(func):
        @wraps(func)
        def wrapper(ql: Qiling, pc: int, api_name: str):
            ql.os.fcall = ql.os.fcall_select(cc)
            # ...
            return ql.os.call(pc, func, params, onenter, onexit, passthru=passthru)
        return wrapper
    return decorator
```

The supported calling conventions are:
- `STDCALL` - Standard calling convention used by most Windows API functions
- `CDECL` - Used by C runtime functions
- `MS64` - Microsoft x64 calling convention

Sources:
- [qiling/os/windows/fncc.py:13-14]()

## DLL Implementation

The Windows emulation layer implements many common Windows DLLs by providing Python implementations of their exported functions. Each DLL is implemented as a collection of hook functions that simulate the behavior of the real DLL functions.

### Key DLLs and Their Functions

| DLL | Purpose | Key Functions |
|-----|---------|--------------|
| kernel32.dll | Core Windows functionality | File operations, process/thread management, memory management |
| ntdll.dll | NT kernel interface | Low-level system calls, process information |
| user32.dll | User interface | Window management, messaging, clipboard |
| advapi32.dll | Advanced API | Registry functions, security functions |
| msvcrt.dll | C Runtime | Memory allocation, string operations, I/O functions |
| shell32.dll | Shell functionality | File associations, shell operations |
| wsock32.dll | Windows Sockets | Network operations |

Sources:
- [qiling/os/windows/dlls/kernel32/fileapi.py]()
- [qiling/os/windows/dlls/kernel32/processthreadsapi.py]()
- [qiling/os/windows/dlls/ntdll.py]()
- [qiling/os/windows/dlls/user32.py]()
- [qiling/os/windows/dlls/advapi32.py]()
- [qiling/os/windows/dlls/msvcrt.py]()
- [qiling/os/windows/dlls/shell32.py]()
- [qiling/os/windows/dlls/wsock32.py]()

### Example: File Operation Implementation

File operations in Windows are implemented in the `kernel32.dll` module. For example, the `ReadFile` function is implemented as follows:

```python
@winsdkapi(cc=STDCALL, params={
    'hFile'                : HANDLE,
    'lpBuffer'             : LPVOID,
    'nNumberOfBytesToRead' : DWORD,
    'lpNumberOfBytesRead'  : LPDWORD,
    'lpOverlapped'         : LPOVERLAPPED
})
def hook_ReadFile(ql: Qiling, address: int, params):
    # Extract parameters
    hFile = params["hFile"]
    lpBuffer = params["lpBuffer"]
    nNumberOfBytesToRead = params["nNumberOfBytesToRead"]
    lpNumberOfBytesRead = params["lpNumberOfBytesRead"]

    # Get the file handle
    handle = ql.os.handle_manager.get(hFile)
    
    # Handle error case
    if handle is None:
        ql.os.last_error = ERROR_INVALID_HANDLE
        return 0

    # Read data from the file
    data = handle.obj.read(nNumberOfBytesToRead)
    
    # Write data to the buffer and update bytes read
    ql.mem.write(lpBuffer, data)
    ql.mem.write_ptr(lpNumberOfBytesRead, len(data), 4)
    
    return 1
```

Sources:
- [qiling/os/windows/dlls/kernel32/fileapi.py:152-176]()

## Registry Emulation

The Windows Registry is a hierarchical database used to store configuration settings and options for the operating system. Qiling implements a simulated Windows registry that can read from both configuration files and Windows registry hive files.

### Registry Implementation Diagram

```mermaid
graph TD
    RegMgr["RegistryManager"] --> RegConf["RegConf\n(JSON Registry)"]
    RegMgr --> RegHive["RegHive\n(Windows Registry Hive)"]
    
    RegMgr --> Operations["Registry Operations"]
    Operations --> Create["create()"]
    Operations --> Read["read()"]
    Operations --> Write["write()"]
    Operations --> Delete["delete()"]
    Operations --> Exists["exists()"]
    
    RegConf --> ConfigFile["JSON Configuration File"]
    RegHive --> HiveFiles["Windows Registry Hive Files"]
    HiveFiles --> HKLM["HKEY_LOCAL_MACHINE"]
    HiveFiles --> HKCU["HKEY_CURRENT_USER"]
    
    HKLM --> Security["SECURITY"]
    HKLM --> Sam["SAM"]
    HKLM --> Software["SOFTWARE"]
    HKLM --> System["SYSTEM"]
    HKLM --> Hardware["HARDWARE"]
```

Sources:
- [qiling/os/windows/registry.py:164-318]()

The Registry Manager has two sources for registry data:
1. **JSON Configuration**: A JSON file that can be modified to customize registry values
2. **Windows Registry Hive**: Actual Windows registry hive files that can be read for realistic emulation

Registry operations are implemented in the `RegistryManager` class, which provides functions to create, read, write, and delete registry keys and values.

### API Implementation:

Registry operations are exposed to the emulated Windows applications through the `advapi32.dll` module, which implements functions like:

- `RegOpenKeyEx`: Opens a registry key
- `RegQueryValueEx`: Reads a registry value
- `RegSetValueEx`: Writes a registry value
- `RegCreateKey`: Creates a registry key
- `RegDeleteKey`: Deletes a registry key

Sources:
- [qiling/os/windows/dlls/advapi32.py:14-194]()

## Handle Management

Windows uses handles as abstract references to resources such as files, registry keys, and synchronization objects. Qiling implements a handle management system to track and manage these handles.

### Handle System Diagram

```mermaid
graph TD
    HM["HandleManager"] --> Handle1["Handle\n(file)"]
    HM --> Handle2["Handle\n(registry key)"]
    HM --> Handle3["Handle\n(thread)"]
    HM --> Handle4["Handle\n(mutex)"]
    HM --> StdHandles["Standard Handles\n(stdin, stdout, stderr)"]
    HM --> RegHandles["Registry Hives\n(HKLM, HKCU, etc.)"]
    
    Handle1 --> Id1["id"]
    Handle1 --> Obj1["obj (file object)"]
    Handle1 --> Name1["name"]
    Handle1 --> Perm1["permissions"]
    
    Operations --> Append["append()"]
    Operations --> Get["get()"]
    Operations --> Delete["delete()"]
    Operations --> Search["search()"]
    HM --> Operations["Handle Operations"]
```

Sources:
- [qiling/os/windows/handle.py:11-27]()
- [qiling/os/windows/handle.py:29-69]()

The handle management system consists of:

1. **Handle Class**: Represents a Windows handle with properties:
   - `id`: A unique identifier for the handle
   - `obj`: The actual object referenced by the handle
   - `name`: An optional name for the handle
   - `permissions`: Access permissions for the handle

2. **HandleManager Class**: Manages a collection of handles and provides operations:
   - `append`: Adds a handle to the manager
   - `get`: Retrieves a handle by ID
   - `delete`: Removes a handle
   - `search`: Finds a handle by name or object

The handle manager is initialized with standard handles for stdin, stdout, stderr, and registry hives.

## Thread Management

Qiling implements a Windows threading model to support multi-threaded applications. This includes features like thread creation, termination, and thread local storage (TLS).

### Thread Implementation Diagram

```mermaid
graph TD
    TM["ThreadManager"] --> Thread1["QlWindowsThread #1"]
    TM --> Thread2["QlWindowsThread #2"]
    
    Thread1 --> ThreadProps["Thread Properties"]
    ThreadProps --> Id["id"]
    ThreadProps --> Status["status\n(READY, RUNNING, TERMINATED)"]
    ThreadProps --> WaitThreads["waitforthreads"]
    ThreadProps --> TLS["tls (Thread Local Storage)"]
    
    Thread1 --> ThreadOps["Thread Operations"]
    ThreadOps --> Create["create()"]
    ThreadOps --> Run["run()"]
    ThreadOps --> Suspend["suspend()"]
    ThreadOps --> Resume["resume()"]
    ThreadOps --> Stop["stop()"]
    ThreadOps --> Save["save()"]
    ThreadOps --> Restore["restore()"]
```

Sources:
- [qiling/os/windows/thread.py:16-21]()
- [qiling/os/windows/thread.py:21-35]()

The Windows threading system consists of:

1. **QlWindowsThread Class**: Represents a Windows thread with properties:
   - `id`: A unique identifier for the thread
   - `status`: The current state of the thread (READY, RUNNING, TERMINATED)
   - `waitforthreads`: Threads this thread is waiting for
   - `tls`: Thread local storage dictionary
   - `tls_index`: Counter for allocating TLS indices

2. **Thread Operations**:
   - `create`: Creates a new thread with a specified entry point
   - `run`: Starts thread execution
   - `suspend`: Suspends thread execution
   - `resume`: Resumes thread execution
   - `stop`: Terminates the thread
   - `save`/`restore`: Saves and restores thread state

Thread-related Windows API functions are implemented in the `kernel32.dll` module, including:
- `CreateThread`: Creates a new thread
- `ExitThread`: Terminates the current thread
- `TlsAlloc`: Allocates a TLS index
- `TlsFree`: Frees a TLS index
- `TlsGetValue`: Retrieves a value from TLS
- `TlsSetValue`: Stores a value in TLS

Sources:
- [qiling/os/windows/dlls/kernel32/processthreadsapi.py:71-259]()

## Windows Structures

Qiling implements various Windows data structures that are necessary for emulating Windows behavior. These structures include TEB (Thread Environment Block), PEB (Process Environment Block), and others.

### Key Windows Structures

```mermaid
graph TD
    WinStructs["Windows Structures"] --> TEB["Thread Environment Block\n(TEB)"]
    WinStructs --> PEB["Process Environment Block\n(PEB)"]
    WinStructs --> UNICODE_STRING["UNICODE_STRING"]
    WinStructs --> IO_STACK_LOCATION["IO_STACK_LOCATION"]
    WinStructs --> DRIVER_OBJECT["DRIVER_OBJECT"]
    WinStructs --> DEVICE_OBJECT["DEVICE_OBJECT"]
    WinStructs --> KUSER_SHARED_DATA["KUSER_SHARED_DATA"]
    
    TEB --> CurrentSEH["CurrentSEH"]
    TEB --> StackBase["StackBase"]
    TEB --> PebAddress["PebAddress"]
    TEB --> ThreadID["ThreadID"]
    
    PEB --> ImageBaseAddress["ImageBaseAddress"]
    PEB --> LdrAddress["LdrAddress"]
    PEB --> ProcessParameters["ProcessParameters"]
    PEB --> BeingDebugged["BeingDebugged"]
```

Sources:
- [qiling/os/windows/structs.py:18-51]()
- [qiling/os/windows/structs.py:54-116]()
- [qiling/os/windows/structs.py:119-135]()

The structures are implemented using Python's `ctypes` library, with special consideration for proper alignment and size. For example, the TEB structure is implemented as:

```python
def make_teb(archbits: int):
    """Generate a TEB structure class.
    """
    native_type = struct.get_native_type(archbits)
    Struct = struct.get_aligned_struct(archbits)

    class TEB(Struct):
        _fields_ = (
            ('CurrentSEH',             native_type),
            ('StackBase',              native_type),
            ('StackLimit',             native_type),
            # ...
            ('Win32ClientInfo',        ctypes.c_byte * 124),
            # ...
        )
    return TEB
```

These structures are used throughout the Windows emulation layer to represent and manipulate Windows-specific data.

## File System Emulation

The Windows file system emulation provides the ability to perform Windows-specific file operations, including file creation, reading, writing, and metadata operations.

### File Operations

Windows file operations are implemented in the `kernel32.dll` module through functions like:

- `CreateFile`: Creates or opens a file
- `ReadFile`: Reads data from a file
- `WriteFile`: Writes data to a file
- `FindFirstFile`/`FindNextFile`: Enumerates files in a directory
- `GetFileSize`: Retrieves the size of a file

The implementation handles Windows-specific details like file paths, access modes, and sharing modes.

Sources:
- [qiling/os/windows/dlls/kernel32/fileapi.py:39-105]()
- [qiling/os/windows/dlls/kernel32/fileapi.py:145-176]()
- [qiling/os/windows/dlls/kernel32/fileapi.py:178-211]()

### Example: File Creation Implementation

The `CreateFile` function is implemented as follows:

```python
def _CreateFile(ql: Qiling, address: int, params):
    s_lpFileName = params["lpFileName"]
    dwDesiredAccess = params["dwDesiredAccess"]
    dwCreationDisposition = params["dwCreationDisposition"]
    
    # Check access rights
    perm_write = dwDesiredAccess & (GENERIC_WRITE | FILE_WRITE_DATA)
    perm_read  = dwDesiredAccess & (GENERIC_READ | FILE_READ_DATA)
    
    # Handle file creation/opening based on disposition
    if (dwCreationDisposition == OPEN_EXISTING) and not file_exists:
        ql.os.last_error = ERROR_FILE_NOT_FOUND
        return INVALID_HANDLE_VALUE
    
    # Open the file with appropriate mode
    if perm_read and not perm_write:
        mode = "rb"
    elif perm_write and not perm_read:
        if truncate:
            mode = "wb"
        else:
            mode = "rb+"
    elif perm_read and perm_write:
        mode = "rb+"
    
    # Create file handle
    f = ql.os.fs_mapper.open(s_lpFileName, mode)
    new_handle = Handle(obj=f)
    ql.os.handle_manager.append(new_handle)
    
    return new_handle.id
```

Sources:
- [qiling/os/windows/dlls/kernel32/fileapi.py:214-325]()

## Clipboard Emulation

Qiling provides a simulated Windows clipboard that allows emulated applications to perform clipboard operations.

### Clipboard Implementation

The clipboard functionality is implemented in the `Clipboard` class, which provides methods for opening, closing, and manipulating clipboard data:

```python
class Clipboard:
    def __init__(self, os: 'QlOsWindows'):
        self.locked_by = NOT_LOCKED
        self.data = b"Default Clipboard Data"
        self.os = os
        self.formats = [CF_TEXT, CF_BITMAP, ...]

    def open(self, owner: int) -> bool:
        # Implementation...

    def close(self) -> bool:
        # Implementation...

    def set_data(self, format_id: int, data: int) -> int:
        # Implementation...

    def get_data(self, format_id: int) -> bytes:
        # Implementation...

    def format_available(self, format_id: int) -> bool:
        # Implementation...
```

Clipboard operations are exposed through the `user32.dll` module with functions like:
- `OpenClipboard`: Opens the clipboard
- `CloseClipboard`: Closes the clipboard
- `SetClipboardData`: Places data on the clipboard
- `GetClipboardData`: Retrieves data from the clipboard
- `IsClipboardFormatAvailable`: Checks if a specific format is available

Sources:
- [qiling/os/windows/clipboard.py:16-69]()
- [qiling/os/windows/dlls/user32.py:136-143]()
- [qiling/os/windows/dlls/user32.py:145-148]()
- [qiling/os/windows/dlls/user32.py:150-167]()
- [qiling/os/windows/dlls/user32.py:170-189]()
- [qiling/os/windows/dlls/user32.py:191-198]()

## Error Handling

Windows error codes are implemented as constants in the `const.py` file and are used throughout the Windows emulation layer to simulate Windows error behavior.

```python
ERROR_SUCCESS = 0x0
ERROR_INVALID_FUNCTION = 0x1
ERROR_FILE_NOT_FOUND = 0x2
ERROR_PATH_NOT_FOUND = 0x3
ERROR_ACCESS_DENIED = 0x5
ERROR_INVALID_HANDLE = 0x6
# ...
```

When an error occurs during API function emulation, the error code is stored in the `last_error` property of the Windows OS object, which can then be retrieved by the emulated application through functions like `GetLastError`.

Sources:
- [qiling/os/windows/const.py:8-28]()

## Conclusion

The Windows Emulation subsystem in Qiling provides a comprehensive environment for emulating Windows binaries. It implements key Windows components including the API, registry, file system, threading, and clipboard, allowing for accurate emulation of Windows behavior on any platform that Qiling supports.

While it doesn't implement the entire Windows API (which would be impractical), it provides enough functionality to run many Windows applications successfully. The modular design allows for easy extension to add support for additional Windows features as needed.

---

# Page: POSIX Syscalls and File Handling

# POSIX Syscalls and File Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hello_x86_linux_fake_urandom.py](examples/hello_x86_linux_fake_urandom.py)
- [examples/src/linux/Makefile](examples/src/linux/Makefile)
- [examples/src/linux/fetch_urandom.c](examples/src/linux/fetch_urandom.c)
- [examples/src/linux/sleep_hello.c](examples/src/linux/sleep_hello.c)
- [qiling/os/filestruct.py](qiling/os/filestruct.py)
- [qiling/os/memory.py](qiling/os/memory.py)
- [qiling/os/posix/const.py](qiling/os/posix/const.py)
- [qiling/os/posix/const_mapping.py](qiling/os/posix/const_mapping.py)
- [qiling/os/posix/filestruct.py](qiling/os/posix/filestruct.py)
- [qiling/os/posix/syscall/fcntl.py](qiling/os/posix/syscall/fcntl.py)
- [qiling/os/posix/syscall/mman.py](qiling/os/posix/syscall/mman.py)
- [qiling/os/posix/syscall/net.py](qiling/os/posix/syscall/net.py)
- [qiling/os/posix/syscall/random.py](qiling/os/posix/syscall/random.py)
- [qiling/os/posix/syscall/sendfile.py](qiling/os/posix/syscall/sendfile.py)
- [qiling/os/posix/syscall/socket.py](qiling/os/posix/syscall/socket.py)
- [qiling/os/posix/syscall/stat.py](qiling/os/posix/syscall/stat.py)
- [qiling/os/posix/syscall/unistd.py](qiling/os/posix/syscall/unistd.py)

</details>



This page documents how POSIX syscalls and file handling are implemented in the Qiling Framework. It covers the file abstraction layer, syscall implementation, memory mapping for files, and file system virtualization. For Windows-specific API emulation, see [Windows Emulation](#5.1).

## File Structures and Abstractions

Qiling provides a layered approach to file handling, with different classes representing various types of file objects the emulated system can interact with.

### Base File Classes

```mermaid
classDiagram
    class ql_file {
        +__path: string
        +__fd: int
        +__closed: bool
        +_is_map_shared: bool
        +_mapped_offset: int
        +close_on_exec: bool
        +open(path, flags, mode)
        +read(length)
        +write(data)
        +seek(offset, origin)
        +close()
        +dup()
    }
    
    class PersistentQlFile {
        +close() override
    }
    
    class ql_socket {
        +__fd: int
        +__socket: socket
        +open(domain, socktype, protocol)
        +connect(address)
        +bind(address)
        +listen(backlog)
        +accept()
        +recv(bufsize, flags)
        +send(data, flags)
    }
    
    class ql_pipe {
        +__fd: int
        +open()
        +read(length)
        +write(data)
        +close()
    }
    
    ql_file <|-- PersistentQlFile
```

The file abstraction hierarchy provides consistent interfaces for different file types:

- **`ql_file`**: Base class for regular files, wrapping a file descriptor and providing methods for standard file operations
- **`PersistentQlFile`**: Special variant that ignores close operations, used for system resources like stdout/stderr
- **`ql_socket`**: Socket-specific implementation for network operations  
- **`ql_pipe`**: Pipe implementation for inter-process communication

The base `ql_file` class includes additional attributes for memory mapping support:
- `_is_map_shared`: Indicates if changes should be written back to the file
- `_mapped_offset`: Offset within the file for the mapping
- `close_on_exec`: Flag to determine if file should be closed during exec syscalls

Sources: [qiling/os/filestruct.py:19-94](), [qiling/os/posix/filestruct.py:14-139](), [qiling/os/posix/filestruct.py:148-186]()

## File Descriptor Management

All file operations in POSIX systems use file descriptors, which are integer handles representing open files. Qiling manages file descriptors through an array of file objects:

```mermaid
flowchart LR
    subgraph FD["File Descriptor Table (ql.os.fd)"]
        fd0["fd[0] - stdin"]
        fd1["fd[1] - stdout"]
        fd2["fd[2] - stderr"] 
        fd3["fd[3] - regular file"]
        fd4["fd[4] - socket"]
        fd5["fd[5] - pipe"]
        fd6["fd[6] - null"]
    end
    
    subgraph Objects["File Objects"]
        stdin["PersistentQlFile"]
        stdout["PersistentQlFile"]
        stderr["PersistentQlFile"]
        file["ql_file"]
        sock["ql_socket"]
        pipe["ql_pipe"]
    end
    
    fd0 --> stdin
    fd1 --> stdout
    fd2 --> stderr
    fd3 --> file
    fd4 --> sock
    fd5 --> pipe
    fd6 --> null["null/unallocated"]
```

The framework provides a helper function to retrieve file objects from descriptors:

```python
def get_opened_fd(os: QlOsPosix, fd: int) -> Optional[IO]:
    if fd not in range(NR_OPEN):
        return None  # EBADF
    
    f = os.fd[fd]
    
    if f is None:
        return None  # EBADF
    
    return f
```

This function validates the descriptor and returns the corresponding file object or `None` if the descriptor is invalid.

Sources: [qiling/os/posix/syscall/unistd.py:158-170](), [qiling/os/posix/syscall/socket.py:164-183]()

## POSIX Syscall Implementation

### Syscall Flow

```mermaid
sequenceDiagram
    participant App as "Emulated Program"
    participant Qiling as "Qiling Engine"
    participant Handler as "Syscall Handler"
    participant FileObj as "File Object"
    participant HostOS as "Host OS"
    
    App->>Qiling: "Syscall instruction"
    Qiling->>Handler: "Dispatch to appropriate handler"
    
    alt "open syscall"
        Handler->>Handler: "Translate path & flags"
        Handler->>FileObj: "Create ql_file object"
        FileObj->>HostOS: "os.open()"
        HostOS-->>FileObj: "Return file descriptor"
        Handler->>Qiling: "Register file in fd table"
        Qiling->>App: "Return fd number"
    else "read syscall"
        Handler->>Handler: "Validate fd & buffer"
        Handler->>FileObj: "file.read(length)"
        FileObj->>HostOS: "os.read()"
        HostOS-->>FileObj: "Return data"
        FileObj-->>Handler: "Return data"
        Handler->>Qiling: "Write data to emulated memory"
        Qiling->>App: "Return bytes read"
    else "write syscall"
        Handler->>Handler: "Validate fd & buffer"
        Handler->>Qiling: "Read data from emulated memory"
        Qiling-->>Handler: "Return data buffer"
        Handler->>FileObj: "file.write(data)"
        FileObj->>HostOS: "os.write()"
        HostOS-->>FileObj: "Return bytes written"
        FileObj-->>Handler: "Return bytes written"
        Handler->>App: "Return bytes written"
    else "close syscall"
        Handler->>Handler: "Validate fd"
        Handler->>FileObj: "file.close()"
        FileObj->>HostOS: "os.close()"
        Handler->>Qiling: "Clear fd table entry"
        Qiling->>App: "Return success/error code"
    end
```

### Key File Syscall Implementations

#### Opening Files

The `open` syscall creates or opens files:

```python
def ql_syscall_open(ql: Qiling, filename: int, flags: int, mode: int):
    vpath = ql.os.utils.read_cstring(filename)
    absvpath = ql.os.path.virtual_abspath(vpath)
    
    regreturn = __do_open(ql, absvpath, flags, mode)
    
    ql.log.debug(f'open("{absvpath}", {flags:#x}, 0{mode:o}) = {regreturn}')
    
    return regreturn
```

The `__do_open` helper function:
1. Finds an available file descriptor
2. Translates emulated OS open flags to host OS open flags
3. Opens the file using the filesystem mapper
4. Returns the file descriptor or error code

Sources: [qiling/os/posix/syscall/fcntl.py:17-56]()

#### Reading from Files

```python
def ql_syscall_read(ql: Qiling, fd: int, buf: int, length: int):
    f = get_opened_fd(ql.os, fd)
    
    if f is None:
        return -EBADF
    
    if not ql.mem.is_mapped(buf, length):
        return -EFAULT
    
    # Read data and write to emulated memory
    data = f.read(length)
    ql.mem.write(buf, data)
    
    return len(data)
```

Sources: [qiling/os/posix/syscall/unistd.py:387-409]()

#### Writing to Files

```python
def ql_syscall_write(ql: Qiling, fd: int, buf: int, count: int):
    f = get_opened_fd(ql.os, fd)
    
    if f is None:
        return -EBADF
    
    # Read from emulated memory and write to file
    data = ql.mem.read(buf, count)
    f.write(data)
    
    return count
```

Sources: [qiling/os/posix/syscall/unistd.py:412-435]()

#### Seeking in Files

```python
def ql_syscall_lseek(ql: Qiling, fd: int, offset: int, origin: int):
    f = get_opened_fd(ql.os, fd)
    
    if f is None:
        return -EBADF
    
    # Perform seek operation
    return f.seek(offset, origin)
```

Sources: [qiling/os/posix/syscall/unistd.py:268-284]()

#### Closing Files

```python
def ql_syscall_close(ql: Qiling, fd: int):
    f = get_opened_fd(ql.os, fd)
    
    if f is None:
        return -EBADF
    
    f.close()
    ql.os.fd[fd] = None
    
    return 0
```

Sources: [qiling/os/posix/syscall/unistd.py:341-353]()

## Memory Mapping for Files

Memory mapping is a key feature that allows files to be mapped directly into process memory. The implementation in Qiling provides robust support for both anonymous and file-backed mappings.

### Memory Mapping Flow

```mermaid
flowchart TD
    Start["mmap syscall"] --> Boundaries["Determine mapping boundaries"]
    Boundaries --> CheckFixed{"Is MAP_FIXED set?"}
    CheckFixed -->|Yes| ValidateAddr["Check if address range is available"]
    CheckFixed -->|No| FindFree["Find free memory space"]
    ValidateAddr --> MapContent
    FindFree --> MapContent
    
    MapContent --> CheckAnon{"Is MAP_ANONYMOUS set?"}
    CheckAnon -->|Yes| MapZeros["Create empty mapping"]
    CheckAnon -->|No| GetFile["Get file from fd"]
    GetFile --> ReadContent["Read file content"]
    ReadContent --> MapFileData["Map file data to memory"]
    MapZeros --> SetProt["Set memory protection"]
    MapFileData --> SetProt
    SetProt --> RetAddr["Return mapped address"]
```

### Implementation Details

The `mmap` syscall in Qiling is implemented through several variants:

```python
def ql_syscall_mmap(ql: Qiling, addr: int, length: int, prot: int, flags: int, fd: int, pgoffset: int):
    return syscall_mmap_impl(ql, addr, length, prot, flags, fd, pgoffset, 1)
```

The core implementation in `syscall_mmap_impl` handles:

1. Flag interpretation for different platforms
2. Memory boundary determination
3. Memory availability checking
4. Content mapping (anonymous or file-backed)
5. Permission setting

For file-backed mappings, the file object stores metadata about the mapping:
```python
f._is_map_shared = bool(flags & mmap_flags.MAP_SHARED)
f._mapped_offset = pgoffset
```

This metadata is used during `munmap` to properly handle shared mappings by writing changes back to the file.

Sources: [qiling/os/posix/syscall/mman.py:76-228](), [qiling/os/memory.py:600-649]()

## Socket Operations

Qiling implements the full range of socket syscalls for network communication. The implementation handles the complexities of different socket domains, types, and platform-specific constants.

### Socket Syscall Architecture

```mermaid
flowchart LR
    subgraph Creation["Socket Creation"]
        socket["socket()"]
        socketpair["socketpair()"]
    end
    
    subgraph Connection["Connection Establishment"]
        bind["bind()"]
        connect["connect()"]
        listen["listen()"]
        accept["accept()"]
    end
    
    subgraph Transfer["Data Transfer"]
        send["send()"]
        recv["recv()"]
        sendto["sendto()"]
        recvfrom["recvfrom()"]
        sendmsg["sendmsg()"]
        recvmsg["recvmsg()"]
    end
    
    subgraph Control["Socket Control"]
        setsockopt["setsockopt()"]
        getsockopt["getsockopt()"]
        shutdown["shutdown()"]
    end
    
    Creation --> Connection
    Connection --> Transfer
    Connection --> Control
```

### Cross-Platform Socket Support

Socket constants (domain, type, level, option) vary across architectures and operating systems. Qiling uses mapping functions to translate between platform-specific constants:

```python
def socket_domain_mapping(value: int, archtype: QL_ARCH, ostype: QL_OS) -> str:
    socket_domain: Type[Enum] = {
        QL_ARCH.X86:   linux_x86_socket_domain,
        QL_ARCH.X8664: macos_x86_socket_domain if ostype is QL_OS.MACOS else linux_x86_socket_domain,
        QL_ARCH.ARM:   linux_arm_socket_domain,
        QL_ARCH.ARM64: linux_arm_socket_domain,
        QL_ARCH.MIPS:  linux_mips_socket_domain
    }[archtype]
    
    return socket_domain(value).name
```

This mapping system allows Qiling to correctly interpret socket constants across different platforms.

Sources: [qiling/os/posix/syscall/socket.py:186-204](), [qiling/os/posix/syscall/socket.py:305-373](), [qiling/os/posix/const_mapping.py:132-202]()

## File System Virtualization

Qiling provides powerful file system virtualization features that allow:

1. Mapping real host files to the emulated file system
2. Implementing virtual files and devices with custom behaviors
3. Redirecting file operations

The framework can intercept file operations through the filesystem mapper and provide custom implementations for specific paths.

### Custom File Handler Example

```python
from qiling import Qiling
from qiling.os.mapper import QlFsMappedObject

class Fake_urandom(QlFsMappedObject):
    def read(self, size):
        return b"\x01"  # Always return 0x01 for /dev/urandom
    
    def fstat(self):
        return -1
    
    def close(self):
        return 0

ql = Qiling(["binary_path"], "rootfs_path")
ql.add_fs_mapper("/dev/urandom", Fake_urandom())
ql.run()
```

This enables precise control over file system behavior in the emulated environment.

Sources: [examples/hello_x86_linux_fake_urandom.py:12-21]()

## Path Resolution and Directory Operations

Qiling implements a robust path resolution system that translates between virtual paths in the emulated environment and actual paths on the host system.

### Path Resolution Flow

In POSIX syscalls that accept paths (like `open`, `stat`, etc.), the following process occurs:

1. Read path string from emulated memory
2. Convert the path to an absolute virtual path
3. Map the virtual path to a host path or custom handler
4. Perform the operation on the host path or custom handler

Several syscalls (`openat`, `fstatat`, etc.) accept relative paths with a base directory specified by a file descriptor. These are handled with the `virtual_abspath_at` function:

```python
def virtual_abspath_at(ql: Qiling, vpath: str, dirfd: int) -> Union[int, str]:
    if ql.os.path.is_virtual_abspath(vpath):
        return vpath
    
    if dirfd == AT_FDCWD:
        basedir = ql.os.path.cwd
    else:
        f = get_opened_fd(ql.os, dirfd)
        
        if f is None or not hasattr(f, 'name'):
            return -EBADF
        
        hpath = f.name
        
        if not os.path.isdir(hpath):
            return -ENOTDIR
        
        basedir = ql.os.path.host_to_virtual_path(hpath)
    
    return str(ql.os.path.PureVirtualPath(basedir, vpath))
```

Directory operations, such as `chdir`, `getcwd`, and `getdents`, manipulate or retrieve the current working directory state and directory entries.

Sources: [qiling/os/posix/syscall/unistd.py:205-245](), [qiling/os/posix/syscall/unistd.py:495-503](), [qiling/os/posix/syscall/unistd.py:507-525](), [qiling/os/posix/syscall/unistd.py:872-961]()

## Error Handling

Qiling uses POSIX error constants defined in `qiling/os/posix/const.py` to return appropriate error codes from syscalls:

```python
EACCES = 13      # Permission denied
EBADF = 9        # Bad file descriptor
EEXIST = 17      # File exists
EFAULT = 14      # Bad address
EINVAL = 22      # Invalid argument
EIO = 5          # I/O error
EISDIR = 21      # Is a directory
EMFILE = 24      # Too many open files
ENOENT = 2       # No such file or directory
ENOTDIR = 20     # Not a directory
```

These error codes are returned by syscall handlers when operations fail, providing the emulated program with appropriate error information.

Sources: [qiling/os/posix/const.py:10-19]()

## Cross-Architecture Support

One of Qiling's key features is its ability to handle POSIX syscalls across multiple architectures. This is achieved through:

1. Architecture-specific constant mapping
2. Flag translation between emulated and host systems
3. Endianness handling for binary structures

For example, `open` flags differ between architectures and operating systems:

```python
def ql_open_flag_mapping(ql: Qiling, flags: int) -> int:
    # Get host and emulated flag definitions
    host_flags = get_open_flags_class(ql.host.arch, ql.host.os)
    emul_flags = get_open_flags_class(ql.arch.type, ql.os.type)
    
    # Convert emulated flags to host flags
    ret = 0
    for ef in emul_flags:
        if ef and flags & ef.value:
            hf = host_flags[ef.name or '']
            if hf:
                ret |= hf.value
    
    return ret
```

This ensures that operations like file opening work correctly regardless of the emulated architecture.

Sources: [qiling/os/posix/const_mapping.py:85-129]()

## Conclusion

Qiling's POSIX syscall and file handling implementation provides a comprehensive framework for emulating file operations across different architectures and operating systems. The system uses a layered approach with file abstraction classes, syscall handlers, memory management, and file system virtualization to enable accurate and flexible emulation of POSIX-compliant binaries.

The implementation handles the complexities of cross-platform differences in constants, structures, and behaviors, making it possible to emulate binaries from different architectures and operating systems with high fidelity.

For related information on other OS emulation features, see [OS Emulation](#5).

---

# Page: UEFI System Services

# UEFI System Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiling/loader/pe_uefi.py](qiling/loader/pe_uefi.py)
- [qiling/os/uefi/ProcessorBind.py](qiling/os/uefi/ProcessorBind.py)
- [qiling/os/uefi/bs.py](qiling/os/uefi/bs.py)
- [qiling/os/uefi/const.py](qiling/os/uefi/const.py)
- [qiling/os/uefi/context.py](qiling/os/uefi/context.py)
- [qiling/os/uefi/ds.py](qiling/os/uefi/ds.py)
- [qiling/os/uefi/hob.py](qiling/os/uefi/hob.py)
- [qiling/os/uefi/protocols/EfiSmmAccess2Protocol.py](qiling/os/uefi/protocols/EfiSmmAccess2Protocol.py)
- [qiling/os/uefi/protocols/EfiSmmBase2Protocol.py](qiling/os/uefi/protocols/EfiSmmBase2Protocol.py)
- [qiling/os/uefi/protocols/EfiSmmSwDispatch2Protocol.py](qiling/os/uefi/protocols/EfiSmmSwDispatch2Protocol.py)
- [qiling/os/uefi/protocols/common.py](qiling/os/uefi/protocols/common.py)
- [qiling/os/uefi/rt.py](qiling/os/uefi/rt.py)
- [qiling/os/uefi/smm.py](qiling/os/uefi/smm.py)
- [qiling/os/uefi/smst.py](qiling/os/uefi/smst.py)
- [qiling/os/uefi/st.py](qiling/os/uefi/st.py)
- [qiling/os/uefi/type32.py](qiling/os/uefi/type32.py)
- [qiling/os/uefi/type64.py](qiling/os/uefi/type64.py)
- [qiling/os/uefi/uefi.py](qiling/os/uefi/uefi.py)
- [qiling/os/uefi/utils.py](qiling/os/uefi/utils.py)
- [qiling/profiles/freebsd.ql](qiling/profiles/freebsd.ql)
- [qiling/profiles/linux.ql](qiling/profiles/linux.ql)
- [qiling/profiles/macos.ql](qiling/profiles/macos.ql)
- [qiling/profiles/uefi.ql](qiling/profiles/uefi.ql)
- [qiling/profiles/windows.ql](qiling/profiles/windows.ql)

</details>



This page documents the UEFI System Services implementation in the Qiling Framework. It covers the emulation of standard UEFI services, execution environments, and protocol handling mechanisms that enable firmware analysis without requiring actual hardware. For information about loading UEFI modules, see [UEFI Module Loading](#4.2).

## Overview of UEFI System Services

The Unified Extensible Firmware Interface (UEFI) specification defines a set of system services that provide an interface between the platform firmware and the operating system. In Qiling, these services are implemented to create a functional UEFI emulation environment.

The UEFI System Services in Qiling include:

1. **System Table Services** - The central entry point for accessing all UEFI functionality
2. **Boot Services** - Available only during the boot process until `ExitBootServices()` is called
3. **Runtime Services** - Available both during boot and after OS loading
4. **System Management Mode (SMM) Services** - Special services for system management functions
5. **DXE Services** - Driver execution environment services

### UEFI System Architecture

```mermaid
graph TD
    subgraph "UEFI System Tables"
        SystemTable["EFI_SYSTEM_TABLE"]
        BootServices["EFI_BOOT_SERVICES"]
        RuntimeServices["EFI_RUNTIME_SERVICES"]
        SmmSystemTable["EFI_SMM_SYSTEM_TABLE2"]
        DxeServices["EFI_DXE_SERVICES"]
        
        SystemTable --> BootServices
        SystemTable --> RuntimeServices
        SystemTable --> ConfigTable["Configuration Tables"]
        SmmSystemTable --> SmmRuntimeServices["SMM Runtime Services"]
        SmmSystemTable --> SmmConfigTable["SMM Configuration Tables"]
    end

    subgraph "Execution Contexts"
        DxeContext["DxeContext"]
        SmmContext["SmmContext"]
    end

    subgraph "Memory Resources"
        DxeHeap["DXE Heap"]
        DxeStack["DXE Stack"]
        SmmHeap["SMM Heap"]
        SmmStack["SMM Stack"]
        SMRAM["SMRAM"]
    end

    DxeContext --> DxeHeap
    DxeContext --> DxeStack
    DxeContext --> SystemTable
    SmmContext --> SmmHeap
    SmmContext --> SmmStack
    SmmContext --> SmmSystemTable
    SmmContext --> SMRAM
```

Sources: [qiling/os/uefi/st.py:1-81](), [qiling/os/uefi/context.py:1-184]()

## System Tables Structure

The UEFI System Tables form the core of the UEFI service architecture. Qiling organizes these tables in memory according to the UEFI specification.

### System Table Initialization

When initializing the UEFI environment, Qiling creates the following system tables in memory:

```mermaid
graph TD
    subgraph "Memory Layout"
        gST["gST (EFI_SYSTEM_TABLE)"]
        gBS["gBS (EFI_BOOT_SERVICES)"]
        gRT["gRT (EFI_RUNTIME_SERVICES)"]
        gDS["gDS (EFI_DXE_SERVICES)"]
        ConfigTables["Configuration Tables Array"]
        
        gST --> |"Points to"| gBS
        gST --> |"Points to"| gRT
        gST --> |"Points to"| ConfigTables
        ConfigTables --> |"May contain"| gDS
    end
    
    subgraph "SMM Tables"
        gSmst["gSmst (EFI_SMM_SYSTEM_TABLE2)"]
        gSmmRT["gSmmRT (SMM Runtime Services)"]
        SmmConfigTables["SMM Configuration Tables"]
        
        gSmst --> |"Points to"| gSmmRT
        gSmst --> |"Points to"| SmmConfigTables
    end
```

Sources: [qiling/os/uefi/st.py:51-79]()

The system tables are initialized with the following structure:

1. The **System Table** (`gST`) contains pointers to:
   - Boot Services table
   - Runtime Services table
   - Configuration Tables array

2. The **SMM System Table** (`gSmst`) contains pointers to:
   - SMM Runtime Services table
   - SMM Configuration Tables array

Tables are sequentially laid out in memory, with each table following the previous one.

## Execution Contexts

Qiling implements two primary UEFI execution contexts:

1. **DXE Context** - Driver Execution Environment
2. **SMM Context** - System Management Mode

Both inherit from a base `UefiContext` class that provides common functionality.

```mermaid
classDiagram
    class UefiContext {
        +heap: QlMemoryHeap
        +top_of_stack: int
        +protocols: Dict
        +next_image_base: int
        +end_of_execution_ptr: int
        +init_heap()
        +init_stack()
        +install_protocol()
        +notify_protocol()
    }
    
    class DxeContext {
        +conftable: DxeConfTable
    }
    
    class SmmContext {
        +conftable: SmmConfTable
        +smram_base: int
        +smram_size: int
        +swsmi_handlers: Dict
    }
    
    UefiContext <|-- DxeContext
    UefiContext <|-- SmmContext
```

Sources: [qiling/os/uefi/context.py:12-184]()

### DXE Environment Initialization

The DXE environment is initialized with resources defined in the UEFI profile:

```python
# From UEFI profile (qiling/profiles/uefi.ql)
[DXE]
heap_address = 0x04000000
heap_size    = 0x01000000
stack_address = 0x05000000
stack_size    = 0x00080000
image_address = 0x00100000
```

Sources: [qiling/profiles/uefi.ql:1-7](), [qiling/loader/pe_uefi.py:268-315]()

### SMM Environment Initialization

The SMM environment is initialized with resources defined in the UEFI profile:

```python
# From UEFI profile (qiling/profiles/uefi.ql)
[SMM]
smram_base   = 0x70000000
smram_size   = 0x08000000
heap_address = 0x77000000
heap_size    = 0x00800000
stack_address = 0x77ff0000
stack_size    = 0x00010000
image_address = 0x70100000
```

Sources: [qiling/profiles/uefi.ql:8-17](), [qiling/loader/pe_uefi.py:317-368]()

## Boot Services

Boot Services provide interfaces for use during the UEFI boot process. These services are available until the operating system takes control of the platform via the `ExitBootServices()` call.

### Key Boot Services

Qiling implements the following important Boot Services:

| Service | Description | Implementation |
|---------|-------------|---------------|
| `AllocatePages` | Allocates memory pages | [qiling/os/uefi/bs.py:38-61]() |
| `FreePages` | Releases allocated pages | [qiling/os/uefi/bs.py:63-72]() |
| `AllocatePool` | Allocates pool memory | [qiling/os/uefi/bs.py:84-97]() |
| `FreePool` | Releases allocated pool memory | [qiling/os/uefi/bs.py:99-107]() |
| `CreateEvent` | Creates an event | [qiling/os/uefi/bs.py:109-118]() |
| `InstallProtocolInterface` | Installs a protocol interface | [qiling/os/uefi/bs.py:170-176]() |
| `HandleProtocol` | Queries a handle for a protocol | [qiling/os/uefi/bs.py:212-214]() |
| `LocateProtocol` | Finds the first instance of a protocol | [qiling/os/uefi/bs.py:415-417]() |
| `ExitBootServices` | Terminates boot services | [qiling/os/uefi/bs.py:296-303]() |

Sources: [qiling/os/uefi/bs.py:1-601]()

### Boot Services Initialization

Boot Services are initialized in the following manner:

```python
def initialize(ql: Qiling, gBS: int):
    descriptor = {
        'struct' : EFI_BOOT_SERVICES,
        'fields' : (
            ('Hdr',                        None),
            ('RaiseTPL',                   hook_RaiseTPL),
            ('RestoreTPL',                 hook_RestoreTPL),
            # ... other Boot Services ...
            ('CreateEventEx',              hook_CreateEventEx)
        )
    }

    ql.os.monotonic_count = 0

    instance = init_struct(ql, gBS, descriptor)
    instance.save_to(ql.mem, gBS)
```

Sources: [qiling/os/uefi/bs.py:542-597]()

## Runtime Services

Runtime Services are available during both boot and after the OS is loaded. These services provide interfaces for long-term system operation.

### Key Runtime Services

Qiling implements the following important Runtime Services:

| Service | Description | Implementation |
|---------|-------------|---------------|
| `GetTime` | Gets the current time | [qiling/os/uefi/rt.py:25-52]() |
| `GetVariable` | Retrieves a variable | [qiling/os/uefi/rt.py:91-133]() |
| `SetVariable` | Sets a variable | [qiling/os/uefi/rt.py:177-224]() |
| `ResetSystem` | Resets the system | [qiling/os/uefi/rt.py:239-246]() |

Sources: [qiling/os/uefi/rt.py:1-302]()

### Runtime Services Initialization

Runtime Services are initialized similarly to Boot Services:

```python
def initialize(ql: Qiling, gRT: int):
    descriptor = {
        'struct' : EFI_RUNTIME_SERVICES,
        'fields' : (
            ('Hdr',                       None),
            ('GetTime',                   hook_GetTime),
            ('SetTime',                   hook_SetTime),
            # ... other Runtime Services ...
            ('QueryVariableInfo',         hook_QueryVariableInfo)
        )
    }

    instance = init_struct(ql, gRT, descriptor)
    instance.save_to(ql.mem, gRT)
```

Sources: [qiling/os/uefi/rt.py:275-298]()

## SMM System Services

System Management Mode (SMM) is a special mode for handling system-wide functions. Qiling implements the SMM System Table to provide access to SMM-specific services.

### Key SMM Services

Qiling implements the following important SMM Services:

| Service | Description | Implementation |
|---------|-------------|---------------|
| `SmmAllocatePages` | Allocates memory pages in SMRAM | [qiling/os/uefi/smst.py:84-114]() |
| `SmmFreePages` | Releases allocated SMRAM pages | [qiling/os/uefi/smst.py:116-125]() |
| `SmmInstallProtocolInterface` | Installs a protocol interface in SMM | [qiling/os/uefi/smst.py:152-163]() |
| `SmmLocateProtocol` | Finds the first instance of a protocol in SMM | [qiling/os/uefi/smst.py:210-216]() |
| `SmiHandlerRegister` | Registers an SMI handler | [qiling/os/uefi/smst.py:227-233]() |

Sources: [qiling/os/uefi/smst.py:1-289]()

### SMM System Table Initialization

The SMM System Table is initialized with:

```python
def initialize(ql: Qiling, context, gSmst: int):
    ql.loader.gSmst = gSmst

    gSmmRT = gSmst + EFI_SMM_SYSTEM_TABLE2.sizeof()    # smm runtime services
    cfg = gSmmRT + EFI_RUNTIME_SERVICES.sizeof()    # configuration tables array

    rt.initialize(ql, gSmmRT)

    descriptor = {
        'struct' : EFI_SMM_SYSTEM_TABLE2,
        'fields' : (
            ('Hdr',                           None),
            ('SmmFirmwareVendor',             None),
            # ... other SMM Services ...
            ('SmiHandlerUnRegister',          hook_SmiHandlerUnRegister),
        )
    }

    instance = init_struct(ql, gSmst, descriptor)
    instance.save_to(ql.mem, gSmst)

    install_configuration_table(context, "HOB_LIST", None)
    install_configuration_table(context, "SMM_RUNTIME_SERVICES_TABLE", gSmmRT)
```

Sources: [qiling/os/uefi/smst.py:241-284]()

## UEFI Protocol System

UEFI uses protocols as interfaces between components. Protocols are identified by GUIDs and implemented as function pointers.

### Protocol Registration and Management

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant BS as "Boot Services"
    participant DB as "Protocol Database"
    participant Notify as "Notification System"
    
    Client->>BS: InstallProtocolInterface(Handle, Protocol, Interface)
    BS->>DB: Register Protocol Interface
    BS->>Notify: Check for Protocol Notifications
    Notify-->>BS: Signal Event if Notification Exists
    BS-->>Client: Return EFI_SUCCESS
    
    Client->>BS: LocateProtocol(Protocol, Registration, Interface)
    BS->>DB: Search for Protocol
    DB-->>BS: Return Protocol Interface
    BS-->>Client: Return Interface Pointer
```

Sources: [qiling/os/uefi/protocols/common.py:15-139](), [qiling/os/uefi/bs.py:170-215]()

### Protocol Interface Installation

The implementation of `InstallProtocolInterface`:

```python
def InstallProtocolInterface(context: UefiContext, params):
    handle = context.ql.mem.read_ptr(params["Handle"])

    if handle == 0:
        handle = context.heap.alloc(1)

    dic = context.protocols.get(handle, {})

    dic[params["Protocol"]] = params["Interface"]
    context.protocols[handle] = dic

    context.ql.mem.write_ptr(params["Handle"], handle)
    context.notify_protocol(params['Handle'], params['Protocol'], params['Interface'], True)

    return EFI_SUCCESS
```

Sources: [qiling/os/uefi/protocols/common.py:32-46]()

### Protocol Notification

When a protocol is installed, registered notification callbacks are triggered:

```python
def notify_protocol(self, handle: int, protocol: str, interface: int, from_hook: bool):
    for (event_id, event_dic) in self.ql.loader.events.items():
        if event_dic['Guid'] == protocol:
            if event_dic['CallbackArgs'] is None:
                # To support smm notification, we use None for CallbackArgs on SmmRegisterProtocolNotify
                # and update it here.
                guid = utils.str_to_guid(protocol)
                guid_ptr = self.heap.alloc(guid.sizeof())
                guid.save_to(self.ql.mem, guid_ptr)

                event_dic['CallbackArgs'] = [guid_ptr, interface, handle]

            # The event was previously registered by 'RegisterProtocolNotify'.
            utils.signal_event(self.ql, event_id)

    return utils.execute_protocol_notifications(self.ql, from_hook)
```

Sources: [qiling/os/uefi/context.py:62-77](), [qiling/os/uefi/utils.py:28-67]()

## Key UEFI Protocols

Qiling implements several key UEFI protocols:

### EFI_SMM_ACCESS2_PROTOCOL

This protocol provides access to SMRAM (System Management RAM):

```python
class EFI_SMM_ACCESS2_PROTOCOL(STRUCT):
    EFI_SMM_ACCESS2_PROTOCOL = STRUCT
    _pack_ = 8

    _fields_ = [
        ('Open',            FUNCPTR(EFI_STATUS, PTR(EFI_SMM_ACCESS2_PROTOCOL))),
        ('Close',           FUNCPTR(EFI_STATUS, PTR(EFI_SMM_ACCESS2_PROTOCOL))),
        ('Lock',            FUNCPTR(EFI_STATUS, PTR(EFI_SMM_ACCESS2_PROTOCOL))),
        ('GetCapabilities', FUNCPTR(EFI_STATUS, PTR(EFI_SMM_ACCESS2_PROTOCOL), PTR(UINTN), PTR(EFI_MMRAM_DESCRIPTOR))),
        ('LockState',       BOOLEAN),
        ('OpenState',       BOOLEAN)
    ]
```

Sources: [qiling/os/uefi/protocols/EfiSmmAccess2Protocol.py:31-42]()

### EFI_SMM_SW_DISPATCH2_PROTOCOL

This protocol handles software SMIs:

```python
class EFI_SMM_SW_DISPATCH2_PROTOCOL(STRUCT):
    EFI_SMM_SW_DISPATCH2_PROTOCOL = STRUCT

    _fields_ = [
        ('Register',        FUNCPTR(EFI_STATUS, PTR(EFI_SMM_SW_DISPATCH2_PROTOCOL), EFI_SMM_HANDLER_ENTRY_POINT2, PTR(EFI_SMM_SW_REGISTER_CONTEXT), PTR(EFI_HANDLE))),
        ('UnRegister',      FUNCPTR(EFI_STATUS, PTR(EFI_SMM_SW_DISPATCH2_PROTOCOL), EFI_HANDLE)),
        ('MaximumSwiValue', UINTN)
    ]
```

Sources: [qiling/os/uefi/protocols/EfiSmmSwDispatch2Protocol.py:39-46]()

### EFI_SMM_BASE2_PROTOCOL

This protocol provides basic SMM services:

```python
class EFI_SMM_BASE2_PROTOCOL(STRUCT):
    EFI_SMM_BASE2_PROTOCOL = STRUCT

    _fields_ = [
        ('InSmm',           FUNCPTR(EFI_STATUS, PTR(EFI_SMM_BASE2_PROTOCOL), PTR(BOOLEAN))),
        ('GetSmstLocation', FUNCPTR(EFI_STATUS, PTR(EFI_SMM_BASE2_PROTOCOL), PTR(PTR(EFI_SMM_SYSTEM_TABLE2)))),
    ]
```

Sources: [qiling/os/uefi/protocols/EfiSmmBase2Protocol.py:16-22]()

## System Management Mode (SMM)

SMM is a special operating mode used for system-wide functions like power management. Qiling provides a comprehensive implementation of SMM functionality.

### SMM Environment

The SMM environment in Qiling includes:

1. **SMRAM** - Protected memory region for SMM code and data
2. **SMM Context** - Execution context for SMM operations
3. **SMM System Table** - Provides access to SMM-specific services
4. **SMI Handlers** - Software SMI (System Management Interrupt) handlers

### SMM Entry and Exit

Qiling implements the transition between normal mode and SMM:

```python
def enter(self) -> None:
    """Enter SMM.

    Save CPU state and unlock SMM resources.
    """

    self.ql.log.info(f'Entering SMM')

    assert not self.active, 'SMM is not reentrant'

    # unlock smram ranges for access
    for lbound, ubound in self.__mapped_smram_ranges():
        self.ql.mem.protect(lbound, ubound - lbound, UC_PROT_ALL)

    # write cpu state to ssa (partially)
    # that can take place only after smram ranges have been unlocked
    for ucreg, (width, regidx) in SmmEnv.SSA_REG_MAP.items():
        val = self.ql.arch.regs.read(ucreg)
        # ...save register state...

    # let os know that the code is now executing in smm
    self.active = True
```

```python
def leave(self) -> None:
    """Leave SMM.

    Restore CPU state and lock SMM resources.
    """

    self.ql.log.info(f'Leaving SMM')

    # restore cpu state from ssa (partially)
    # that can take place only before smram ranges have been locked
    for ucreg, (width, regidx) in SmmEnv.SSA_REG_MAP.items():
        data = self.ssa.read(regidx, width)
        # ...restore register state...

    # lock smram ranges for access
    for lbound, ubound in self.__mapped_smram_ranges():
        self.ql.mem.protect(lbound, ubound - lbound, UC_PROT_NONE)

    # let os know that the code is no longer executing in smm
    self.active = False
```

Sources: [qiling/os/uefi/smm.py:139-198]()

### Software SMI Handling

Qiling implements software SMI handling through the `EFI_SMM_SW_DISPATCH2_PROTOCOL`:

```python
def invoke_swsmi(self, cpu: int, idx: int, entry: int, args: Mapping[str, Any], *, onexit: Callable[[Qiling], None] = None) -> None:
    """Invoke a native SWSMI handler.

    Args:
        cpu: initiating logical processor index
        idx: swsmi index
        entry: swsmi handler entry point
        args: data arguments collected on handler registration
        onexit: optionally specify a method to call on handler exit
    """

    ql = self.ql
    heap: QlMemoryHeap = self.ql.loader.smm_context.heap

    self.enter()

    # ... setup context and buffer ...

    # invoke the swsmi handler
    ql.os.fcall.call_native(entry, (
        (POINTER, DispatchHandle),
        (POINTER, Context),
        (POINTER, CommBuffer),
        (POINTER, CommBufferSize)
    ), cleanup_trap)
```

Sources: [qiling/os/uefi/smm.py:200-269](), [qiling/os/uefi/protocols/EfiSmmSwDispatch2Protocol.py:48-119]()

## Configuration Tables

Configuration tables store pointers to other data tables defined by UEFI or other specifications. Qiling implements configuration table handling for both DXE and SMM contexts.

### Configuration Table Installation

Configuration tables are installed using:

```python
def install(self, guid: str, table: int):
    ptr = self.find(guid)

    if ptr is None:
        ptr = self.baseptr + self.nitems * EFI_CONFIGURATION_TABLE.sizeof()
        self.nitems += 1

    EFI_CONFIGURATION_TABLE(
        VendorGuid = utils.str_to_guid(guid),
        VendorTable = table
    ).save_to(self.ql.mem, ptr)
```

Sources: [qiling/os/uefi/context.py:130-141]()

## Conclusion

The UEFI System Services implementation in Qiling provides a comprehensive emulation of the UEFI environment, enabling researchers and developers to analyze UEFI firmware components without requiring physical hardware. Key components include:

- System Tables (System Table, Boot Services, Runtime Services, SMM System Table)
- Execution Contexts (DXE and SMM)
- Protocol management and notification system
- SMM handling and SMRAM management
- Configuration table support

This emulation layer forms the foundation for emulating and analyzing UEFI modules in the Qiling Framework.

---

# Page: DOS Emulation

# DOS Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiling/extensions/coverage/formats/drcov.py](qiling/extensions/coverage/formats/drcov.py)
- [qiling/extensions/coverage/formats/history.py](qiling/extensions/coverage/formats/history.py)
- [qiling/extensions/multitask.py](qiling/extensions/multitask.py)
- [qiling/loader/dos.py](qiling/loader/dos.py)
- [qiling/os/dos/dos.py](qiling/os/dos/dos.py)
- [qiling/os/dos/interrupts/__init__.py](qiling/os/dos/interrupts/__init__.py)
- [qiling/os/dos/interrupts/int10.py](qiling/os/dos/interrupts/int10.py)
- [qiling/os/dos/interrupts/int13.py](qiling/os/dos/interrupts/int13.py)
- [qiling/os/dos/interrupts/int15.py](qiling/os/dos/interrupts/int15.py)
- [qiling/os/dos/interrupts/int16.py](qiling/os/dos/interrupts/int16.py)
- [qiling/os/dos/interrupts/int19.py](qiling/os/dos/interrupts/int19.py)
- [qiling/os/dos/interrupts/int1a.py](qiling/os/dos/interrupts/int1a.py)
- [qiling/os/dos/interrupts/int20.py](qiling/os/dos/interrupts/int20.py)
- [qiling/os/dos/interrupts/int21.py](qiling/os/dos/interrupts/int21.py)
- [qiling/profiles/dos.ql](qiling/profiles/dos.ql)
- [tests/test_history.py](tests/test_history.py)

</details>



## Purpose and Scope

This document explains the DOS (Disk Operating System) emulation capabilities within the Qiling framework. The DOS emulation module enables users to run and analyze DOS executables in a controlled environment by providing a comprehensive implementation of the DOS operating system services, including file management, memory allocation, interrupt handling, and device I/O.

The DOS emulation subsystem is designed to work with 16-bit real mode x86 code, supporting COM files, EXE files with DOS headers, and MBR (Master Boot Record) code typically found in boot sectors.

Sources: [qiling/os/dos/dos.py:33-122](), [qiling/loader/dos.py:36-120]()

## Architecture Overview

The DOS emulation system in Qiling consists of several interconnected components that work together to provide a complete DOS environment. The following diagram illustrates the high-level architecture:

```mermaid
graph TD
    subgraph "DOS Emulation Components"
        QlOsDos["QlOsDos Class"] --> IntHandler["Interrupt Handler System"]
        QlLoaderDOS["QlLoaderDOS Class"] --> MemorySetup["Memory Setup"]
        QlLoaderDOS --> RegisterSetup["Register Setup"]
        IntHandler --> Int10["INT 10h (Video)"]
        IntHandler --> Int13["INT 13h (Disk)"]
        IntHandler --> Int15["INT 15h (Misc)"]
        IntHandler --> Int16["INT 16h (Keyboard)"]
        IntHandler --> Int19["INT 19h (Bootstrap)"]
        IntHandler --> Int1A["INT 1Ah (Time)"]
        IntHandler --> Int20["INT 20h (Terminate)"]
        IntHandler --> Int21["INT 21h (DOS Functions)"]
    end

    subgraph "Qiling Framework"
        QlCore["Qiling Core"] --> QlOsDos
        QlCore --> QlLoaderDOS
        QlOsDos --> FileSystem["File System"]
        QlOsDos --> CursesTerm["Curses Terminal"]
    end
```

Sources: [qiling/os/dos/dos.py:33-122](), [qiling/os/dos/interrupts/__init__.py:1-36](), [qiling/loader/dos.py:36-120]()

## Core Components

### DOS OS Class (QlOsDos)

`QlOsDos` is the main class for DOS OS emulation, inheriting from the generic `QlOs` class. It implements the DOS-specific functionality, including:

- Interrupt handling
- File handle management
- Flag operations (CF, ZF, etc.)
- Terminal/console management via curses
- Time and tick counting

```mermaid
classDiagram
    class QlOs {
        <<abstract>>
        +type
        +run()
    }
    
    class QlOsDos {
        +type = QL_OS.DOS
        -handle_next: int
        -handles: dict
        -color_pairs: dict
        -reverse_color_pairs: dict
        -stdscr
        -dos_ver: int
        -ticks_per_second: float
        +set_flag_value()
        +test_flags()
        +set_cf()
        +clear_cf()
        +set_zf()
        +clear_zf()
        +hook_syscall()
        +run()
    }
    
    QlOs <|-- QlOsDos
```

The `QlOsDos` class handles all the DOS-specific operations, particularly the interrupt system which is the primary interface through which DOS programs interact with system services.

Sources: [qiling/os/dos/dos.py:33-122]()

### DOS Loader (QlLoaderDOS)

`QlLoaderDOS` is responsible for loading different types of DOS executable formats:

- `.DOS_COM`: simple binary format starting with the MZ signature
- `.DOS_EXE`: executable with DOS header 
- `.DOS_MBR`: Master Boot Record code

The loader parses the executable format, sets up initial register values (CS, DS, ES, SS, IP, SP), and maps the code into memory.

Key loader tasks include:
- Parsing DOS executable headers
- Setting up memory layout
- Establishing initial CPU state
- Handling exception/error display in curses environment

Sources: [qiling/loader/dos.py:36-120]()

## Interrupt System

The interrupt system is the core of DOS emulation, as DOS programs primarily interact with the operating system through software interrupts. Qiling implements this by hooking the x86 interrupt instruction.

```mermaid
sequenceDiagram
    participant DOS_Program as "DOS Program"
    participant Qiling_Core as "Qiling Core"
    participant QlOsDos as "QlOsDos"
    participant Handler as "Int Handler"
    participant Service as "Service Implementation"
    
    DOS_Program->>Qiling_Core: Execute INT instruction
    Qiling_Core->>QlOsDos: Hook callback
    QlOsDos->>QlOsDos: Look up interrupt+AH
    QlOsDos->>Handler: Call handler
    Handler->>Service: Execute service (based on AH)
    Service-->>Handler: Return result
    Handler-->>QlOsDos: Update registers/flags
    QlOsDos-->>Qiling_Core: Continue execution
    Qiling_Core-->>DOS_Program: Resume program
```

When a DOS program executes an INT instruction, the following happens:
1. Qiling's hook system captures the interrupt
2. `QlOsDos` looks up the appropriate handler based on the interrupt number
3. The handler executes the requested service based on the AH register
4. Results are returned in registers and flags

Sources: [qiling/os/dos/dos.py:83-105](), [qiling/os/dos/interrupts/__init__.py:1-36]()

### Implemented Interrupts

Qiling implements the following key DOS interrupts:

| Interrupt | Purpose | Key Services |
|-----------|---------|--------------|
| INT 10h   | Video Services | Text display, cursor movement, screen modes |
| INT 13h   | Disk Services | Read/write sectors, get disk parameters |
| INT 15h   | System Services | Memory, power, misc. system functions |
| INT 16h   | Keyboard Services | Read keyboard input, check keyboard status |
| INT 19h   | System Bootstrap | Reboot/bootstrap system |
| INT 1Ah   | Time Services | Get/set system time, read timer ticks |
| INT 20h   | Program Terminate | Terminate program |
| INT 21h   | DOS Functions | File I/O, memory allocation, process control |

The interrupt handlers are implemented in separate files under the `qiling/os/dos/interrupts/` directory, with each file handling a specific interrupt number.

Sources: [qiling/os/dos/interrupts/__init__.py:1-36]()

## Special Features

### Terminal Emulation

DOS emulation in Qiling uses the curses library to provide terminal functionality, allowing text-mode DOS applications to display output and receive keyboard input:

```mermaid
graph TD
    subgraph "Terminal Emulation"
        INT10["INT 10h Handler"] --> CursesInit["Initialize Curses"]
        INT10 --> TextOutput["Text Output"]
        INT10 --> CursorPos["Cursor Positioning"]
        INT10 --> ColorAttrs["Color Attributes"]
        INT16["INT 16h Handler"] --> KeyboardIn["Keyboard Input"]
    end
```

The implementation supports:
- Different text modes and screen resolutions
- Cursor positioning and movement
- Color attributes and text formatting
- Keyboard input with scan codes

Sources: [qiling/os/dos/interrupts/int10.py:1-270](), [qiling/os/dos/interrupts/int16.py:1-178]()

### Disk Services

The disk services emulation allows DOS programs to access disk drives:

```mermaid
graph TD
    subgraph "Disk Emulation"
        INT13["INT 13h Handler"] --> DiskRead["Read Sectors"]
        INT13 --> DiskWrite["Write Sectors"]
        INT13 --> DiskParams["Get Disk Parameters"]
        INT13 --> QlDisk["QlDisk Implementation"]
    end
```

Features include:
- Support for multiple disk drives
- LBA (Logical Block Addressing) and CHS (Cylinder-Head-Sector) addressing
- Disk parameter querying
- Error reporting

Sources: [qiling/os/dos/interrupts/int13.py:1-168]()

### File System

DOS file system services are implemented through INT 21h, providing standard DOS file operations:

```mermaid
graph TD
    subgraph "File System Services"
        INT21["INT 21h Handler"] --> OpenFile["Open File"]
        INT21 --> ReadFile["Read File"]
        INT21 --> WriteFile["Write File"]
        INT21 --> CloseFile["Close File"]
        INT21 --> DeleteFile["Delete File"]
    end
```

The file system implementation maps DOS file handles to Python file objects, translating DOS file paths to host file system paths.

Sources: [qiling/os/dos/interrupts/int21.py:1-162]()

## Memory Model

DOS programs use a segmented memory model with 16-bit segment and offset registers. Qiling maps this to its linear memory space:

```mermaid
graph TD
    subgraph "DOS Memory Model"
        PSP["Program Segment Prefix (PSP)"] --> CodeSegment["Code Segment (CS:IP)"]
        CodeSegment --> DataSegment["Data Segment (DS)"]
        DataSegment --> StackSegment["Stack Segment (SS:SP)"]
        StackSegment --> ExtraSegment["Extra Segment (ES)"]
    end
```

The DOS loader sets up the initial memory map and register values based on the executable format:

- For COM files: CS, DS, ES all point to the same segment
- For EXE files: Segments are set according to the header values
- For MBR: Code is loaded at 0x7C00 with CS:IP = 0x0000:0x7C00

Sources: [qiling/loader/dos.py:57-117]()

## Configuration

DOS emulation is configured through profile files, with default settings in `qiling/profiles/dos.ql`:

```
[KERNEL]
version = 7
ticks_per_second = 18.206

[COM]
start_cs = 0x75A
start_ip = 0x100
start_sp = 0xFFFE
stack_size = 0x4000
base_address = 0x7000 

[MISC]
current_path = A:\
```

These settings control various aspects of the DOS environment, including:
- DOS version number
- System timer tick rate
- Default memory layout
- Current directory path

Sources: [qiling/profiles/dos.ql:1-13]()

## Usage Example

To use the DOS emulation in Qiling, create a Qiling instance with the DOS executable path and appropriate rootfs:

```python
from qiling import Qiling

# Initialize Qiling with DOS executable
ql = Qiling(["path/to/dos_program.DOS_COM"], "path/to/rootfs")

# Run the emulation
ql.run()
```

The DOS emulation system will:
1. Load the executable using the appropriate loader
2. Set up the memory and register state
3. Initialize the DOS environment
4. Handle interrupts as the program executes
5. Provide I/O through the curses terminal interface

## Integration with Qiling Framework

The DOS emulation system integrates with other Qiling components:

```mermaid
graph TD
    subgraph "Qiling Integration"
        DOSEmulation["DOS Emulation"] --> MemoryMgr["Memory Management"]
        DOSEmulation --> Hooking["Hook System"]
        DOSEmulation --> FileMapper["File System Mapper"]
        DOSEmulation --> Coverage["Code Coverage"]
        DOSEmulation --> Debugging["Debugging Capabilities"]
    end
```

This integration allows:
- Using Qiling's hooking system to monitor and modify DOS program execution
- Leveraging Qiling's code coverage tools
- Using debugging capabilities with DOS programs
- Accessing the emulated file system

Sources: [qiling/extensions/coverage/formats/history.py:1-169](), [qiling/extensions/multitask.py:1-391]()

## Limitations and Future Work

Current limitations of the DOS emulation include:
- Incomplete implementation of some DOS interrupts
- Limited device driver support
- No support for TSRs (Terminate and Stay Resident) programs
- Basic implementation of some video modes

Potential areas for future development include:
- Support for additional DOS interrupts
- More complete implementation of advanced video modes
- Device driver emulation
- Network emulation via NetBIOS

---

# Page: Debugging Capabilities

# Debugging Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiling/arch/cortex_m_const.py](qiling/arch/cortex_m_const.py)
- [qiling/debugger/gdb/gdb.py](qiling/debugger/gdb/gdb.py)
- [qiling/debugger/gdb/utils.py](qiling/debugger/gdb/utils.py)
- [qiling/debugger/qdb/arch/arch.py](qiling/debugger/qdb/arch/arch.py)
- [qiling/debugger/qdb/arch/arch_arm.py](qiling/debugger/qdb/arch/arch_arm.py)
- [qiling/debugger/qdb/arch/arch_mips.py](qiling/debugger/qdb/arch/arch_mips.py)
- [qiling/debugger/qdb/arch/arch_x86.py](qiling/debugger/qdb/arch/arch_x86.py)
- [qiling/debugger/qdb/const.py](qiling/debugger/qdb/const.py)
- [qiling/debugger/qdb/context.py](qiling/debugger/qdb/context.py)
- [qiling/debugger/qdb/memory.py](qiling/debugger/qdb/memory.py)
- [qiling/debugger/qdb/misc.py](qiling/debugger/qdb/misc.py)
- [qiling/debugger/qdb/qdb.py](qiling/debugger/qdb/qdb.py)
- [qiling/debugger/qdb/render/render.py](qiling/debugger/qdb/render/render.py)
- [qiling/debugger/qdb/render/render_arm.py](qiling/debugger/qdb/render/render_arm.py)
- [qiling/debugger/qdb/render/render_x86.py](qiling/debugger/qdb/render/render_x86.py)
- [qiling/debugger/qdb/utils.py](qiling/debugger/qdb/utils.py)
- [qiling/os/mapper.py](qiling/os/mapper.py)
- [qiling/os/path.py](qiling/os/path.py)
- [tests/test_pathutils.py](tests/test_pathutils.py)

</details>



## Overview

The Qiling Framework provides sophisticated debugging capabilities that enable developers to analyze, troubleshoot, and understand binary execution behavior. This page documents the debugging subsystems available in Qiling and how they can be integrated into the emulation workflow.

Qiling offers multiple debugging interfaces to accommodate different debugging workflows and requirements:

1. **QDB** - A built-in command-line debugger with interactive features
2. **GDB integration** - Remote debugging capability via GDB protocol
3. **IDA Pro Plugin** - Visual debugging integration with IDA Pro

For more detailed information about specific debuggers, refer to [QDB Debugger](#6.1) and [GDB Integration](#6.2).

Sources: [qiling/debugger/qdb/qdb.py:47-48](), [qiling/debugger/gdb/gdb.py:68-69]()

## Architecture Overview

The debugging functionality in Qiling is designed as a modular system that integrates with the core emulation engine. The following diagram illustrates how the debugging components interact with the rest of the Qiling framework:

```mermaid
graph TD
    subgraph "Qiling Core"
        QilingClass["Qiling Class"]
        MemoryManager["Memory Manager"]
        ArchitectureLayer["Architecture Layer"]
        OsLayer["OS Layer"]
    end

    subgraph "Debugging Subsystem"
        QlDebugger["QlDebugger (Abstract Base Class)"]
        QlDebugger --> QlQdb["QlQdb (Built-in Debugger)"]
        QlDebugger --> QlGdb["QlGdb (GDB Server)"]
        
        QlQdb --> ContextRender["Context Render"]
        QlQdb --> SnapshotManager["Snapshot Manager"]
        QlQdb --> BranchPredictor["Branch Predictor"]
        QlQdb --> MemoryManager2["Memory Manager (Debug)"]
        QlQdb --> AddressMarker["Address Marker"]
        
        QlGdb --> GdbSerialConn["GDB Serial Connection"]
        QlGdb --> QlGdbUtils["GDB Utilities"]
        QlGdb --> QlGdbFeatures["Architecture Features"]
    end
    
    QilingClass --> QlDebugger
    OsLayer --> QlDebugger
    ArchitectureLayer --> ContextRender
    MemoryManager --> MemoryManager2
```

Sources: [qiling/debugger/qdb/qdb.py:47-62](), [qiling/debugger/gdb/gdb.py:68-118](), [qiling/debugger/qdb/utils.py:115-162]()

## Debugger Abstract Interface

Qiling provides an abstract base class `QlDebugger` that defines the common interface for all debugger implementations. This abstraction allows for consistent interaction with the core emulation system regardless of the specific debugging method used.

```mermaid
classDiagram
    class QlDebugger {
        <<abstract>>
        +run()
    }
    
    QlDebugger <|-- QlQdb
    QlDebugger <|-- QlGdb
    
    class QlQdb {
        +bp_list: dict
        +marker: AddressMarker
        +run()
        +interactive()
        +do_step_in()
        +do_step_over()
        +do_continue()
        +do_breakpoint()
        +do_context()
        +do_examine()
    }
    
    class QlGdb {
        +ip: str
        +port: int
        +gdb: QlGdbUtils
        +features: QlGdbFeatures
        +run()
    }
```

Sources: [qiling/debugger/qdb/qdb.py:47-48](), [qiling/debugger/gdb/gdb.py:68-69]()

## QDB - Built-in Debugger

QDB (Qiling Debugger) is the native debugger built into the Qiling Framework. It provides a command-line interface similar to GDB for interactive debugging.

### Key Features

- Interactive command prompt
- Breakpoint management
- Step-by-step execution control
- CPU register and memory examination/modification
- Disassembly of code
- Record/replay debugging
- Script support for automated debugging

### QDB Architecture

```mermaid
graph TD
    subgraph "QDB Components"
        QlQdb["QlQdb Class"] --> BPHandler["Breakpoint Handler"]
        QlQdb --> Renderer["Context Renderer"]
        QlQdb --> MemMgr["Memory Manager"]
        QlQdb --> Snapshot["Snapshot System"]
        QlQdb --> CmdProcessor["Command Processor"]
        
        Renderer --> ArchSpecific["Architecture Specific Renderers"]
        ArchSpecific --> X86Render["X86 Renderer"]
        ArchSpecific --> ARM64Render["ARM64 Renderer"]
        ArchSpecific --> MIPSRender["MIPS Renderer"]
        
        Snapshot --> SnapState["State Management"]
        Snapshot --> SnapDiff["Differential Snapshots"]
        
        BPHandler --> BPTypes["Breakpoint Types"]
        BPTypes --> RegularBP["Regular Breakpoints"]
        BPTypes --> TempBP["Temporary Breakpoints"]
    end
```

Sources: [qiling/debugger/qdb/qdb.py:53-107](), [qiling/debugger/qdb/utils.py:164-337](), [qiling/debugger/qdb/render/render.py:25-169]()

### Command Interface

QDB provides a comprehensive set of commands for interacting with the debugger. These commands follow a syntax similar to GDB:

| Command | Shorthand | Description |
|---------|-----------|-------------|
| run | r | Launch or continue Qiling instance |
| step_in | s | Execute one instruction and enter subroutines |
| step_over | n | Execute one instruction without entering subroutines |
| continue | c | Continue execution from current address |
| breakpoint | b | Set breakpoint at specified address |
| context | - | Display context information (registers, stack, code) |
| examine | x | Examine memory content in various formats |
| set | - | Set register value |
| start | - | Restore Qiling instance to initial state |
| backward | p | Step backward (if record/replay is enabled) |
| jump | j | Seek to a specific memory location |
| show | - | Display runtime information |
| script | - | Load and execute a debugging script |
| quit | q | Exit debugger and stop emulation |

Sources: [qiling/debugger/qdb/qdb.py:209-631]()

### Memory Examination

The QDB debugger offers memory examination capabilities similar to GDB using the `examine` command:

```
x/FMT ADDRESS
```

Where:
- Format letter (F): o(octal), x(hex), d(decimal), u(unsigned), t(binary), f(float), a(address), i(instruction), c(char), s(string), z(zero-padded hex)
- Size letter (M): b(byte), h(halfword), w(word), g(giant/8 bytes)
- Count (T): Number of items to display

Examples:
- `x/4wx 0x41414141` - Print 4 words starting at 0x41414141 in hex format
- `x/i $pc` - Disassemble instruction at current program counter

Sources: [qiling/debugger/qdb/qdb.py:356-366](), [qiling/debugger/qdb/memory.py:108-202]()

### Record/Replay Debugging

QDB features a powerful record/replay mechanism that allows recording execution state at each step and rewinding to previous states:

```mermaid
sequenceDiagram
    participant User as User
    participant QDB as QlQdb
    participant SM as SnapshotManager
    participant Ql as Qiling Instance
    
    User->>QDB: Initialize with rr=True
    QDB->>SM: Create SnapshotManager
    
    User->>QDB: Step forward (s/n command)
    QDB->>SM: Save current state (snapshot)
    SM->>Ql: Get current state
    Ql-->>SM: Return state
    SM->>SM: Store differential state
    QDB->>Ql: Execute step
    
    User->>QDB: Step backward (p command)
    QDB->>SM: Restore previous state
    SM->>Ql: Apply differential state
    Ql-->>QDB: State restored
    QDB-->>User: Display context
```

The snapshot mechanism creates differential snapshots rather than complete copies of the entire state, making it memory-efficient while still allowing full state rewinding.

Sources: [qiling/debugger/qdb/qdb.py:299-313](), [qiling/debugger/qdb/utils.py:165-338]()

## GDB Integration

Qiling provides integration with the GNU Debugger (GDB) through a GDB server implementation that allows remote debugging of emulated binaries.

### GDB Server Architecture

```mermaid
graph TD
    subgraph "GDB Server Components"
        QlGdb["QlGdb Class"] --> GdbSerialConn["GDB Serial Connection"]
        QlGdb --> ProtocolHandlers["Protocol Handlers"]
        QlGdb --> QlGdbUtils["GDB Utilities"]
        QlGdb --> QlGdbFeatures["Architecture Features"]
        
        GdbSerialConn --> SocketHandler["Socket Communication"]
        GdbSerialConn --> PacketParser["Packet Parser"]
        
        ProtocolHandlers --> MemHandlers["Memory Commands"]
        ProtocolHandlers --> RegHandlers["Register Commands"]
        ProtocolHandlers --> BpHandlers["Breakpoint Commands"]
        ProtocolHandlers --> CtrlHandlers["Control Flow Commands"]
        
        QlGdbFeatures --> XmlGenerator["XML Target Description"]
    end
```

Sources: [qiling/debugger/gdb/gdb.py:68-118](), [qiling/debugger/gdb/gdb.py:785-988]()

### GDB Protocol Support

The GDB server implementation in Qiling supports the following GDB Remote Serial Protocol features:

| Command | Description |
|---------|-------------|
| `?` | Query target status |
| `c` | Continue execution |
| `g` | Read registers |
| `G` | Write registers |
| `m` | Read memory |
| `M` | Write memory |
| `p` | Read a specific register |
| `P` | Write a specific register |
| `Z` | Insert breakpoint |
| `z` | Remove breakpoint |
| `s` | Single step |
| `X` | Write binary data to memory |
| `qSupported` | Query supported features |
| `qXfer` | Transfer data (features, memory, etc.) |

The server also supports architecture-specific register mappings through XML target descriptions, allowing GDB to correctly interpret register data for different architectures.

Sources: [qiling/debugger/gdb/gdb.py:740-761](), [qiling/debugger/gdb/gdb.py:172-574]()

### Using GDB with Qiling

To use GDB with Qiling, you need to:

1. Initialize the GDB server in your Qiling script
2. Connect to the server using a GDB client

Example initialization:

```python
from qiling import Qiling
from qiling.debugger.gdb import QlGdb

# Initialize Qiling
ql = Qiling(["path/to/binary"], "path/to/rootfs")

# Start GDB server on localhost:9999
debugger = QlGdb(ql, ip="127.0.0.1", port=9999)
debugger.run()
```

Then connect from GDB client:

```
gdb -q /path/to/binary
(gdb) target remote localhost:9999
```

Sources: [qiling/debugger/gdb/gdb.py:72-73](), [qiling/debugger/gdb/gdb.py:123-782]()

## Architecture-Specific Debugging Support

Qiling's debugging system provides specialized support for different CPU architectures, adapting the debugging experience to the architecture being emulated.

### Architecture-Specific Components

```mermaid
graph TD
    subgraph "Architecture Support"
        ArchBase["Architecture Base"] --> X86Arch["X86 Architecture"]
        ArchBase --> ARMArch["ARM Architecture"] 
        ArchBase --> MIPSArch["MIPS Architecture"]
        ArchBase --> CortexMArch["Cortex-M Architecture"]
        ArchBase --> X8664Arch["X86_64 Architecture"]
        
        ContextBase["Context Rendering Base"] --> X86Render["X86 Renderer"]
        ContextBase --> ARMRender["ARM Renderer"]
        ContextBase --> MIPSRender["MIPS Renderer"]
        ContextBase --> CortexMRender["Cortex-M Renderer"]
        ContextBase --> X8664Render["X86_64 Renderer"]
        
        BPBase["Branch Prediction Base"] --> X86BP["X86 Predictor"]
        BPBase --> ARMBP["ARM Predictor"]
        BPBase --> MIPSBP["MIPS Predictor"]
        BPBase --> CortexMBP["Cortex-M Predictor"]
        BPBase --> X8664BP["X86_64 Predictor"]
    end
```

Each architecture implementation provides specialized functionality for:

1. **Register management** - Architecture-specific register sets and naming conventions
2. **Instruction parsing** - Variable-length instructions (x86) vs fixed-length (ARM/MIPS)
3. **Context display** - Showing registers and flags in an architecture-appropriate format
4. **Branch prediction** - Understanding branch instructions for proper step-over functionality

Sources: [qiling/debugger/qdb/arch/arch.py:12-34](), [qiling/debugger/qdb/arch/arch_arm.py:10-106](), [qiling/debugger/qdb/arch/arch_mips.py:10-32](), [qiling/debugger/qdb/arch/arch_x86.py:10-47](), [qiling/debugger/qdb/render/render_arm.py:11-75](), [qiling/debugger/qdb/render/render_x86.py:11-68]()

## Integration with Qiling Filesystem

The debugging system integrates with Qiling's file system mapping to support debugging operations that require file system access:

```mermaid
graph TD
    subgraph "Filesystem Integration"
        QlFsMapper["QlFsMapper"] --> VirtualPath["Virtual Path Handling"]
        QlFsMapper --> HostPath["Host Path Resolution"]
        
        GdbServer["GDB Server"] --> QlFsMapper
        GdbServer --> VFileOps["Virtual File Operations"]
        
        QlOsPath["QlOsPath"] --> PathConversion["Path Conversion"]
        PathConversion --> VirtualToHost["Virtual to Host"]
        PathConversion --> HostToVirtual["Host to Virtual"]
        
        VFileOps --> ProcFS["Proc Filesystem Emulation"]
    end
```

This integration enables:

1. GDB to access files in the emulated environment
2. Debug information to be read from the emulated filesystem
3. Mapping of virtual paths to host paths for file operations

Sources: [qiling/os/mapper.py:64-259](), [qiling/os/path.py:14-365](), [qiling/debugger/gdb/gdb.py:573-642]()

## Usage Examples

### Using QDB Debugger

```python
from qiling import Qiling
from qiling.debugger import QlQdb

# Initialize Qiling
ql = Qiling(["path/to/binary"], "path/to/rootfs")

# Start QDB at entry point
debugger = QlQdb(ql)
ql.debugger = debugger

# Start emulation with debugger attached
ql.run()
```

This will start the interactive QDB shell where you can use commands like:
- `s` - Step into next instruction
- `n` - Step over next instruction
- `c` - Continue execution
- `b 0x12345678` - Set breakpoint at address
- `x/10wx $esp` - Examine 10 words from stack pointer

### Using GDB Server

```python
from qiling import Qiling
from qiling.debugger.gdb import QlGdb

# Initialize Qiling
ql = Qiling(["path/to/binary"], "path/to/rootfs")

# Start GDB server at entry point
debugger = QlGdb(ql, ip="127.0.0.1", port=9999)
ql.debugger = debugger

# Start emulation with debugger attached
ql.run()
```

Then in a separate terminal, connect with GDB:

```
$ gdb -q path/to/binary
(gdb) target remote 127.0.0.1:9999
(gdb) break main
(gdb) continue
```

Sources: [qiling/debugger/qdb/qdb.py:210-231](), [qiling/debugger/gdb/gdb.py:123-126]()

---

# Page: QDB Debugger

# QDB Debugger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiling/arch/cortex_m_const.py](qiling/arch/cortex_m_const.py)
- [qiling/debugger/qdb/arch/arch.py](qiling/debugger/qdb/arch/arch.py)
- [qiling/debugger/qdb/arch/arch_arm.py](qiling/debugger/qdb/arch/arch_arm.py)
- [qiling/debugger/qdb/arch/arch_mips.py](qiling/debugger/qdb/arch/arch_mips.py)
- [qiling/debugger/qdb/arch/arch_x86.py](qiling/debugger/qdb/arch/arch_x86.py)
- [qiling/debugger/qdb/const.py](qiling/debugger/qdb/const.py)
- [qiling/debugger/qdb/context.py](qiling/debugger/qdb/context.py)
- [qiling/debugger/qdb/memory.py](qiling/debugger/qdb/memory.py)
- [qiling/debugger/qdb/misc.py](qiling/debugger/qdb/misc.py)
- [qiling/debugger/qdb/qdb.py](qiling/debugger/qdb/qdb.py)
- [qiling/debugger/qdb/render/render.py](qiling/debugger/qdb/render/render.py)
- [qiling/debugger/qdb/render/render_arm.py](qiling/debugger/qdb/render/render_arm.py)
- [qiling/debugger/qdb/render/render_x86.py](qiling/debugger/qdb/render/render_x86.py)
- [qiling/debugger/qdb/utils.py](qiling/debugger/qdb/utils.py)

</details>



QDB is the built-in debugger for the Qiling Framework, providing interactive debugging capabilities for analyzing emulated binaries. While Qiling also supports external debuggers via GDB integration (see [GDB Integration](#6.2)) and the IDA Pro plugin (see [IDA Pro Plugin](#6.3)), QDB offers a self-contained debugging solution with features comparable to GDB.

## Architecture

QDB is designed as a modular system that integrates with Qiling's emulation engine. The debugger hooks into code execution to provide breakpoints, stepping, and inspection capabilities.

```mermaid
graph TD
    subgraph "QlQdb Core System"
        QlQdb["QlQdb Class"]
        QlQdb --> BPList["bp_list (Breakpoints)"]
        QlQdb --> Marker["Address Marker"]
        QlQdb --> MM["Memory Manager"]
        QlQdb --> Predictor["Branch Predictor"]
        QlQdb --> Render["Context Renderer"]
        QlQdb --> RR["SnapshotManager (RR)"]
    end
    
    subgraph "Architecture-Specific Components"
        Predictor --> PredictorX86["BranchPredictorX86"]
        Predictor --> PredictorARM["BranchPredictorARM"]
        Predictor --> PredictorMIPS["BranchPredictorMIPS"]
        Predictor --> PredictorX8664["BranchPredictorX8664"]
        Predictor --> PredictorCORTEX_M["BranchPredictorCORTEX_M"]
        
        Render --> RenderX86["ContextRenderX86"]
        Render --> RenderARM["ContextRenderARM"]
        Render --> RenderMIPS["ContextRenderMIPS"]
        Render --> RenderX8664["ContextRenderX8664"]
        Render --> RenderCORTEX_M["ContextRenderCORTEX_M"]
    end
    
    QlQdb -->|"hooks"| QilingCore["Qiling Instance"]
```

Sources: [qiling/debugger/qdb/qdb.py:47-67](), [qiling/debugger/qdb/utils.py:117-147]()

## Core Components

The QDB Debugger consists of several core components:

1. **QlQdb Class** - The main debugger class that handles commands and controls debugging flow
2. **SnapshotManager** - Manages state snapshots for record/replay debugging
3. **Memory Manager** - Handles memory access and examination
4. **Branch Predictor** - Predicts execution flow for step-over functionality
5. **Context Renderer** - Displays registers, stack, and disassembly information
6. **Address Marker** - Manages symbolic names for addresses

### Initialization Flow

When initializing QDB, the following sequence occurs:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant QlQdb as "QlQdb"
    participant Qiling as "Qiling Instance"
    participant Components as "Debugger Components"
    
    User->>QlQdb: Initialize(ql, init_hook, rr)
    QlQdb->>Components: Initialize components
    QlQdb->>Qiling: Hook code execution
    note over QlQdb,Qiling: Install breakpoint handler
    
    alt Initial hooks provided
        QlQdb->>QlQdb: Set breakpoints at init_hook addresses
    end
    
    alt Script provided
        QlQdb->>QlQdb: run_qdb_script(script)
    else No script
        QlQdb->>QlQdb: Display context
        QlQdb->>User: Interactive prompt
    end
```

Sources: [qiling/debugger/qdb/qdb.py:52-73](), [qiling/debugger/qdb/qdb.py:75-147]()

## Basic Usage

The QDB debugger can be initialized with a Qiling instance:

```python
from qiling import Qiling
from qiling.debugger.qdb import QlQdb

# Initialize Qiling
ql = Qiling(["./binary"], "./rootfs")

# Start the debugger
# Optional: provide initial hooks to stop at specific addresses
# Optional: enable record/replay with rr=True
QlQdb(ql, init_hook=["0x8048000"], rr=False)
```

## Debugging Commands

QDB provides a comprehensive set of commands for controlling and inspecting emulation:

| Command | Alias | Description |
|---------|-------|-------------|
| `run` | `r` | Launch or restart emulation |
| `step_in` | `s` | Execute one instruction, entering subroutines |
| `step_over` | `n` | Execute one instruction, skipping over subroutines |
| `continue` | `c` | Continue execution until next breakpoint or program end |
| `breakpoint` | `b` | Set breakpoint at specified address |
| `examine` | `x` | Examine memory using GDB-style format specifiers |
| `set` | | Modify register values |
| `context` | | Display current execution context |
| `jump` | `j` | Seek to a specific address |
| `mark` | `m` | Create a symbolic name for an address |
| `show_args` | `a` | Show function arguments at current location |
| `show` | | Display runtime information (memory maps, breakpoints, etc.) |
| `backward` | `p` | Step backward (requires record/replay enabled) |
| `script` | | Run a QDB script file |
| `quit` | `q` | Exit debugger and stop emulation |

Sources: [qiling/debugger/qdb/qdb.py:231-631]()

### Memory Examination

QDB provides GDB-style memory examination using the `examine` command:

```
x/FMT ADDRESS
```

Where:
- `FMT` specifies count, format, and size (e.g., `4wx` for 4 word-sized hex values)
- Format letters: `o` (octal), `x` (hex), `d` (decimal), `u` (unsigned), `t` (binary), `f` (float), `a` (address), `i` (instruction), `c` (char), `s` (string), `z` (zero-padded hex)
- Size letters: `b` (byte), `h` (halfword), `w` (word), `g` (giant/8-bytes)
- `ADDRESS` can be a numeric value or register reference (e.g., `$sp+0xc`)

Sources: [qiling/debugger/qdb/qdb.py:356-366](), [qiling/debugger/qdb/memory.py:107-204]()

## Architecture Support

QDB includes specialized support for different CPU architectures, handled by architecture-specific renderers and branch predictors:

```mermaid
classDiagram
    class ContextRender {
        <<abstract>>
        +context_reg()
        +context_stack()
        +context_asm()
        +render_regs_dump()
        +render_stack_dump()
        +render_assembly()
    }
    
    class Arch {
        <<abstract>>
        +regs
        +arch_insn_size
        +read_insn()
    }
    
    class BranchPredictor {
        <<abstract>>
        +predict()
        +disasm()
    }
    
    ContextRender <|-- ContextRenderX86
    ContextRender <|-- ContextRenderX8664
    ContextRender <|-- ContextRenderARM
    ContextRender <|-- ContextRenderMIPS
    ContextRender <|-- ContextRenderCORTEX_M
    
    Arch <|-- ArchX86
    Arch <|-- ArchX8664
    Arch <|-- ArchARM
    Arch <|-- ArchMIPS
    Arch <|-- ArchCORTEX_M
    
    BranchPredictor <|-- BranchPredictorX86
    BranchPredictor <|-- BranchPredictorX8664
    BranchPredictor <|-- BranchPredictorARM
    BranchPredictor <|-- BranchPredictorMIPS
    BranchPredictor <|-- BranchPredictorCORTEX_M
```

Sources: [qiling/debugger/qdb/render/render.py:170-240](), [qiling/debugger/qdb/arch/arch.py:12-35](), [qiling/debugger/qdb/utils.py:117-147]()

Architecture-specific features include:
- **ARM/Cortex-M**: Thumb mode support, CPSR flag display
- **MIPS**: Delay slot handling, branch prediction
- **x86/x86-64**: Variable instruction length handling, EFLAGS display

Sources: [qiling/debugger/qdb/arch/arch_arm.py:10-101](), [qiling/debugger/qdb/render/render_arm.py:11-75]()

## Advanced Features

### Record and Replay Debugging

When initialized with `rr=True`, QDB enables record/replay debugging through its SnapshotManager:

```python
# Enable record/replay
QlQdb(ql, rr=True)
```

This allows:
1. Stepping backward through execution (`backward`/`p` command)
2. Differential state snapshots to minimize memory usage
3. State restoration to previous execution points

The SnapshotManager captures register and memory differences between states, making it efficient for longer debugging sessions.

Sources: [qiling/debugger/qdb/utils.py:165-338](), [qiling/debugger/qdb/qdb.py:299-313]()

### Function Argument Analysis

The `show_args` command allows inspection of function arguments at call sites:

```
Qdb> a
Qdb> show_args 4  # Show 4 arguments
```

QDB automatically detects architecture-specific calling conventions and displays:
- Register-based arguments
- Stack-based arguments
- A mix of both for architectures like x86-64

Sources: [qiling/debugger/qdb/qdb.py:463-549]()

### Scripting Support

QDB supports automation through script files:

```
Qdb> script path/to/script.qdb
```

Script files contain QDB commands that are executed sequentially, allowing for automated debugging sessions and reproducible analysis workflows.

Sources: [qiling/debugger/qdb/qdb.py:580-589](), [qiling/debugger/qdb/utils.py:149-162]()

## Implementation Details

### Breakpoint Management

QDB uses a `bp_list` dictionary to track breakpoints. When code execution hits a breakpoint address, the breakpoint handler triggers and stops execution.

Two types of breakpoints are supported:
- `Breakpoint`: Standard breakpoint that persists until manually removed
- `TempBreakpoint`: Automatically removed once hit (used internally for step operations)

Sources: [qiling/debugger/qdb/qdb.py:315-342](), [qiling/debugger/qdb/misc.py:44-59]()

### Context Display

The context display provides a comprehensive view of the current execution state:

1. **Registers** - Shows all architecture-specific registers with changed values highlighted
2. **Stack** - Displays memory contents around the stack pointer
3. **Disassembly** - Shows instructions around the current execution point, with branch prediction indicators

Each architecture has specialized rendering to show relevant information (e.g., EFLAGS for x86, CPSR for ARM).

Sources: [qiling/debugger/qdb/qdb.py:399-407](), [qiling/debugger/qdb/render/render.py:170-240]()

## Conclusion

QDB provides a powerful built-in debugging solution for the Qiling Framework, enabling detailed analysis of emulated binaries across different architectures. Its interactive interface combined with advanced features like record/replay debugging make it a versatile tool for reverse engineering and binary analysis tasks.

---

# Page: GDB Integration

# GDB Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiling/debugger/gdb/gdb.py](qiling/debugger/gdb/gdb.py)
- [qiling/debugger/gdb/utils.py](qiling/debugger/gdb/utils.py)
- [qiling/os/mapper.py](qiling/os/mapper.py)
- [qiling/os/path.py](qiling/os/path.py)
- [tests/test_pathutils.py](tests/test_pathutils.py)

</details>



This page documents the GDB integration feature in Qiling Framework, which allows users to debug emulated binaries using standard GDB clients. For information about Qiling's built-in debugger, see [QDB Debugger](#6.1).

## Overview

The Qiling Framework includes a GDB server implementation that supports remote debugging via the GDB Remote Protocol. This enables developers to use familiar debugging tools like GDB to analyze, debug, and understand binaries during emulation. The GDB server handles communication between the GDB client and Qiling's emulation environment, providing access to memory, registers, and execution control features.

Sources: [qiling/debugger/gdb/gdb.py:67-783]()

## Architecture

### GDB Server Architecture

```mermaid
graph TD
    subgraph "GDB Client Side"
        A["GDB Client"]
    end

    subgraph "Qiling Framework"
        B["QlGdb"]
        C["GdbSerialConn"]
        D["QlGdbUtils"]
        E["QlGdbFeatures"]
        F["Qiling Core"]

        B -->|"uses"| C
        B -->|"uses"| D
        B -->|"uses"| E
        B -->|"interfaces with"| F
        D -->|"controls execution"| F
    end

    A <-->|"GDB Remote Protocol"| C
```

The GDB integration in Qiling consists of several key components:

1. **QlGdb**: The main GDB server implementation that inherits from `QlDebugger` and provides the debugging interface.
2. **GdbSerialConn**: Handles the socket connection and GDB protocol communication, including packet parsing, checksum verification, and response formatting.
3. **QlGdbUtils**: Provides utility functions for breakpoint management and execution control.
4. **QlGdbFeatures**: Handles target architecture information presented to GDB clients via XML definitions.

Sources: [qiling/debugger/gdb/gdb.py:68-783](), [qiling/debugger/gdb/utils.py:16-87]()

### Communication Flow

```mermaid
sequenceDiagram
    participant GDBClient as "GDB Client"
    participant QlGdb as "QlGdb Server"
    participant Emulation as "Qiling Emulation"
    
    GDBClient->>QlGdb: Connect to server
    QlGdb->>Emulation: Set initial breakpoint at entry point
    
    loop Command-Response Cycle
        GDBClient->>QlGdb: Send GDB command packet
        QlGdb->>QlGdb: Verify checksum
        QlGdb->>QlGdb: Parse command
        
        alt Read Memory
            QlGdb->>Emulation: Read from emulated memory
            Emulation-->>QlGdb: Return memory data
        else Write Memory
            QlGdb->>Emulation: Write to emulated memory
        else Get Registers
            QlGdb->>Emulation: Read register values
            Emulation-->>QlGdb: Return register values
        else Set Registers
            QlGdb->>Emulation: Write register values
        else Continue Execution
            QlGdb->>Emulation: Resume execution
            Emulation-->>QlGdb: Report stop reason
        else Single Step
            QlGdb->>Emulation: Execute one instruction
            Emulation-->>QlGdb: Report stop reason
        else Set Breakpoint
            QlGdb->>QlGdb: Add address to breakpoint list
        end
        
        QlGdb-->>GDBClient: Send response packet
    end
```

The GDB server establishes a socket connection and waits for GDB client commands, which are then processed and turned into appropriate actions on the emulated system.

Sources: [qiling/debugger/gdb/gdb.py:724-782](), [qiling/debugger/gdb/gdb.py:785-988]()

## Implementation Details

### GDB Protocol Support

The GDB server implements the GDB Remote Protocol, which consists of command packets exchanged between the client and server. The server processes these commands and performs the corresponding actions on the emulated environment.

Key components of the protocol implementation:

1. **Packet Handling**: Processes packets following the format `$<data>#<checksum>`, verifying the checksum and extracting the command data.
2. **Command Handlers**: Maps GDB command codes to handler functions that implement the command logic.
3. **Run-Length Encoding**: Implements RLE encoding/decoding for efficient protocol communication.

The server supports a wide range of GDB commands, including:

| Command | Function | Handler |
|---------|----------|---------|
| `c` | Continue execution | `handle_c` |
| `s` | Single step | `handle_s` |
| `m` | Read memory | `handle_m` |
| `M` | Write memory | `handle_M` |
| `g` | Read all registers | `handle_g` |
| `G` | Write all registers | `handle_G` |
| `p` | Read register by index | `handle_p` |
| `P` | Write register by index | `handle_P` |
| `Z` | Insert breakpoint | `handle_Z` |
| `z` | Remove breakpoint | `handle_z` |
| `q` | General query | `handle_q` |
| `v` | Verbose commands | `handle_v` |

Sources: [qiling/debugger/gdb/gdb.py:740-762](), [qiling/debugger/gdb/gdb.py:824-988]()

### Breakpoint Handling

The GDB server supports software breakpoints through the `QlGdbUtils` class. Breakpoints are managed in a set, and when the emulated program hits a breakpoint, execution is halted and control is returned to the GDB client.

The breakpoint system works as follows:

1. When started, a hook is set at the entry point to initialize the debugging system.
2. A code hook is installed to check addresses during execution for breakpoints.
3. When execution hits a breakpoint address, the emulation is halted, and the GDB client is notified.
4. The client can then examine memory, registers, or control execution.

Sources: [qiling/debugger/gdb/utils.py:16-87]()

### Memory Access and File System Integration

The GDB server provides access to the emulated memory through the `m` and `M` commands. It also supports file operations through the `vFile` commands, which allow the GDB client to access files in the emulated file system.

The file system access is implemented using Qiling's filesystem mapper (`QlFsMapper`), which translates between virtual paths in the emulated system and host paths.

Sources: [qiling/debugger/gdb/gdb.py:295-326](), [qiling/debugger/gdb/gdb.py:572-643](), [qiling/os/mapper.py:64-236]()

## Usage

### Starting the GDB Server

To integrate GDB debugging in your Qiling script, instantiate the `QlGdb` class and call its `run` method:

```python
from qiling import Qiling
from qiling.debugger.gdb import QlGdb

# Create Qiling instance
ql = Qiling(["path/to/binary"], "path/to/rootfs")

# Set up GDB server (default IP: 127.0.0.1, default port: 9999)
gdb = QlGdb(ql, ip="127.0.0.1", port=9999)

# Start the GDB server
gdb.run()
```

### Connecting with GDB Client

To connect to the Qiling GDB server from a GDB client, use the `target remote` command:

```
$ gdb -q /path/to/binary
(gdb) target remote 127.0.0.1:9999
```

After connecting, you can use standard GDB commands to debug the emulated program:

- Set breakpoints with `break` or `b`
- Continue execution with `continue` or `c`
- Step through code with `step` or `s`
- Examine memory with `x`
- View/modify registers with `info registers` and `set`

Sources: [qiling/debugger/gdb/gdb.py:72-123]()

## Advanced Features

### Target Description

The GDB server provides XML target descriptions to the GDB client, allowing it to understand the architecture specifics:

- Register sets
- Register names and sizes
- Memory mapping information

This enables GDB to properly display register values and architecture-specific information.

### Signal Emulation

The GDB server maps Unicorn Engine errors to appropriate UNIX signals that GDB understands:

| Unicorn Error | GDB Signal |
|---------------|------------|
| UC_ERR_READ_UNMAPPED | SIGSEGV |
| UC_ERR_WRITE_UNMAPPED | SIGSEGV |
| UC_ERR_FETCH_UNMAPPED | SIGSEGV |
| UC_ERR_WRITE_PROT | SIGSEGV |
| UC_ERR_READ_PROT | SIGSEGV |
| UC_ERR_FETCH_PROT | SIGSEGV |
| UC_ERR_READ_UNALIGNED | SIGBUS |
| UC_ERR_WRITE_UNALIGNED | SIGBUS |
| UC_ERR_FETCH_UNALIGNED | SIGBUS |
| UC_ERR_INSN_INVALID | SIGILL |

This mapping provides a familiar environment for GDB users when dealing with emulation errors.

Sources: [qiling/debugger/gdb/gdb.py:227-241]()

### /proc Filesystem Emulation

The GDB server provides a partial emulation of the `/proc` filesystem to support GDB's features that rely on accessing process information through `/proc`:

- Maps `/proc/self/maps` to provide memory mapping information
- Supports the special magic PID 42000 used by GDB for remote debugging

This allows GDB to display accurate memory mapping information and support other features that rely on `/proc` access.

Sources: [qiling/debugger/gdb/gdb.py:583-623]()

## Limitations

While the Qiling GDB integration supports most common debugging features, there are some limitations:

1. **Watchpoints**: Hardware watchpoints are not currently supported
2. **Multithreading**: Limited support for multithreaded debugging
3. **Shared Libraries**: Limited support for debugging shared libraries

For advanced debugging features not available through GDB integration, consider using the [QDB Debugger](#6.1), which is designed specifically for Qiling.

---

# Page: IDA Pro Plugin

# IDA Pro Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiling/extensions/idaplugin/__init__.py](qiling/extensions/idaplugin/__init__.py)
- [qiling/extensions/idaplugin/qilingida.py](qiling/extensions/idaplugin/qilingida.py)
- [qiling/extensions/idaplugin/readme.md](qiling/extensions/idaplugin/readme.md)

</details>



This page documents the IDA Pro Plugin for the Qiling Framework, which enables direct binary emulation, debugging, and analysis capabilities within IDA Pro. For information about other debugger integrations, see [GDB Integration](#6.2) and [QDB Debugger](#6.1).

## Introduction

The Qiling IDA Pro Plugin provides a seamless bridge between IDA Pro's powerful static analysis capabilities and Qiling Framework's dynamic emulation engine. This integration allows reverse engineers to:

- Emulate binaries directly within the IDA Pro interface 
- Visualize and manipulate registers, memory, and stack during emulation
- Step through code execution with full control
- Save and restore emulation states
- Perform control flow analysis with visual feedback

The plugin supports all architectures and operating systems supported by the Qiling Framework, including x86, x86_64, ARM, ARM64, and MIPS.

Sources: [qiling/extensions/idaplugin/qilingida.py:1-5]()

## Architecture

The plugin integrates with IDA Pro's API while leveraging the Qiling Framework's emulation capabilities:

```mermaid
flowchart TB
    subgraph "IDA Pro"
        IDA_API["IDA Python API"]
        IDA_UI["IDA UI"]
    end
    
    subgraph "Qiling IDA Plugin"
        Plugin["QlEmuPlugin"]
        Wrapper["QlEmuQiling"]
        Views["Custom Views<br>(Registers, Stack, Memory)"]
        Dialogs["Dialog Classes"]
        Utils["Utility Classes"]
    end
    
    subgraph "Qiling Framework"
        Core["Qiling Core"]
        Arch["Architecture Layer"]
        OS["OS Layer"]
        MM["Memory Management"]
    end
    
    IDA_API <--> Plugin
    IDA_UI <--> Views
    IDA_UI <--> Dialogs
    Plugin <--> Wrapper
    Wrapper <--> Core
    Core <--> Arch
    Core <--> OS
    Core <--> MM
```

Sources: [qiling/extensions/idaplugin/qilingida.py:972-1030](), [qiling/extensions/idaplugin/qilingida.py:44-57]()

## Core Components

The plugin is structured around several key components that handle different aspects of the integration:

```mermaid
classDiagram
    class QlEmuPlugin {
        +qlemu: QlEmuQiling
        +qlemuregview: QlEmuRegView
        +qlemustackview: QlEmuStackView
        +qlemumemview: dict
        +init()
        +run()
        +term()
        +ql_start()
        +ql_continue()
        +ql_step()
        +ql_run_to_here()
    }
    
    class QlEmuQiling {
        +path: str
        +rootfs: str
        +ql: Qiling
        +status: dict
        +start()
        +run()
        +set_reg()
        +save()
        +load()
        +ql_addr_from_ida()
        +ida_addr_from_ql_addr()
    }
    
    class QlEmuRegView {
        +SetReg()
        +OnPopupMenu()
    }
    
    class QlEmuStackView {
        +SetStack()
    }
    
    class QlEmuMemView {
        +SetMem()
    }
    
    class IDA {
        +get_function()
        +set_color()
        +get_block()
        +get_instruction()
        +get_bytes()
    }
    
    QlEmuPlugin --> QlEmuQiling: uses
    QlEmuPlugin --> QlEmuRegView: creates
    QlEmuPlugin --> QlEmuStackView: creates
    QlEmuPlugin --> QlEmuMemView: creates
    QlEmuPlugin ..> IDA: uses
    QlEmuQiling --> "Qiling": wraps
```

Sources: [qiling/extensions/idaplugin/qilingida.py:877-967](), [qiling/extensions/idaplugin/qilingida.py:972-1030](), [qiling/extensions/idaplugin/qilingida.py:449-569]()

### 1. Plugin Core (QlEmuPlugin)

The `QlEmuPlugin` class is the main entry point that implements IDA Pro's plugin interface and orchestrates all functionality. It:

- Initializes the Qiling emulation environment
- Manages UI actions and menu items
- Controls emulation flow (start, stop, step, etc.)
- Coordinates the various views (registers, stack, memory)

This class is registered with IDA Pro and responds to user actions through menu entries and keyboard shortcuts.

Sources: [qiling/extensions/idaplugin/qilingida.py:971-1032](), [qiling/extensions/idaplugin/qilingida.py:1037-1159]()

### 2. Qiling Wrapper (QlEmuQiling)

The `QlEmuQiling` class provides a bridge between IDA Pro and the Qiling Framework. It:

- Initializes and configures the Qiling object
- Handles address translation between IDA and Qiling
- Manages emulation state (save/load)
- Provides access to Qiling's emulation capabilities

This wrapper simplifies the interaction with Qiling and adapts it to work seamlessly with IDA Pro.

Sources: [qiling/extensions/idaplugin/qilingida.py:877-967]()

### 3. View Classes

The plugin provides custom views for inspecting and modifying the emulation state:

- `QlEmuRegView`: Displays and allows editing of register values
- `QlEmuStackView`: Shows stack content during emulation
- `QlEmuMemView`: Provides a hexadecimal view of memory regions

Each view updates in real-time during emulation to reflect the current state.

Sources: [qiling/extensions/idaplugin/qilingida.py:449-644]()

### 4. Dialog Classes

Several dialog classes handle user interactions:

- `QlEmuSetupDialog`: Configures the Qiling environment
- `QlEmuMemDialog`: Specifies memory regions to view
- `QlEmuRegDialog`: Edits register values
- `QlEmuSaveDialog`/`QlEmuLoadDialog`: Manages state saving/loading

These dialogs provide a user-friendly interface for controlling the emulation.

Sources: [qiling/extensions/idaplugin/qilingida.py:646-797]()

### 5. Utility Classes

Several utility classes provide helper functions:

- `IDA`: Contains utility methods for interacting with IDA Pro APIs
- `QlEmuMisc`: Provides miscellaneous helper functions
- Various enum classes for representing states and values

These utilities abstract away the complexities of the IDA Pro API and provide a more consistent interface for the plugin.

Sources: [qiling/extensions/idaplugin/qilingida.py:63-71](), [qiling/extensions/idaplugin/qilingida.py:72-445](), [qiling/extensions/idaplugin/qilingida.py:800-875]()

## User Interface

The plugin extends IDA Pro's user interface with several custom views and menu items:

```mermaid
flowchart TB
    subgraph "IDA Pro UI"
        MainMenu["Main Menu<br>Qiling Emulator"]
        ContextMenu["Context Menu<br>Qiling Options"]
    end
    
    subgraph "Custom Views"
        RegView["QlEmuRegView<br>Register Values"]
        StackView["QlEmuStackView<br>Stack Content"]
        MemView["QlEmuMemView<br>Memory Content"]
    end
    
    subgraph "Setup Dialogs"
        SetupDlg["QlEmuSetupDialog<br>Configure Rootfs"]
        MemDlg["QlEmuMemDialog<br>Select Memory Range"]
        RegEditDlg["QlEmuRegEditDialog<br>Edit Register Value"]
    end
    
    MainMenu --> SetupDlg
    MainMenu --> RegView
    MainMenu --> StackView
    MainMenu --> MemDlg
    MemDlg --> MemView
    RegView --> RegEditDlg
    ContextMenu --> RegView
    ContextMenu --> StackView
    ContextMenu --> MemView
```

Sources: [qiling/extensions/idaplugin/qilingida.py:449-569](), [qiling/extensions/idaplugin/qilingida.py:571-644](), [qiling/extensions/idaplugin/qilingida.py:646-797]()

## Key Features

### 1. Emulation Control

The plugin provides comprehensive control over the emulation process:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| Start Emulation | Initializes Qiling with the current binary | `ql_start()` |
| Continue | Resumes emulation from current position | `ql_continue()` |
| Step | Executes a single instruction | `ql_step()` |
| Run to Position | Runs until cursor position | `ql_run_to_here()` |
| Run Selection | Emulates only selected code | `ql_run_selection()` |
| Set PC | Sets the program counter to a specific address | `ql_set_pc()` |

Sources: [qiling/extensions/idaplugin/qilingida.py:1037-1159]()

### 2. State Visualization

Multiple views provide insights into the emulation state:

- **Register View**: Shows current values of all registers
- **Stack View**: Displays the stack content around the current stack pointer
- **Memory View**: Shows arbitrary memory regions in hexadecimal format

Sources: [qiling/extensions/idaplugin/qilingida.py:1216-1271]()

### 3. State Management

The plugin allows saving and restoring the complete emulation state:

```mermaid
sequenceDiagram
    participant User
    participant Plugin as "QlEmuPlugin"
    participant Qiling as "Qiling Framework"
    participant File as "Snapshot File"
    
    User->>Plugin: Click "Save State"
    Plugin->>Qiling: save()
    Qiling->>File: Write state to file
    
    User->>Plugin: Click "Load State"
    Plugin->>File: Read state from file
    Plugin->>Qiling: restore()
    Qiling->>Plugin: Update state
    Plugin->>User: Update UI views
```

Sources: [qiling/extensions/idaplugin/qilingida.py:1173-1186]()

### 4. Control Flow Analysis

The plugin includes advanced features for analyzing control flow:

- Color coding of executed code paths
- Identification of real, fake, and return blocks
- Automated detection of conditional branches

Sources: [qiling/extensions/idaplugin/qilingida.py:1323-1351](), [qiling/extensions/idaplugin/qilingida.py:1618-1673]()

## Usage Workflow

A typical usage workflow with the plugin follows these steps:

```mermaid
flowchart TD
    Start["Load Binary in IDA Pro"] --> Setup["Set Up Qiling Environment<br>- Select rootfs<br>- Configure parameters"]
    Setup --> Emulate["Start Emulation"]
    
    Emulate --> Control["Control Emulation<br>- Step<br>- Continue<br>- Run to cursor"]
    
    Control --> ViewState["View State<br>- Registers<br>- Stack<br>- Memory"]
    
    ViewState --> ModifyState["Modify State<br>- Edit registers<br>- Patch memory"]
    
    ModifyState --> Control
    
    Control --> SaveState["Save State<br>for later analysis"]
    
    SaveState --> End["End Emulation<br>or Load State"]
    
    End --> Control
```

Sources: [qiling/extensions/idaplugin/qilingida.py:1037-1215]()

## Address Translation

A key challenge the plugin addresses is translating between IDA Pro's view of memory (based on the original binary's load address) and Qiling's emulated memory space. The plugin maintains mapping information and provides translation methods:

- `ql_addr_from_ida()`: Converts IDA addresses to Qiling addresses
- `ida_addr_from_ql_addr()`: Converts Qiling addresses to IDA addresses

This translation is crucial for features like breakpoints, memory views, and code highlighting.

Sources: [qiling/extensions/idaplugin/qilingida.py:963-967]()

## Integration with IDA Pro API

The plugin extensively uses IDA Pro's Python API to interact with the disassembly, UI, and debugging facilities:

```mermaid
flowchart LR
    subgraph "IDA Pro API"
        IDA_API["IDA Python SDK"]
        idaapi["idaapi"]
        idc["idc"]
        idautils["idautils"]
        ida_kernwin["ida_kernwin"]
    end
    
    subgraph "Plugin Classes"
        IDA_Class["IDA Utility Class"]
        Plugin["QlEmuPlugin"]
        UI_Hooks["UI_Hooks"]
        action_handler["action_handler_t"]
    end
    
    IDA_API --> idaapi
    IDA_API --> idc
    IDA_API --> idautils
    IDA_API --> ida_kernwin
    
    IDA_Class --> idaapi: uses
    IDA_Class --> idc: uses
    IDA_Class --> idautils: uses
    Plugin --> UI_Hooks: inherits
    Plugin --> ida_kernwin: uses
    UI_Hooks --> action_handler: uses
```

The `IDA` utility class wraps many IDA Pro API functions to provide a more consistent interface for the plugin components.

Sources: [qiling/extensions/idaplugin/qilingida.py:17-40](), [qiling/extensions/idaplugin/qilingida.py:72-445]()

## Error Handling and Debugging

The plugin includes comprehensive error handling and debugging facilities:

- Detailed logging with different verbosity levels
- Exception handling during emulation
- Fallback mechanisms for unsupported operations
- User-friendly error messages and dialogs

Sources: [qiling/extensions/idaplugin/qilingida.py:60-61](), [qiling/extensions/idaplugin/qilingida.py:1041-1049]()

## Conclusion

The Qiling IDA Pro Plugin provides a powerful integration between static and dynamic analysis, allowing reverse engineers to leverage both IDA Pro's disassembly capabilities and Qiling's emulation engine. By visualizing register states, memory contents, and execution paths directly within IDA Pro, the plugin streamlines the analysis workflow and provides insights that would be difficult to obtain through static analysis alone.

The modular architecture and extensive use of IDA Pro's API enable a seamless user experience while maintaining the flexibility and power of the underlying Qiling Framework.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [qiling/extensions/coverage/formats/drcov.py](qiling/extensions/coverage/formats/drcov.py)
- [qiling/extensions/coverage/formats/history.py](qiling/extensions/coverage/formats/history.py)
- [qiling/extensions/multitask.py](qiling/extensions/multitask.py)
- [qiling/loader/dos.py](qiling/loader/dos.py)
- [qiling/os/dos/dos.py](qiling/os/dos/dos.py)
- [qiling/os/dos/interrupts/__init__.py](qiling/os/dos/interrupts/__init__.py)
- [qiling/os/dos/interrupts/int10.py](qiling/os/dos/interrupts/int10.py)
- [qiling/os/dos/interrupts/int13.py](qiling/os/dos/interrupts/int13.py)
- [qiling/os/dos/interrupts/int15.py](qiling/os/dos/interrupts/int15.py)
- [qiling/os/dos/interrupts/int16.py](qiling/os/dos/interrupts/int16.py)
- [qiling/os/dos/interrupts/int19.py](qiling/os/dos/interrupts/int19.py)
- [qiling/os/dos/interrupts/int1a.py](qiling/os/dos/interrupts/int1a.py)
- [qiling/os/dos/interrupts/int20.py](qiling/os/dos/interrupts/int20.py)
- [qiling/os/dos/interrupts/int21.py](qiling/os/dos/interrupts/int21.py)
- [qiling/os/qnx/qnx.py](qiling/os/qnx/qnx.py)
- [qiling/profiles/dos.ql](qiling/profiles/dos.ql)
- [tests/test_android.py](tests/test_android.py)
- [tests/test_elf_multithread.py](tests/test_elf_multithread.py)
- [tests/test_history.py](tests/test_history.py)
- [tests/test_macho.py](tests/test_macho.py)
- [tests/test_qnx.py](tests/test_qnx.py)

</details>



This page explores the advanced features that enhance Qiling Framework's capabilities beyond basic binary emulation. These features enable more complex analysis scenarios and provide additional functionality for specialized use cases. For basic emulation capabilities, refer to the [Core Architecture](#2) page.

## Multithreading Support

Qiling Framework provides robust multithreading support, allowing the emulation of concurrent execution in target binaries. This capability is essential for analyzing thread-based applications, networking code, and modern software that leverages parallel execution.

### Architecture Overview

```mermaid
flowchart TD
    subgraph "Multithreading Architecture"
        QilingInstance["Qiling Instance"] --> MultiTaskUnicorn
        MultiTaskUnicorn --> |"schedules"| Task1["Thread/Task 1"]
        MultiTaskUnicorn --> |"schedules"| Task2["Thread/Task 2"]
        MultiTaskUnicorn --> |"schedules"| TaskN["Thread/Task N"]
        
        Task1 --> |"executes on"| SharedEmulator["Shared Emulation Engine"]
        Task2 --> |"executes on"| SharedEmulator
        TaskN --> |"executes on"| SharedEmulator
        
        subgraph "Scheduler Components"
            MultiTaskUnicorn --> NestedCounter["NestedCounter"]
            MultiTaskUnicorn --> TaskManagement["Task Management"]
            TaskManagement --> |"creates"| UnicornTask["UnicornTask"]
            UnicornTask --> |"saves/restores"| Context["Task Context"]
        end
    end
```

Sources: [qiling/extensions/multitask.py:152-391](), [tests/test_elf_multithread.py:71-183]()

### Enabling Multithreading

To enable multithreaded emulation, simply pass the `multithread=True` parameter when creating a Qiling instance:

```python
ql = Qiling([binary_path], rootfs_path, multithread=True)
```

Multithreading is implemented in Qiling using a cooperative multitasking approach with gevent for task scheduling. This allows the framework to emulate threading behavior across various architectures.

### Implementation Details

Qiling's multithreading relies on the following key components:

- **MultiTaskUnicorn**: Extends the Unicorn emulator to support concurrent task execution
- **UnicornTask**: Represents a separate execution thread with its own context
- **Task Scheduling**: Uses gevent to manage task scheduling and context switching

When multithreading is enabled, Qiling creates separate execution contexts for each thread, handling context switching and resource sharing appropriately.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Qiling as "Qiling Framework"
    participant MTUC as "MultiTaskUnicorn"
    participant Tasks as "Thread Tasks"
    participant Unicorn as "Unicorn Engine"
    
    App->>Qiling: Create with multithread=True
    Qiling->>MTUC: Initialize MultiTaskUnicorn
    
    App->>Qiling: ql.run()
    
    Qiling->>MTUC: tasks_start()
    
    loop Thread Scheduling
        MTUC->>Tasks: schedule thread
        Tasks->>Unicorn: execute instructions
        
        alt Thread creates new thread
            Tasks->>MTUC: task_create()
            MTUC-->>Tasks: assign task ID
        end
        
        alt Thread blocks or yields
            Tasks->>MTUC: yield control
            MTUC->>Tasks: schedule next thread
        end
    end
    
    MTUC->>Qiling: emulation complete
    Qiling->>App: return control
```

Sources: [qiling/extensions/multitask.py:20-120](), [qiling/extensions/multitask.py:283-303]()

### Architecture Support

Multithreading is supported across all major architectures in Qiling:

| Architecture | Supported | Tested |
|--------------|-----------|--------|
| x86          | ✓         | ✓      |
| x86-64       | ✓         | ✓      |
| ARM          | ✓         | ✓      |
| ARM64        | ✓         | ✓      |
| MIPS32 (BE)  | ✓         | ✓      |
| MIPS32 (LE)  | ✓         | ✓      |
| ARM BE       | ✓         | Limited|

Sources: [tests/test_elf_multithread.py:71-203]()

### Network and Thread Interaction

Multithreading is particularly useful for emulating network services that require concurrent connections. Qiling supports TCP, UDP, and HTTP server emulation with multithreading:

```python
# Example of running a multithreaded HTTP server emulation
def picohttpd():
    ql = Qiling(['/path/to/httpd', 'port'], '/rootfs', multithread=True)
    ql.run()

picohttpd_thread = threading.Thread(target=picohttpd, daemon=True)
picohttpd_thread.start()
```

Sources: [tests/test_elf_multithread.py:546-637]()

## Code Coverage and Analysis

Qiling provides extensible code coverage tracking capabilities to help analysts understand execution paths and assist with vulnerability research.

### Coverage Architecture

```mermaid
flowchart TD
    subgraph "Coverage Collection Architecture"
        QilingInstance["Qiling Instance"] --> CoverageExtensions["Coverage Extensions"]
        
        CoverageExtensions --> HistoryCoverage["History Coverage"]
        CoverageExtensions --> DrCoverage["DynamoRIO Coverage (drcov)"]
        
        HistoryCoverage --> |"hook_block/hook_code"| BlockExecutionHook["Block/Instruction Hook"]
        DrCoverage --> |"hook_block"| BlockExecutionHook
        
        BlockExecutionHook --> CaptureBlockExecution["Capture Execution"]
        
        CaptureBlockExecution --> FilterAndAnalyze["Filter and Analyze"]
        FilterAndAnalyze --> |"get_ins_only_lib()"| LibrarySpecificCoverage["Library-Specific Coverage"]
        FilterAndAnalyze --> |"get_ins_exclude_lib()"| ExcludeLibraryCoverage["Application-Only Coverage"]
        
        LibrarySpecificCoverage --> Visualization["Coverage Visualization"]
        ExcludeLibraryCoverage --> Visualization
    end
```

Sources: [qiling/extensions/coverage/formats/history.py:13-168](), [qiling/extensions/coverage/formats/drcov.py:21-64]()

### Using History-Based Coverage

The History extension provides a way to track executed instructions or basic blocks during emulation:

```python
from qiling.extensions.coverage.formats.history import History

ql = Qiling(['/path/to/binary'], '/rootfs')
history = History(ql)

# Configure to track basic blocks or instructions
history.track_block_coverage()  # For basic blocks
# OR
history.track_instruction_coverage()  # For individual instructions

ql.run()

# Filter coverage to specific libraries
libc_instructions = history.get_ins_only_lib(".*libc.so.*")
app_instructions = history.get_ins_exclude_lib(".*libc.so.*")
```

The History class provides several useful methods for analyzing coverage:

| Method | Description |
|--------|-------------|
| `track_block_coverage()` | Track basic blocks execution |
| `track_instruction_coverage()` | Track individual instruction execution |
| `get_ins_only_lib(libs)` | Get instructions executed in specific libraries |
| `get_ins_exclude_lib(libs)` | Get instructions excluding specific libraries |
| `get_mem_map_from_addr(ins)` | Get memory map containing a specific instruction |
| `clear_history()` | Clear current execution history |

Sources: [qiling/extensions/coverage/formats/history.py:21-168](), [tests/test_history.py:10-127]()

### DynamoRIO Coverage Format

Qiling also supports the DynamoRIO coverage format (drcov), which is compatible with popular coverage visualization tools like Lighthouse:

```python
from qiling.extensions.coverage.formats.drcov import QlDrCoverage

ql = Qiling(['/path/to/binary'], '/rootfs')
coverage = QlDrCoverage(ql)
coverage.activate()

ql.run()

# Save coverage to a file in drcov format
coverage.dump_coverage('coverage.drcov')
coverage.deactivate()
```

The drcov format records:
- Module information (base addresses, paths)
- Basic block execution data (module ID, start address, size)

Sources: [qiling/extensions/coverage/formats/drcov.py:13-64]()

## Additional Operating System Support

Qiling extends its emulation capabilities to several specialized operating systems beyond mainstream ones.

### DOS Emulation

Qiling provides comprehensive DOS emulation with support for DOS interrupts, memory models, and filesystem operations.

```mermaid
flowchart TD
    subgraph "DOS Emulation Architecture"
        DOSQl["QlOsDos Class"] --> InterruptHandler["Interrupt Handler"]
        DOSQl --> MemoryModel["DOS Memory Model"]
        DOSQl --> DiskEmulation["Disk Emulation"]
        
        InterruptHandler --> INT10["INT 10h (Video)"]
        InterruptHandler --> INT13["INT 13h (Disk)"]
        InterruptHandler --> INT15["INT 15h (System)"]
        InterruptHandler --> INT16["INT 16h (Keyboard)"]
        InterruptHandler --> INT1A["INT 1Ah (Timer)"]
        InterruptHandler --> INT21["INT 21h (DOS Functions)"]
        
        DiskEmulation --> DiskMapping["Disk Mapping"]
        DiskEmulation --> SectorAccess["Sector Access"]
        
        MemoryModel --> SegmentRegisters["Segment:Offset Addressing"]
    end
```

Sources: [qiling/os/dos/dos.py:33-122](), [qiling/os/dos/interrupts/__init__.py:19-35]()

DOS emulation allows running legacy 16-bit DOS applications with support for:

- Video output (INT 10h)
- Keyboard input (INT 16h)
- Disk operations (INT 13h)
- File operations (INT 21h)
- Timer and date services (INT 1Ah)
- Memory and system services (INT 15h)

Example usage:

```python
ql = Qiling(['path/to/dos_program.DOS_COM'], '/rootfs')
ql.run()
```

Supported DOS file formats:
- `.DOS_COM` - Plain DOS COM files
- `.DOS_EXE` - DOS executables with headers
- `.DOS_MBR` - Master Boot Records

Sources: [qiling/loader/dos.py:36-119](), [qiling/profiles/dos.ql:1-13]()

### QNX Support

Qiling provides emulation support for QNX, a real-time operating system:

```python
ql = Qiling(['path/to/qnx_binary'], '/rootfs')
ql.run()
```

QNX support includes:
- QNX-specific syscall handling
- Thread local storage
- Connection management for QNX message passing
- CPU page and system page emulation

Sources: [qiling/os/qnx/qnx.py:23-141](), [tests/test_qnx.py:17-77]()

### Android Emulation

Qiling supports Android application and library emulation with features specific to the Android environment:

```python
env = {
    'ANDROID_DATA': '/data',
    'ANDROID_ROOT': '/system'
}

ql = Qiling(['path/to/android_binary'], '/rootfs', env=env, multithread=True)
ql.run()
```

Android support includes:
- Proper environment variable setup
- Fake `/proc/self/maps` implementation
- JNI (Java Native Interface) support
- Android-specific memory management customizations

Sources: [tests/test_android.py:47-80]()

## Cross-Platform Emulation

One of Qiling's most powerful advanced features is cross-platform emulation, allowing binaries to be run on non-native platforms.

```mermaid
flowchart TD
    subgraph "Cross-Platform Emulation"
        Binary["Target Binary"] --> QilingFramework["Qiling Framework"]
        QilingFramework --> Translators["Architecture Translators"]
        QilingFramework --> OSEmulation["OS API Emulation"]
        
        Translators --> X86["x86/x64 Emulation"]
        Translators --> ARM["ARM/ARM64 Emulation"]
        Translators --> MIPS["MIPS Emulation"]
        Translators --> Others["Other Architectures"]
        
        OSEmulation --> WindowsEmulation["Windows Emulation"]
        OSEmulation --> LinuxEmulation["Linux Emulation"]
        OSEmulation --> MacOSEmulation["macOS Emulation"]
        OSEmulation --> SpecializedOS["Specialized OS (DOS, QNX, etc.)"]
        
        X86 --> |"Can run on"| AnyPlatform["Any Host Platform"]
        ARM --> |"Can run on"| AnyPlatform
        MIPS --> |"Can run on"| AnyPlatform
        Others --> |"Can run on"| AnyPlatform
    end
```

Qiling enables many powerful cross-platform scenarios:
- Emulating Windows PE executables on Linux
- Running ARM64 binaries on x86 hosts
- Executing macOS binaries on non-Apple hardware
- Running Android binaries without an Android device

Sources: [tests/test_macho.py:20-32]()

## Summary

Qiling Framework's advanced features extend its capabilities beyond basic emulation, enabling sophisticated analysis of complex software. Through multithreading support, code coverage analysis, and specialized OS emulation, Qiling provides a comprehensive toolkit for security researchers, reverse engineers, and software analysts.

These features make Qiling particularly valuable for:
- Analyzing multi-threaded network applications
- Performing fuzzing with coverage guidance
- Working with legacy or specialized operating systems
- Emulating software across different hardware and OS boundaries

---

# Page: Multithreading Support

# Multithreading Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [qiling/os/qnx/qnx.py](qiling/os/qnx/qnx.py)
- [qiling/os/windows/clipboard.py](qiling/os/windows/clipboard.py)
- [qiling/os/windows/dlls/kernel32/handleapi.py](qiling/os/windows/dlls/kernel32/handleapi.py)
- [qiling/os/windows/dlls/kernel32/processthreadsapi.py](qiling/os/windows/dlls/kernel32/processthreadsapi.py)
- [qiling/os/windows/dlls/kernel32/synchapi.py](qiling/os/windows/dlls/kernel32/synchapi.py)
- [qiling/os/windows/handle.py](qiling/os/windows/handle.py)
- [qiling/os/windows/thread.py](qiling/os/windows/thread.py)
- [tests/test_android.py](tests/test_android.py)
- [tests/test_elf_multithread.py](tests/test_elf_multithread.py)
- [tests/test_macho.py](tests/test_macho.py)
- [tests/test_qnx.py](tests/test_qnx.py)

</details>



This page documents how multithreading is implemented and supported within the Qiling Framework. The multithreading system in Qiling enables the emulation of multithreaded applications across different architectures and operating systems.

## Overview

Qiling Framework provides robust multithreading capabilities that allow emulation of concurrent execution in binaries. This includes thread creation, scheduling, synchronization, and thread-local storage for supported architectures and operating systems.

### Key Components

```mermaid
graph TD
    subgraph "Qiling Core Components"
        A["Qiling Class"] --> B["OS Layer"]
        B --> TM["Thread Manager"]
        A --> E["Emulation Core"]
    end
    
    subgraph "Thread System Components"
        TM --> TC["Thread Creation"]
        TM --> TS["Thread Scheduler"]
        TM --> TSY["Thread Synchronization"]
        TM --> TLS["Thread Local Storage"]
    end
    
    subgraph "OS-Specific Thread Implementation"
        TC --> WTC["Windows Thread Creation"]
        TC --> PTC["POSIX Thread Creation"]
        
        TSY --> WTS["Windows Synchronization Primitives"]
        TSY --> PTS["POSIX Synchronization Primitives"]
        
        TLS --> WTLS["Windows TLS APIs"]
        TLS --> PTLS["POSIX TLS"]
    end
    
    E --> TS
```

Sources: [qiling/os/windows/thread.py](), [qiling/os/windows/dlls/kernel32/processthreadsapi.py]()

## Thread Model Architecture

The thread system in Qiling is built on a class hierarchy that provides abstraction for different OS-specific thread implementations.

```mermaid
classDiagram
    class QlThread {
        +id: int
        +status
        +saved_context
        +suspend()
        +resume()
        +stop()
        +is_stop()
    }
    
    class QlWindowsThread {
        +id: int
        +status: THREAD_STATUS
        +waitforthreads: list
        +tls: dict
        +tls_index: int
        +create()
        +suspend()
        +resume()
        +stop()
        +is_stop()
        +waitfor()
        +has_waitfor()
    }
    
    class QlWindowsThreadManagement {
        +TIME_SLICE: int
        +threads: list
        +cur_thread: QlWindowsThread
        +icount: int
        +thread_ret_addr: int
        +append()
        +do_schedule()
    }
    
    QlThread <|-- QlWindowsThread
    QlWindowsThreadManagement o-- QlWindowsThread
```

Sources: [qiling/os/windows/thread.py:16-148]()

### Thread States

Threads in Qiling can exist in several states, which determine their execution status:

```mermaid
stateDiagram-v2
    [*] --> READY: Thread Creation
    READY --> RUNNING: Scheduler Selection
    RUNNING --> READY: Thread Suspension
    RUNNING --> TERMINATED: Thread Exit
    TERMINATED --> [*]: Thread Cleanup
```

The thread states are defined in the `THREAD_STATUS` enum:
- `READY`: Thread is created but not currently executing
- `RUNNING`: Thread is actively executing
- `TERMINATED`: Thread has completed execution

Sources: [qiling/os/windows/thread.py:16-20]()

## Enabling Multithreading

To enable multithreading in Qiling, pass `multithread=True` when creating a Qiling instance:

```python
ql = Qiling(["path/to/binary"], "path/to/rootfs", multithread=True)
```

This parameter enables the thread scheduler and allows thread switching during execution.

Sources: [tests/test_elf_multithread.py:80](), [tests/test_android.py:57](), [tests/test_elf_multithread.py:118]()

## Thread Creation and Management

### Creating Threads

In Windows emulation, threads are created using the `CreateThread` API function:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant API as "Windows API"
    participant THM as "Thread Manager"
    participant HM as "Handle Manager"
    
    App->>API: CreateThread(start_addr, param)
    API->>THM: QlWindowsThread.create()
    THM->>THM: Create new thread object
    THM->>THM: Allocate thread stack
    THM->>THM: Set up context (regs)
    API->>THM: thread_manager.append()
    API->>HM: Create thread handle
    API->>App: Return handle
```

The thread creation process involves:
1. Creating a new thread object
2. Allocating a stack for the thread
3. Setting up the thread's initial register context
4. Adding the thread to the thread manager
5. Creating a handle for the thread

Sources: [qiling/os/windows/dlls/kernel32/processthreadsapi.py:160-207](), [qiling/os/windows/thread.py:37-71]()

### Thread Scheduling

The thread scheduler in Qiling uses a round-robin approach to switch between threads:

1. Each thread is executed for a fixed number of instructions (TIME_SLICE)
2. When the instruction count reaches TIME_SLICE, the scheduler is invoked
3. The scheduler suspends the current thread and finds the next runnable thread
4. Context is switched to the next thread

The Windows thread scheduler is implemented in `QlWindowsThreadManagement.do_schedule()`.

Sources: [qiling/os/windows/thread.py:94-148]()

## Thread Synchronization

Thread synchronization is crucial for coordinating multiple threads. Qiling implements various synchronization primitives:

### Synchronization Primitives

```mermaid
flowchart TD
    subgraph "Synchronization Primitives"
        direction LR
        CS["Critical Sections"]
        MU["Mutexes"]
        EV["Events"]
    end
    
    subgraph "Thread Operations"
        T1["Thread 1"] --> WFO["WaitForSingleObject/\nWaitForMultipleObjects"]
        T2["Thread 2"] --> CS_OPS["EnterCriticalSection/\nLeaveCriticalSection"]
        T3["Thread 3"] --> MU_OPS["CreateMutex/\nReleaseMutex"]
        T4["Thread 4"] --> EV_OPS["CreateEvent/\nSetEvent"]
    end
    
    WFO --> MU
    WFO --> EV
    
    CS_OPS --> CS
    MU_OPS --> MU
    EV_OPS --> EV
```

Sources: [qiling/os/windows/dlls/kernel32/synchapi.py]()

#### Mutexes
Mutexes provide exclusive access to shared resources:
- `CreateMutex`: Creates a new mutex object
- `OpenMutex`: Opens an existing mutex
- `ReleaseMutex`: Releases ownership of a mutex

Sources: [qiling/os/windows/dlls/kernel32/synchapi.py:147-281]()

#### Critical Sections
Critical sections are lightweight synchronization objects:
- `InitializeCriticalSection`: Initializes a critical section
- `EnterCriticalSection`: Enters a critical section
- `LeaveCriticalSection`: Leaves a critical section
- `DeleteCriticalSection`: Deletes a critical section

Sources: [qiling/os/windows/dlls/kernel32/synchapi.py:24-82]()

#### Events
Events signal when specific conditions occur:
- `CreateEvent`: Creates a new event object
- `SetEvent`: Sets an event to signaled state

Sources: [qiling/os/windows/dlls/kernel32/synchapi.py:283-338]()

### Wait Functions

Qiling implements wait functions to block thread execution until certain conditions are met:
- `WaitForSingleObject`: Waits for a single object to be signaled
- `WaitForMultipleObjects`: Waits for multiple objects to be signaled

Sources: [qiling/os/windows/dlls/kernel32/synchapi.py:84-145]()

## Thread Local Storage (TLS)

Thread Local Storage provides a way for threads to maintain thread-specific data. Windows TLS APIs are implemented in Qiling:

| API | Description |
|-----|-------------|
| `TlsAlloc` | Allocates a TLS index |
| `TlsFree` | Releases a TLS index |
| `TlsGetValue` | Retrieves the value at a TLS index |
| `TlsSetValue` | Sets the value at a TLS index |

Each thread in `QlWindowsThread` maintains its own TLS dictionary (`tls`) and index counter (`tls_index`).

Sources: [qiling/os/windows/dlls/kernel32/processthreadsapi.py:71-130](), [qiling/os/windows/thread.py:33-34]()

## Cross-Platform Support

Qiling's multithreading support extends across multiple architectures and operating systems:

```mermaid
graph TD
    subgraph "Architectures"
        X86["x86"]
        X64["x86_64"]
        ARM["ARM"]
        ARM64["ARM64"]
        MIPS["MIPS"]
        MIPSEL["MIPSEL"]
    end
    
    subgraph "Operating Systems"
        WIN["Windows"]
        LIN["Linux"]
        AND["Android"]
        QNX["QNX"]
    end
    
    MT["Multithreading Support"] --> X86
    MT --> X64
    MT --> ARM
    MT --> ARM64
    MT --> MIPS
    MT --> MIPSEL
    
    MT --> WIN
    MT --> LIN
    MT --> AND
    MT --> QNX
```

Sources: [tests/test_elf_multithread.py](), [tests/test_android.py](), [tests/test_qnx.py]()

## Network Threading

Qiling's multithreading implementation enables emulation of network applications that use multiple threads:

| Protocol | Supported Functions |
|----------|---------------------|
| TCP | Server and client sockets with multithreaded handling |
| UDP | Datagram sending and receiving in multiple threads |
| HTTP | Simple HTTP servers with request handling |

Sources: [tests/test_elf_multithread.py:204-637]()

## Real-World Examples

### Multithreaded Application Testing

The tests in `test_elf_multithread.py` demonstrate how multithreaded applications are emulated across different architectures:

```python
def test_multithread_elf_linux_x8664():
    ql = Qiling([f'{X64_LINUX_ROOTFS}/bin/x8664_multithreading'], 
                X64_LINUX_ROOTFS, 
                multithread=True)
    ql.run()
```

This approach is used to test multithreaded programs on x86, x86_64, ARM, ARM64, MIPS, and MIPSEL architectures.

### Network Application Emulation

Qiling can emulate network servers and clients that use threads for connection handling:

```python
def test_tcp_elf_linux_x8664():
    ql = Qiling([f'{X64_LINUX_ROOTFS}/bin/x8664_tcp_test', '20001'], 
                X64_LINUX_ROOTFS,
                multithread=True)
    ql.run()
```

These tests demonstrate Qiling's ability to emulate real-world multithreaded network applications.

Sources: [tests/test_elf_multithread.py:71-420]()

## Limitations

Current limitations of the multithreading system include:
- Basic round-robin scheduler without thread priorities
- Limited implementation of some OS-specific thread features
- Simplified thread synchronization model

## Related Pages

For more information about debugging multithreaded applications, see [QDB Debugger](#6.1) and [GDB Integration](#6.2).

---

# Page: Code Coverage and Analysis

# Code Coverage and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DLLX8664.txt](docs/DLLX8664.txt)
- [examples/hello_x8664_windows_customapi.py](examples/hello_x8664_windows_customapi.py)
- [examples/sality.py](examples/sality.py)
- [examples/simple_efi_x8664.py](examples/simple_efi_x8664.py)
- [qiling/extensions/coverage/formats/drcov.py](qiling/extensions/coverage/formats/drcov.py)
- [qiling/extensions/coverage/formats/history.py](qiling/extensions/coverage/formats/history.py)
- [qiling/extensions/multitask.py](qiling/extensions/multitask.py)
- [qiling/loader/dos.py](qiling/loader/dos.py)
- [qiling/os/dos/dos.py](qiling/os/dos/dos.py)
- [qiling/os/dos/interrupts/__init__.py](qiling/os/dos/interrupts/__init__.py)
- [qiling/os/dos/interrupts/int10.py](qiling/os/dos/interrupts/int10.py)
- [qiling/os/dos/interrupts/int13.py](qiling/os/dos/interrupts/int13.py)
- [qiling/os/dos/interrupts/int15.py](qiling/os/dos/interrupts/int15.py)
- [qiling/os/dos/interrupts/int16.py](qiling/os/dos/interrupts/int16.py)
- [qiling/os/dos/interrupts/int19.py](qiling/os/dos/interrupts/int19.py)
- [qiling/os/dos/interrupts/int1a.py](qiling/os/dos/interrupts/int1a.py)
- [qiling/os/dos/interrupts/int20.py](qiling/os/dos/interrupts/int20.py)
- [qiling/os/dos/interrupts/int21.py](qiling/os/dos/interrupts/int21.py)
- [qiling/profiles/dos.ql](qiling/profiles/dos.ql)
- [tests/test_elf.py](tests/test_elf.py)
- [tests/test_history.py](tests/test_history.py)
- [tests/test_pe.bat](tests/test_pe.bat)
- [tests/test_pe.py](tests/test_pe.py)
- [tests/test_pe_sys.py](tests/test_pe_sys.py)
- [tests/test_uefi.py](tests/test_uefi.py)
- [tests/test_windows_debugger.py](tests/test_windows_debugger.py)

</details>



This page describes how to track and analyze code execution coverage in Qiling Framework. Code coverage analysis allows you to understand which parts of a binary are executed during emulation, which is vital for security auditing, test coverage measurement, and understanding program behavior.

For information about multithreading support in Qiling, see [Multithreading Support](#7.1).

## Overview of Coverage Tracking

Qiling Framework provides built-in mechanisms to monitor code execution at both the basic block and instruction level. This coverage data can be collected during emulation and later exported in various formats for visualization and analysis.

```mermaid
flowchart TB
    subgraph "Coverage System"
        History["History Class"] -- "collects" --> ExecutionData["Execution Path Data"]
        ExecutionData --> Filter["Filtering Capabilities"]
        ExecutionData --> Export["Export Formats"]
        
        Export --> DRCov["DynamoRIO Format"]
        
        Filter --> LibraryFilter["Filter by Library"]
        Filter --> AddressFilter["Filter by Address Range"]
        
        History --> TrackBlocks["Track Basic Blocks"]
        History --> TrackInstructions["Track Instructions"]
    end
    
    EmulationEngine["Qiling Emulation Engine"] -- "hooks" --> History
    
    DRCov -- "visualize" --> ExternalTools["External Tools<br/>(Lighthouse, etc.)"]
```

Sources: [qiling/extensions/coverage/formats/history.py:13-169](), [qiling/extensions/coverage/formats/drcov.py:1-65]()

## Core Coverage Components

Qiling's code coverage system is built around two main components:

1. **History Tracking** - Records each executed instruction or basic block
2. **Coverage Formats** - Exports coverage data in standard formats for analysis

```mermaid
classDiagram
    class History {
        +history_hook_handle
        +history: List[CsInsn]
        +ql: Qiling
        +md: Capstone Disassembler
        +clear_history()
        +clear_hooks()
        +track_block_coverage()
        +track_instruction_coverage()
        +get_ins_only_lib()
        +get_ins_exclude_lib()
        +get_mem_map_from_addr()
    }
    
    class QlDrCoverage {
        +drcov_version
        +drcov_flavor
        +basic_blocks
        +activate()
        +deactivate()
        +dump_coverage()
    }
    
    class QlBaseCoverage {
        <<abstract>>
        +FORMAT_NAME
        +activate()
        +deactivate()
        +dump_coverage()
    }
    
    QlBaseCoverage <|-- QlDrCoverage
    History --> "uses" QlBaseCoverage
```

Sources: [qiling/extensions/coverage/formats/history.py:13-169](), [qiling/extensions/coverage/formats/drcov.py:21-64]()

## Setting Up History Tracking

The `History` class is the central component for tracking code execution. It can be configured to track either basic blocks or individual instructions.

### Initializing History Tracking

```python
from qiling import Qiling
from qiling.extensions.coverage.formats.history import History

# Create a Qiling instance
ql = Qiling(["path/to/binary"], "path/to/rootfs")

# Initialize history tracking
history = History(ql)

# By default, tracks basic blocks
# Run your emulation
ql.run()

# Now history.history contains executed blocks
```

### Tracking Modes

The History class provides two tracking modes:

| Mode | Method | Description |
|------|--------|-------------|
| Basic Blocks | `track_block_coverage()` | Records each basic block executed (default) |
| Instructions | `track_instruction_coverage()` | Records each instruction executed (more detailed but slower) |

Example of tracking individual instructions:

```python
history = History(ql)
history.track_instruction_coverage()
ql.run()
```

Sources: [qiling/extensions/coverage/formats/history.py:74-83](), [tests/test_history.py:29-121]()

## Filtering and Analyzing Coverage

After collecting execution history, you can filter and analyze which parts of the code were executed.

### Filtering by Library

Qiling provides methods to include or exclude instructions from specific libraries:

```python
# Get instructions only from libc
libc_instructions = history.get_ins_only_lib(".*libc.so.*")

# Get instructions excluding libc and pthread
non_lib_instructions = history.get_ins_exclude_lib(
    [".*libc.so.*", ".*libpthread.so.*"]
)
```

### Memory Map Analysis

You can determine which memory region an instruction belongs to:

```python
# Get memory map for a specific address
memory_map = history.get_mem_map_from_addr(instruction_address)
# Returns tuple: (start_addr, end_addr, perms, name, path)
```

Sources: [qiling/extensions/coverage/formats/history.py:85-168](), [tests/test_history.py:48-122]()

## Coverage Data Export

Qiling supports exporting coverage data in standard formats for visualization and analysis with external tools.

### DynamoRIO (DRCov) Format

The DRCov format is compatible with tools like Lighthouse (IDA Pro plugin) and other DynamoRIO-based tools.

```python
from qiling import Qiling
from qiling.extensions.coverage.formats.drcov import QlDrCoverage

# Create a Qiling instance
ql = Qiling(["path/to/binary"], "path/to/rootfs")

# Initialize DRCov coverage
drcov = QlDrCoverage(ql)
drcov.activate()

# Run emulation
ql.run()

# Export coverage data
drcov.dump_coverage("coverage.drcov")
```

The resulting `coverage.drcov` file can be imported into tools like Lighthouse to visualize code coverage.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Qiling as "Qiling Emulator"
    participant Coverage as "QlDrCoverage"
    participant External as "External Tool<br/>(Lighthouse)"
    
    User->>Qiling: Initialize(binary, rootfs)
    User->>Coverage: Create(ql)
    User->>Coverage: activate()
    User->>Qiling: run()
    
    loop During Emulation
        Qiling->>Coverage: block_callback(address, size)
        Coverage->>Coverage: Record basic block
    end
    
    User->>Coverage: dump_coverage("output.drcov")
    Coverage->>External: Import coverage data
    External->>User: Visualize coverage
```

Sources: [qiling/extensions/coverage/formats/drcov.py:21-64]()

## Practical Examples

### Example 1: Basic Coverage Analysis

This example shows a complete workflow for analyzing code coverage in an ELF binary:

```python
from qiling import Qiling
from qiling.extensions.coverage.formats.history import History

# Set up Qiling
ql = Qiling(["rootfs/x8664_linux/bin/x8664_hello"], "rootfs/x8664_linux")

# Initialize history tracking
history = History(ql)
history.track_instruction_coverage()  # Track at instruction level

# Run until a specific address
ql.run(end=0x55555555465a)

# Analyze coverage
binary_code = history.get_ins_exclude_lib(".*libc.*")
print(f"Executed {len(binary_code)} instructions in the main binary")

# For each instruction, print its details
for insn in binary_code[:10]:  # Show first 10 instructions
    print(f"{insn.address:#x}: {insn.mnemonic} {insn.op_str}")
```

### Example 2: Export and Visualize Coverage

This example shows how to export coverage data for visualization:

```python
from qiling import Qiling
from qiling.extensions.coverage.formats.drcov import QlDrCoverage

# Set up Qiling
ql = Qiling(["rootfs/x86_windows/bin/x86_hello.exe"], "rootfs/x86_windows")

# Initialize DRCov coverage
drcov = QlDrCoverage(ql)
drcov.activate()

# Run emulation with a specified end address
ql.run(end=0x40EFFB)

# Export coverage data
drcov.dump_coverage("hello_coverage.drcov")

print("Coverage data exported. Import into Lighthouse for visualization.")
```

Sources: [tests/test_elf.py:29-774](), [tests/test_pe.py:1-593](), [tests/test_history.py:10-126]()

## Coverage Analysis in Hooks

You can combine coverage analysis with hooks to gain deeper insights into specific parts of execution:

```python
from qiling import Qiling
from qiling.extensions.coverage.formats.history import History

def coverage_hook(ql):
    # Get coverage history up to this point
    history = ql.history  # assuming you've attached it to ql
    
    # Analyze what's been executed
    print(f"Executed {len(history.history)} blocks/instructions so far")
    
    # Continue execution
    return True

# Set up Qiling
ql = Qiling(["rootfs/x8664_linux/bin/x8664_hello"], "rootfs/x8664_linux")

# Initialize and attach history tracking
history = History(ql)
ql.history = history  # attach to ql for access in hooks

# Add a hook at specific address
ql.hook_address(coverage_hook, 0x40EFFB)

# Run emulation
ql.run()
```

Sources: [tests/test_elf.py:29-75](), [examples/sality.py:176-215]()

## Integration with Other Tools

The coverage data collected by Qiling can be exported and used with various analysis tools:

| Tool | Format | Description |
|------|--------|-------------|
| Lighthouse | DRCov | IDA Pro plugin for code coverage visualization |
| DynamoRIO | DRCov | Dynamic binary instrumentation platform |
| Custom tools | History API | Direct access to execution history for custom analysis |

```mermaid
flowchart LR
    subgraph "Qiling Framework"
        Emulation["Emulation Engine"]
        History["History Tracking"]
        DRCov["DRCov Export"]
    end
    
    subgraph "External Tools"
        IDA["IDA Pro"]
        Lighthouse["Lighthouse Plugin"]
        Custom["Custom Analysis Tools"]
    end
    
    Emulation --> History
    History --> DRCov
    History --> Custom
    DRCov --> Lighthouse
    Lighthouse --> IDA
```

Sources: [qiling/extensions/coverage/formats/drcov.py:1-65](), [tests/test_history.py:10-126]()

## Summary

Qiling's code coverage analysis capabilities provide powerful tools for understanding binary execution. The framework offers:

1. Flexible tracking at both block and instruction levels
2. Filtering capabilities to focus on specific libraries or memory regions
3. Export formats compatible with industry-standard visualization tools
4. Easy integration with custom hooks and analysis code

These features make Qiling an excellent platform for security research, vulnerability discovery, and general binary analysis tasks where understanding execution paths is critical.

---

# Page: Practical Usage

# Practical Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [docs/DLLX8664.txt](docs/DLLX8664.txt)
- [examples/hello_x8664_windows_customapi.py](examples/hello_x8664_windows_customapi.py)
- [examples/hello_x86_linux_fake_urandom.py](examples/hello_x86_linux_fake_urandom.py)
- [examples/sality.py](examples/sality.py)
- [examples/simple_efi_x8664.py](examples/simple_efi_x8664.py)
- [examples/src/linux/Makefile](examples/src/linux/Makefile)
- [examples/src/linux/fetch_urandom.c](examples/src/linux/fetch_urandom.c)
- [examples/src/linux/sleep_hello.c](examples/src/linux/sleep_hello.c)
- [qiling/os/qnx/qnx.py](qiling/os/qnx/qnx.py)
- [tests/test_android.py](tests/test_android.py)
- [tests/test_elf.py](tests/test_elf.py)
- [tests/test_elf_multithread.py](tests/test_elf_multithread.py)
- [tests/test_macho.py](tests/test_macho.py)
- [tests/test_pe.bat](tests/test_pe.bat)
- [tests/test_pe.py](tests/test_pe.py)
- [tests/test_pe_sys.py](tests/test_pe_sys.py)
- [tests/test_qnx.py](tests/test_qnx.py)
- [tests/test_uefi.py](tests/test_uefi.py)
- [tests/test_windows_debugger.py](tests/test_windows_debugger.py)

</details>



This page provides concrete examples and instructions for using the Qiling Framework in real-world scenarios. It covers the essential operations you'll need to emulate binaries across different platforms, hook functions, manipulate memory, and analyze program behavior.

## Basic Emulation

At its core, using Qiling involves loading a binary, configuring the emulation environment, and running the emulation.

### Loading and Running Binaries

The most basic way to use Qiling is to create an instance with a binary path and a rootfs directory, then run it:

```python
from qiling import Qiling
from qiling.const import QL_VERBOSE

# Create a Qiling instance
ql = Qiling(["path/to/binary"], "path/to/rootfs", verbose=QL_VERBOSE.DEBUG)

# Run the emulation
ql.run()
```

This pattern appears throughout the test files:

Sources: [tests/test_elf.py:28-33](), [tests/test_pe.py:71-73]()

### Configuring Emulation Environment

You can customize the emulation environment with various parameters:

```python
# Set environment variables
env = {
    "ANDROID_DATA": "/data",
    "ANDROID_ROOT": "/system"
}

# Use a configuration profile
profile = {'OS64': {'mmap_address': 0x68000000}}

# Enable multithread support for multithreaded applications
ql = Qiling(
    ["path/to/binary"], 
    "path/to/rootfs", 
    env=env,
    profile=profile,
    verbose=QL_VERBOSE.DEBUG,
    multithread=True
)
```

Sources: [tests/test_android.py:56-61](), [tests/test_elf_multithread.py:80-81]()

### Controlling Execution Flow

You can control where emulation starts and stops:

```python
# Run from specific start to end addresses
ql.run(begin=0x4053B2, end=0x4055FA)

# Use the stop parameter to determine when emulation should stop
ql = Qiling(["path/to/binary"], "path/to/rootfs", stop=QL_STOP.STACK_POINTER)

# Hook an address to stop emulation at a specific point
def stop_execution(ql):
    ql.emu_stop()

ql.hook_address(stop_execution, 0x40EFFB)
```

Sources: [tests/test_elf.py:59](), [tests/test_pe.py:287-288](), [examples/sality.py:177-178]()

## Emulation Workflow

The typical emulation workflow in Qiling follows these steps:

```mermaid
flowchart TD
    A["Initialize Qiling\nInstance"] --> B["Configure\nEmulation Settings"]
    B --> C["Set Up Hooks"]
    C --> D["Run Emulation"]
    D --> E["Analyze Results"]
    
    subgraph "Configuration Options"
        B1["Rootfs Path"] --> B
        B2["Environment Variables"] --> B
        B3["Verbosity Level"] --> B
        B4["Multithread Support"] --> B
    end
    
    subgraph "Hook Types"
        C1["System Call Hooks"] --> C
        C2["API Function Hooks"] --> C
        C3["Memory Access Hooks"] --> C
        C4["Address Hooks"] --> C
    end
    
    subgraph "Execution Control"
        D1["Full Execution"] --> D
        D2["Start/End Addresses"] --> D
        D3["Stop Conditions"] --> D
    end
    
    subgraph "Analysis"
        E1["Memory Inspection"] --> E
        E2["Register State"] --> E
        E3["Execution Trace"] --> E
    end
```

Sources: [tests/test_elf.py](), [tests/test_pe.py](), [examples/sality.py]()

## Hooking and Instrumentation

Hooking is one of Qiling's most powerful features, allowing you to intercept and modify the execution at various points.

### Hooking System Calls

You can intercept system calls to monitor or modify their behavior:

```python
def my_write(ql, fd, buf, count):
    # Custom implementation for the write syscall
    if fd == 1:  # stdout
        data = ql.mem.read(buf, count)
        print(f"STDOUT: {data}")
    return count  # Return value for the syscall

# Hook the 'write' syscall
ql.os.set_syscall("write", my_write)
```

You can also specify when the hook should be triggered:

```python
# Hook before the syscall executes
ql.os.set_syscall("write", on_write_enter, QL_INTERCEPT.ENTER)

# Hook after the syscall executes
ql.os.set_syscall("write", on_write_exit, QL_INTERCEPT.EXIT)
```

Sources: [tests/test_elf.py:145-147](), [tests/test_elf_multithread.py:74-75]()

### Hooking API Functions

Similarly, you can hook API functions in user-mode libraries:

```python
from qiling.os.windows.fncc import *

@winsdkapi(cc=CDECL, params={
    "str": STRING
})
def my_puts(ql, address, params):
    print(f"Puts: {params['str']}")
    return len(params["str"])  # Return value for the function

# Hook the 'puts' function
ql.os.set_api("puts", my_puts)
```

Sources: [examples/hello_x8664_windows_customapi.py:14-22](), [tests/test_pe.py:377-387]()

### Hooking Specific Addresses

You can hook specific memory addresses to execute custom code when they're reached:

```python
def hook_address_callback(ql):
    print(f"Reached address: 0x{ql.arch.regs.arch_pc:x}")
    # Optional: stop emulation
    ql.emu_stop()

# Hook a specific address
ql.hook_address(hook_address_callback, 0x4053B2)
```

Sources: [tests/test_elf.py:49-50](), [examples/sality.py:176-178]()

### Hook Types and Interception Points

Qiling supports different types of hooks and interception points:

```mermaid
flowchart TD
    A["Binary Execution"] --> B["Hook Points"]
    
    B --> C1["System Call Hook"]
    B --> C2["API Function Hook"]
    B --> C3["Memory Access Hook"]
    B --> C4["Address Hook"]
    
    C1 --> D1["ENTER\n(Before execution)"]
    C1 --> D2["CALL\n(Replace function)"]
    C1 --> D3["EXIT\n(After execution)"]
    
    C2 --> D1
    C2 --> D2
    C2 --> D3
    
    D1 --> E["Continue\nExecution"]
    D2 --> E
    D3 --> E
```

Sources: [tests/test_elf.py:145-147](), [examples/hello_x8664_windows_customapi.py:42-44]()

## Memory Operations

### Reading and Writing Memory

You can read from and write to the emulated memory:

```python
# Read memory
data = ql.mem.read(0x1000, 100)  # Read 100 bytes at address 0x1000

# Write memory
ql.mem.write(0x2000, b'\xff\xfe\xfd\xfc')  # Write bytes at address 0x2000
```

Sources: [tests/test_elf.py:152-155]()

### Mapping Memory

Create new memory regions:

```python
# Map memory: address, size, [info]
ql.mem.map(0x1000, 0x1000)
```

Sources: [tests/test_elf.py:151]()

### Searching Memory

Search for patterns in memory:

```python
# Search for byte pattern
addresses = ql.mem.search(b"\x4f\x53\x06\x0d")

# Search with regular expressions
import re
addresses = ql.mem.search(re.compile(b"\x09\x53(\x0f|\x1a|\x04)[^\x0d]"))
```

Sources: [tests/test_elf.py:159-759]()

## Binary Patching

You can patch the binary during emulation:

```python
# Patch a specific address with new code
ql.patch(0x0000000000000575, b'qiling\x00', target='libpatch_test.so')
```

This is useful for bypassing checks or modifying behavior without changing the original binary.

Sources: [tests/test_elf.py:31]()

## File System Operations

### Custom File Handlers

Create custom file handlers to control file operations:

```python
class Fake_urandom(QlFsMappedObject):
    def read(self, size):
        return b"\x01" * size  # Return fixed data for /dev/urandom
    
    def fstat(self):
        return -1
    
    def close(self):
        return 0

# Map a virtual file to a custom handler
ql.add_fs_mapper("/dev/urandom", Fake_urandom())
```

Sources: [examples/hello_x86_linux_fake_urandom.py:12-22](), [tests/test_elf.py:446-455]()

### Mapping Virtual to Real Files

Map a virtual file path to a file on the host system:

```python
# Use the host system's /dev/urandom
ql.add_fs_mapper("/dev/urandom", "/dev/urandom")
```

Sources: [tests/test_elf.py:626]()

## State Management

### Saving and Restoring State

Save the emulation state at a specific point and restore it later:

```python
# Save state
ql.save(reg=True, cpu_context=True, snapshot="snapshot.bin")

# Restore state
ql.restore(snapshot="snapshot.bin")
```

Sources: [tests/test_elf.py:84-96]()

## Advanced Features

### Multithread Support

Enable multithread support for applications that use threading:

```python
ql = Qiling(["path/to/binary"], "path/to/rootfs", multithread=True)
```

Sources: [tests/test_elf_multithread.py:80-81]()

### Network Emulation

Qiling can emulate network operations, allowing for analysis of binaries that use networking features:

```python
# Example of TCP/UDP server binary emulation
ql = Qiling(["path/to/tcp_server", "20000"], "path/to/rootfs", multithread=True)
```

Sources: [tests/test_elf_multithread.py:214-218]()

### Debugging Integration

Integrate with debuggers for interactive analysis:

```python
# Enable GDB server
ql = Qiling(["path/to/binary"], "path/to/rootfs")
ql.debugger = "gdb:127.0.0.1:9996"
ql.run()
```

Sources: [tests/test_windows_debugger.py:43-45]()

## Practical Use Cases

Qiling is versatile and can be applied to numerous security research and reverse engineering tasks:

```mermaid
flowchart TD
    A["Qiling Framework"] --> B["Malware Analysis"]
    A --> C["Vulnerability Research"]
    A --> D["Cross-Platform Testing"]
    A --> E["Reverse Engineering"]
    A --> F["IoT/Embedded Analysis"]
    
    subgraph "Malware Analysis"
        B --> B1["API/Syscall Monitoring"]
        B --> B2["Environment Simulation"]
        B --> B3["Anti-Evasion Techniques"]
    end
    
    subgraph "Vulnerability Research"
        C --> C1["Memory Access Monitoring"]
        C --> C2["Input Fuzzing"]
        C --> C3["Memory Sanitization"]
    end
    
    subgraph "Cross-Platform Testing"
        D --> D1["Multiple Architecture Support"]
        D --> D2["Multiple OS Support"]
    end
    
    subgraph "Reverse Engineering"
        E --> E1["Code Flow Analysis"]
        E --> E2["Function Identification"]
    end
    
    subgraph "IoT/Embedded Analysis"
        F --> F1["Firmware Emulation"]
        F --> F2["Hardware Simulation"]
    end
```

Sources: [examples/sality.py](), [tests/test_elf.py](), [tests/test_pe.py]()

### Malware Analysis

Analyze malware behavior in a controlled environment:

```python
# Hook API functions commonly used by malware
def monitor_api(ql, address, params):
    print(f"Suspicious API call: {params}")
    return address, params

ql.os.set_api("CreateFile", monitor_api, QL_INTERCEPT.ENTER)
ql.os.set_api("WriteFile", monitor_api, QL_INTERCEPT.ENTER)
ql.os.set_api("RegOpenKey", monitor_api, QL_INTERCEPT.ENTER)

# Use different profiles to test behavior in different environments
ql = Qiling(["malware.bin"], "rootfs/windows", profile="profiles/windows_admin.ql")
```

Sources: [tests/test_pe.py:179-181]()

### Vulnerability Research

Instrument binaries to detect vulnerabilities:

```python
# Enable memory sanitization for vulnerability detection
from qiling.extensions.sanitizers.heap import QlSanitizedMemoryHeap

def enable_sanitized_heap(ql):
    heap = QlSanitizedMemoryHeap(ql, ql.os.heap, fault_rate=0)
    
    # Set handlers for different memory issues
    heap.oob_handler = lambda *args: print("Out-of-bounds read detected")
    heap.bo_handler = lambda *args: print("Buffer overflow/underflow detected")
    heap.bad_free_handler = lambda *args: print("Double free or bad free detected")
    heap.uaf_handler = lambda *args: print("Use-after-free detected")
    
    ql.os.heap = heap
```

Sources: [tests/test_uefi.py:28-40]()

## Emulation Architecture Summary

The following diagram illustrates how different components interact during binary emulation with Qiling:

```mermaid
flowchart TD
    A["Binary & Rootfs"] --> B["Qiling Instance"]
    
    B --> C["Loader"]
    C --> C1["Load Binary"]
    C --> C2["Map Memory"]
    C --> C3["Resolve Imports"]
    
    B --> D["Operating System Layer"]
    D --> D1["Syscall Handlers"]
    D --> D2["API Emulation"]
    D --> D3["File System"]
    D --> D4["Memory Management"]
    
    B --> E["Architecture Layer"]
    E --> E1["Register Access"]
    E --> E2["Instruction Emulation"]
    
    B --> F["Hooking System"]
    F --> F1["Syscall Hooks"]
    F --> F2["API Hooks"]
    F --> F3["Memory Hooks"]
    F --> F4["Code Hooks"]
    
    B --> G["Execution Engine"]
    G --> G1["Run"]
    G --> G2["Step"]
    G --> G3["Continue"]
    
    G --> H["Analysis Results"]
```

Sources: [tests/test_elf.py](), [tests/test_pe.py](), [examples/sality.py]()

## Conclusion

This page has demonstrated the core practical uses of Qiling Framework, from basic binary emulation to advanced hooking, memory manipulation, and analysis techniques. For specific use cases, refer to the subsections [Emulating Binaries](#8.1) and [Hooking and Instrumentation](#8.2), which provide more detailed examples.

Qiling's versatility makes it an invaluable tool for security researchers, reverse engineers, and malware analysts who need to understand binary behavior across different platforms and architectures without the constraints of native execution.

---

# Page: Emulating Binaries

# Emulating Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING](COPYING)
- [CREDITS.md](CREDITS.md)
- [ChangeLog](ChangeLog)
- [README.md](README.md)
- [TODO](TODO)
- [examples/hello_x86_linux_fake_urandom.py](examples/hello_x86_linux_fake_urandom.py)
- [examples/src/linux/Makefile](examples/src/linux/Makefile)
- [examples/src/linux/fetch_urandom.c](examples/src/linux/fetch_urandom.c)
- [examples/src/linux/sleep_hello.c](examples/src/linux/sleep_hello.c)
- [qiling/__init__.py](qiling/__init__.py)
- [qiling/arch/ppc_const.py](qiling/arch/ppc_const.py)

</details>



## Purpose and Scope

This document provides a practical guide to emulating binary executables using the Qiling Framework. It covers the fundamentals of initializing the emulation environment, running binaries across various architectures and operating systems, and controlling the emulation process. For more advanced instrumentation and hooking techniques, see [Hooking and Instrumentation](#8.2).

## Emulation Fundamentals

Qiling enables the emulation of binaries from different architectures and operating systems on a single host machine. The framework handles the necessary translation between the emulated binary's expected environment and the host system.

```mermaid
flowchart TD
    subgraph "Binary Emulation Process"
        A["Initialize Qiling"] --> B["Load Binary"]
        B --> C["Setup Memory"]
        C --> D["Prepare OS Environment"]
        D --> E["Execute Binary"]
        E --> F["Handle Events"]
        F --> |"Continue execution"| E
        F --> |"End of execution"| G["Cleanup Resources"]
    end
```

Sources: [README.md:126-136]()

### Setting Up the Emulation Environment

To emulate a binary, Qiling requires:

1. **Target Binary**: The executable file to emulate
2. **Rootfs**: A minimal file system containing necessary libraries and resources

The rootfs should match the target binary's architecture and operating system. Qiling provides example rootfs directories for supported platforms.

```mermaid
flowchart LR
    subgraph "Qiling Emulation Setup"
        Binary["Binary Executable"] --> QilingInstance["Qiling Instance"]
        Rootfs["Rootfs Directory"] --> QilingInstance
        QilingInstance --> Emulation["Emulation"]
        
        subgraph "Rootfs Contents"
            Libs["Libraries"]
            ConfigFiles["Configuration Files"]
            Resources["System Resources"]
        end
        
        Rootfs --- Libs
        Rootfs --- ConfigFiles
        Rootfs --- Resources
    end
```

Sources: [README.md:126-136](), [examples/hello_x86_linux_fake_urandom.py:23-26]()

## Basic Binary Emulation

### Hello World Example

The simplest way to emulate a binary is to create a Qiling instance with the path to the binary and its corresponding rootfs, then call the `run()` method:

```python
from qiling import Qiling

# Initialize Qiling instance with binary path and rootfs
ql = Qiling(["rootfs/x86_windows/bin/x86_hello.exe"], "rootfs/x86_windows")

# Start emulation
ql.run()
```

This example emulates a Windows x86 executable that prints "Hello, World!".

Sources: [README.md:126-136]()

### Supported Binary Types

Qiling supports various binary formats across different architectures and operating systems:

| Binary Format | Supported Architectures | Supported Operating Systems |
|---------------|-------------------------|----------------------------|
| ELF           | x86, x86_64, ARM, ARM64, MIPS, RISC-V, PowerPC | Linux, BSD, QNX, Android |
| PE            | x86, x86_64            | Windows, UEFI             |
| Mach-O        | x86, x86_64, ARM64     | macOS                     |
| COM/MBR       | x86                    | DOS                       |

Sources: [README.md:15-18]()

### Cross-Architecture Emulation

One of Qiling's key features is its ability to emulate binaries from one architecture on a completely different host architecture. The following example emulates an ARM Linux binary on any host system:

```python
from qiling import Qiling

# Emulate ARM Linux binary
ql = Qiling(["rootfs/arm_linux/bin/arm_hello"], "rootfs/arm_linux")
ql.run()
```

Sources: [README.md:177-183](), [examples/src/linux/Makefile:55-62]()

## Advanced Emulation Controls

### Customizing System Resources

Qiling allows you to customize or mock system resources using the file system mapper. This is particularly useful for controlling how the emulated binary interacts with the environment.

```mermaid
flowchart TD
    subgraph "File System Mapping"
        Binary["Emulated Binary"] --> |"Opens /dev/urandom"| FSMapper["Filesystem Mapper"]
        FSMapper --> |"Maps to"| CustomImplementation["Custom Object"]
        CustomImplementation --> |"Returns custom data"| Binary
    end
```

Example of mocking `/dev/urandom` to return a fixed value:

```python
from qiling import Qiling
from qiling.os.mapper import QlFsMappedObject

class Fake_urandom(QlFsMappedObject):
    def read(self, size):
        return b"\x01"  # Fixed value for reading /dev/urandom
    
    def fstat(self):
        return -1
    
    def close(self):
        return 0

ql = Qiling(["rootfs/x86_linux/bin/x86_fetch_urandom"], "rootfs/x86_linux")
ql.add_fs_mapper("/dev/urandom", Fake_urandom())
ql.run()
```

Sources: [examples/hello_x86_linux_fake_urandom.py:1-26]()

### Modifying Binary During Emulation

Qiling provides the ability to patch binaries on-the-fly using the `patch` method:

```python
from qiling import Qiling

ql = Qiling(["rootfs/x86_windows/bin/crackme.exe"], "rootfs/x86_windows")

# NOP out some code at specific addresses
ql.patch(0x004010B5, b'\x90\x90')
ql.patch(0x004010CD, b'\x90\x90')

ql.run()
```

Sources: [README.md:142-173]()

### Controlling Execution

You can control the emulation flow using hooks or by stopping and resuming execution:

```python
from qiling import Qiling

def my_callback(ql):
    # Access registers, memory, etc.
    print(f"Execution reached address: {hex(ql.arch.regs.pc)}")
    
ql = Qiling(["rootfs/x8664_linux/bin/x8664_hello"], "rootfs/x8664_linux")

# Hook at a specific address
ql.hook_address(my_callback, 0x00401016)

ql.run()
```

Sources: [README.md:142-173]()

## Emulation Components Interaction

The following diagram illustrates how the different components of Qiling interact during binary emulation:

```mermaid
classDiagram
    class Qiling {
        +loader
        +os
        +arch
        +mem
        +run()
        +hook_address()
        +patch()
    }
    
    class QlLoader {
        +load()
        +map_memory()
        +parse_format()
    }
    
    class QlOs {
        +setup()
        +run()
        +handle_syscall()
        +handle_api()
    }
    
    class QlArch {
        +regs
        +stack_push()
        +stack_pop()
    }
    
    class QlMemoryManager {
        +map()
        +read()
        +write()
        +search()
    }
    
    Qiling --> QlLoader : initializes
    Qiling --> QlOs : sets up
    Qiling --> QlArch : uses
    Qiling --> QlMemoryManager : manages
    
    QlLoader --> QlMemoryManager : maps sections
    QlOs --> QlMemoryManager : accesses
    QlOs --> QlArch : interacts with
```

Sources: [README.md:72-112]()

## Practical Examples

### Emulating Linux Binaries

Example of emulating a Linux x86_64 binary:

```python
from qiling import Qiling

# Basic emulation
ql = Qiling(["rootfs/x8664_linux/bin/x8664_hello"], "rootfs/x8664_linux")
ql.run()

# With command line arguments
ql = Qiling(["rootfs/x8664_linux/bin/x8664_hello", "arg1", "arg2"], "rootfs/x8664_linux")
ql.run()
```

Sources: [examples/src/linux/Makefile:108-112]()

### Emulating Windows Binaries

Example of emulating a Windows x86 binary:

```python
from qiling import Qiling

# Basic emulation
ql = Qiling(["rootfs/x86_windows/bin/x86_hello.exe"], "rootfs/x86_windows")
ql.run()

# With JSON output (for analysis)
ql = Qiling(["rootfs/x86_windows/bin/x86_hello.exe"], "rootfs/x86_windows", 
            console=False, output="json")
ql.run()
```

Sources: [README.md:238-242]()

### Using the Command Line Tool (qltool)

Qiling provides a command-line tool called `qltool` for quick emulation:

```bash
# Emulate an x86_64 Linux binary
./qltool run -f examples/rootfs/x8664_linux/bin/x8664_hello --rootfs examples/rootfs/x8664_linux

# Emulate with GDB server enabled
./qltool run -f examples/rootfs/x8664_linux/bin/x8664_hello --gdb 127.0.0.1:9999 --rootfs examples/rootfs/x8664_linux
```

Sources: [README.md:207-236]()

## Troubleshooting

### Common Issues

| Issue | Possible Solution |
|-------|-------------------|
| Missing libraries in rootfs | Add the required libraries to the rootfs directory |
| Segmentation fault | Check memory operations and ensure proper memory mapping |
| Syscall not implemented | Implement or hook missing syscalls for your target OS |
| Slow emulation | Consider using hooks to skip unnecessary code sections |
| Incorrect architecture | Ensure the correct architecture is specified for emulation |

### Debugging Emulation

To debug the emulation process, you can enable the built-in debugger or connect to a remote debugger:

```python
from qiling import Qiling

# Enable GDB server on port 9999
ql = Qiling(["rootfs/x8664_linux/bin/x8664_hello"], "rootfs/x8664_linux")
ql.debugger = True  # Enable built-in debugger
# Or
ql.debugger = "gdb:127.0.0.1:9999"  # Enable GDB server
ql.run()
```

You can then connect to the GDB server using a GDB client:

```bash
gdb-multiarch
(gdb) target remote localhost:9999
```

Sources: [README.md:226-230]()

## Conclusion

Emulating binaries with Qiling provides a powerful way to analyze and instrument executables across different architectures and operating systems. The framework's flexibility allows for custom emulation environments, patching on-the-fly, and integration with debugging tools.

For more advanced techniques on instrumenting binaries during emulation, refer to [Hooking and Instrumentation](#8.2).

---

# Page: Hooking and Instrumentation

# Hooking and Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DLLX8664.txt](docs/DLLX8664.txt)
- [examples/hello_x8664_windows_customapi.py](examples/hello_x8664_windows_customapi.py)
- [examples/sality.py](examples/sality.py)
- [examples/simple_efi_x8664.py](examples/simple_efi_x8664.py)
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
- [tests/test_elf.py](tests/test_elf.py)
- [tests/test_pe.bat](tests/test_pe.bat)
- [tests/test_pe.py](tests/test_pe.py)
- [tests/test_pe_sys.py](tests/test_pe_sys.py)
- [tests/test_uefi.py](tests/test_uefi.py)
- [tests/test_windows_debugger.py](tests/test_windows_debugger.py)

</details>



This page describes Qiling Framework's hooking mechanisms, which allow users to intercept and modify execution flow, memory operations, and API calls during emulation. These capabilities enable advanced use cases such as program analysis, debugging, malware analysis, and instrumentation.

For information about debugging and GDB integration, see [Debugging Capabilities](#6). For information about code coverage collection, see [Code Coverage and Analysis](#7.2).

## Hook Types Overview

Qiling provides several types of hooks targeting different aspects of emulation:

```mermaid
flowchart LR
    subgraph "Qiling Hooks"
        direction TB
        
        Code["Code Hooks"] --> |"Trace instructions"|Trace
        Block["Block Hooks"] --> |"Trace basic blocks"|Trace
        
        Mem["Memory Hooks"] --> |"Intercept memory operations"|MemOps

        InstrHook["Instruction Hooks"] --> |"Handle specific instructions"|SpecificInstr
        
        AddrHook["Address Hooks"] --> |"Trigger at specific addresses"|SpecificAddr
        
        ApiHook["API Hooks"] --> |"Intercept system calls\nand API functions"|API
    end
    
    subgraph "Operations"
        Trace["Execution Tracing"]
        MemOps["Memory Operations"]
        SpecificInstr["Specific Instructions"]
        SpecificAddr["Specific Addresses"]
        API["API Calls"]
    end
```

Sources: [qiling/core_hooks.py:376-438]()

## Hook Callback Types

Each hook type uses specific callback signatures based on the type of operation being intercepted:

```mermaid
classDiagram
    class TraceHookCallback {
        +__call__(ql, address, size, *context)
    }
    
    class MemHookCallback {
        +__call__(ql, access, address, size, value, *context)
    }
    
    class AddressHookCallback {
        +__call__(ql, *context)
    }
    
    class InterruptHookCallback {
        +__call__(ql, intno, *context)
    }
    
    class ApiHookCallback {
        +__call__(ql, address, params)
    }
```

Sources: [qiling/core_hooks.py:54-134]()

## Basic Hook Registration

Qiling exposes several methods to register hooks:

### Code and Block Hooks

```python
# Hook every instruction
code_hook = ql.hook_code(my_callback, user_data=None, begin=1, end=0)

# Hook basic blocks
block_hook = ql.hook_block(my_callback)
```

The callback functions for code and block hooks have the signature:
```python
def my_callback(ql, address, size, user_data=None):
    # address: current instruction/block address
    # size: size of instruction/block in bytes
    pass
```

Sources: [qiling/core_hooks.py:400-438]()

### Memory Hooks

```python
# Hook memory read operations
mem_read_hook = ql.hook_mem_read(my_mem_callback, user_data=None, begin=1, end=0)

# Hook memory write operations
mem_write_hook = ql.hook_mem_write(my_mem_callback)

# Hook invalid memory accesses
mem_invalid_hook = ql.hook_mem_invalid(my_mem_callback)
```

The callback function for memory hooks has the signature:
```python
def my_mem_callback(ql, access, address, size, value, user_data=None):
    # access: type of memory access (read/write/fetch)
    # address: memory address being accessed
    # size: size of memory access
    # value: value being written (for write operations)
    pass
```

Sources: [qiling/core_hooks.py:440-]()

### Address Hooks

```python
# Hook a specific address
addr_hook = ql.hook_address(my_addr_callback, 0x1234ABCD, user_data=None)
```

The callback function for address hooks has the signature:
```python
def my_addr_callback(ql, user_data=None):
    # Called when the specified address is executed
    pass
```

Sources: [qiling/core_hooks.py:377-393]()

## Hook Management

Hooks can be removed when no longer needed:

```python
# Remove a hook
hook_handle.remove()
```

## API Hooking

One of Qiling's most powerful features is API hooking, which allows interception of system calls and API functions:

```mermaid
sequenceDiagram
    participant User as User Code
    participant Emulated as Emulated Program
    participant OS as Qiling OS Layer
    participant API as API Hooks
    participant Hook as User Hook
    
    Emulated->>OS: Call API function
    OS->>API: Check for API hooks
    
    alt API has hook at ENTER
        API->>Hook: Execute onEnter hook
        Hook-->>API: Return (possibly modified params)
    end
    
    alt API has hook at CALL
        API->>Hook: Execute call hook (replacing original)
        Hook-->>API: Return result
    else No CALL hook
        API->>OS: Execute original implementation
        OS-->>API: Return result
    end
    
    alt API has hook at EXIT
        API->>Hook: Execute onExit hook
        Hook-->>API: Return (possibly modified result)
    end
    
    API-->>Emulated: Return result
```

### API Hook Registration

```python
# Replace an API function completely
ql.os.set_api("puts", my_puts_function)

# Hook before an API function executes
ql.os.set_api("ReadFile", my_onenter_hook, QL_INTERCEPT.ENTER)

# Hook after an API function executes
ql.os.set_api("WriteFile", my_onexit_hook, QL_INTERCEPT.EXIT)
```

The callback functions for API hooks have different signatures based on the interception point:

```python
# CALL hook (replaces the function)
def my_function(ql, address, params):
    # params: dictionary of function parameters
    return result

# ENTER hook (executes before the function)
def my_onenter(ql, address, params):
    # Can modify params
    return address, modified_params

# EXIT hook (executes after the function)
def my_onexit(ql, address, params, retval):
    # Can modify return value
    return modified_retval
```

Sources: [tests/test_elf.py:117-176](), [tests/test_pe.py:388-421](), [tests/test_uefi.py:67-112]()

## Practical Examples

### Example 1: Hooking System Calls

This example shows how to hook the `write` system call in Linux:

```python
def hook_write_syscall(ql, fd, buf, count):
    # Original implementation from the Qiling library
    try:
        data = ql.mem.read(buf, count)
        ql.os.fd[fd].write(data)
    except:
        regreturn = -1
    else:
        regreturn = count
    
    ql.log.info(f"Intercepted write syscall! fd={fd}, count={count}")
    
    return regreturn

# Register the hook
ql.os.set_syscall("write", hook_write_syscall)
```

Sources: [tests/test_elf.py:505-527]()

### Example 2: Hooking Specific Addresses

```python
def stop_at_address(ql):
    ql.log.info(f"Reached target address: {ql.arch.regs.arch_pc:#x}")
    ql.emu_stop()

# Hook a specific address
ql.hook_address(stop_at_address, 0x4055FA)
```

Sources: [tests/test_pe.py:174-179]()

### Example 3: Memory Access Monitoring

```python
def monitor_memory_read(ql, access, address, size, value):
    ql.log.info(f"Memory read at {address:#x}, size: {size}, value: {ql.mem.read(address, size).hex()}")

# Monitor all memory reads
ql.hook_mem_read(monitor_memory_read)
```

### Example 4: API Interception with Multiple Hook Points

This example demonstrates how to use different hook points for a single API function:

```python
def my_puts_enter(ql):
    params = ql.os.resolve_fcall_params({"s": STRING})
    print(f'[onenter] puts("{params["s"]}")')

def my_puts_implementation(ql, address, params):
    print(f'[oncall] puts("{params["s"]}")')
    params["s"] = "Hello Hooked World"
    return len(params["s"])

def my_puts_exit(ql, address, params, retval):
    print(f'[onexit] puts returned {retval}')
    return retval

# Register hooks at different interception points
ql.os.set_api("puts", my_puts_enter, QL_INTERCEPT.ENTER)
ql.os.set_api("puts", my_puts_implementation, QL_INTERCEPT.CALL)
ql.os.set_api("puts", my_puts_exit, QL_INTERCEPT.EXIT)
```

Sources: [examples/hello_x8664_windows_customapi.py:14-44]()

## Thread Instrumentation

Qiling supports thread instrumentation through its thread management system:

```mermaid
flowchart TD
    Thread["QlLinuxThread"]
    ThreadManagement["QlLinuxThreadManagement"]
    
    User["User Code"] -->|"hook_code\nhook_address\nset_api"|Thread
    Thread -->|"Thread Events"| ThreadManagement
    ThreadManagement -->|"Schedule"| Thread
    
    Thread -->|"Callbacks"| UserHooks["User Defined Hooks"]
    UserHooks -->|"Control Flow"| Thread
    
    subgraph "Thread State Management"
        Thread -.-> Save["save()\nSave context"]
        Thread -.-> Restore["restore()\nRestore context"]
        Thread -.-> Clone["clone()\nCreate thread copy"]
    end
```

Thread instrumentation allows hooking thread creation, monitoring thread execution, and controlling thread scheduling:

```python
def thread_created_callback(ql, thread):
    ql.log.info(f"New thread created: {thread.id}")

# The thread callback is triggered when a new thread is created
ql.os.thread_management.thread_callback = thread_created_callback
```

Sources: [qiling/os/linux/thread.py:30-356]()

## Advanced Hooking Techniques

### Hook Skipping Chain

Hooks can return a special value to prevent other hooks from executing:

```python
def my_priority_hook(ql, address, size):
    # Do something important
    
    # Prevent other hooks from executing by returning QL_HOOK_BLOCK
    return QL_HOOK_BLOCK

ql.hook_code(my_priority_hook)
```

Sources: [qiling/const.py:77-78](), [qiling/core_hooks.py:226-228]()

### Memory Patching with Hooks

Hooks can be used to dynamically patch memory:

```python
def patch_on_the_fly(ql):
    # Patch a code region when a specific address is reached
    ql.mem.write(target_address, new_bytes)

ql.hook_address(patch_on_the_fly, trigger_address)
```

Sources: [tests/test_pe.py:486-489]()

### Saving and Restoring State

Qiling allows saving and restoring emulation state, which can be combined with hooks for powerful analysis:

```python
def save_state_at_point(ql):
    # Save the emulation state at a particular point
    saved_state = ql.save(reg=True, cpu_context=True)
    ql.emu_stop()

ql.hook_address(save_state_at_point, checkpoint_address)
```

Sources: [tests/test_elf.py:84-95]()

## Hook Implementation Details

The following diagram shows how hook callbacks are processed internally:

```mermaid
sequenceDiagram
    participant UC as Unicorn Engine
    participant Hooks as QlCoreHooks
    participant Dispatcher as Hook Dispatcher
    participant UserHook as User Hook Callback
    
    UC->>Hooks: Trigger hook event
    Hooks->>Dispatcher: Call appropriate dispatcher
    Dispatcher->>Dispatcher: Find matching hooks
    loop For each matching hook
        Dispatcher->>UserHook: Call user callback
        UserHook-->>Dispatcher: Return result
        alt Result & QL_HOOK_BLOCK
            Dispatcher->>Dispatcher: Break the loop
        end
    end
    Dispatcher-->>Hooks: Return to hook handler
    Hooks-->>UC: Return to Unicorn
```

Internally, hooks are dispatched through specialized functions:

1. `_hook_trace_cb`: Handles code and block hooks
2. `_hook_mem_cb`: Handles memory access hooks
3. `_hook_addr_cb`: Handles address hooks
4. `_hook_intr_cb`: Handles interrupt hooks
5. `_hook_insn_cb`: Handles instruction hooks

Sources: [qiling/core_hooks.py:163-290]()

## Conclusion

Qiling's hooking and instrumentation system provides a powerful way to analyze, modify, and control the execution of emulated programs. By using these hooks effectively, users can implement complex analysis tools, debuggers, and instrumentation for various platforms and architectures.

The modular design allows for customization at multiple levels, from low-level instruction tracing to high-level API interception, making it suitable for a wide range of applications including malware analysis, vulnerability research, and software testing.

---

# Page: Development and Contributions

# Development and Contributions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/build-ci.yml](.github/workflows/build-ci.yml)
- [.github/workflows/dockerimage.yml](.github/workflows/dockerimage.yml)
- [.github/workflows/giteesync.yml](.github/workflows/giteesync.yml)
- [.github/workflows/pythonpublish.yml](.github/workflows/pythonpublish.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [examples/scripts/dllscollector.bat](examples/scripts/dllscollector.bat)
- [examples/scripts/dylibcollector.sh](examples/scripts/dylibcollector.sh)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [qiling/os/macos/events/macos.py](qiling/os/macos/events/macos.py)
- [qiling/os/posix/stat.py](qiling/os/posix/stat.py)
- [tests/test_edl.py](tests/test_edl.py)
- [tests/test_onlinux.sh](tests/test_onlinux.sh)
- [tests/test_tendaac15_httpd.py](tests/test_tendaac15_httpd.py)

</details>



This page provides comprehensive information for developers interested in contributing to the Qiling Framework. It covers the development environment setup, build system, testing procedures, and continuous integration pipelines used by the project.

## Development Environment Setup

Setting up a development environment for Qiling requires a few key components to ensure you can build, test, and contribute effectively.

### Prerequisites

- Python 3.8 or newer
- Git for version control
- Optional: Docker for containerized development

### Obtaining the Source Code

```bash
git clone https://github.com/qilingframework/qiling.git
cd qiling
```

### Installing Dependencies

Qiling uses Poetry for dependency management. To set up your development environment:

```bash
# Install Poetry if you don't have it already
pip install poetry

# Install dependencies (including development dependencies)
poetry install
```

To install optional dependencies for specific functionality:

```bash
# For fuzzing capabilities
poetry install --extras fuzz

# For reverse engineering integrations
poetry install --extras RE
```

Sources: [pyproject.toml:29-52]()

## Build System

Qiling uses Poetry as its build system and dependency manager, providing consistent environments across different platforms.

```mermaid
flowchart TB
    subgraph "Build System Architecture"
        A["pyproject.toml"] --> B["Poetry Build Process"]
        C["poetry.lock"] --> B
        B --> D["Python Wheel (.whl)"]
        B --> E["Source Distribution (.tar.gz)"]
        D --> F["PyPI Package"]
        E --> F
    end
```

### Dependency Management

Qiling's core dependencies include:

| Dependency | Purpose | Version |
|------------|---------|---------|
| unicorn | CPU emulation | 2.1.3 |
| capstone | Disassembly | ^4 |
| keystone-engine | Assembly | ^0.9.2 |
| pefile | PE file parsing | >=2022.5.30 |
| python-registry | Windows registry handling | ^1.3.1 |
| pyelftools | ELF file parsing | >=0.28 |
| gevent | Concurrency | >=20.9.0 |

Optional dependencies are grouped into feature sets:

- **fuzz**: unicornafl, fuzzercorn (for fuzzing capabilities)
- **RE**: r2libr (for reverse engineering integrations)

Sources: [pyproject.toml:29-52]()

## Testing Framework

The testing structure in Qiling is designed to validate functionality across different architectures and operating systems.

```mermaid
flowchart TD
    subgraph "Testing Architecture"
        A["Main Tests"] --> B["Platform-Specific Tests"]
        B --> C["Linux Tests"]
        B --> D["Windows Tests"]
        B --> E["macOS Tests"]
        B --> F["UEFI Tests"]
        
        A --> G["Component Tests"]
        G --> H["Debugger Tests"]
        G --> I["Emulation Tests"]
        G --> J["Shellcode Tests"]
        
        K["Test Rootfs"] --> C
        K --> D
        K --> E
        K --> F
    end
```

### Test Organization

Tests are organized by target platform and functionality, located in the `tests/` directory. The main test scripts run specific test suites for different platforms:

- `test_onlinux.sh`: Runs Linux-specific tests
- `test_pe.bat`: Runs Windows-specific tests

Each test validates specific functionality of the framework, often using sample binaries stored in the rootfs directory.

### Running Tests

```bash
# Run Linux tests
cd tests
./test_onlinux.sh

# Run specific test file
python3 ./test_posix.py
```

On Windows:
```cmd
cd tests
test_pe.bat
```

### Test Rootfs

The tests require a rootfs directory containing sample binaries and system files. The test rootfs can be obtained from the Qiling rootfs repository:

```bash
cd examples
wget https://github.com/qilingframework/rootfs/archive/refs/heads/master.zip
unzip master.zip && mv rootfs-master rootfs
```

For Windows testing, DLLs need to be collected from the host system:
```cmd
examples\scripts\dllscollector.bat
```

For macOS testing:
```bash
./examples/scripts/dylibcollector.sh
```

Sources: [tests/test_onlinux.sh:1-21](), [examples/scripts/dllscollector.bat:1-168](), [examples/scripts/dylibcollector.sh:1-20]()

## CI/CD Pipeline

Qiling employs a comprehensive CI/CD pipeline using GitHub Actions for automated testing, building, and deployment.

```mermaid
flowchart TD
    subgraph "CI/CD Workflow"
        A["Code Push/PR"] --> B["Run Tests Workflow"]
        B --> C{Tests Pass?}
        C -->|Yes| D["Build Package"]
        C -->|No| E["Notify Failure"]
        D --> F["Create Artifacts"]
        F --> G{Tag Release?}
        G -->|Yes| H["PyPI Publication"]
        G -->|No| I["Skip Publication"]
        A --> J["Build Docker Image"]
        A --> K["Sync to Gitee"]
    end
```

### Automated Testing

The CI pipeline runs tests on multiple platforms and Python versions to ensure cross-platform compatibility:

- Windows with Python 3.9 and 3.11
- Ubuntu 22.04 with Python 3.9 and 3.11
- Tests include Docker container verification

The test workflow sets up the environment, downloads the rootfs, and runs platform-specific test suites.

Sources: [.github/workflows/build-ci.yml:1-96]()

### Package Building and Publishing

When a tag is created, the CI pipeline automatically:

1. Builds Python packages (wheel and source distribution)
2. Publishes to TestPyPI for verification
3. Publishes to PyPI for general availability

This ensures that releases are properly versioned and available through the Python package index.

Sources: [.github/workflows/pythonpublish.yml:1-45]()

### Docker Image Building

The CI pipeline also builds and publishes Docker images for:
- Tagged releases
- Pushes to the dev branch

These images provide ready-to-use environments for running Qiling without manual setup.

Sources: [.github/workflows/dockerimage.yml:1-24](), [Dockerfile:1-40]()

### Repository Mirroring

To ensure availability in regions with restricted access to GitHub, Qiling is automatically mirrored to Gitee.

Sources: [.github/workflows/giteesync.yml:1-18]()

## Contributing Guidelines

### Code Structure

```mermaid
classDiagram
    class Qiling {
        +run()
        +hook_code()
        +hook_address()
        +patch()
    }
    
    class QlOs {
        <<abstract>>
        +run()
        +set_api()
    }
    
    class QlArch {
        <<abstract>>
        +regs
        +stack_push()
        +stack_pop()
    }
    
    class QlLoader {
        <<abstract>>
        +load()
    }
    
    Qiling -- QlOs : has
    Qiling -- QlArch : has
    Qiling -- QlLoader : has
    
    QlOs <|-- QlOsWindows
    QlOs <|-- QlOsLinux
    QlOs <|-- QlOsMacos
    
    QlArch <|-- QlArchX86
    QlArch <|-- QlArchARM
    
    QlLoader <|-- QlLoaderELF
    QlLoader <|-- QlLoaderPE
```

### Contribution Process

1. **Fork** the repository on GitHub
2. **Clone** your fork locally
3. **Create a branch** for your feature or bugfix
4. **Implement** your changes
5. **Write tests** to validate your changes
6. **Run tests** locally to ensure everything passes
7. **Commit** your changes with descriptive messages
8. **Push** to your fork
9. **Submit a Pull Request** to the main repository

### Pull Request Guidelines

- Ensure all tests pass in the CI pipeline
- Include appropriate documentation for new features
- Follow existing code style patterns
- Reference any related issues in your PR description

## Development Containers

Qiling provides Docker containers to ensure consistent development environments:

```bash
# Build and run the development container
docker build -t qiling:dev .
docker run -it --rm -v $(pwd):/qiling qilingframework/qiling:dev
```

The container includes all dependencies and tools needed for development and testing.

Sources: [Dockerfile:1-40](), [.dockerignore:1-7]()

## Release Process

```mermaid
flowchart LR
    subgraph "Release Process"
        A["Update Version in pyproject.toml"] --> B["Create Release Tag"]
        B --> C["Push Tag to GitHub"]
        C --> D["CI Builds Package"]
        D --> E["CI Publishes to PyPI"]
        E --> F["CI Builds Docker Image"]
        F --> G["Docker Image Published"]
    end
```

When preparing a new release:

1. Update the version in `pyproject.toml`
2. Create a Git tag for the new version
3. Push the tag to GitHub
4. The CI pipeline will automatically:
   - Build the Python package
   - Publish to PyPI
   - Build and publish the Docker image

Sources: [pyproject.toml:1-57](), [.github/workflows/pythonpublish.yml:1-45]()

## Common Development Tasks

### Adding a New Architecture

To add support for a new architecture:

1. Create a new architecture class that inherits from `QlArch`
2. Implement required methods (register access, memory operations)
3. Add appropriate CPU emulation hooks
4. Update the architecture detection in the main Qiling class

### Adding OS Support

To add support for a new operating system:

1. Create a new OS class that inherits from `QlOs`
2. Implement syscall/API handlers specific to the OS
3. Add appropriate loader support for the OS's executable format
4. Implement filesystem and memory management for the OS

### Adding Loader Support

To add support for a new binary format:

1. Create a new loader class that inherits from `QlLoader`
2. Implement loading and parsing of the binary format
3. Add memory mapping for the binary's segments
4. Set up entry point and initialization routines

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document explains how the Qiling Framework is built, packaged, and how its dependencies are managed. It covers the project's configuration with Poetry, dependency management, and containerization with Docker.

## Poetry Build System

Qiling Framework uses [Poetry](https://python-poetry.org/) as its primary build and dependency management tool. Poetry provides reproducible builds by precisely specifying and locking dependencies.

### Project Configuration

The central configuration file for the Qiling Framework is `pyproject.toml`, which follows the [PEP 518](https://peps.python.org/pep-0518/) standard for Python project configuration.

```mermaid
flowchart LR
    A["pyproject.toml"] --> B["Project Metadata"]
    A --> C["Dependencies"]
    A --> D["Build Configuration"]
    
    B --> B1["name: qiling"]
    B --> B2["version: 1.4.8"]
    B --> B3["description"]
    
    C --> C1["Core Dependencies"]
    C --> C2["Optional Dependencies"]
    
    D --> D1["build-system.requires: poetry-core"]
    D --> D2["build-system.build-backend: poetry.core.masonry.api"]
```

The `pyproject.toml` contains:
- Project metadata: name, version, description, authors, license
- Required dependencies: Python packages needed for core functionality
- Optional dependencies: Additional packages for extended features
- Build system configuration: Specifies Poetry as the build backend

Sources: [pyproject.toml:1-28]()

### Dependency Management

Qiling's dependencies are organized into core requirements and optional extras:

```mermaid
flowchart TD
    A["Dependencies"] --> B["Core Dependencies"]
    A --> C["Optional Extras"]
    
    B --> B1["unicorn"]
    B --> B2["capstone"]
    B --> B3["keystone-engine"]
    B --> B4["pefile"]
    B --> B5["pyelftools"]
    B --> B6["python-registry"]
    B --> B7["gevent"]
    B --> B8["multiprocess"]
    B --> B9["pyyaml"]
    
    C --> C1["fuzz"]
    C --> C2["RE"]
    
    C1 --> D1["unicornafl"]
    C1 --> D2["fuzzercorn"]
    
    C2 --> E1["r2libr"]
```

The dependency system uses two key files:
- `pyproject.toml`: Defines dependency specifications
- `poetry.lock`: Locks exact versions for reproducible builds

Sources: [pyproject.toml:29-56](), [poetry.lock:1-1153]()

## Build Process

Qiling uses Poetry's standard build workflow to create distribution packages.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Poetry as "Poetry"
    participant Wheel as "Wheel Package (.whl)"
    participant SDist as "Source Distribution (.tar.gz)"
    
    Dev->>Poetry: poetry build
    Poetry->>Poetry: Read pyproject.toml
    Poetry->>Poetry: Resolve dependencies
    Poetry->>Wheel: Build wheel package
    Poetry->>SDist: Build source distribution
    Wheel-->>Dev: Created in dist/ directory
    SDist-->>Dev: Created in dist/ directory
    
    Dev->>Poetry: poetry install
    Poetry->>Poetry: Install qiling and dependencies
```

The build process creates:
- A wheel file (`.whl`): Python binary package format
- A source distribution (`.tar.gz`): Source code archive

Sources: [pyproject.toml:54-56]()

## Docker Containerization

Qiling provides Docker support for consistent execution environments. The `Dockerfile` uses a multi-stage build approach to keep the final image size minimal.

```mermaid
flowchart TD
    A["Dockerfile"] --> B["base stage"]
    A --> C["builder stage"]
    A --> D["final stage"]
    
    B --> B1["python:3-slim"]
    
    C --> C1["FROM base"]
    C --> C2["Install build dependencies"]
    C --> C3["Install Poetry"]
    C --> C4["poetry install --no-root"]
    C --> C5["poetry build --format=wheel"]
    
    D --> D1["FROM base"]
    D --> D2["COPY wheel from builder"]
    D --> D3["pip install wheel"]
    D --> D4["Final lightweight image"]
```

### Docker Build Process

The Docker build follows these steps:
1. Set up base Python environment
2. In builder stage:
   - Install build dependencies (cmake, gcc, git)
   - Install Poetry
   - Copy project files
   - Build wheel package
3. In final stage:
   - Copy wheel from builder
   - Install wheel package
   - Create minimal runnable image

The `.dockerignore` file ensures only necessary files are included:
```
/**
!/qiling/
!/poetry.lock
!/pyproject.toml
!/ql*
!/README.md
```

Sources: [Dockerfile:1-39](), [.dockerignore:1-7]()

## Optional Features and Extensions

Qiling uses Poetry's "extras" feature to provide optional functionality:

### Fuzzing Support

```
poetry install -E fuzz
```

Installs additional dependencies:
- `unicornafl`: Modified Unicorn engine for fuzzing (non-Windows platforms)
- `fuzzercorn`: LibFuzzer bindings for Unicorn (Linux only)

### Reverse Engineering Support

```
poetry install -E RE
```

Installs additional dependencies:
- `r2libr`: Radare2 bindings for reverse engineering

Sources: [pyproject.toml:45-52]()

## Installation Methods

There are several ways to install Qiling:

| Method | Command | Notes |
|--------|---------|-------|
| Using Poetry | `poetry install` | For development |
| From wheel | `pip install dist/qiling-*.whl` | After building |
| From PyPI | `pip install qiling` | Latest release |
| From source | `pip install git+https://github.com/qilingframework/qiling.git` | Latest development |
| Using Docker | `docker build -t qiling .` | For containerized use |

## Development Environment

For development, Poetry's virtual environment can be used:

```
poetry shell
poetry install
```

This creates an isolated environment with all dependencies installed, making development easier.

## Integration with CI/CD

The build system integrates with Continuous Integration/Continuous Deployment pipelines. For more details on CI/CD integration, see [CI/CD Pipeline](#9.2).

Sources: [pyproject.toml:1-57](), [Dockerfile:1-39]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-ci.yml](.github/workflows/build-ci.yml)
- [.github/workflows/dockerimage.yml](.github/workflows/dockerimage.yml)
- [.github/workflows/giteesync.yml](.github/workflows/giteesync.yml)
- [.github/workflows/pythonpublish.yml](.github/workflows/pythonpublish.yml)
- [examples/scripts/dllscollector.bat](examples/scripts/dllscollector.bat)
- [examples/scripts/dylibcollector.sh](examples/scripts/dylibcollector.sh)
- [qiling/os/macos/events/macos.py](qiling/os/macos/events/macos.py)
- [qiling/os/posix/stat.py](qiling/os/posix/stat.py)
- [tests/test_edl.py](tests/test_edl.py)
- [tests/test_onlinux.sh](tests/test_onlinux.sh)
- [tests/test_tendaac15_httpd.py](tests/test_tendaac15_httpd.py)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the Qiling Framework. It covers the automated testing, building, and deployment processes that ensure the framework's reliability and availability.

## Overview

Qiling Framework uses GitHub Actions for its CI/CD pipeline to automate testing across different operating systems, build packages, and deploy them to various distribution channels. This automation helps maintain code quality, ensures cross-platform compatibility, and streamlines the release process.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        Push["Code Push/PR"] --> Tests["Automated Tests"]
        Tests --> PackageBuild["Package Building"]
        PackageBuild --> DockerBuild["Docker Image Building"]
        PackageBuild --> PyPIPublish["PyPI Publishing"]
        
        Push --> GiteeSync["Mirror Sync to Gitee"]
    end
```

Sources: [.github/workflows/build-ci.yml:1-94](), [.github/workflows/pythonpublish.yml:1-45](), [.github/workflows/dockerimage.yml:1-24](), [.github/workflows/giteesync.yml:1-18]()

## Test Workflow

The testing pipeline is the core of Qiling's CI process, ensuring code changes don't break existing functionality across different platforms and architectures.

### Test Matrix

Qiling tests run on multiple environments to ensure cross-platform compatibility:

| OS | Python Versions | Test Type |
|----|-----------------|-----------|
| Windows | 3.9, 3.11 | PE files, DLLs |
| Ubuntu 22.04 | 3.9, 3.11 | ELF files, UEFI, multi-platform |
| Ubuntu 22.04 with Docker | 3.9 | Advanced environment tests |

Sources: [.github/workflows/build-ci.yml:6-18]()

### Test Execution Flow

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions"
    participant Setup as "Environment Setup"
    participant RootFS as "RootFS Preparation"
    participant Tests as "Test Execution"
    
    GH->>Setup: Initialize runner
    Setup->>Setup: Setup Python environment
    
    alt Windows Environment
        Setup->>Setup: Configure MSVC
        Setup->>Setup: Configure Pagefile
        Setup->>Setup: Disable Antivirus
        Setup->>RootFS: Download rootfs
        RootFS->>RootFS: Run dllscollector.bat
        RootFS->>RootFS: Extract test binaries
        RootFS->>Tests: Run Windows-specific tests
    else Linux Environment
        Setup->>RootFS: Download rootfs
        Setup->>RootFS: Install dependencies
        RootFS->>RootFS: Extract test kernels
        RootFS->>Tests: Run test_onlinux.sh
    end
    
    Tests->>GH: Report test results
```

Sources: [.github/workflows/build-ci.yml:20-82](), [examples/scripts/dllscollector.bat:1-169](), [tests/test_onlinux.sh:1-21]()

### Test Suite Components

The Linux test suite runs multiple test modules that validate different aspects of Qiling's functionality:

```mermaid
flowchart LR
    subgraph "Linux Test Suite"
        TestRunner["test_onlinux.sh"] --> POSIX["test_posix.py"]
        TestRunner --> Thread["test_elf_multithread.py"]
        TestRunner --> Kernel["test_elf_ko.py"]
        TestRunner --> Debugger["test_debugger.py"]
        TestRunner --> UEFI["test_uefi.py"]
        TestRunner --> Shellcode["test_shellcode.py"]
        TestRunner --> EDL["test_edl.py"]
        TestRunner --> QNX["test_qnx.py"]
        TestRunner --> Android["test_android.py"]
        TestRunner --> MCU["test_mcu.py"]
        TestRunner --> Blob["test_blob.py"]
        TestRunner --> QDB["test_qdb.py"]
        TestRunner --> Tenda["test_tendaac15_httpd.py"]
    end
```

Sources: [tests/test_onlinux.sh:7-20]()

## Package Publishing Workflow

When new code is tagged for release, the CI pipeline automatically builds and publishes Python packages to PyPI.

```mermaid
flowchart TD
    subgraph "PyPI Publishing Pipeline"
        PushEvent["Tag Push Event"] --> BuildPkg["Build Package with Poetry"]
        BuildPkg --> UploadArtifact["Upload Built Artifact"]
        UploadArtifact --> PublishTestPyPI["Publish to Test PyPI"]
        PublishTestPyPI --> CheckTestPyPI["Verify Test PyPI Package"]
        CheckTestPyPI --> PublishPyPI["Publish to Production PyPI"]
    end
```

Sources: [.github/workflows/pythonpublish.yml:5-45]()

## Docker Image Building

For containerized deployments, Qiling automatically builds Docker images on releases and pushes to the dev branch.

```mermaid
flowchart TD
    subgraph "Docker Image Pipeline"
        TriggerEvent["Release/Dev Branch Push"] --> CheckoutCode["Checkout Repository"]
        CheckoutCode --> BuildImage["Build Docker Image"]
        BuildImage --> PushImage["Push to Docker Hub"]
        PushImage --> TagImage["Tag as Latest/Version"]
    end
```

Sources: [.github/workflows/dockerimage.yml:1-24]()

## Repository Mirroring

To provide better access for users in regions with limited GitHub connectivity, Qiling maintains a mirror on Gitee.

```mermaid
flowchart LR
    subgraph "Repository Mirroring"
        GHRepo["GitHub Repository"] -->|"Automated Sync"| GiteeRepo["Gitee Mirror"]
    end
```

Sources: [.github/workflows/giteesync.yml:1-18]()

## Environment Setup Scripts

The CI pipeline relies on several scripts to prepare the testing environment. These scripts collect necessary files from the host system to create a functional rootfs for emulation.

### Windows DLL Collection

For Windows emulation, the `dllscollector.bat` script creates a Windows-like environment structure and copies necessary DLLs:

```mermaid
flowchart TD
    subgraph "Windows Environment Setup"
        CheckAdmin["Check Admin Privileges"] --> CreateDirs["Create Directory Structure"]
        CreateDirs --> SaveRegistry["Save Registry Hives"]
        SaveRegistry --> CollectDLLs["Collect System DLLs"]
        CollectDLLs --> CollectX86["Copy x86 DLLs"]
        CollectDLLs --> CollectX64["Copy x64 DLLs"]
    end
```

Sources: [examples/scripts/dllscollector.bat:7-145]()

### macOS Library Collection

For macOS emulation, the `dylibcollector.sh` script copies essential dynamic libraries:

```mermaid
flowchart LR
    subgraph "macOS Environment Setup"
        CopyDyld["Copy dyld"] --> CopyLibSystem["Copy libSystem"]
        CopyLibSystem --> CopyCppLibs["Copy C++ Libraries"]
        CopyCppLibs --> CopySystemLibs["Copy System Libraries"]
    end
```

Sources: [examples/scripts/dylibcollector.sh:1-20]()

## Test Case Execution

Each test file validates a specific aspect of Qiling. For example, the Tenda AC15 router firmware test demonstrates the framework's ability to emulate real-world embedded device firmware:

```mermaid
flowchart TD
    subgraph "Tenda AC15 Test Case"
        SetupEnv["Setup Environment"] --> StartNvram["Start NVRAM Listener"]
        StartNvram --> PatchFirmware["Patch Firmware"]
        PatchFirmware --> RunHttpd["Run httpd Binary"]
        RunHttpd --> SendHTTPRequest["Send HTTP Request"]
        SendHTTPRequest --> ValidateResponse["Validate Response"]
    end
```

Sources: [tests/test_tendaac15_httpd.py:33-105]()

## Integration with Code Quality Tools

The CI pipeline helps maintain code quality by running tests on each push and pull request, providing immediate feedback to developers.

```mermaid
flowchart LR
    subgraph "Development Workflow"
        DevCode["Developer Code"] -->|"Push/PR"| GHRepo["GitHub Repository"]
        GHRepo --> CIRun["CI Run"]
        CIRun -->|"Pass"| Merge["Ready to Merge"]
        CIRun -->|"Fail"| Feedback["Developer Feedback"]
        Feedback --> DevCode
    end
```

Sources: [.github/workflows/build-ci.yml:2-94]()

## Release Process

When a new version is ready for release, the following process is automated:

1. Code is tagged with a version number
2. CI builds Python packages
3. Packages are published to Test PyPI for verification
4. Upon successful verification, packages are published to production PyPI
5. Docker images are built and tagged with the version

Sources: [.github/workflows/pythonpublish.yml:22-45](), [.github/workflows/dockerimage.yml:3-24]()