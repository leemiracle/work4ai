<!-- source: DeepWiki mcp.deepwiki.com · repo ziglang/zig · extra page Debug Information in Linking · fetched 2026-11-17 -->

# Debug Information in Linking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/debug.zig](lib/std/debug.zig)
- [lib/std/debug/Coverage.zig](lib/std/debug/Coverage.zig)
- [lib/std/debug/Dwarf.zig](lib/std/debug/Dwarf.zig)
- [lib/std/debug/Dwarf/SelfUnwinder.zig](lib/std/debug/Dwarf/SelfUnwinder.zig)
- [lib/std/debug/Dwarf/Unwind.zig](lib/std/debug/Dwarf/Unwind.zig)
- [lib/std/debug/Dwarf/Unwind/VirtualMachine.zig](lib/std/debug/Dwarf/Unwind/VirtualMachine.zig)
- [lib/std/debug/Dwarf/expression.zig](lib/std/debug/Dwarf/expression.zig)
- [lib/std/debug/ElfFile.zig](lib/std/debug/ElfFile.zig)
- [lib/std/debug/Info.zig](lib/std/debug/Info.zig)
- [lib/std/debug/SelfInfo/Elf.zig](lib/std/debug/SelfInfo/Elf.zig)
- [lib/std/debug/SelfInfo/MachO.zig](lib/std/debug/SelfInfo/MachO.zig)
- [lib/std/debug/SelfInfo/Windows.zig](lib/std/debug/SelfInfo/Windows.zig)
- [lib/std/debug/cpu_context.zig](lib/std/debug/cpu_context.zig)
- [lib/std/dwarf.zig](lib/std/dwarf.zig)
- [lib/std/dwarf/EH.zig](lib/std/dwarf/EH.zig)
- [src/Compilation.zig](src/Compilation.zig)
- [src/crash_report.zig](src/crash_report.zig)
- [src/link.zig](src/link.zig)
- [src/link/Coff.zig](src/link/Coff.zig)
- [src/link/Dwarf.zig](src/link/Dwarf.zig)
- [src/link/Elf.zig](src/link/Elf.zig)
- [src/link/Elf/Archive.zig](src/link/Elf/Archive.zig)
- [src/link/Elf/Atom.zig](src/link/Elf/Atom.zig)
- [src/link/Elf/LinkerDefined.zig](src/link/Elf/LinkerDefined.zig)
- [src/link/Elf/Object.zig](src/link/Elf/Object.zig)
- [src/link/Elf/SharedObject.zig](src/link/Elf/SharedObject.zig)
- [src/link/Elf/Symbol.zig](src/link/Elf/Symbol.zig)
- [src/link/Elf/ZigObject.zig](src/link/Elf/ZigObject.zig)
- [src/link/Elf/eh_frame.zig](src/link/Elf/eh_frame.zig)
- [src/link/Elf/file.zig](src/link/Elf/file.zig)
- [src/link/Elf/relocatable.zig](src/link/Elf/relocatable.zig)
- [src/link/Elf/synthetic_sections.zig](src/link/Elf/synthetic_sections.zig)
- [src/link/MachO.zig](src/link/MachO.zig)
- [src/link/Wasm.zig](src/link/Wasm.zig)
- [src/main.zig](src/main.zig)
- [tools/dump-cov.zig](tools/dump-cov.zig)

</details>



This page describes how debug information, primarily in the DWARF format, is generated and emitted during the linking phase of the Zig compiler. This covers the integration of debug data into output binaries across different object file formats.

