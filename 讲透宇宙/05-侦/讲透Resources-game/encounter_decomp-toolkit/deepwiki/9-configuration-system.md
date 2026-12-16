<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/decomp-toolkit · page 9 Configuration System · fetched 2026-11-16 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/util/config.rs](src/util/config.rs)
- [src/util/map.rs](src/util/map.rs)

</details>



The Configuration System in decomp-toolkit provides mechanisms for managing project configuration, symbols, object splits, and linker map information. This system enables users to define how objects are processed, split, and organized, which is central to the decompilation process. The system reads and writes configuration files that define symbols, splits, and other properties needed for accurate binary analysis and object processing.

## Overview

The Configuration System consists of three main components:

1. **Symbol Configuration** - Defines symbols, their addresses, types, and other attributes
2. **Split Configuration** - Controls how objects are divided into compilable units
3. **Map Processing** - Extracts information from linker map files to reconstruct object structures

```mermaid
flowchart TD
    subgraph "Configuration Files"
        SymbolsFile["Symbols File (symbols.txt)"]
        SplitsFile["Splits File (splits.txt)"]
        MapFile["Map File (.map)"]
    end

    subgraph "Object Data Model"
        ObjInfo["ObjInfo"]
        ObjSections["Sections"]
        ObjSymbols["Symbols"]
        ObjUnits["Units"]
        ObjSplits["Splits"]
    end

    SymbolsFile --> |"apply_symbols_file()"| ObjSymbols
    SplitsFile --> |"apply_splits_file()"| ObjSplits
    SplitsFile --> |"apply_splits_file()"| ObjSections
    SplitsFile --> |"apply_splits_file()"| ObjUnits
    MapFile --> |"apply_map_file()"| ObjInfo

    ObjSections --> ObjInfo
    ObjSymbols --> ObjInfo  
    ObjUnits --> ObjInfo
    ObjSplits --> ObjSections
```

*Configuration System Overview*

Sources: [src/util/config.rs:48-68](), [src/util/config.rs:629-638](), [src/util/map.rs:720-726]()

## Symbol Configuration

The symbol configuration system defines symbols in object files using a text-based format. Symbols represent functions, variables, and other identifiable elements in the binary.

### Symbol File Format

Symbol files use the following format:
```
symbol_name = [section:]address; // attributes
```

Where:
- `symbol_name` - Name of the symbol
- `section` - Optional section name (e.g., ".text", ".data")
- `address` - Memory address in hexadecimal
- `attributes` - Optional attributes defining the symbol's properties

Example attributes include:
- `type:function|object|label` - Symbol type
- `size:0xN` - Symbol size
- `scope:global|local|weak` - Symbol scope
- `align:N` - Alignment requirement
- `data:byte|float|double|string` - Data type
- `hash:0xN` - Symbol name hash
- `dhash:0xN` - Demangled name hash
- `hidden` - Hidden symbol
- `force_active` - Force symbol to be exported
- `noreloc` - No relocations for this symbol
- `stripped` - Symbol is stripped
- `noexport` - Do not export symbol

### Symbol Processing

```mermaid
flowchart TD
    SymbolsFile["Symbols File"] --> ReadFile["Read File"]
    ReadFile --> ParseLines["Parse Lines"]
    ParseLines --> |"For each line"| ParseSymbol["parse_symbol_line()"]
    
    ParseSymbol --> SymbolRegex["Match Symbol Regex"]
    SymbolRegex --> ExtractFields["Extract Name/Section/Address"]
    ExtractFields --> ProcessAttrs["Process Attributes"]
    
    ProcessAttrs --> CreateSymbol["Create ObjSymbol"]
    CreateSymbol --> AddToObj["Add to ObjInfo"]
    
    subgraph "Symbol Attributes"
        TypeAttr["type: function/object/label"]
        SizeAttr["size: byte count"]
        ScopeAttr["scope: global/local/weak"]
        AlignAttr["align: alignment value"]
        DataAttr["data: byte/float/etc."]
        FlagsAttr["Flags: hidden/noreloc/etc."]
    end
    
    ProcessAttrs --> TypeAttr & SizeAttr & ScopeAttr & AlignAttr & DataAttr & FlagsAttr
```

