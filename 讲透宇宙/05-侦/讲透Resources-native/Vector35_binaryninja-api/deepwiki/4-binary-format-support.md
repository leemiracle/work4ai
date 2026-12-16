<!-- source: DeepWiki mcp.deepwiki.com · repo Vector35/binaryninja-api · page 4 Binary Format Support · fetched 2026-11-16 -->

# Binary Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/mappedview.py](python/examples/mappedview.py)
- [view/elf/elfview.cpp](view/elf/elfview.cpp)
- [view/elf/elfview.h](view/elf/elfview.h)
- [view/kernelcache/core/KernelCacheView.h](view/kernelcache/core/KernelCacheView.h)
- [view/macho/chained_fixups.cpp](view/macho/chained_fixups.cpp)
- [view/macho/chained_fixups.h](view/macho/chained_fixups.h)
- [view/macho/machoview.cpp](view/macho/machoview.cpp)
- [view/macho/machoview.h](view/macho/machoview.h)
- [view/md1rom/md1rom.cpp](view/md1rom/md1rom.cpp)
- [view/pe/coffview.cpp](view/pe/coffview.cpp)
- [view/pe/coffview.h](view/pe/coffview.h)
- [view/pe/peview.cpp](view/pe/peview.cpp)
- [view/pe/teview.cpp](view/pe/teview.cpp)
- [view/pe/teview.h](view/pe/teview.h)
- [view/sharedcache/api/python/sharedcache.py](view/sharedcache/api/python/sharedcache.py)
- [view/sharedcache/api/python/sharedcache_enums.py](view/sharedcache/api/python/sharedcache_enums.py)
- [view/sharedcache/api/sharedcache.cpp](view/sharedcache/api/sharedcache.cpp)
- [view/sharedcache/api/sharedcacheapi.h](view/sharedcache/api/sharedcacheapi.h)
- [view/sharedcache/api/sharedcachecore.h](view/sharedcache/api/sharedcachecore.h)
- [view/sharedcache/core/MachO.cpp](view/sharedcache/core/MachO.cpp)
- [view/sharedcache/core/MachO.h](view/sharedcache/core/MachO.h)
- [view/sharedcache/core/MachOProcessor.cpp](view/sharedcache/core/MachOProcessor.cpp)
- [view/sharedcache/core/MachOProcessor.h](view/sharedcache/core/MachOProcessor.h)
- [view/sharedcache/core/SharedCache.cpp](view/sharedcache/core/SharedCache.cpp)
- [view/sharedcache/core/SharedCache.h](view/sharedcache/core/SharedCache.h)
- [view/sharedcache/core/SharedCacheController.cpp](view/sharedcache/core/SharedCacheController.cpp)
- [view/sharedcache/core/SharedCacheController.h](view/sharedcache/core/SharedCacheController.h)
- [view/sharedcache/core/SharedCacheView.cpp](view/sharedcache/core/SharedCacheView.cpp)
- [view/sharedcache/core/SharedCacheView.h](view/sharedcache/core/SharedCacheView.h)
- [view/sharedcache/core/ffi.cpp](view/sharedcache/core/ffi.cpp)
- [view/sharedcache/workflow/SharedCacheWorkflow.cpp](view/sharedcache/workflow/SharedCacheWorkflow.cpp)
- [view/sharedcache/workflow/SharedCacheWorkflow.h](view/sharedcache/workflow/SharedCacheWorkflow.h)

</details>



This document covers Binary Ninja's binary format loader system, which provides the foundation for parsing and loading executable files. The system uses a factory pattern to detect file formats, create appropriate `BinaryView` instances, and populate memory segments, sections, and symbols. Built-in loaders support common formats (Mach-O, ELF, PE, COFF, TE) and specialized subsystems handle advanced features like Apple's shared cache and Objective-C metadata extraction.

