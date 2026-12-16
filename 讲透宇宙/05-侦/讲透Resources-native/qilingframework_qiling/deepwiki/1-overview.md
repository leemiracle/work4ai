<!-- source: DeepWiki mcp.deepwiki.com · repo qilingframework/qiling · page 1 Overview · fetched 2026-11-16 -->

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