*Symbol File Processing*

Sources: [src/util/config.rs:48-68](), [src/util/config.rs:70-177]()

### Example Symbol File

```
main = .text:0x80003100; // type:function size:0x120 scope:global
str_hello = .rodata:0x80380500; // type:object size:0x10 data:string
gTimer = .data:0x803F1ABC; // type:object size:0x4 data:int
```

## Split Configuration

The split configuration system defines how object files are split into compilable units. This is essential for breaking down larger executables into manageable components.

### Split File Format

Split files consist of two main sections:

1. **Sections** - Defines the sections in the object file
2. **Units** - Defines compilation units and their section ranges

The format is as follows:

```
Sections:
    section_name type:section_type [align:N]

unit_name: [comment:N] [order:N]
    section_name start:0xADDR end:0xADDR [align:N] [common] [rename:new_name] [skip]
```

Where:
- `section_name` - Name of the section (e.g., ".text", ".data")
- `section_type` - Type of section (code, data, rodata, bss)
- `unit_name` - Name of the compilation unit
- `start` - Start address of this unit's section range
- `end` - End address of this unit's section range
- `common` - Indicates a common BSS section
- `rename` - Rename the section in this unit
- `skip` - Skip including this section in the unit

### Split Processing

```mermaid
flowchart TD
    SplitsFile["Splits File"] --> ReadFile["Read File"]
    ReadFile --> ParseLines["Parse Lines"]
    ParseLines --> |"For each line"| ParseLine["parse_split_line()"]
    
    ParseLine --> DecideType{"Line Type?"}
    DecideType --> |"SectionsStart"| SectionState["Enter Sections State"]
    DecideType --> |"Unit"| UnitState["Enter Unit State"]
    DecideType --> |"UnitSection"| ProcessSplit["Process Split Entry"]
    DecideType --> |"Section"| ProcessSection["Process Section Entry"]
    
    SectionState --> ParseLines
    UnitState --> |"Add to ObjUnit"| ObjUnits["ObjUnits"]
    ProcessSection --> |"Update section definition"| ObjSections["ObjSections"]
    ProcessSplit --> |"Add split to section"| ObjSections
    
    ObjUnits --> ObjInfo["ObjInfo"]
    ObjSections --> ObjInfo
```

*Split File Processing*

Sources: [src/util/config.rs:629-638](), [src/util/config.rs:640-738]()

### Example Split File

```
Sections:
    .text type:code align:4
    .data type:data align:8
    .rodata type:rodata align:8
    .bss type:bss align:8

main:
    .text start:0x80003100 end:0x80005200 align:4
    .data start:0x80380000 end:0x80380200
    .rodata start:0x803C0000 end:0x803C0100
    .bss start:0x803F0000 end:0x803F1000

player:
    .text start:0x80005200 end:0x80007800
    .data start:0x80380200 end:0x80380800
    .rodata start:0x803C0100 end:0x803C0300
    .bss start:0x803F1000 end:0x803F2000 common
```

## Map File Processing

Map files generated by linkers contain valuable information about the structure of a binary. The map file processing system extracts this information to recreate sections, symbols, and splits.

### Map File Structure

Map files typically contain:

1. **Link Map** - Shows dependencies between symbols and object files
2. **Section Layout** - Describes symbols within each section
3. **Memory Map** - Shows memory layout of the overall binary
4. **Linker Generated Symbols** - Shows symbols created by the linker

### Map File Processing

