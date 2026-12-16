<!-- source: DeepWiki mcp.deepwiki.com · repo google/bloaty · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/using.md](doc/using.md)
- [regen-readme.py](regen-readme.py)
- [src/bloaty.cc](src/bloaty.cc)
- [src/bloaty.h](src/bloaty.h)
- [src/bloaty_package.bloaty](src/bloaty_package.bloaty)
- [tests/README.md](tests/README.md)

</details>



Bloaty McBloatface is a binary size analyzer tool designed to help developers understand what's making their binaries large. It provides detailed breakdowns of binary components, allowing users to identify which sections, functions, or compilation units are contributing most to a binary's size.

This document provides a high-level overview of Bloaty's architecture and design. For detailed information about using Bloaty, see [Command Line Interface](#8) or refer to Bloaty's [documentation](doc/using.md).

## What Bloaty Does

Bloaty analyzes binary files (executables, object files, shared libraries, and archives) to determine where space is being used. It can:

- Analyze multiple binary formats (ELF, Mach-O, PE/COFF, WebAssembly)
- Break down size by various criteria (sections, symbols, compile units, etc.)
- Compare different versions of a binary to see what changed
- Use debug information to provide source-code level insights
- Generate hierarchical reports showing size distributions

Sources: [README.md:6-9](), [README.md:38-44]()

## System Architecture

Bloaty follows a data flow architecture where binary files are parsed, mapped into internal representations, and then analyzed to produce size reports.

```mermaid
flowchart TD
    subgraph "User Interface"
        CLI["Command Line Interface"]
        Options["Configuration Options"]
    end
    
    subgraph "Core System"
        BloatyMain["BloatyMain"]
        RangeSink["RangeSink"]
        DualMap["DualMap"]
        RangeMap["RangeMap"]
        Rollup["Rollup"]
        RollupOutput["RollupOutput"]
    end
    
    subgraph "Object File Parsers"
        ObjectFile["ObjectFile Interface"]
        ELF["ELF Parser"]
        MachO["Mach-O Parser"]
        PE["PE Parser"]
        WASM["WebAssembly Parser"]
    end
    
    subgraph "Debug Info Parsers"
        DWARF["DWARF Parser"]
        SourceMap["Source Map Parser"]
    end
    
    subgraph "Data Sources"
        Sections["sections"]
        Segments["segments"]
        Symbols["symbols"]
        CompileUnits["compileunits"]
        Inlines["inlines"]
        Custom["custom sources"]
    end
    
    CLI --> Options
    Options --> BloatyMain
    
    BloatyMain --> ObjectFile
    ObjectFile --> ELF
    ObjectFile --> MachO
    ObjectFile --> PE
    ObjectFile --> WASM
    
    ELF --> RangeSink
    MachO --> RangeSink
    PE --> RangeSink
    WASM --> RangeSink
    
    ELF --> DWARF
    MachO --> DWARF
    WASM --> SourceMap
    
    DWARF --> RangeSink
    SourceMap --> RangeSink
    
    RangeSink --> DualMap
    DualMap --> RangeMap
    
    RangeSink --> Rollup
    Rollup --> RollupOutput
    RollupOutput --> CLI
    
    BloatyMain --> Sections
    BloatyMain --> Segments
    BloatyMain --> Symbols
    BloatyMain --> CompileUnits
    BloatyMain --> Inlines
    BloatyMain --> Custom
    
    Sections --> RangeSink
    Segments --> RangeSink
    Symbols --> RangeSink
    CompileUnits --> RangeSink
    Inlines --> RangeSink
    Custom --> RangeSink
```

Sources: [src/bloaty.h:42-440](), [src/bloaty.cc:68-1077]()

## Binary Analysis Data Flow

The following diagram shows how a binary file is processed by Bloaty to generate size analysis reports:

```mermaid
flowchart LR
    Input["Input Binary File"]
    FormatDetection["Format Detection"]
    Parser["Format Parser\n(ELF/Mach-O/PE/WASM)"]
    DataSources["Data Sources\nsections/segments/symbols"]
    DebugInfo["Debug Information\n(if available)"]
    RangeSink["RangeSink\nCollects labeled ranges"]
    DualMap["DualMap\nVM & File mappings"]
    Rollup["Size Aggregation"]
    Report["Size Report"]
    
    Input --> FormatDetection
    FormatDetection --> Parser
    Parser --> DataSources
    Parser --> DebugInfo
    DataSources --> RangeSink
    DebugInfo --> RangeSink
    RangeSink --> DualMap
    DualMap --> Rollup
    Rollup --> Report
```

Sources: [src/bloaty.cc:224-246](), [src/bloaty.cc:1080-1167]()

## Key Components

### 1. ObjectFile

An abstract interface representing any binary file format. Each supported format (ELF, Mach-O, PE, WebAssembly) implements this interface:

```mermaid
classDiagram
    class ObjectFile {
        +file_data_: InputFile
        +debug_file_: ObjectFile
        +GetBuildId() string
        +ProcessFile(sinks) void
        +GetDisassemblyInfo() bool
    }
    
    ObjectFile <|-- ELFFile
    ObjectFile <|-- MachOFile
    ObjectFile <|-- PEFile
    ObjectFile <|-- WebAssemblyFile
    ObjectFile <|-- SourceMapFile
    
    class InputFile {
        +filename_: string
        +data_: string_view
        +TryOpen() bool
    }
    
    ObjectFile *-- InputFile
```

