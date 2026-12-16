<!-- source: DeepWiki mcp.deepwiki.com · repo pwndbg/pwndbg · page 7 Debugger Abstraction · fetched 2026-11-16 -->

# Debugger Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwndbg/aglib/proc.py](pwndbg/aglib/proc.py)
- [pwndbg/commands/version.py](pwndbg/commands/version.py)
- [pwndbg/dbg/__init__.py](pwndbg/dbg/__init__.py)
- [pwndbg/dbg/gdb/__init__.py](pwndbg/dbg/gdb/__init__.py)
- [pwndbg/dbg/lldb/__init__.py](pwndbg/dbg/lldb/__init__.py)
- [tests/unit-tests/test_arch.py](tests/unit-tests/test_arch.py)

</details>



## Purpose and Scope

This document explains pwndbg's Debugger Abstraction system, which provides a uniform interface for interacting with different debugging backends. This layer shields the rest of pwndbg from differences between GDB and LLDB implementations, allowing components to function consistently regardless of the underlying debugger.

For information about other core systems in pwndbg, see [Command System](#3) and [Context Display](#4).

## Architecture Overview

The Debugger Abstraction layer sits between pwndbg's high-level components and the underlying debugger APIs, providing a standardized interface that hides implementation details.

```mermaid
graph TD
    User["User"] --> pwndbg["Pwndbg Components"]
    pwndbg --> DbgAbstraction["Debugger Abstraction Layer"]
    
    subgraph "Debugger Backends"
        DbgAbstraction --> GDBImpl["GDB Implementation"]
        DbgAbstraction --> LLDBImpl["LLDB Implementation"]
        GDBImpl --> GDB["GDB Python API"]
        LLDBImpl --> LLDB["LLDB Python API"]
    end
    
    Target["Target Process"] --- GDB
    Target --- LLDB
```

Sources: [pwndbg/dbg/__init__.py:1-42](), [pwndbg/dbg/gdb/__init__.py:1-20](), [pwndbg/dbg/lldb/__init__.py:1-25]()

## Core Interfaces

The abstraction layer defines a set of interfaces that must be implemented by each debugger backend. These interfaces provide a contract that the rest of pwndbg can rely on.

```mermaid
graph TD
    subgraph "Debugger Abstraction Core Interfaces"
        Debugger["Debugger"] --> Process["Process"]
        Process --> Thread["Thread"]
        Thread --> Frame["Frame"]
        Frame --> Registers["Registers"]
        
        Process --> MemoryAccess["Memory Access"]
        Process --> TypeSystem["Type System"]
        Process --> StopPoints["StopPoints (Breakpoints/Watchpoints)"]
        
        TypeSystem --> Type["Type"]
        TypeSystem --> Value["Value"]
        
        Process --> Architecture["Arch"]
        Process --> ExecutionControl["ExecutionController"]
    end
```

Sources: [pwndbg/dbg/__init__.py:62-985]()

### Key Interface Classes

The abstraction layer defines several key classes that each debugger backend must implement:

| Interface | Purpose | Key Methods |
|-----------|---------|-------------|
| `Arch` | Represents architecture information | `endian`, `name`, `ptrsize` |
| `Process` | Represents the debugged process | `threads()`, `vmmap()`, `read_memory()`, `write_memory()`, etc. |
| `Thread` | Represents a thread in the process | `bottom_frame()`, `ptid()`, `index()` |
| `Frame` | Represents a stack frame | `regs()`, `pc()`, `sp()`, `evaluate_expression()` |
| `Value` | Represents a value in the debugged process | `address`, `type`, `dereference()`, `cast()` |
| `Type` | Represents a type in the debugged program | `sizeof`, `alignof`, `fields()`, `pointer()` |
| `StopPoint` | Represents a breakpoint or watchpoint | `remove()`, `set_enabled()` |
| `MemoryMap` | Represents the memory map of the process | `ranges()`, `is_qemu()` |
| `ExecutionController` | Controls execution of the debugged process | `single_step()`, `cont()` |

Sources: [pwndbg/dbg/__init__.py:77-984]()

## Debugger Implementations

For each interface defined in the abstraction layer, pwndbg provides concrete implementations for GDB and LLDB.

### Implementation Mapping

```mermaid
graph TD
    subgraph "Abstract Interfaces"
        Arch["Arch"]
        Process["Process"]
        Thread["Thread"]
        Frame["Frame"]
        Registers["Registers"]
        Value["Value"]
        Type["Type"]
        MemoryMap["MemoryMap"]
        StopPoint["StopPoint"]
    end
    
    subgraph "GDB Implementation"
        GDBArch["GDBArch"]
        GDBProcess["GDBProcess"]
        GDBThread["GDBThread"]
        GDBFrame["GDBFrame"]
        GDBRegisters["GDBRegisters"]
        GDBValue["GDBValue"]
        GDBType["GDBType"]
        GDBMemoryMap["GDBMemoryMap"]
        GDBStopPoint["GDBStopPoint"]
    end
    
    subgraph "LLDB Implementation"
        LLDBArch["LLDBArch"]
        LLDBProcess["LLDBProcess"]
        LLDBThread["LLDBThread"]
        LLDBFrame["LLDBFrame"]
        LLDBRegisters["LLDBRegisters"]
        LLDBValue["LLDBValue"]
        LLDBType["LLDBType"]
        LLDBMemoryMap["LLDBMemoryMap"]
        LLDBStopPoint["LLDBStopPoint"]
    end
    
    Arch --- GDBArch
    Arch --- LLDBArch
    Process --- GDBProcess
    Process --- LLDBProcess
    Thread --- GDBThread
    Thread --- LLDBThread
    Frame --- GDBFrame
    Frame --- LLDBFrame
    Registers --- GDBRegisters
    Registers --- LLDBRegisters
    Value --- GDBValue
    Value --- LLDBValue
    Type --- GDBType
    Type --- LLDBType
    MemoryMap --- GDBMemoryMap
    MemoryMap --- LLDBMemoryMap
    StopPoint --- GDBStopPoint
    StopPoint --- LLDBStopPoint
```

Sources: [pwndbg/dbg/gdb/__init__.py:62-865](), [pwndbg/dbg/lldb/__init__.py:57-759]()

### GDB Implementation

The GDB implementation uses the GDB Python API to provide the functionality required by the abstraction interfaces. The implementation is defined in the `pwndbg/dbg/gdb/__init__.py` file.

Key implementation classes include:
- `GDBArch`: Provides architecture information
- `GDBProcess`: Represents the debugged process
- `GDBFrame`: Represents a stack frame
- `GDBValue`: Represents a value in the debugged process

Sources: [pwndbg/dbg/gdb/__init__.py:62-374]()

### LLDB Implementation

The LLDB implementation uses the LLDB Python API to provide the functionality required by the abstraction interfaces. The implementation is defined in the `pwndbg/dbg/lldb/__init__.py` file.

Key implementation classes include:
- `LLDBArch`: Provides architecture information
- `LLDBProcess`: Represents the debugged process
- `LLDBFrame`: Represents a stack frame
- `LLDBValue`: Represents a value in the debugged process

Sources: [pwndbg/dbg/lldb/__init__.py:57-682]()

## Using the Debugger Abstraction

The debugger abstraction layer provides a uniform interface for the rest of pwndbg to interact with the underlying debugger. This allows components to work with either GDB or LLDB without modification.

### Example: Accessing Process Information

```mermaid
graph TD
    AGLIBProc["pwndbg.aglib.proc module"] --> DbgAPI["pwndbg.dbg API"]
    DbgAPI --> Process["Process interface"]
    Process --> CurrentImpl["Current debugger implementation"]
    CurrentImpl --> Debugger["Underlying debugger API"]
```

The `pwndbg.aglib.proc` module uses the debugger abstraction layer to access information about the debugged process:

```python
@property
def pid(self) -> int:
    return pwndbg.dbg.selected_inferior().pid()

@property
def alive(self) -> bool:
    return pwndbg.dbg.selected_inferior().alive()

@property
def stopped_with_signal(self) -> bool:
    return pwndbg.dbg.selected_inferior().stopped_with_signal()
```

Sources: [pwndbg/aglib/proc.py:50-78]()

### Example: Detecting the Debugger

The `pwndbg/commands/version.py` file demonstrates how to detect which debugger is being used:

```python
def debugger_version():
    if pwndbg.dbg.is_gdblib_available():
        import gdb
        return f"GDB:      {gdb.VERSION}"
    else:
        return f"LLDB:     {'.'.join(map(str, pwndbg.dbg_mod.lldb.LLDB_VERSION))}"
```

Sources: [pwndbg/commands/version.py:45-51]()

## Memory Interface

One of the most important aspects of the debugger abstraction is providing a uniform interface for memory access:

```mermaid
graph TD
    Command["pwndbg command"] --> MemoryOperation["Memory operation"]
    MemoryOperation --> DbgAbstraction["Debugger Abstraction"]
    DbgAbstraction --> ProcessInterface["Process interface"]
    ProcessInterface --> ReadMemory["read_memory()"]
    ProcessInterface --> WriteMemory["write_memory()"]
    ProcessInterface --> FindInMemory["find_in_memory()"]
```

The `Process` interface provides methods for accessing and manipulating memory:
- `read_memory(address, size, partial=False)`: Reads memory from the debugged process
- `write_memory(address, data, partial=False)`: Writes memory to the debugged process
- `find_in_memory(pattern, start, size, align, max_matches, step)`: Searches for a pattern in memory

Both GDB and LLDB implementations handle the complexities of their respective debugger APIs, providing a consistent interface to the rest of pwndbg.

Sources: [pwndbg/dbg/__init__.py:390-425](), [pwndbg/dbg/gdb/__init__.py:458-591](), [pwndbg/dbg/lldb/__init__.py:933-1050]()

## Architecture-Specific Handling

The debugger abstraction layer also handles differences in architecture naming and register access between GDB and LLDB:

```mermaid
graph TD
    Process["Process.arch()"] --> ArchInfo["Architecture information"]
    ArchInfo --> ArchName["Architecture name"]
    ArchInfo --> Endianness["Endianness"]
    ArchInfo --> PointerSize["Pointer size"]
    
    Frame["Frame"] --> Registers["Registers"]
    Registers --> RegisterByName["by_name()"]
    RegisterByName --> GDBRegisterName["GDB register name"]
    RegisterByName --> LLDBRegisterName["LLDB register name"]
```

For example, GDB might refer to a register as "eflags" while LLDB calls it "rflags". The abstraction layer handles these differences:

```python
def rename_register(name: str, proc: LLDBProcess) -> str:
    """
    Some register names differ between Pwndbg/GDB and LLDB. This function takes
    in a register name in the Pwndbg/GDB convention and returns the equivalent
    LLDB name for the register.
    """
    if name == "eflags" and proc.arch().name == "x86-64":
        return "rflags"
    # Nothing to change.
    return name
```

Sources: [pwndbg/dbg/lldb/__init__.py:43-54]()

## Conclusion

The Debugger Abstraction layer is a critical component of pwndbg that enables it to work with multiple debugger backends. By providing a uniform interface, it allows the rest of pwndbg to focus on providing debugging features without worrying about the specific debugger being used.

The abstraction accommodates the differences between GDB and LLDB, handling the complexities of their respective APIs and providing a consistent interface to the rest of pwndbg.

Sources: [pwndbg/dbg/__init__.py:1-42](), [pwndbg/dbg/gdb/__init__.py:1-20](), [pwndbg/dbg/lldb/__init__.py:1-25]()

---

