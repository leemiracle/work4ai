<!-- source: DeepWiki mcp.deepwiki.com · repo hugsy/gef · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gef.py](gef.py)

</details>



This document provides an in-depth explanation of GEF's internal architecture and core subsystems. It covers the fundamental design patterns, class hierarchies, and initialization flows that power GEF's functionality.

For information about individual commands and their usage, see [Command Reference](#4). For details on extending GEF with custom functionality, see [Extension System](#6).

## System Overview

GEF operates as a Python extension to GDB, organizing functionality around several interconnected subsystems. The architecture follows a singleton pattern for the central `Gef` object, with modular subsystems for command handling, architecture abstraction, binary parsing, and memory management.

### High-Level Architecture

```mermaid
graph TB
    GDB["GDB Python API"]
    GefSingleton["Gef Singleton Object<br/>(gef)"]
    
    subgraph "Core Subsystems"
        Arch["gef.arch<br/>Architecture"]
        Memory["gef.memory<br/>Memory Maps"]
        Heap["gef.heap<br/>GefHeapManager"]
        UI["gef.ui<br/>GefUiManager"]
        Config["gef.config<br/>GefSettings"]
        Session["gef.session<br/>GefSessionManager"]
        Binary["gef.binary<br/>FileFormat/Elf"]
        Libc["gef.libc<br/>GefLibcManager"]
    end
    
    subgraph "Global Registries"
        RegCmds["__registered_commands__"]
        RegFuncs["__registered_functions__"]
        RegArchs["__registered_architectures__"]
        RegFormats["__registered_file_formats__"]
    end
    
    subgraph "Command Instances"
        Cmd1["ContextCommand"]
        Cmd2["HeapCommand"]
        Cmd3["VmmapCommand"]
        CmdN["... 50+ commands"]
    end
    
    GDB --> GefSingleton
    GefSingleton --> Arch
    GefSingleton --> Memory
    GefSingleton --> Heap
    GefSingleton --> UI
    GefSingleton --> Config
    GefSingleton --> Session
    GefSingleton --> Binary
    GefSingleton --> Libc
    
    RegCmds -.instantiated to.-> Cmd1
    RegCmds -.instantiated to.-> Cmd2
    RegCmds -.instantiated to.-> Cmd3
    RegCmds -.instantiated to.-> CmdN
    
    Cmd1 --> GefSingleton
    Cmd2 --> GefSingleton
    Cmd3 --> GefSingleton
```

**Sources:** [gef.py:1-200]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant U as User
    participant GDB as GDB
    participant Main as __main__
    participant Gef as Gef()
    participant Evt as Event Handlers
    
    U->>GDB: source gef.py
    GDB->>Main: Execute module
    Main->>Main: Define classes with @register
    Main->>Main: Populate __registered_* globals
    Main->>Gef: gef = Gef()
    Gef->>Gef: gef.setup()
    Gef->>Gef: Initialize subsystems
    Gef->>Main: Instantiate commands
    Main->>Evt: Register event handlers
    Note over Evt: new_objfile_handler<br/>hook_stop_handler<br/>exit_handler
    Evt-->>GDB: Connect to gdb.events
    GDB-->>U: gef➤ prompt ready
```

**Sources:** [gef.py:108-181](), [gef.py:3687-3775]()

## Component Responsibilities

### Global Registries

GEF uses module-level sets and dictionaries to track registered components before instantiation:

| Registry | Type | Purpose |
|----------|------|---------|
| `__registered_commands__` | `set[Type[GenericCommand]]` | Command classes to instantiate |
| `__registered_functions__` | `set[Type[GenericFunction]]` | GDB convenience function classes |
| `__registered_architectures__` | `dict[Elf.Abi \| str, Type[Architecture]]` | Architecture implementations by ABI/name |
| `__registered_file_formats__` | `set[Type[FileFormat]]` | File format parsers (e.g., Elf) |

These registries are populated at module load time via the `@register` decorator and `__init_subclass__` hooks.

**Sources:** [gef.py:146-149](), [gef.py:4665-4684]()

### Decorator-Based Registration

```mermaid
graph LR
    ClassDef["@register<br/>class MyCommand(GenericCommand)"]
    Decorator["register() function"]
    Registry["__registered_commands__"]
    Instantiation["Gef.setup()"]
    Instance["MyCommand instance"]
    
    ClassDef -->|"decorator call"| Decorator
    Decorator -->|"add class"| Registry
    Registry -.->|"iterate at startup"| Instantiation
    Instantiation -->|"cls()"| Instance
```

The `@register` decorator performs validation and adds classes to the appropriate registry:

```python
def register(cls):
    if issubclass(cls, GenericCommand):
        __registered_commands__.add(cls)
    elif issubclass(cls, GenericFunction):
        __registered_functions__.add(cls)
```

**Sources:** [gef.py:4665-4684]()

### The Gef Singleton Structure

The `Gef` singleton object provides a unified interface to all subsystems through property accessors. Each subsystem is lazily initialized on first access:

```mermaid
classDiagram
    class Gef {
        +Architecture arch
        +GefMemoryManager memory
        +GefHeapManager heap
        +GefUiManager ui
        +GefSettings config
        +GefSessionManager session
        +FileFormat binary
        +GefLibcManager libc
        +setup()
        +reset_caches()
    }
    
    class Architecture {
        <<abstract>>
        +ptrsize: int
        +endianness: Endianness
        +register(name: str): int
        +is_call(insn: Instruction): bool
        +is_ret(insn: Instruction): bool
    }
    
    class GefMemoryManager {
        +maps: list~Section~
        +read(addr: int, length: int): bytes
        +write(addr: int, data: bytes)
    }
    
    class GefHeapManager {
        +main_arena: GlibcArena
        +malloc_alignment: int
        +find_main_arena_addr(): int
    }
    
    class GefSettings {
        +__getitem__(key: str): Any
        +__setitem__(key: str, value: GefSetting)
    }
    
    Gef --> Architecture
    Gef --> GefMemoryManager
    Gef --> GefHeapManager
    Gef --> GefSettings
```

**Sources:** The `Gef` class implementation is referenced throughout but the main class definition would be in the initialization section. See [gef.py:176-181]() for usage.

## Architecture Detection and Reset

Architecture detection occurs through multiple fallback mechanisms:

```mermaid
flowchart TD
    Start["reset_architecture(arch=None)"]
    
    ExplicitArch{"arch parameter<br/>provided?"}
    Start --> ExplicitArch
    
    ExplicitArch -->|Yes| LookupExplicit["arches[arch.lower()]()"]
    LookupExplicit --> SetArch1["gef.arch = instance<br/>gef.arch_reason = 'manually'"]
    SetArch1 --> Done
    
    ExplicitArch -->|No| ProcessRunning{"is_alive()?"}
    
    ProcessRunning -->|Yes| GetGdbArch["gdb_arch = gdb.selected_frame()<br/>.architecture().name()"]
    GetGdbArch --> CheckSupports["preciser_arch = find arch where<br/>supports_gdb_arch(gdb_arch)"]
    CheckSupports --> FoundPrecise{"Found?"}
    FoundPrecise -->|Yes| SetArch2["gef.arch = preciser_arch()<br/>gef.arch_reason = 'via GDB'"]
    SetArch2 --> Done
    
    FoundPrecise -->|No| CheckBinary
    ProcessRunning -->|No| CheckBinary
    
    CheckBinary{"gef.binary is Elf?"}
    CheckBinary -->|Yes| UseElf["gef.arch = arches[binary.e_machine]()<br/>gef.arch_reason = 'via ELF headers'"]
    UseElf --> Done
    
    CheckBinary -->|No| Warn["warn('Cannot guess architecture')"]
    Warn --> Done
    
    Done["Return"]
```

**Sources:** [gef.py:3839-3877]()

## Event Handler Integration

GEF integrates with GDB's event system to maintain state consistency:

```mermaid
graph TB
    subgraph "GDB Events"
        StopEvt["gdb.events.stop"]
        ContEvt["gdb.events.cont"]
        NewObjEvt["gdb.events.new_objfile"]
        ExitEvt["gdb.events.exited"]
        MemEvt["gdb.events.memory_changed"]
        RegEvt["gdb.events.register_changed"]
    end
    
    subgraph "GEF Event Handlers"
        StopHandler["hook_stop_handler()"]
        ContHandler["continue_handler()"]
        NewObjHandler["new_objfile_handler()"]
        ExitHandler["exit_handler()"]
        MemHandler["memchanged_handler()"]
        RegHandler["regchanged_handler()"]
    end
    
    subgraph "Actions"
        ResetCache["reset_all_caches()"]
        ShowContext["gdb.execute('context')"]
        LoadBinary["FileFormat.is_valid()<br/>instantiate binary"]
        ResetArch["reset_architecture()"]
        Cleanup["Close remote session<br/>Save breakpoints"]
    end
    
    StopEvt --> StopHandler
    ContEvt --> ContHandler
    NewObjEvt --> NewObjHandler
    ExitEvt --> ExitHandler
    MemEvt --> MemHandler
    RegEvt --> RegHandler
    
    StopHandler --> ResetCache
    StopHandler --> ShowContext
    
    NewObjHandler --> ResetCache
    NewObjHandler --> LoadBinary
    LoadBinary --> ResetArch
    
    ExitHandler --> ResetCache
    ExitHandler --> Cleanup
    
    MemHandler --> ResetCache
    RegHandler --> ResetCache
```

**Sources:** [gef.py:3687-3696](), [gef.py:3699-3731](), [gef.py:3734-3762](), [gef.py:3765-3774]()

### Cache Management

GEF implements aggressive caching with `@lru_cache()` decorators on expensive operations. The `reset_all_caches()` function invalidates all caches by iterating through module attributes and calling `cache_clear()` on any callable with that method:

```python
def reset_all_caches() -> None:
    for mod in dir(sys.modules["__main__"]):
        obj = getattr(sys.modules["__main__"], mod)
        if hasattr(obj, "cache_clear"):
            obj.cache_clear()
    gef.reset_caches()
```

**Sources:** [gef.py:154-164]()

## FileFormat and Binary Parsing

The binary parsing subsystem uses a polymorphic design with automatic format detection:

```mermaid
classDiagram
    class FileFormat {
        <<abstract>>
        +name: str
        +path: Path
        +entry_point: int
        +checksec: dict
        +sections: list
        +is_valid(path: Path)$ bool
        +__init_subclass__()
    }
    
    class Elf {
        +e_class: Elf.Class
        +e_machine: Elf.Abi
        +e_endianness: Endianness
        +e_entry: int
        +phdrs: list~Phdr~
        +shdrs: list~Shdr~
        +is_valid(path: Path)$ bool
        +checksec: dict
    }
    
    class Phdr {
        +p_type: Phdr.Type
        +p_flags: Phdr.Flags
        +p_offset: int
        +p_vaddr: int
        +p_filesz: int
    }
    
    class Shdr {
        +sh_name: int
        +sh_type: Shdr.Type
        +sh_flags: Shdr.Flags
        +sh_addr: int
        +sh_offset: int
        +name: str
    }
    
    FileFormat <|-- Elf
    Elf "1" --> "many" Phdr
    Elf "1" --> "many" Shdr
    
    FileFormat --> __registered_file_formats__
```

### Binary Loading Flow

When a new object file is loaded, GEF attempts to parse it:

```python
def new_objfile_handler(evt):
    reset_all_caches()
    path = evt.new_objfile.filename or progspace.filename
    target = pathlib.Path(path)
    
    # Find compatible parser
    FileFormatClasses = list(filter(
        lambda fmtcls: fmtcls.is_valid(target), 
        __registered_file_formats__
    ))
    GuessedClass = FileFormatClasses.pop() if len(FileFormatClasses) else Elf
    binary = GuessedClass(target)
    
    if not gef.binary:
        gef.binary = binary
        reset_architecture()
    else:
        gef.session.modules.append(binary)
```

**Sources:** [gef.py:3699-3731](), [gef.py:794-820](), [gef.py:822-1051]()

### ELF Structure Parsing

The `Elf` class parses ELF headers and structures directly:

| Offset | Field | ELF32 Size | ELF64 Size |
|--------|-------|------------|------------|
| 0x00 | `e_magic` | 4 bytes | 4 bytes |
| 0x04 | `e_class` | 1 byte | 1 byte |
| 0x05 | `e_endianness` | 1 byte | 1 byte |
| 0x10 | `e_type` | 2 bytes | 2 bytes |
| 0x12 | `e_machine` | 2 bytes | 2 bytes |
| 0x18 | `e_entry` | 4 bytes | 8 bytes |

**Sources:** [gef.py:894-950]()

## Permission and Section Management

GEF represents memory regions with the `Section` class and permissions with the `Permission` enum:

```mermaid
classDiagram
    class Permission {
        <<enumeration>>
        NONE = 0
        EXECUTE = 1
        WRITE = 2
        READ = 4
        ALL = 7
        +from_process_maps(perm_str: str)$ Permission
        +from_info_sections(*args: str)$ Permission
    }
    
    class Section {
        +page_start: int
        +page_end: int
        +offset: int
        +permission: Permission
        +inode: int
        +path: str
        +size: int
        +realpath: str
        +is_readable(): bool
        +is_writable(): bool
        +is_executable(): bool
    }
    
    class Address {
        +value: int
        +section: Section
        +info: Zone
        +valid: bool
        +is_in_text_segment(): bool
        +is_in_heap_segment(): bool
        +is_in_stack_segment(): bool
    }
    
    Section --> Permission
    Address --> Section
```

**Sources:** [gef.py:618-665](), [gef.py:668-771](), [gef.py:574-616]()

### Section Lookup

GEF provides multiple lookup functions for finding memory regions:

```mermaid
graph LR
    Addr["int address"]
    
    ProcLookup["process_lookup_address(addr)"]
    FileLookup["file_lookup_address(addr)"]
    Combined["lookup_address(addr)"]
    
    Addr --> ProcLookup
    Addr --> FileLookup
    Addr --> Combined
    
    ProcLookup -->|"iterate gef.memory.maps"| Section1["Section from /proc/pid/maps"]
    FileLookup -->|"iterate get_info_files()"| Zone1["Zone from 'info files'"]
    
    Combined --> ProcLookup
    Combined --> FileLookup
    Combined --> Address["Address(value, section, info)"]
```

**Sources:** [gef.py:3592-3607](), [gef.py:3652-3659](), [gef.py:3662-3671]()

## Instruction Representation

Instructions are represented as `Instruction` objects with architecture-agnostic properties:

```mermaid
classDiagram
    class Instruction {
        +address: int
        +location: str
        +mnemonic: str
        +operands: list~str~
        +opcodes: bytes
        +is_valid(): bool
        +size(): int
        +next(): Instruction
        +__format__(format_spec: str): str
    }
    
    class Architecture {
        <<abstract>>
        +is_call(insn: Instruction): bool
        +is_ret(insn: Instruction): bool
        +is_conditional_branch(insn: Instruction): bool
        +is_branch_taken(insn: Instruction): tuple
    }
    
    Architecture ..> Instruction : analyzes
```

Instructions are created via `gdb_disassemble()` which wraps GDB's disassembler:

```python
def gdb_disassemble(start_pc: int, **kwargs: int):
    frame = gdb.selected_frame()
    arch = frame.architecture()
    for insn in arch.disassemble(start_pc, **kwargs):
        address = insn["addr"]
        asm = insn["asm"].rstrip().split(None, 1)
        mnemo, operands = (asm[0], asm[1].split(",")) if len(asm) > 1 else (asm[0], [])
        opcodes = gef.memory.read(insn["addr"], insn["length"])
        yield Instruction(address, location, mnemo, operands, opcodes)
```

**Sources:** [gef.py:1242-1278](), [gef.py:2117-2146]()

## Helper Functions and Utilities

GEF provides numerous utility functions organized by category:

### Memory Operations

| Function | Purpose | Returns |
|----------|---------|---------|
| `dereference(addr)` | Read pointer value | `gdb.Value \| None` |
| `align_address(address)` | Mask to architecture width | `int` |
| `align_address_to_page(address)` | Align to page boundary | `int` |
| `parse_address(address)` | Parse string or expression | `int` |

**Sources:** [gef.py:4007-4025](), [gef.py:3936-3956]()

### Data Packing/Unpacking

Architecture-aware pack/unpack functions automatically use the current endianness:

```python
def p32(x: int, s: bool = False, e: Endianness | None = None) -> bytes:
    endian = e or gef.arch.endianness
    return struct.pack(f"{endian}I", x) if not s else struct.pack(f"{endian:s}i", x)
```

**Sources:** [gef.py:286-331]()

### Address Formatting

```mermaid
graph LR
    RawAddr["0x7ffff7a0d000"]
    FormatAddr["format_address(addr)"]
    FormatSpace["format_address_spaces(addr)"]
    
    RawAddr --> FormatAddr
    RawAddr --> FormatSpace
    
    FormatAddr -->|"64-bit"| F64["'0x00007ffff7a0d000'"]
    FormatAddr -->|"32-bit"| F32["'0xf7a0d000'"]
    
    FormatSpace -->|"left-justify"| FS1["'0x7ffff7a0d000  '"]
    FormatSpace -->|"right-justify"| FS2["'  0x7ffff7a0d000'"]
```

**Sources:** [gef.py:3918-3933]()

---

