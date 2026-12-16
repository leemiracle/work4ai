<!-- source: DeepWiki mcp.deepwiki.com · repo m4b/goblin · page 6 Mach-O Format Support · fetched 2026-11-16 -->

# Mach-O Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mach/mod.rs](src/mach/mod.rs)
- [src/mach/segment.rs](src/mach/segment.rs)

</details>



This document covers goblin's comprehensive support for parsing Mach-O (Mach Object) binaries, the native executable format for macOS, iOS, and other Apple platforms. Mach-O support includes both single-architecture binaries and fat (universal) binaries containing multiple architectures.

For detailed information about Mach-O headers and load commands, see [Mach-O Headers and Load Commands](#6.1). For symbol tables and dynamic linking specifics, see [Mach-O Symbols and Dynamic Linking](#6.2).

## Overview

Goblin provides zero-copy, endian-aware parsing of Mach-O binaries supporting both 32-bit and 64-bit architectures. The implementation handles fat binaries (multi-architecture containers), regular Mach-O binaries, and provides unified access to headers, load commands, segments, sections, symbols, and dynamic linking information.

The Mach-O parser integrates with goblin's unified binary detection system and supports feature-based compilation for different target environments, including `no_std` contexts.

## Main Parsing Interface

The primary entry point for Mach-O parsing is the `Mach::parse()` method, which automatically detects and handles both fat binaries and regular Mach-O binaries.

### Mach-O Parsing Flow

```mermaid
flowchart TD
    Input["Raw Binary Bytes"] --> MagicCheck["peek() Magic Detection"]
    
    MagicCheck --> FatMagic{{"FAT_MAGIC?"}}
    MagicCheck --> MachMagic{{"MH_MAGIC variants?"}}
    
    FatMagic -->|Yes| CreateFat["MultiArch::new()"]
    MachMagic -->|Yes| CreateBinary["MachO::parse()"]
    
    CreateFat --> MachFat["Mach::Fat(MultiArch)"]
    CreateBinary --> MachBinary["Mach::Binary(MachO)"]
    
    MachFat --> FatIteration["Fat Architecture Iteration"]
    MachBinary --> DirectAccess["Direct Binary Access"]
    
    FatIteration --> IndividualArch["SingleArch extraction"]
    IndividualArch --> ArchMacho["SingleArch::MachO"]
    IndividualArch --> ArchArchive["SingleArch::Archive"]
    
    subgraph "MachO Parsing Details"
        CreateBinary --> ParseHeader["parse_magic_and_ctx()"]
        ParseHeader --> LoadCommands["Load Command Parsing"]
        LoadCommands --> Segments["Segment Parsing"]
        LoadCommands --> Symbols["Symbol Table Parsing"]
        LoadCommands --> DynamicInfo["Dynamic Linking Info"]
    end
    
    subgraph "Fat Binary Processing"
        CreateFat --> FatHeader["FatHeader parsing"]
        FatHeader --> ArchHeaders["FatArch headers"]
        ArchHeaders --> ArchExtraction["Individual binary extraction"]
    end
```

Sources: [src/mach/mod.rs:536-565](), [src/mach/mod.rs:547-564](), [src/mach/fat.rs:38-59]()

### Core Data Structures

The Mach-O implementation uses several key data structures that mirror the binary format layout:

```mermaid
classDiagram
    class Mach {
        <<enumeration>>
        +Fat(MultiArch)
        +Binary(MachO)
        +parse(bytes) Mach
    }
    
    class MultiArch {
        -data: &[u8]
        -narches: usize
        +new(bytes) MultiArch
        +get(index) SingleArch
        +iter_arches() FatArchIterator
        +find_cputype(cputype) Option~FatArch~
    }
    
    class MachO {
        +header: Header
        +load_commands: Vec~LoadCommand~
        +segments: Segments
        +symbols: Option~Symbols~
        +libs: Vec~&str~
        +entry: u64
        +parse(bytes, offset) MachO
        +exports() Vec~Export~
        +imports() Vec~Import~
    }
    
    class SingleArch {
        <<enumeration>>
        +MachO(MachO)
        +Archive(Archive)
    }
    
    class Header {
        +magic: u32
        +cputype: u32
        +cpusubtype: u32
        +filetype: u32
        +ncmds: usize
        +flags: u32
    }
    
    class FatArch {
        +cputype: u32
        +cpusubtype: u32
        +offset: u32
        +size: u32
        +slice(bytes) &[u8]
    }
    
    Mach --> MultiArch : contains
    Mach --> MachO : contains
    MultiArch --> SingleArch : yields
    SingleArch --> MachO : contains
    MachO --> Header : has
    MultiArch --> FatArch : manages
```

Sources: [src/mach/mod.rs:56-84](), [src/mach/mod.rs:317-322](), [src/mach/mod.rs:525-532](), [src/mach/header.rs:234-248]()

## Fat Binary Support

Fat binaries are multi-architecture containers that can hold multiple Mach-O binaries or archives for different CPU architectures. The `MultiArch` struct provides iteration and architecture-specific extraction capabilities.

### Fat Binary Architecture

```mermaid
graph TB
    subgraph "Fat Binary Structure"
        FatHeader["FatHeader<br/>magic: FAT_MAGIC<br/>nfat_arch: u32"]
        FatArch1["FatArch[0]<br/>cputype: CPU_TYPE_X86_64<br/>offset, size, align"]
        FatArch2["FatArch[1]<br/>cputype: CPU_TYPE_ARM64<br/>offset, size, align"]
        FatArchN["FatArch[n-1]<br/>additional architectures"]
        
        Binary1["x86_64 Mach-O Binary<br/>or Archive"]
        Binary2["ARM64 Mach-O Binary<br/>or Archive"]
        BinaryN["Additional Binaries"]
    end
    
    FatHeader --> FatArch1
    FatHeader --> FatArch2  
    FatHeader --> FatArchN
    
    FatArch1 -.-> Binary1
    FatArch2 -.-> Binary2
    FatArchN -.-> BinaryN
    
    subgraph "MultiArch Operations"
        GetArch["get(index) -> SingleArch"]
        FindCpu["find_cputype(cpu) -> FatArch"]
        IterArch["into_iter() -> SingleArchIterator"]
    end
```

Sources: [src/mach/fat.rs:17-26](), [src/mach/fat.rs:61-75](), [src/mach/mod.rs:447-513]()

## Magic Number Detection and Context

The Mach-O parser uses magic number detection to determine binary type, architecture width, and endianness. The `parse_magic_and_ctx()` function creates appropriate parsing contexts.

| Magic Number | Constant | Description | Context |
|-------------|----------|-------------|---------|
| `0xfeedface` | `MH_MAGIC` | 32-bit Mach-O, native endian | Little container, native endian |
| `0xcefaedfe` | `MH_CIGAM` | 32-bit Mach-O, swapped endian | Little container, swapped endian |
| `0xfeedfacf` | `MH_MAGIC_64` | 64-bit Mach-O, native endian | Big container, native endian |
| `0xcffaedfe` | `MH_CIGAM_64` | 64-bit Mach-O, swapped endian | Big container, swapped endian |
| `0xcafebabe` | `FAT_MAGIC` | Fat binary header | Big endian processing |

Sources: [src/mach/header.rs:113-117](), [src/mach/mod.rs:32-53](), [src/mach/fat.rs:14-15]()

## Architecture and CPU Type Support

The Mach-O implementation supports extensive CPU type identification and architecture-specific processing through the constants module:

### Supported Architectures

```mermaid
graph LR
    subgraph "CPU Types"
        ARM["CPU_TYPE_ARM<br/>32-bit ARM"]
        ARM64["CPU_TYPE_ARM64<br/>64-bit ARM"]
        X86["CPU_TYPE_X86<br/>32-bit Intel"]
        X86_64["CPU_TYPE_X86_64<br/>64-bit Intel"]
        PPC["CPU_TYPE_POWERPC<br/>32-bit PowerPC"]
        PPC64["CPU_TYPE_POWERPC64<br/>64-bit PowerPC"]
    end
    
    subgraph "Subtype Examples"
        ARMV7["CPU_SUBTYPE_ARM_V7"]
        ARM64V8["CPU_SUBTYPE_ARM64_V8"]
        I386_ALL["CPU_SUBTYPE_I386_ALL"]
        X86_64_ALL["CPU_SUBTYPE_X86_64_ALL"]
    end
    
    ARM --> ARMV7
    ARM64 --> ARM64V8
    X86 --> I386_ALL
    X86_64 --> X86_64_ALL
    
    subgraph "Architecture Detection"
        GetArchName["get_arch_name_from_types()"]
        GetArchFlag["get_arch_from_flag()"]
    end
```

Sources: [src/mach/constants.rs:200-456](), [src/mach/header.rs:331-342]()

## Parsing Process and Load Commands

The `MachO::parse()` method implements a comprehensive parsing process that handles headers, load commands, and various binary sections:

### Load Command Processing Flow

```mermaid
flowchart TD
    StartParse["MachO::parse(bytes, offset)"] --> MagicCtx["parse_magic_and_ctx()"]
    MagicCtx --> HeaderParse["Header parsing"]
    HeaderParse --> ValidateHeader["Validate ncmds and sizeofcmds"]
    
    ValidateHeader --> LoadCmdLoop["Load Command Loop<br/>for i in 0..ncmds"]
    
    LoadCmdLoop --> ParseCmd["LoadCommand::parse()"]
    ParseCmd --> CmdVariant{"Command Type"}
    
    CmdVariant -->|"LC_SEGMENT*"| SegmentCmd["Segment Command<br/>segments.push()"]
    CmdVariant -->|"LC_SYMTAB"| SymtabCmd["Symbol Table<br/>symbols::Symbols::parse()"]
    CmdVariant -->|"LC_LOAD_DYLIB"| DylibCmd["Dynamic Library<br/>libs.push()"]
    CmdVariant -->|"LC_RPATH"| RpathCmd["Runtime Path<br/>rpaths.push()"]
    CmdVariant -->|"LC_DYLD_INFO*"| DyldInfoCmd["Dynamic Linker Info<br/>exports, imports setup"]
    CmdVariant -->|"LC_MAIN"| MainCmd["Entry Point<br/>main_entry_offset"]
    CmdVariant -->|"LC_UNIXTHREAD"| ThreadCmd["Thread Command<br/>unixthread_entry_address"]
    CmdVariant -->|Other| OtherCmd["Other Commands"]
    
    SegmentCmd --> CmdComplete
    SymtabCmd --> CmdComplete
    DylibCmd --> CmdComplete
    RpathCmd --> CmdComplete
    DyldInfoCmd --> CmdComplete
    MainCmd --> CmdComplete
    ThreadCmd --> CmdComplete
    OtherCmd --> CmdComplete
    
    CmdComplete --> MoreCmds{"More Commands?"}
    MoreCmds -->|Yes| LoadCmdLoop
    MoreCmds -->|No| EntryCalc["Calculate Entry Point"]
    
    EntryCalc --> BuildMacho["Construct MachO struct"]
```

Sources: [src/mach/mod.rs:160-314](), [src/mach/load_command.rs:192-271]()

## Feature Support and Compilation

Mach-O parsing supports feature-based compilation allowing selective inclusion of functionality:

| Feature | Dependencies | Description |
|---------|-------------|-------------|
| `mach32` | `alloc`, `endian_fd` | 32-bit Mach-O support |
| `mach64` | `alloc`, `endian_fd` | 64-bit Mach-O support |
| `endian_fd` | `alloc` | Foreign endianness support |
| `std` | - | Standard library features |
| `alloc` | - | Heap allocation support |

The implementation uses conditional compilation to enable different levels of functionality based on target environment requirements.

Sources: [src/mach/mod.rs:1-12](), [src/mach/header.rs:1-11]()

## Error Handling

The Mach-O parser implements comprehensive error handling for malformed binaries, with support for both strict and lossy parsing modes:

- **Strict Mode**: `parse()` - Fails on any parsing error
- **Lossy Mode**: `parse_lossy()` - Continues parsing despite some errors, useful for analyzing corrupted binaries

Error conditions include invalid magic numbers, buffer overruns, malformed load commands, and invalid section data.

Sources: [src/mach/mod.rs:149-157](), [src/mach/segment.rs:470-490]()

---

