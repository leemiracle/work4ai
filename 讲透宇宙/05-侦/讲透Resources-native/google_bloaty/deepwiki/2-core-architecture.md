<!-- source: DeepWiki mcp.deepwiki.com · repo google/bloaty · page 2 Core Architecture · fetched 2026-11-16 -->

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