For information about the `BinaryView` data model and memory access patterns, see [BinaryView and Data Model](#2.1). For details on the plugin system that enables custom loaders, see [Plugin Architecture](#6.1).

## BinaryViewType Factory Pattern

Binary Ninja uses the `BinaryViewType` class as a factory for creating format-specific `BinaryView` instances. Each loader registers a `BinaryViewType` subclass that implements format detection, parsing, and initialization.

### Registration and Detection Flow

Title: Binary Format Detection and View Initialization
```mermaid
graph TB
    FileOpen["File Open Request"]
    RawView["Raw BinaryView Created"]
    
    subgraph "Format Detection"
        DetectLoop["Iterate Registered BinaryViewTypes<br/>(Priority Order)"]
        IsValid["BinaryViewType::IsTypeValidForData()"]
        CheckMagic["Check Magic Bytes<br/>Validate Headers"]
    end
    
    subgraph "View Creation"
        GetSettings["GetLoadSettingsForData()"]
        UserOptions["User Provides Load Options<br/>(Optional)"]
        Parse["Parse()"]
        Create["Create()"]
        Init["BinaryView::Init()"]
    end
    
    subgraph "Result"
        FinalView["Typed BinaryView<br/>(ELF/PE/Mach-O)"]
        Analysis["Analysis Pipeline Begins"]
    end
    
    FileOpen --> RawView
    RawView --> DetectLoop
    DetectLoop --> IsValid
    IsValid --> CheckMagic
    CheckMagic -->|"Valid"| GetSettings
    CheckMagic -->|"Invalid"| DetectLoop
    
    GetSettings --> UserOptions
    UserOptions --> Parse
    Parse -->|"parseOnly=true"| Create
    Create --> Init
    Init --> FinalView
    FinalView --> Analysis
```

**Format Detection Process**: Binary Ninja iterates through registered `BinaryViewType` instances in priority order, calling `IsTypeValidForData()` on each until a valid loader is found. The loader then creates a `BinaryView` instance which initializes memory layout, segments, and sections.

Sources: [view/macho/machoview.cpp:25-26](), [view/elf/elfview.cpp:15-22](), [view/pe/peview.cpp:22-71](), [view/sharedcache/core/SharedCacheView.cpp:172-186]()

### BinaryViewType Implementation Pattern

Each format loader follows a consistent implementation pattern:

| Method | Purpose | When Called |
|--------|---------|-------------|
| `IsTypeValidForData()` | Validate file format by checking magic bytes and headers | During format detection |
| `GetLoadSettingsForData()` | Generate customizable load settings (image base, platform, etc.) | Before creating view with options |
| `Parse()` | Create lightweight view for header extraction (parseOnly=true) | When generating default load settings |
| `Create()` | Create full view and call `Init()` for complete initialization | After format detection and settings |

**Key Classes and Methods**:
- `MachoViewType` - [view/macho/machoview.cpp:25]()
- `ElfViewType` - [view/elf/elfview.cpp:15]()
- `PEViewType` - [view/pe/peview.cpp:22]()
- `TEViewType` - [view/pe/teview.cpp:12]()
- `SharedCacheViewType` - [view/sharedcache/core/SharedCacheView.cpp:45]()

For details, see [Binary View Types](#4.1).

Sources: [view/elf/elfview.cpp:18-54](), [view/pe/teview.cpp:14-19](), [view/sharedcache/core/SharedCacheView.cpp:45-55]()

## Format Loaders

Binary Ninja includes robust parsers for major executable formats. These loaders are responsible for mapping file contents to virtual memory and populating the analysis engine with symbols and relocations.

### Supported Formats
- **ELF**: Supports 32/64-bit, multiple architectures, and complex relocation types (REL/RELA). [view/elf/elfview.cpp:57-144]()
- **Mach-O**: Handles Fat/Universal binaries, modern load commands, and chained fixups. [view/macho/machoview.cpp:1-200]()
- **PE/COFF**: Supports Rich headers, resource directories, and various import/export schemes. [view/pe/peview.cpp:1-221]()
- **TE**: Support for EFI Terse Executables. [view/pe/teview.cpp:1-144]()

For details, see [Format Loaders](#4.2).

Sources: [view/elf/elfview.cpp:57-144](), [view/pe/teview.cpp:1-144](), [view/pe/peview.cpp:1-221]()

## Shared Cache System

Apple's dyld shared cache (DSC) is a specialized format that consolidates hundreds of system dylibs into massive multi-gigabyte files. Binary Ninja provides a high-performance triage and analysis system for these files.

### DSC Architecture Components

Title: Shared Cache Virtual Memory and Controller Model
```mermaid
graph TD
    subgraph "DSC Physical Files"
        Primary["Primary Cache File"]
        Secondary["Secondary/Sub-caches"]
        Symbols["Symbol Cache (.symbols)"]
    end

    subgraph "Core Entity Space"
        SC["SharedCache Class"]
        SCV["SharedCacheView"]
        SCC["SharedCacheController"]
        VM["VirtualMemory Class"]
    end

    Primary --> SC
    Secondary --> SC
    Symbols --> SC
    
    SC --> VM
    VM -->|"Maps file offsets to VA"| SC
    
    SCV --> SCC
    SCC -->|"Manages"| SC
    SCC -->|"Applies Images to"| BinaryView["Target BinaryView"]
```

**Workflow and UI**: The system uses a specialized workflow to identify stubs and resolve calls across image boundaries within the cache. [view/sharedcache/workflow/SharedCacheWorkflow.cpp:115-154]()

For details, see [Shared Cache System](#4.3).

Sources: [view/sharedcache/core/SharedCache.cpp:163-175](), [view/sharedcache/core/SharedCacheController.cpp:57-98](), [view/sharedcache/core/SharedCacheView.cpp:188-196]()

## Relocation and Fixup Processing

Relocations patch addresses in binaries to account for loading at different base addresses or linking with external symbols.

### Chained Fixups
Modern Apple binaries use `LC_DYLD_CHAINED_FIXUPS`. Binary Ninja implements a `ChainedFixupProcessor` to walk these chains and resolve pointers, supporting formats like `DYLD_CHAINED_PTR_ARM64E`. [view/macho/machoview.cpp:92]()

### Relocation Types
- **ELF**: Handles `SHT_REL` and `SHT_RELA` entries. [view/elf/elfview.cpp:79-81]()
- **PE**: Processes base relocation tables for address rebasing. [view/pe/peview.cpp:23]()
- **Mach-O**: Supports traditional `LC_DYLD_INFO` and modern chained fixups. [view/macho/machoview.cpp:73-74]()

For details, see [Relocation and Fixup Processing](#4.4).

Sources: [view/macho/machoview.cpp:35-100](), [view/elf/elfview.cpp:79-81](), [view/macho/chained_fixups.cpp:1-100]()

---

