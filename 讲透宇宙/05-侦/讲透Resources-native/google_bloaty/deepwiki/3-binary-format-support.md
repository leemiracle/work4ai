<!-- source: DeepWiki mcp.deepwiki.com · repo google/bloaty · page 3 Binary Format Support · fetched 2026-11-16 -->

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

