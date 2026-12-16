# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bloaty.cc](src/bloaty.cc)
- [src/bloaty.h](src/bloaty.h)

</details>



The Core Architecture of Bloaty McBloatface represents the central components and data structures that form the backbone of the binary analysis system. This page explains how Bloaty tracks memory ranges, collects data from binary files, and aggregates size information. For information about specific binary format support, see [Binary Format Support](#3).

## Key Data Structures

Bloaty's architecture revolves around several key data structures that track ranges of memory addresses and file offsets, collect data from various sources, and aggregate size information.

### Range Tracking System: RangeMap and DualMap

At the heart of Bloaty is a system for tracking ranges of addresses (either VM addresses or file offsets) and associating them with labels.

**RangeMap and DualMap Class Diagram**

```mermaid
classDiagram
    class RangeMap {
        +AddRange(addr, size, label)
        +AddRangeWithTranslation()
        +Translate(addr, out_addr)
        +ForEachRange(callback)
        +CoversRange(addr, size)
        +GetLabel(addr, label)
        +Compress()
    }
    class DualMap {
        +RangeMap vm_map
        +RangeMap file_map
    }
    DualMap *-- RangeMap : Contains
```

The `RangeMap` class maps from address ranges to labels, implementing a non-overlapping interval map. It provides operations for adding ranges, translating addresses, and iterating through the map. The `DualMap` structure contains two `RangeMap` instances: one for VM addresses and one for file offsets, enabling Bloaty to maintain parallel mappings between memory space and file space.

Sources: [src/range_map.h](), [src/bloaty.h:322-325]()

### Data Collection: RangeSink

The `RangeSink` class serves as the primary interface for collecting labeled ranges from various data sources (such as sections, symbols, etc.). It manages the flow of information from binary parsers to the underlying range maps.

**RangeSink Class Diagram**

```mermaid
classDiagram
    class RangeSink {
        -InputFile* file_
        -DataSource data_source_
        -DualMap* translator_
        -vector~outputs_~ outputs
        +AddRange(name, vmaddr, vmsize, fileoff, filesize)
        +AddVMRange(name, vmaddr, vmsize)
        +AddFileRange(name, fileoff, filesize)
        +TranslateFileToVM(ptr)
        +TranslateVMToFile(address)
        +AddOutput(map, munger)
    }
    class DualMap {
        +RangeMap vm_map
        +RangeMap file_map
    }
    class InputFile {
        +string_view data()
        +string filename()
    }
    class NameMunger {
        +AddRegex(regex, replacement)
        +Munge(name)
    }
    RangeSink --> DualMap : Populates
    RangeSink --> InputFile : References
    RangeSink --> NameMunger : Uses for name transformation
```

The `RangeSink` provides methods to add ranges to both the VM and file maps. It handles address space translation using a "translator" `DualMap` that establishes the correspondence between VM addresses and file offsets. The `NameMunger` allows transformation of labels through regular expressions.

Sources: [src/bloaty.h:112-234](), [src/bloaty.cc:1079-1406]()

### Size Aggregation: Rollup and RollupOutput

After collecting ranges, Bloaty aggregates them hierarchically and presents them to the user. This functionality is provided by the `Rollup` and `RollupOutput` classes.

**Rollup and RollupOutput Diagram**

```mermaid
classDiagram
    class Rollup {
        -int64_t vm_total_
        -int64_t file_total_
        -ChildMap children_
        +AddSizes(names, size, is_vmsize)
        +CreateRollupOutput(options, output)
        +CreateDiffModeRollupOutput(base, options, output)
        -CreateRows(row, base, options, is_toplevel)
        -SortAndAggregateRows(row, base, options, is_toplevel)
    }
    class RollupOutput {
        -vector~string~ source_names_
        -RollupRow toplevel_row_
        -string disassembly_
        -bool diff_mode_
        +Print(options, out)
        -PrettyPrint(options, out)
        -PrintToCSV(out, tabs, csvDiff)
    }
    class RollupRow {
        +string name
        +DomainSizes size
        +DomainSizes filtered_size
        +DomainSizes old_size
        +int64_t other_count
        +int64_t sortkey
        +double vmpercent
        +double filepercent
        +vector~RollupRow~ sorted_children
    }
    Rollup ..> RollupOutput : Creates
    RollupOutput *-- RollupRow : Contains
    RollupRow *-- RollupRow : Hierarchical
```

The `Rollup` class creates a hierarchical tree of size information from the collected ranges. It can operate in "diff mode" to compare two binaries, computing the size differences for each corresponding entry. The `RollupOutput` class formats this data for presentation, supporting various output formats including human-readable text, CSV, and TSV.

Sources: [src/bloaty.cc:224-887](), [src/bloaty.h:342-440]()

## Data Flow and Processing

The core architecture of Bloaty operates as a pipeline, processing binary files to produce detailed size analyses.

**Binary Analysis Data Flow**

```mermaid
flowchart TD
    Input["Input Binary Files"] --> Bloaty["Bloaty::ScanAndRollup"]
    Bloaty --> GetObjectFile["GetObjectFile()"]
    GetObjectFile --> ObjectFileDetection["ObjectFile Detection"]
    ObjectFileDetection --> |ELF| ELFObjectFile["ELFObjectFile"]
    ObjectFileDetection --> |Mach-O| MachOObjectFile["MachOObjectFile"]
    ObjectFileDetection --> |WebAssembly| WasmObjectFile["WasmObjectFile"]
    ObjectFileDetection --> |PE| PEObjectFile["PEObjectFile"]
    
    ELFObjectFile & MachOObjectFile & WasmObjectFile & PEObjectFile --> ProcessFile["ObjectFile::ProcessFile"]
    
    Bloaty --> |"For Each Data Source"| CreateSinks["Create RangeSink objects"]
    CreateSinks --> BaseSink["Base Sink (segments)"]
    CreateSinks --> DataSourceSinks["Data Source Sinks"]
    
    ProcessFile --> BaseSink
    ProcessFile --> DataSourceSinks
    
    BaseSink --> BaseMap["Base DualMap"]
    DataSourceSinks --> Maps["DualMaps"]
    
    BaseMap & Maps --> ComputeRollup["DualMaps::ComputeRollup"]
    ComputeRollup --> Rollup["Rollup"]
    Rollup --> CreateOutput["Rollup::CreateRollupOutput"]
    CreateOutput --> RollupOutput["RollupOutput"]
    RollupOutput --> Print["RollupOutput::Print"]
    Print --> Output["Size Analysis Report"]
```

### File Reading and Object Detection

1. The `Bloaty` class manages the overall analysis process. It begins by opening input files using `InputFileFactory::OpenFile()`.
2. The `GetObjectFile()` method attempts to detect the file type by trying each format parser (ELF, Mach-O, WebAssembly, PE) in sequence.
3. Once an appropriate `ObjectFile` implementation is identified, Bloaty proceeds with analysis.

Sources: [src/bloaty.cc:1546-1575](), [src/bloaty.cc:1834-1890]()

### Range Collection Process

1. Bloaty creates a `RangeSink` for each data source specified by the user (sections, symbols, etc.).
2. A base `RangeSink` is always created first, typically using the "segments" data source.
3. The `ObjectFile::ProcessFile()` method is called, passing the list of sink objects.
4. Each `ObjectFile` implementation parses its format-specific structures and adds ranges to the sinks.
5. The sinks populate their associated `DualMap` structures, establishing the mappings for each data source.

Sources: [src/bloaty.cc:1739-1822](), [src/bloaty.h:272]()

### Size Aggregation and Output Generation

1. After all ranges have been collected, the `DualMaps::ComputeRollup()` method aggregates the data.
2. `RangeMap::ComputeRollup()` walks through the range maps and adds sizes to the `Rollup` object.
3. The `Rollup` object creates a hierarchical tree of size information, organizing it according to the user's configuration.
4. A `RollupOutput` object formats the data for presentation, handling sorting, filtering, and output formatting.
5. The final report is produced via `RollupOutput::Print()`.

Sources: [src/bloaty.cc:1650-1737](), [src/bloaty.cc:1901-1925](), [src/bloaty.cc:690-887]()

## Address Space Translation

A key capability of Bloaty is translating between VM (virtual memory) addresses and file offsets, enabling it to correlate data between the two address spaces.

**Address Translation Sequence**

```mermaid
sequenceDiagram
    participant ObjectFile as "ObjectFile Parser"
    participant RangeSink
    participant Translator as "Translator DualMap"
    participant VM_Map as "DualMap::vm_map"
    participant File_Map as "DualMap::file_map"
    
    ObjectFile->>RangeSink: AddRange(name, vmaddr, vmsize, fileoff, filesize)
    RangeSink->>VM_Map: AddDualRange(vmaddr, common, fileoff, label)
    RangeSink->>File_Map: AddDualRange(fileoff, common, vmaddr, label)
    
    Note over RangeSink,File_Map: Translation Setup Complete
    
    ObjectFile->>RangeSink: TranslateFileToVM(file_ptr)
    RangeSink->>Translator: file_map.Translate(offset, &vm_addr)
    Translator-->>RangeSink: vm_addr
    
    ObjectFile->>RangeSink: TranslateVMToFile(vm_addr)
    RangeSink->>Translator: vm_map.Translate(vm_addr, &file_offset)
    Translator-->>RangeSink: file_offset
    RangeSink-->>ObjectFile: string_view into file data
```

The translation process works as follows:

1. The base map establishes the initial mapping between VM addresses and file offsets using `AddRange()`.
2. For each range, Bloaty creates dual mappings that link the corresponding portions of VM space and file space.
3. The `TranslateFileToVM()` method converts a file offset or pointer to its corresponding VM address.
4. The `TranslateVMToFile()` method converts a VM address to a file offset or pointer.
5. These translation capabilities enable Bloaty to correlate information between different data sources and address spaces.

Sources: [src/bloaty.cc:1317-1379](), [src/bloaty.h:202-206]()

## Data Source System

Bloaty organizes its analysis around data sources, which are different ways of categorizing the binary's contents.

**Data Source Architecture**

```mermaid
classDiagram
    class DataSourceDefinition {
        +DataSource number
        +const char* name
        +const char* description
    }
    class ConfiguredDataSource {
        +DataSourceDefinition definition
        +DataSource effective_source
        +NameMunger* munger
    }
    class Bloaty {
        -map~string, ConfiguredDataSource~ all_known_sources_
        -vector~ConfiguredDataSource*~ sources_
        -vector~string~ source_names_
        +AddDataSource(name)
        +DefineCustomDataSource(source)
        +ScanAndRollup(options, output)
    }
    class CustomDataSource {
        +string name()
        +string base_data_source()
        +repeated Regex rewrite()
    }
    
    Bloaty *-- ConfiguredDataSource : Contains
    ConfiguredDataSource --> DataSourceDefinition : References
    ConfiguredDataSource *-- NameMunger : Contains
    Bloaty ..> CustomDataSource : Configures
```

The built-in data sources include:
- `segments` - Load segments in the binary
- `sections` - Object file sections
- `symbols` - Symbol table entries (with configurable demangling)
- `compileunits` - Source files for compilation units
- `inlines` - Source locations for inlined functions
- `inputfiles` - Input file paths

Sources: [src/bloaty.cc:76-98](), [src/bloaty.cc:1451-1647]()

## Summary

The core architecture of Bloaty McBloatface is built around the concept of tracking ranges of VM addresses and file offsets, associating them with labels, and aggregating this data into a hierarchical size report. The key components include:

1. `RangeMap` and `DualMap` for maintaining address space mappings
2. `RangeSink` for collecting labeled ranges from various data sources
3. `Rollup` and `RollupOutput` for aggregating and presenting size information

These components work together in a pipeline process that reads binary files, parses their structures, collects ranges according to various categorization schemes (data sources), and produces detailed size breakdowns. The architecture supports multiple binary formats, custom data sources, and differential analysis of binaries.

For more information about the specific binary format parsers, see [Binary Format Support](#3). For details about RangeSink and ObjectFiles, see [RangeSink and Object Files](#2.1).

Sources: [src/bloaty.h](), [src/bloaty.cc]()

---

# Page: RangeSink and Object Files

# RangeSink and Object Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bloaty.cc](src/bloaty.cc)
- [src/bloaty.h](src/bloaty.h)

</details>



This page explains the core components of Bloaty McBloatface that handle parsing different binary formats and mapping their contents to both virtual memory (VM) addresses and file offsets. These components are crucial for Bloaty's ability to analyze size information across diverse file types.

For information about address space translation between VM and file offsets, see [Address Space Translation](#2.2).

## Overview

The `RangeSink` class and `ObjectFile` hierarchy form the foundation of Bloaty's binary parsing system. `ObjectFile` provides a common interface for supporting multiple binary formats, while `RangeSink` collects mapping information between address spaces as the file is processed.

```mermaid
classDiagram
    class RangeSink {
        -InputFile* file_
        -Options options_
        -DataSource data_source_
        -DualMap* translator_
        -outputs_
        +AddRange()
        +AddVMRange()
        +AddFileRange()
        +TranslateFileToVM()
        +TranslateVMToFile()
    }

    class ObjectFile {
        <<interface>>
        -InputFile* file_data_
        -ObjectFile* debug_file_
        +GetBuildId()
        +ProcessFile(sinks)
        +GetDisassemblyInfo()
    }

    class DualMap {
        +RangeMap vm_map
        +RangeMap file_map
    }

    ObjectFile --> RangeSink : uses
    RangeSink --> DualMap : populates
    ObjectFile --> InputFile : owns
    RangeSink --> InputFile : references

    class ELFFile {
        +ProcessFile()
        +GetBuildId()
    }
    class MachOFile {
        +ProcessFile()
        +GetBuildId()
    }
    class PEFile {
        +ProcessFile()
        +GetBuildId()
    }
    class WebAssemblyFile {
        +ProcessFile()
        +GetBuildId()
    }

    ObjectFile <|-- ELFFile
    ObjectFile <|-- MachOFile
    ObjectFile <|-- PEFile
    ObjectFile <|-- WebAssemblyFile
```

Sources: [src/bloaty.h:112-234](), [src/bloaty.h:261-291](), [src/bloaty.cc:1079-1406]()

## RangeSink: Bridging Address Spaces

`RangeSink` is a critical component that allows data sources to assign labels to ranges of VM address space and/or file offsets. It acts as the bridge between raw binary data and Bloaty's size analysis engine.

### Purpose and Construction

The `RangeSink` is initialized with:
- An input file
- Options for processing
- A data source type
- An optional translator map
- An optional memory arena for decompression

```cpp
RangeSink(const InputFile *file, const Options &options,
          DataSource data_source, const DualMap *translator,
          google::protobuf::Arena *arena);
```

Each `RangeSink` is associated with a particular data source (segments, sections, symbols, etc.) and collects range information specific to that data source.

Sources: [src/bloaty.cc:1081-1089](), [src/bloaty.h:114-117]()

### Data Flow Through RangeSink

The following diagram illustrates how data flows through RangeSink during binary analysis:

```mermaid
sequenceDiagram
    participant ObjectFile as "ObjectFile Implementation"
    participant RangeSink as "RangeSink"
    participant DualMap as "DualMap"
    participant RangeMap as "RangeMap (vm_map/file_map)"
    
    ObjectFile->>+RangeSink: ProcessFile(sinks)
    loop For each data range
        alt VM and File ranges
            ObjectFile->>RangeSink: AddRange(name, vmaddr, vmsize, fileoff, filesize)
            RangeSink->>DualMap: Add dual range
            DualMap->>RangeMap: AddDualRange() to vm_map
            DualMap->>RangeMap: AddDualRange() to file_map
        else VM-only ranges
            ObjectFile->>RangeSink: AddVMRange(name, vmaddr, vmsize)
            RangeSink->>DualMap: Add VM range
            DualMap->>RangeMap: AddRange() to vm_map only
        else File-only ranges
            ObjectFile->>RangeSink: AddFileRange(name, fileoff, filesize)
            RangeSink->>DualMap: Add file range
            DualMap->>RangeMap: AddRange() to file_map only
        end
    end
    RangeSink-->>-ObjectFile: Return
```

Sources: [src/bloaty.cc:1132-1355](), [src/bloaty.h:132-196]()

### Key Methods

`RangeSink` provides several methods to add labeled ranges:

1. **`AddRange`**: Maps both VM and file ranges with the same label.
   ```cpp
   void AddRange(const char *analyzer, string_view name, uint64_t vmaddr,
                 uint64_t vmsize, uint64_t fileoff, uint64_t filesize);
   ```

2. **`AddVMRange`**: Adds a range to just the VM map.
   ```cpp
   void AddVMRange(const char* analyzer, uint64_t vmaddr, uint64_t vmsize,
                  const std::string& name);
   ```

3. **`AddFileRange`**: Adds a range to just the file map.
   ```cpp
   void AddFileRange(const char* analyzer, string_view name,
                    uint64_t fileoff, uint64_t filesize);
   ```

4. **`AddVMRangeAllowAlias`**: Like `AddVMRange` but allows the same range to be labeled with multiple names (for symbol tables where multiple symbols can point to the same code).

5. **`AddVMRangeIgnoreDuplicate`**: Similar to `AddVMRangeAllowAlias` but ignores duplicates rather than creating aliases.

Sources: [src/bloaty.h:132-196](), [src/bloaty.cc:1173-1315]()

### Translation Support

`RangeSink` can translate between VM addresses and file offsets using a translator `DualMap`:

```cpp
uint64_t TranslateFileToVM(const char* ptr);
string_view TranslateVMToFile(uint64_t address);
```

These methods are used when a data source has a reference in one domain and needs to map it to the other domain.

Sources: [src/bloaty.cc:1357-1379](), [src/bloaty.h:204-206]()

## The ObjectFile Interface

`ObjectFile` defines an abstract interface for handling different binary formats. It serves as the base class for format-specific implementations like ELF, Mach-O, PE, and WebAssembly files.

### Class Interface

```cpp
class ObjectFile {
public:
  ObjectFile(std::unique_ptr<InputFile> file_data);
  virtual ~ObjectFile() {}

  virtual std::string GetBuildId() const = 0;
  virtual void ProcessFile(const std::vector<RangeSink*>& sinks) const = 0;
  virtual bool GetDisassemblyInfo(std::string_view symbol,
                                 DataSource symbol_source,
                                 DisassemblyInfo* info) const = 0;

  const InputFile& file_data() const;
  void set_debug_file(const ObjectFile* file);
  const ObjectFile& debug_file() const;
};
```

Sources: [src/bloaty.h:261-291]()

### Format Specific Implementations

Bloaty supports multiple binary formats through concrete implementations of the `ObjectFile` interface:

```mermaid
flowchart TD
    Input["Input File"] --> Detect["File Format Detection"]
    Detect --> |ELF| ELF["ELF Parser"]
    Detect --> |Mach-O| MachO["Mach-O Parser"]
    Detect --> |PE| PE["PE Parser"]
    Detect --> |WebAssembly| WASM["WebAssembly Parser"]
    
    ELF --> Process["ProcessFile()"]
    MachO --> Process
    PE --> Process
    WASM --> Process
    
    Process --> |Segments| SegmentSink["RangeSink (segments)"]
    Process --> |Sections| SectionSink["RangeSink (sections)"]
    Process --> |Symbols| SymbolSink["RangeSink (symbols)"]
    Process --> |Debug Info| DebugSink["RangeSink (debug info)"]
    
    SegmentSink --> Maps["DualMap Collection"]
    SectionSink --> Maps
    SymbolSink --> Maps
    DebugSink --> Maps
    
    Maps --> Analysis["Size Analysis"]
```

Sources: [src/bloaty.cc:1553-1575](), [src/bloaty.h:293-298]()

### Factory Methods for ObjectFile Creation

Bloaty provides factory functions to create the appropriate `ObjectFile` implementation for a given file:

```cpp
std::unique_ptr<ObjectFile> TryOpenELFFile(std::unique_ptr<InputFile>& file);
std::unique_ptr<ObjectFile> TryOpenMachOFile(std::unique_ptr<InputFile>& file);
std::unique_ptr<ObjectFile> TryOpenWebAssemblyFile(std::unique_ptr<InputFile>& file);
std::unique_ptr<ObjectFile> TryOpenPEFile(std::unique_ptr<InputFile>& file);
std::unique_ptr<ObjectFile> TryOpenSourceMapFile(
    std::unique_ptr<InputFile>& file, std::string build_id);
```

These are called in sequence until one returns a non-null value, indicating successful detection and loading of the file format.

Sources: [src/bloaty.cc:1553-1575](), [src/bloaty.h:293-298]()

## Processing Flow

When Bloaty analyzes a binary file, it follows this sequence:

1. Open the file using the appropriate `InputFile` implementation
2. Detect the file format and create the appropriate `ObjectFile` implementation
3. Create `RangeSink` instances for each data source to be analyzed
4. Call `ProcessFile()` on the `ObjectFile`, passing the vector of `RangeSink` pointers
5. Each `ObjectFile` implementation scans its specific format structures and calls appropriate methods on the `RangeSink` objects to record ranges
6. The `RangeSink` objects populate their associated `DualMap` objects
7. After processing is complete, the maps are used to compute the size rollup

This architecture allows Bloaty to have a unified approach to size analysis while supporting a wide variety of binary formats.

```mermaid
sequenceDiagram
    participant Bloaty as "Bloaty"
    participant Factory as "InputFileFactory"
    participant ObjectDetector as "ObjectFile Detection"
    participant ObjectImpl as "ObjectFile Implementation"
    participant Sinks as "RangeSinks"
    participant Maps as "DualMaps"
    participant Rollup as "Size Rollup"
    
    Bloaty->>Factory: OpenFile(filename)
    Factory->>Bloaty: InputFile
    Bloaty->>ObjectDetector: TryOpen* functions
    ObjectDetector->>Bloaty: Appropriate ObjectFile impl
    
    Bloaty->>Sinks: Create RangeSink for each data source
    Bloaty->>ObjectImpl: ProcessFile(sinks)
    
    loop For each structure in file
        ObjectImpl->>Sinks: AddRange/AddVMRange/AddFileRange
        Sinks->>Maps: Update maps with labeled ranges
    end
    
    Bloaty->>Maps: ComputeRollup()
    Maps->>Rollup: Add sizes to rollup
    Rollup->>Bloaty: RollupOutput with size analysis
```

Sources: [src/bloaty.cc:1740-1797](), [src/bloaty.cc:1814-1833]()

## Debugging Features

`RangeSink` includes several debugging capabilities:

- **Verbose Mode**: Prints detailed information about the ranges being added
- **Debug VM Address**: Tracks specific VM addresses for debugging
- **Debug File Offset**: Tracks specific file offsets for debugging
- **Raw Map Dumping**: Can print the entire VM and file maps for inspection

These features help when investigating issues with binary parsing or size analysis.

Sources: [src/bloaty.cc:1092-1167](), [src/bloaty.cc:1823-1833]()

## Summary

The `RangeSink` and `ObjectFile` components form the core of Bloaty's binary parsing and analysis system:

- `ObjectFile` provides a common interface for different binary formats
- Format-specific implementations handle the details of each binary format
- `RangeSink` collects mapping information between VM addresses and file offsets
- The resulting maps enable Bloaty to perform detailed size analysis across multiple domains

This architecture allows Bloaty to:
1. Support a wide variety of binary formats
2. Provide consistent analysis across different formats
3. Map between VM and file representations of the same data
4. Associate size information with meaningful labels from the binary

Sources: [src/bloaty.h:112-234](), [src/bloaty.h:261-291](), [src/bloaty.cc:1079-1406](), [src/bloaty.cc:1553-1575]()

---

# Page: Address Space Translation

# Address Space Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bloaty.h](src/bloaty.h)
- [src/range_map.cc](src/range_map.cc)
- [src/range_map.h](src/range_map.h)
- [tests/range_map_test.cc](tests/range_map_test.cc)
- [tests/testdata/fuzz_corpus/a4da3e6bc07539aece56d12b2e15b89edd842fd8](tests/testdata/fuzz_corpus/a4da3e6bc07539aece56d12b2e15b89edd842fd8)

</details>



This document explains how Bloaty McBloatface translates between different address spaces in binary files. Binary files contain two primary address spaces: Virtual Memory (VM) addresses (where code and data will be loaded when executed) and File Offsets (where the corresponding bytes are stored in the file). These address spaces often have different layouts, and translation between them is essential for accurate binary size analysis.

For information about the specific data sources that make use of this translation system, see [Rollup and Data Presentation](#2.3).

## Core Components

Address space translation in Bloaty is handled by two primary components:

1. **RangeMap**: Maps ranges of addresses to labels
2. **DualMap**: Contains two RangeMaps - one for VM addresses and one for file offsets

```mermaid
classDiagram
    class DualMap {
        RangeMap vm_map
        RangeMap file_map
    }
    
    class RangeMap {
        +AddRange(addr, size, label)
        +AddDualRange(addr, size, otheraddr, label)
        +Translate(addr, translated)
        +TryGetLabel(addr, label)
        -Map mappings_
    }
    
    class RangeSink {
        +AddRange(analyzer, name, vmaddr, vmsize, fileoff, filesize)
        +AddFileRange(analyzer, name, fileoff, filesize)
        +AddVMRange(analyzer, name, vmaddr, vmsize, name)
        +TranslateFileToVM(ptr)
        +TranslateVMToFile(address)
        -DualMap* translator_
        -vector outputs_
    }
    
    DualMap *-- RangeMap : contains
    RangeSink --> DualMap : uses
```

Sources: [src/bloaty.h:322-325](), [src/bloaty.h:110-234](), [src/range_map.h:46-248]()

## Address Spaces in Binary Files

In binary analysis, Bloaty needs to work with different address spaces:

```mermaid
flowchart TD
    subgraph "Binary File"
        FileLayout["File Layout"]
        VMLayout["VM Layout"]
        
        FileLayout -- "translate to" --> VMLayout
        VMLayout -- "translate to" --> FileLayout
    end
    
    subgraph "Address Spaces"
        FileOffsets["File Offsets\n(where bytes are stored in file)"]
        VMAddresses["VM Addresses\n(where bytes are loaded in memory)"]
    end
    
    FileLayout --- FileOffsets
    VMLayout --- VMAddresses
```

Sources: [src/bloaty.h:110-134](), [src/range_map.h:20-26]()

## The RangeMap Class

`RangeMap` is the core data structure for mapping address ranges to labels. It maintains a map of address ranges to entries containing a label and optional translation information.

### Key RangeMap Operations

- **AddRange**: Adds a range with no translation
- **AddDualRange**: Adds a range with translation to another address space
- **Translate**: Translates an address to its corresponding address in another domain
- **TryGetLabel**: Looks up the label for a given address

```mermaid
flowchart TD
    subgraph "RangeMap Operations"
        AddRange["AddRange(addr, size, label)"]
        AddDualRange["AddDualRange(addr, size, otheraddr, label)"]
        Translate["Translate(addr, translated)"]
        TryGetLabel["TryGetLabel(addr, label)"]
    end
    
    AddRange --> Map["Internal Map\n{addr → Entry}"]
    AddDualRange --> Map
    Map --> Translate
    Map --> TryGetLabel
    
    subgraph "Entry Structure"
        Label["label: string"]
        Size["size: uint64_t"]
        OtherStart["other_start: uint64_t"]
    end
```

Sources: [src/range_map.h:46-248](), [src/range_map.cc:146-153](), [src/range_map.cc:181-243](), [src/range_map.cc:87-95]()

## The DualMap Structure

`DualMap` is a simple structure that contains two `RangeMap` instances:

```cpp
struct DualMap {
  RangeMap vm_map;
  RangeMap file_map;
};
```

One `RangeMap` (`vm_map`) is for virtual memory addresses, and the other (`file_map`) is for file offsets. This structure enables bidirectional translation between the two address spaces.

Sources: [src/bloaty.h:322-325]()

## Address Translation Process

### Basic Translation Flow

```mermaid
sequenceDiagram
    participant Source as "Data Source"
    participant Sink as "RangeSink"
    participant DM as "DualMap"
    participant VMMap as "vm_map (RangeMap)"
    participant FileMap as "file_map (RangeMap)"
    
    Source->>Sink: AddRange(analyzer, name, vmaddr, vmsize, fileoff, filesize)
    Sink->>DM: Multiple outputs may receive this data
    Sink->>VMMap: AddRange(vmaddr, vmsize, name) 
    Sink->>FileMap: AddRange(fileoff, filesize, name)
    
    Note over VMMap,FileMap: Both maps now contain the same label at different address ranges
    
    Source->>Sink: TranslateFileToVM(ptr)
    Sink->>DM: translator_->Translate(file_addr, &vm_addr)
    DM->>FileMap: Find containing range
    FileMap-->>DM: Return translation data
    DM-->>Sink: Translated VM address
    Sink-->>Source: Translated VM address
```

Sources: [src/bloaty.h:132-138](), [src/bloaty.h:204-206](), [src/range_map.cc:87-95]()

### Translation Implementation

The actual translation occurs when a `RangeMap` is given an address and returns the corresponding address in the other domain. This is implemented in the `Translate` method:

```cpp
bool RangeMap::Translate(uint64_t addr, uint64_t* translated) const {
  auto iter = FindContaining(addr);
  if (iter == mappings_.end() || !iter->second.HasTranslation()) {
    return false;
  } else {
    *translated = TranslateWithEntry(iter, addr);
    return true;
  }
}
```

The `TranslateWithEntry` function calculates the translated address using the following formula:
```cpp
return addr - iter->first + iter->second.other_start;
```

Sources: [src/range_map.cc:87-95](), [src/range_map.cc:24-28]()

## How Translation Data Is Populated

Translation mappings are created using `AddDualRange`, which adds a range with information about the corresponding range in the other address space:

```mermaid
flowchart TD
    Start["AddDualRange(addr, size, otheraddr, label)"] --> CheckSize["Is size > 0?"]
    CheckSize -- Yes --> FindEntry["Find existing or adjacent entry"]
    CheckSize -- No --> End["Return (no-op)"]
    
    FindEntry --> UnknownSize["Is size unknown?"]
    
    UnknownSize -- Yes --> AddUnknown["Add entry with unknown size"]
    UnknownSize -- No --> Loop["Process range in chunks"]
    
    Loop --> CheckOverlap["Check for overlapping entries"]
    CheckOverlap --> AddEntry["Add new entry with translation info"]
    AddEntry --> End
```

Sources: [src/range_map.cc:181-243](), [src/range_map.h:55-61]()

## RangeSink's Role in Translation

The `RangeSink` class is the primary interface for data sources to add labeled ranges and perform translations. It maintains a pointer to a `DualMap` that serves as a translator between address spaces.

### Key Methods

- **AddRange**: Adds a range to both VM and file maps
- **AddFileRange**: Adds a range to only the file map
- **AddVMRange**: Adds a range to only the VM map
- **TranslateFileToVM**: Translates a file offset to a VM address
- **TranslateVMToFile**: Translates a VM address to a file offset

```mermaid
flowchart LR
    subgraph "RangeSink Methods"
        AddRange["AddRange(analyzer, name, vmaddr, vmsize, fileoff, filesize)"]
        AddFileRange["AddFileRange(analyzer, name, fileoff, filesize)"]
        AddVMRange["AddVMRange(analyzer, name, vmaddr, vmsize, name)"]
        TranslateFile["TranslateFileToVM(ptr)"]
        TranslateVM["TranslateVMToFile(address)"]
    end
    
    subgraph "Internal Components"
        Translator["translator_: DualMap*"]
        Outputs["outputs_: vector<pair<DualMap*, NameMunger*>>"]
    end
    
    AddRange --> Outputs
    AddFileRange --> Outputs
    AddVMRange --> Outputs
    TranslateFile --> Translator
    TranslateVM --> Translator
```

Sources: [src/bloaty.h:110-234](), [src/bloaty.h:132-138](), [src/bloaty.h:204-206]()

## Practical Example

Consider an ELF binary with the following layout:

```mermaid
flowchart TB
    subgraph "File Layout"
        FileHeader["ELF Header\nOffset: 0x0"]
        ProgHeaders["Program Headers\nOffset: 0x40"]
        TextSection[".text Section\nOffset: 0x1000"]
        DataSection[".data Section\nOffset: 0x2000"]
    end
    
    subgraph "VM Layout (After Loading)"
        VMTextSection[".text Section\nVM Addr: 0x400000"]
        VMDataSection[".data Section\nVM Addr: 0x600000"]
    end
    
    FileHeader --> ProgHeaders --> TextSection --> DataSection
    
    TextSection -.- VMTextSection
    DataSection -.- VMDataSection
```

In this example:
- The `.text` section exists at file offset 0x1000 but is loaded at VM address 0x400000
- The `.data` section exists at file offset 0x2000 but is loaded at VM address 0x600000

Bloaty would populate the translation mappings like this:

```
DualMap.vm_map:
  [0x400000, 0x400000 + size_of_text]: ".text"
  [0x600000, 0x600000 + size_of_data]: ".data"

DualMap.file_map:
  [0x1000, 0x1000 + size_of_text]: ".text"
  [0x2000, 0x2000 + size_of_data]: ".data"
```

With these mappings, Bloaty can translate addresses between domains:
- TranslateFileToVM(0x1100) would return 0x400100
- TranslateVMToFile(0x600100) would return 0x2100

Sources: [src/bloaty.h:132-138](), [src/bloaty.h:204-206](), [src/range_map.cc:87-95]()

## Usage in Binary Analysis

Address space translation is critical for:

1. **Symbol Resolution**: Mapping symbols from their VM addresses to file offsets
2. **Disassembly**: Correctly interpreting instruction addresses
3. **Debug Information**: Processing debug info that references VM addresses
4. **Size Analysis**: Ensuring accurate accounting of binary sections

Each binary format (ELF, Mach-O, PE, WebAssembly) has its own specific mapping between VM and file layouts, which the format-specific parsers handle before passing the translated ranges to the core analysis system.

Sources: [src/bloaty.h:260-291](), [src/bloaty.h:110-138]()

---

# Page: Rollup and Data Presentation

# Rollup and Data Presentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bloaty.cc](src/bloaty.cc)
- [src/bloaty.h](src/bloaty.h)

</details>



This document explains how Bloaty McBloatface aggregates and presents size information for binaries. It covers the `Rollup` and `RollupOutput` classes, which are responsible for collecting size data hierarchically and formatting it for presentation to the user. For information about how Bloaty maps between VM addresses and file offsets, see [Address Space Translation](#2.2).

## Overview

Bloaty analyzes binary files and provides a hierarchical breakdown of size information across different data sources (sections, symbols, etc.). The `Rollup` class accumulates this size data and organizes it into a tree structure, while the `RollupOutput` class formats this data for presentation.

### Rollup Data Structure

```mermaid
classDiagram
    class "Rollup" {
        -int64_t vm_total_
        -int64_t file_total_
        -int64_t filtered_vm_total_
        -int64_t filtered_file_total_
        -const ReImpl* filter_regex_
        -ChildMap children_
        +AddSizes(names, size, is_vmsize)
        +Add(other)
        +AddEntriesFrom(other)
        +SetFilterRegex(regex)
        +CreateRollupOutput(options, output)
        +CreateDiffModeRollupOutput(base, options, output)
    }
    
    class "ChildMap" {
        Map of string to Rollup*
    }
    
    class "RollupOutput" {
        -std::vector<std::string> source_names_
        -RollupRow toplevel_row_
        -std::string disassembly_
        -bool diff_mode_
        +Print(options, out)
        +PrettyPrint(options, out)
        +PrintToCSV(out, tabs, csvDiff)
    }
    
    class "RollupRow" {
        +std::string name
        +DomainSizes size
        +DomainSizes filtered_size
        +DomainSizes old_size
        +int64_t other_count
        +int64_t sortkey
        +double vmpercent
        +double filepercent
        +std::vector<RollupRow> sorted_children
    }
    
    Rollup *-- "ChildMap" : contains
    "ChildMap" o-- "Rollup" : references
    RollupOutput *-- "RollupRow" : contains
    "RollupRow" *-- "RollupRow" : contains children
```

Sources: [src/bloaty.cc:224-446](), [src/bloaty.h:342-440]()

## The Rollup Class

The `Rollup` class is the core data structure for aggregating size information. It maintains a hierarchy of labeled size entries, supporting both VM address sizes and file offset sizes.

### Key Properties

- Tracks both VM and file sizes separately (`vm_total_`, `file_total_`)
- Maintains filtered totals for VM and file sizes (`filtered_vm_total_`, `filtered_file_total_`)
- Organizes data in a hierarchical tree structure using the `children_` map
- Supports filtering via regex patterns

### Size Aggregation Process

```mermaid
flowchart TD
    subgraph "Size Collection"
        A["Input Data\n(name, size, domain)"] --> B["Rollup.AddSizes()"]
        B --> C{"Is Size Filtered?"}
        C -->|"Yes"| D["Add to filtered_*_total_"]
        C -->|"No"| E["Add to *_total_"]
        E --> F["Add to children_ hierarchy"]
    end
    
    subgraph "Output Generation"
        G["CreateRollupOutput()"] --> H["Sort children by size"]
        H --> I["Limit rows per level"]
        I --> J["Create [Other] rows"]
        J --> K["Calculate percentages"]
        K --> L["Build RollupOutput"]
    end
```

Sources: [src/bloaty.cc:342-380](), [src/bloaty.cc:402-422]()

### Size Calculation Flow

When you add sizes to the `Rollup`, they flow through these steps:

1. Check against filter regex (if set)
2. Add to appropriate total (VM/file)
3. Recursively add to the hierarchical tree structure
4. During output creation, sort entries and collapse excess entries into "[Other]"

The `AddInternal` method handles this logic, recursively adding sizes to the appropriate place in the hierarchy:

```
AddSizes → AddInternal → recursively traverse hierarchy
```

Sources: [src/bloaty.cc:342-380]()

## Filtering and Sorting

### Filtering

The `Rollup` class supports filtering through the `SetFilterRegex` method. When a filter is set:

1. Each data region is checked against the regex
2. If no match is found, the size is added to `filtered_*_total_` but not to the main hierarchy
3. Filtered sizes are reported separately in the output

### Sorting and Row Limiting

During output generation, `Rollup` sorts the entries and limits the number of rows displayed per level:

1. Sort entries by size (VM, file, or both depending on configuration)
2. Keep only the top N entries (specified by `max_rows_per_level`)
3. Aggregate remaining entries into an "[Other]" row
4. Calculate percentages for each row

Sources: [src/bloaty.cc:445-580]()

## The RollupOutput Class

The `RollupOutput` class takes the aggregated size data from `Rollup` and formats it for display.

### Output Format Hierarchy

```mermaid
flowchart TD
    A["RollupOutput"] --> B{"Output Format"}
    B -->|"Pretty Print"| C["Human-readable\nhierarchical table"]
    B -->|"CSV"| D["Comma-separated\nvalues"]
    B -->|"TSV"| E["Tab-separated\nvalues"]
    
    C --> F["Top-level entries"]
    F --> G["Child entries\n(indented)"]
    
    D --> H["Header row\nwith data sources"]
    H --> I["Data rows\nwith full path"]
    
    E --> J["Similar to CSV\nbut tab-delimited"]
```

Sources: [src/bloaty.cc:690-887](), [src/bloaty.h:396-440]()

### RollupRow Structure

Each row in the output is represented by a `RollupRow` structure:

| Field | Purpose |
|-------|---------|
| `name` | Label for this size entry |
| `size` | Current VM and file sizes |
| `old_size` | Previous sizes (for diff mode) |
| `filtered_size` | Sizes that were filtered out |
| `vmpercent`/`filepercent` | Percentage of total size |
| `other_count` | Number of entries collapsed into this row (for [Other] rows) |
| `sorted_children` | Child entries under this row |

Sources: [src/bloaty.h:349-374]()

## Pretty Print Format

The pretty-print format is the default output format, designed for human readability:

```
    FILE SIZE        VM SIZE    
 --------------  -------------- 
   93.3%  3.02M   93.3%  3.02M  Unmapped
      38.2%  1.16M   38.2%  1.16M  .debug_info
      23.9%   740k   23.9%   740k  .debug_str
      12.1%   374k   12.1%   374k  .debug_pubnames
      [Other entries...]
    6.7%   222k    6.7%   222k  LOAD [R E]
      61.0%   135k   61.0%   135k  .text
      21.4%  47.5k   21.4%  47.5k  .rodata
      [Other entries...]
 100.0%  3.24M  100.0%  3.24M  TOTAL
```

Key formatting features:
- Size values are presented in human-readable format (KB, MB, etc.)
- Percentages show relative contribution to total size
- Indentation indicates hierarchy
- Both VM and file sizes are shown by default (configurable)

Sources: [src/bloaty.cc:772-827]()

## CSV/TSV Output Format

For machine-readable output, Bloaty supports CSV and TSV formats:

```
sections,symbols,vmsize,filesize
Unmapped,.debug_info,1214368,1214368
Unmapped,.debug_str,757850,757850
[Additional entries...]
```

In diff mode, additional columns show the old sizes and the calculated differences.

Sources: [src/bloaty.cc:829-887]()

## Difference Mode

Bloaty supports comparing two files through "diff mode":

```mermaid
flowchart LR
    A["Base File\nRollup"] --> C["CreateDiffModeRollupOutput()"]
    B["Target File\nRollup"] --> C
    C --> D["Calculate Size Differences"]
    D --> E["Add Percentage Changes"]
    E --> F["Format for Output"]
    F --> G["Diff Output\nShowing Changes"]
```

In diff mode:
- Size values show the difference between the base and target files
- Percentages show relative change from the base size
- Special indicators mark new ([NEW]) and deleted ([DEL]) entries

Sources: [src/bloaty.cc:402-422](), [src/bloaty.cc:658-687]()

## Integration with the Rest of Bloaty

The Rollup and RollupOutput classes integrate with the rest of Bloaty as follows:

```mermaid
flowchart TD
    A["ObjectFile\nParsers"] --> B["RangeSink"]
    B --> C["DualMap"]
    C --> D["RangeMap"]
    D --> E["Rollup.AddSizes()"]
    E --> F["Rollup.CreateRollupOutput()"]
    F --> G["RollupOutput.Print()"]
    G --> H["User Display"]
```

Sources: [src/bloaty.cc:1738-1921]()

The flow is:
1. Binary parsers extract size information by data source
2. Size information is collected in `RangeSink` instances
3. `RangeMap` and `DualMap` translate between VM and file addresses
4. `Rollup.AddSizes()` aggregates size data hierarchically
5. `Rollup.CreateRollupOutput()` prepares data for display
6. `RollupOutput.Print()` formats data according to output options

## Advanced Output Options

Bloaty provides several options for customizing the output:

| Option | Effect |
|--------|--------|
| `--domain=vm` | Show only VM sizes |
| `--domain=file` | Show only file sizes |
| `--domain=both` | Show both VM and file sizes (default) |
| `-n NUM` | Number of rows to show per level (default: 20) |
| `-s vm/file/both` | Sort by VM size, file size, or both |
| `-w` | Wide output (don't truncate labels) |
| `--source-filter=PATTERN` | Filter entries by regex pattern |

Sources: [src/bloaty.cc:1965-2265]()

The output format is controlled through the `OutputOptions` structure, which includes settings for format type, column width, and domains to show.

---

# Page: Binary Format Support

# Binary Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/using.md](doc/using.md)
- [regen-readme.py](regen-readme.py)
- [src/bloaty.h](src/bloaty.h)
- [src/bloaty_package.bloaty](src/bloaty_package.bloaty)
- [tests/README.md](tests/README.md)

</details>



This page provides an overview of the different binary file formats that Bloaty McBloatface can analyze. Bloaty supports multiple binary formats used across various operating systems and platforms, allowing it to perform size analysis on a wide range of binaries.

For information on how Bloaty processes debug information within these formats, see [Debug Information Processing](#4).

## Supported Binary Formats

Bloaty currently supports the following binary formats:

| Format | Description | Status | Primary OS/Platform |
|--------|-------------|--------|---------------------|
| ELF | Executable and Linkable Format | Fully supported | Linux/Unix |
| Mach-O | Mach Object | Fully supported | macOS/iOS |
| PE/COFF | Portable Executable/Common Object File Format | Experimental | Windows |
| WebAssembly | WASM binary format | Experimental | Web |
| Source Maps | Mapping between compiled code and source | For WebAssembly | Web |

Sources: [README.md:45-47]()

## Architecture Overview

Bloaty implements a format-agnostic analysis system through a common interface that each file format parser implements. This design allows for consistent data extraction regardless of the underlying binary format.

### Format Implementation Hierarchy

```mermaid
classDiagram
    class ObjectFile {
        <<abstract>>
        +GetBuildId() string
        +ProcessFile(sinks) void
        +GetDisassemblyInfo(...) bool
        -file_data_ InputFile*
        -debug_file_ ObjectFile*
    }
    class ELFFile {
        +GetBuildId() string
        +ProcessFile(sinks) void
        +GetDisassemblyInfo(...) bool
    }
    class MachOFile {
        +GetBuildId() string
        +ProcessFile(sinks) void
        +GetDisassemblyInfo(...) bool
    }
    class WebAssemblyFile {
        +GetBuildId() string
        +ProcessFile(sinks) void
        +GetDisassemblyInfo(...) bool
    }
    class PEFile {
        +GetBuildId() string
        +ProcessFile(sinks) void
        +GetDisassemblyInfo(...) bool
    }
    class SourceMapFile {
        +GetBuildId() string
        +ProcessFile(sinks) void
        +GetDisassemblyInfo(...) bool
    }
    
    ObjectFile <|-- ELFFile
    ObjectFile <|-- MachOFile
    ObjectFile <|-- WebAssemblyFile
    ObjectFile <|-- PEFile
    ObjectFile <|-- SourceMapFile
```

Sources: [src/bloaty.h:260-291]()

The `ObjectFile` abstract class defines the interface that all format-specific implementations must follow. Each format parser derives from this base class and implements the following key methods:

1. `GetBuildId()`: Returns a unique identifier for the binary, used to match with separate debug files
2. `ProcessFile()`: Parses the file and pushes data to the appropriate sinks
3. `GetDisassemblyInfo()`: Provides information needed for disassembly features

## Format Detection

When a binary is analyzed, Bloaty attempts to detect its format by trying each parser in sequence until one succeeds.

```mermaid
flowchart TD
    A["InputFile"] --> B["TryOpenELFFile()"]
    B -->|Success| C["ELFFile"]
    B -->|Failure| D["TryOpenMachOFile()"]
    D -->|Success| E["MachOFile"]
    D -->|Failure| F["TryOpenWebAssemblyFile()"]
    F -->|Success| G["WebAssemblyFile"]
    F -->|Failure| H["TryOpenPEFile()"]
    H -->|Success| I["PEFile"]
    H -->|Failure| J["TryOpenSourceMapFile()"]
    J -->|Success| K["SourceMapFile"]
    J -->|Failure| L["Unsupported Format Error"]
```

Sources: [src/bloaty.h:293-298]()

The format detection functions perform signature checks to determine if a file matches a specific format:

- `TryOpenELFFile`: Checks for the ELF magic number (`0x7F 'E' 'L' 'F'`)
- `TryOpenMachOFile`: Checks for Mach-O signatures (`MH_MAGIC` or `MH_MAGIC_64`)
- `TryOpenWebAssemblyFile`: Looks for the WASM magic number (`\0asm`)
- `TryOpenPEFile`: Checks for the PE signature (`MZ` header and PE pointer)
- `TryOpenSourceMapFile`: Parses the provided source map format

## Processing Binary Data

Once the appropriate format parser has been determined, Bloaty processes the binary through a series of data sources that extract different aspects of the binary structure.

```mermaid
flowchart TD
    subgraph Format["Format-Specific Processing"]
        ELF["ELF Processing"]
        MachO["Mach-O Processing"]
        PE["PE Processing"]
        WASM["WebAssembly Processing"]
    end
    
    subgraph DataSources["Data Sources"]
        Segments["segments"]
        Sections["sections"]
        Symbols["symbols"]
        CompileUnits["compileunits"]
        Inlines["inlines"]
        InputFiles["inputfiles"]
        ARMembers["armembers"]
    end
    
    subgraph DebugInfo["Debug Information"]
        DWARF["DWARF Parsing"]
        DsymInfo["dSYM Info"]
        PDB["PDB Data"]
        SourceMap["Source Maps"]
    end
    
    Format --> DataSources
    ELF --> DWARF
    MachO --> DsymInfo
    PE --> PDB
    WASM --> SourceMap
    
    DataSources --> RangeSink["RangeSink"]
    DebugInfo --> RangeSink
    RangeSink --> DualMap["DualMap"]
    DualMap --> Rollup["Size Rollup"]
```

Sources: [src/bloaty.h:52-67](), [src/bloaty.h:272]()

### Common Data Processing Flow

Regardless of the binary format, Bloaty follows a common processing flow:

1. The format-specific `ObjectFile` implementation extracts structural data (segments, sections, symbols)
2. Debug information is read if available (DWARF, dSYM, PDB, source maps)
3. Data is pushed to `RangeSink` objects which collect and organize the information
4. The `DualMap` structure maps between VM addresses and file offsets
5. Size information is rolled up into a hierarchical report

## ELF Format Support

The ELF (Executable and Linkable Format) is the standard binary format on Linux and many Unix-like systems. Bloaty provides comprehensive analysis of ELF files including sections, segments, symbols, and DWARF debug information.

### ELF Structure Processing

Bloaty can analyze several aspects of an ELF file:

- **Segments**: The loadable parts of the program (like `.text`, `.data`)
- **Sections**: Finer-grained division of the binary
- **Symbols**: Functions and variables defined in the binary
- **Debug information**: DWARF data embedded in `.debug_*` sections

### ELF Debug Information

For ELF files, Bloaty supports reading debug information from the binary itself or from separate debug files. When using separate debug files, build IDs are used to ensure the correct match between the binary and debug file.

Note that when using clang, you need to explicitly enable build ID generation with `-Wl,--build-id`.

Sources: [doc/using.md:301-316]()

## Mach-O Format Support

Mach-O is the binary format used by macOS and iOS operating systems. Bloaty supports analyzing Mach-O files, including their unique segment/section structure and debug information.

### Mach-O Structure

Mach-O files organize code and data into segments (like `__TEXT`, `__DATA`), which contain sections. Bloaty can analyze both segments and sections in Mach-O files.

### Mach-O Debug Information

Unlike ELF, Mach-O typically stores debug information in separate `.dSYM` files, which can be generated using the `dsymutil` tool. Bloaty supports reading these separate debug files using the `--debug-file` option, matching them with the original binary via build IDs.

Sources: [doc/using.md:318-331]()

## WebAssembly Support

WebAssembly (WASM) is a binary instruction format for a stack-based virtual machine, primarily used for web applications. Bloaty's support for WebAssembly is experimental.

### WebAssembly Analysis Features

Bloaty can analyze WebAssembly sections such as:
- Code section (containing function bodies)
- Data section (containing initialized memory data)
- Custom sections (including source maps)

### WebAssembly Source Maps

For WebAssembly files, Bloaty provides special support for source maps, which map compiled WASM code back to the original source files. This allows data sources like `compileunits` and `inlines` to work with WebAssembly.

To use source maps with WebAssembly, you need to provide the source map file using the `--source-map` option. For WASM, the ID can be taken from the `sourceMappingURL` section of the binary.

Sources: [doc/using.md:853-877]()

## PE/COFF Format Support

The PE (Portable Executable) format is used primarily on Windows systems. Bloaty's support for PE files is experimental.

### PE File Structure

PE files contain:
- Headers describing the file structure
- Sections containing code and data
- An optional symbol table
- Debug information (typically in separate PDB files)

Bloaty can analyze PE file sections and extract basic symbol information, but support for PDB debug files is limited.

## Relationship with Other Subsystems

The binary format support interacts with several other parts of Bloaty:

```mermaid
flowchart TB
    BinaryFormats["Binary Format Support"] --> RangeSink["RangeSink\n(Data Collection)"]
    BinaryFormats --> DWARF["Debug Information\nProcessing"]
    BinaryFormats --> Disassembly["Disassembly\nFeatures"]
    
    RangeSink --> DualMap["DualMap\n(Address Mapping)"]
    DualMap --> Rollup["Size Rollup and\nPresentation"]
    
    InputFiles["Input Files"] --> BinaryFormats
    SourceMaps["Source Maps"] --> BinaryFormats
```

Sources: [src/bloaty.h:110-234](), [src/bloaty.h:318-337]()

## Format Implementation Details

Each binary format has a dedicated implementation file:

1. ELF: Implemented in `src/elf.cc`
2. Mach-O: Implemented in `src/macho.cc`
3. WebAssembly: Implemented in `src/webassembly.cc`
4. PE/COFF: Implemented in `src/pe.cc`
5. Source Maps: Implemented in `src/source_map.h`

The format-specific implementations handle the unique aspects of each binary format while adhering to the common `ObjectFile` interface, allowing Bloaty to provide consistent analysis capabilities across formats.

Sources: [src/bloaty.h:293-298]()

---

# Page: ELF File Processing

# ELF File Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/elf.cc](src/elf.cc)
- [tests/dwarf/range_lists/base-addr-selection.test](tests/dwarf/range_lists/base-addr-selection.test)
- [tests/elf/sections/empty-bin-64.test](tests/elf/sections/empty-bin-64.test)
- [tests/elf/sections/musl-static-bin.test](tests/elf/sections/musl-static-bin.test)
- [tests/elf/sections/normal-obj.test](tests/elf/sections/normal-obj.test)
- [tests/lit.site.cfg.in](tests/lit.site.cfg.in)

</details>



This page documents how Bloaty McBloatface parses and analyzes ELF (Executable and Linkable Format) binary files, which are commonly used on Linux and Unix-like systems. It covers the ELF-specific data structures, parsing logic, and how file ranges are mapped to memory addresses during analysis.

For information about other binary formats supported by Bloaty, see [Mach-O File Processing](#3.2), [WebAssembly Processing](#3.3), and [PE File Processing](#3.4).

## ELF File Format Overview

The Executable and Linkable Format (ELF) is a common standard file format for executables, object code, shared libraries, and core dumps. Bloaty parses ELF files to extract information about sections, segments, and symbols to provide detailed size breakdowns.

```mermaid
graph TD
    subgraph "ELF File Structure"
        ELFHeader["ELF Header\n- File type\n- Machine type\n- Entry point"]
        ProgramHeaders["Program Headers (Segments)\n- Loadable code/data\n- Used by loader"]
        Sections["Sections\n- .text, .data, .bss, etc\n- Used by linker"]
        SymbolTables["Symbol Tables\n- .symtab, .dynsym\n- Function/variable names"]
        StringTables["String Tables\n- .strtab, .dynstr\n- Name strings"]
        
        ELFHeader --> ProgramHeaders
        ELFHeader --> Sections
        Sections --> SymbolTables
        Sections --> StringTables
        SymbolTables --> StringTables
    end
```

Sources: [src/elf.cc:66-520]()

## ELF Processing Architecture

Bloaty's ELF support is implemented in the `ElfFile` class, which provides methods to parse and extract information from ELF files. The class handles both 32-bit and 64-bit ELF files, and deals with endianness issues transparently.

```mermaid
classDiagram
    class ElfFile {
        -string_view data_
        -bool is_64bit_
        -bool is_native_endian_
        -Elf64_Ehdr header_
        +bool IsOpen()
        +bool is_64bit()
        +bool is_native_endian()
        +ReadSection(index, section)
        +ReadSegment(index, segment)
        +FindSectionByName(name, section)
    }
    
    class Section {
        -const ElfFile* elf_
        -Elf64_Shdr header_
        -string_view contents_
        -string_view range_
        +string_view GetName()
        +Elf64_Word GetEntryCount()
        +ReadSymbol(index, sym, file_range)
        +ReadString(index)
    }
    
    class Segment {
        -Elf64_Phdr header_
        -string_view contents_
        -string_view range_
    }
    
    class NoteIter {
        -const ElfFile* elf_
        -string_view remaining_
        -string_view name_
        -string_view descriptor_
        -uint32_t type_
        -bool done_
        +Next()
        +bool IsDone()
    }
    
    ElfFile *-- Section
    ElfFile *-- Segment
    Section o-- NoteIter
```

Sources: [src/elf.cc:66-230](), [src/elf.cc:99-136](), [src/elf.cc:85-96](), [src/elf.cc:138-158]()

## Processing Flow

Here's how Bloaty processes ELF files to extract size and structure information:

```mermaid
flowchart TD
    Start["InputFile"] --> CheckElfOrAr{"IsArchiveFile\nor ELF?"}
    CheckElfOrAr -- "AR (.a) File" --> ProcessAR["Process AR Archive"]
    ProcessAR --> ExtractELFMembers["Extract ELF Members"]
    CheckElfOrAr -- "ELF File" --> ProcessELF["Process ELF File directly"]
    
    ExtractELFMembers --> ForEachElf["ForEachElf()\nIterate through ELF files"]
    ProcessELF --> ForEachElf
    
    ForEachElf --> ReadSections["Read Sections"]
    ForEachElf --> ReadSegments["Read Segments (PHDRs)"]
    ForEachElf --> ReadSymbols["Read Symbol Tables"]
    
    ReadSections --> AddRanges["Add ranges to RangeSink"]
    ReadSegments --> AddRanges
    ReadSymbols --> AddRanges
    
    AddRanges --> Report["Generate Size Report"]
```

Sources: [src/elf.cc:700-743](), [src/elf.cc:849-925](), [src/elf.cc:1030-1092]()

## Key Components

### ElfFile Class

The `ElfFile` class is the primary interface for parsing ELF files. It handles both 32-bit and 64-bit ELF formats and different endianness configurations.

```
ElfFile(string_view data)
├── Initialize() - Parse the ELF header
├── ReadSection(index, section) - Read a specific section
├── ReadSegment(index, segment) - Read a specific segment
└── FindSectionByName(name, section) - Find a section by its name
```

The class relies on helper template functions to handle the conversion between 32-bit and 64-bit structures, as well as endianness conversion.

Sources: [src/elf.cc:66-230](), [src/elf.cc:445-521]()

### Section and Segment Classes

The `ElfFile::Section` and `ElfFile::Segment` classes represent ELF sections and segments respectively.

- **Sections** (`.text`, `.data`, etc.) are used mainly by the linker and for debug information
- **Segments** (program headers) specify which parts of the file get loaded into memory for execution

Sources: [src/elf.cc:99-136](), [src/elf.cc:85-96](), [src/elf.cc:539-568](), [src/elf.cc:523-537]()

### Handling of Archive Files

Bloaty can process `.a` archive files (static libraries), which contain multiple ELF object files. The `ArFile` class handles this format:

```
ArFile(string_view data)
├── IsOpen() - Check if this is a valid AR file
└── MemberReader - Extract individual member files
```

The `ForEachElf` function uses this to iterate through all ELF files, whether standalone or contained in an archive.

Sources: [src/elf.cc:580-689](), [src/elf.cc:700-743]()

## Address Translation

A key challenge in ELF processing is handling different address spaces:

1. **VM addresses**: For executables and shared libraries
2. **Section-relative addresses**: For object files, where addresses are relative to their sections

Bloaty uses a special encoding for object files to map between these spaces:

```cpp
// For object files, addresses are relative to the section they live in, which
// is indicated by ndx. We split this into:
//
// - 24 bits for index (up to 16M symbols with -ffunction-sections)
// - 40 bits for address (up to 1TB section)
static uint64_t ToVMAddr(uint64_t addr, uint64_t ndx, bool is_object) {
  if (is_object) {
    if (ndx >= 1 << 24) {
      THROW("ndx overflow: too many sections");
    }
    if (addr >= ((uint64_t)1) << 40) {
      THROW("address overflow: section too big");
    }
    return (ndx << 40) | addr;
  } else {
    return addr;
  }
}
```

This allows Bloaty to use a unified addressing scheme for all ELF file types.

Sources: [src/elf.cc:750-762]()

## Data Sources

Bloaty provides several data sources for ELF files:

| Data Source | Description | Implementation |
|-------------|-------------|---------------|
| `sections` | Size breakdown by ELF section | `DoReadELFSections()` |
| `segments` | Size breakdown by ELF segment | `DoReadELFSegments()` |
| `symbols` | Size breakdown by symbol | `ReadELFSymbols()` |
| `armembers` | Size breakdown by archive member | `ForEachElf()` |

These data sources can be used in Bloaty's command-line interface to generate different views of the binary's size composition.

Sources: [src/elf.cc:1030-1092](), [src/elf.cc:1139-1201](), [src/elf.cc:849-925]()

## Special Handling

### DWARF Debug Information

Bloaty can extract and analyze DWARF debug information from ELF files. This is not directly part of the ELF format but is commonly stored in ELF sections. For more information on DWARF processing, see [DWARF Processing](#4.1).

### EH Frame

Exception handling frame information (`.eh_frame` and `.eh_frame_hdr` sections) is specially processed to extract size information about exception handling data:

```cpp
// We are looking by section name, which is a little different
// than what the loader actually does (which is find
// eh_frame_hdr from the program headers and then find eh_frame
// fde entries from there). But these section names should be
// standard enough that this approach works also.
if (section.GetName() == ".eh_frame") {
  ReadEhFrame(section.contents(), sink);
} else if (section.GetName() == ".eh_frame_hdr") {
  ReadEhFrameHdr(section.contents(), sink);
}
```

Sources: [src/elf.cc:1014-1018]()

## Example Output

Here's an example of Bloaty's output when analyzing an ELF file's sections:

```
FILE MAP:
000-040           64      [ELF Header]
040-050           16      .text
050-220          464      .data
220-535          789      .rodata
535-558           35      .comment
558-590           56      .eh_frame
590-5a8           24      .rela.eh_frame
5a8-650          168      .symtab
650-66b           27      .strtab
66b-6d8          109      .shstrtab
6d8-a18          832      [ELF Section Headers]

VM MAP:
00000000000-10000000000  1099511627776  [-- Nothing mapped --]
10000000000-1000000000b           11    .text
1000000000b-20000000000  1099511627765  [-- Nothing mapped --]
20000000000-2000000007b          123    .bss
2000000007b-30000000000  1099511627653  [-- Nothing mapped --]
30000000000-300000001c8          456    .data
300000001c8-40000000000  1099511627320  [-- Nothing mapped --]
40000000000-40000000315          789    .rodata
40000000315-70000000000  3298534882539  [-- Nothing mapped --]
70000000000-70000000038           56    .eh_frame
```

This shows both file layout (where sections are stored in the file) and virtual memory layout (where sections would be loaded in memory).

Sources: [tests/elf/sections/normal-obj.test:89-113]()

---

# Page: Mach-O File Processing

# Mach-O File Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/macho.cc](src/macho.cc)
- [tests/fuzz_target.cc](tests/fuzz_target.cc)

</details>



## Purpose and Scope

This document describes how Bloaty McBloatface processes Mach-O binary files. Mach-O (Mach Object) is the file format used for executables, object code, shared libraries, and core dumps in macOS and iOS operating systems. This document covers the detection, parsing, and analysis of Mach-O files, including how Bloaty extracts size information from various components within these files. For information about processing other file formats, see [ELF File Processing](#3.1), [WebAssembly Processing](#3.3), or [PE File Processing](#3.4).

## Mach-O File Format Overview

Mach-O files have a distinctive structure that differs from other binary formats like ELF or PE. Understanding this structure is essential to comprehend how Bloaty analyzes these files.

### Basic Structure of Mach-O Files

```mermaid
flowchart TD
    subgraph "Mach-O File Structure"
        Header["Mach-O Header\n(mach_header/mach_header_64)"]
        LoadCmds["Load Commands"]
        Segments["Segments (LC_SEGMENT/LC_SEGMENT_64)"]
        Sections["Sections"]
        SymTab["Symbol Table (LC_SYMTAB)"]
        DynSymTab["Dynamic Symbol Table (LC_DYSYMTAB)"]
        LinkedIt["LINKEDIT Data"]
        DyldInfo["Dyld Info"]
        
        Header --> LoadCmds
        LoadCmds --> Segments
        LoadCmds --> SymTab
        LoadCmds --> DynSymTab
        LoadCmds --> LinkedIt
        LoadCmds --> DyldInfo
        Segments --> Sections
    end
```

Sources: [src/macho.cc:20-28](), [src/macho.cc:118-155]()

### Fat Binaries

Mach-O supports "fat" binaries that contain code for multiple architectures in a single file:

```mermaid
flowchart TD
    subgraph "Fat Binary Structure"
        FatHeader["Fat Header\n(fat_header)"]
        FatArch1["Fat Architecture 1\n(fat_arch)"]
        FatArch2["Fat Architecture 2\n(fat_arch)"]
        FatArchN["Fat Architecture N\n(fat_arch)"]
        
        MachO1["Mach-O 1\n(e.g., for arm64)"]
        MachO2["Mach-O 2\n(e.g., for x86_64)"]
        MachON["Mach-O N\n(e.g., for i386)"]
        
        FatHeader --> FatArch1
        FatHeader --> FatArch2
        FatHeader --> FatArchN
        
        FatArch1 --> MachO1
        FatArch2 --> MachO2
        FatArchN --> MachON
    end
```

Sources: [src/macho.cc:158-173]()

## Mach-O Processing in Bloaty

### Detection and File Opening

```mermaid
flowchart LR
    Input["Input File"] --> ReadMagic["ReadMagic()"]
    ReadMagic --> CheckMagic{"Check Magic\nNumber"}
    CheckMagic -->|"MH_MAGIC/MH_MAGIC_64/FAT_CIGAM"| CreateMachO["Create MachOObjectFile"]
    CheckMagic -->|"Other"| ReturnNull["Return nullptr"]
    CreateMachO --> Return["Return ObjectFile"]
```

Sources: [src/macho.cc:42-49](), [src/macho.cc:612-624]()

Bloaty identifies Mach-O files by examining the magic number at the beginning of the file. The `TryOpenMachOFile` function checks if the file begins with one of the Mach-O magic numbers (`MH_MAGIC`, `MH_MAGIC_64`, or `FAT_CIGAM`). If it does, Bloaty creates a `MachOObjectFile` to process the file.

### Class Hierarchy

```mermaid
classDiagram
    class ObjectFile {
        <<abstract>>
        +ProcessFile(sinks)
        +GetBuildId()
        +GetDisassemblyInfo()
    }
    
    class MachOObjectFile {
        -unique_ptr~InputFile~ file_data_
        +ProcessFile(sinks)
        +GetBuildId()
        +GetDisassemblyInfo()
    }
    
    ObjectFile <|-- MachOObjectFile
```

Sources: [src/macho.cc:542-608]()

The `MachOObjectFile` class inherits from the abstract `ObjectFile` class and provides the implementation for processing Mach-O files.

### Processing Flow

```mermaid
flowchart TD
    Process["MachOObjectFile::ProcessFile()"]
    
    subgraph "Data Source Processing"
        Segments["ParseLoadCommands()\nfor segments"]
        Sections["ParseLoadCommands()\nfor sections"]
        Symbols["ParseSymbols()\nfor symbols"]
        CompileUnits["Process DWARF\nfor compile units"]
    end
    
    Process --> CheckSource{"Check Data\nSource"}
    CheckSource -->|"segments/sections"| Segments
    CheckSource -->|"symbols"| Symbols
    CheckSource -->|"compileunits"| CompileUnits
    CheckSource -->|"other"| NotSupported["Throw exception:\nNot supported"]
    
    Segments --> Fallback["AddMachOFallback()"]
    Sections --> Fallback
    Symbols --> Fallback
    CompileUnits --> Fallback
```

Sources: [src/macho.cc:565-600](), [src/macho.cc:460-476]()

The processing flow depends on the requested data source:
- For segments and sections, Bloaty calls `ParseLoadCommands()`
- For symbols, it calls `ParseSymbols()`
- For compile units, it extracts debug information and processes DWARF data
- Other data sources (like inline functions or archive members) are not supported for Mach-O

## Processing Load Commands

Load commands are the key to understanding a Mach-O file's structure. Each load command specifies a different component of the file.

```mermaid
flowchart TD
    Start["ForEachLoadCommand()"] --> ParseHeader["ParseMachOHeader()/ParseFatHeader()"]
    ParseHeader --> Iterate["Iterate through\nload commands"]
    Iterate --> CMD{"Load Command\nType"}
    
    CMD -->|"LC_SEGMENT/LC_SEGMENT_64"| Segment["ParseSegment()"]
    CMD -->|"LC_SYMTAB"| SymTab["ParseSymbolTable()"]
    CMD -->|"LC_DYSYMTAB"| DynSym["ParseDynamicSymbolTable()"]
    CMD -->|"LC_DYLD_INFO"| DyldInfo["ParseDyldInfo()"]
    CMD -->|"LC_CODE_SIGNATURE etc."| LinkedIt["ParseLinkeditCommand()"]
```

Sources: [src/macho.cc:357-394](), [src/macho.cc:396-400]()

Bloaty processes each load command according to its type, extracting relevant information for size analysis:

| Load Command Type | Processing Function | Description |
|-------------------|---------------------|-------------|
| LC_SEGMENT / LC_SEGMENT_64 | ParseSegment() | Processes memory segments and sections |
| LC_SYMTAB | ParseSymbolTable() | Processes symbol table |
| LC_DYSYMTAB | ParseDynamicSymbolTable() | Processes dynamic symbol table |
| LC_DYLD_INFO / LC_DYLD_INFO_ONLY | ParseDyldInfo() | Processes dynamic loader information |
| LC_CODE_SIGNATURE | ParseLinkeditCommand() | Processes code signatures |
| Other LINKEDIT commands | ParseLinkeditCommand() | Processes various LINKEDIT data |

Sources: [src/macho.cc:291-355]()

## Data Sources

### Segments and Sections

```mermaid
flowchart LR
    subgraph "Segment Structure"
        Segment["segment_command/\nsegment_command_64"]
        Sect1["section/section_64\n#1"]
        Sect2["section/section_64\n#2"]
        SectN["section/section_64\n#N"]
        
        Segment --> Sect1
        Segment --> Sect2
        Segment --> SectN
    end
```

Sources: [src/macho.cc:233-289]()

Segments in Mach-O files (like `__TEXT`, `__DATA`) contain sections (like `__text`, `__data`). Bloaty processes these through the `ParseSegment()` function, which:
1. Extracts segment information (name, address, size)
2. Iterates through the sections within the segment
3. Adds ranges to the appropriate `RangeSink` based on the data source (segments or sections)

### Symbols

```mermaid
flowchart TD
    ParseSymbols["ParseSymbols()"] --> FindSymtab["Find LC_SYMTAB\nload command"]
    FindSymtab --> Process["Process symbol table"]
    Process --> IterateSymbols["Iterate through\nnlist/nlist_64 entries"]
    IterateSymbols --> FilterSymbols["Filter out stabs\nand zero-value symbols"]
    FilterSymbols --> AddToSink["Add to RangeSink\nwith demangled name"]
```

Sources: [src/macho.cc:402-458]()

Symbol processing involves:
1. Locating the symbol table through the `LC_SYMTAB` load command
2. Reading through the `nlist`/`nlist_64` structures
3. Filtering out debugging symbols and symbols with zero values
4. Adding each symbol to the `RangeSink` with its address and (optionally demangled) name

### Debug Information

```mermaid
flowchart TD
    ReadDebug["ReadDebugSectionsFromMachO()"] --> FindDWARF["Find __DWARF segment"]
    FindDWARF --> IterateSections["Iterate through\nsections"]
    IterateSections --> CheckSection{"Section name\npattern"}
    CheckSection -->|"__debug_*"| AddToDWARF["Add to DWARF File"]
    CheckSection -->|"__zdebug_*"| Decompress["Decompress and\nadd to DWARF File"]
```

Sources: [src/macho.cc:478-540]()

Bloaty extracts DWARF debug information from the `__DWARF` segment, which contains sections like `__debug_info`, `__debug_line`, etc. For compressed sections (prefixed with `__zdebug_`), Bloaty decompresses the data before processing.

## Fallback Processing

When more specific data sources aren't available or requested, Bloaty provides a fallback method to ensure all data is accounted for:

```mermaid
flowchart TD
    Fallback["AddMachOFallback()"] --> ForEach["ForEachLoadCommand()"]
    ForEach --> FindSegments["Find LC_SEGMENT/\nLC_SEGMENT_64 commands"]
    FindSegments --> AddSegFallback["AddSegmentAsFallback()"]
    AddSegFallback --> AddSections["Add sections to fallback"]
    AddSegFallback --> AddSegment["Add segment to fallback"]
    Fallback --> AddUnmapped["Add unmapped file data"]
```

Sources: [src/macho.cc:460-476](), [src/macho.cc:196-231]()

The fallback mechanism:
1. Processes segments and sections from the file
2. Creates fallback labels for any data that hasn't been categorized
3. Ensures all file bytes are accounted for in size analysis

## Build ID Retrieval

Bloaty can extract a unique identifier for Mach-O files through the `LC_UUID` load command:

```mermaid
flowchart LR
    GetBuildId["GetBuildId()"] --> FindUUID["Find LC_UUID\nload command"]
    FindUUID --> Extract["Extract UUID"]
    Extract --> Return["Return ID string"]
```

Sources: [src/macho.cc:547-563]()

The build ID is useful for identifying specific binary versions and correlating with debug information.

## Supported Data Sources

The Mach-O parser in Bloaty supports the following data sources:

| Data Source | Supported | Description |
|-------------|-----------|-------------|
| segments | ✓ | Memory segments like `__TEXT`, `__DATA` |
| sections | ✓ | Sections within segments like `__text`, `__data` |
| symbols | ✓ | Symbol table entries from `LC_SYMTAB` |
| compileunits | ✓ | Compile units from DWARF debug info |
| inlines | ✗ | Not supported for Mach-O |
| armembers | ✗ | Not applicable to Mach-O |

Sources: [src/macho.cc:565-597](), [tests/fuzz_target.cc:67-72]()

## Limitations

1. Bloaty currently doesn't support disassembly for Mach-O files as noted in the `GetDisassemblyInfo()` implementation
2. Only little-endian Mach-O files are supported, as most modern platforms are little-endian
3. Some data sources that work with other file formats are not available for Mach-O

Sources: [src/macho.cc:602-607](), [src/macho.cc:137-151]()

---

# Page: WebAssembly Processing

# WebAssembly Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/util.cc](src/util.cc)
- [src/util.h](src/util.h)
- [src/webassembly.cc](src/webassembly.cc)
- [tests/wasm/active_seg.test](tests/wasm/active_seg.test)
- [tests/wasm/sections.test](tests/wasm/sections.test)
- [tests/wasm/symbol_test.test](tests/wasm/symbol_test.test)

</details>



This document describes how Bloaty McBloatface parses and analyzes WebAssembly (WASM) binary files. WebAssembly is a binary instruction format designed as a portable compilation target for programming languages, enabling deployment on the web. Bloaty can analyze the contents and size contributions of various components within WASM files.

## WebAssembly Binary Format Overview

WebAssembly binaries use a modular structure organized into sections. Each file begins with a magic number and version, followed by a sequence of sections that contain different types of data.

```mermaid
flowchart TD
    subgraph "WebAssembly File Structure"
        Header["WASM Header\nMagic: 0x6d736100 ('\\0asm')\nVersion: 0x1"]
        Section1["Section 1\n(Type)"]
        Section2["Section 2\n(Import)"]
        Section3["Section 3\n(Function)"]
        Section10["Section 10\n(Code)"]
        Section11["Section 11\n(Data)"]
        CustomName["Custom Section\n(name)"]
        
        Header --> Section1
        Section1 --> Section2
        Section2 --> Section3
        Section3 --> "..." --> Section10
        Section10 --> Section11
        Section11 --> CustomName
        CustomName --> "..." --> End["End of File"]
    end
```

Sources: [src/webassembly.cc:78-92](), [src/webassembly.cc:93-158]()

## Section Format and Types

Each WebAssembly section begins with an ID byte, followed by the section size encoded as a LEB128 value, and then the section contents.

```mermaid
flowchart LR
    subgraph "Section Format"
        ID["Section ID\n(1 byte)"]
        Size["Size\n(LEB128)"]
        Contents["Section Contents\n(variable size)"]
        
        ID --> Size --> Contents
    end
```

Bloaty recognizes the following standard section types:

| ID | Name | Purpose |
|----|------|---------|
| 1 | Type | Function signatures |
| 2 | Import | Imported functions, tables, memories, globals |
| 3 | Function | Function declarations (indexes into the Type section) |
| 4 | Table | Table declarations |
| 5 | Memory | Memory declarations |
| 6 | Global | Global variable declarations |
| 7 | Export | Exported functions, tables, memories, globals |
| 8 | Start | Start function declaration |
| 9 | Element | Table initializations |
| 10 | Code | Function bodies |
| 11 | Data | Data segments |
| 12 | DataCount | Number of data segments |
| 13 | Event | Event declarations |
| 0 | Custom | Custom sections with arbitrary content |

Sources: [src/webassembly.cc:93-158]()

## WebAssembly Processing Implementation

Bloaty implements WebAssembly processing through the `WebAssemblyObjectFile` class which inherits from `ObjectFile`. This class provides methods for parsing and analyzing WebAssembly binaries.

```mermaid
classDiagram
    class ObjectFile {
        <<abstract>>
        +ProcessFile(sinks)
        +GetBuildId()
        +GetDisassemblyInfo()
    }
    
    class WebAssemblyObjectFile {
        -std::unique_ptr~InputFile~ file_data
        +GetBuildId()
        +ProcessFile(sinks)
        +GetDisassemblyInfo()
    }
    
    ObjectFile <|-- WebAssemblyObjectFile
    
    class Section {
        +uint32_t id
        +std::string name
        +string_view data
        +string_view contents
        +static Section Read(data)
    }
    
    WebAssemblyObjectFile --> Section : uses
```

Sources: [src/webassembly.cc:424-482](), [src/webassembly.cc:93-158]()

## LEB128 Encoding

WebAssembly uses LEB128 (Little Endian Base 128) encoding for integer values. This variable-length encoding is used extensively in the WASM format to reduce file size. Bloaty includes utilities for reading LEB128-encoded values:

- `ReadVarUInt1`, `ReadVarUInt7`, `ReadVarUInt32`, `ReadVarUInt64`: For unsigned integers
- `ReadVarint7`: For signed integers

The core implementation is in the `ReadLEB128Internal` function.

Sources: [src/webassembly.cc:26-47](), [src/webassembly.cc:49-67]()

## WebAssembly Data Collection

Bloaty collects data from WebAssembly files using different strategies depending on the data source:

```mermaid
flowchart TD
    InputFile["Input WebAssembly File"] --> ObjectDetection["WebAssemblyObjectFile Detection\n(Magic Number Check)"]
    
    ObjectDetection --> ProcessFile["ProcessFile()"]
    
    ProcessFile --> |"DataSource::kSegments\nDataSource::kSections"| ParseSections["ParseSections()"]
    ProcessFile --> |"DataSource::kSymbols\nDataSource::kRawSymbols\nDataSource::kShortSymbols\nDataSource::kFullSymbols"| ParseSymbols["ParseSymbols()"]
    ProcessFile --> |"DataSource::kCompileUnits\nDataSource::kInlines"| SourceMap["SourceMapObjectFile::ProcessFileToSink()"]
    
    ParseSections --> |"Iterate through all sections"| AddFileRange1["AddFileRange('wasm_sections', section_name, section_data)"]
    
    ParseSymbols --> ReadCustomSections["Read Custom 'name' Section"]
    ReadCustomSections --> ReadNameSection["ReadNames()"]
    ReadCustomSections --> ReadImportSection["Get Number of Function Imports"]
    ReadCustomSections --> ReadCodeSection["ReadCodeSection()"]
    ReadCustomSections --> ReadDataSection["ReadDataSection()"]
    
    ReadNameSection --> ExtractNames["Extract Function and Data Segment Names"]
    ReadCodeSection --> AddFunctions["Add Function Ranges to Sink"]
    ReadDataSection --> AddDataSegments["Add Data Segment Ranges to Sink"]
    
    AddFunctions --> AddFileRange2["AddFileRange('wasm_function', func_name, func_data)"]
    AddDataSegments --> AddFileRange3["AddFileRange('wasm_data', segment_name, segment_data)"]
    
    ProcessFile --> AddWebAssemblyFallback["AddWebAssemblyFallback()"]
    AddWebAssemblyFallback --> AddFileRange4["AddFileRange('wasm_overhead', section_name, section_data)"]
```

Sources: [src/webassembly.cc:445-474](), [src/webassembly.cc:194-198](), [src/webassembly.cc:388-412](), [src/webassembly.cc:414-422]()

### Section Analysis

Bloaty's `ParseSections` function iterates through all sections in the WebAssembly file and adds each section to the `RangeSink` with the namespace "wasm_sections".

Sources: [src/webassembly.cc:194-198](), [src/webassembly.cc:170-178]()

### Symbol Analysis

The symbol analysis process involves:

1. Reading the custom "name" section to extract function and data segment names
2. Determining the number of imported functions from the import section
3. Processing the code section to add function body ranges
4. Processing the data section to add data segment ranges

Sources: [src/webassembly.cc:388-412](), [src/webassembly.cc:202-238](), [src/webassembly.cc:270-304](), [src/webassembly.cc:306-329](), [src/webassembly.cc:358-385]()

## Name Resolution

WebAssembly binaries often include a custom "name" section that provides debugging names for functions, globals, data segments, and other elements. Bloaty extracts these names to provide meaningful labels in the size analysis.

For functions without explicit names, Bloaty generates names like "func[0]", "func[1]", etc. Similarly, for data segments without names, Bloaty generates names like "data[0]", "data[1]", etc.

Sources: [src/webassembly.cc:202-238](), [src/webassembly.cc:306-329](), [src/webassembly.cc:358-385]()

## Source Map Integration

WebAssembly files can include or reference source maps, which map compiled code back to the original source. Bloaty can utilize these source maps to provide more detailed size analysis.

The `WebAssemblyObjectFile::GetBuildId()` method attempts to extract the "sourceMappingURL" from a custom section. If a source map object file is available (as determined by the build ID), Bloaty uses it to process compile units and inlines data sources.

Sources: [src/webassembly.cc:429-443](), [src/webassembly.cc:458-467]()

## File Detection

Bloaty uses the `TryOpenWebAssemblyFile` function to detect WebAssembly files by checking for the WebAssembly magic number (`0x6d736100` or "\0asm").

Sources: [src/webassembly.cc:486-495](), [src/webassembly.cc:78-91]()

## Limitations

Currently, WebAssembly files do not support disassembly in Bloaty, as noted in the `GetDisassemblyInfo` method which returns false and issues a warning.

Sources: [src/webassembly.cc:476-481]()

## Data Segments Handling

Bloaty supports both active and passive data segments in WebAssembly files. Active segments have an associated memory index and offset, while passive segments do not and must be explicitly loaded by the code.

Sources: [src/webassembly.cc:358-385](), [src/webassembly.cc:331-356]()

---

# Page: PE File Processing

# PE File Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pe.cc](src/pe.cc)
- [tests/testdata/fuzz_corpus/clusterfuzz-testcase-minimized-fuzz_target-4987539889979392](tests/testdata/fuzz_corpus/clusterfuzz-testcase-minimized-fuzz_target-4987539889979392)
- [tests/testdata/fuzz_corpus/clusterfuzz-testcase-minimized-fuzz_target-6500838179733504](tests/testdata/fuzz_corpus/clusterfuzz-testcase-minimized-fuzz_target-6500838179733504)

</details>



## Purpose and Scope

This document describes how Bloaty McBloatface processes Portable Executable (PE) files, which are the standard executable format used on Windows operating systems. It covers the implementation details of PE file parsing, how sections are extracted, and the current state of PE support within Bloaty. For information about other binary formats, see [ELF File Processing](#3.1), [Mach-O File Processing](#3.2), or [WebAssembly Processing](#3.3).

## PE File Format Overview

The Portable Executable (PE) format is the executable file format used by Windows operating systems. It is derived from the Common Object File Format (COFF) and has a distinctive structure with headers and sections.

```mermaid
graph TD
    subgraph "PE File Structure"
        A["DOS Header (MZ)"] --> B["DOS Stub"]
        B --> C["PE Header (PE)"]
        C --> D["Optional Header"]
        D --> E["Section Headers"]
        E --> F["Section 1 Data"]
        F --> G["Section 2 Data"]
        G --> H["..."]
        H --> I["Section N Data"]
    end
```

Sources: [src/pe.cc:23-136]()

## PE Support Implementation in Bloaty

Bloaty implements PE file processing through several key classes that work together to parse and analyze PE files.

```mermaid
classDiagram
    class ObjectFile {
        <<abstract>>
        +GetBuildId()
        +ProcessFile()
        +GetDisassemblyInfo()
    }
    
    class PEObjectFile {
        -pe_file: unique_ptr<PeFile>
        +GetBuildId()
        +ProcessFile()
        +GetDisassemblyInfo()
    }
    
    class PeFile {
        -data_: string_view
        -ok_: bool
        -is_64bit_: bool
        -dos_header_: pe_dos_header
        -pe_header_: pe_header
        -pe_headers_: string_view
        -section_headers_: string_view
        -section_count_: uint32_t
        +IsOpen()
        +section_header()
        +section_count()
        +entire_file()
        +pe_headers()
        -Initialize()
    }
    
    class Section {
        -header_: pe_section
        +name: string
        +raw_offset()
        +raw_size()
        +virtual_addr()
        +virtual_size()
    }
    
    ObjectFile <|-- PEObjectFile
    PEObjectFile --> PeFile : contains
    PeFile ..> Section : creates
```

Sources: [src/pe.cc:66-261]()

### PE File Detection

Bloaty identifies PE files by checking for the characteristic "MZ" signature (0x5A4D) at the beginning of the file. It then verifies the PE signature and additional headers to confirm a valid PE file.

```mermaid
flowchart TD
    A["Start: TryOpenPEFile"] --> B{"Check for MZ signature"}
    B -->|"Yes"| C["Create PeFile object"]
    B -->|"No"| D["Return nullptr"]
    C --> E{"Is PE file valid?"}
    E -->|"Yes"| F["Create PEObjectFile"]
    E -->|"No"| D
    F --> G["Return ObjectFile pointer"]
```

Sources: [src/pe.cc:263-288]()

### PE File Classes

#### PeFile Class

The `PeFile` class is responsible for parsing and validating PE files. It handles the low-level details of extracting headers and section information from the binary data.

Key responsibilities:
- Validating the PE file structure
- Parsing DOS and PE headers
- Determining if the file is 32-bit or 64-bit (PE32 or PE32+)
- Providing access to section headers

Sources: [src/pe.cc:66-156]()

#### Section Class

The `Section` class represents a single section within a PE file. Sections in PE files contain code or data grouped by attributes (like executable code, read-only data, etc.).

Key functionalities:
- Extract section name
- Provide access to raw (file) offset and size
- Provide access to virtual (memory) address and size

Sources: [src/pe.cc:158-181]()

#### PEObjectFile Class

The `PEObjectFile` class implements the abstract `ObjectFile` interface for PE files. This allows Bloaty to integrate PE file analysis into its general binary analysis framework.

Key methods:
- `ProcessFile()`: Extracts and adds section data to the provided RangeSink objects
- `GetBuildId()`: Currently returns an empty string as build ID extraction is not yet implemented
- `GetDisassemblyInfo()`: Currently returns false as disassembly is not yet supported for PE files

Sources: [src/pe.cc:218-261]()

### PE File Processing Flow

```mermaid
sequenceDiagram
    participant Client
    participant TryOpenPEFile
    participant PEObjectFile
    participant PeFile
    participant RangeSink
    
    Client->>TryOpenPEFile: Input file
    TryOpenPEFile->>TryOpenPEFile: Check MZ signature
    TryOpenPEFile->>PeFile: Create(file data)
    PeFile->>PeFile: Initialize()
    PeFile->>PeFile: Parse DOS & PE headers
    PeFile->>PeFile: Locate section headers
    PeFile-->>TryOpenPEFile: Return PeFile
    TryOpenPEFile->>PEObjectFile: Create(file, pe)
    PEObjectFile-->>TryOpenPEFile: Return PEObjectFile
    TryOpenPEFile-->>Client: Return ObjectFile
    Client->>PEObjectFile: ProcessFile(sinks)
    PEObjectFile->>PEObjectFile: Switch on data_source
    PEObjectFile->>+RangeSink: ParseSections(pe_file, sink)
    loop For each section
        RangeSink->>RangeSink: AddRange("pe_sections", section.name, ...)
    end
    PEObjectFile->>RangeSink: AddCatchAll(pe_file, sink)
    RangeSink-->>-PEObjectFile: Done
    PEObjectFile-->>Client: Done
```

Sources: [src/pe.cc:183-216](), [src/pe.cc:229-251]()

## Section Processing

Bloaty extracts section information from PE files to analyze the size contribution of each section. This is implemented through the `ParseSections` function, which:

1. Iterates through all sections in the PE file using `ForEachSection`
2. Extracts the section's name, virtual address, virtual size, and data
3. Adds the section to the RangeSink with the data source "pe_sections"

Additionally, the `AddCatchAll` function ensures that all parts of the file are accounted for, including:
- PE Headers (DOS header, PE header, optional header)
- Section headers
- Any unmapped regions

Sources: [src/pe.cc:183-216]()

## Current Limitations and Future Enhancements

The PE file support in Bloaty is currently basic compared to other formats like ELF and Mach-O. Current limitations include:

1. Limited data sources - only sections are currently supported
2. No symbol information extraction
3. No disassembly support
4. No debug information processing

Planned enhancements (based on TODO comments in the code):
- Support for symbols from debug info
- Support for imports and exports
- Support for TLS data, relocations, and resources
- Disassembly support

This table summarizes the current state of data source support for PE files:

| Data Source | Support Status | Notes |
|-------------|---------------|-------|
| Segments    | Partial       | Implemented as sections |
| Sections    | Supported     | Basic section parsing implemented |
| Symbols     | Not supported | Planned future enhancement |
| CompileUnits| Not supported | Requires debug info parsing |
| Inlines     | Not supported | Requires debug info parsing |
| Others      | Not supported | Throws exception |

Sources: [src/pe.cc:231-247]()

## PE File Constants and Structures

Bloaty uses a set of constants and structures from the LIEF library to parse PE files. These include:

- Structure sizes for headers, sections, symbols, etc.
- Magic numbers for identifying PE files
- Enumerations for PE file types (PE32, PE32+)

The implementation verifies that compiler settings don't break the structure layouts through static assertions.

Sources: [src/pe.cc:24-64]()

---

# Page: Source Maps

# Source Maps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/source_map.cc](src/source_map.cc)
- [src/source_map.h](src/source_map.h)

</details>



## Purpose and Scope

This document describes how Bloaty McBloatface processes and utilizes source maps to map compiled code back to original source files. Source maps provide a way to correlate positions in generated/compiled code with the corresponding positions in the original source code, enabling Bloaty to attribute binary size to specific source files and lines.

## Overview

Source maps allow Bloaty to analyze size distributions at the source code level rather than just at the binary level. This feature is particularly useful for understanding size contributions from languages that compile to binary formats, such as JavaScript with source maps for minified code, or any compiled language that generates source mapping information.

```mermaid
flowchart TD
    subgraph "Source Map Processing"
        SF["Source Files"] --> Compiler["Compiler/Transpiler"]
        Compiler --> |"Generates"| CF["Compiled Files"]
        Compiler --> |"Generates"| SM["Source Map File"]
        SM --> BL["Bloaty Analyzer"]
        CF --> BL
        BL --> |"Maps size data to"| SizeBySource["Size Breakdown by Source"]
    end
```

Sources: [src/source_map.h:30-55](), [src/source_map.cc:216-223]()

## Source Map Implementation

Bloaty implements source map support through the `SourceMapObjectFile` class which extends the `ObjectFile` interface. This allows source map files to be processed alongside regular binary files, mapping compiled code positions back to their original source locations.

```mermaid
classDiagram
    class ObjectFile {
        <<abstract>>
        +ProcessFile(sinks)
        +GetDisassemblyInfo()
        +GetBuildId()
    }
    
    class SourceMapObjectFile {
        -string build_id_
        +ProcessFileToSink(sink)
        +GetBuildId()
        +ProcessFile(sinks)
        +GetDisassemblyInfo()
    }
    
    ObjectFile <|-- SourceMapObjectFile
```

Sources: [src/source_map.h:30-55]()

### Opening Source Map Files

When Bloaty encounters a file, it attempts to detect if it's a source map by looking for an opening brace (`{`) character, which indicates the start of a JSON object. If successful, it creates a `SourceMapObjectFile` instance.

```mermaid
flowchart TD
    Input["Input File"] --> TryOpen["TryOpenSourceMapFile"]
    TryOpen --> IsJSON{"Is JSON?"}
    IsJSON -->|"Yes"| SourceMap["Create SourceMapObjectFile"]
    IsJSON -->|"No"| Return["Return nullptr"]
    SourceMap --> ObjectFile["Return as ObjectFile"]
```

Sources: [src/source_map.cc:227-236]()

## Source Map Processing

Source maps in Bloaty are processed by parsing their JSON structure and extracting the mappings between compiled code and source files. The implementation supports two data sources:

1. `CompileUnits` - Maps to source files
2. `Inlines` - Maps to source files with line numbers

### Source Map Format Parsing

Bloaty parses source maps with the following structure:
- A JSON object with `sources` and `mappings` fields
- `sources` is an array of source file paths
- `mappings` is an encoded string using Base64 VLQ (Variable-Length Quantity) encoding

```mermaid
flowchart TD
    Process["ProcessFileToSink"] --> ReadOpen["Read Opening Brace"]
    ReadOpen --> FindSources["Find 'sources' Field"]
    FindSources --> ParseSources["Parse Source File Paths"]
    ParseSources --> FindMappings["Find 'mappings' Field"]
    FindMappings --> ParseMappings["Parse VLQ Encoded Mappings"]
    ParseMappings --> AddToSink["Add Mappings to RangeSink"]
```

Sources: [src/source_map.cc:182-214]()

### VLQ Segment Processing

The core of source map processing involves parsing Base64 VLQ encoded segments from the mappings string. Each segment contains information about:

1. The position in the compiled file (column)
2. The source file index
3. The line number in the source file
4. The column in the source file

```mermaid
flowchart LR
    ForEach["ForEachVLQSegment"] --> ReadSegment["Read VLQ Segment"]
    ReadSegment --> Extract["Extract Position Info"]
    Extract --> VlqSegment["Create VlqSegment"]
    VlqSegment --> AddToSink["Add To RangeSink"]
```

Sources: [src/source_map.cc:111-133](), [src/source_map.cc:135-180]()

## VLQ Encoding Details

Source maps use Base64 VLQ encoding to efficiently store mapping information. The implementation provides methods for decoding these values:

1. `ReadBase64VLQ` - Reads a single Base64 VLQ encoded value
2. `ReadBase64VLQSegment` - Reads a complete segment of multiple VLQ values
3. `IsBase64Digit` - Determines if a character is a valid Base64 digit

This encoding allows for compact representation of mapping data with relative (delta) encoding between segments.

```mermaid
flowchart TD
    ReadVLQ["ReadBase64VLQ"] --> ParseDigit["Parse Base64 Digit"]
    ParseDigit --> HasContinuationBit{"Has\nContinuation\nBit?"}
    HasContinuationBit -->|"Yes"| NextDigit["Read Next Digit"]
    NextDigit --> ParseDigit
    HasContinuationBit -->|"No"| DecodeSign["Decode Sign Bit"]
    DecodeSign --> Return["Return Value"]
```

Sources: [src/source_map.cc:61-96](), [src/source_map.cc:98-109]()

## Adding Mappings to RangeSink

Once mappings are processed, they are added to the `RangeSink` to associate ranges in the compiled file with source files:

```
VlqSegment::addToSink:
- For CompileUnits source: name = source_file
- For Inlines source: name = source_file + ":" + line_number
- Adds a file range with: col (position) and length
```

The `RangeSink` then integrates this information into Bloaty's size analysis.

Sources: [src/source_map.cc:111-133]()

## Integration with Bloaty's Data Sources

Source maps in Bloaty can contribute to two data sources:

| Data Source | Description | Format in Source Map |
|-------------|-------------|---------------------|
| CompileUnits | Maps to source files | Source file paths |
| Inlines | Maps to source files with line numbers | Source file paths with line numbers |

Other data sources are not supported by source maps, and attempting to use them will throw an exception.

Sources: [src/source_map.cc:216-223]()

## Limitations

Source map support in Bloaty has some limitations:

1. Only supports `CompileUnits` and `Inlines` data sources
2. Does not support disassembly information
3. Does not handle line separators in source maps
4. Does not process escaped characters in JSON strings
5. Limited JSON parsing capabilities focused on the necessary source map fields

These limitations are appropriate for the focused use case of attributing binary size to source files.

Sources: [src/source_map.cc:43-59](), [src/source_map.h:43-49]()

## Example Source Map Processing Flow

The following diagram illustrates the complete flow of source map processing in Bloaty:

```mermaid
flowchart TD
    InputFile["Input File"] --> TryOpen["TryOpenSourceMapFile"]
    TryOpen --> CreateSM["Create SourceMapObjectFile"]
    CreateSM --> Process["ProcessFileToSink"]
    
    Process --> CheckSource{"Valid\nData Source?"}
    CheckSource -->|"No"| ThrowError["Throw Exception"]
    
    CheckSource -->|"Yes"| ReadJSON["Read JSON"]
    ReadJSON --> ParseSources["Parse 'sources' Array"]
    ParseSources --> ParseMappings["Parse 'mappings' String"]
    
    ParseMappings --> ReadSegment["Read VLQ Segment"]
    ReadSegment --> CreateSegment["Create VlqSegment"]
    CreateSegment --> AddToSink["AddFileRange to RangeSink"]
    
    AddToSink --> MoreSegments{"More\nSegments?"}
    MoreSegments -->|"Yes"| ReadSegment
    MoreSegments -->|"No"| Complete["Complete Processing"]
```

Sources: [src/source_map.cc:182-223](), [src/source_map.cc:227-236]()

---

# Page: Debug Information Processing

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

# Page: DWARF Processing

# DWARF Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dwarf.cc](src/dwarf.cc)
- [src/dwarf/debug_info.cc](src/dwarf/debug_info.cc)
- [src/dwarf/debug_info.h](src/dwarf/debug_info.h)
- [tests/testdata/fuzz_corpus/clusterfuzz-testcase-minimized-fuzz_target-6527509465268224](tests/testdata/fuzz_corpus/clusterfuzz-testcase-minimized-fuzz_target-6527509465268224)

</details>



## Purpose and Scope
This document explains how Bloaty McBloatface processes DWARF debug information to map binary addresses to source code, enabling detailed size analysis. DWARF is a debugging format that provides information about compilation units, functions, variables, and their relationships to the binary code. This page focuses specifically on DWARF parsing and analysis within Bloaty. For information about general debug information processing, see [Debug Information Processing](#4), and for DWARF data structures and attributes, see [DWARF Attributes and Data Structures](#4.2).

## DWARF Processing Overview

Bloaty uses DWARF debug information for two key data sources:
1. The `compileunits` data source - Maps binary sections to their source compilation units
2. The `inlines` data source - Maps addresses to inline function locations

The DWARF processing subsystem parses debug sections from binary files, extracts compilation unit information, and maps address ranges to their corresponding source code.

### DWARF Processing Workflow

```mermaid
flowchart TD
    subgraph "Input"
        BinaryFile["Binary File\n(.o, .so, .exe)"]
        BinaryFile --> DWARFSections["DWARF Debug Sections\n(.debug_info, .debug_abbrev, etc.)"]
    end

    subgraph "Processing"
        DWARFSections --> InfoReader["InfoReader\nParses and caches DWARF data"]
        InfoReader --> CUIter["CUIter\nIterates through compilation units"]
        CUIter --> CU["CU\nCompilation unit data"]
        CU --> DIEReader["DIEReader\nReads DIE entries"]
        DIEReader --> ProcessDIE["Process DIEs\nExtract addresses, names, etc."]
    end

    subgraph "Output"
        ProcessDIE --> RangeSink["RangeSink\nCollects address ranges"]
        RangeSink --> DataSources["Data Sources\n(compileunits, inlines)"]
    end
```

Sources: [src/dwarf.cc:657-676](), [src/dwarf.cc:586-655](), [src/dwarf/debug_info.h:209-251]()

## Key DWARF Debug Sections

Bloaty processes several DWARF debug sections to extract size information:

| Section Name | Purpose | Processed By |
|-------------|---------|--------------|
| `.debug_info` | Main section containing DIEs | `ReadDWARFDebugInfo()` |
| `.debug_abbrev` | Abbreviation tables for DIEs | `AbbrevTable::ReadAbbrevs()` |
| `.debug_aranges` | Address ranges for compilation units | `ReadDWARFAddressRanges()` |
| `.debug_line` | Line number information | `ReadDWARFStmtList()` |
| `.debug_loc` | Location lists | `GetLocationListRange()` |
| `.debug_ranges` | Non-contiguous address ranges | `ReadRangeList()` |
| `.debug_str` | String table | Accessed via string attributes |
| `.debug_pubnames` | Public names | `ReadDWARFPubNames()` |
| `.debug_pubtypes` | Public types | `ReadDWARFPubNames()` |

Sources: [src/dwarf.cc:196-228](), [src/dwarf/debug_info.h:72-95]()

### DWARF File Structure

```mermaid
classDiagram
    class File {
        +debug_abbrev: string_view
        +debug_addr: string_view
        +debug_aranges: string_view
        +debug_info: string_view
        +debug_line: string_view
        +debug_loc: string_view
        +debug_pubnames: string_view
        +debug_pubtypes: string_view
        +debug_ranges: string_view
        +debug_rnglists: string_view
        +debug_str: string_view
        +debug_str_offsets: string_view
        +debug_line_str: string_view
        +debug_types: string_view
        +GetFieldByName(name): string_view*
    }
```

Sources: [src/dwarf.cc:196-228](), [src/dwarf/debug_info.h:72-95]()

## Compilation Unit Processing

Bloaty processes DWARF debug information by iterating through compilation units and their associated DIEs (Debugging Information Entries).

### Compilation Unit Iteration and Parsing

```mermaid
sequenceDiagram
    participant Reader as "InfoReader"
    participant CUIter as "CUIter"
    participant CU as "CU"
    participant DIEReader as "DIEReader"
    participant AbbrevTable as "AbbrevTable"
    participant RangeSink as "RangeSink"

    Reader->>CUIter: GetCUIter(Section::kDebugInfo)
    loop For each compilation unit
        CUIter->>CU: NextCU(reader, &cu)
        CU->>CU: ReadHeader(entire_unit, data, section, reader)
        CU->>AbbrevTable: Lookup/Read abbreviations
        CU->>CU: ReadTopLevelDIE(reader)
        CU->>DIEReader: GetDIEReader()
        
        loop For each DIE
            DIEReader->>AbbrevTable: ReadCode(cu)
            DIEReader->>DIEReader: ReadAttributes(cu, abbrev, func)
            DIEReader->>RangeSink: AddVMRange/AddFileRange
        end
    end
```

Sources: [src/dwarf/debug_info.cc:111-123](), [src/dwarf/debug_info.cc:127-192](), [src/dwarf.cc:586-655]()

### Primary Classes for DWARF Processing

The DWARF processing system in Bloaty is built around several key classes:

```mermaid
classDiagram
    class InfoReader {
        -dwarf_: File&
        -skeleton_: CU*
        -stmt_list_map_: map
        -abbrev_tables_: map
        +GetCUIter(section, offset): CUIter
    }
    
    class CU {
        -dwarf_: File*
        -entire_unit_: string_view
        -data_: string_view
        -unit_sizes_: CompilationUnitSizes
        -unit_abbrev_: AbbrevTable*
        -unit_name_: string
        +GetDIEReader(): DIEReader
        +unit_name(): string
        +unit_sizes(): CompilationUnitSizes
    }
    
    class DIEReader {
        -remaining_: string_view
        -depth_: int
        +ReadCode(cu): AbbrevTable::Abbrev*
        +ReadAttributes(cu, abbrev, func): void
        +SkipChildren(cu, abbrev): void
    }
    
    class AbbrevTable {
        -abbrev_: map
        -abbrev_data_: string_view
        +ReadAbbrevs(data): void
        +GetAbbrev(code, abbrev): bool
    }
    
    class CompilationUnitSizes {
        -dwarf_version_: uint16_t
        -dwarf64_: bool
        -addr8_: bool
        +ReadInitialLength(remaining): string_view
        +ReadDWARFOffset(data): uint64_t
        +ReadAddress(data): uint64_t
        +SetAddressSize(address_size): void
    }
    
    InfoReader --> CU : creates
    InfoReader --> AbbrevTable : caches
    CU --> DIEReader : creates
    CU --> CompilationUnitSizes : contains
    CU --> AbbrevTable : references
```

Sources: [src/dwarf/debug_info.h:209-237](), [src/dwarf/debug_info.h:255-316](), [src/dwarf/debug_info.h:320-340](), [src/dwarf/debug_info.h:162-202](), [src/dwarf/debug_info.h:99-148]()

## Address Range Extraction

Bloaty extracts address ranges from DWARF debug information in several ways:

### Address Range Sources

1. **Direct PC Pairs**: Many DIEs contain low_pc/high_pc attribute pairs that directly define address ranges
2. **Location Attributes**: Some DIEs have location attributes that contain addresses
3. **Debug Ranges**: DIEs can reference ranges in the .debug_ranges section
4. **Range Lists**: DWARF 5 introduces a new .debug_rnglists section for range lists
5. **Address Ranges**: The .debug_aranges section directly maps addresses to compilation units

```mermaid
flowchart TD
    subgraph "Address Range Sources"
        PCPair["Low/High PC Pairs"]
        Location["Location Attributes"]
        Ranges["Debug Ranges"]
        RangeLists["Range Lists (DWARF 5)"]
        Aranges[".debug_aranges"]
    end

    subgraph "Processing Functions"
        PCPair --> TryReadPcPair["TryReadPcPair()"]
        Location --> ProcessLocation["Process Location\n(in AddDIE())"]
        Ranges --> ReadRangeList["ReadRangeList()"]
        RangeLists --> ProcessRnglistx["Process DW_RLE entries\n(in AddDIE())"]
        Aranges --> ReadDWARFAddressRanges["ReadDWARFAddressRanges()"]
    end

    subgraph "Output"
        TryReadPcPair --> RangeSink["RangeSink\nAddVMRangeIgnoreDuplicate()"]
        ProcessLocation --> RangeSink
        ReadRangeList --> RangeSink
        ProcessRnglistx --> RangeSink
        ReadDWARFAddressRanges --> RangeSink
    end
```

Sources: [src/dwarf.cc:385-403](), [src/dwarf.cc:407-542](), [src/dwarf.cc:176-194](), [src/dwarf.cc:239-297]()

## DIE Processing and Attribute Handling

Bloaty parses DIEs (Debugging Information Entries) and extracts various attributes to map addresses to source code information.

### DIE Attribute Processing

```mermaid
flowchart TD
    DIE["DIE Reader\nRead DIE Code"]
    DIE --> Abbrev["Lookup Abbreviation"]
    Abbrev --> Attrs["Read Attributes"]
    
    Attrs --> Name["DW_AT_name\nSource Name"]
    Attrs --> LowPC["DW_AT_low_pc\nStart Address"]
    Attrs --> HighPC["DW_AT_high_pc\nEnd Address/Size"]
    Attrs --> Location["DW_AT_location\nVariable Location"]
    Attrs --> Ranges["DW_AT_ranges\nAddress Ranges"]
    Attrs --> RngListx["DW_AT_rnglistx\nRange List Index"]
    
    Name --> GeneralDIE["Populate GeneralDIE Structure"]
    LowPC --> GeneralDIE
    HighPC --> GeneralDIE
    Location --> GeneralDIE
    Ranges --> GeneralDIE
    RngListx --> GeneralDIE
    
    GeneralDIE --> AddDIE["Call AddDIE()\nProcess the DIE"]
    AddDIE --> PCPair["Extract PC Pair"]
    AddDIE --> ProcessLocation["Process Location"]
    AddDIE --> ProcessRanges["Process Ranges"]
    
    PCPair --> AddRange["Add Range to RangeSink"]
    ProcessLocation --> AddRange
    ProcessRanges --> AddRange
```

Sources: [src/dwarf.cc:313-383](), [src/dwarf.cc:407-542](), [src/dwarf/debug_info.h:320-340]()

## Integration with Bloaty Size Analysis

Bloaty uses the DWARF processing system to implement two main data sources:

### DWARF-Based Data Sources

1. **`compileunits` Data Source**: Maps binary sections to compilation units
   - Primary implementation in `ReadDWARFCompileUnits()` [src/dwarf.cc:657-676]()
   - Uses address ranges, DIE attributes, and compilation unit names

2. **`inlines` Data Source**: Maps addresses to inline function locations
   - Primary implementation in `ReadDWARFInlines()` [src/dwarf.cc:718-748]()
   - Uses line information from DWARF .debug_line section

The DWARF processing system feeds address mapping information to Bloaty's RangeSink component, which aggregates this data for the final size report.

```mermaid
flowchart TD
    subgraph "DWARF Processing"
        ReadDWARFCompileUnits["ReadDWARFCompileUnits()"]
        ReadDWARFAddressRanges["ReadDWARFAddressRanges()"]
        ReadDWARFDebugInfo["ReadDWARFDebugInfo()"]
        ReadDWARFPubNames["ReadDWARFPubNames()"]
        ReadDWARFInlines["ReadDWARFInlines()"]
    end

    subgraph "Bloaty Core"
        CompileUnitsDataSource["compileunits Data Source"]
        InlinesDataSource["inlines Data Source"]
        RangeSink["RangeSink"]
        DualMap["DualMap"]
        RollupOutput["RollupOutput"]
    end

    ReadDWARFCompileUnits --> ReadDWARFAddressRanges
    ReadDWARFCompileUnits --> ReadDWARFDebugInfo
    ReadDWARFCompileUnits --> ReadDWARFPubNames
    
    ReadDWARFCompileUnits --> CompileUnitsDataSource
    ReadDWARFInlines --> InlinesDataSource
    
    CompileUnitsDataSource --> RangeSink
    InlinesDataSource --> RangeSink
    
    RangeSink --> DualMap
    DualMap --> RollupOutput
```

Sources: [src/dwarf.cc:657-676](), [src/dwarf.cc:718-748](), [src/dwarf.cc:239-297](), [src/dwarf.cc:586-655]()

## Performance Considerations

The DWARF processing system uses several techniques to improve performance:

1. **Caching Abbreviation Tables**: `InfoReader` caches parsed abbreviation tables to avoid re-parsing them for each compilation unit [src/dwarf/debug_info.cc:173-182]()

2. **Lazy DIE Parsing**: DIEs are parsed on-demand, and uninteresting DIEs can be skipped without parsing their attributes [src/dwarf/debug_info.cc:274-291]()

3. **Efficient Address Range Handling**: Address ranges are processed directly from the .debug_aranges section when available, which is more efficient than parsing the entire .debug_info section [src/dwarf.cc:239-297]()

These optimizations are important because DWARF debug information can be very large, especially for complex applications.

Sources: [src/dwarf/debug_info.cc:173-182](), [src/dwarf/debug_info.cc:274-291](), [src/dwarf.cc:239-297]()

---

# Page: DWARF Attributes and Data Structures

# DWARF Attributes and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dwarf/attr.cc](src/dwarf/attr.cc)
- [src/dwarf/attr.h](src/dwarf/attr.h)
- [src/dwarf/debug_info.cc](src/dwarf/debug_info.cc)
- [src/dwarf/debug_info.h](src/dwarf/debug_info.h)
- [src/dwarf/dwarf_util.cc](src/dwarf/dwarf_util.cc)
- [src/dwarf/dwarf_util.h](src/dwarf/dwarf_util.h)
- [tests/testdata/fuzz_corpus/clusterfuzz-testcase-minimized-fuzz_target-6527509465268224](tests/testdata/fuzz_corpus/clusterfuzz-testcase-minimized-fuzz_target-6527509465268224)

</details>



## Purpose and Scope

This document details the DWARF debug information data structures and attribute handling mechanisms in Bloaty McBloatface. It covers how Bloaty parses, processes, and interprets DWARF debug information to provide detailed binary size analysis. For information about the overall DWARF processing flow and integration with other components, see [DWARF Processing](#4.1).

## DWARF Format Overview

DWARF (Debug With Arbitrary Record Format) is a standardized debugging data format used by many compilers and debuggers. Bloaty uses DWARF debug information to map addresses in binary files back to source code elements, providing detailed insights into what contributes to binary size.

```mermaid
graph TD
    subgraph "DWARF Debug Sections"
        debug_info["debug_info\n(Compilation Units)"]
        debug_abbrev["debug_abbrev\n(Abbreviation Tables)"]
        debug_str["debug_str\n(String Tables)"]
        debug_str_offsets["debug_str_offsets\n(String Offset Tables)"]
        debug_addr["debug_addr\n(Address Tables)"]
        debug_line["debug_line\n(Line Number Info)"]
        debug_line_str["debug_line_str\n(Line String Tables)"]
    end
    
    debug_info -->|"references"| debug_abbrev
    debug_info -->|"may reference"| debug_str
    debug_info -->|"may reference"| debug_str_offsets
    debug_info -->|"may reference"| debug_addr
    debug_info -->|"may reference"| debug_line
    debug_info -->|"may reference"| debug_line_str
    
    debug_info -->|"contains"| CU["Compilation Units (CUs)"]
    CU -->|"contains"| DIE["DIEs (Debug Info Entries)"]
    DIE -->|"has"| Attrs["Attributes"]
    debug_abbrev -->|"defines"| Abbrevs["Abbreviations\n(tag & attribute definitions)"]
```

Sources: [src/dwarf/debug_info.h:11-46](), [src/dwarf/debug_info.h:72-95]()

## DWARF Data Structure Hierarchy

Bloaty implements a comprehensive set of classes for processing DWARF data, organized in a clear hierarchy:

```mermaid
classDiagram
    class InfoReader {
        +File dwarf_
        +GetCUIter()
        -abbrev_tables_
        -stmt_list_map_
    }
    
    class CUIter {
        +NextCU()
        -section_
        -next_unit_
    }
    
    class CU {
        +CompilationUnitSizes unit_sizes_
        +GetDIEReader()
        +unit_name()
        -ReadHeader()
        -ReadTopLevelDIE()
    }
    
    class DIEReader {
        +ReadCode()
        +ReadAttributes()
        +SkipChildren()
        -remaining_
        -depth_
    }
    
    class AbbrevTable {
        +ReadAbbrevs()
        +GetAbbrev()
        -abbrev_
    }
    
    class AttrValue {
        +ParseAttr()
        +IsUint()
        +IsString()
        +GetUint()
        +GetString()
        -ResolveIndirectString()
        -ResolveDoubleIndirectString()
    }
    
    class CompilationUnitSizes {
        +dwarf64()
        +address_size()
        +dwarf_version()
        +ReadDWARFOffset()
        +ReadAddress()
        +ReadInitialLength()
    }
    
    InfoReader --> CUIter : creates
    CUIter --> CU : populates
    CU --> DIEReader : creates
    CU --> AbbrevTable : uses
    DIEReader --> AttrValue : parses attributes using
    CU --> CompilationUnitSizes : contains
    AttrValue --> CU : resolves values using
```

Sources: [src/dwarf/debug_info.h:99-317](), [src/dwarf/attr.h:28-117]()

## Core DWARF Data Structures

### Compilation Unit (CU)

The `CU` class represents a DWARF Compilation Unit, which typically corresponds to a source file. It contains header information about the unit and provides methods to access its contents.

Key properties of a Compilation Unit:
- DWARF version
- Address size (32-bit or 64-bit)
- Unit type (regular, skeleton, split, etc.)
- Debug abbreviation table reference
- Unit name (typically the source file name)

```cpp
// CU class usage example
dwarf::InfoReader reader(dwarf_file);
dwarf::CUIter iter = reader.GetCUIter(dwarf::InfoReader::Section::kDebugInfo);
dwarf::CU cu;

while (iter.NextCU(reader, &cu)) {
    std::cout << "Parsing CU with name=" << cu.unit_name() << "\n";
    // Process the CU...
}
```

Sources: [src/dwarf/debug_info.h:253-316](), [src/dwarf/debug_info.cc:125-248]()

### Debug Information Entries (DIEs)

DIEs are the core elements in DWARF that describe program entities like variables, functions, types, etc. The `DIEReader` class is used to iterate through DIEs within a Compilation Unit.

```cpp
// DIEReader usage example
dwarf::DIEReader die_reader = cu.GetDIEReader();
while (auto abbrev = die_reader.ReadCode(cu)) {
    die_reader.ReadAttributes(
        cu, abbrev, [](uint16_t tag, dwarf::AttrValue val) {
        // Process attribute
    });
}
```

Sources: [src/dwarf/debug_info.h:320-340](), [src/dwarf/debug_info.cc:250-291]()

### Abbreviation Tables

DWARF uses abbreviations to reduce file size. The `AbbrevTable` class parses and stores the abbreviation data, which defines the tags and attributes for DIEs.

Key components:
- Abbreviation code (unique identifier)
- Tag (indicating what the DIE represents, e.g., function, variable)
- Child flag (indicating if the DIE has children)
- List of attributes (name-form pairs)

Sources: [src/dwarf/debug_info.h:150-202](), [src/dwarf/debug_info.cc:26-75]()

## DWARF Attribute Processing

### Attribute Value Representation

The `AttrValue` class represents attribute values in DWARF. Attributes can have different forms (encoding methods) and types (uint, string, etc.).

Key features:
- Forms handling (over 30 different DWARF attribute form types)
- Type conversions (to uint, string)
- Resolving indirect references
- Handling special DWARF features like LEB128 encoding

```mermaid
flowchart TD
    ParseAttr["AttrValue::ParseAttr()"] --> FormSwitch{"Form Type?"}
    
    FormSwitch -->|"DW_FORM_addr"| ReadAddr["Read Address\n(size based on CU)"]
    FormSwitch -->|"DW_FORM_string"| ReadString["Read Null-Terminated String"]
    FormSwitch -->|"DW_FORM_block"| ReadBlock["Read Data Block"]
    FormSwitch -->|"DW_FORM_ref*"| ReadRef["Read Reference"]
    FormSwitch -->|"DW_FORM_strp"| ReadIndirectStr["Read .debug_str Reference"]
    FormSwitch -->|"DW_FORM_indirect"| ReadIndirectForm["Read Form, Then Parse Again"]
    FormSwitch -->|"DW_FORM_strx*"| ReadStrOffset["Read String Offset\n(needs resolution)"]
    FormSwitch -->|"DW_FORM_addrx*"| ReadAddrIndex["Read Address Index\n(needs resolution)"]
    
    ReadIndirectForm --> ParseAttr
    
    ReadStrOffset --> UnresolvedString["Create UnresolvedString AttrValue"]
    ReadAddrIndex --> UnresolvedUint["Create UnresolvedUint AttrValue"]
    
    subgraph "Later Resolution"
        GetValue["GetString()/GetUint()"] --> CheckType{"Needs Resolution?"}
        CheckType -->|"Yes"| Resolve["Resolve value using CU context"]
        CheckType -->|"No"| Return["Return stored value"]
    end
```

Sources: [src/dwarf/attr.h:28-117](), [src/dwarf/attr.cc:28-242]()

### Attribute Forms

DWARF defines numerous forms for attribute values. The most common include:

| Form Type | Description | Handling in Bloaty |
|-----------|-------------|-------------------|
| DW_FORM_addr | Address (4 or 8 bytes) | Read based on CU address size |
| DW_FORM_string | Null-terminated string | Read directly from DIE |
| DW_FORM_strp | Offset into .debug_str | Read from .debug_str section |
| DW_FORM_block* | Variable-sized data block | Read with specified size |
| DW_FORM_data* | Fixed-size data (1-16 bytes) | Read based on size |
| DW_FORM_flag | Boolean flag | Read as uint |
| DW_FORM_ref* | Reference within CU | Read based on reference size |
| DW_FORM_indirect | Form specified in data | Read form then parse attribute |
| DW_FORM_strx* | String index (DWARF v5) | Read, then resolve via str_offsets |
| DW_FORM_addrx* | Address index (DWARF v5) | Read, then resolve via addr table |

Sources: [src/dwarf/attr.cc:128-242]()

### Attribute Resolution Process

Some attribute forms (like `DW_FORM_strx*` and `DW_FORM_addrx*`) require delayed resolution because they reference data that may depend on values from other attributes.

```mermaid
sequenceDiagram
    participant DIE as DIEReader
    participant AV as AttrValue
    participant CU
    participant DR as DebugReader
    
    DIE->>AV: ParseAttr(form, data)
    
    alt Form requires immediate resolution
        AV->>AV: Read and store direct value
    else Form requires delayed resolution
        AV->>AV: Store reference value and mark as unresolved
    end
    
    AV-->>DIE: Return AttrValue object
    
    Note over DIE,AV: Later when value is needed:
    
    DIE->>AV: GetString(cu) or GetUint(cu)
    
    alt Value is unresolved
        AV->>CU: Get info needed for resolution
        CU->>DR: Access relevant debug section
        DR-->>CU: Return raw data
        CU-->>AV: Return resolution context
        AV->>AV: Resolve reference to actual value
    end
    
    AV-->>DIE: Return resolved value
```

Sources: [src/dwarf/attr.cc:50-126](), [src/dwarf/attr.h:73-93]()

## Special DWARF Features Handling

### DWARF Version Support

Bloaty supports DWARF versions 2 through 5, with version-specific handling:

```cpp
// Example version-specific handling
if (cu.unit_sizes().dwarf_version() <= 2) {
    // DWARF v2 behavior
} else {
    // DWARF v3+ behavior
}
```

Sources: [src/dwarf/debug_info.cc:134-172]()

### Address Size Support

DWARF can use different address sizes (typically 4 or 8 bytes). Bloaty handles both:

```cpp
switch (cu.unit_sizes().address_size()) {
    case 4:
        // 32-bit address handling
    case 8:
        // 64-bit address handling
}
```

Sources: [src/dwarf/attr.cc:170-178](), [src/dwarf/debug_info.h:100-146]()

### DWARF64 Format Support

DWARF can use either 32-bit or 64-bit offsets. Bloaty detects and handles both formats:

```cpp
if (cu.unit_sizes().dwarf64()) {
    // Read 64-bit offset
} else {
    // Read 32-bit offset
}
```

Sources: [src/dwarf/debug_info.h:100-146](), [src/dwarf/debug_info.cc:77-96]()

## Usage Pattern in Bloaty

Bloaty uses these DWARF data structures to map binary addresses to source code elements. The typical usage flow is:

1. Initialize an `InfoReader` with the DWARF file data
2. Get a `CUIter` to iterate through compilation units
3. For each CU, get a `DIEReader` to read its DIEs
4. Process DIE attributes to extract information about program elements

This process allows Bloaty to create detailed hierarchical breakdowns of binary size by file, function, line number, etc.

Sources: [src/dwarf/debug_info.h:16-46]()

---

# Page: Custom Data Sources

# Custom Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/using.md](doc/using.md)
- [regen-readme.py](regen-readme.py)
- [src/bloaty.cc](src/bloaty.cc)
- [src/bloaty.proto](src/bloaty.proto)
- [src/bloaty_package.bloaty](src/bloaty_package.bloaty)
- [tests/README.md](tests/README.md)

</details>



Custom data sources in Bloaty McBloatface allow you to define specialized views of binary size data by transforming the output from built-in data sources. While Bloaty provides several built-in data sources (like sections, segments, symbols, etc.), custom data sources let you transform these using regular expressions to create more meaningful categorizations for your specific analysis needs.

## Purpose and Mechanism

Custom data sources transform the labels of existing data sources using regular expression patterns and replacements. This is particularly useful when you want to:

1. Group related elements together (like grouping files by library/package)
2. Simplify complex labels for better readability
3. Extract specific components from verbose labels
4. Create domain-specific views of the binary size data

The diagram below illustrates how custom data sources work:

```mermaid
flowchart TD
    subgraph "Input Data"
        BS["Built-in Data Source\ne.g. compileunits"]
    end
    
    subgraph "Custom Data Source Definition"
        NAME["name: 'custom_name'"]
        BASE["base_data_source: 'compileunits'"]
        R1["rewrite: { pattern, replacement }"]
        R2["rewrite: { pattern, replacement }"]
        R3["rewrite: { pattern, replacement }"]
    end
    
    subgraph "Processing"
        NM["NameMunger\napplies regex transformations"]
    end
    
    subgraph "Output"
        CS["Custom Data Source\ntransformed labels"]
    end
    
    BS --> NM
    NAME --> CS
    BASE --> NM
    R1 --> NM
    R2 --> NM
    R3 --> NM
    NM --> CS
```

Sources: [src/bloaty.cc:203-222](), [src/bloaty.proto:83-106]()

## How Custom Data Sources Work

When you define a custom data source, you're creating a new view that:

1. Takes input from a built-in data source
2. Applies a series of regex transformations to the labels
3. Presents the transformed results in Bloaty's output

The following diagram shows the detailed flow of data through a custom data source:

```mermaid
sequenceDiagram
    participant User
    participant Options as "Options\nProto"
    participant Bloaty as "BloatyMain"
    participant Base as "Base Data Source"
    participant NameMunger as "NameMunger"
    participant Custom as "Custom Data Source"
    participant Output as "RollupOutput"
    
    User->>Options: Define custom_data_source
    Options->>Bloaty: Load configuration
    Bloaty->>Base: Collect raw data
    Base->>Bloaty: Return raw labels
    
    loop For each label
        Bloaty->>NameMunger: Munge(label)
        NameMunger->>NameMunger: Try each regex in order
        NameMunger->>Custom: Return transformed label
    end
    
    Custom->>Output: Rollup transformed data
    Output->>User: Display hierarchical results
```

Sources: [src/bloaty.cc:1080-1195]()

## Defining Custom Data Sources

Custom data sources are defined using Protocol Buffers format, either in a configuration file or using the API. Each custom data source requires three components:

1. **name**: A unique identifier for the new data source
2. **base_data_source**: The built-in data source to transform (must be a built-in source, not another custom source)
3. **rewrite rules**: One or more regex pattern/replacement pairs

Here's the structure of a custom data source definition:

```
custom_data_source: {
  name: "your_custom_source"
  base_data_source: "built_in_source"
  
  rewrite: {
    pattern: "regex_pattern"
    replacement: "replacement_text"
  }
  
  rewrite: {
    pattern: "another_pattern"
    replacement: "another_replacement"
  }
  
  // More rewrite rules as needed
}
```

The regex patterns follow [RE2 syntax](https://github.com/google/re2/wiki/Syntax), and the replacement can reference capture groups using `\1`, `\2`, etc. The rules are applied in order, and processing stops at the first matching rule.

Sources: [src/bloaty.proto:83-106](), [doc/using.md:644-686]()

## Rewrite Rule Processing

The core of custom data sources is the `NameMunger` class, which applies regex transformations to labels:

```mermaid
classDiagram
    class NameMunger {
        -vector~pair~ReImpl*,string~~ regexes_
        +AddRegex(string regex, string replacement)
        +Munge(string_view name) const: string
    }
    
    class RangeSink {
        -vector~pair~DualMap*,NameMunger*~~ outputs_
        +AddOutput(DualMap* map, NameMunger* munger)
        +AddFileRange(const char* analyzer, string_view name, uint64_t offset, uint64_t size)
    }
    
    NameMunger --> RangeSink: Used by
```

When processing a label:
1. Each regex is tried in order
2. When a match is found, the pattern is replaced with the replacement text
3. Capture groups from the pattern can be referenced in the replacement
4. If no pattern matches, the original label is used

Sources: [src/bloaty.cc:203-222]()

## Example: Grouping by Package

A common use case is grouping compile units by package or library. For example, the `bloaty_package` custom data source groups source files into packages:

```
custom_data_source: {
  name: "bloaty_package"
  base_data_source: "compileunits"

  rewrite: {
    pattern: "^(\\.\\./)?src"
    replacement: "src"
  }
  rewrite: {
    pattern: "^(\\.\\./)?(third_party/\\w+)"
    replacement: "\\2"
  }
}
```

This transforms compile unit paths like:
- `third_party/protobuf/src/google/protobuf/descriptor.cc` → `third_party/protobuf`
- `src/bloaty.cc` → `src`

When applied, this gives a much clearer breakdown by dependency:

Before (raw compileunits):
```
  17.2%  5.08Mi   4.3%   295Ki    third_party/protobuf/src/google/protobuf/descriptor.cc
   7.3%  2.14Mi   2.6%   179Ki    third_party/protobuf/src/google/protobuf/descriptor.pb.cc
   4.6%  1.36Mi   1.1%  78.4Ki    third_party/protobuf/src/google/protobuf/text_format.cc
   ...
```

After (with bloaty_package):
```
  56.6%  16.7Mi  16.6%  1.11Mi    third_party/protobuf
  24.9%  7.35Mi  68.5%  4.58Mi    third_party/capstone
   9.4%  2.77Mi   3.2%   221Ki    third_party/re2
   4.6%  1.36Mi   4.1%   280Ki    src
   ...
```

Sources: [src/bloaty_package.bloaty:1-13](), [doc/using.md:687-732]()

## Using Custom Data Sources

You can use custom data sources in two ways:

1. **Configuration file**: Define custom sources in a config file and load with `-c`:
   ```
   $ bloaty -c your_config.bloaty -d your_custom_source binary
   ```

2. **Hierarchical analysis**: Combine custom sources with other sources for deeper insight:
   ```
   $ bloaty -c your_config.bloaty -d your_custom_source,symbols binary
   ```

The configuration file is a Protocol Buffer text format file containing the `Options` message defined in `src/bloaty.proto`.

Custom data sources are particularly useful for:
- Grouping code by team or component
- Identifying third-party contributions to binary size
- Creating organizational views of your codebase
- Focusing on specific parts of your binary

Sources: [doc/using.md:333-345](), [doc/using.md:706-785]()

## Implementation Details

Internally, Bloaty implements custom data sources using the following components:

1. **Options Proto**: Defines the custom data source structure
2. **NameMunger**: Applies regex patterns to labels
3. **RangeSink**: Collects and transforms the data
4. **Rollup**: Aggregates the transformed data

When a range is added:
1. The original label comes from the base data source
2. Each custom data source has a NameMunger with its rewrite rules
3. The label is transformed by the NameMunger's `Munge()` method
4. The transformed label is used when adding the range to the output

```mermaid
flowchart LR
    subgraph "RangeSink"
        direction TB
        AR["AddFileRange()"]
        AV["AddVMRange()"]
    end
    
    subgraph "For each output"
        direction TB
        NM["NameMunger"]
        DM["DualMap"]
    end
    
    AR --> NM
    AV --> NM
    NM -->|"transformed\nlabel"| DM
    
    subgraph "Label transformation"
        direction TB
        L1["Original: third_party/protobuf/src/descriptor.cc"]
        L2["Transformed: third_party/protobuf"]
    end
    
    NM --> L1
    L1 -->|"Apply regex\nrules"| L2
```

Sources: [src/bloaty.cc:1080-1195](), [src/bloaty.cc:203-222]()

## Best Practices

When creating custom data sources, consider these best practices:

1. **Start with the right base source**: Choose a base data source that contains the information you need (e.g., `compileunits` for file grouping, `symbols` for function grouping)

2. **Test your regexes**: Regex patterns can be tricky; test them separately before using in Bloaty

3. **Order matters**: Patterns are tried in order, so put more specific patterns first

4. **Use capture groups**: Use `\1`, `\2` etc. in replacements to preserve parts of the original label

5. **Keep it simple**: Too many complex rewrite rules can be hard to maintain

6. **Document your custom sources**: Add comments to explain the purpose of each source and pattern

7. **Combine with hierarchical analysis**: For deeper insights, use your custom source with another data source, like `-d custom_source,symbols`

Sources: [doc/using.md:644-785]()

## See Also

For information about built-in data sources that can serve as the base for your custom data sources, see [Data Sources](#3) in the Bloaty documentation.

For an example of how to use configuration files for larger Bloaty analyses, see [Configuration Files](#8) in the command-line interface documentation.

---

# Page: Disassembly Features

# Disassembly Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bloaty.cc](src/bloaty.cc)
- [src/disassemble.cc](src/disassemble.cc)

</details>



This document describes the disassembly capabilities in Bloaty McBloatface, which allow users to view the machine code instructions of specific functions in a binary file. These features help users analyze the assembly code that contributes to binary size and understand the low-level implementation details of their programs.

## Overview

Bloaty's disassembly feature provides the ability to:

1. Disassemble a specific function by name using the `--disassemble` flag
2. Display assembly instructions with their addresses and byte representations
3. Generate readable assembly output with local labels for branch targets
4. Map cross-references to other functions when possible

The disassembly functionality is built on top of the [Capstone](https://www.capstone-engine.org/) disassembly framework, which supports multiple architectures including x86, ARM, MIPS, and more.

Sources: [src/disassemble.cc:135-226]()

## Architecture and Components

Bloaty's disassembly system consists of the following main components:

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        CLI["CLI Parser"]
        DisassembleFlag["--disassemble=FUNCTION Option"]
    end

    subgraph "Core Components"
        BloatyObj["Bloaty Object"]
        DisassembleFunction["DisassembleFunction"]
        DisassemblyInfo["DisassemblyInfo Struct"]
    end

    subgraph "Disassembly Engine"
        Capstone["Capstone Engine"]
        DisassembleFn["DisassembleFunction()"]
        FindRefs["DisassembleFindReferences()"]
        JumpTargets["TryGetJumpTarget()"]
    end

    subgraph "Output"
        RollupOutput["RollupOutput"]
        disassembly["disassembly_ string"]
    end

    CLI --> DisassembleFlag
    DisassembleFlag --> BloatyObj
    BloatyObj --> DisassembleFunction
    DisassembleFunction --> DisassembleFn
    DisassemblyInfo --> DisassembleFn
    DisassembleFn --> Capstone
    DisassembleFn --> JumpTargets
    FindRefs --> Capstone
    DisassembleFn --> disassembly
    disassembly --> RollupOutput
```

Sources: [src/bloaty.cc:1951-1964](), [src/disassemble.cc:135-226]()

### Key Components

1. **DisassemblyInfo Structure**: Contains the information needed for disassembly:
   - Function text (machine code bytes)
   - Architecture (e.g., x86, ARM)
   - Mode (e.g., 32-bit, 64-bit)
   - Start address of the function
   - Symbol map for cross-reference resolution

2. **Core Disassembly Functions**:
   - `DisassembleFunction`: Main function that performs disassembly of a function
   - `DisassembleFindReferences`: Finds cross-references in the disassembled code
   - `TryGetJumpTarget`: Identifies jump targets in assembly instructions

3. **Integration with Bloaty**:
   - `Bloaty::DisassembleFunction`: Method that locates and disassembles a requested function

Sources: [src/disassemble.cc:43-94](), [src/disassemble.cc:96-133](), [src/bloaty.cc:1951-1964]()

## Disassembly Process

The disassembly process follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line"
    participant Bloaty as "Bloaty Object"
    participant ObjFile as "Object File"
    participant Disasm as "DisassembleFunction"
    participant Capstone as "Capstone Engine"

    User->>CLI: --disassemble=<function>
    CLI->>Bloaty: DisassembleFunction(function, options)
    loop For each input file
        Bloaty->>ObjFile: GetDisassemblyInfo(function)
        ObjFile-->>Bloaty: DisassemblyInfo
        alt Found function
            Bloaty->>Disasm: DisassembleFunction(info)
            Disasm->>Capstone: Initialize(arch, mode)
            Disasm->>Capstone: Disassemble(text, address)
            Capstone-->>Disasm: Instruction List
            Disasm->>Disasm: Process Jump Targets
            Disasm->>Disasm: Format Output
            Disasm-->>Bloaty: Disassembly Text
            Bloaty->>Bloaty: output.SetDisassembly(text)
            Bloaty-->>CLI: Success
        end
    end
    CLI-->>User: Display Disassembly
```

Sources: [src/bloaty.cc:1951-1964](), [src/disassemble.cc:135-226]()

### Detailed Steps

1. **Function Lookup**:
   - User specifies a function name with `--disassemble=FUNCTION`
   - Bloaty searches for this function in all input files
   - If found, it extracts the function's bytes, address, and architecture information

2. **Disassembly Generation**:
   - Initializes the Capstone disassembly engine with the appropriate architecture and mode
   - Disassembles the function's machine code bytes
   - Identifies local jump targets within the function
   - Assigns numerical labels to these jump targets

3. **Output Formatting**:
   - Cleans up the assembly output for better readability (removing unnecessary prefixes)
   - Formats instructions with labels, mnemonics, and operands
   - Replaces memory addresses with symbol names when possible

4. **Result Presentation**:
   - The disassembled function is added to the `RollupOutput` object
   - The command-line interface displays the disassembly

Sources: [src/disassemble.cc:135-226](), [src/bloaty.cc:707-709]()

## Assembly Output Format

The disassembly output is formatted as follows:

```
 Label Mnemonic Operands
     0: mov      rax,rsp
        sub      rsp,0x10
        mov      QWORD[rsp],rbx
        lea      rbx,[rip+0x374f5]
     >1: call     _ZN6google8protobuf2io24ZeroCopyOutputStreamImpl5FlushEv
        mov      rbx,QWORD[rsp]
        add      rsp,0x10
        ret
```

Key features of the output format:

- Local labels for jump targets (e.g., `0:`, `>1:`)
- Cleaned up mnemonics and operands for better readability
- Jump targets are displayed as either local labels or function names
- Arrow indicators (`>` or `<`) show forward/backward jumps to local labels

Sources: [src/disassemble.cc:174-221]()

## Command-Line Usage

To use the disassembly feature, specify the function to disassemble with the `--disassemble` flag:

```
bloaty --disassemble=function_name binary_file
```

For example:
```
bloaty --disassemble=main my_program
```

This command will search for the function named "main" in the binary file "my_program" and display its disassembly.

Sources: [src/bloaty.cc:1987-1988](), [src/bloaty.cc:2174-2176]()

## Architecture Support

Bloaty's disassembly supports multiple architectures through the Capstone engine. While the code is designed to work with various architectures, some features are architecture-specific:

| Architecture | Support Level | Notes |
|--------------|--------------|-------|
| x86/x86-64   | Full         | Special handling for LEA and NOP instructions |
| ARM          | Basic        | Supported through Capstone |
| MIPS         | Basic        | Supported through Capstone |
| Others       | Basic        | Basic disassembly supported |

Additionally, the `DisassembleFindReferences` function that analyzes code for cross-references is currently limited to x86 architectures only.

Sources: [src/disassemble.cc:44-46](), [src/disassemble.cc:183-196]()

## Implementation Details

### Jump Target Detection

The `TryGetJumpTarget` function detects jump instructions and extracts their target addresses:

```mermaid
flowchart TD
    start["TryGetJumpTarget()"]
    checkArch["Check Architecture"]
    checkX86["Handle x86 Instructions"]
    checkJump["Is Jump/Call?"]
    checkOp["Is Immediate Operand?"]
    getTarget["Extract Target Address"]
    returnTrue["Return true"]
    returnFalse["Return false"]

    start --> checkArch
    checkArch --> checkX86
    checkX86 --> checkJump
    checkJump -->|"Yes"| checkOp
    checkJump -->|"No"| returnFalse
    checkOp -->|"Yes"| getTarget
    checkOp -->|"No"| returnFalse
    getTarget --> returnTrue
```

The function handles specific instruction types for each architecture:
- For x86: JAE, JA, JBE, JB, JCXZ, JECXZ, JE, JGE, JG, JLE, JL, JMP, JNE, JNO, JNP, JNS, JO, JP, JS, CALL

Sources: [src/disassemble.cc:96-133]()

### Assembly Formatting

The disassembly formatting process improves the readability of assembly code by:

1. Removing unnecessary prefixes (e.g., "word ptr")
2. Converting size prefixes to uppercase (e.g., "qword ptr" → "QWORD")
3. Removing spaces from operands
4. Creating local labels for jump targets
5. Resolving function references when possible

Sources: [src/disassemble.cc:183-196](), [src/disassemble.cc:198-218]()

## Limitations

1. **Experimental Status**: The disassembly feature is marked as experimental in the Bloaty command-line help
2. **Limited Architecture-Specific Features**: While basic disassembly works on all architectures supported by Capstone, some optimizations (like reference finding) only work on x86
3. **No Control Flow Visualization**: The disassembly shows instructions linearly without visual representation of control flow
4. **Function Identification**: Relies on symbol tables to locate functions, which may not be available in stripped binaries
5. **Cross-Reference Finding**: The `DisassembleFindReferences` function is currently limited to x86 and primarily detects RIP-relative addressing

Sources: [src/disassemble.cc:44-46](), [src/bloaty.cc:1987-1988]()

## Integration with Size Analysis

The disassembly feature complements Bloaty's size analysis capabilities by allowing users to:

1. Identify specific functions that contribute significantly to binary size
2. Analyze the implementation details of these functions 
3. Understand how compiler optimizations affect code size
4. Find potential size optimization opportunities at the assembly level

When used with Bloaty's size analysis features, disassembly provides a deeper understanding of what's contributing to binary size.

Sources: [src/bloaty.cc:1951-1964](), [src/bloaty.cc:2323-2326]()

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [tests/lit.cfg](tests/lit.cfg)

</details>



This document provides a comprehensive guide to building Bloaty McBloatface from source and running its test suite. It covers build system configuration, dependencies, platform-specific instructions, and details about the testing infrastructure.

## Build System Overview

Bloaty uses CMake as its build system with support for multiple platforms including Linux, macOS, and Windows. The build system manages dependencies, configuration options, and generates the appropriate build files for your platform.

```mermaid
flowchart TD
    subgraph "Build System Structure"
        CMake["CMakeLists.txt"]
        CMake --> Dependencies["Third-party dependencies"]
        CMake --> BuildOptions["Build options"]
        CMake --> Targets["Build targets"]
        
        Targets --> Bloaty["bloaty executable"]
        Targets --> LibBloaty["libbloaty library"]
        Targets --> Tests["Test targets"]
        
        Dependencies --> RE2["RE2\n(regex library)"]
        Dependencies --> Capstone["Capstone\n(disassembly)"]
        Dependencies --> Protobuf["Protocol Buffers"]
        Dependencies --> Zlib["Zlib"]
        Dependencies --> Abseil["Abseil-cpp"]
        Dependencies --> Demumble["Demumble"]
        Dependencies --> GoogleTest["GoogleTest\n(for testing)"]
    end
```

Sources: [CMakeLists.txt:1-410](), [.gitmodules:1-22]()

### Requirements

To build Bloaty, you'll need:

1. A C++17 compatible compiler (GCC, Clang, or MSVC)
2. CMake 3.5 or newer
3. Git (for checking out submodules)
4. Python (for running tests)

Optional dependencies that will be used if found in the system:
- RE2 library
- Capstone library
- Protocol Buffers
- Zlib
- Abseil-cpp

Sources: [CMakeLists.txt:1-9](), [CMakeLists.txt:19-58]()

## Dependencies Management

Bloaty manages its dependencies through Git submodules and system packages. The build system will automatically look for system versions of the required libraries and use them if available. If not, it will use the bundled versions in the `third_party` directory.

```mermaid
flowchart TD
    subgraph "Dependency Management Flow"
        Start["CMake configuration"]
        Start --> CheckSystem["Check for system libraries"]
        CheckSystem --> Decision{"System library\navailable?"}
        Decision -->|Yes| UseSystem["Use system library"]
        Decision -->|No| UseSubmodule["Use bundled submodule"]
        
        subgraph "Git Submodules"
            Submodules["Initialization"]
            Submodules --> RE2Git["third_party/re2"]
            Submodules --> CapstoneGit["third_party/capstone"]
            Submodules --> ProtobufGit["third_party/protobuf"]
            Submodules --> ZlibGit["third_party/zlib"]
            Submodules --> AbseilGit["third_party/abseil-cpp"]
            Submodules --> GoogleTestGit["third_party/googletest"]
            Submodules --> DemumbleGit["third_party/demumble"]
        end
        
        UseSubmodule --> Submodules
    end
```

Sources: [CMakeLists.txt:68-72](), [CMakeLists.txt:103-163](), [.gitmodules:1-22]()

## Building Bloaty

### Basic Build Instructions

Here's how to build Bloaty from source:

```bash
# Clone the repository
git clone https://github.com/google/bloaty
cd bloaty

# Initialize submodules
git submodule update --init --recursive

# Create a build directory
mkdir build
cd build

# Configure with CMake
cmake ..

# Build
cmake --build .
```

Sources: [CMakeLists.txt:68-72](), [CMakeLists.txt:326-328]()

### Build Options

Bloaty provides several build options you can configure with CMake:

| Option | Default | Description |
|--------|---------|-------------|
| BLOATY_ENABLE_ASAN | OFF | Enable address sanitizer |
| BLOATY_ENABLE_UBSAN | OFF | Enable undefined behavior sanitizer |
| BLOATY_ENABLE_CMAKETARGETS | ON | Enable installing cmake target files |
| BLOATY_ENABLE_BUILDID | ON | Enable build id |
| BLOATY_ENABLE_RE2 | ON | Enable the support for regular expression functions |
| BLOATY_PREFER_SYSTEM_CAPSTONE | YES | Prefer to use the system capstone if available |

To use these options:

```bash
cmake -DBLOATY_ENABLE_ASAN=ON -DBLOATY_ENABLE_UBSAN=ON ..
```

Sources: [CMakeLists.txt:11-17](), [CMakeLists.txt:198-206]()

### Platform-Specific Instructions

#### Linux/Unix

On Linux, you can install system dependencies through your package manager:

```bash
# For Debian/Ubuntu
sudo apt-get install libz-dev libre2-dev libcapstone-dev libprotobuf-dev protobuf-compiler

# Then build with system libraries
cmake ..
```

Sources: [CMakeLists.txt:19-51]()

#### macOS

On macOS, you can use Homebrew to install dependencies:

```bash
brew install re2 capstone protobuf zlib

# Then build with system libraries
cmake ..
```

Sources: [CMakeLists.txt:19-51](), [.github/workflows/build.yml:58-106]()

#### Windows

On Windows, the build system will use the bundled submodules by default:

```bash
# Create a build directory
mkdir build
cd build

# Configure with CMake (select your Visual Studio version)
cmake -G "Visual Studio 17 2022" -A x64 ..

# Build
cmake --build . --config Release
```

Sources: [CMakeLists.txt:82-98](), [.github/workflows/build.yml:13-57]()

## Testing Framework

Bloaty uses multiple testing frameworks for different testing purposes:

```mermaid
flowchart TD
    subgraph "Bloaty Testing Architecture"
        TestSystem["Testing System"]
        TestSystem --> UnitTests["Unit Tests\n(GoogleTest)"]
        TestSystem --> IntegrationTests["Integration Tests\n(LLVM Integrated Tester)"]
        TestSystem --> FuzzTests["Fuzz Testing"]
        
        UnitTests --> RangeMapTest["range_map_test"]
        UnitTests --> BloatyTest["bloaty_test"]
        UnitTests --> BloatyTestPE["bloaty_test_pe"]
        UnitTests --> BloatyMiscTest["bloaty_misc_test"]
        
        IntegrationTests --> LIT["LIT\n(LLVM Integrated Tester)"]
        IntegrationTests --> FileCheck["FileCheck\n(validates test output)"]
        
        FuzzTests --> FuzzTest["fuzz_test"]
        FuzzTests --> FuzzTarget["fuzz_target"]
    end
```

Sources: [CMakeLists.txt:344-403](), [tests/lit.cfg:1-54]()

### Unit Tests (GoogleTest)

Bloaty uses GoogleTest for its unit testing framework. The main test targets are:

1. `range_map_test` - Tests for the RangeMap component
2. `bloaty_test` - Main tests for Bloaty functionality on ELF/Mach-O formats
3. `bloaty_test_pe` - Tests specific to PE file format
4. `bloaty_misc_test` - Miscellaneous tests

To run the unit tests:

```bash
# Build and run all tests
cmake --build . --target test

# Or run individual tests
./range_map_test
./bloaty_test
```

Sources: [CMakeLists.txt:373-402]()

### Integration Tests (LIT)

Bloaty uses LLVM's Integrated Tester (LIT) for integration testing, which requires:

1. Python
2. The LIT script
3. FileCheck utility (from LLVM)
4. yaml2obj utility (from LLVM)

To run the integration tests:

```bash
# Build and run LIT tests
cmake --build . --target check-bloaty
```

Sources: [CMakeLists.txt:347-365](), [tests/lit.cfg:1-54]()

### Fuzz Testing

Bloaty includes fuzz testing capabilities:

1. `fuzz_test` - Runs the fuzzer against a corpus of test files
2. `fuzz_target` - Target built for integration with libFuzzer or OSS-Fuzz

To run the fuzz tests:

```bash
# Run fuzz testing with the test corpus
./fuzz_test
```

Sources: [CMakeLists.txt:386-402](), [CMakeLists.txt:321-325]()

## Continuous Integration

Bloaty uses GitHub Actions for continuous integration to ensure code quality across multiple platforms.

```mermaid
flowchart TD
    subgraph "CI/CD Process"
        PR["Pull Request"]
        PR --> CITrigger["GitHub Actions Triggered"]
        
        CITrigger --> MatrixBuilds["Matrix Build Strategy"]
        
        MatrixBuilds --> Windows["Windows Builds\n(Win32, x64)"]
        MatrixBuilds --> MacOS["macOS Builds\n(default, fmodules)"]
        MatrixBuilds --> Ubuntu["Ubuntu Builds\n(GCC, Clang)"]
        
        Windows --> WinBuild["Build Bloaty"]
        Windows --> WinTest["Run Tests"]
        
        MacOS --> MacBuild["Build Bloaty"]
        MacOS --> MacTest["Run Tests"]
        
        Ubuntu --> UbuntuBuild["Build Bloaty"]
        Ubuntu --> UbuntuTest["Run Tests"]
        
        WinTest --> Results["CI Results"]
        MacTest --> Results
        UbuntuTest --> Results
    end
```

Sources: [.github/workflows/build.yml:1-157]()

### GitHub Actions Workflow

The CI pipeline performs the following steps for each platform:

1. Build LLVM tools needed for testing (FileCheck, yaml2obj)
2. Configure Bloaty with CMake
3. Build Bloaty
4. Run unit tests
5. Run integration tests with LIT

The workflow includes the following build matrices:

- **Windows**: Win32 and x64 architectures
- **macOS**: Default build and build with fmodules
- **Ubuntu**: Build with both GCC and Clang

Sources: [.github/workflows/build.yml:13-157]()

## Debugging and Advanced Options

### Sanitizer Support

Bloaty supports both Address Sanitizer (ASAN) and Undefined Behavior Sanitizer (UBSAN) for catching memory errors and undefined behavior:

```bash
# Enable sanitizers
cmake -DBLOATY_ENABLE_ASAN=ON -DBLOATY_ENABLE_UBSAN=ON ..
```

Sources: [CMakeLists.txt:198-206]()

### Custom Compilation Flags

You can pass custom compilation flags to the build process:

```bash
# With environment variables
CXXFLAGS="-fsanitize=address" cmake ..

# Or with CMake options
cmake -DCMAKE_CXX_FLAGS="-fsanitize=address" ..
```

Sources: [CMakeLists.txt:208-210]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CHANGES.md](CHANGES.md)
- [CMakeLists.txt](CMakeLists.txt)

</details>



This document describes the build system for Bloaty McBloatface, including its dependencies, configuration options, and how the system compiles the project. For information about testing, see [Testing Framework](#7.2).

## 1. Overview

Bloaty uses CMake as its build system, with a minimum required version of 3.5. The build system configures and compiles the main executable, manages dependencies (both system and bundled), and provides testing capabilities.

```mermaid
graph TD
    subgraph "Build System Components"
        CMake["CMakeLists.txt\nMain build configuration"]
        GitModules[".gitmodules\nSubmodule references"]
        SystemDeps["System Dependencies\n(optional)"]
        BundledDeps["Bundled Dependencies\n(third_party/)"]
        BuildTargets["Build Targets\n(bloaty executable, libbloaty)"]
        TestTargets["Test Targets\n(bloaty_test, etc.)"]
    end

    CMake --> SystemDeps
    CMake --> BundledDeps
    CMake --> BuildTargets
    CMake --> TestTargets
    GitModules --> BundledDeps
```

Sources: [CMakeLists.txt:1-10](), [.gitmodules:1-22]()

## 2. Build System Architecture

The build process follows a typical CMake workflow, with some customizations for handling dependencies and platform-specific settings.

```mermaid
flowchart TD
    subgraph "Build Process Flow"
        CMake["CMakeLists.txt"] --> ConfigOptions["Configuration Options"]
        ConfigOptions --> DependencyResolution["Dependency Resolution"]
        DependencyResolution --> CompilerConfig["Compiler Configuration"]
        CompilerConfig --> TargetDefinition["Target Definition"]
        TargetDefinition --> Building["Building"]
        Building --> Testing["Testing (optional)"]
        Testing --> Installation["Installation"]
    end

    subgraph "Dependency Resolution"
        CheckSystem["Check for System Dependencies"] --> |Found| UseSystem["Use System Libraries"]
        CheckSystem --> |Not Found| UseBundled["Use Bundled Libraries"]
        
        CheckSubmodules["Check Git Submodules"] --> UpdateSubmodules["Update Submodules"]
        UpdateSubmodules --> UseBundled
    end

    subgraph "Build Targets"
        LibBloaty["libbloaty\nStatic Library"]
        Bloaty["bloaty\nExecutable"]
        Tests["Test Targets"]
        
        LibBloaty --> Bloaty
        LibBloaty --> Tests
    end
```

Sources: [CMakeLists.txt:68-72](), [CMakeLists.txt:230-343]()

## 3. Dependencies

Bloaty relies on several third-party libraries. The build system first tries to use system-installed versions of these libraries, falling back to bundled versions if necessary.

### 3.1 External Dependencies

| Dependency | Purpose | System Check | Bundled Location |
|------------|---------|--------------|------------------|
| RE2 | Regular expressions | pkg-config | third_party/re2 |
| Capstone | Disassembly framework | pkg-config | third_party/capstone |
| Protobuf | Serialization | pkg-config | third_party/protobuf |
| zlib | Compression | find_package | third_party/zlib |
| Abseil | Utility library | find_package | third_party/abseil-cpp |
| Demumble | Symbol demangling | (always bundled) | third_party/demumble |
| Threads | Threading | find_package | (system only) |

Sources: [CMakeLists.txt:19-58](), [.gitmodules:1-22]()

### 3.2 Dependency Management Diagram

```mermaid
flowchart LR
    subgraph "System Dependencies"
        SysRE2["RE2"]
        SysCapstone["Capstone"]
        SysProtobuf["Protobuf"]
        SysZlib["ZLIB"]
        SysAbseil["Abseil"]
    end

    subgraph "Bundled Dependencies"
        BundledRE2["third_party/re2"]
        BundledCapstone["third_party/capstone"]
        BundledProtobuf["third_party/protobuf"]
        BundledZlib["third_party/zlib"]
        BundledAbseil["third_party/abseil-cpp"]
        BundledGTest["third_party/googletest"]
        BundledDemumble["third_party/demumble"]
    end

    subgraph "CMake Configuration"
        CheckRE2["Check RE2\npkg_search_module(RE2)"]
        CheckCapstone["Check Capstone\npkg_search_module(CAPSTONE)"]
        CheckProtobuf["Check Protobuf\npkg_search_module(PROTOBUF)"]
        CheckZlib["Check ZLIB\nfind_package(ZLIB)"]
        CheckAbseil["Check Abseil\nfind_package(absl)"]
    end

    CheckRE2 --> |Found| SysRE2
    CheckRE2 --> |Not Found| BundledRE2
    CheckCapstone --> |Found| SysCapstone
    CheckCapstone --> |Not Found| BundledCapstone
    CheckProtobuf --> |Found| SysProtobuf
    CheckProtobuf --> |Not Found| BundledProtobuf
    CheckZlib --> |Found| SysZlib
    CheckZlib --> |Not Found| BundledZlib
    CheckAbseil --> |Found| SysAbseil
    CheckAbseil --> |Not Found| BundledAbseil
```

Sources: [CMakeLists.txt:19-58](), [CMakeLists.txt:263-317]()

## 4. Build Options

Bloaty's build system provides several configuration options that can be set when running CMake.

### 4.1 CMake Options

| Option | Default | Description |
|--------|---------|-------------|
| `BLOATY_ENABLE_ASAN` | OFF | Enable address sanitizer |
| `BLOATY_ENABLE_UBSAN` | OFF | Enable undefined behavior sanitizer |
| `BLOATY_ENABLE_CMAKETARGETS` | ON | Enable installing CMake target files |
| `BLOATY_ENABLE_BUILDID` | ON | Enable build ID (for ELF files) |
| `BLOATY_ENABLE_RE2` | ON | Enable regular expression support |
| `BLOATY_PREFER_SYSTEM_CAPSTONE` | YES | Prefer system capstone if available |

Sources: [CMakeLists.txt:11-17](), [CMakeLists.txt:197-205]()

### 4.2 Setting Build Options

Options can be set using the `-D` flag when running CMake:

```
cmake -DBLOATY_ENABLE_ASAN=ON ..
```

### 4.3 Build Types

The default build type is `RelWithDebInfo`. Other supported build types are `Debug`, `Release`, and `MinSizeRel`.

Sources: [CMakeLists.txt:60-66]()

## 5. Build Targets

The build system creates the following main targets:

### 5.1 Library Target

`libbloaty` is a static library that contains most of Bloaty's functionality. This includes:
- Binary format parsers (ELF, Mach-O, PE, WebAssembly)
- Debug information processing (DWARF)
- Core data structures (RangeMap, RangeSink)

Sources: [CMakeLists.txt:233-261]()

### 5.2 Executable Target

The `bloaty` executable is the main command-line interface for the tool. It links against `libbloaty` and all required dependencies.

Sources: [CMakeLists.txt:326-327]()

### 5.3 Dependency Graph

```mermaid
flowchart TD
    subgraph "Main Targets"
        bloaty["bloaty\nsrc/main.cc"]
        libbloaty["libbloaty\nStatic Library"]
    end

    subgraph "Required Dependencies"
        ProtobufLib["Protobuf Library"]
        RE2Lib["RE2 Library"]
        CapstoneLib["Capstone Library"]
        ZlibLib["Zlib Library"]
        AbseilLib["Abseil Libraries"]
        ThreadsLib["Threads Library"]
    end

    bloaty --> libbloaty
    libbloaty --> ProtobufLib
    libbloaty --> RE2Lib
    libbloaty --> CapstoneLib
    libbloaty --> ZlibLib
    libbloaty --> AbseilLib
    libbloaty --> ThreadsLib
```

Sources: [CMakeLists.txt:263-319](), [CMakeLists.txt:326-327]()

## 6. Platform-Specific Configurations

### 6.1 Windows (MSVC)

For MSVC builds, the system:
- Sets the `/EHsc` exception handling flag
- Disables warning 4018
- Defines `_CRT_SECURE_NO_WARNINGS` and `NOMINMAX`
- Configures static runtime linking (`/MT` instead of `/MD`)

Sources: [CMakeLists.txt:82-98](), [CMakeLists.txt:174]()

### 6.2 Unix/Linux

For Unix-like systems:
- Configures compiler flags: `-W -Wall -Wno-sign-compare`
- Adds build ID flag to the linker if enabled: `-Wl,--build-id`
- Enables colored diagnostics when supported

Sources: [CMakeLists.txt:176-178](), [CMakeLists.txt:184-187](), [CMakeLists.txt:190-195]()

## 7. Installation

The build system provides installation targets for the `bloaty` executable:

```
make install
```

This installs:
- The `bloaty` executable to the `bin` directory
- Optionally installs CMake target files to `lib/Bloaty`

Sources: [CMakeLists.txt:331-342](), [CMakeLists.txt:406-408]()

## 8. Fuzzing Support

Bloaty includes support for fuzz testing through:
- A separate `fuzz_target` executable when `LIB_FUZZING_ENGINE` is defined
- A `fuzz_test` target for local testing

Sources: [CMakeLists.txt:321-324](), [CMakeLists.txt:386-387]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [src/main.cc](src/main.cc)
- [tests/bloaty_misc_test.cc](tests/bloaty_misc_test.cc)
- [tests/bloaty_test.cc](tests/bloaty_test.cc)
- [tests/lit.cfg](tests/lit.cfg)
- [tests/strarr.h](tests/strarr.h)
- [tests/test.h](tests/test.h)
- [tests/testdata/fuzz_corpus/7069a01603ddcf775682ee40d6814f4e5559bb5a](tests/testdata/fuzz_corpus/7069a01603ddcf775682ee40d6814f4e5559bb5a)
- [tests/testdata/misc/04-go-binary-with-ref-addr.bin](tests/testdata/misc/04-go-binary-with-ref-addr.bin)
- [tests/testdata/misc/05-implicit-const-and-line-strp.bin](tests/testdata/misc/05-implicit-const-and-line-strp.bin)

</details>



The Bloaty McBloatface testing framework combines unit testing and integration testing to ensure correct functionality across different binary formats and platforms. This page documents the testing infrastructure, how tests are organized, and how to run and write tests for Bloaty.

## Overview

Bloaty uses two primary testing approaches:

1. **Unit tests**: Built with GoogleTest for testing individual components
2. **Integration tests**: Using LLVM Integrated Tester (LIT) for testing complete program behavior

Tests are automatically run via GitHub Actions on multiple platforms (Windows, macOS, Linux) with different compilers to ensure cross-platform compatibility.

Sources: [tests/test.h](), [.github/workflows/build.yml]()

## Testing Architecture

```mermaid
flowchart TD
    subgraph "Test Infrastructure"
        BloatyTest["BloatyTest Class\n(tests/test.h)"]
        GoogleTest["GoogleTest\nFramework"]
        LIT["LLVM Integrated\nTester (LIT)"]
        TestFiles["Test Binary Files"]
    end

    subgraph "CI System"
        GitHub["GitHub Actions"]
        Windows["Windows Runner"]
        macOS["macOS Runner"]
        Ubuntu["Ubuntu Runner"]
    end

    subgraph "Test Implementations"
        UnitTests["Unit Tests\n(bloaty_test.cc,\nbloaty_misc_test.cc)"]
        IntegrationTests["Integration Tests\n(.test files)"]
    end

    BloatyTest --- GoogleTest
    UnitTests --- BloatyTest
    IntegrationTests --- LIT
    
    GitHub --- Windows
    GitHub --- macOS
    GitHub --- Ubuntu
    
    Windows --- UnitTests
    Windows --- IntegrationTests
    macOS --- UnitTests
    macOS --- IntegrationTests
    Ubuntu --- UnitTests
    Ubuntu --- IntegrationTests
    
    TestFiles --- UnitTests
    TestFiles --- IntegrationTests
```

Sources: [tests/test.h](), [.github/workflows/build.yml](), [tests/bloaty_test.cc](), [tests/bloaty_misc_test.cc](), [tests/lit.cfg]()

## BloatyTest Framework

At the core of Bloaty's testing architecture is the `BloatyTest` class in `tests/test.h`. This class derives from GoogleTest's `::testing::Test` and provides common functionality for running Bloaty with various options and verifying its output.

```mermaid
classDiagram
    class TestingTest {
        +SetUp()
        +TearDown()
    }
    
    class BloatyTest {
        -output_ : std::unique_ptr<bloaty::RollupOutput>
        -top_row_ : const bloaty::RollupRow*
        +kUnknown : int
        +kSameAsVM : int
        +CheckConsistencyForRow()
        +CheckCSVConsistency()
        +CheckConsistency()
        +TryRunBloaty()
        +TryRunBloatyWithOptions()
        +RunBloaty()
        +RunBloatyWithOptions()
        +AssertBloatyFails()
        +AssertChildren()
        +FindRow()
    }
    
    TestingTest <|-- BloatyTest
```

### Key Methods

The `BloatyTest` class provides several important methods for test cases:

1. **RunBloaty(strings)**: Runs Bloaty with command-line arguments and asserts success
2. **RunBloatyWithOptions(options, output_options)**: Runs Bloaty with API-level options
3. **AssertBloatyFails(strings, msg_regex)**: Ensures Bloaty fails as expected 
4. **CheckConsistency(options)**: Validates output consistency and correctness
5. **AssertChildren(row, children)**: Validates child rows have expected names and sizes

These methods make it easier to write test cases that verify Bloaty's functionality while handling common testing patterns.

Sources: [tests/test.h:72-290]()

## Unit Tests

Unit tests are implemented using GoogleTest and the `BloatyTest` class. They verify individual features and file format support through various test cases.

### Test Organization

Unit tests are organized by functionality in these main files:

| Test File | Purpose |
|-----------|---------|
| `tests/bloaty_test.cc` | Tests for core functionality with different file formats |
| `tests/bloaty_misc_test.cc` | Tests for edge cases and specific issues |

### Example Test Case

A typical test case runs Bloaty on a test file and verifies the output structure and values:

```cpp
TEST_F(BloatyTest, SimpleObjectFile) {
  std::string file = "02-simple.o";
  uint64_t size;
  ASSERT_TRUE(GetFileSize(file, &size));

  RunBloaty({"bloaty", file});
  EXPECT_GT(top_row_->size.vm, 64);
  EXPECT_LT(top_row_->size.vm, 300);
  EXPECT_EQ(top_row_->size.file, size);
  EXPECT_GT(top_row_->sorted_children.size(), 1);
  
  // More test assertions...
}
```

Test cases verify various aspects of Bloaty's functionality, including:
- File parsing for different formats
- Data source extraction
- Size calculations
- Output formatting
- Error handling

Sources: [tests/bloaty_test.cc](), [tests/bloaty_misc_test.cc]()

## Integration Tests

Integration tests use the LLVM Integrated Tester (LIT) to test Bloaty's command-line interface and output formatting. These tests run Bloaty against test files and verify the output matches expected patterns.

### LIT Configuration

LIT tests are configured in `tests/lit.cfg`, which defines:

1. Test discovery paths
2. Available tools (Bloaty, FileCheck, yaml2obj)
3. Test file format (`.test` files)
4. Substitution variables for test scripts

```mermaid
flowchart LR
    subgraph "LIT Test Execution"
        TestFile[".test File"] --> |"Runs script"| BloatyExec["Bloaty Executable"]
        BloatyExec --> |"Produces output"| Output["Output Text"]
        Output --> |"Verified with"| FileCheck["FileCheck Tool"]
        FileCheck --> |"Pass/Fail"| Result["Test Result"]
    end
```

Integration tests help ensure that Bloaty's command-line interface works as expected and produces correctly formatted output.

Sources: [tests/lit.cfg]()

## Test Binary Files

To test Bloaty's ability to analyze various binary formats, the test suite includes several test binary files:

1. Empty object files
2. Simple object files with known symbols
3. Archive files (`.a`)
4. Shared libraries (`.so`)
5. Executables
6. Stripped binaries
7. Binaries with debug information

These test files enable verification of Bloaty's ability to handle different file formats and extract accurate size information.

Sources: [tests/testdata/misc/05-implicit-const-and-line-strp.bin](), [tests/testdata/fuzz_corpus/7069a01603ddcf775682ee40d6814f4e5559bb5a]()

## Continuous Integration

Bloaty uses GitHub Actions for continuous integration testing across multiple platforms:

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflow"
        Trigger["Code Push/PR"] --> Checkout["Checkout Code"]
        Checkout --> |"Windows"| BuildWindows["Build on Windows"]
        Checkout --> |"macOS"| BuildMac["Build on macOS"]
        Checkout --> |"Ubuntu"| BuildUbuntu["Build on Ubuntu"]
        
        BuildWindows --> TestWindows["Run Windows Tests"]
        BuildMac --> TestMac["Run macOS Tests"]
        BuildUbuntu --> TestUbuntu["Run Ubuntu Tests"]
        
        TestWindows --> |"RUN_TESTS"| UnitWindows["Unit Tests"]
        TestWindows --> |"check-bloaty"| IntegrationWindows["Integration Tests"]
        
        TestMac --> |"test"| UnitMac["Unit Tests"]
        TestMac --> |"check-bloaty"| IntegrationMac["Integration Tests"]
        
        TestUbuntu --> |"test"| UnitUbuntu["Unit Tests"]
        TestUbuntu --> |"check-bloaty"| IntegrationUbuntu["Integration Tests"]
    end
```

The CI configuration:
1. Runs on Windows, macOS, and Ubuntu
2. Tests with multiple compilers (GCC, Clang on Linux)
3. Builds and runs both unit tests and integration tests
4. Verifies cross-platform functionality

Sources: [.github/workflows/build.yml:1-156]()

## Running Tests Locally

To run tests locally:

1. **Build Bloaty with testing enabled**:
   ```
   cmake -B build -D CMAKE_BUILD_TYPE=Debug .
   cmake --build build
   ```

2. **Run unit tests**:
   ```
   cmake --build build --target test
   ```

3. **Run integration tests** (requires LIT and FileCheck):
   ```
   cmake --build build --target check-bloaty
   ```

4. **Run individual test**:
   ```
   ./build/bloaty_test --gtest_filter=BloatyTest.SimpleObjectFile
   ```

Sources: [.github/workflows/build.yml:51-56](), [.github/workflows/build.yml:103-105]()

## Writing New Tests

### Adding Unit Tests

To add a new unit test:

1. Add a new `TEST_F(BloatyTest, NewTestName)` function to an existing test file
2. Use the `RunBloaty()` and assertion methods to verify functionality
3. If needed, add new test binary files to the test data directory

Example:
```cpp
TEST_F(BloatyTest, NewFeatureTest) {
  std::string file = "path/to/test/file";
  RunBloaty({"bloaty", "-d", "newsource", file});
  EXPECT_GT(top_row_->size.vm, 0);
  // More assertions...
}
```

### Adding Integration Tests

To add a new integration test:

1. Create a new `.test` file in the tests directory
2. Write shell commands that run Bloaty with specific options
3. Use FileCheck directives to verify output

Example:
```
// RUN: %bloaty %p/testdata/file.bin -d sections | %FileCheck %s
// CHECK: Total{{.*}}file={{.*}}vm=
// CHECK: .text{{.*}}
// CHECK: .data{{.*}}
```

Sources: [tests/bloaty_test.cc:17-292](), [tests/bloaty_misc_test.cc:17-60]()

## Test Helper Classes

The testing framework includes some helper classes to facilitate testing:

### StrArr

The `StrArr` class in `tests/strarr.h` helps convert C++ string vectors to the C-style string arrays expected by functions like `execve()`:

```cpp
class StrArr {
 public:
  explicit StrArr(const std::vector<std::string>& strings);
  ~StrArr();
  char **get() const;
  size_t size() const;
 private:
  size_t size_;
  std::unique_ptr<char*[]> array_;
};
```

This utility makes it easier for tests to pass command-line arguments to Bloaty.

Sources: [tests/strarr.h:24-50]()

## Conclusion

The Bloaty testing framework provides comprehensive test coverage through a combination of unit tests and integration tests. The testing infrastructure runs tests on multiple platforms via GitHub Actions, ensuring that Bloaty works correctly across different environments and with various binary formats.

To contribute new tests to Bloaty, you can add unit tests using the `BloatyTest` class or integration tests using LIT. The existing test suite provides numerous examples of how to test different aspects of Bloaty's functionality.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/using.md](doc/using.md)
- [regen-readme.py](regen-readme.py)
- [src/bloaty.cc](src/bloaty.cc)
- [src/bloaty.proto](src/bloaty.proto)
- [src/bloaty_package.bloaty](src/bloaty_package.bloaty)
- [src/main.cc](src/main.cc)
- [tests/README.md](tests/README.md)
- [tests/bloaty_misc_test.cc](tests/bloaty_misc_test.cc)
- [tests/bloaty_test.cc](tests/bloaty_test.cc)
- [tests/test.h](tests/test.h)
- [tests/testdata/fuzz_corpus/7069a01603ddcf775682ee40d6814f4e5559bb5a](tests/testdata/fuzz_corpus/7069a01603ddcf775682ee40d6814f4e5559bb5a)
- [tests/testdata/misc/04-go-binary-with-ref-addr.bin](tests/testdata/misc/04-go-binary-with-ref-addr.bin)
- [tests/testdata/misc/05-implicit-const-and-line-strp.bin](tests/testdata/misc/05-implicit-const-and-line-strp.bin)

</details>



This page documents the command line interface for Bloaty McBloatface, a binary size analyzer. It covers command line options, argument processing, and usage patterns to help you effectively use Bloaty for analyzing binary files. For information about the internal workings of Bloaty, see [Core Architecture](#2).

## Overview

Bloaty McBloatface can be invoked from the command line to analyze binary files and understand what contributes to their size. Its command line interface supports various options for analysis configuration, output formatting, and debugging.

```
bloaty [OPTION]... FILE... [-- BASE_FILE...]
```

The main command line processing flow is as follows:

```mermaid
flowchart TD
    A["Command line arguments"] --> B["ParseOptions()"]
    B --> C["Options & OutputOptions objects"]
    C --> D["BloatyMain()"]
    D --> E["RollupOutput"]
    E --> F["Output.Print()"]
    F --> G["Formatted results"]
```

Sources: [src/main.cc:20-47]()

## Command Line Arguments

### Input Files

Input files are specified as positional arguments. You can provide multiple files to analyze them together:

```
bloaty file1.o file2.o file3.o
```

For diff mode, separate base files with a double dash:

```
bloaty new_binary -- old_binary
```

Sources: [src/bloaty.proto:20-25](), [doc/using.md:143-179]()

### Basic Options

| Option | Description |
|--------|-------------|
| `-d SOURCE[,SOURCE...]` | Comma-separated list of data sources to scan (e.g., symbols, sections) |
| `-n NUM` | Number of rows to show per level before collapsing others (0 for unlimited, default: 20) |
| `-s SORTBY` | Sort by VM size (`vm`), file size (`file`), or both (`both`, default) |
| `-w` | Wide output; don't truncate long labels |
| `-c FILE` | Load configuration from the specified file |
| `--help` | Display help message and exit |
| `--list-sources` | Show available data sources and exit |

Sources: [doc/using.md:86-128](), [src/bloaty.proto:39-59]()

### Output Format Options

| Option | Description |
|--------|-------------|
| `--csv` | Output in CSV format instead of human-readable |
| `--tsv` | Output in TSV format instead of human-readable |
| `--domain=DOMAIN` | Which domains to show: `vm`, `file`, or `both` (default) |

Sources: [doc/using.md:97-117](), [src/bloaty.cc:690-705]()

### Analysis Options

| Option | Description |
|--------|-------------|
| `--debug-file=FILE` | Use this file for debug symbols and/or symbol table |
| `--source-map=ID=FILE` | Use this source map file for the binary |
| `-C MODE` or `--demangle=MODE` | How to demangle symbols: `none`, `short` (default), or `full` |
| `--disassemble=FUNCTION` | Disassemble the specified function (experimental) |
| `--source-filter=PATTERN` | Only show keys with names matching this pattern |

Sources: [doc/using.md:98-130](), [src/bloaty.proto:30-80]()

### Debug Options

| Option | Description |
|--------|-------------|
| `--debug-vmaddr=ADDR` | Print extended debugging for the given VM address |
| `--debug-fileoff=OFF` | Print extended debugging for the given file offset |
| `-v` | Verbose output; add more v's (-vv, -vvv) for even more detail |
| `--dump-raw-map` | Dump raw memory map instead of printing normal output |

Sources: [doc/using.md:132-140](), [src/bloaty.proto:66-80]()

## CLI Processing Architecture

The command line interface is implemented with the following components:

```mermaid
flowchart TD
    A["main()\nsrc/main.cc"] --> B["ParseOptions()\nParse CLI arguments"]
    B --> C["Options\nsrc/bloaty.proto"]
    B --> D["OutputOptions"]
    
    C --> E["BloatyMain()\nMain analysis function"]
    D --> F["RollupOutput.Print()\nFormat and display results"]
    
    E --> G["InputFileFactory\nOpens binary files"]
    E --> H["RollupOutput\nStores analysis results"]
    
    subgraph "CLI Processing Flow"
        A
        B
        C
        D
    end
    
    subgraph "Core Analysis"
        E
        G
        H
    end
    
    subgraph "Output Generation"
        F
    end
```

Sources: [src/main.cc:20-47](), [src/bloaty.cc:583-887]()

## CLI to Core Data Structures

The command line options are mapped to internal data structures that control Bloaty's behavior:

```mermaid
flowchart LR
    subgraph "Command Line Arguments"
        A["Input Files"]
        B["Data Sources (-d)"]
        C["Output Format (--csv)"]
        D["Analysis Options"]
    end
    
    subgraph "Core Data Structures"
        E["Options\n(src/bloaty.proto)"]
        F["OutputOptions"]
        G["RollupOutput"]
    end
    
    A --> E
    B --> E
    C --> F
    D --> E
    
    E --> H["BloatyMain()\nsrc/bloaty.cc"]
    F --> I["RollupOutput.Print()\nsrc/bloaty.cc"]
    
    H --> G
    G --> I
```

Sources: [src/bloaty.proto:19-81](), [src/main.cc:20-47]()

## Common Usage Patterns

### Basic Analysis

Analyze a binary to see what's contributing to its size:

```
bloaty binary_file
```

This will use the default "sections" data source and display results in a human-readable format.

### Using Different Data Sources

Analyze with specific data sources:

```
bloaty -d symbols,compileunits binary_file
```

This creates a hierarchical breakdown by symbols within compile units.

### Differential Analysis

Compare sizes between two binaries:

```
bloaty new_binary -- old_binary
```

This shows what changed in size between old_binary and new_binary.

### Using Debug Information

Analyze a stripped binary with separate debug information:

```
bloaty --debug-file=binary.debug binary.stripped
```

### Custom Output Format

Customize the output with various options:

```
bloaty -n 30 -s vm --csv binary_file
```

This shows up to 30 items per level, sorted by VM size, in CSV format.

Sources: [doc/using.md:35-180](), [README.md:36-54]()

## Examples

### Basic Size Analysis

```
$ bloaty bloaty
    FILE SIZE        VM SIZE    
 --------------  -------------- 
  30.0%  8.85Mi   0.0%       0    .debug_info
  24.7%  7.29Mi   0.0%       0    .debug_loc
  12.8%  3.79Mi   0.0%       0    .debug_str
   9.7%  2.86Mi  42.8%  2.86Mi    .rodata
   6.9%  2.03Mi  30.3%  2.03Mi    .text
   # ... other sections ...
 100.0%  29.5Mi 100.0%  6.69Mi    TOTAL
```

### Hierarchical Analysis

```
$ bloaty -d segments,sections bloaty
    FILE SIZE        VM SIZE    
 --------------  -------------- 
  80.7%  23.8Mi   0.0%       0    [Unmapped]
    37.2%  8.85Mi   NAN%       0    .debug_info
    30.6%  7.29Mi   NAN%       0    .debug_loc
    # ... other unmapped sections ...
  10.9%  3.21Mi  47.9%  3.21Mi    LOAD #4 [R]
    89.3%  2.86Mi  89.3%  2.86Mi    .rodata
    # ... other sections in this segment ...
  # ... other segments ...
 100.0%  29.5Mi 100.0%  6.69Mi    TOTAL
```

### Size Diff

```
$ bloaty new_binary -- old_binary
     VM SIZE                     FILE SIZE
 --------------               --------------
   +19%  +349Ki .text          +349Ki   +19%
  +3.5% +57.1Ki .rodata       +57.1Ki  +3.5%
 +28e3% +53.9Ki .data         +53.9Ki +28e3%
  # ... other changed sections ...
   +11%  +544Ki TOTAL         +1.52Mi  +4.6%
```

Sources: [doc/using.md:8-179]()

## Integration with the Rest of Bloaty

The Command Line Interface sits at the top level of Bloaty's architecture, providing a way for users to invoke the core functionality:

```mermaid
flowchart TD
    A["Command Line Interface\nsrc/main.cc"] --> B["Option Parsing\nParseOptions()"]
    B --> C["BloatyMain()\nsrc/bloaty.cc"]
    
    C --> D["File Format Parsers\nELF, Mach-O, PE, WASM"]
    C --> E["Data Sources\nSegments, Sections, Symbols, etc."]
    C --> F["Memory Map Analysis\nRangeMap, DualMap"]
    
    D --> G["Hierarchical Rollup\nRollupOutput"]
    E --> G
    F --> G
    
    G --> H["Output Formatting\nPretty Print, CSV, TSV"]
```

Sources: [src/main.cc:20-47](), [src/bloaty.cc:590-887]()

## Configuration Files

For complex use cases, you can place options in a configuration file using Protocol Buffers text format and load it with `-c FILE`:

```
# Example config file (my_config.bloaty)
filename: "path/to/binary1"
filename: "path/to/binary2"
data_source: "symbols"
data_source: "sections"
max_rows_per_level: 30
```

Usage:
```
bloaty -c my_config.bloaty
```

Configuration files are especially useful for:
1. When you have too many input files to list on the command line
2. Creating reusable custom data sources

Sources: [doc/using.md:335-362](), [src/bloaty_package.bloaty:1-13]()