<!-- source: DeepWiki mcp.deepwiki.com · repo google/bloaty · page 4 Debug Information Processing · fetched 2026-11-16 -->

# Debug Information Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bloaty.cc](src/bloaty.cc)
- [src/dwarf.cc](src/dwarf.cc)

</details>



This page describes how Bloaty McBloatface processes debugging information to provide detailed size breakdowns of compiled binaries. Debug information is crucial for Bloaty's ability to attribute binary size to specific source files, functions, and lines of code. This page focuses specifically on how Bloaty parses and utilizes debug data; for information about how this data feeds into the overall size analysis, see [Core Architecture](#2).

## Overview of Debug Information in Bloaty

Bloaty primarily uses DWARF debug information, which is a standardized debugging data format found in ELF binaries (Linux/Unix), Mach-O binaries (macOS), and other formats. DWARF provides detailed mappings between compiled code and the original source code, enabling Bloaty to attribute binary sizes to source-level constructs.

The debug information processing serves several key purposes:

1. Maps addresses in binaries to their original source code files and line numbers
2. Associates code with compilation units (translation units/source files)
3. Enables "inlines" data source to show where inlined code originated
4. Provides precise size information for functions, variables, and types

```mermaid
flowchart TD
    subgraph "Debug Information"
        DebugInfo["DWARF Debug Info"]
        DebugAranges[".debug_aranges"]
        DebugLine[".debug_line"]
        DebugLoc[".debug_loc"] 
        DebugRanges[".debug_ranges"]
        DebugStrings[".debug_str"]
        DebugAbbrev[".debug_abbrev"]
        
        DebugInfo --> DebugAranges
        DebugInfo --> DebugLine
        DebugInfo --> DebugLoc
        DebugInfo --> DebugRanges
        DebugInfo --> DebugStrings
        DebugInfo --> DebugAbbrev
    end
    
    subgraph "Bloaty Data Sources"
        CompileUnits["compileunits"]
        Inlines["inlines"]
    end
    
    DebugAranges --> CompileUnits
    DebugInfo --> CompileUnits
    DebugLine --> Inlines
    
    subgraph "Size Analysis"
        RangeSink["RangeSink"]
        RangeMap["RangeMap"]
        Rollup["Size Rollup"]
    end
    
    CompileUnits --> RangeSink
    Inlines --> RangeSink
    RangeSink --> RangeMap
    RangeMap --> Rollup
```

Sources: [src/dwarf.cc:238-297](), [src/bloaty.cc:82-98]()

## DWARF Debug Sections

Bloaty parses multiple DWARF debug sections to build a complete view of the binary's structure:

| Section Name | Purpose | Used For |
|--------------|---------|----------|
| `.debug_info` | Main debugging information | Compilation unit structure, functions, variables |
| `.debug_aranges` | Address ranges by compilation unit | Mapping addresses to source files |
| `.debug_line` | Line number information | Mapping addresses to source files and line numbers |
| `.debug_loc` | Location descriptions | Variable locations |
| `.debug_ranges` | Non-contiguous address ranges | Function and scope ranges |
| `.debug_abbrev` | Abbreviation tables | Decoding `.debug_info` entries |
| `.debug_str` | String table | Names of files, functions, variables |
| `.debug_pubnames` | Lookup table for global objects | Accessible public names |
| `.debug_pubtypes` | Lookup table for types | Public type names |

Sources: [src/dwarf.cc:196-228]()

## Debug Information Processing Flow

The following diagram shows how Bloaty processes DWARF debug information:

```mermaid
sequenceDiagram
    participant ObjectFile as "ObjectFile"
    participant DwarfFile as "dwarf::File"
    participant InfoReader as "dwarf::InfoReader"
    participant CUIter as "dwarf::CUIter"
    participant CU as "dwarf::CU"
    participant DIEReader as "dwarf::DIEReader"
    participant RangeSink as "RangeSink"
    
    ObjectFile->>DwarfFile: Extract Debug Sections
    DwarfFile->>InfoReader: Create InfoReader
    InfoReader->>CUIter: GetCUIter()
    
    loop For Each Compilation Unit
        CUIter->>CU: NextCU()
        CU->>DIEReader: GetDIEReader()
        
        loop For Each DIE
            DIEReader->>DIEReader: ReadCode()
            DIEReader->>DIEReader: ReadAttributes()
            
            alt Has Address Information
                DIEReader->>RangeSink: AddVMRange()
                DIEReader->>RangeSink: AddFileRange()
            end
        end
    end
    
    DwarfFile->>RangeSink: Process Address Ranges
    DwarfFile->>RangeSink: Process Line Information
```

Sources: [src/dwarf.cc:586-654](), [src/dwarf.cc:657-676]()

## Compilation Unit Processing

Compilation units are a fundamental concept in DWARF debugging information. Each compilation unit typically corresponds to a source file (translation unit) and contains debugging information for everything defined in that file.

Bloaty extracts this information to implement the "compileunits" data source, which allows users to see how much binary size is attributable to each source file.

```mermaid
flowchart TD
    subgraph "Reading Compilation Units"
        ReadDwarfCompileUnits["ReadDWARFCompileUnits()"]
        AddressRanges["Process .debug_aranges"]
        DebugInfo["Process .debug_info"]
        DebugTypes["Process .debug_types"]
        PubNames["Process .debug_pubnames"]
        PubTypes["Process .debug_pubtypes"]
        
        ReadDwarfCompileUnits --> AddressRanges
        ReadDwarfCompileUnits --> DebugInfo
        ReadDwarfCompileUnits --> DebugTypes
        ReadDwarfCompileUnits --> PubNames
        ReadDwarfCompileUnits --> PubTypes
    end
    
    subgraph "Per Compilation Unit"
        CreateCU["Create CU object"]
        ProcessDIE["Process DIEs"]
        ExtractInfo["Extract Source Information"]
        MapRanges["Map Addresses to Source"]
        
        CreateCU --> ProcessDIE
        ProcessDIE --> ExtractInfo
        ExtractInfo --> MapRanges
    end
    
    ReadDwarfCompileUnits --> CreateCU
```

