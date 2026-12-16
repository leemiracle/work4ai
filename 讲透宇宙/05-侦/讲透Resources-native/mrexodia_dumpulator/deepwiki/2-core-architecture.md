<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/dumpulator · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dumpulator/__init__.py](src/dumpulator/__init__.py)
- [src/dumpulator/dumpulator.py](src/dumpulator/dumpulator.py)

</details>



This document explains the high-level architecture of the Dumpulator system, including its core components and how they interact. Dumpulator is a Windows minidump emulation framework that allows for execution of code from memory dumps. For specific details about memory management, see [Memory Management](#2.1), for module loading see [Module System](#2.2), for syscall handling see [System Call Handling](#2.3), and for handle management see [Handle Management](#2.4).

## System Overview

Dumpulator's architecture centers around emulating Windows processes from memory dump files. The system loads a minidump file, recreates the process memory space, and emulates code execution using the Unicorn Engine.

```mermaid
classDiagram
    class Dumpulator {
        +Registers regs
        +MemoryManager memory
        +ModuleManager modules
        +HandleManager handles
        +start()
        +stop()
        +call()
        +read/write()
        +allocate()
    }
    
    class Architecture {
        +x64: bool
        +ptr_size()
        +read/write()
    }
    
    class MemoryManager {
        +reserve()
        +commit()
        +protect()
        +query()
        +read/write()
    }
    
    class ModuleManager {
        +add()
        +find()
        +resolve_export()
        +map_module()
    }
    
    class HandleManager {
        +new()
        +get()
        +close()
        +duplicate()
    }
    
    class PageManager {
        +commit()
        +decommit()
        +protect()
    }
    
    class LazyPageManager {
        +handle_lazy_page()
    }

    class UnicornPageManager {
        +_uc: Uc
    }
    
    Architecture <|-- Dumpulator
    Dumpulator "1" --> "1" MemoryManager : owns
    Dumpulator "1" --> "1" ModuleManager : owns
    Dumpulator "1" --> "1" HandleManager : owns
    MemoryManager "1" --> "1" PageManager : uses
    PageManager <|-- LazyPageManager
    LazyPageManager "1" --> "1" UnicornPageManager : delegates to
```

Sources: [src/dumpulator/dumpulator.py:270-336](). 

Dumpulator inherits from the `Architecture` class, which provides architecture-specific operations (x86 or x64). It contains four main subsystems:

1. **Memory Manager**: Manages memory regions, committing, reserving, and protecting memory
2. **Module Manager**: Handles loading and managing modules (DLLs)
3. **Handle Manager**: Manages Windows handles to various objects
4. **System Call Handling**: Intercepts and processes Windows system calls

## Initialization Process

When a Dumpulator instance is created, it performs several initialization steps to set up the emulation environment.

```mermaid
flowchart TD
    A["__init__(minidump_file)"] --> B["Parse minidump file"]
    B --> C["Initialize CPU architecture (x86/x64)"]
    C --> D["Setup memory regions"]
    D --> E["Setup modules (DLLs)"]
    E --> F["Setup syscall tables"]
    F --> G["Setup emulator and CPU context"]
    G --> H["Setup handles"]
    H --> I["Setup registry"]

    subgraph "Memory Setup"
        D1["Load memory regions from dump"] --> D2["Map memory segments"] 
        D2 --> D3["Commit pages with proper permissions"]
    end

    subgraph "Module Setup"
        E1["Load module information"] --> E2["Parse PE headers"] 
        E2 --> E3["Extract exports"]
    end

    subgraph "Emulator Setup"
        G1["Initialize Unicorn Engine"] --> G2["Set up GDT entries"]
        G2 --> G3["Load thread context"] --> G4["Setup hooks"]
    end

    D --> D1
    E --> E1
    G --> G1
```

Sources: [src/dumpulator/dumpulator.py:270-336](), [src/dumpulator/dumpulator.py:383-467](), [src/dumpulator/dumpulator.py:795-877]()

The initialization process involves:

1. Loading the minidump file and determining the appropriate architecture (x86 or x64)
2. Setting up memory regions based on data from the minidump
3. Loading and parsing modules (DLLs) from the dump
4. Setting up system call tables for NT and Win32k syscalls
5. Initializing the CPU emulation environment with proper register values
6. Setting up hooks for syscalls, memory access, and exceptions
7. Setting up handle tables for file objects, registry, etc.

## Core Components

### Dumpulator Class

The `Dumpulator` class is the main entry point and central coordinator for the entire system. It inherits from `Architecture` and initializes all subsystems.

Key methods include:
- `start()`: Begins emulation at a specific address
- `stop()`: Stops emulation
- `call()`: Calls a function at a specific address
- `read()/write()`: Reads from or writes to memory
- `allocate()`: Allocates memory for use during emulation

Sources: [src/dumpulator/dumpulator.py:270-336](), [src/dumpulator/dumpulator.py:1098-1164]()

### Memory Management System

The memory management system consists of multiple layers:
- `MemoryManager`: High-level management of memory regions
- `PageManager`: Abstract base class for page operations
- `LazyPageManager`: Implements on-demand page commitment
- `UnicornPageManager`: Interfaces with Unicorn Engine's memory

```mermaid
classDiagram
    class MemoryManager {
        -List~MemoryRegion~ _regions
        -Dict~int, MemoryRegion~ _committed
        +find_region()
        +find_free()
        +reserve()
        +commit()
        +decommit()
        +protect()
        +query()
    }
    
    class PageManager {
        <<abstract>>
        +commit()
        +decommit()
        +protect()
        +read()
        +write()
    }
    
    class LazyPageManager {
        -PageManager child
        -Dict~int, LazyPage~ pages
        +handle_lazy_page()
    }
    
    class UnicornPageManager {
        -Uc _uc
        +commit()
        +decommit()
        +protect()
        +read()
        +write()
    }
    
    class LazyPage {
        +addr: int
        +protect: MemoryProtect
        +committed: bool
        +data: Optional[bytearray]
    }
    
    MemoryManager --> PageManager : uses
    PageManager <|-- LazyPageManager
    PageManager <|-- UnicornPageManager
    LazyPageManager --> UnicornPageManager : delegates to
    LazyPageManager --> LazyPage : manages
```

Sources: [src/dumpulator/dumpulator.py:82-253]()

The memory system implements Windows-like memory management with:
- Memory reservation (address space reservation)
- Memory commitment (actual allocation)
- Memory protection (read/write/execute permissions)
- Lazy loading of pages (on-demand)

### Module System

The module system handles loading of DLLs and managing their exports/imports:

- Parses PE headers from memory
- Extracts export tables for resolving function addresses
- Maps new modules when needed (e.g., for `LdrLoadDll`)
- Resolves import tables when mapping new modules

Sources: [src/dumpulator/dumpulator.py:795-877](), [src/dumpulator/dumpulator.py:1191-1286]()

### System Call Handling

Dumpulator intercepts Windows system calls (`syscall`/`sysenter` instructions) and redirects them to Python implementations:

```mermaid
sequenceDiagram
    participant App as "Emulated Code"
    participant Uc as "Unicorn Engine"
    participant Hook as "_hook_syscall"
    participant Dp as "Dumpulator"
    participant Impl as "Syscall Implementation"
    
    App->>Uc: Execute syscall instruction
    Uc->>Hook: Trigger hook
    Hook->>Dp: Extract syscall number & args
    
    alt Implemented syscall
        Dp->>Impl: Call Python implementation
        Impl->>Dp: Return status
        Dp->>App: Set status in RAX/EAX
    else Unimplemented syscall
        Dp->>App: Return STATUS_NOT_IMPLEMENTED
    end
```

Sources: [src/dumpulator/dumpulator.py:1590-1685]()

The syscall handling process:
1. A hook function intercepts `syscall`/`sysenter` instructions
2. The syscall number is extracted from RAX/EAX
3. Arguments are extracted based on calling convention (x64/x86)
4. The appropriate Python implementation is called
5. Return value is placed in RAX/EAX
6. Execution continues after the syscall instruction

### Exception Handling System

Dumpulator implements Windows-like exception handling to deal with memory access violations, breakpoints, and other exceptions:

```mermaid
flowchart TD
    A["Memory violation/Interrupt"] --> B["_hook_mem/_hook_interrupt"]
    B --> C["Create ExceptionInfo"]
    C --> D["Stop emulation"]
    D --> E["handle_exception()"]
    E --> F["Set up exception record on stack"]
    F --> G["Jump to KiUserExceptionDispatcher"]
    G --> H["Windows exception handling"]
    H --> I["Resume execution"]

    subgraph "Exception Types"
        T1["Memory violation"]
        T2["Interrupt (e.g., int3)"]
        T3["Invalid instruction"]
        T4["Context switch"]
    end
```

Sources: [src/dumpulator/dumpulator.py:961-1096](), [src/dumpulator/dumpulator.py:1310-1425]()

When an exception occurs:
1. Unicorn Engine reports it through a hook
2. Dumpulator creates an `ExceptionInfo` object with details
3. Emulation is stopped temporarily
4. `handle_exception()` prepares an exception record and context on the stack
5. Execution jumps to `KiUserExceptionDispatcher` (from ntdll.dll)
6. Windows' native exception handling mechanism takes over
7. Execution resumes at an appropriate handler or terminates

## Execution Flow

The overall execution flow in Dumpulator involves:

```mermaid
flowchart TD
    A["start(address)"] --> B["emu_start()"]
    B --> C{"Exception?"}
    
    C -->|"Yes"| D["handle_exception()"]
    D --> E["KiUserExceptionDispatcher"]
    E --> F["Windows exception handling"]
    F --> B
    
    C -->|"No"| G{"Syscall?"}
    G -->|"Yes"| H["_hook_syscall()"]
    H --> I["Execute syscall implementation"]
    I --> B
    
    G -->|"No"| J{"Memory access?"}
    J -->|"Yes"| K["_hook_mem()"]
    K --> L["handle_lazy_page()"]
    L --> B
    
    J -->|"No"| M{"End condition?"}
    M -->|"No"| B
    M -->|"Yes"| N["End execution"]
```

Sources: [src/dumpulator/dumpulator.py:1098-1164]()

The execution loop:
1. Starts at a specified address using `start()`
2. Unicorn Engine emulates CPU instructions
3. Hooks intercept special events (syscalls, memory access, exceptions)
4. Exception handling mechanism deals with errors
5. Execution continues until a stopping condition is met (e.g., reaching a specified address or an unhandled exception)

## Integration with External Components

Dumpulator integrates with several external components:

1. **Unicorn Engine**: Powers the CPU emulation
2. **PE File Parser**: Parses PE format for module loading
3. **Minidump Parser**: Extracts information from dump files
4. **Capstone**: Disassembles code for debugging and tracing

Sources: [src/dumpulator/dumpulator.py:11-22]()

## Key API Methods

The main API methods for using Dumpulator include:

| Method | Description |
|--------|-------------|
| `__init__(minidump_file)` | Initialize with a minidump file |
| `start(addr)` | Start execution at the specified address |
| `stop()` | Stop execution |
| `call(addr, args)` | Call a function at the specified address with arguments |
| `read(addr, size)` | Read memory |
| `write(addr, data)` | Write memory |
| `allocate(size)` | Allocate memory |
| `map_module(data)` | Map a new module into memory |

Sources: [src/dumpulator/dumpulator.py:897-908](), [src/dumpulator/dumpulator.py:1098-1164](), [src/dumpulator/dumpulator.py:1191-1286]()

## Summary

Dumpulator's core architecture is built around CPU emulation with hooks for system calls and memory management. It recreates a Windows process environment from a memory dump, allowing for analysis and execution of code within that environment. The system's modular design separates concerns between memory management, module handling, syscall implementation, and exception processing.

The architecture follows Windows' own design patterns, implementing concepts like memory regions, PE module loading, NT system calls, and structured exception handling. This allows for accurate emulation of Windows processes while providing detailed control and inspection capabilities.

---

