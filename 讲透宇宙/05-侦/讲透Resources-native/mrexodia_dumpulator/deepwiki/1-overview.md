<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/dumpulator · page 1 Overview · fetched 2026-11-16 -->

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