Sources: [src/dwarf.cc:657-676](), [src/dwarf.cc:238-297]()

## Debug Information Entry (DIE) Processing

DWARF organizes debug information into Debug Information Entries (DIEs). Bloaty processes these entries to extract meaningful size information:

```mermaid
flowchart TD
    subgraph "DIE Processing"
        ReadDIE["Read DIE"]
        ParseAttributes["Parse Attributes"]
        ExtractPCInfo["Extract PC Ranges"]
        ExtractLocation["Extract Location Info"]
        ExtractRanges["Extract Range Lists"]
        AddToRangeSink["Add to RangeSink"]
        
        ReadDIE --> ParseAttributes
        ParseAttributes --> ExtractPCInfo
        ParseAttributes --> ExtractLocation
        ParseAttributes --> ExtractRanges
        ExtractPCInfo --> AddToRangeSink
        ExtractLocation --> AddToRangeSink
        ExtractRanges --> AddToRangeSink
    end
    
    subgraph "Key DIE Attributes"
        LowPC["DW_AT_low_pc"]
        HighPC["DW_AT_high_pc"]
        Location["DW_AT_location"]
        Ranges["DW_AT_ranges"]
        StartScope["DW_AT_start_scope"]
        StmtList["DW_AT_stmt_list"]
        
        ParseAttributes --> LowPC
        ParseAttributes --> HighPC
        ParseAttributes --> Location
        ParseAttributes --> Ranges
        ParseAttributes --> StartScope
        ParseAttributes --> StmtList
    end
```

Sources: [src/dwarf.cc:313-382](), [src/dwarf.cc:407-542]()

## Inline Functions Processing

Bloaty's "inlines" data source uses debug information to show where inlined code originated from, which is particularly useful for understanding how compiler optimizations affect binary size.

```mermaid
flowchart TD
    subgraph "Inlines Processing Flow"
        ReadInlines["ReadDWARFInlines()"]
        FindDebugLine["Find .debug_line section"]
        ReadStmtList["Read Statement List"]
        ProcessLineInfo["Process Line Information"]
        MapToSource["Map Address to Source:Line"]
        AddToRangeSink["Add Ranges to RangeSink"]
        
        ReadInlines --> FindDebugLine
        FindDebugLine --> ReadStmtList
        ReadStmtList --> ProcessLineInfo
        ProcessLineInfo --> MapToSource
        MapToSource --> AddToRangeSink
    end
```

Sources: [src/dwarf.cc:718-748](), [src/dwarf.cc:687-716]()

## Integration with Bloaty's Core System

The debug information processing system integrates with Bloaty's core architecture through the `RangeSink` class. As Bloaty processes debug information, it calls methods on `RangeSink` to associate address ranges with source-level information.

```mermaid
flowchart TD
    subgraph "Debug Processing"
        DwarfFile["dwarf::File"]
        AddressRanges["dwarf::AddressRanges"]
        InfoReader["dwarf::InfoReader"]
        CU["dwarf::CU"]
    end
    
    subgraph "Bloaty Core"
        RangeSink["RangeSink"]
        DualMap["DualMap"]
        RangeMap["RangeMap"]
        Rollup["Rollup"]
    end
    
    subgraph "Data Sources"
        CompileUnits["compileunits"]
        Inlines["inlines"]
    end
    
    DwarfFile --> InfoReader
    InfoReader --> CU
    AddressRanges --> RangeSink
    CU --> RangeSink
    
    RangeSink --> DualMap
    DualMap --> RangeMap
    RangeMap --> Rollup
    
    CompileUnits --> RangeSink
    Inlines --> RangeSink
```

Sources: [src/bloaty.cc:1080-1095](), [src/dwarf.cc:657-676]()

## Debug Information API

Bloaty's debug information processing is primarily centered around these key classes and functions:

| Component | Purpose |
|-----------|---------|
| `dwarf::File` | Container for DWARF debug sections |
| `dwarf::InfoReader` | Reads and parses DWARF info |
| `dwarf::CU` | Represents a compilation unit |
| `dwarf::DIEReader` | Reads debug information entries |
| `dwarf::AddressRanges` | Processes .debug_aranges section |
| `ReadDWARFCompileUnits()` | Main entry point for processing debug info |
| `ReadDWARFInlines()` | Processes inline function information |
| `AddDIE()` | Processes a single debug information entry |

Sources: [src/dwarf.cc:657-676](), [src/dwarf.cc:586-654]()

## Error Handling and Limitations

Bloaty's debug information processing includes several safeguards for handling incomplete or missing debug information:

1. If `.debug_aranges` is missing, Bloaty can still extract information from other debug sections
2. Warnings are emitted for out-of-range references in debug sections
3. Fallback strategies exist for certain missing information
4. Verbose output modes help diagnose debug information issues

Sources: [src/dwarf.cc:445-458](), [src/dwarf.cc:534-540]()

## Related Pages

- For details on the specific DWARF data structures and attribute handling, see [DWARF Attributes and Data Structures](#4.2)
- For information on how ELF files are processed, see [ELF File Processing](#3.1)
- For information on the core data structures used for size analysis, see [Address Space Translation](#2.2)

---