For information about parsing and using debug information at runtime for stack traces and debugging, see page [4.9](#4.9). For general information about the linking phase, see page [2.7](#2.7).

## Overview

The Zig linker generates debug information to enable debuggers and profilers to map machine code back to source code. The primary mechanism is DWARF (Debugging With Attributed Record Formats), which is supported across ELF, Mach-O, and WebAssembly output formats. Windows COFF/PE files use a different approach with PDB files.

Debug information generation occurs in two main phases:
1. **During compilation**: Backend code generators populate debug info structures
2. **During linking**: The linker consolidates, relocates, and emits debug sections into the final binary

Sources: [src/link/Dwarf.zig:1-50]()

## Debug Information Architecture

```mermaid
graph TB
    subgraph "Link Layer"
        LinkFile["link.File<br/>(base linker)"]
        Dwarf["link/Dwarf.zig<br/>DWARF Generator"]
    end
    
    subgraph "Format-Specific Linkers"
        ElfLinker["link/Elf.zig"]
        MachOLinker["link/MachO.zig"]
        WasmLinker["link/Wasm.zig"]
        CoffLinker["link/Coff.zig"]
    end
    
    subgraph "Debug Sections"
        DebugInfo[".debug_info<br/>Compilation Units & DIEs"]
        DebugAbbrev[".debug_abbrev<br/>Abbreviation Tables"]
        DebugLine[".debug_line<br/>Line Number Program"]
        DebugStr[".debug_str<br/>String Table"]
        DebugFrame[".debug_frame / .eh_frame<br/>Call Frame Info"]
        DebugRnglists[".debug_rnglists<br/>Address Ranges"]
        DebugLoclists[".debug_loclists<br/>Location Lists"]
    end
    
    subgraph "Tracked Entities"
        ModInfo["ModInfo<br/>Per-Module State"]
        NavTracking["navs map<br/>Nav → Entry.Index"]
        TypeTracking["types map<br/>Type → Entry.Index"]
        ValueTracking["values/uavs maps"]
    end
    
    LinkFile --> Dwarf
    
    ElfLinker -.creates.-> Dwarf
    MachOLinker -.creates.-> Dwarf
    WasmLinker -.creates.-> Dwarf
    
    Dwarf --> DebugInfo
    Dwarf --> DebugAbbrev
    Dwarf --> DebugLine
    Dwarf --> DebugStr
    Dwarf --> DebugFrame
    Dwarf --> DebugRnglists
    Dwarf --> DebugLoclists
    
    Dwarf --> ModInfo
    Dwarf --> NavTracking
    Dwarf --> TypeTracking
    Dwarf --> ValueTracking
```

Sources: [src/link/Dwarf.zig:1-60](), [src/link.zig:1-30]()

### The Dwarf Structure

The `Dwarf` struct in [src/link/Dwarf.zig]() serves as the central coordinator for debug information generation. It maintains:

| Field | Type | Purpose |
|-------|------|---------|
| `gpa` | `Allocator` | General purpose allocator |
| `bin_file` | `*link.File` | Reference to parent linker |
| `format` | `DW.Format` | DWARF format (32-bit or 64-bit) |
| `endian` | `std.builtin.Endian` | Target endianness |
| `address_size` | `AddressSize` | Target pointer size |
| `mods` | `AutoArrayHashMap` | Per-module debug information |
| `types` | `AutoArrayHashMap` | Type → DWARF entry mapping |
| `values` | `AutoArrayHashMap` | Value → DWARF entry mapping |
| `navs` | `AutoArrayHashMap` | Nav → DWARF entry mapping |
| `decls` | `AutoArrayHashMap` | Decl → DWARF entry mapping |

Sources: [src/link/Dwarf.zig:1-21]()

### Debug Section Organization

```mermaid
graph LR
    subgraph "Section Structure"
        Section["Section"]
        Units["ArrayList(Unit)"]
        Unit["Unit<br/>header_len, off, len"]
        Entries["ArrayList(Entry)"]
        Entry["Entry<br/>off, len"]
    end
    
    Section --> Units
    Units --> Unit
    Unit --> Entries
    Entries --> Entry
    
    subgraph "Concrete Sections"
        DebugAbbrev["DebugAbbrev<br/>section: Section"]
        DebugInfo["DebugInfo<br/>section: Section"]
        DebugLine["DebugLine<br/>section: Section<br/>header: Header"]
        StringSection["StringSection<br/>contents: ArrayList(u8)<br/>section: Section"]
    end
```

Each debug section is represented by a specialized structure that wraps a common `Section` type. The `Section` type manages units and entries hierarchically:

- **Section**: Top-level container with file offset tracking
- **Unit**: Represents a compilation unit or other logical grouping
- **Entry**: Individual debug information entry (DIE in DWARF terminology)

Sources: [src/link/Dwarf.zig:61-230]()

## Object Format Specific Handling

### ELF Debug Sections

In ELF output, debug sections are standard sections in the ELF file. The `ZigObject` maintains section indexes and dirty flags:

```mermaid
graph TB
    subgraph "ZigObject Debug State"
        DebugInfoIndex["debug_info_index: ?Symbol.Index"]
        DebugAbbrevIndex["debug_abbrev_index: ?Symbol.Index"]
        DebugStrIndex["debug_str_index: ?Symbol.Index"]
        DebugLineIndex["debug_line_index: ?Symbol.Index"]
        DebugArangesIndex["debug_aranges_index: ?Symbol.Index"]
        DebugLoclistsIndex["debug_loclists_index: ?Symbol.Index"]
        DebugRnglistsIndex["debug_rnglists_index: ?Symbol.Index"]
        
        DirtyFlags["debug_*_section_dirty: bool<br/>Track sections needing update"]
    end
    
    subgraph "Section Allocation"
        AddSection["elf_file.addSection()"]
        AddSymbol["addSectionSymbolWithAtom()"]
        AtomAllocation["Atom creation with alignment"]
    end
    
    DebugInfoIndex --> AddSection
    AddSection --> AddSymbol
    AddSymbol --> AtomAllocation
    
    DirtyFlags -.triggers.-> SectionUpdate["Section content update"]
```

The initialization process for ELF debug sections:

1. Each debug section gets a symbol index in the symbol table
2. An `Atom` is created to represent the section's content
3. The atom is assigned to the appropriate output section
4. Dirty flags track which sections need regeneration

Sources: [src/link/Elf/ZigObject.zig:99-157](), [src/link/Elf/ZigObject.zig:43-69]()

### Mach-O dSYM Bundles

Mach-O uses a fundamentally different approach via **dSYM bundles** - separate debug symbol files:

```mermaid
graph TB
    subgraph "Mach-O Binary"
        MainBinary["Executable/Library"]
        UUID["LC_UUID<br/>Unique identifier"]
    end
    
    subgraph "dSYM Bundle Structure"
        Bundle["MyApp.dSYM/"]
        Contents["Contents/"]
        Resources["Resources/"]
        DWARF["DWARF/"]
        DebugBinary["MyApp<br/>(debug-only binary)"]
    end
    
    subgraph "DebugSymbols Implementation"
        DebugSymbolsStruct["MachO/DebugSymbols.zig"]
        DwarfInstance["dwarf: Dwarf"]
        LinkeditData["__LINKEDIT debug data"]
    end
    
    MainBinary --> UUID
    UUID -.matches.-> DebugBinary
    
    Bundle --> Contents
    Contents --> Resources
    Resources --> DWARF
    DWARF --> DebugBinary
    
    DebugSymbolsStruct --> DwarfInstance
    DebugSymbolsStruct --> LinkeditData
    DebugBinary -.contains.-> LinkeditData
```

The `d_sym` field in `MachO` is populated when debug information is enabled. It creates a separate Mach-O file containing only debug sections:

- Located at `MyApp.dSYM/Contents/Resources/DWARF/MyApp`
- Contains full DWARF sections
- Matched to the main binary via UUID
- Allows stripping the main binary while preserving debug info separately

Sources: [src/link/MachO.zig:9-10](), [src/link/MachO/DebugSymbols.zig:1-50]()

### COFF/Windows Debug Information

COFF files on Windows use PDB (Program Database) files instead of DWARF. The linking infrastructure for this is not currently documented in the provided sources as the focus is on DWARF-based systems.

Sources: [src/link/Coff.zig:1-50]()

### WebAssembly Debug Sections

WebAssembly supports DWARF debug sections as custom sections in the Wasm binary:

```mermaid
graph LR
    subgraph "Wasm Module"
        CodeSection["Code Section<br/>Function bodies"]
        CustomSections["Custom Sections"]
    end
    
    subgraph "DWARF Custom Sections"
        DebugInfoCustom[".debug_info"]
        DebugAbbrevCustom[".debug_abbrev"]
        DebugLineCustom[".debug_line"]
    end
    
    CodeSection -.references.-> DebugInfoCustom
    CustomSections --> DebugInfoCustom
    CustomSections --> DebugAbbrevCustom
    CustomSections --> DebugLineCustom
```

Wasm debug sections follow the DWARF standard but are embedded as custom sections with the section name as the custom section name.

Sources: [src/link/Wasm.zig:195]()

## Debug Section Types and Their Roles

### Core DWARF Sections

| Section | Purpose | Key Structures |
|---------|---------|----------------|
| `.debug_info` | Compilation units and Debug Information Entries (DIEs) | `DebugInfo.section`, compile unit headers, DIE tree |
| `.debug_abbrev` | Abbreviation tables that define DIE formats | `DebugAbbrev.section`, abbreviation codes |
| `.debug_str` | Null-terminated string table | `StringSection.contents`, offset-based lookup |
| `.debug_line` | Line number program for PC-to-source mapping | `DebugLine.section`, line number state machine |
| `.debug_line_str` | String table for line info | `StringSection.contents` |
| `.debug_frame` | Call frame information for unwinding | `DebugFrame.section`, CFA instructions |
| `.debug_loclists` | Location lists for variable tracking | `DebugLocLists.section` |
| `.debug_rnglists` | Address range lists | `DebugRngLists.section` |
| `.debug_aranges` | Fast lookup of compilation units by address | `DebugAranges.section` |

Sources: [src/link/Dwarf.zig:61-230]()

### Section Interdependencies

```mermaid
graph TD
    DebugInfo[".debug_info"]
    DebugAbbrev[".debug_abbrev"]
    DebugStr[".debug_str"]
    DebugLine[".debug_line"]
    DebugLineStr[".debug_line_str"]
    DebugLoclists[".debug_loclists"]
    DebugRnglists[".debug_rnglists"]
    DebugAranges[".debug_aranges"]
    
    DebugInfo -->|"references abbrev codes"| DebugAbbrev
    DebugInfo -->|"string offsets"| DebugStr
    DebugInfo -->|"stmt_list offset"| DebugLine
    DebugInfo -->|"loclist offsets"| DebugLoclists
    DebugInfo -->|"rnglist offsets"| DebugRnglists
    
    DebugLine -->|"string offsets"| DebugLineStr
    
    DebugAranges -->|"cu_offset"| DebugInfo
```

Sources: [src/link/Dwarf.zig:1-230]()

## Debug Information Generation Flow

```mermaid
graph TB
    subgraph "Compilation Phase"
        CodeGen["Backend Codegen"]
        UpdateNav["updateNav()<br/>updateExports()"]
        DwarfUpdate["dwarf.update*()"]
    end
    
    subgraph "Linking Phase"
        PreLink["prelink()"]
        Flush["flush()"]
        WriteDebug["Write debug sections"]
    end
    
    subgraph "Dwarf State Updates"
        TrackNav["Track nav in navs map"]
        TrackType["Track type in types map"]
        AllocEntry["Allocate Entry.Index"]
        WriteEntry["Write DIE content"]
    end
    
    subgraph "Section Writing"
        CalcOffsets["Calculate section offsets"]
        PerformRelocs["Perform relocations"]
        WriteToFile["Write to output file"]
    end
    
    CodeGen --> UpdateNav
    UpdateNav --> DwarfUpdate
    DwarfUpdate --> TrackNav
    DwarfUpdate --> TrackType
    TrackNav --> AllocEntry
    TrackType --> AllocEntry
    AllocEntry --> WriteEntry
    
    PreLink --> Flush
    Flush --> WriteDebug
    WriteDebug --> CalcOffsets
    CalcOffsets --> PerformRelocs
    PerformRelocs --> WriteToFile
```

Sources: [src/link/Dwarf.zig:1-50](), [src/Compilation.zig:1-100]()

### The Update Process

When compilation updates occur (function changes, new declarations), the debug information must be updated:

1. **Nav Updates**: `updateNav()` is called from backends with nav information
2. **Entry Allocation**: `Dwarf.getOrCreateEntry()` allocates a `Entry.Index`
3. **Content Writing**: Debug information is written to the entry's allocated space
4. **Dirty Tracking**: Modified sections are marked dirty

The system maintains incremental state - only changed entities trigger debug info regeneration.

Sources: [src/link/Dwarf.zig:1-50]()

### Compilation Unit Management

```mermaid
graph TB
    subgraph "Module Tracking"
        Mods["dwarf.mods<br/>AutoArrayHashMap(*Module, ModInfo)"]
        ModInfo["ModInfo<br/>root_dir_path<br/>dirs<br/>files"]
    end
    
    subgraph "Compilation Units"
        CompileUnit["CompileUnit<br/>in .debug_info"]
        DirTable["Directory table<br/>in .debug_line"]
        FileTable["File table<br/>in .debug_line"]
    end
    
    subgraph "Source Mapping"
        SourceFiles["Zcu.File.Index"]
        Directories["Unit.Index (dirs)"]
        LineProgram["Line number program"]
    end
    
    Mods --> ModInfo
    ModInfo --> Directories
    ModInfo --> SourceFiles
    
    Directories --> DirTable
    SourceFiles --> FileTable
    
    CompileUnit --> DirTable
    CompileUnit --> FileTable
    FileTable --> LineProgram
```

Each Zig module tracked by the compiler gets corresponding DWARF compilation unit(s). The `ModInfo` structure maintains:
- `root_dir_path`: Entry index for the module's root directory
- `dirs`: Set of directory units referenced by this module
- `files`: Set of source files in this module

Sources: [src/link/Dwarf.zig:49-59]()

## Relocations in Debug Information

Debug sections contain references that need relocation:

```mermaid
graph LR
    subgraph "Relocation Types"
        AddrReloc["Address relocations<br/>(function addresses)"]
        OffsetReloc["Section offset relocations<br/>(to other debug sections)"]
        SymReloc["Symbol relocations<br/>(to symbols in .symtab)"]
    end
    
    subgraph "Debug Section References"
        InfoToAbbrev[".debug_info → .debug_abbrev"]
        InfoToStr[".debug_info → .debug_str"]
        InfoToLine[".debug_info → .debug_line"]
        InfoToCode[".debug_info → code addresses"]
        ArangesToInfo[".debug_aranges → .debug_info"]
    end
    
    AddrReloc -.applies to.-> InfoToCode
    OffsetReloc -.applies to.-> InfoToAbbrev
    OffsetReloc -.applies to.-> InfoToStr
    OffsetReloc -.applies to.-> InfoToLine
    OffsetReloc -.applies to.-> ArangesToInfo
```

In ELF, debug section relocations are handled by:
1. **Object files**: Contain relocation sections (`.rela.debug_info`, etc.)
2. **Self-hosted linking**: Direct patching during section writing
3. **LLD integration**: Relocation sections passed to LLD

Sources: [src/link/Elf/Atom.zig:1-50](), [src/link/Elf/ZigObject.zig:1-100]()

## Memory Layout and Size Calculation

Each debug section calculates its size through helper functions:

| Section | Header Calculation | Content | Trailer |
|---------|-------------------|---------|---------|
| `.debug_abbrev` | `header_bytes = 0` | Abbreviation tables | `uleb128(@intFromEnum(AbbrevCode.null))` |
| `.debug_aranges` | `unitLengthBytes() + 2 + sectionOffsetBytes() + 1 + 1` | Address ranges | `address_size * 2` (null terminator) |
| `.debug_info` | `unitLengthBytes() + 2 + 1 + 1 + sectionOffsetBytes() + ...` | DIE tree | `1 + 1` (null terminators) |
| `.debug_line` | `unitLengthBytes() + 2 + 1 + 1 + ...` | Line number program | `1 + uleb128(1) + 1` |
| `.debug_frame` | Format-dependent | CFI instructions | Unit-length + CIE terminator |

Sources: [src/link/Dwarf.zig:61-230]()

### Size Tracking Example

```mermaid
graph LR
    subgraph "Section Growth"
        InitialSize["Initial size:<br/>header + trailer"]
        AddEntry["Add Entry"]
        EntrySize["Entry size"]
        NewSize["Update total size"]
    end
    
    InitialSize --> AddEntry
    AddEntry --> EntrySize
    EntrySize --> NewSize
    NewSize -.next entry.-> AddEntry
```

The `Section.resize()` method manages growth:
1. Calculate required size for new entry
2. Check if space is available
3. If not, trigger section growth and file repositioning
4. Update unit and section size tracking

Sources: [src/link/Dwarf.zig:1-230]()

## Integration with Output File Generation

During the final `flush()` operation:

```mermaid
sequenceDiagram
    participant Linker as Link.File
    participant Dwarf as Dwarf
    participant Sections as Debug Sections
    participant File as Output File
    
    Linker->>Dwarf: flush()
    Dwarf->>Sections: Calculate final sizes
    Sections-->>Dwarf: Size values
    Dwarf->>Linker: Report section sizes
    Linker->>Linker: Allocate file offsets
    Linker->>Dwarf: flushRelocations()
    Dwarf->>Sections: Write content with relocs
    Sections->>File: pwriteAll()
    Linker->>File: Finalize
```

The flush sequence ensures:
1. All debug information is finalized
2. Section sizes are calculated
3. File space is allocated
4. Relocations are applied
5. Content is written to the output file

Sources: [src/link/Dwarf.zig:1-50](), [src/link/Elf.zig:1-100]()

---