```mermaid
stateDiagram-v2
    [*] --> None
    None --> LinkMap: Link map start
    None --> SectionLayout: Section layout start
    None --> MemoryMap: Memory map start
    None --> LinkerSymbols: Linker symbols start
    
    LinkMap --> LinkMap: Process entry
    LinkMap --> SectionLayout: Section layout start
    LinkMap --> MemoryMap: Memory map start
    LinkMap --> LinkerSymbols: Linker symbols start
    
    SectionLayout --> SectionLayout: Process symbol
    SectionLayout --> SectionLayout: Section layout start (new section)
    SectionLayout --> MemoryMap: Memory map start
    SectionLayout --> LinkerSymbols: Linker symbols start
    
    MemoryMap --> MemoryMap: Process entry
    MemoryMap --> LinkerSymbols: Linker symbols start
    
    LinkerSymbols --> LinkerSymbols: Process entry
    
    LinkMap --> [*]: End of file
    SectionLayout --> [*]: End of file
    MemoryMap --> [*]: End of file
    LinkerSymbols --> [*]: End of file
```

*Map File Processing State Machine*

Sources: [src/util/map.rs:180-290](), [src/util/map.rs:692-715]()

The map file processing system uses a state machine to parse different sections of the map file. It extracts information about:

1. Symbols and their attributes
2. Section information (address, size, file offset)
3. Unit information (which object files contribute to which sections)
4. Special handling for common BSS sections

## Special Features

### Common BSS Handling

The configuration system includes special handling for "common BSS" sections, which are affected by a known inflation bug in the Metrowerks compiler. When the `mw_comment_version` is less than 11, the system will automatically correct the size of common BSS symbols.

```mermaid
flowchart TD
    MapInfo["MapInfo"] --> CheckCommonBSS{"Common BSS<br>and MW < 11?"}
    CheckCommonBSS --> |"Yes"| CorrectInflation["Correct Common BSS<br>Inflation"]
    CheckCommonBSS --> |"No"| SkipCorrection["Skip Correction"]
    
    CorrectInflation --> UnusedSymbols["Correct Addresses<br>for Unused Symbols"]
    UnusedSymbols --> InflatedSymbols["Correct Sizes<br>for Inflated Symbols"]
    
    InflatedSymbols --> UpdatedMapInfo["Updated MapInfo"]
    SkipCorrection --> UpdatedMapInfo
```

*Common BSS Inflation Correction*

Sources: [src/util/map.rs:452-535]()

### Symbol Recognition

The configuration system includes utilities for recognizing special types of symbols:

- Auto-generated symbols (e.g., `lbl_`, `fn_`, `jumptable_`)
- Auto-generated labels (`lbl_`)
- Jump tables (`jumptable_`)
- Symbols that should be skipped during certain operations

Sources: [src/util/config.rs:179-201]()

### Section Address References

The system provides a `SectionAddressRef` structure for referring to addresses within sections. This is useful for configuration files that need to reference specific memory locations.

Sources: [src/util/config.rs:831-904]()

## Configuration Writing

The system provides functions to write configuration back to files:

- `write_symbols_file` - Writes symbols to a file
- `write_splits_file` - Writes splits to a file

These functions include a mechanism to only update files when the content has changed, avoiding unnecessary rewrites:

```mermaid
flowchart TD
    WriteRequest["Write Request"] --> FileExists{"File Exists?"}
    
    FileExists --> |"Yes"| CheckMtime{"Modified Time<br>Changed?"}
    FileExists --> |"No"| WriteDirectly["Write Directly"]
    
    CheckMtime --> |"Yes"| SkipWrite["Skip (Modified Externally)"]
    CheckMtime --> |"No"| GenerateContent["Generate Content"]
    
    GenerateContent --> HashCompare{"Hash Changed?"}
    HashCompare --> |"Yes"| WriteToFile["Write to File"]
    HashCompare --> |"No"| SkipNoChanges["Skip (No Changes)"]
```

*Configuration Writing Logic*

Sources: [src/util/config.rs:203-241](), [src/util/config.rs:242-249](), [src/util/config.rs:419-427]()

## Integration with Other Systems

The Configuration System integrates with other decomp-toolkit systems:

- **Object Processing** - Configuration is applied to `ObjInfo` instances
- **Binary Analysis** - Symbol information helps guide analysis
- **Object Splitting** - Split configuration controls the splitting process

The system is central to the toolkit's functionality, providing the bridge between user-defined configuration and the internal object representation used for decompilation tasks.

---