The `ObjectFile` class is the key abstraction that allows Bloaty to parse multiple binary formats using a unified interface. Implementations detect file formats and extract size information from different binary types.

Sources: [src/bloaty.h:260-291]()

### 2. RangeSink and DualMap

RangeSink collects ranges of binary data with associated labels. The DualMap provides translation between VM addresses and file offsets:

```mermaid
classDiagram
    class RangeSink {
        +file_: InputFile
        +options_: Options
        +data_source_: DataSource
        +translator_: DualMap
        +outputs_: vector~pair~
        +AddRange()
        +AddFileRange()
        +AddVMRange()
    }
    
    class DualMap {
        +vm_map: RangeMap
        +file_map: RangeMap
    }
    
    class RangeMap {
        +AddRange()
        +AddRangeWithTranslation()
        +ForEachRange()
    }
    
    RangeSink --> DualMap: uses
    DualMap *-- RangeMap: contains
```

RangeSink is the central component for collecting labeled ranges in both VM address space and file offset space. DualMap maintains the correspondence between these two domains.

Sources: [src/bloaty.h:112-234](), [src/bloaty.h:320-325](), [src/bloaty.cc:1080-1312]()

### 3. Rollup and Output Generation

The Rollup class aggregates size data into hierarchical reports, which are then formatted for display by RollupOutput:

```mermaid
classDiagram
    class Rollup {
        -vm_total_: int64_t
        -file_total_: int64_t
        -children_: unordered_map
        +AddSizes()
        +CreateRollupOutput()
        +Add()
    }
    
    class RollupOutput {
        +toplevel_row_: RollupRow
        +source_names_: vector~string~
        +diff_mode_: bool
        +disassembly_: string
        +Print()
        +PrettyPrint()
        +PrintToCSV()
    }
    
    class RollupRow {
        +name: string
        +size: DomainSizes
        +vmpercent: double
        +filepercent: double
        +sorted_children: vector~RollupRow~
    }
    
    Rollup --> RollupOutput: creates
    RollupOutput *-- RollupRow: contains
```

Rollup transforms the flat ranges collected by RangeSink into a hierarchical structure suitable for human consumption, and RollupOutput handles the formatting and display.

Sources: [src/bloaty.cc:224-440](), [src/bloaty.cc:582-887]()

## Data Sources

Bloaty provides multiple data sources that offer different views into a binary's size composition:

| Data Source | Description | Availability |
|-------------|-------------|--------------|
| sections | Binary sections (.text, .data, etc.) | All formats |
| segments | Memory segments (e.g., LOAD segments) | All formats except object files |
| symbols | Function and variable symbols | All formats with symbol tables |
| compileunits | Source files that compiled into the binary | Requires debug info |
| inlines | Source line/file information for inlined code | Requires debug info |
| inputfiles | Input files specified on command line | All formats |
| armembers | Object files within static libraries | Archive files (.a) |

These data sources can be combined hierarchically to provide a detailed breakdown of binary size.

Sources: [src/bloaty.cc:82-98](), [doc/using.md:364-404]()

## Binary Format Support

Bloaty supports multiple binary formats through specialized ObjectFile implementations:

```mermaid
flowchart TD
    subgraph "Supported Binary Formats"
        ELF["ELF Format\n(Linux/Unix)"]
        MachO["Mach-O Format\n(macOS)"]
        PE["PE/COFF Format\n(Windows)"]
        WASM["WebAssembly Format\n(Web)"]
    end
    
    subgraph "Data Extraction"
        Sections["Sections\n(.text, .data, etc.)"]
        Segments["Segments\n(LOAD, etc.)"]
        Symbols["Symbols\n(functions, variables)"]
        Debug["Debug Info\n(DWARF, dSYM)"]
    end
    
    ELF --> Sections
    ELF --> Segments
    ELF --> Symbols
    ELF --> Debug
    
    MachO --> Sections
    MachO --> Segments
    MachO --> Symbols
    MachO --> Debug
    
    PE --> Sections
    PE --> Segments
    PE --> Symbols
    
    WASM --> Sections
    WASM --> Symbols
```

Each format parser understands the specifics of its binary format and extracts the necessary information to populate the data sources.

Sources: [src/bloaty.h:293-299](), [README.md:46-47]()

## Debug Information Processing

When debug information is available, Bloaty can provide more detailed analysis:

```mermaid
flowchart LR
    subgraph "Debug Info Sources"
        DWARF["DWARF Debug Info"]
        SourceMaps["Source Maps"]
    end
    
    subgraph "Enhanced Data Sources"
        CompileUnits["Compile Units\n(source files)"]
        Inlines["Inlined Functions"]
        SourceLines["Source Line Information"]
    end
    
    DWARF --> CompileUnits
    DWARF --> Inlines
    DWARF --> SourceLines
    
    SourceMaps --> SourceLines
    
    CompileUnits --> RichAnalysis["Rich Size Analysis"]
    Inlines --> RichAnalysis
    SourceLines --> RichAnalysis
```

Debug information allows Bloaty to map binary sections back to the source code that generated them, enabling more meaningful size analysis.

Sources: [src/bloaty.h:300-311](), [doc/using.md:574-641]()

## Summary

Bloaty McBloatface provides a comprehensive system for analyzing binary sizes across multiple file formats. By parsing binary files, mapping addresses and offsets, and categorizing data according to various criteria, it enables developers to understand the composition of their binaries and identify opportunities for size optimization.

Sources: [README.md:1-95](), [src/bloaty.h:1-450]()

---

