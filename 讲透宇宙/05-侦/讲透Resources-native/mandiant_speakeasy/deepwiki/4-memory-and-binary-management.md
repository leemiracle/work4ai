<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/speakeasy · page 4 Memory and Binary Management · fetched 2026-11-16 -->

# Memory and Binary Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/emu_dll.py](examples/emu_dll.py)
- [examples/upx_unpack.py](examples/upx_unpack.py)
- [speakeasy/common.py](speakeasy/common.py)
- [speakeasy/engines/unicorn_eng.py](speakeasy/engines/unicorn_eng.py)
- [speakeasy/memmgr.py](speakeasy/memmgr.py)
- [speakeasy/windows/loaders.py](speakeasy/windows/loaders.py)
- [speakeasy/windows/objman.py](speakeasy/windows/objman.py)
- [tests/test_loaders.py](tests/test_loaders.py)
- [tests/test_module_system.py](tests/test_module_system.py)

</details>



This section provides an overview of how Speakeasy manages emulated memory and loads binary files into the emulation environment. It covers the memory abstraction layer, PE file parsing and manipulation, and the mechanisms used to prepare binaries for execution.

For detailed information about specific subsystems:
- Memory allocation and virtual address space management, see [Memory Management](#4.1)
- PE parsing internals and decoy PE generation, see [PE File Handling](#4.2)
- Kernel object memory management, see [Object Manager](#4.3)
- Process/Thread-specific memory structures (PEB/TEB), see [Process and Thread Management](#4.4)

## Architecture Overview

Speakeasy implements a multi-layered memory management system that sits between emulated code and the Unicorn Engine. The architecture separates memory abstraction (virtual address space, tagging, mapping) from the underlying CPU emulation engine.

### Memory Management Layers

The `MemoryManager` class provides the high-level API for memory operations, while the `EmuEngine` (wrapping Unicorn) handles the low-level hardware-assisted emulation.

```mermaid
graph TB
    subgraph "Emulation Layer"
        BinEmu["BinaryEmulator<br/>(binemu.py)"]
        WinEmu["WindowsEmulator"]
        W32["Win32Emulator"]
    end
    
    subgraph "Memory Abstraction"
        MemMgr["MemoryManager<br/>(memmgr.py)"]
        MemMapObj["MemMap Objects<br/>Tagged Regions"]
        Reserves["Reserved Memory<br/>mem_reserves[]"]
    end
    
    subgraph "Emulation Engine"
        UnicEng["EmuEngine<br/>(engines/unicorn_eng.py)"]
        UnicMem["mem_map()<br/>mem_read()<br/>mem_write()"]
    end
    
    BinEmu -->|inherits| MemMgr
    WinEmu -->|inherits| BinEmu
    W32 -->|inherits| WinEmu
    
    MemMgr -->|manages| MemMapObj
    MemMgr -->|tracks| Reserves
    MemMgr -->|delegates to| UnicEng
    
    UnicEng -->|provides| UnicMem
    
    MemMapObj -->|describes| UnicMem
```

**Sources:** [speakeasy/memmgr.py:54-78](), [speakeasy/engines/unicorn_eng.py:57-65]()

### Key Components

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `MemoryManager` | [speakeasy/memmgr.py:54-78]() | Virtual address space management, allocation, tagging |
| `MemMap` | [speakeasy/memmgr.py:15-52]() | Metadata for memory regions (base, size, tag, protections) |
| `EmuEngine` | [speakeasy/engines/unicorn_eng.py:57-202]() | Low-level wrapper for Unicorn memory and register access |
| `PeLoader` | [speakeasy/windows/loaders.py:170-242]() | Orchestrates PE parsing and `LoadedImage` creation |
| `RuntimeModule` | [speakeasy/windows/loaders.py:109-168]() | Represents a loaded module within the emulated environment |

**Sources:** [speakeasy/memmgr.py:15-78](), [speakeasy/engines/unicorn_eng.py:57-202](), [speakeasy/windows/loaders.py:109-242]()

## Binary Loading Pipeline

When a PE file is loaded into the emulator, it is processed by the `PeLoader` which uses `_PeParser` to map sections and extract metadata.

```mermaid
graph LR
    subgraph "Input"
        PEFile["PE File<br/>(disk/memory)"]
    end
    
    subgraph "Parsing Stage"
        PeLoader["PeLoader<br/>(loaders.py)"]
        PEParse["_PeParser<br/>(common.py)"]
        MapImage["get_memory_mapped_image()"]
    end
    
    subgraph "Image Model"
        LImage["LoadedImage<br/>(Data Class)"]
        RModule["RuntimeModule<br/>(Live Object)"]
    end
    
    subgraph "Loading Stage"
        MemMap["mem_map()<br/>Map sections"]
        WriteImg["mem_write()<br/>Write image"]
        TagMem["MemMap.tag<br/>'emu.module.NAME'"]
    end
    
    PEFile --> PeLoader
    PeLoader --> PEParse
    PEParse --> MapImage
    MapImage --> LImage
    LImage --> RModule
    RModule --> MemMap
    MemMap --> WriteImg
    WriteImg --> TagMem
```

**Sources:** [speakeasy/windows/loaders.py:185-201](), [speakeasy/windows/loaders.py:84-103]()

### Import and Export Handling

The loader extracts import and export information to facilitate API hooking and dynamic resolution (e.g., `GetProcAddress`).

- **Imports**: Captured as `ImportEntry` objects containing IAT addresses and DLL/function names [speakeasy/windows/loaders.py:69-73]().
- **Exports**: Captured as `ExportEntry` objects including the address and execution mode [speakeasy/windows/loaders.py:75-81]().

**Sources:** [speakeasy/windows/loaders.py:69-81](), [speakeasy/windows/loaders.py:203-232]()

## Memory Mapping System

The `MemoryManager` class maintains metadata about all mapped memory regions through `MemMap` objects. Each allocation is tagged with a descriptive string that aids debugging and profiling.

### MemMap Object Structure

```mermaid
graph LR
    subgraph "MemMap Instance"
        Base["base: int<br/>Base address"]
        Size["size: int<br/>Region size"]
        Tag["tag: str<br/>'emu.stack.0x...'"]
        Prot["prot: int<br/>RWX permissions"]
        BlockBase["block_base: int<br/>Allocation unit"]
        Free["free: bool<br/>Free status"]
    end
    
    Base --> Tag
    Size --> Tag
```

**Sources:** [speakeasy/memmgr.py:15-52]()

### Allocation Strategy

The `MemoryManager` implements block-based allocation to optimize small allocations. Instead of mapping each small allocation individually (which requires page-alignment in Unicorn), it batches them into larger blocks.

- **Small Allocations**: If `size < page_size`, memory is carved out of the current `block_base` [speakeasy/memmgr.py:96-115]().
- **Large Allocations**: Directly mapped using `emu_eng.mem_map` [speakeasy/memmgr.py:117-127]().

**Sources:** [speakeasy/memmgr.py:89-128]()

## Kernel Object Management

Kernel objects (Drivers, Devices, Files) are managed by the `Object Manager`. These objects are often backed by emulated memory structures to satisfy malware that inspects opaque kernel headers.

### KernelObject Base Class

The `KernelObject` class provides the foundation for all managed objects, handling handle and ID allocation.

| Field | Description |
|-------|-------------|
| `handle` | Unique identifier used by Win32/Kernel APIs [speakeasy/windows/objman.py:122-126]() |
| `id` | Internal object ID [speakeasy/windows/objman.py:89-90]() |
| `address` | Base address of the object in emulated memory [speakeasy/windows/objman.py:83]() |
| `ref_cnt` | Reference count for lifecycle management [speakeasy/windows/objman.py:86]() |

**Sources:** [speakeasy/windows/objman.py:73-127]()

## Process and Thread Structures

Speakeasy maintains the complex linked lists and structures required by the Windows loader, such as the Process Environment Block (PEB) and Thread Environment Block (TEB).

### Loader Data Tables

When a driver or DLL is loaded, it is added to the `LdrDataTableEntry` linked list, which is frequently traversed by malware looking for loaded modules.

```mermaid
graph LR
    subgraph "LdrDataTableEntry"
        InLoad["InLoadOrderLinks"]
        InMem["InMemoryOrderLinks"]
        Base["DllBase"]
        EP["EntryPoint"]
    end
    
    InLoad -->|"Flink"| NextEntry
    InMem -->|"Flink"| NextEntry
```

**Sources:** [speakeasy/windows/objman.py:171-222]()

For details on how these structures are initialized during process startup, see [Process and Thread Management](#4.4).

---

