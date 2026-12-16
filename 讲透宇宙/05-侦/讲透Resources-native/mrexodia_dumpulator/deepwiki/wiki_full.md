# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [README.md](README.md)
- [src/dumpulator/dumpulator.py](src/dumpulator/dumpulator.py)
- [tests/getting-started.py](tests/getting-started.py)

</details>



Dumpulator is a lightweight library for emulating code from Windows minidump files. It provides a framework that enables security researchers, malware analysts, and reverse engineers to execute and analyze code from process memory dumps without requiring a full Windows environment.

## Purpose and Scope

Dumpulator is designed to bridge the gap between static analysis and full dynamic analysis by allowing targeted execution of specific functions from a memory dump. The library handles:

- Loading and parsing minidump files to recreate process memory state
- Executing specific functions with custom arguments
- Emulating Windows system calls and handle-based objects
- Providing memory manipulation capabilities
- Supporting exception handling mechanisms

For detailed usage information, see the [Basic Usage](#4.1) and [Advanced Usage](#4.2) wiki pages.

## System Architecture

Dumpulator Component Diagram:

```mermaid
graph TD
    User["User Code"] --> Dumpulator["class Dumpulator"]
    
    subgraph "CoreComponents"
        Dumpulator --> MemoryManager["class MemoryManager"]
        Dumpulator --> ModuleManager["class ModuleManager"]
        Dumpulator --> HandleManager["class HandleManager"]
        Dumpulator --> SyscallHandler["Syscall Handling"]
    end
    
    Dumpulator --> UnicornEngine["Unicorn Engine API"]
    
    MemoryManager --> PageManager["class PageManager"]
    PageManager --> LazyPageManager["class LazyPageManager"]
    LazyPageManager --> UnicornPageManager["class UnicornPageManager"]
    
    ModuleManager --> Module["class Module"]
    HandleManager --> AbstractObject["class AbstractObject"]
```

Sources: [src/dumpulator/dumpulator.py:270-1147](), [src/dumpulator/dumpulator.py:82-254]()

## Core Components

### Dumpulator Class

The `Dumpulator` class ([src/dumpulator/dumpulator.py:270-1147]()) serves as the main orchestrator that:

- Loads minidump files
- Coordinates between subsystems
- Provides the API for users
- Controls execution flow

```python
dp = Dumpulator("example.dmp")  # Initialize with minidump file
dp.call(0x140001000, [arg1, arg2])  # Call a function with arguments
```

### Memory Management System

The memory system ([src/dumpulator/dumpulator.py:82-254]()) implements a hierarchical page management architecture:

- `MemoryManager` - High-level memory region management
- `PageManager` - Abstract interface for page operations
- `LazyPageManager` - Optimizes memory usage with on-demand page loading
- `UnicornPageManager` - Interfaces with Unicorn Engine's memory system

These components work together to provide memory operations such as allocation, protection, and reading/writing.

### Module System

The module system handles Windows DLLs found in the dump:

- Parses PE headers from memory
- Resolves imports and exports
- Maps modules into the emulated address space
- Provides module lookup by name or address

### System Call Handling

Dumpulator intercepts Windows system calls through CPU instruction hooks:

```mermaid
sequenceDiagram
    participant App as "Emulated Application"
    participant Uc as "Unicorn Engine"
    participant Hook as "Hook Functions"
    participant Dp as "Dumpulator"
    participant Syscall as "Syscall Implementation"
    
    App->>Uc: Execute syscall instruction
    Uc->>Hook: _hook_syscall()
    Hook->>Dp: Extract syscall number & arguments
    Dp->>Dp: Look up in syscall table
    
    alt "Implemented syscall"
        Dp->>Syscall: Call implementation
        Syscall->>Dp: Return status
    else "Unimplemented syscall"
        Dp->>Dp: Return STATUS_NOT_IMPLEMENTED
    end
    
    Dp->>Hook: Set status in register
    Hook->>Uc: Continue execution
    Uc->>App: Resume after syscall
```

Sources: [src/dumpulator/dumpulator.py:760-766]()

### Handle Management

The handle management system emulates Windows handle-based objects:

- Manages file, registry, event, and other Windows objects
- Provides an object-oriented interface for interactions
- Implements handle operations like duplication and closing

## Initialization Process

When creating a new Dumpulator instance, the following initialization process occurs:

```mermaid
flowchart TD
    Init["__init__(minidump_file)"] --> ParseMinidump["Parse Minidump File"]
    ParseMinidump --> SetupMemory["_setup_memory()"]
    SetupMemory --> SetupModules["_setup_modules()"]
    SetupModules --> SetupSyscalls["_setup_syscalls()"]
    SetupSyscalls --> SetupEmulator["_setup_emulator(thread)"]
    SetupEmulator --> SetupHandles["_setup_handles()"]
    SetupHandles --> SetupRegistry["_setup_registry()"]
```

Sources: [src/dumpulator/dumpulator.py:271-342]()

1. The minidump file is parsed to extract memory regions, modules, and thread contexts
2. Memory regions are set up according to the dump
3. Modules (DLLs) are loaded and imports/exports are resolved
4. System call handlers are configured
5. CPU registers and hooks are initialized
6. Handle objects and registry keys are set up

## Basic Usage Example

Here's a simple example that demonstrates the core functionality of Dumpulator:

```python
from dumpulator import Dumpulator

# Load a minidump file
dp = Dumpulator("example.dmp")

# Allocate memory for results
buffer = dp.allocate(256)

# Call a function with arguments
dp.call(0x140001000, [buffer, 0x140017000])

# Read the result as a string
result = dp.read_str(buffer)
print(f"Result: '{result}'")
```

Sources: [tests/getting-started.py:1-7]()

## Key Capabilities

### Memory Operations

Dumpulator provides a comprehensive set of memory manipulation functions:

- `read(addr, size)` - Read raw bytes from memory
- `write(addr, data)` - Write bytes to memory 
- `read_str(addr)` - Read a null-terminated string
- `allocate(size)` - Allocate memory for use during emulation
- Memory protection management via the memory manager

### Execution Control

The library offers several methods for controlling execution:

- `call(addr, args)` ([src/dumpulator/dumpulator.py:906-930]()) - Call a function with arguments
- `start(begin, end)` ([src/dumpulator/dumpulator.py:1098-1147]()) - Start execution at a specific address
- `stop()` - Stop the current execution
- Exception handling with the ability to register custom handlers

### System Call Customization

Dumpulator allows customizing system call behavior through the `@syscall` decorator:

```python
from dumpulator import syscall, Dumpulator
from dumpulator.native import *

@syscall
def ZwQuerySystemInformation(dp: Dumpulator,
                            SystemInformationClass: SYSTEM_INFORMATION_CLASS,
                            SystemInformation: PVOID,
                            SystemInformationLength: ULONG,
                            ReturnLength: P[ULONG]
                            ):
    # Custom implementation
    return STATUS_SUCCESS
```

## Advantages

What sets Dumpulator apart from other sandboxes:

- Uses real process memory from the dump, making emulation more accurate
- Minimizes the need to emulate the entire Windows environment
- Focuses on specific functions of interest rather than full process execution
- Provides a simple API for common operations
- Allows customization of system call behavior

## Related Wiki Pages

For more detailed information on specific components, refer to:

- [Core Architecture](#2)
- [Memory Management](#2.1)
- [Module System](#2.2)
- [System Call Handling](#2.3)
- [Handle Management](#2.4)
- [Usage Guide](#4)

Sources: [src/dumpulator/dumpulator.py](), [README.md]()

---

# Page: Core Architecture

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

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dumpulator/details.py](src/dumpulator/details.py)
- [src/dumpulator/dumpulator.py](src/dumpulator/dumpulator.py)
- [src/dumpulator/memory.py](src/dumpulator/memory.py)
- [tests/memory_test.py](tests/memory_test.py)

</details>



## Overview

The Memory Management system in Dumpulator is responsible for emulating Windows memory behaviors, including memory allocation, protection, and access control. This subsystem manages how memory regions are reserved, committed, and accessed during the emulation of memory dump files.

This page describes the internal architecture of the memory management system, how it's structured, and how it interacts with the Unicorn Engine for low-level memory operations.

For information about the Module System which uses the memory management system to load DLLs and resolve imports/exports, see [Module System](#2.2).

## Architecture

The memory management system consists of several layered components that work together to provide memory management capabilities:

```mermaid
classDiagram
    class "MemoryManager" {
        +List~MemoryRegion~ _regions
        +Dict~int, MemoryRegion~ _committed
        +reserve()
        +commit()
        +decommit()
        +protect()
        +query()
        +read/write()
    }
    
    class "MemoryRegion" {
        +int start
        +int size
        +MemoryProtect protect
        +MemoryType type
        +int commit_count
        +overlaps()
    }
    
    class "PageManager" {
        <<abstract>>
        +commit()
        +decommit()
        +protect()
        +read()
        +write()
    }
    
    class "LazyPageManager" {
        -PageManager child
        -Dict~int, LazyPage~ pages
        +handle_lazy_page()
    }
    
    class "UnicornPageManager" {
        -Uc _uc
        +commit()
        +decommit()
        +protect()
        +read()
        +write()
    }
    
    class "LazyPage" {
        +int addr
        +MemoryProtect protect
        +bool committed
        +Optional~bytearray~ data
    }
    
    "MemoryManager" --> "MemoryRegion" : manages
    "MemoryManager" --> "PageManager" : uses
    "PageManager" <|-- "LazyPageManager"
    "PageManager" <|-- "UnicornPageManager"
    "LazyPageManager" --> "UnicornPageManager" : delegates to
    "LazyPageManager" --> "LazyPage" : manages
```

Sources: [src/dumpulator/memory.py:1-442](), [src/dumpulator/dumpulator.py:82-252]()

### Key Components

1. **MemoryManager**: The high-level interface that handles memory operations like reserving, committing, and querying memory regions.

2. **PageManager**: An abstract class defining the interface for low-level memory operations.

3. **UnicornPageManager**: A concrete implementation of PageManager that interfaces with the Unicorn Engine to perform actual memory operations.

4. **LazyPageManager**: A PageManager implementation that adds lazy loading capabilities, only committing pages when they are accessed.

5. **MemoryRegion**: Represents a contiguous block of memory with specific attributes like protection and type.

6. **LazyPage**: Represents a page that can be lazily loaded, storing its protection and data until it's committed.

Sources: [src/dumpulator/memory.py:40-93](), [src/dumpulator/memory.py:94-108](), [src/dumpulator/dumpulator.py:82-102](), [src/dumpulator/dumpulator.py:104-113](), [src/dumpulator/dumpulator.py:114-252]()

## Memory States and Protection

Memory in Dumpulator, similar to Windows, can be in different states and have different protection attributes.

### Memory States

```mermaid
stateDiagram-v2
    [*] --> "MEM_FREE"
    "MEM_FREE" --> "MEM_RESERVE" : reserve()
    "MEM_RESERVE" --> "MEM_COMMIT" : commit()
    "MEM_COMMIT" --> "MEM_RESERVE" : decommit()
    "MEM_RESERVE" --> "MEM_FREE" : release()
    "MEM_COMMIT" --> "MEM_FREE" : release()
```

- **MEM_FREE**: Memory that is not committed or reserved and is available for allocation.
- **MEM_RESERVE**: Memory that has been reserved but not committed. No physical storage is allocated.
- **MEM_COMMIT**: Memory that has been committed and is ready for use.

Sources: [src/dumpulator/memory.py:35-38]()

### Memory Protection

Memory protection attributes control access rights to memory pages:

| Protection Flag | Description | Unicorn Equivalent |
|-----------------|-------------|-------------------|
| PAGE_NOACCESS | No access | UC_PROT_NONE |
| PAGE_READONLY | Read-only access | UC_PROT_READ |
| PAGE_READWRITE | Read and write access | UC_PROT_READ \| UC_PROT_WRITE |
| PAGE_EXECUTE | Execute access | UC_PROT_EXEC \| UC_PROT_READ |
| PAGE_EXECUTE_READ | Execute and read access | UC_PROT_EXEC \| UC_PROT_READ |
| PAGE_EXECUTE_READWRITE | Execute, read, and write access | UC_PROT_ALL |
| PAGE_GUARD | Guard page (triggers an exception when accessed) | UC_PROT_NONE |

Sources: [src/dumpulator/memory.py:8-27](), [src/dumpulator/details.py:10-28]()

### Memory Types

Memory regions can be of different types:

- **MEM_PRIVATE**: Private memory that cannot be shared.
- **MEM_MAPPED**: Memory that is mapped into the virtual address space.
- **MEM_IMAGE**: Memory that is mapped from an executable image.

Sources: [src/dumpulator/memory.py:29-33]()

## Memory Operations

### Memory Lifecycle

The memory management system follows the Windows memory allocation pattern:

1. **Reserve** memory space (creates a placeholder in the virtual address space)
2. **Commit** memory (allocates actual physical storage)
3. **Use** the memory (read, write, execute)
4. **Decommit** memory (releases physical storage)
5. **Release** memory (removes the placeholder from virtual address space)

```mermaid
sequenceDiagram
    participant "Client Code" as C
    participant "MemoryManager" as MM
    participant "PageManager" as PM
    participant "UnicornEngine" as UE
    
    C->>MM: reserve(addr, size, protect)
    MM->>MM: Create MemoryRegion
    MM-->>C: Return success
    
    C->>MM: commit(addr, size, protect)
    MM->>MM: Find parent region
    MM->>PM: commit(addr, size, protect)
    PM->>UE: mem_map(addr, size, perms)
    PM-->>MM: Return success
    MM-->>C: Return success
    
    C->>MM: decommit(addr, size)
    MM->>MM: Find parent region
    MM->>PM: decommit(addr, size)
    PM->>UE: mem_unmap(addr, size)
    PM-->>MM: Return success
    MM-->>C: Return success
    
    C->>MM: protect(addr, size, newProtect)
    MM->>MM: Find parent region
    MM->>PM: protect(addr, size, newProtect)
    PM->>UE: mem_protect(addr, size, perms)
    PM-->>MM: Return success
    MM-->>C: Return old protection
```

Sources: [src/dumpulator/memory.py:184-206](), [src/dumpulator/memory.py:268-296](), [src/dumpulator/memory.py:298-306](), [src/dumpulator/memory.py:308-330]()

### Memory Query

The `query` method is used to retrieve information about memory at a specific address:

```mermaid
flowchart TD
    A["query(address)"] --> B["Get containing page"]
    B --> C{"Find region for address"}
    C -->|"Region found"| D["Create MemoryBasicInformation"]
    C -->|"No region"| E["Report as MEM_FREE"]
    D --> F{"Page committed?"}
    F -->|"Yes"| G["Set state=MEM_COMMIT\nSet protection"]
    F -->|"No"| H["Set state=MEM_RESERVE"]
    G --> I["Return MemoryBasicInformation"]
    H --> I
    E --> I
```

Sources: [src/dumpulator/memory.py:332-403]()

### Memory Access

The memory management system provides methods to read and write memory:

```python
# Read memory
data = memory_manager.read(address, size)

# Write memory
memory_manager.write(address, data)
```

These operations delegate to the underlying PageManager implementation, which ultimately uses the Unicorn Engine to perform the actual memory access.

Sources: [src/dumpulator/memory.py:414-418](), [src/dumpulator/dumpulator.py:896-905]()

## Lazy Page Management

A key feature of Dumpulator's memory system is lazy page management. This allows pages to be committed only when they are actually accessed, which is particularly useful for large memory dumps where only a portion of the memory may be used during emulation.

### How It Works

1. When memory is reserved and committed using a LazyPageManager, the pages are not immediately committed to the Unicorn Engine.
2. Instead, a LazyPage object is created for each page, storing its address, protection, and a flag indicating it's not committed.
3. When memory is accessed (read, write, or execute), if the page is not committed, the `handle_lazy_page` method is called.
4. This method commits the page to the Unicorn Engine and copies any data that was written to the lazy page.

```mermaid
flowchart TD
    A["Memory access\nto address"] --> B["Memory invalid\nevent triggered"]
    B --> C["_hook_mem called"]
    C --> D["handle_lazy_page(addr, size)"]
    D --> E{"Page in lazy pages?"}
    E -->|"Yes"| F{"Page committed?"}
    F -->|"No"| G["Commit page to Unicorn"]
    G --> H{"Page has data?"}
    H -->|"Yes"| I["Write data to Unicorn"]
    H -->|"No"| J["Return success"]
    I --> J
    F -->|"Yes"| J
    E -->|"No"| K["Return failure"]
```

Sources: [src/dumpulator/dumpulator.py:114-252](), [src/dumpulator/dumpulator.py:140-158]()

### Benefits of Lazy Page Management

1. **Memory Efficiency**: Only commit pages that are actually used, saving memory.
2. **Performance**: Faster initialization as pages are only mapped into Unicorn when needed.
3. **Flexibility**: Can emulate larger memory spaces than would fit in the host machine's memory.

## Interaction with Unicorn Engine

The UnicornPageManager is the bridge between Dumpulator's memory system and the Unicorn Engine. It implements the PageManager interface and translates Dumpulator memory operations into Unicorn Engine API calls.

### Memory Protection Mapping

When memory protection is set in Dumpulator, it needs to be translated to Unicorn Engine protection flags:

```python
def map_unicorn_perms(protect: MemoryProtect):
    # Map from Dumpulator (Windows) protection flags to Unicorn Engine protection flags
    # For example, PAGE_READWRITE maps to UC_PROT_READ | UC_PROT_WRITE
```

This mapping ensures that memory protection in Dumpulator behaves like in a real Windows system.

Sources: [src/dumpulator/details.py:10-28]()

### Implementation Details

The UnicornPageManager class implements these methods:

- **commit**: Maps memory in Unicorn Engine with specified protection
- **decommit**: Unmaps memory from Unicorn Engine
- **protect**: Changes protection of memory in Unicorn Engine
- **read**: Reads memory from Unicorn Engine
- **write**: Writes memory to Unicorn Engine

Each of these methods directly calls the corresponding method in the Unicorn Engine API.

Sources: [src/dumpulator/dumpulator.py:82-102]()

## Memory Layout Initialization

When loading a memory dump, Dumpulator initializes the memory layout based on the information in the dump file:

1. Parse memory regions from the dump
2. Reserve memory regions in the Dumpulator memory manager
3. Commit memory pages that are committed in the dump
4. Load memory contents from the dump

```mermaid
flowchart TD
    A["_setup_memory()"] --> B["Parse regions from dump"]
    B --> C["For each region"]
    C --> D["Reserve address space"]
    D --> E["For each committed page"]
    E --> F["Commit page with protection"]
    F --> G["Load memory content"]
    G --> H["Initialize memory regions"]
    H --> I["Mark special regions"]
```

Special regions like KUSER_SHARED_DATA, stacks, and heaps are also identified and marked for better debugging and analysis.

Sources: [src/dumpulator/dumpulator.py:408-464]()

## Memory Region Information

The memory manager maintains information about memory regions for debugging and analysis purposes:

```python
# Set information about a memory region
memory_manager.set_region_info(address, "Region name")

# Query information about a memory region
info = memory_manager.query(address)
print(info.info)  # Prints information about the region
```

This information is displayed when printing the memory map, making it easier to understand the memory layout during debugging.

Sources: [src/dumpulator/memory.py:420-438](), [src/dumpulator/dumpulator.py:343-366]()

## Memory Testing

The memory management system includes unit tests to ensure correct behavior:

1. Testing memory reservation
2. Testing memory commitment
3. Testing memory protection changes
4. Testing memory queries

The tests use a MockPageManager to verify that the correct actions are taken without relying on the Unicorn Engine.

Sources: [tests/memory_test.py:1-107]()

---

# Page: Module System

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dumpulator/dumpulator.py](src/dumpulator/dumpulator.py)
- [src/dumpulator/modules.py](src/dumpulator/modules.py)

</details>



The Module System in Dumpulator is responsible for loading, managing, and resolving imports/exports for Windows modules (DLLs) in the emulated environment. It provides the foundation for executing code across module boundaries and finding functions by name or ordinal.

## Overview

Dumpulator's Module System provides functionality to:

1. Parse and load modules from memory dumps
2. Track module base addresses, sizes, and entry points
3. Manage module exports (functions that can be called)
4. Resolve imports (references to functions in other modules)
5. Support forwarded exports (redirections to other modules)

The Module System interacts closely with the [Memory Management System](#2.1) which allocates and manages the memory regions where modules are loaded.

## Architecture

The Module System consists of three main components that work together to manage modules and their exports:

### Module System Components

```mermaid
classDiagram
    class ModuleManager {
        +_memory: MemoryManager
        +_name_lookup: Dict[str, int]
        +_modules: Dict[int, Module]
        +main: int
        +add(pe, path): Module
        +find(key): Module
        +resolve_export(module, function): ModuleExport
    }
    
    class Module {
        +pe: PE
        +path: str
        +name: str
        +exports: List[ModuleExport]
        +base: int
        +size: int
        +entry: int
        +find_export(key): ModuleExport
    }
    
    class ModuleExport {
        +address: int
        +ordinal: int
        +name: str
        +forward: Optional[Tuple]
    }
    
    ModuleManager "1" --> "*" Module : manages
    Module "1" --> "*" ModuleExport : contains
    ModuleManager --> MemoryManager : uses
```

Sources: [src/dumpulator/modules.py:86-142](), [src/dumpulator/modules.py:15-84](), [src/dumpulator/modules.py:8-14]()

### Key Components

1. **ModuleManager**: The central registry for all loaded modules. It maintains dictionaries for looking up modules by name or address and provides methods for resolving exports.

2. **Module**: Represents a single loaded DLL, containing information about its base address, size, entry point, and exports.

3. **ModuleExport**: Represents a single exported function within a module, containing its address, ordinal, name, and forwarding information if applicable.

## Module Loading Process

The Module System loads modules either from minidumps or dynamically during emulation. The process involves:

### Module Loading Flow

```mermaid
flowchart TD
    A["Minidump/File Data"] --> B["Parse PE Header"]
    B --> C["Reserve Memory"]
    C --> D["Calculate Image Size"]
    D --> E["Map Sections"]
    E --> F["Apply Relocations"]
    F --> G["Parse Exports"]
    G --> H["Resolve Imports"]
    H --> I["Add to ModuleManager"]
    
    subgraph "Section Mapping"
        E1["Map Headers"] --> E2["Set Memory Protections"]
        E2 --> E3["Write Section Data"]
    end
    
    E --> E1
    
    subgraph "Import Resolution"
        H1["Find Import Descriptor"] --> H2["Resolve Import by Name/Ordinal"]
        H2 --> H3["Write Address to IAT"]
    end
    
    H --> H1
```

Sources: [src/dumpulator/dumpulator.py:1191-1286](), [src/dumpulator/dumpulator.py:795-844]()

### Initial Module Setup

During initialization, Dumpulator extracts modules from the minidump and sets them up in memory:

1. Modules are loaded from the minidump's module list
2. PE headers are parsed to extract metadata
3. Memory regions are reserved and committed for each module
4. Section information is stored in memory regions for debugging
5. Module information is added to the `ModuleManager`

```python
# Simplified pseudocode showing the module setup process
def _setup_modules():
    for minidump_module in minidump.modules:
        # Read module data from memory
        module_data = read(module.base, module.size)
        
        # Parse PE file format
        pe = PE(data=module_data)
        
        # Add sections to memory regions
        for section in pe.sections:
            set_region_info(base + index, section.Name)
            
        # Add module to manager
        modules.add(pe, path)
```

Sources: [src/dumpulator/dumpulator.py:795-844]()

## Dynamic Module Loading

Dumpulator can also load additional modules during emulation:

1. **map_module**: Maps a module into memory from a raw file buffer
   - Allocates memory at a specified or available address
   - Applies relocations to adjust for the actual load address
   - Resolves imports against already loaded modules
   - Writes the PE header and sections to memory with appropriate protections

2. **load_dll**: Higher-level function that emulates the Windows `LdrLoadDll` function
   - Creates a file mapping for the DLL
   - Calls into the emulated `LdrLoadDll` function

Sources: [src/dumpulator/dumpulator.py:1191-1308]()

## Import and Export Resolution

### Export Parsing

When a module is loaded, its export table is parsed to extract:
- Function addresses
- Ordinal numbers
- Function names
- Forwarded exports (redirections to other modules)

These are stored in the Module object for efficient lookup:

```python
# Simplified pseudocode of export parsing
def _parse_pe():
    # Parse export directory
    for export in pe.DIRECTORY_ENTRY_EXPORT.symbols:
        if export.forwarder:
            # Handle forwarded export
            forward = export.forwarder.split(".")
            export = ModuleExport(0, ordinal, name, forward)
        else:
            # Regular export
            address = base + export.address
            export = ModuleExport(address, ordinal, name)
            
        # Add to lookup tables
        _exports_by_address[address] = export
        _exports_by_ordinal[ordinal] = export
        _exports_by_name[name] = export
```

Exports are indexed by:
1. Address - for finding the function at a specific address
2. Ordinal - for resolving imports by ordinal
3. Name - for resolving imports by name

Sources: [src/dumpulator/modules.py:34-59]()

### Import Resolution

When loading a module, imports are resolved by:

1. Finding the import table in the PE file
2. For each import, looking up the corresponding export in the target module
3. Writing the resolved address into the Import Address Table (IAT)

```mermaid
sequenceDiagram
    participant IAT as "Import Address Table"
    participant ModuleManager as "ModuleManager"
    participant TargetModule as "Target Module"
    participant Export as "ModuleExport"
    
    Note over IAT: Need to resolve import
    IAT->>ModuleManager: resolve_export("ntdll.dll", "NtCreateFile")
    ModuleManager->>TargetModule: find("ntdll.dll")
    TargetModule->>ModuleManager: ntdll_module
    ModuleManager->>TargetModule: find_export("NtCreateFile")
    TargetModule->>Export: Look up in _exports_by_name
    Export->>TargetModule: export_entry
    
    alt Export is forwarded
        TargetModule->>ModuleManager: Recursive resolve_export
        ModuleManager->>IAT: final_address
    else Export is direct
        TargetModule->>IAT: export.address
    end
    
    Note over IAT: Write address to IAT
```

Sources: [src/dumpulator/dumpulator.py:1214-1249](), [src/dumpulator/modules.py:119-126]()

### Forwarded Exports

The Module System handles forwarded exports, where one module redirects a function call to another:

1. When a forwarded export is encountered, it's stored with the target module and function name
2. When resolving, the system recursively follows the forwarding chain until it finds the actual implementation
3. This supports API sets and other Windows forwarding mechanisms

```python
# Pseudocode for forwarded export resolution
def resolve_export(module_key, function_key):
    module = find(module_key)
    export = module.find_export(function_key)
    
    if export.forward is not None:
        # Recursively resolve the forwarded export
        return resolve_export(export.forward[0], export.forward[1])
    
    return export
```

Sources: [src/dumpulator/modules.py:119-126]()

## Module Management Operations

The ModuleManager provides several key operations:

### Finding Modules and Exports

```python
# Find a module by name or address
module = modules.find("ntdll.dll")  # By name
module = modules.find(0x7ffe0000)   # By address

# Find an export in a module
export = module.find_export("NtCreateFile")  # By name
export = module.find_export(42)              # By ordinal
export = module.find_export(0x7ffe1234)      # By address

# Resolve an export across modules (handles forwarding)
export = modules.resolve_export("kernel32.dll", "CreateFileW")
```

### Module Iteration

The ModuleManager is iterable, allowing you to enumerate all loaded modules:

```python
# Iterate through all modules
for module in modules:
    print(f"Module: {module.name}, Base: {hex(module.base)}, Size: {hex(module.size)}")
```

### Module Information

Each Module object provides essential information about the loaded DLL:

| Property | Description |
|----------|-------------|
| `name`   | Short name of the module (e.g., "ntdll.dll") |
| `path`   | Full path of the module |
| `base`   | Base address where the module is loaded |
| `size`   | Size of the module in memory |
| `entry`  | Entry point address (for executables) |
| `exports`| List of all exported functions |

Sources: [src/dumpulator/modules.py:86-142](), [src/dumpulator/modules.py:15-84]()

## Implementation Details

### Module Identification

Modules can be identified by:
1. Base address - the memory address where the module is loaded
2. Name - the filename of the module (e.g., "ntdll.dll")
3. Path - the full path of the module

The ModuleManager maintains a dictionary mapping all these identifiers to the actual module objects.

### Memory Integration

The Module System integrates with the Memory Management System:
1. Memory regions are reserved and committed for modules
2. The Module object is stored as metadata in the memory region
3. Looking up a module by address uses memory regions for efficient search

This integration allows for bidirectional lookups:
- Given an address, find which module contains it
- Given a module name, find its memory region

Sources: [src/dumpulator/modules.py:92-102](), [src/dumpulator/dumpulator.py:795-844]()

### PE File Handling

The Module System uses the `pefile` library to parse PE headers and extract:
1. Section information (size, protection, content)
2. Export tables
3. Import tables
4. Relocations

During module loading, PE section data is written to memory and protection flags are set according to the section characteristics.

Sources: [src/dumpulator/dumpulator.py:1191-1286]()

## Common Use Cases

1. **Looking up a function by name**:
   ```python
   # Find the NtCreateFile function in ntdll.dll
   export = dumpulator.modules.resolve_export("ntdll.dll", "NtCreateFile")
   address = export.address
   ```

2. **Mapping a new module**:
   ```python
   # Load a DLL from a file
   with open("mymodule.dll", "rb") as f:
       file_data = f.read()
   module = dumpulator.map_module(file_data, "C:\\path\\to\\mymodule.dll")
   ```

3. **Finding which module contains an address**:
   ```python
   # Determine which module an address belongs to
   module = dumpulator.modules.find(address)
   if module:
       print(f"Address {hex(address)} is in {module.name}")
   ```

4. **Getting information about the main module**:
   ```python
   # Get the process's main module
   main_module = dumpulator.modules.find(dumpulator.modules.main)
   print(f"Main module: {main_module.name}, Entry: {hex(main_module.entry)}")
   ```

---

# Page: System Call Handling

# System Call Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dumpulator/dumpulator.py](src/dumpulator/dumpulator.py)
- [src/dumpulator/ntsyscalls.py](src/dumpulator/ntsyscalls.py)
- [tests/emulate-process.py](tests/emulate-process.py)

</details>



This document describes how Dumpulator intercepts, dispatches, and emulates Windows system calls (syscalls). It explains the architecture of the syscall handling subsystem, the process of syscall interception, and the implementation of syscall handlers. For information about implementing custom syscalls, see [Custom Syscall Implementation](#4.3).

## Overview

The System Call Handling subsystem is a core component of Dumpulator that allows it to emulate the execution of code from memory dumps by providing implementations of Windows NT system calls. These system calls are the interface between user mode applications and kernel mode services in Windows.

In Dumpulator, system calls are intercepted at the CPU instruction level, processed by hook functions, and dispatched to appropriate implementations based on syscall tables derived from Windows system libraries.

Sources: [src/dumpulator/dumpulator.py:23-24](), [src/dumpulator/dumpulator.py:325-327]()

## System Call Architecture

Dumpulator's system call architecture consists of several key components:

1. **Syscall Registration** - A mechanism to register syscall implementations
2. **Syscall Tables** - Tables that map syscall numbers to implementations
3. **Syscall Interception** - Hooks that capture syscall instructions
4. **Syscall Dispatch** - Logic that routes syscalls to their implementations
5. **Syscall Implementations** - The actual emulated functionality

The following diagram illustrates the system call subsystem architecture:

```mermaid
classDiagram
    class "Dumpulator" {
        +syscalls: List
        +win32k_syscalls: List
        +_setup_syscalls()
    }
    
    class "syscall decorator" {
        +register syscall function
    }
    
    class "syscall_functions dict" {
        +map name to implementation
    }
    
    class "NT Syscall Implementations" {
        +ZwAllocateVirtualMemory()
        +ZwFreeVirtualMemory()
        +ZwCreateFile()
        +ZwClose()
        +etc...
    }
    
    class "Unicorn Hook Functions" {
        +_hook_syscall()
    }
    
    "Dumpulator" --> "syscall_functions dict" : uses
    "Dumpulator" --> "Unicorn Hook Functions" : registers
    "syscall decorator" --> "syscall_functions dict" : populates
    "NT Syscall Implementations" --> "syscall decorator" : uses
    "Unicorn Hook Functions" --> "NT Syscall Implementations" : dispatches to
```

Sources: [src/dumpulator/dumpulator.py:760-762](), [src/dumpulator/ntsyscalls.py:11-19]()

## Syscall Registration

Syscalls are registered using a decorator pattern. The `@syscall` decorator registers the function in the global `syscall_functions` dictionary with both "Zw" and "Nt" prefixes, ensuring that syscalls can be found regardless of the prefix used.

```mermaid
flowchart TD
    A["@syscall decorator"] --> B["Function name validation"]
    B --> C["Register with 'Zw' prefix"]
    B --> D["Register with 'Nt' prefix"]
    C --> E["Add to syscall_functions dict"]
    D --> E
```

Sources: [src/dumpulator/ntsyscalls.py:11-19]()

## Syscall Tables

During initialization, Dumpulator builds two syscall tables:

1. **NT Syscalls** - System calls from ntdll.dll, with "Zw" prefix
2. **Win32k Syscalls** - GUI-related system calls from win32u.dll, with "Nt" prefix

These tables are built by analyzing the exported functions from the respective DLLs in the memory dump. The syscalls are sorted by their relative virtual address (RVA), which corresponds to their syscall index in Windows.

```mermaid
flowchart TD
    A["_setup_syscalls()"] --> B["Load ntdll.dll exports"]
    A --> C["Load win32u.dll exports (optional)"]
    
    B --> D["Extract functions with 'Zw' prefix"]
    C --> E["Extract functions with 'Nt' prefix"]
    
    D --> F["Sort by RVA"]
    E --> G["Sort by RVA"]
    
    F --> H["Build NT syscall table"]
    G --> I["Build Win32k syscall table"]
    
    H --> J["self.syscalls list"]
    I --> K["self.win32k_syscalls list"]
```

Each table entry contains three elements:
1. The syscall name
2. The Python function implementing the syscall (or `None` if not implemented)
3. The number of arguments the function expects

Sources: [src/dumpulator/dumpulator.py:845-877]()

## Syscall Interception

Dumpulator intercepts syscalls by hooking the CPU's syscall instructions (SYSCALL or SYSENTER) using Unicorn Engine. When such an instruction is executed, the hook function `_hook_syscall` is triggered.

The following sequence diagram illustrates the syscall interception process:

```mermaid
sequenceDiagram
    participant "Emulated Code" as Code
    participant "Unicorn Engine" as UC
    participant "_hook_syscall" as Hook
    participant "Dumpulator" as DP
    participant "Syscall Implementation" as Impl
    
    Code->>UC: Execute SYSCALL/SYSENTER instruction
    UC->>Hook: Trigger hook callback
    Hook->>Hook: Determine if NT or Win32k syscall
    Hook->>DP: Extract syscall number and arguments
    
    alt NT syscall
        DP->>DP: Look up in syscalls table
    else Win32k syscall
        DP->>DP: Look up in win32k_syscalls table
    end
    
    alt Syscall implemented
        DP->>Impl: Call implementation with arguments
        Impl->>DP: Return status code
    else Syscall not implemented
        DP->>DP: Return STATUS_NOT_IMPLEMENTED
    end
    
    DP->>Hook: Return syscall result
    Hook->>UC: Set status in EAX/RAX register
    UC->>Code: Resume execution after syscall
```

Sources: [src/dumpulator/dumpulator.py:760-762]()

## Syscall Dispatch and Execution

When a syscall is intercepted, the dispatcher determines the appropriate table (NT or Win32k) based on the syscall instruction and CPU state. It then extracts the syscall number and looks up the corresponding implementation in the relevant table.

Arguments are retrieved from registers or the stack according to the calling convention:
- In x64 mode, arguments are passed in registers (RCX, RDX, R8, R9, etc.)
- In x86 mode, arguments are passed on the stack

The syscall implementation is then called with the Dumpulator instance and the extracted arguments. The return value (status code) is placed in the RAX/EAX register to simulate the behavior of a real Windows syscall.

Sources: [src/dumpulator/dumpulator.py:760-762]()

## Syscall Implementation Examples

Dumpulator includes implementations for many common Windows syscalls. Here's a table of some key syscall implementations:

| Syscall Name | Purpose | Implementation Status |
|--------------|---------|------------------------|
| ZwAllocateVirtualMemory | Allocates virtual memory | Implemented |
| ZwFreeVirtualMemory | Frees virtual memory | Not shown in provided code |
| ZwCreateFile | Creates or opens a file | Implemented |
| ZwReadFile | Reads from a file | Not shown in provided code |
| ZwWriteFile | Writes to a file | Not shown in provided code |
| ZwClose | Closes an object handle | Implemented |
| ZwContinue | Continues execution after an exception | Implemented |
| ZwCreateSection | Creates a section object | Implemented |
| ZwCreateEvent | Creates an event object | Implemented |

The implementations handle the specifics of each syscall, interacting with other Dumpulator subsystems like the Memory Manager and Handle Manager to provide the expected functionality.

Sources: [src/dumpulator/ntsyscalls.py:299-340](), [src/dumpulator/ntsyscalls.py:684-691](), [src/dumpulator/ntsyscalls.py:894-968]()

## Custom Syscall Integration

The system call handling architecture is designed to be extensible. By using the `@syscall` decorator, Dumpulator users can add their own implementations of Windows syscalls to support their specific needs.

```mermaid
flowchart TD
    A["User Code"] --> B["Define syscall function"]
    B --> C["Apply @syscall decorator"]
    C --> D["syscall_functions dictionary"]
    D --> E["Available during emulation"]
```

This allows users to extend Dumpulator's functionality without modifying the core codebase.

Sources: [tests/emulate-process.py:6-12](), [tests/emulate-process.py:14-23]()

## Integration with Other Subsystems

The System Call Handling subsystem interacts closely with other components of Dumpulator:

```mermaid
flowchart TD
    A["System Call Handler"] --> B["Memory Manager"]
    A --> C["Handle Manager"]
    A --> D["Module Manager"]
    
    B --> E["Allocate/Free/Protect Memory"]
    C --> F["Object Creation/Management"]
    D --> G["Module Information"]
    
    A --> H["Unicorn Engine"]
    H --> I["CPU State/Registers"]
```

For example:
- Memory-related syscalls (ZwAllocateVirtualMemory, etc.) use the Memory Manager
- Object-related syscalls (ZwCreateFile, ZwClose, etc.) use the Handle Manager
- Module-related syscalls interact with the Module Manager
- All syscalls interact with the Unicorn Engine to access CPU state and registers

Sources: [src/dumpulator/dumpulator.py:299-340](), [src/dumpulator/dumpulator.py:684-691]()

---

# Page: Handle Management

# Handle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dumpulator/dumpulator.py](src/dumpulator/dumpulator.py)
- [src/dumpulator/handles.py](src/dumpulator/handles.py)
- [src/dumpulator/ntdevices.py](src/dumpulator/ntdevices.py)
- [tests/handletest.py](tests/handletest.py)

</details>



The Handle Management subsystem in Dumpulator emulates the Windows NT handle table mechanism, providing a way to track and manage object references for various system resources. This includes files, registry keys, devices, events, and other kernel objects. The handle management system allows Dumpulator to correctly emulate Windows resource allocation and deallocation during program execution.

## Overview

In Windows, handles are opaque identifiers that reference system resources. The Dumpulator handle management system recreates this functionality to properly emulate NT kernel behavior. The system provides:

1. Handle allocation and deallocation
2. Type-safe handle retrieval 
3. Handle duplication
4. Specialized handling for common resource types

```mermaid
graph TD
    subgraph "Handle Subsystem"
        HandleManager["HandleManager"]
        HandleManager --> ObjRef["Object References"]
        HandleManager --> IdGen["Handle ID Generation"]
        HandleManager --> TypeSafety["Type-Safe Retrieval"]
    end

    subgraph "Handle Objects"
        AbstractObject["AbstractObject"]
        AbstractObject --> FileObj["File Objects"]
        AbstractObject --> RegObj["Registry Objects"]
        AbstractObject --> DevObj["Device Objects"]
        AbstractObject --> EventObj["Event Objects"]
        AbstractObject --> ThreadObj["Thread Objects"]
    end

    HandleManager --> AbstractObject
```

Sources: [src/dumpulator/handles.py:200-267](), [src/dumpulator/dumpulator.py:329-331]()

## Handle Manager Architecture

The `HandleManager` class is responsible for managing all handle operations in Dumpulator. It maintains an internal dictionary that maps handle values to their corresponding objects. Handle values are integers, typically starting at 0x100 and incrementing by 4 for each new handle.

```mermaid
classDiagram
    class HandleManager {
        -dict _handles
        -list _free_handles
        -int _base_handle
        -int _handle_id
        -dict _mapped_files
        +new(AbstractObject) int
        +add(int, AbstractObject) void
        +get(int, Type) T
        +replace(int, AbstractObject) void
        +valid(int) bool
        +close(int) bool
        +duplicate(int) int
        +map_file(str, Any) void
        +open_file(str) int
        +create_file(str, int) bool
        +create_key(str, Dict) RegistryKeyObject
    }

    class AbstractObject {
        +pretty(fields) str
        +__str__() str
    }

    HandleManager --> AbstractObject : manages
```

Sources: [src/dumpulator/handles.py:9-29](), [src/dumpulator/handles.py:200-322]()

The `HandleManager` provides these core operations:

| Operation | Description |
|-----------|-------------|
| `new(obj)` | Creates a new handle for the given object |
| `add(handle, obj)` | Manually adds a predefined handle with a specific value |
| `get(handle, type)` | Retrieves an object by handle with type checking |
| `close(handle)` | Releases a handle |
| `duplicate(handle)` | Creates a duplicate handle referencing the same object |

Sources: [src/dumpulator/handles.py:222-267]()

## Handle Object Types

All handle-able objects in Dumpulator derive from the `AbstractObject` base class. This provides a common interface and functionality for all object types. The system implements a variety of object types that mirror key Windows kernel object types.

```mermaid
classDiagram
    class AbstractObject {
        +pretty(fields) str
        +__str__() str
    }
    
    class UnknownObject
    class UnsupportedObject {
        +type_name: str
    }
    class AbstractFileObject {
        +path: str
        +read() bytes
        +write(bytes) void
    }
    class FileObject {
        +data: bytes
        +file_offset: int
    }
    class ConsoleFileObject {
        +type: ConsoleType
        +mode: int
        +lines: List[str]
        +current_line: int
    }
    class SectionObject {
        +file: FileObject
    }
    class DeviceObject {
        +path: str
        +io_control(DeviceControlData) bytes
    }
    class EventObject {
        +event_type: EVENT_TYPE
        +signalled: bool
    }
    class RegistryKeyObject {
        +key: str
        +values: Dict[str, Any]
    }
    class ThreadObject {
        +entry: int
        +argument: int
    }
    
    AbstractObject <|-- UnknownObject
    AbstractObject <|-- UnsupportedObject
    AbstractObject <|-- AbstractFileObject
    AbstractFileObject <|-- FileObject
    AbstractFileObject <|-- ConsoleFileObject
    AbstractObject <|-- SectionObject
    AbstractObject <|-- DeviceObject
    AbstractObject <|-- EventObject
    AbstractObject <|-- RegistryKeyObject
    AbstractObject <|-- ThreadObject
```

Sources: [src/dumpulator/handles.py:9-199]()

## Handle Allocation and Management

The handle manager uses a simple handle allocation strategy that mimics Windows behavior:

1. Handles start at a base value (0x100)
2. Each new handle increments by 4
3. Released handles can be tracked for potential reuse (though currently not reused)
4. Handles can be manually set to specific values for system-known handles

When the Dumpulator system initializes, it automatically adds standard handles for console input/output:

```mermaid
sequenceDiagram
    participant Dumpulator
    participant HM as "HandleManager"
    participant Objects as "System Objects"
    
    Dumpulator->>HM: "Create HandleManager"
    Dumpulator->>Objects: "Create console objects"
    Note over Objects: "Creates console, stdin, stdout, stderr objects"
    
    Dumpulator->>HM: "Add console handle"
    Dumpulator->>HM: "Add stdin handle"
    Dumpulator->>HM: "Add stdout handle" 
    Dumpulator->>HM: "Add stderr handle"
    
    Dumpulator->>HM: "Add handles from minidump"
    Note over HM: "Recreates handles found in the minidump"
```

Sources: [src/dumpulator/dumpulator.py:598-658]()

## Type-Safe Handle Retrieval

The `HandleManager.get()` method provides type-safe retrieval of objects by their handle value. It takes a handle value and an expected type, and returns the object if the handle exists and the object is of the expected type.

```python
def get(self, handle_value: int, handle_type: Type[T]) -> T:
    handle_data = self._handles.get(handle_value & ~3, None)
    if handle_data is None:
        return None
    if handle_type is not None:
        assert issubclass(handle_type, AbstractObject)
        if not isinstance(handle_data, handle_type):
            raise TypeError(f"Expected {handle_type.__name__} got {type(handle_data).__name__}")
    return handle_data
```

Note that this method masks off the lowest 2 bits of the handle value (with `& ~3`). This behavior mimics Windows NT, where these bits can be used to store handle-specific flags.

Sources: [src/dumpulator/handles.py:233-241]()

## Special Handle Types

### File Handles

The `FileObject` class represents file handles and provides read/write operations. It maintains an internal offset pointer for sequential access operations:

```mermaid
graph TD
    subgraph "File Handle System"
        HM["HandleManager"]
        FO["FileObject"]
        CMF["_mapped_files dict"]
        
        HM -->|"map_file()"| CMF
        HM -->|"open_file()"| FO
        HM -->|"create_file()"| FO
        
        FO -->|"read()"| Data["File Data"]
        FO -->|"write()"| Data
    end
```

Sources: [src/dumpulator/handles.py:47-90](), [src/dumpulator/handles.py:268-314]()

### Console Handles

Dumpulator includes special handling for console input/output through `ConsoleFileObject` and `ConsoleDeviceObject`. These provide:

- Reading from stdin and writing to stdout/stderr
- Console mode settings
- Device control operations

Sources: [src/dumpulator/handles.py:91-128](), [src/dumpulator/ntdevices.py:10-78]()

### Registry Handles

The `RegistryKeyObject` class implements registry key handles. It stores a key path and a dictionary of values. The `HandleManager` provides methods to create registry keys.

Sources: [src/dumpulator/handles.py:185-193](), [src/dumpulator/handles.py:315-322]()

### Event Handles

The `EventObject` class represents event synchronization objects. It tracks the event type (notification or synchronization) and signaled state.

Sources: [src/dumpulator/handles.py:180-184]()

## Handle System Initialization

When Dumpulator initializes, it sets up the handle management system in the following steps:

1. Create the `HandleManager` instance
2. Create console device and file objects
3. Add standard handles (console, stdin, stdout, stderr)
4. Import handles from the minidump file
5. Initialize registry keys

```mermaid
flowchart TD
    Start["Dumpulator.__init__()"] --> CreateHM["Create HandleManager"]
    CreateHM --> CreateConsole["Create console objects"]
    CreateConsole --> AddStdHandles["Add standard handles"]
    AddStdHandles --> ImportHandles["Import handles from minidump"]
    ImportHandles --> SetupRegistry["Setup registry keys"]
    
    subgraph "Handle Import Process"
        ImportHandles --> ParseHandles["Parse minidump.handles"]
        ParseHandles --> ClassifyType["Classify by type_name"]
        ClassifyType --> CreateObject["Create appropriate object"]
        CreateObject --> AddHandle["Add to handle table"]
    end
```

Sources: [src/dumpulator/dumpulator.py:329-331](), [src/dumpulator/dumpulator.py:598-658](), [src/dumpulator/dumpulator.py:586-596]()

## Handle Usage in Syscall Emulation

The handle management system is primarily used in system call emulation, where handles are passed as arguments to NT API calls. When a syscall is intercepted, Dumpulator:

1. Extracts the handle argument
2. Retrieves the corresponding object with the expected type
3. Performs the operation on the object
4. Returns the operation result

This allows for proper emulation of system calls like `NtReadFile`, `NtCreateKey`, etc.

Sources: [src/dumpulator/dumpulator.py:764-764]()

## Testing

The handle system includes unit tests that verify:

- Creating and closing handles
- Retrieving handle objects with type checking
- Duplicating handles
- Reading and writing to file objects
- Error handling for invalid operations

Sources: [tests/handletest.py:5-134]()

## Summary

The Dumpulator handle management system provides a faithful emulation of Windows NT handle table mechanics. It supports various object types, handle operations, and integrates closely with the system call emulation layer to provide realistic behavior for emulated applications.

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dumpulator/native.py](src/dumpulator/native.py)
- [src/dumpulator/ntenums.py](src/dumpulator/ntenums.py)
- [src/dumpulator/ntprimitives.py](src/dumpulator/ntprimitives.py)
- [src/dumpulator/ntstructs.py](src/dumpulator/ntstructs.py)
- [src/minidump/common_structs.py](src/minidump/common_structs.py)

</details>



This page documents the core data structures used in Dumpulator to represent Windows NT concepts during the emulation of minidump files. These structures provide the foundation for memory management, processor state representation, exception handling, and other Windows system components needed for accurate emulation.

For information about how these data structures are used in the memory management system, see [Memory Management](#2.1). For details on module loading, see [Module System](#2.2).

## Core Primitive Types

Dumpulator implements a set of primitive types that mimic Windows NT data types, facilitating accurate representation of system structures during emulation.

```mermaid
classDiagram
    class "Int" {
        +__new__(cls, value)
        +__str__()
    }
    
    class "UCHAR" {
        +__new__(cls, value)
    }
    
    class "CHAR" {
        +__new__(cls, value)
    }
    
    class "USHORT" {
        +__new__(cls, value)
    }
    
    class "SHORT" {
        +__new__(cls, value)
    }
    
    class "ULONG" {
        +__new__(cls, value)
    }
    
    class "LONG" {
        +__new__(cls, value)
    }
    
    class "ULONG_PTR" {
        +__new__(cls, value)
    }
    
    class "HANDLE" {
    }
    
    class "SIZE_T" {
    }
    
    Int <|-- UCHAR
    Int <|-- CHAR
    Int <|-- USHORT
    Int <|-- SHORT
    Int <|-- ULONG
    Int <|-- LONG
    Int <|-- ULONG_PTR
    ULONG_PTR <|-- HANDLE
    ULONG_PTR <|-- SIZE_T
```

Diagram: Primitive Type Inheritance Hierarchy

Sources: [src/dumpulator/ntprimitives.py:320-422]()

The base `Int` class extends Python's built-in `int` type, providing hex string representation by default. All Windows NT numeric types inherit from this class, implementing proper bounds and signedness:

| Type | Size (bits) | Signed | Description |
|------|-------------|--------|-------------|
| UCHAR | 8 | No | Unsigned character |
| CHAR | 8 | Yes | Signed character |
| USHORT | 16 | No | Unsigned short |
| SHORT | 16 | Yes | Signed short |
| ULONG | 32 | No | Unsigned long |
| LONG | 32 | Yes | Signed long |
| ULONG_PTR | 64/32 | No | Architecture-dependent pointer-sized value |

Several additional alias types are defined to match Windows NT type naming conventions:

| Alias Type | Base Type | Usage |
|------------|-----------|-------|
| HANDLE | ULONG_PTR | Object handle reference |
| SIZE_T | ULONG_PTR | Size type |
| NTSTATUS | ULONG | Status code |
| BOOLEAN | BYTE | Boolean value |
| ACCESS_MASK | ULONG | Permission mask |

Sources: [src/dumpulator/ntprimitives.py:368-443]()

## Architecture and Memory Access

The `Architecture` class provides architecture-specific operations and memory access methods, acting as an abstraction layer between emulated code and the underlying memory access system.

```mermaid
classDiagram
    class "Architecture" {
        -_x64: bool
        +x64: property
        +ptr_size()
        +ptr_type()
        +alignment()
        +read(addr, size)
        +write(addr, data)
        +read_char/short/long/byte/ushort/ulong/ptr()
        +write_char/short/long/byte/ushort/ulong/ptr()
        +read_str(addr, encoding)
    }
```

Diagram: Architecture Class Structure

Sources: [src/dumpulator/ntprimitives.py:8-88]()

Key responsibilities of the `Architecture` class:

1. Determining architecture-specific properties (pointer size, alignment)
2. Providing methods for reading and writing primitives (bytes, shorts, longs, pointers)
3. Supporting both 32-bit (x86) and 64-bit (x64) architectures
4. Abstract memory access from the underlying emulation engine

## Pointer System

The `P` generic class implements a strongly-typed pointer abstraction, allowing for safe and convenient access to emulated memory.

```mermaid
classDiagram
    class "P~T~" {
        +arch: Architecture
        +ptr: int
        +type: Type[T]
        +read(size)
        +write(data)
        +__getitem__(index)
        +__setitem__(index, value)
        +deref()
        +read_ptr()
        +write_ptr(value)
        +read_str(size, encoding)
        +read_unicode_str()
    }
    
    class "PVOID" {
    }
    
    P <|-- PVOID
```

Diagram: Pointer Class Structure

Sources: [src/dumpulator/ntprimitives.py:89-201]()

The `P` class is a generic wrapper around a memory address with the following key features:

1. Type-aware memory access through Python's generics system
2. Array-like indexing with `[]` operator for pointer arithmetic
3. Automatic dereferencing with type conversion
4. Helper methods for common operations like string reading
5. Support for typed pointers similar to C/C++'s template system

Example usage:
- `P[ULONG]` - Pointer to an unsigned 32-bit integer
- `P[UNICODE_STRING]` - Pointer to a UNICODE_STRING structure

## Structured Types

The `Struct` class provides a foundation for defining structured types that map to Windows NT structures in memory.

```mermaid
classDiagram
    class "Struct" {
        -_hints: Dict[str, Type]
        -_ptr: int
        -_arch: Architecture
        -_ctype: ctypes.Structure
        -_cself: ctypes.Structure
        +__getattribute__(name)
        +__setattr__(name, value)
        +sizeof(value, arch)
        +bytes(value)
    }
    
    class "IO_STATUS_BLOCK" {
        +Pointer: PVOID
        +Information: ULONG_PTR
        +write(ptr, Status, Information)
    }
    
    class "UNICODE_STRING" {
        +Length: USHORT
        +MaximumLength: USHORT
        +Buffer: P[USHORT]
        +read_str()
        +create_buffer(s, ptr)
    }
    
    class "OBJECT_ATTRIBUTES" {
        +Length: ULONG
        +RootDirectory: HANDLE
        +ObjectName: P[UNICODE_STRING]
        +Attributes: ULONG
        +SecurityDescriptor: P[SECURITY_DESCRIPTOR]
        +SecurityQualityOfService: P[SECURITY_QUALITY_OF_SERVICE]
    }
    
    Struct <|-- IO_STATUS_BLOCK
    Struct <|-- UNICODE_STRING
    Struct <|-- OBJECT_ATTRIBUTES
```

Diagram: Struct Classes Hierarchy

Sources: [src/dumpulator/ntprimitives.py:203-318](), [src/dumpulator/ntstructs.py:3-236]()

The `Struct` class provides:

1. Type-aware field access with proper conversions
2. Automatic mapping between Python types and in-memory representation
3. Serialization to/from bytes
4. Integration with the pointer system

Dumpulator implements many Windows NT structures using this system, including:

| Structure | Description | Fields |
|-----------|-------------|--------|
| IO_STATUS_BLOCK | I/O operation status information | Pointer, Information |
| UNICODE_STRING | Windows Unicode string representation | Length, MaximumLength, Buffer |
| OBJECT_ATTRIBUTES | NT object attributes structure | Length, RootDirectory, ObjectName, Attributes, SecurityDescriptor, SecurityQualityOfService |

Sources: [src/dumpulator/ntstructs.py:3-46]()

## Context and Exception Structures

Dumpulator implements critical structures for representing processor state and exception information.

```mermaid
classDiagram
    class "CONTEXT" {
        +ContextFlags: ULONG
        +Rax,Rcx,Rdx,Rbx,Rsp,Rbp,Rsi,Rdi: ULONG64
        +R8-R15: ULONG64
        +Rip: ULONG64
        +SegCs,SegDs,SegEs,SegFs,SegGs,SegSs: USHORT
        +EFlags: ULONG
        +Dr0-Dr7: ULONG64
        +FltSave: _CONTEXT_FLTSAVE_UNION
        +from_regs(regs)
        +to_regs(regs)
    }
    
    class "EXCEPTION_RECORD64" {
        +ExceptionCode: INT32
        +ExceptionFlags: UINT32
        +ExceptionRecord: UINT64
        +ExceptionAddress: UINT64
        +NumberParameters: UINT32
        +ExceptionInformation[15]: UINT64
    }
    
    class "EXCEPTION_RECORD32" {
        +ExceptionCode: INT32
        +ExceptionFlags: UINT32
        +ExceptionRecord: UINT32
        +ExceptionAddress: UINT32
        +NumberParameters: UINT32
        +ExceptionInformation[15]: UINT32
    }
    
    class "WOW64_CONTEXT" {
        +ContextFlags: UINT32
        +Dr0-Dr7: UINT32
        +Eax,Ecx,Edx,Ebx,Esp,Ebp,Esi,Edi: UINT32
        +SegCs,SegDs,SegEs,SegFs,SegGs,SegSs: UINT32
        +EFlags: UINT32
        +from_regs(regs)
        +to_regs(regs)
    }
```

Diagram: Context and Exception Structures

Sources: [src/dumpulator/native.py:132-475]()

### CONTEXT Structure

The `CONTEXT` structure represents the processor state for x64 architecture, including:
- General purpose registers (RAX, RBX, etc.)
- Special purpose registers (RIP, RSP)
- Segment registers (CS, DS, etc.)
- Debug registers (DR0-DR7)
- Floating point state

It provides methods to convert between Unicorn Engine's register format and Windows NT's CONTEXT format:
- `from_regs()`: Populates CONTEXT from Unicorn registers
- `to_regs()`: Updates Unicorn registers from CONTEXT

### Exception Records

Exception structures store information about exceptions that occur during emulation:

| Structure | Architecture | Description |
|-----------|--------------|-------------|
| EXCEPTION_RECORD64 | 64-bit | Exception information for x64 processes |
| EXCEPTION_RECORD32 | 32-bit | Exception information for x86 processes |

Key fields include:
- `ExceptionCode`: The exception type (e.g., STATUS_ACCESS_VIOLATION)
- `ExceptionAddress`: The address where the exception occurred
- `ExceptionInformation`: Additional context-specific information

Sources: [src/dumpulator/native.py:351-475]()

## Memory Information Structures

Dumpulator implements several structures for memory management and queries.

```mermaid
classDiagram
    class "MEMORY_BASIC_INFORMATION32" {
        +BaseAddress: UINT32
        +AllocationBase: UINT32
        +AllocationProtect: UINT32
        +RegionSize: UINT32
        +State: UINT32
        +Protect: UINT32
        +Type: UINT32
    }
    
    class "MEMORY_BASIC_INFORMATION64" {
        +BaseAddress: UINT64
        +AllocationBase: UINT64
        +AllocationProtect: UINT32
        +PartitionId: UINT16
        +RegionSize: UINT64
        +State: UINT32
        +Protect: UINT32
        +Type: UINT32
    }
    
    class "MEMORY_REGION_INFORMATION" {
        +AllocationBase: PVOID
        +AllocationProtect: UINT32
        +Flags: UINT32
        +RegionSize: PVOID
        +CommitSize: PVOID
    }
    
    class "MinidumpMemorySegment" {
        +start_virtual_address: int
        +size: int
        +end_virtual_address: int
        +start_file_address: int
        +inrange(virt_addr)
        +read(virtual_address, size, file_handler)
        +search(pattern, file_handler, find_first, chunksize)
    }
```

Diagram: Memory Structures

Sources: [src/dumpulator/native.py:520-562](), [src/minidump/common_structs.py:96-262]()

### Memory Region Information

The memory information structures represent memory regions with their properties:

1. `MEMORY_BASIC_INFORMATION32/64`: Result of memory queries (NtQueryVirtualMemory)
   - Contains base address, size, protection, and allocation information
   - Architecture-specific versions for x86 and x64

2. `MEMORY_REGION_INFORMATION`: Extended memory region information

### Minidump Memory Segment

The `MinidumpMemorySegment` class represents a memory region from a minidump file:
- Maps between virtual addresses and file offsets
- Provides methods to read from and search within the memory segment
- Supports both synchronous and asynchronous operations

Sources: [src/minidump/common_structs.py:96-262]()

## Minidump Specific Structures

Structures specific to parsing and handling minidump files.

```mermaid
classDiagram
    class "MINIDUMP_LOCATION_DESCRIPTOR" {
        +DataSize: int
        +Rva: int
        +get_size()
        +to_bytes()
        +parse(buff)
    }
    
    class "MINIDUMP_LOCATION_DESCRIPTOR64" {
        +DataSize: int
        +Rva: int
        +get_size()
        +to_bytes()
        +parse(buff)
    }
    
    class "MINIDUMP_STRING" {
        +Length: int
        +Buffer: bytes
        +parse(buff)
        +get_from_rva(rva, buff)
    }
```

Diagram: Minidump Structures

Sources: [src/minidump/common_structs.py:3-94]()

These structures support parsing minidump files:

1. `MINIDUMP_LOCATION_DESCRIPTOR`: Maps between file offset (RVA) and size
2. `MINIDUMP_LOCATION_DESCRIPTOR64`: 64-bit version of location descriptor
3. `MINIDUMP_STRING`: Unicode string representation in minidump files

Each structure provides methods for parsing from binary data and serialization to binary format, supporting both synchronous and asynchronous operations.

## System Constants and Enumerations

Dumpulator defines numerous constants and enumerations that reflect Windows NT values.

### Status Codes and Flags

```mermaid
classDiagram
    class "STATUS_CODES" {
        STATUS_SUCCESS: 0
        STATUS_NOT_IMPLEMENTED: 0xC0000002
        STATUS_ACCESS_VIOLATION: 0xC0000005
        STATUS_INVALID_HANDLE: 0xC0000008
        STATUS_NO_SUCH_FILE: 0xC000000F
        STATUS_ACCESS_DENIED: 0xC0000022
        ...
    }
    
    class "MEMORY_CONSTANTS" {
        MEM_COMMIT: 0x1000
        MEM_FREE: 0x10000
        MEM_RESERVE: 0x2000
        MEM_DECOMMIT: 0x4000
        MEM_RELEASE: 0x8000
        ...
    }
    
    class "PROTECTION_CONSTANTS" {
        PAGE_EXECUTE: 0x10
        PAGE_EXECUTE_READ: 0x20
        PAGE_EXECUTE_READWRITE: 0x40
        PAGE_EXECUTE_WRITECOPY: 0x80
        PAGE_NOACCESS: 0x1
        PAGE_READONLY: 0x2
        ...
    }
```

Diagram: System Constants Groups

Sources: [src/dumpulator/native.py:8-100]()

Key constant groups include:

1. NTSTATUS codes: Result values from system calls (e.g., STATUS_SUCCESS, STATUS_ACCESS_VIOLATION)
2. Memory states: Memory allocation states (e.g., MEM_COMMIT, MEM_RESERVE)
3. Memory protection: Page protection flags (e.g., PAGE_READONLY, PAGE_EXECUTE_READ)
4. File operations: File operation status and flags (e.g., FILE_CREATED, FILE_OPENED)

### Enumerations

Dumpulator defines hundreds of Windows NT enumerations through the `Enum` class:

| Enumeration | Description | Example Values |
|-------------|-------------|---------------|
| EVENT_TYPE | Event object types | NotificationEvent, SynchronizationEvent |
| PROCESSINFOCLASS | Process information classes | ProcessBasicInformation, ProcessQuotaLimits |
| SYSTEM_INFORMATION_CLASS | System information query types | SystemBasicInformation, SystemProcessorInformation |
| MEMORY_INFORMATION_CLASS | Memory information types | MemoryBasicInformation, MemoryWorkingSetInformation |

Sources: [src/dumpulator/ntenums.py:1-1488]()

These enumerations are used throughout the codebase to represent standardized values in a type-safe manner, ensuring correct parameter values for system calls and consistent behavior with real Windows systems.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [README.md](README.md)
- [tests/getting-started.py](tests/getting-started.py)
- [tests/getting-started32.py](tests/getting-started32.py)

</details>



This document provides comprehensive instructions on how to use Dumpulator for various emulation scenarios. It covers basic operations, execution control, and advanced features. For information about building Dumpulator from source, see [Building from Source](#5.1). For details on implementing custom syscalls, see [Custom Syscall Implementation](#4.3).

## Basic Usage Flow

Before diving into specific operations, it's important to understand the basic usage flow of Dumpulator.

Basic Dumpulator Workflow
```mermaid
flowchart TD
    A["Load Minidump File"] --> B["Initialize Dumpulator"]
    B --> C["Memory Operations"]
    B --> D["Call Functions"]
    B --> E["Control Execution"]
    C --> F["Read/Write Memory"]
    C --> G["Allocate Memory"]
    D --> H["Retrieve Results"]
    E --> I["Start/Stop Execution"]
    E --> J["Handle Exceptions"]
```

Sources: [README.md:18-88]()

## Loading a Dump File

The first step is to load a minidump file into Dumpulator:

```python
from dumpulator import Dumpulator

# Basic initialization
dp = Dumpulator("path/to/your.dmp")

# With tracing enabled for debugging
dp = Dumpulator("path/to/your.dmp", trace=True)

# Suppress logs (useful for scripts)
dp = Dumpulator("path/to/your.dmp", quiet=True)
```

Upon initialization, Dumpulator:
- Maps memory regions from the dump
- Sets up register state
- Initializes module information
- Prepares the emulation environment

Sources: [README.md:27-28](), [README.md:41-42](), [README.md:81-87]()

## Memory Operations

Dumpulator provides several methods for working with memory:

| Operation | Method | Description |
|-----------|--------|-------------|
| Allocation | `dp.allocate(size)` | Allocates memory of specified size and returns address |
| Reading | `dp.read(address, size)` | Reads raw bytes from memory |
|  | `dp.read_ptr(address)` | Reads pointer-sized value |
|  | `dp.read_str(address, encoding)` | Reads null-terminated string |
| Writing | `dp.write(address, data)` | Writes bytes to memory |
|  | `dp.write_ptr(address, value)` | Writes pointer-sized value |

Sources: [README.md:29](), [README.md:53-55]()

## Calling Functions

One of Dumpulator's primary features is the ability to call functions within the dump:

Function Call Mechanism
```mermaid
sequenceDiagram
    participant "User Code" as User
    participant "Dumpulator" as DP
    participant "Memory Manager" as Mem
    participant "Unicorn Engine" as UC
    
    User->>DP: "call(function_addr, args)"
    DP->>Mem: "Set up arguments"
    DP->>UC: "Start execution"
    UC->>UC: "Execute instructions"
    UC-->>DP: "Handle syscalls/exceptions"
    UC->>DP: "Complete execution"
    DP->>User: "Return result"
```

Example of calling a function:

```python
# Call a function with no arguments
result = dp.call(0x140001000)

# Call a function with arguments
result = dp.call(0x140001000, [arg1, arg2, arg3])

# Example of string decryption
temp_addr = dp.allocate(256)
dp.call(0x140001000, [temp_addr, 0x140017000])
decrypted = dp.read_str(temp_addr)
```

Sources: [README.md:24-31](), [tests/getting-started.py:3-7]()

## Working with Strings

Dumpulator supports reading different string encodings:

```python
# Read ASCII string
ascii_str = dp.read_str(address)

# Read UTF-16 string
utf16_str = dp.read_str(address, encoding='utf-16')

# Limit string length
limited_str = dp.read_str(address, max_len=100)
```

Sources: [README.md:49-55]()

## Execution Control

### Starting and Controlling Execution

You can control execution at a granular level:

```python
# Start at current instruction pointer
dp.start(dp.regs.rip)

# Start at specific address
dp.start(0x140001000)

# Execute code between addresses
dp.start(begin=start_addr, end=end_addr)
```

Example of executing just a function prolog:

```python
prolog_start = 0x00007FFFC81C06C0
prolog_end = 0x00007FFFC81C06D6 + 7  # End of SUB RSP instruction

dp.regs.rcx = 0x1337  # Set up argument
dp.start(begin=prolog_start, end=prolog_end)
print(f"rsp: {hex(dp.regs.rsp)}")  # Check stack pointer
```

Sources: [README.md:42-43](), [README.md:61-87]()

### Tracing Execution

For debugging or analysis, enable tracing:

```python
dp = Dumpulator("path/to/your.dmp", trace=True)
dp.start(dp.regs.rip)
```

This creates a trace file (`your.dmp.trace`) with detailed information about executed instructions.

Sources: [README.md:38-46]()

## Working with Structures

Dumpulator provides a clean way to work with Windows structures:

Structure Usage Flow
```mermaid
flowchart TD
    A["Define Structure Class"] --> B["Instantiate Structure"]
    B --> C["Set Field Values"]
    B --> D["Read from Memory"]
    C --> E["Get Size with Struct.sizeof()"]
    C --> F["Convert to bytes()"]
    F --> G["Write to Memory"]
```

Example of defining and using a structure:

```python
from dumpulator.native import *

# Define structure
class PROCESS_BASIC_INFORMATION(Struct):
    ExitStatus: ULONG
    PebBaseAddress: PVOID
    AffinityMask: KAFFINITY
    BasePriority: KPRIORITY
    UniqueProcessId: ULONG_PTR
    InheritedFromUniqueProcessId: ULONG_PTR

# Create and populate instance
pbi = PROCESS_BASIC_INFORMATION(dp)
pbi.ExitStatus = 259  # STILL_ACTIVE
pbi.PebBaseAddress = dp.peb
pbi.UniqueProcessId = dp.process_id

# Write to memory
addr = dp.allocate(Struct.sizeof(pbi))
dp.write(addr, bytes(pbi))

# Read from memory
pbi_from_memory = PROCESS_BASIC_INFORMATION(dp, addr)
```

Sources: [README.md:162-191]()

## Architecture Support

Dumpulator supports both x86 and x64 architectures:

| Architecture | Register Access | Calling Convention |
|--------------|----------------|------------------|
| x64 | `dp.regs.rax`, `dp.regs.rbx`, etc. | First 4 args in RCX, RDX, R8, R9 |
| x86 | `dp.regs.eax`, `dp.regs.ebx`, etc. | Arguments on stack |

Examples for different architectures:

```python
# x64 example
dp_x64 = Dumpulator("StringEncryptionFun_x64.dmp")
dp_x64.call(0x140001000, [temp_addr, 0x140017000])

# x86 example
dp_x86 = Dumpulator("StringEncryptionFun_x86.dmp")
dp_x86.call(0x401000, [temp_addr, 0x413000])
```

Sources: [tests/getting-started.py:3-7](), [tests/getting-started32.py:3-7]()

## Practical Examples

### String Decryption Example

A common use case is to decrypt strings from malware:

```python
from dumpulator import Dumpulator

dp = Dumpulator("StringEncryptionFun_x64.dmp")
temp_addr = dp.allocate(256)  # Buffer for decrypted string
dp.call(0x140001000, [temp_addr, 0x140017000])  # Call decryption function
decrypted = dp.read_str(temp_addr)
print(f"decrypted: '{decrypted}'")
```

Sources: [README.md:24-31](), [tests/getting-started.py:3-7]()

### Custom Syscall Implementation Workflow

Syscall Implementation Flow
```mermaid
flowchart TD
    A["Import Required Modules"] --> B["Define Function with @syscall Decorator"]
    B --> C["Implement Function Body"]
    C --> D["Return NTSTATUS Value"]
    
    E["Hook Existing Syscall"] --> F["Import Original from ntsyscalls"]
    F --> G["Implement Custom Logic"]
    G --> H["Call Original When Needed"]
    
    subgraph "Syscall Registration Process"
        B --> I["Function Added to Syscall Table"]
        I --> J["Hook Added to Unicorn Engine"]
        J --> K["Called During Emulation"]
    end
```

For detailed examples on implementing syscalls, see [Custom Syscall Implementation](#4.3).

Sources: [README.md:91-158]()

## Best Practices

1. **Use the `quiet` parameter** for scripts to reduce log spam
2. **Enable tracing** when debugging unexpected behaviors
3. **Allocate sufficient memory** for string operations and buffers
4. **Check return values** from syscalls to ensure proper emulation
5. **Use custom syscalls** to implement missing functionality or modify behavior

Sources: [README.md:81-87](), [README.md:38-46]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [README.md](README.md)
- [tests/getting-started.py](tests/getting-started.py)
- [tests/getting-started32.py](tests/getting-started32.py)

</details>



This document provides a comprehensive guide to the fundamental operations of Dumpulator, a library designed to emulate code in minidump files. It covers initialization, memory operations, function calls, and execution control. For more advanced scenarios, refer to [Advanced Usage](#4.2) and [Custom Syscall Implementation](#4.3).

## Installation and Setup

Dumpulator can be installed from PyPI for the latest release version or from source for development purposes.

```
# Install from PyPI
python -m pip install dumpulator

# Install from source
python setup.py install

# Install for development
python setup.py develop
```

Sources: [README.md:200-217]()

## Getting Started with Dumpulator

### Initializing a Dumpulator Instance

The first step in using Dumpulator is creating an instance by loading a minidump file:

```python
from dumpulator import Dumpulator

# Basic initialization
dp = Dumpulator("path/to/minidump.dmp")

# With optional parameters
dp = Dumpulator("path/to/minidump.dmp", trace=False, quiet=True)
```

Parameters:
- `path/to/minidump.dmp`: Path to the minidump file
- `trace`: When set to `True`, enables instruction tracing (significantly slows down emulation)
- `quiet`: When set to `True`, suppresses log messages about loaded DLLs and memory regions

Sources: [README.md:27](), [README.md:41](), [README.md:81]()

### Typical Workflow

```mermaid
flowchart TD
    A["Load Minidump"] --> B["Initialize Dumpulator"]
    B --> C["Perform Operations"]
    C --> D1["Allocate Memory"]
    C --> D2["Call Functions"]
    C --> D3["Read/Write Memory"]
    C --> D4["Execute Code"]
    D1 --> E["Analyze Results"]
    D2 --> E
    D3 --> E
    D4 --> E
```

Sources: [README.md:19-35](), [tests/getting-started.py:1-7]()

## Core Operations

### Memory Operations

Dumpulator provides several methods to interact with the emulated process's memory:

```mermaid
classDiagram
    class "Dumpulator" {
        +allocate(size)
        +read(address, size)
        +write(address, data)
        +read_str(address, max_size, encoding)
        +read_wstr(address, max_size)
    }
    class "MemoryManager" {
        +reserve()
        +commit()
        +protect()
        +query()
    }
    "Dumpulator" --> "MemoryManager" : uses
```

#### Allocating Memory

```python
# Allocate a buffer of specified size
buffer_addr = dp.allocate(256)
```

#### Reading and Writing Memory

```python
# Read bytes from memory
data = dp.read(address, size)

# Write bytes to memory
dp.write(address, data)

# Read null-terminated ASCII string
string = dp.read_str(address)

# Read null-terminated UTF-16 string
unicode_string = dp.read_str(address, encoding='utf-16')
```

Sources: [README.md:29](), [README.md:30](), [README.md:54](), [tests/getting-started.py:4]()

### Calling Functions

Dumpulator allows you to call functions at specific addresses in the emulated process:

```python
# Call a function with no arguments
result = dp.call(function_address)

# Call a function with arguments
result = dp.call(function_address, [arg1, arg2, arg3])
```

The `call` method automatically sets up the stack and registers according to the calling convention of the target architecture (x86 or x64).

Sources: [README.md:29](), [tests/getting-started.py:5](), [tests/getting-started32.py:5]()

### Accessing Registers

Registers can be accessed and modified through the `regs` attribute:

```python
# Read register value
rax_value = dp.regs.rax

# Write register value
dp.regs.rcx = 0x1337
```

Sources: [README.md:82]()

## Execution Control

### Starting and Stopping Execution

```python
# Start execution from current instruction pointer
dp.start(dp.regs.rip)

# Start execution from specific address
dp.start(0x140001000)

# Start execution with defined begin and end addresses
dp.start(begin=prolog_start, end=prolog_end)

# Stop execution
dp.stop()
```

Sources: [README.md:42](), [README.md:84]()

### Tracing Execution

Enabling tracing creates a trace file that logs all executed instructions:

```python
# Enable tracing during initialization
dp = Dumpulator("path/to/minidump.dmp", trace=True)
dp.start(dp.regs.rip)
```

This will generate a trace file with the same name as the dump file plus `.trace` extension.

Sources: [README.md:41-43]()

## Common Usage Patterns

### Decrypting Strings Example

A common use case is to emulate malware string decryption functions:

```mermaid
sequenceDiagram
    participant "User Script" as User
    participant "Dumpulator" as DP
    participant "Emulated Function" as Func
    
    User->>DP: "create Dumpulator(dump_file)"
    User->>DP: "allocate(buffer_size)"
    DP-->>User: "buffer_address"
    User->>DP: "call(decrypt_function, [buffer_address, encrypted_string_address])"
    DP->>Func: "execute decryption function"
    Func->>DP: "write decrypted string to buffer"
    DP-->>User: "return from call"
    User->>DP: "read_str(buffer_address)"
    DP-->>User: "decrypted_string"
```

Complete example:

```python
from dumpulator import Dumpulator

dp = Dumpulator("StringEncryptionFun_x64.dmp")
temp_addr = dp.allocate(256)
dp.call(0x140001000, [temp_addr, 0x140017000])
decrypted = dp.read_str(temp_addr)
print(f"decrypted: '{decrypted}'")
```

Sources: [README.md:20-32](), [tests/getting-started.py:1-7]()

### Running a Specific Code Section

When you need to execute just a portion of code (e.g., just the function prolog):

```python
from dumpulator import Dumpulator

prolog_start = 0x00007FFFC81C06C0
prolog_end = 0x00007FFFC81C06D6 + 7  # End address + size of the last instruction

dp = Dumpulator("my.dmp", quiet=True)
dp.regs.rcx = 0x1337  # Set up initial register state
dp.start(begin=prolog_start, end=prolog_end)
```

Sources: [README.md:57-87]()

### Handling UTF-16 Strings

Working with Unicode strings is common in Windows environments:

```python
from dumpulator import Dumpulator

dp = Dumpulator("my.dmp")
buf = dp.call(0x140001000)  # Call function that returns a string buffer
result = dp.read_str(buf, encoding='utf-16')  # Read as UTF-16
```

Sources: [README.md:47-55]()

## Collecting Minidumps

To use Dumpulator, you first need to collect a minidump of the target process. This can be done using the built-in `minidump` command in x64dbg:

1. Load the target executable in x64dbg
2. Run to the desired point (e.g., after unpacking, before string decryption)
3. Pause execution
4. Execute the command `MiniDump my.dmp` in the command bar

Sources: [README.md:195-197]()

## Relationship to Other Components

```mermaid
graph TD
    User["User Script"] --> Dumpulator["Dumpulator Core"]
    
    subgraph "Dumpulator API"
        Dumpulator --> A1["Memory Operations
        allocate(), read(), write()"]
        Dumpulator --> A2["Function Execution
        call(), start(), stop()"]
        Dumpulator --> A3["Register Access
        regs.rax, regs.rbx, etc."]
    end
    
    subgraph "Core Subsystems"
        A1 --> B1["MemoryManager"]
        A2 --> B2["Unicorn Engine"]
        A2 --> B3["SyscallHandler"]
        A3 --> B2
    end
```

Sources: [README.md:19-158]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dumpulator/dumpulator.py](src/dumpulator/dumpulator.py)

</details>



This page covers advanced usage scenarios for Dumpulator, including exception handling, advanced execution control, module loading, and memory management. For basic usage patterns and introductory examples, see [Basic Usage](#4.1). For information about implementing custom syscalls, see [Custom Syscall Implementation](#4.3).

## Exception Handling

Dumpulator provides robust mechanisms for handling exceptions that occur during emulation, allowing you to intercept, inspect, and control how exceptions are processed.

### Setting Up Exception Hooks

You can register a custom exception handler using the `set_exception_hook` method:

```python
def my_exception_handler(exception_info):
    print(f"Exception type: {exception_info.type}")
    if exception_info.type == ExceptionType.Memory:
        print(f"Memory violation: {exception_info.memory_violation}")
        print(f"Address: {hex(exception_info.memory_address)}")
    # Return None to let Dumpulator handle the exception normally
    # Return an address to redirect execution
    return None

dp.set_exception_hook(my_exception_handler)
```

The hook receives an `ExceptionInfo` object containing details about the exception and can either return `None` to let Dumpulator handle the exception normally, or return an address to redirect execution.

Sources: [src/dumpulator/dumpulator.py:956-959]()

### Exception Types

Dumpulator supports various types of exceptions:

| Exception Type | Description |
|----------------|-------------|
| `NoException` | No exception is active |
| `Memory` | Memory access violation (read/write/execute) |
| `Interrupt` | CPU interrupt (e.g., INT3 breakpoint) |
| `ContextSwitch` | Internal context switch event |
| `Terminate` | Process termination |

For memory access violations, additional information is available in the `memory_violation`, `memory_address`, `memory_size`, and `memory_value` fields.

Sources: [src/dumpulator/dumpulator.py:35-41](), [src/dumpulator/dumpulator.py:42-52]()

### Exception Flow Diagram

```mermaid
sequenceDiagram
    participant App as "Emulated Application"
    participant Uc as "Unicorn Engine"
    participant Hook as "Exception Hook"
    participant Dp as "Dumpulator"
    participant KiUserExc as "KiUserExceptionDispatcher"
    
    App->>Uc: Execute code
    Uc->>Hook: Memory violation/Interrupt
    Hook->>Dp: _hook_mem/_hook_interrupt
    Dp->>Dp: Create UnicornExceptionInfo
    
    alt Custom exception hook registered
        Dp->>Hook: Call custom exception hook
        Hook->>Dp: Return handling decision
        
        alt Hook returns address
            Dp->>Uc: Redirect execution
        else Hook returns None
            Dp->>Dp: Proceed with normal handling
        end
    end
    
    Dp->>Dp: handle_exception()
    Dp->>Dp: Prepare exception context
    Dp->>KiUserExc: Redirect to Windows exception dispatcher
    KiUserExc->>App: Windows SEH handling
```

Sources: [src/dumpulator/dumpulator.py:961-1096](), [src/dumpulator/dumpulator.py:1310-1425](), [src/dumpulator/dumpulator.py:1550-1588]()

## Advanced Execution Control

### Function Calls with Arguments

The `call` method allows you to call functions within the emulated process with specified arguments:

```python
# Call a function with arguments
result = dp.call(function_address, [arg1, arg2, arg3])

# Call with custom register values
result = dp.call(function_address, [arg1, arg2], regs={"rcx": special_value})

# Limit execution to a specific number of instructions
result = dp.call(function_address, [arg1], count=1000)
```

Dumpulator automatically handles argument passing according to the native calling convention (x64 or x86).

Sources: [src/dumpulator/dumpulator.py:906-929]()

### Memory Allocation

You can allocate memory within the emulated process using the `allocate` method:

```python
# Allocate 1024 bytes
buffer = dp.allocate(1024)

# Allocate page-aligned memory
aligned_buffer = dp.allocate(4096, page_align=True)

# Write data to the allocated memory
dp.write(buffer, b"Hello, world!")
```

Sources: [src/dumpulator/dumpulator.py:931-954]()

### Execution Control Flow

```mermaid
flowchart TD
    Start["dp.start(address)"] --> Running["Running Emulation"]
    Running -->|"Exception"| ExcHandler["Exception Handler"]
    Running -->|"Syscall"| SyscallHandler["Syscall Handler"]
    Running -->|"Stop condition"| End["End Emulation"]
    
    ExcHandler -->|"Handle internally"| Running
    ExcHandler -->|"Windows SEH"| KiUserExcDisp["KiUserExceptionDispatcher"]
    KiUserExcDisp --> Running
    
    SyscallHandler --> Running
    
    subgraph "Manual Control"
        ManCall["dp.call(address, args)"]
        ManStop["dp.stop()"]
    end
    
    ManCall --> Running
    Running --> ManStop
    ManStop --> End
```

Sources: [src/dumpulator/dumpulator.py:1098-1175]()

## Module and DLL Management

### Mapping Modules

For advanced use cases, you can map custom modules or DLLs into the emulated process:

```python
# Read a DLL file
with open("custom.dll", "rb") as f:
    dll_data = f.read()

# Map the module at a specific address
module = dp.map_module(dll_data, "custom.dll", requested_base=0x10000000)

# Map the module at an automatically chosen address
module = dp.map_module(dll_data, "custom.dll")

# Map without resolving imports (for special cases)
module = dp.map_module(dll_data, "custom.dll", resolve_imports=False)
```

The `map_module` method loads a PE file into the emulated process's memory space, resolves imports, and applies relocations.

Sources: [src/dumpulator/dumpulator.py:1191-1286]()

### Loading DLLs

You can also use the Windows-like `load_dll` method to load a DLL using the process's loader:

```python
# First, make the DLL content available as a file
dp.handles.map_file("\\??\\C:\\path\\to\\custom.dll", FileObject("custom.dll", dll_data))

# Load the DLL
base_address = dp.load_dll("C:\\path\\to\\custom.dll", dll_data)
```

This method creates a file handle for the DLL and calls the `LdrLoadDll` function in the emulated process.

Sources: [src/dumpulator/dumpulator.py:1288-1308]()

### Module Loading Architecture

```mermaid
flowchart TD
    MapModule["dp.map_module()"] --> Reserve["Reserve memory region"]
    Reserve --> FixReloc["Fix relocations"]
    FixReloc --> ResolveImports["Resolve imports"]
    ResolveImports --> MapSections["Map sections"]
    MapSections --> WriteData["Write section data"]
    
    LoadDLL["dp.load_dll()"] --> MapFile["Map file to handles"]
    MapFile --> AllocArg["Allocate memory for arguments"]
    AllocArg --> CallLdrLoadDll["Call LdrLoadDll"]
    
    subgraph "Module Manager"
        ModuleFind["modules.find()"]
        ModuleResolve["modules.resolve_export()"]
    end
    
    ResolveImports --> ModuleFind
    ResolveImports --> ModuleResolve
```

Sources: [src/dumpulator/dumpulator.py:1191-1308]()

## Advanced Memory Management

### Lazy Page Management

Dumpulator uses a lazy page management system for efficient memory usage:

```python
# The LazyPageManager handles on-demand page allocation
# Pages are only committed to Unicorn when they are accessed
dp._pages.lazy = True  # Enable lazy page loading (default)

# Disable lazy page loading if needed
dp._pages.lazy = False
```

When lazy page loading is enabled, pages are only committed to the Unicorn Engine when they are accessed, which can significantly improve performance for large memory spaces.

Sources: [src/dumpulator/dumpulator.py:103-253]()

### Memory Protection

You can query and modify memory protection with the memory manager:

```python
# Query memory information
info = dp.memory.query(address)
print(f"State: {info.state}, Protection: {info.protect}")

# Change memory protection
dp.memory.protect(address, size, MemoryProtect.PAGE_EXECUTE_READ)
```

The `query` method returns a `MemoryBasicInformation` object with details about the memory region.

### Memory Management Layers

```mermaid
flowchart TD
    DumpulatorClass["Dumpulator"] --> MemoryManager["MemoryManager"]
    MemoryManager --> LazyPageManager["LazyPageManager"]
    LazyPageManager --> UnicornPageManager["UnicornPageManager"]
    UnicornPageManager --> UnicornEngine["Unicorn Engine"]
    
    subgraph "Memory Operations"
        Read["read()"]
        Write["write()"]
        Commit["commit()"]
        Protect["protect()"]
    end
    
    DumpulatorClass --- Read & Write
    MemoryManager --- Commit & Protect
```

Sources: [src/dumpulator/dumpulator.py:81-102](), [src/dumpulator/dumpulator.py:103-253]()

## Advanced Debugging Techniques

### Tracing Execution

Dumpulator can generate execution traces to help debug emulation issues:

```python
# Create a Dumpulator instance with tracing enabled
dp = Dumpulator("dump.dmp", trace=True)
```

When tracing is enabled, Dumpulator writes a detailed trace of executed instructions, register values, and system calls to a file with the `.trace` extension.

Sources: [src/dumpulator/dumpulator.py:1450-1496]()

### Handling Unsupported Instructions

Dumpulator can emulate certain instructions that are not supported by the Unicorn Engine:

```python
# Dumpulator attempts to handle unsupported instructions like
# RDRAND, RDTSCP, RDGSBASE, and certain vector instructions
```

This functionality allows Dumpulator to emulate a wider range of applications that use modern CPU features.

Sources: [src/dumpulator/dumpulator.py:1686-1804]()

### Analyzing Process Information

You can inspect details about the emulated process:

```python
# Print memory map
dp.print_memory()

# Access process information
print(f"Process ID: {dp.process_id}")
print(f"Thread ID: {dp.thread_id}")
print(f"PEB: {hex(dp.peb)}")
print(f"TEB: {hex(dp.teb)}")
```

The `print_memory` method provides a formatted view of the process's memory regions.

Sources: [src/dumpulator/dumpulator.py:343-366]()

## Example: Comprehensive Analysis

This example demonstrates a comprehensive analysis scenario combining several advanced features:

```python
import sys
from dumpulator import Dumpulator

# Load the dump file
dp = Dumpulator(sys.argv[1], trace=True, debug_logs=True)

# Set up an exception handler
def exception_handler(exc_info):
    if exc_info.type == ExceptionType.Memory:
        if exc_info.memory_violation == MemoryViolation.ReadUnmapped:
            # Allocate memory when reading from unmapped address
            size = 0x1000
            addr = (exc_info.memory_address // size) * size
            dp.memory.commit(addr, size, MemoryProtect.PAGE_READWRITE)
            print(f"Allocated memory at {hex(addr)}")
            return dp.regs.cip  # Continue execution
    return None  # Default handling

dp.set_exception_hook(exception_handler)

# Find and call a function
target_func = dp.modules["ntdll.dll"].find_export("RtlCompareString")
result = dp.call(target_func.address, [str_addr1, str_addr2])
print(f"Comparison result: {result}")

# Analyze memory
dp.print_memory()
```

This example loads a dump file with tracing enabled, sets up a custom exception handler to handle unmapped memory accesses, calls a function in ntdll.dll, and analyzes the memory layout.

---

# Page: Custom Syscall Implementation

# Custom Syscall Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [README.md](README.md)
- [src/dumpulator/ntsyscalls.py](src/dumpulator/ntsyscalls.py)
- [tests/emulate-process.py](tests/emulate-process.py)
- [tests/getting-started.py](tests/getting-started.py)

</details>



This page provides a detailed guide on implementing custom syscalls in Dumpulator. Syscalls are the interface between user mode and kernel mode in Windows, and Dumpulator emulates these syscalls to provide a realistic environment for code execution. By implementing custom syscalls, you can extend Dumpulator's functionality to better support your specific emulation needs.

## Overview of the Syscall Mechanism

Dumpulator intercepts syscall instructions from the emulated code and routes them to corresponding Python implementations. When a syscall is executed in the emulated environment, Dumpulator looks up the corresponding function in its syscall table and executes it.

```mermaid
sequenceDiagram
    participant "EmulatedCode" as EmulatedCode
    participant "Unicorn" as Unicorn
    participant "SyscallHook" as Hook
    participant "Dumpulator" as Dumpulator
    participant "SyscallTable" as Table
    participant "SyscallImplementation" as Impl

    EmulatedCode->>Unicorn: Execute syscall instruction
    Unicorn->>Hook: Trigger syscall hook
    Hook->>Dumpulator: Extract syscall number & args
    Dumpulator->>Table: Look up implementation
    
    alt Implementation exists
        Table->>Impl: Call implementation function
        Impl->>Dumpulator: Return status
    else Implementation missing
        Table->>Dumpulator: Return STATUS_NOT_IMPLEMENTED
    end
    
    Dumpulator->>Hook: Set result in EAX/RAX
    Hook->>Unicorn: Continue execution
    Unicorn->>EmulatedCode: Resume after syscall
```

Sources: [src/dumpulator/ntsyscalls.py:11-19]()

## Using the `@syscall` Decorator

The core of the custom syscall implementation mechanism is the `@syscall` decorator, which registers your function in Dumpulator's syscall table.

```mermaid
classDiagram
    class syscallDecorator {
        +registers function in syscall_functions
        +adds both Zw and Nt prefixes
    }
    
    class syscall_functions {
        +Dictionary~string, function~
        +Maps syscall names to implementations
    }
    
    class SyscallHandler {
        +Extracts syscall number
        +Resolves to syscall name
        +Calls implementation from syscall_functions
    }
    
    syscallDecorator --> syscall_functions: Registers function
    SyscallHandler --> syscall_functions: Looks up implementation
```

The `@syscall` decorator performs the following steps:
1. Validates that the function name starts with "Zw" or "Nt"
2. Registers the function in the `syscall_functions` dictionary with both "Zw" and "Nt" prefixes
3. Returns the decorated function unchanged

Sources: [src/dumpulator/ntsyscalls.py:11-19]()

## Implementing a New Syscall

To implement a new syscall, you need to:

1. Define a function with the correct name (starting with "Zw" or "Nt")
2. Decorate it with `@syscall`
3. Implement the syscall logic
4. Return an appropriate NTSTATUS code

Here's the basic structure of a syscall implementation:

```
@syscall
def ZwSyscallName(dp: Dumpulator, param1: Type1, param2: Type2, ...):
    # Implementation logic
    return STATUS_SUCCESS  # or other appropriate status code
```

### Function Parameter Types

Syscall parameters typically use Windows NT types defined in Dumpulator's native module:

| Type | Description | Example |
|------|-------------|---------|
| `HANDLE` | An object handle | `FileHandle: HANDLE` |
| `PVOID` | A pointer to arbitrary data | `Buffer: PVOID` |
| `P[T]` | A pointer to type T | `ProcessHandle: P[HANDLE]` |
| `ACCESS_MASK` | A 32-bit access rights mask | `DesiredAccess: ACCESS_MASK` |

### Example: Implementing a Basic Syscall

Here's an example of implementing a simple syscall:

```python
@syscall
def ZwQueryVolumeInformationFile(dp: Dumpulator,
                                 FileHandle: HANDLE,
                                 IoStatusBlock: P[IO_STATUS_BLOCK],
                                 FsInformation: PVOID,
                                 Length: ULONG,
                                 FsInformationClass: FSINFOCLASS
                                 ):
    return STATUS_NOT_IMPLEMENTED
```

Sources: [README.md:89-108](), [tests/emulate-process.py:5-12]()

## Hooking Existing Syscalls

You can replace or extend existing syscall implementations by defining a new function with the same name. To call the original implementation from your hook:

1. Import the original syscall module
2. Call the original implementation with the same parameters

```mermaid
flowchart TD
    A["@syscall Decorator"] --> B["Custom ZwOpenProcess"]
    B --> C{"Custom Logic"}
    C -->|"Handle Special Cases"| D["Return STATUS_SUCCESS"]
    C -->|"Default Behavior"| E["Call Original Implementation"]
    E --> F["ntsyscalls.ZwOpenProcess"]
    F --> G["Return Result"]
```

### Example: Hooking an Existing Syscall

Here's how you would hook the `ZwQueryInformationProcess` syscall:

```python
import dumpulator.ntsyscalls as ntsyscalls

@syscall
def ZwQueryInformationProcess(dp: Dumpulator,
                              ProcessHandle: HANDLE,
                              ProcessInformationClass: PROCESSINFOCLASS,
                              ProcessInformation: PVOID,
                              ProcessInformationLength: ULONG,
                              ReturnLength: P[ULONG]
                              ):
    # Custom implementation for specific cases
    if ProcessInformationClass == PROCESSINFOCLASS.ProcessImageFileNameWin32:
        # Custom logic here
        return STATUS_SUCCESS
        
    # Default to original implementation for other cases
    return ntsyscalls.ZwQueryInformationProcess(dp,
                                               ProcessHandle,
                                               ProcessInformationClass,
                                               ProcessInformation,
                                               ProcessInformationLength,
                                               ReturnLength)
```

Sources: [README.md:112-158]()

## Common Syscall Patterns

### Memory Allocation and Management

The `ZwAllocateVirtualMemory` syscall is a good example of memory management:

```python
@syscall
def ZwAllocateVirtualMemory(dp: Dumpulator,
                            ProcessHandle: HANDLE,
                            BaseAddress: P[PVOID],
                            ZeroBits: ULONG_PTR,
                            RegionSize: P[SIZE_T],
                            AllocationType: ULONG,
                            Protect: ULONG
                            ):
    # Parameter validation
    assert ZeroBits == 0
    assert ProcessHandle == dp.NtCurrentProcess()
    
    # Read input parameters
    base = dp.read_ptr(BaseAddress.ptr)
    size = round_to_pages(dp.read_ptr(RegionSize.ptr))
    protect = MemoryProtect(Protect)
    
    # Handle different allocation types
    if AllocationType == MEM_COMMIT:
        # Memory commit logic
        # ...
    elif AllocationType == MEM_RESERVE:
        # Memory reserve logic
        # ...
    else:
        raise NotImplementedError()
        
    return STATUS_SUCCESS
```

Sources: [src/dumpulator/ntsyscalls.py:290-340]()

### Handle Management

The `ZwClose` syscall shows how to work with handles:

```python
@syscall
def ZwClose(dp: Dumpulator,
            Handle: HANDLE
            ):
    if dp.handles.valid(Handle):
        dp.handles.close(Handle)
        return STATUS_SUCCESS
    return STATUS_INVALID_HANDLE
```

Sources: [src/dumpulator/ntsyscalls.py:685-691]()

## Best Practices

1. **Parameter Validation**: Always validate parameters to avoid unexpected behavior.
2. **Error Handling**: Return appropriate NTSTATUS codes for error conditions.
3. **Documentation**: Use annotations to document parameter usage patterns.
4. **Reuse**: Call the original implementation for cases you don't need to customize.
5. **Testing**: Create test cases for your custom syscalls.

## Debugging Custom Syscalls

When implementing custom syscalls, you might encounter issues. Here are some debugging strategies:

1. Use `print` statements to trace execution flow and parameter values
2. Enable tracing with `dp = Dumpulator("file.dmp", trace=True)`
3. Check return values from syscalls to ensure they're being handled correctly
4. Validate parameter values before and after syscall execution

## Example Use Cases

### File System Emulation

Custom syscalls can be used to emulate file system operations, redirecting them to the host file system or to in-memory structures:

```python
@syscall
def ZwCreateFile(dp: Dumpulator,
                 FileHandle: P[HANDLE],
                 DesiredAccess: ACCESS_MASK,
                 ObjectAttributes: P[OBJECT_ATTRIBUTES],
                 IoStatusBlock: P[IO_STATUS_BLOCK],
                 AllocationSize: P[LARGE_INTEGER],
                 FileAttributes: ULONG,
                 ShareAccess: ULONG,
                 CreateDisposition: ULONG,
                 CreateOptions: ULONG,
                 EaBuffer: PVOID,
                 EaLength: ULONG
                 ):
    # Custom file system emulation logic
    # ...
```

### Process Spoofing

Custom syscalls can be used to spoof process information:

```python
@syscall
def ZwOpenProcess(dp: Dumpulator,
                  ProcessHandle: P[HANDLE],
                  DesiredAccess: ACCESS_MASK,
                  ObjectAttributes: P[OBJECT_ATTRIBUTES],
                  ClientId: P[CLIENT_ID]
                  ):
    process_id = ClientId.read_ptr()
    # Logic to handle specific process IDs
    # ...
```

Sources: [README.md:117-128]()

## Summary

Custom syscall implementation in Dumpulator provides a powerful way to extend its functionality. By using the `@syscall` decorator, you can create new syscalls or hook existing ones to customize Dumpulator's behavior, enabling more realistic emulation of Windows environments.

The key components involved are:
1. The `@syscall` decorator for registering syscall implementations
2. The syscall function signature with the Dumpulator instance as the first parameter
3. Windows NT type annotations for parameters
4. Appropriate NTSTATUS return codes

By following the patterns and examples provided in this guide, you can implement custom syscalls to meet your specific emulation needs.

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [tests/DumpulatorTests/README.md](tests/DumpulatorTests/README.md)
- [tests/run-tests.py](tests/run-tests.py)

</details>



This page provides comprehensive information for contributors who want to develop Dumpulator or run its tests. It covers setting up a development environment, understanding the testing framework, and working with the CI/CD pipeline. For information about using Dumpulator as a library, see [Usage Guide](#4).

## Development Environment Setup

### Prerequisites

To develop Dumpulator, you'll need the following tools and dependencies:

- Python 3.9 or higher
- Development packages specified in `setup.cfg`:
  - unicorn ~=2.0.0
  - pefile >=2021.9.3
  - capstone ~=4.0.2
  - libclang ~=15.0.0 (for development only)
- Visual Studio (for building test DLLs on Windows)

### Building from Source

To set up a development environment:

```bash
# Clone the repository
git clone https://github.com/mrexodia/dumpulator
cd dumpulator

# Install in development mode with all dependencies
python setup.py develop
```

This will install all required dependencies including development dependencies through the custom implementation in `setup.py`.

Sources: [setup.cfg:19-31](), [setup.py:26-41]()

## Testing Framework

The Dumpulator project uses a custom testing framework designed to exercise both the Python API and the emulation capabilities of the library. Tests are primarily implemented as DLLs that export test functions that can be executed within the emulated environment.

### Test Architecture

```mermaid
flowchart TD
    subgraph "Test System"
        TestRunner["run-tests.py"]
        TestEnvironments["Environment Classes"]
        TestDLLs["Test DLLs (x86/x64)"]
        HarnessDumps["Harness Dumps (x86/x64)"]
        
        TestRunner --> TestEnvironments
        TestRunner --> TestDLLs
        TestRunner --> HarnessDumps
        
        TestRunner -- "1. Load" --> HarnessDumps
        TestRunner -- "2. Create" --> DumpulatorInstance["Dumpulator Instance"]
        TestRunner -- "3. Map" --> TestDLLs
        TestRunner -- "4. Setup Environment" --> TestEnvironments
        TestRunner -- "5. Execute Test" --> DumpulatorInstance
        TestRunner -- "6. Report Results" --> Results
    end
```

Sources: [tests/run-tests.py:64-72]()

### Test Components

The testing system consists of several key components:

1. **Test DLLs**: Compiled C/C++ DLLs that contain test functions
   - `Tests_x64.dll` for 64-bit tests
   - `Tests_x86.dll` for 32-bit tests

2. **Harness Dumps**: Minidump files used as the execution environment
   - `HarnessMinimal_x64.dmp` for 64-bit tests
   - `HarnessMinimal_x86.dmp` for 32-bit tests

3. **Test Environments**: Python classes that set up the emulation environment
   - Base `TestEnvironment` class
   - Specialized environments (e.g., `HandleEnvironment`)

4. **Test Runner**: The `run-tests.py` script that orchestrates test execution

#### Test Discovery and Collection

Tests are discovered automatically by inspecting the exports from the test DLLs. The naming convention for tests follows a pattern:

```
<Prefix>_<description>Test
```

Where `<Prefix>` determines which test environment to use (e.g., "Handle" for using `HandleEnvironment`).

```mermaid
classDiagram
    class TestEnvironment {
        +setup(Dumpulator dp)
    }
    
    class HandleEnvironment {
        +setup(Dumpulator dp)
    }
    
    class MemoryEnvironment {
        +setup(Dumpulator dp)
    }
    
    TestEnvironment <|-- HandleEnvironment
    TestEnvironment <|-- MemoryEnvironment
    
    class run_tests.py {
        +collect_environments()
        +collect_tests(dll_data)
        +run_tests(dll_path, harness_dump, filter)
        +print_results(result_name, results)
    }
    
    run_tests.py --> TestEnvironment : instantiates
```

Sources: [tests/run-tests.py:15-33](), [tests/run-tests.py:35-46]()

### Running Tests

The test runner supports various options for running tests:

```bash
# Run all tests
python tests/run-tests.py

# Run only x64 tests
python tests/run-tests.py --arch x64

# Run tests with a specific prefix
python tests/run-tests.py --prefix Handle

# Run specific tests
python tests/run-tests.py --tests Handle_CreateFileTest

# List all available tests
python tests/run-tests.py --list
```

Sources: [tests/run-tests.py:137-211]()

### Adding New Tests

To add a new test:

1. Create a new C/C++ file in the `DumpulatorTests/Tests` project
2. Implement a test function with the signature:
   ```cpp
   bool <Prefix>_<description>Test();
   ```
3. The test should return `true` for success and `false` for failure

If your test requires a custom environment:

1. Define a new environment class in `run-tests.py`:
   ```python
   class <Prefix>Environment(TestEnvironment):
       def setup(self, dp: Dumpulator):
           # Setup code here
           pass
   ```

Sources: [tests/DumpulatorTests/README.md:15-24]()

## CI/CD Pipeline

Dumpulator uses GitHub Actions for continuous integration and deployment. The CI/CD pipeline ensures all tests pass on each commit and handles automatic releases to PyPI when tags are pushed.

### Build and Test Workflow

```mermaid
flowchart TD
    Push["Push or Pull Request"] --> CI["GitHub Actions CI Job"]
    
    subgraph "CI Process"
        Setup["Setup Python Environment"] --> BuildStep["Build Dumpulator"]
        BuildStep --> BuildTests["Build Test DLLs"]
        BuildTests --> DownloadDumps["Download Test Dumps"]
        DownloadDumps --> RunTests["Run All Tests"]
    end
    
    CI --> Setup
    RunTests --> Result["Pass/Fail"]
    
    Tag["Tag Push (v*)"] --> PublishJob["Publish Job"]
    
    subgraph "Publish Process"
        SetupPublish["Setup Environment"] --> Package["Build Package"]
        Package --> PyPI["Publish to PyPI"]
        PyPI --> GitHubRelease["Create GitHub Release"]
    end
    
    PublishJob --> SetupPublish
```

The build workflow runs on Windows 2019 and performs the following steps:

1. Sets up a Python 3.9 environment
2. Builds Dumpulator in development mode
3. Sets up MSBuild for compiling test DLLs
4. Builds the test DLLs for x86 and x64
5. Downloads test minidump files
6. Runs multiple test scenarios:
   - StringEncryptionFun tests (x86 and x64)
   - DumpulatorTests
   - ExceptionTest (x86 and x64)

Sources: [.github/workflows/build.yml:1-83]()

### Release Process

When a tag with a version number (e.g., `v1.0.0`) is pushed to the repository, the CI pipeline automatically:

1. Creates a source distribution package
2. Publishes the package to PyPI
3. Creates a GitHub release with automatically generated release notes

The version number is automatically extracted from the tag name and injected into `setup.cfg` during the build process.

Sources: [.github/workflows/build.yml:85-112](), [setup.py:11-25]()

## Building Test DLLs

The test DLLs need to be compiled using Visual Studio:

```bash
# Using MSBuild directly
msbuild /p:Configuration=Release /p:Platform=Win32 tests\DumpulatorTests\DumpulatorTests.sln
msbuild /p:Configuration=Release /p:Platform=x64 tests\DumpulatorTests\DumpulatorTests.sln

# Or through the test runner (Windows only)
python tests/run-tests.py  # Will build the DLLs if not found
```

The test runner can automatically detect Visual Studio installations using `vswhere.exe` and build the test DLLs if they're not already present.

Sources: [tests/run-tests.py:92-135](), [.github/workflows/build.yml:39-43]()

## Creating Minidump Test Files

To create new minidump test files for use with the test harness:

1. Start a clean Windows environment
2. Load the test executable in x64dbg
3. Install and enable the DisableParallelLoader plugin
4. Use the `dbh` command to hide the debugger from the PEB
5. Run to the entry point
6. Use the `minidump` command to create the dump file

Sources: [tests/DumpulatorTests/README.md:1-14]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document provides step-by-step instructions for building Dumpulator from source code. It covers the prerequisites, build process, and development environment setup. For information about using the pre-built package, refer to [Basic Usage](#4.1). If you're interested in contributing to the project, see [Contributing](#5.4).

## Prerequisites

Before building Dumpulator from source, ensure you have the following requirements installed:

- Python 3.9 or newer
- Git
- pip and setuptools (updated versions)

## Development Environment Setup

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Create Virtual Environment"]
    B --> C["Activate Virtual Environment"]
    C --> D["Install Development Dependencies"]
    D --> E["Install Package in Development Mode"]
```

### 1. Clone the Repository

First, clone the repository from GitHub:

```
git clone https://github.com/mrexodia/dumpulator.git
cd dumpulator
```

### 2. Virtual Environment

It's recommended to use a virtual environment to avoid conflicts with other Python packages:

```
python -m venv venv
```

Activate the virtual environment:

- On Windows:
  ```
  venv\Scripts\activate
  ```

- On macOS/Linux:
  ```
  source venv/bin/activate
  ```

Sources: [.gitignore:4]()

### 3. Install Dependencies

Dumpulator requires several dependencies both for runtime and development.

#### Runtime Dependencies

```mermaid
graph TD
    A["dumpulator"] --> B["unicorn 2.0.0"]
    A --> C["pefile ≥2021.9.3"]
    A --> D["capstone 4.0.2"]
    
    style A stroke-width:2px
```

#### Development Dependencies

```
python setup.py develop
```

This command will install the development dependencies listed in setup.cfg:

- libclang ~=15.0.0

Sources: [setup.cfg:23-30](), [setup.py:26-40]()

## Building the Package

```mermaid
flowchart TD
    A["setup.py"] --> B["Read setup.cfg"]
    B --> C["Parse Dependencies"]
    C --> D["Build Package"]
    D --> E["Generate Distribution Files"]
    E --> F["wheel (.whl)"]
    E --> G["source distribution (.tar.gz)"]
    
    style A stroke-width:2px
    style B stroke-width:2px
```

To build the package:

```
pip install build
python -m build
```

This will create the distribution files in the `dist/` directory:
- A wheel file (`.whl`)
- A source distribution (`.tar.gz`)

Sources: [.gitignore:1-2](), [pyproject.toml:1-9]()

## Installation Options

### Local Development Install

For development purposes, install the package in editable mode:

```
pip install -e .
```

This allows you to modify the source code and see changes without reinstalling.

### Build and Install

To build and install from source:

```
pip install .
```

This builds and installs the package in one step.

## Package Configuration

Dumpulator uses standard Python packaging tools with configuration in multiple files:

| File | Purpose |
|------|---------|
| setup.cfg | Package metadata, dependencies, and configuration |
| setup.py | Build script with version handling and development dependencies |
| pyproject.toml | PEP 517/518 build system specification |

### Version Handling

The build system automatically handles versioning when building on GitHub:

```mermaid
flowchart TD
    A["GitHub Build"] --> B{"Is GITHUB_REF_NAME<br>a valid version?"}
    B -->|Yes| C["Update version in setup.cfg"]
    B -->|No| D["Use default version"]
    C --> E["Build Package"]
    D --> E
```

Sources: [setup.py:11-25]()

## Dependencies Explained

### Runtime Dependencies

- **unicorn** (~=2.0.0): CPU emulator framework used for executing code
- **pefile** (>=2021.9.3): Library for parsing and working with PE (Portable Executable) files
- **capstone** (~=4.0.2): Disassembly framework for analyzing code

### Development Dependencies

- **libclang** (~=15.0.0): Required for some code generation utilities

Sources: [setup.cfg:24-30]()

## Build Artifacts

When building Dumpulator, several artifacts are generated that are excluded from version control:

- `build/`: Temporary build directory
- `dist/`: Distribution files (.whl and .tar.gz)
- `*.egg-info/`: Metadata directory
- `__pycache__/` and `*.pyc`: Compiled Python files
- Various test artifacts

Sources: [.gitignore:1-15]()

## Troubleshooting

### Common Issues

1. **Python Version Errors**: Ensure you're using Python 3.9+ as specified in the requirements
   
   ```
   python --version
   ```

2. **Missing Dependencies**: If you encounter missing dependency errors, try reinstalling all requirements:
   
   ```
   pip install -r requirements.txt  # If available
   # or
   pip install unicorn==2.0.0 pefile>=2021.9.3 capstone==4.0.2
   ```

3. **Build Failures**: Make sure you have the latest version of build tools:
   
   ```
   pip install --upgrade pip setuptools wheel build
   ```

Sources: [setup.cfg:23](), [pyproject.toml:3-7]()

## License Information

Dumpulator is distributed under the Boost Software License 1.0, which allows for both open-source and commercial usage with minimal restrictions.

Sources: [LICENSE:1-23](), [setup.cfg:16]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [tests/DumpulatorTests/README.md](tests/DumpulatorTests/README.md)
- [tests/DumpulatorTests/Tests/HandleTest.cpp](tests/DumpulatorTests/Tests/HandleTest.cpp)
- [tests/DumpulatorTests/Tests/MemoryTest.cpp](tests/DumpulatorTests/Tests/MemoryTest.cpp)
- [tests/DumpulatorTests/Tests/Tests.vcxproj](tests/DumpulatorTests/Tests/Tests.vcxproj)
- [tests/DumpulatorTests/Tests/Tests.vcxproj.filters](tests/DumpulatorTests/Tests/Tests.vcxproj.filters)
- [tests/DumpulatorTests/Tests/ntstatusdb.cpp](tests/DumpulatorTests/Tests/ntstatusdb.cpp)
- [tests/run-tests.py](tests/run-tests.py)

</details>



This document explains Dumpulator's testing framework, which provides a structured approach for validating the system's functionality through automated tests. The framework consists of a combination of C++ test DLLs and Python-based test harnesses that work together to verify the correctness of Dumpulator's core features.

For information about building the testing components from source, see [Building from Source](#5.1). For details about specific test components, see [Test Components](#5.3).

## Testing Components Overview

Dumpulator's testing framework consists of several integrated components:

1. **Test DLLs**: C++ libraries containing exported test functions
2. **Test Environments**: Python classes that set up test conditions
3. **Test Harness**: Python script that discovers and executes tests
4. **CI/CD Pipeline**: GitHub Actions workflow that automates testing

### Test Components Diagram

```mermaid
flowchart TD
    subgraph "Test Discovery and Execution"
        TestHarness["run-tests.py"]
        TestDLLs["Test DLLs (x86/x64)"]
        TestEnvs["Test Environments"]
        TestResults["Test Results"]
        
        TestHarness -->|"loads and parses"| TestDLLs
        TestHarness -->|"instantiates"| TestEnvs
        TestEnvs -->|"prepares environment for"| TestDLLs
        TestDLLs -->|"return status"| TestResults
    end
    
    subgraph "Test Creation"
        CppTests["C++ Test Functions"]
        PythonEnvs["Python Environment Classes"]
        VSProject["Visual Studio Project"]
        
        CppTests -->|"compiled into"| TestDLLs
        PythonEnvs -->|"registered as"| TestEnvs
        VSProject -->|"builds"| CppTests
    end
    
    subgraph "CI/CD Integration"
        GitHubActions["GitHub Actions"]
        CacheArtifacts["Cached Artifacts"]
        
        GitHubActions -->|"runs"| TestHarness
        GitHubActions -->|"uses/updates"| CacheArtifacts
        CacheArtifacts -.->|"speeds up"| TestHarness
    end
```

Sources: [.github/workflows/build.yml](), [tests/run-tests.py](), [tests/DumpulatorTests/README.md]()

## Test DLL Structure

Tests are organized into a DLL project containing exported C++ functions. Each test follows a specific naming convention to allow for automatic discovery and categorization.

### Test Function Convention

Test functions follow this pattern:
- Export convention: `bool [Prefix]_[Description]Test()`
- Return value: `true` if the test passed, `false` if it failed
- Prefix groups related tests (e.g., "Memory" or "Handle")

### Test DLL Implementation Diagram

```mermaid
classDiagram
    class "Test DLL" {
        +Memory_PartialReleaseTest()
        +Memory_MiddleReleaseTest()
        +Handle_WriteAndCreateFileTest()
        +Handle_ReadFileTest()
        +DllMain()
    }
    
    class "Test Function" {
        <<interface>>
        +bool TestFunction()
    }
    
    class "TestCategory" {
        <<enumeration>>
        Memory
        Handle
    }
    
    "Test DLL" ..> "Test Function" : implements
    "Test Function" ..> "TestCategory" : grouped by prefix
```

Sources: [tests/DumpulatorTests/Tests/HandleTest.cpp](), [tests/DumpulatorTests/Tests/MemoryTest.cpp]()

### Example Test Function

The following example shows a memory test that verifies partial memory release functionality:

```
Memory_PartialReleaseTest()
  1. Allocate a memory region
  2. Release part of the region
  3. Commit a page in the remaining region
  4. Return success/failure
```

Sources: [tests/DumpulatorTests/Tests/MemoryTest.cpp:3-25]()

## Test Environments

Test environments set up the necessary conditions for tests to run successfully. The framework uses a Python class-based approach to define and manage these environments.

### Environment Hierarchy Diagram

```mermaid
classDiagram
    class TestEnvironment {
        +setup(Dumpulator dp)
    }
    
    class HandleEnvironment {
        +setup(Dumpulator dp)
    }
    
    TestEnvironment <|-- HandleEnvironment
    
    class OtherEnvironment {
        +setup(Dumpulator dp)
    }
    
    TestEnvironment <|-- OtherEnvironment
```

Sources: [tests/run-tests.py:15-23]()

### Base Test Environment

The base `TestEnvironment` class defines the interface for all test environments:

```python
class TestEnvironment:
    def setup(self, dp: Dumpulator):
        pass
```

Specialized environments override the `setup` method to prepare specific conditions:

```python
class HandleEnvironment(TestEnvironment):
    def setup(self, dp: Dumpulator):
        dp.handles.create_file("test_file.txt", FILE_OPEN)
        dp.handles.create_file("nonexistent_file.txt", FILE_CREATE)
```

Sources: [tests/run-tests.py:15-23]()

## Test Discovery and Execution

Tests are automatically discovered and executed by parsing the export table of the test DLL, identifying test functions by their naming pattern, and grouping them by their prefix.

### Test Discovery Process

```mermaid
flowchart LR
    TestDLL["Test DLL"] --> PE["PE Parsing"]
    PE --> Export["Export Table"]
    Export --> Filtering["Filter by Name Pattern"]
    Filtering --> Grouping["Group by Prefix"]
    Grouping --> TestMap["Test Map"]
```

Sources: [tests/run-tests.py:35-46]()

### Test Execution Flow

```mermaid
sequenceDiagram
    participant Main as run-tests.py (main)
    participant Discovery as Test Discovery
    participant Harness as Test Harness
    participant Environment as Test Environment
    participant DLL as Test DLL
    participant Dumpulator as Dumpulator Instance
    
    Main->>Discovery: collect_tests(dll_data)
    Discovery-->>Main: tests map, module base
    
    loop For each test prefix
        loop For each test in prefix
            Main->>Harness: run test
            Harness->>Dumpulator: create instance
            Harness->>Dumpulator: map_module(dll_data)
            Harness->>Environment: setup(dp)
            Environment->>Dumpulator: configure environment
            Harness->>DLL: call test function
            DLL->>Dumpulator: exercise functionality
            DLL-->>Harness: return success/failure
            Harness-->>Main: report result
        end
    end
    
    Main->>Main: print results table
```

Sources: [tests/run-tests.py:48-73](), [tests/run-tests.py:75-90]()

## Creating New Tests

Adding new tests to the framework involves creating C++ test functions and optionally defining custom test environments.

### Creating Test Functions

1. Add a new C++ file to the Tests project
2. Create functions with the naming convention `bool [Prefix]_[Description]Test()`
3. Return `true` for success, `false` for failure
4. Use the `DebugPrint` function for logging

### Creating Custom Environment

If your test requires a specific environment setup:

1. Add a new environment class to `run-tests.py`
2. Implement the `setup` method
3. Use the class name prefix to match the test prefix

```python
class CustomEnvironment(TestEnvironment):
    def setup(self, dp: Dumpulator):
        # Configure the Dumpulator instance as needed
        pass
```

Sources: [tests/DumpulatorTests/README.md:15-23]()

## Running Tests

Tests can be run locally using the `run-tests.py` script or automatically through the CI/CD pipeline.

### Local Test Execution

```
python run-tests.py [options]
```

Options include:
- `--arch [x86|x64]`: Architecture to test
- `--tests [test1 test2 ...]`: Specific tests to run
- `--prefix [prefix]`: Run tests with specific prefix
- `--list`: List all available tests

### CI/CD Test Execution

The GitHub Actions workflow automatically builds and runs tests on each push and pull request.

```mermaid
flowchart TD
    Push["Push/PR"] --> Checkout["Checkout Code"]
    Checkout --> Setup["Setup Python"]
    Setup --> BuildTests["Build Tests"]
    BuildTests --> DownloadArtifacts["Download Test Artifacts"]
    DownloadArtifacts --> RunTests["Run Tests"]
    RunTests --> PublishResults["Report Results"]
    
    subgraph "Cache Operations"
        CacheBuild["Cache Build Artifacts"]
        CacheDumps["Cache Test Dumps"]
    end
    
    BuildTests <-.-> CacheBuild
    DownloadArtifacts <-.-> CacheDumps
```

Sources: [.github/workflows/build.yml:1-84]()

## Test Results Reporting

The test harness generates a formatted table of test results, indicating the success or failure of each test.

Example output:
```
+---------+----------------------------+
| Status  | Test (x64)                 |
|---------+----------------------------|
| SUCCESS | Memory_PartialReleaseTest  |
| SUCCESS | Memory_MiddleReleaseTest   |
| SUCCESS | Handle_WriteAndCreateTest  |
| SUCCESS | Handle_ReadFileTest        |
+---------+----------------------------+
```

Sources: [tests/run-tests.py:75-90]()

## Integration with CI/CD

The testing framework is integrated with GitHub Actions for continuous integration and deployment. The workflow is defined in `.github/workflows/build.yml` and performs the following steps:

1. Set up the Python environment
2. Build the DumpulatorTests solution
3. Download test artifacts
4. Run various tests
5. Publish packages on release tags

The workflow uses caching to optimize build times and preserve test artifacts across runs.

Sources: [.github/workflows/build.yml:1-113]()

---

# Page: Test Components

# Test Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/DumpulatorTests/DumpulatorTests.sln](tests/DumpulatorTests/DumpulatorTests.sln)
- [tests/DumpulatorTests/ExceptionTest/ExceptionTest.cpp](tests/DumpulatorTests/ExceptionTest/ExceptionTest.cpp)
- [tests/DumpulatorTests/ExceptionTest/ExceptionTest.vcxproj](tests/DumpulatorTests/ExceptionTest/ExceptionTest.vcxproj)
- [tests/DumpulatorTests/ExceptionTest/ExceptionTest.vcxproj.filters](tests/DumpulatorTests/ExceptionTest/ExceptionTest.vcxproj.filters)
- [tests/DumpulatorTests/Loader/Loader.cpp](tests/DumpulatorTests/Loader/Loader.cpp)
- [tests/DumpulatorTests/Tests/DllMain.cpp](tests/DumpulatorTests/Tests/DllMain.cpp)
- [tests/DumpulatorTests/Tests/debug.h](tests/DumpulatorTests/Tests/debug.h)

</details>



This page details the various test components in the Dumpulator project and how they work together to verify functionality. The test system is designed to test both the Dumpulator core's ability to load and execute code from minidumps, and to validate Windows API emulation functionality.

For information about running tests and the general testing framework, see [Testing Framework](#5.2).

## Test Solution Architecture

The Dumpulator testing infrastructure consists of several components organized into a Visual Studio solution (`DumpulatorTests.sln`). This solution contains projects that work together to provide a comprehensive test environment.

```mermaid
graph TD
    subgraph "DumpulatorTests Solution"
        Tests["Tests Project (DLL)"]
        Loader["Loader Project"]
        HarnessMinimal["HarnessMinimal Project"]
        HarnessFull["HarnessFull Project"]
        ExceptionTest["ExceptionTest Project"]
        
        Tests -- "loaded by" --> Loader
        Tests -- "used by" --> HarnessMinimal
        Tests -- "used by" --> HarnessFull
    end
    
    subgraph "Test Infrastructure"
        TestDLL["Tests_x86.dll / Tests_x64.dll"]
        ExportedFunctions["Exported Test Functions"]
        
        Tests --> TestDLL
        TestDLL --> ExportedFunctions
    end
    
    subgraph "Execution Flow"
        Loader -- "1. loads" --> TestDLL
        Loader -- "2. calls" --> ExportedFunctions
        Python["Python Test Scripts"] -- "executes" --> Loader
        Python -- "executes" --> ExceptionTest
    end
```

Sources: [tests/DumpulatorTests/DumpulatorTests.sln]()

### Component Overview

The test solution consists of the following main components:

| Component | Type | Purpose |
|-----------|------|---------|
| Tests | DLL Project | Contains exported test functions that validate various Dumpulator features |
| Loader | Executable | Loads the Tests DLL and executes specified test functions |
| HarnessMinimal | Executable | Minimal test harness for specific test scenarios |
| HarnessFull | Executable | Full-featured test harness for comprehensive testing |
| ExceptionTest | Executable | Dedicated test for Windows exception handling mechanisms |

Sources: [tests/DumpulatorTests/DumpulatorTests.sln]()

## Tests DLL Structure

The Tests DLL is the core component of the testing infrastructure. It exports multiple test functions that validate different aspects of Dumpulator functionality.

### Debug Infrastructure

The Tests DLL contains a debugging infrastructure that allows test functions to output debug information. This is particularly important when tests are executed through Dumpulator, as standard output mechanisms may not be available.

```mermaid
classDiagram
    class "DebugPrint()" {
        +Outputs debug strings
        +Used in test functions
    }
    
    class "DebugPrintf" {
        +Function pointer
        +Redirectable output
    }
    
    class "DbgPrintNop()" {
        +No-op implementation
        +Default handler
    }
    
    class "NtDisplayString()" {
        +Native NT API
        +Used by DebugPrint
    }
    
    "DebugPrint()" --> "NtDisplayString()"
    "DebugPrintf" --> "DbgPrintNop()"
    "Loader" --> "DebugPrintf" : replaces with printf
```

The debug infrastructure is designed to be flexible:

1. The Tests DLL exports a `DebugPrintf` function pointer initialized to a no-op implementation
2. The Loader can replace this function pointer with a real implementation (e.g., `printf`)
3. Test functions use `DebugPrint` which internally uses `NtDisplayString` for direct output

This approach ensures tests can produce output regardless of whether they're running natively or under Dumpulator emulation.

Sources: [tests/DumpulatorTests/Tests/DllMain.cpp](), [tests/DumpulatorTests/Tests/debug.h]()

## Test Loader Mechanism

The Loader component is responsible for:
1. Loading the appropriate Tests DLL (32-bit or 64-bit)
2. Setting up the debug output infrastructure
3. Executing a specified test function
4. Providing an exit code based on the test result

```mermaid
sequenceDiagram
    participant "Python Test Script" as Python
    participant "Loader" as Loader
    participant "Tests DLL" as DLL
    participant "Test Function" as TestFunc
    
    Python->>Loader: Execute with test name
    Loader->>DLL: LoadLibraryA()
    Loader->>DLL: GetProcAddress("DebugPrintf")
    Loader->>DLL: Replace with printf
    Loader->>DLL: GetProcAddress(test name)
    
    alt Debug Break Requested
        Loader->>Loader: __debugbreak()
    end
    
    Loader->>TestFunc: Call test function
    TestFunc->>Loader: Return status (true/false)
    Loader->>Python: Exit code (SUCCESS/FAILURE)
```

The Loader is designed to be simple but flexible:
- It dynamically loads the appropriate Tests DLL based on architecture (x86/x64)
- It supports triggering a debug break to facilitate dump creation
- It converts the boolean test function result to a process exit code

Sources: [tests/DumpulatorTests/Loader/Loader.cpp]()

## Exception Testing Framework

The ExceptionTest component is dedicated to testing Windows exception handling mechanisms, which are particularly challenging to emulate correctly. It includes tests for:

1. Vectored Exception Handlers (VEH)
2. Structured Exception Handling (SEH)
3. Vectored Continue Handlers (VCH)
4. Unhandled Exception Filters

```mermaid
graph TD
    subgraph "ExceptionTest"
        MainFunc["Exception_Test()"]
        VEH["VectoredHandler()"]
        VCH["ContinueHandler()"]
        SEH["__try/__except block"]
        Filter["__try_filter()"]
        UnhandledFilter["ExceptionFilter()"]
        
        MainFunc --> RegisterVEH["AddVectoredExceptionHandler()"]
        MainFunc --> RegisterVCH["AddVectoredContinueHandler()"]
        MainFunc --> TriggerAV["Access Violation (0xDEADF00D)"]
        MainFunc --> SetFilter["SetUnhandledExceptionFilter()"]
        MainFunc --> TriggerBP["__debugbreak()"]
        
        RegisterVEH --> VEH
        RegisterVCH --> VCH
        TriggerAV --> SEH
        SEH --> Filter
        SetFilter --> UnhandledFilter
        TriggerBP --> UnhandledFilter
    end
```

The exception test demonstrates:
- Registration and triggering of exception handlers
- The flow of exception handling through different handler types
- Interaction between different exception handling mechanisms
- Custom filter functions for structured exception handling

Sources: [tests/DumpulatorTests/ExceptionTest/ExceptionTest.cpp]()

## Test Execution Flow

The overall flow of test execution within the Dumpulator testing system involves multiple components working together.

```mermaid
flowchart TD
    subgraph "Test Execution Process"
        PythonTest["Python Test Framework"]
        Dumpulator["Dumpulator Core"]
        
        subgraph "Test Components"
            CreateDump["Create Test Dump"]
            Loader["Loader Executable"]
            TestsRuntime["Tests in Native Environment"]
            TestsEmulated["Tests in Emulated Environment"]
        end
        
        PythonTest --> CreateDump
        CreateDump --> Dumpulator
        Dumpulator --> TestsEmulated
        
        PythonTest --> Loader
        Loader --> TestsRuntime
        
        TestsEmulated --> CompareResults["Compare Results"]
        TestsRuntime --> CompareResults
        CompareResults --> TestPassed["Test Success/Failure"]
    end
```

The test execution typically follows these steps:

1. The Python test framework initiates the test process
2. A test minidump is created containing the Tests DLL in a suspended state
3. The Loader is used to execute the test natively to establish expected results
4. Dumpulator loads the minidump and executes the same test function
5. The results from both executions are compared to validate Dumpulator's behavior

Sources: [tests/DumpulatorTests/Loader/Loader.cpp](), [tests/DumpulatorTests/ExceptionTest/ExceptionTest.cpp]()

## Integration with CI/CD

The test components integrate with Dumpulator's CI/CD pipeline to provide automated testing during development.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        GitPush["Git Push"]
        GHActions["GitHub Actions"]
        BuildTests["Build Test Components"]
        RunTests["Run Test Suite"]
        Release["Release Package"]
    end
    
    GitPush --> GHActions
    GHActions --> BuildTests
    BuildTests --> RunTests
    RunTests --> TestResult{"Tests Pass?"}
    TestResult -->|"Yes"| Release
    TestResult -->|"No"| FailBuild["Fail Build"]
    
    subgraph "Test Build Process"
        BuildTestsDLL["Build Tests_x86.dll and Tests_x64.dll"]
        BuildLoaders["Build Loader executables"]
        BuildExceptionTest["Build ExceptionTest"]
    end
    
    BuildTests --> BuildTestsDLL
    BuildTests --> BuildLoaders
    BuildTests --> BuildExceptionTest
```

The CI/CD integration ensures:
- Tests are built for both 32-bit and 64-bit architectures
- All test components are verified together
- Tests must pass before a new release can be published

Sources: [tests/DumpulatorTests/DumpulatorTests.sln]()

## Test Component Build Configuration

The test components are built with specific configurations to ensure they work correctly with Dumpulator:

1. **Runtime Libraries**: Test components use the static multithreaded runtime (`/MT`) to avoid dependencies on external DLLs
2. **Address Space Layout Randomization (ASLR)**: Disabled for deterministic memory layouts
3. **Data Execution Prevention (DEP)**: Disabled to allow code execution in data sections
4. **Debug Information**: Generated for all components to facilitate analysis

These configurations allow the tests to run consistently in both native and emulated environments, making it easier to identify discrepancies in Dumpulator's behavior.

Sources: [tests/DumpulatorTests/ExceptionTest/ExceptionTest.vcxproj]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [tests/DumpulatorTests/README.md](tests/DumpulatorTests/README.md)
- [tests/run-tests.py](tests/run-tests.py)
- [utils/.gitignore](utils/.gitignore)
- [utils/parse_phnt.py](utils/parse_phnt.py)

</details>



This document provides guidelines and instructions for contributing to the Dumpulator project. It covers the development workflow, code generation tools, testing framework, and submission process. For information about using the testing framework itself, see [Testing Framework](#5.2).

## Setting Up the Development Environment

To begin contributing to Dumpulator, you'll need to set up your development environment with the required dependencies and tools.

1. **Clone the Repository:**
   ```bash
   git clone https://github.com/mrexodia/dumpulator.git
   cd dumpulator
   ```

2. **Install Development Dependencies:**
   ```bash
   python setup.py develop
   ```

3. **Additional Dependencies:**
   If you plan to work with the code generation tools, you'll need additional dependencies:
   ```bash
   pip install libclang
   ```

Sources: [pyproject.toml]()

## Contribution Workflow

The recommended workflow for contributing to Dumpulator is shown below:

```mermaid
flowchart TD
    subgraph "Development Process"
        A["Fork Repository"] --> B["Create Feature Branch"]
        B --> C["Make Changes"]
        C --> D["Run Tests"]
        D -->|"Tests Pass"| E["Create Pull Request"]
        D -->|"Tests Fail"| C
    end
    
    subgraph "Continuous Integration"
        E --> F["GitHub Actions Runs CI"]
        F -->|"Checks Pass"| G["Review Process"]
        F -->|"Checks Fail"| C
        G -->|"Approved"| H["Merge to Main"]
        G -->|"Changes Requested"| C
    end
    
    subgraph "Release Process"
        H --> I["Tag Release"]
        I --> J["Automatic PyPI Deployment"]
    end
```

Sources: [.github/workflows/build.yml]()

## Code Generation Tools

Dumpulator uses automated code generation for Windows NT syscall interfaces. Understanding how these tools work is essential for contributors extending or modifying the system call handling.

### Parse PHNT Tool

The `parse_phnt.py` script in the `utils` directory parses Windows API headers from the PHNT project and generates Python code for syscall implementations.

```mermaid
flowchart TD
    subgraph "Code Generation Process"
        A["Windows API Headers"] --> B["parse_phnt.py"]
        B --> C["Parse Enums"]
        B --> D["Parse Function Declarations"]
        C --> E["Generate Enum Classes"]
        D --> F["Generate Syscall Stubs"]
        E --> G["ntenums.py"]
        F --> H["ntsyscalls.py"]
        B --> I["Extract Struct Types"]
        I --> J["ntstructs.py"]
    end
    
    subgraph "Usage Pattern"
        K["Modify/Add Syscall Implementation"] --> L["Run parse_phnt.py"]
        L --> M["Customize Generated Code"]
        M --> N["Commit Changes"]
    end
```

The script performs the following steps:
1. Parses Windows API headers using libclang
2. Extracts enum declarations and values
3. Extracts function declarations and parameters
4. Generates Python classes for enums in `ntenums.py`
5. Generates syscall stub functions in `ntsyscalls.py`
6. Generates struct type placeholders in `ntstructs.py`

To use this tool for extending syscall support:
```bash
cd utils
python parse_phnt.py /path/to/phnt [existing_syscalls.py]
```

If you provide an existing syscalls implementation file, the tool will preserve the function bodies from that file while updating the function signatures.

Sources: [utils/parse_phnt.py](), [utils/.gitignore]()

## Testing Framework

### Creating Tests

Tests for Dumpulator are organized in a DLL-based testing framework. To add new tests:

1. Add a new C++ file to the `Tests` project in the `DumpulatorTests` solution
2. Implement your test function following the naming pattern: `bool <Prefix>_<description>Test()`
3. Return `true` if the test passes, `false` if it fails

```cpp
// Example test
extern "C" __declspec(dllexport) bool MySystem_BasicFunctionalityTest()
{
    // Test implementation
    return success;
}
```

If your test requires a specific environment setup, you can create a custom test environment:

```python
class MySystemEnvironment(TestEnvironment):
    def setup(self, dp: Dumpulator):
        # Initialize the environment
        # E.g., create files, set up memory, etc.
        pass
```

### Testing Architecture

The testing system architecture is designed to run tests in isolated environments:

```mermaid
classDiagram
    class TestEnvironment {
        +setup(dp: Dumpulator)
    }
    
    class HandleEnvironment {
        +setup(dp: Dumpulator)
    }
    
    class TestRunner {
        +collect_tests()
        +run_tests()
        +print_results()
    }
    
    class Dumpulator {
        +map_module()
        +call()
    }
    
    TestEnvironment <|-- HandleEnvironment
    TestRunner --> TestEnvironment : uses
    TestRunner --> Dumpulator : creates for each test
```

### Running Tests

To run the tests:

```bash
cd tests
python run-tests.py
```

You can filter tests by architecture, prefix, or specific test names:

```bash
# Run x64 tests only
python run-tests.py --arch x64

# Run tests with a specific prefix
python run-tests.py --prefix MySystem

# Run specific tests
python run-tests.py --tests MySystem_BasicFunctionalityTest
```

Sources: [tests/DumpulatorTests/README.md](), [tests/run-tests.py]()

## Creating Dumps for Testing

To test with new dump files, follow these steps:

1. Start a clean Windows environment (sandbox or VM)
2. Install x64dbg and the DisableParallelLoader plugin
3. Load the target executable
4. Hide the debugger using the `dbh` command
5. Run to the entry point
6. Create a minidump using the `minidump` command

Sources: [tests/DumpulatorTests/README.md]()

## CI/CD Pipeline

Dumpulator uses GitHub Actions for continuous integration and delivery. The workflow is defined in `.github/workflows/build.yml`.

```mermaid
flowchart TD
    subgraph "CI Process"
        A["Push or Pull Request"] --> B["GitHub Action Triggered"]
        B --> C["Setup Environment"]
        C --> D["Install Dependencies"]
        D --> E["Build Test DLLs"]
        E --> F["Run Tests"]
        F --> G1["Test: StringEncryptionFun_x64/x86"]
        F --> G2["Test: DumpulatorTests"]
        F --> G3["Test: ExceptionTest_x64/x86"]
    end
    
    subgraph "CD Process"
        H["Push Tag (v*)"] --> I["Build Package"]
        I --> J["Publish to PyPI"]
        J --> K["Create GitHub Release"]
    end
```

The CI pipeline performs the following steps:
1. Sets up a Windows 2019 environment with Python 3.9
2. Builds the DumpulatorTests DLLs if needed
3. Downloads test dump files if needed
4. Runs various tests
5. Reports test results

The CD pipeline is triggered when a tag starting with "v" is pushed:
1. Builds the Python package
2. Publishes to PyPI
3. Creates a GitHub release with auto-generated release notes

Sources: [.github/workflows/build.yml]()

## Submitting Changes

When submitting changes to the Dumpulator project:

1. **Create a Feature Branch:**
   Work on your changes in a dedicated feature branch

2. **Run Tests Locally:**
   Ensure all tests pass before submitting a pull request

3. **Include Tests:**
   Add appropriate tests for your changes

4. **Follow Code Style:**
   Maintain consistent code style with the existing codebase

5. **Submit a Pull Request:**
   Include a detailed description of your changes and their purpose

## License

Dumpulator is released under the Boost Software License 1.0. By contributing to the project, you agree to license your contributions under the same license.

Sources: [LICENSE]()