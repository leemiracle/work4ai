<!-- source: DeepWiki mcp.deepwiki.com · repo GrammaTech/ddisasm · page 4 Binary Processing Pipeline · fetched 2026-11-16 -->

# Binary Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AuxDataSchema.h](src/AuxDataSchema.h)
- [src/FunInfer.cpp](src/FunInfer.cpp)
- [src/Registration.cpp](src/Registration.cpp)
- [src/gtirb-builder/ArchiveReader.cpp](src/gtirb-builder/ArchiveReader.cpp)
- [src/gtirb-builder/ArchiveReader.h](src/gtirb-builder/ArchiveReader.h)
- [src/gtirb-builder/CMakeLists.txt](src/gtirb-builder/CMakeLists.txt)
- [src/gtirb-builder/ElfReader.cpp](src/gtirb-builder/ElfReader.cpp)
- [src/gtirb-builder/ElfReader.h](src/gtirb-builder/ElfReader.h)
- [src/gtirb-builder/GtirbBuilder.cpp](src/gtirb-builder/GtirbBuilder.cpp)
- [src/gtirb-builder/GtirbBuilder.h](src/gtirb-builder/GtirbBuilder.h)
- [src/gtirb-decoder/core/SectionLoader.cpp](src/gtirb-decoder/core/SectionLoader.cpp)
- [src/tests/ArchiveReader.Test.cpp](src/tests/ArchiveReader.Test.cpp)
- [src/tests/ElfReader.Test.cpp](src/tests/ElfReader.Test.cpp)
- [src/tests/Main.Test.cpp](src/tests/Main.Test.cpp)

</details>



## Purpose and Scope

The Binary Processing Pipeline is ddisasm's system for reading various binary formats and converting them into GTIRB (GrammaTech Intermediate Representation for Binaries) format for analysis. This document covers the input parsing phase that transforms raw binary files into a structured intermediate representation suitable for static analysis.

For information about GTIRB IR structure and auxiliary data schemas, see [GTIRB Intermediate Representation](#4.1). For format-specific parsing details, see [ELF Binary Processing](#4.2) and [PE Binary Processing](#4.3). For the analysis engine that processes the generated GTIRB, see [Analysis Engine](#3).

## Pipeline Architecture Overview

The binary processing pipeline follows a factory pattern where `GtirbBuilder` serves as the main entry point and dispatches to format-specific readers based on binary type detection.

```mermaid
flowchart TD
    Input["Binary Files<br/>(ELF, PE, Archives, GTIRB)"] --> GtirbBuilder["GtirbBuilder::read()"]
    
    GtirbBuilder --> Detection{"Format Detection"}
    
    Detection --> |"LIEF::ELF::is_elf()"| ElfPath["ELF Processing"]
    Detection --> |"LIEF::PE::is_pe()"| PePath["PE Processing"] 
    Detection --> |"ArchiveReader::isAr()"| ArchivePath["Archive Processing"]
    Detection --> |"gtirb::IR::load()"| GtirbPath["Existing GTIRB"]
    
    ElfPath --> ElfReader["ElfReader"]
    PePath --> PeReader["PeReader"]
    ArchivePath --> ArchiveReader["ArchiveReader"]
    
    ElfReader --> LIEF_ELF["LIEF::ELF::Parser"]
    PeReader --> LIEF_PE["LIEF::Parser"] 
    ArchiveReader --> ExtractFiles["Extract .o files"]
    
    LIEF_ELF --> GtirbIR["GTIRB IR Creation"]
    LIEF_PE --> GtirbIR
    ExtractFiles --> LIEF_ELF
    GtirbPath --> GtirbIR
    
    GtirbIR --> Context["gtirb::Context"]
    GtirbIR --> Module["gtirb::Module"]
    GtirbIR --> AuxData["AuxData Tables"]
    
    Context --> Output["Enhanced GTIRB<br/>Ready for Analysis"]
    Module --> Output
    AuxData --> Output
```

Sources: [src/gtirb-builder/GtirbBuilder.cpp:31-129](), [src/gtirb-builder/ElfReader.cpp:51-57](), [src/gtirb-builder/ArchiveReader.cpp:31-50]()

## GtirbBuilder Class Hierarchy

The `GtirbBuilder` class provides a uniform interface for processing different binary formats through inheritance and the template method pattern.

```mermaid
classDiagram
    class GtirbBuilder {
        +read(string Path) ErrorOr~GTIRB~
        +build() void
        #initModule() void
        #buildSections() void*
        #buildSymbols() void*  
        #addEntryBlock() void*
        #addAuxData() void*
        #endianness() ByteOrder
        #format() FileFormat
        #isa() ISA
        -Path string
        -Binary shared_ptr~LIEF_Binary~
        -Context shared_ptr~gtirb_Context~
        -IR gtirb_IR*
        -Module gtirb_Module*
    }
    
    class ElfReader {
        +ElfReader(Path, Name, Context, IR, Binary)
        #buildSections() void
        #buildSymbols() void
        #addEntryBlock() void
        #addAuxData() void
        -Elf shared_ptr~LIEF_ELF_Binary~
        -resurrectSections() void
        -resurrectSymbols() void
        -getTls() optional~pair~uint64,uint64~~
    }
    
    class PeReader {
        +PeReader(Path, Name, Context, IR, Binary)
        #buildSections() void
        #buildSymbols() void
        #addEntryBlock() void
        #addAuxData() void
        -Pe shared_ptr~LIEF_PE_Binary~
    }
    
    class ArchiveReader {
        +read(string Path) ArchiveReader
        +readFile(ArchiveReaderFile, vector~uint8~)
        +isAr(string Path) bool
        +Files list~ArchiveReaderFile~
        -Path string
        -Stream ifstream
    }
    
    GtirbBuilder <|-- ElfReader
    GtirbBuilder <|-- PeReader
    GtirbBuilder -- ArchiveReader : uses
```

Sources: [src/gtirb-builder/GtirbBuilder.h:45-86](), [src/gtirb-builder/ElfReader.h:43-111](), [src/gtirb-builder/ArchiveReader.h:84-111]()

## Binary Format Detection and Dispatch

The pipeline begins with format detection in `GtirbBuilder::read()`, which determines the appropriate processing path based on file content and extensions.

| Format | Detection Method | Handler Class | LIEF Parser |
|--------|-----------------|---------------|-------------|
| ELF | `LIEF::ELF::is_elf()` | `ElfReader` | `LIEF::ELF::Parser::parse()` |
| PE | `LIEF::PE::is_pe()` | `PeReader` | `LIEF::Parser::parse()` |
| Archive | `ArchiveReader::isAr()` | `ArchiveReader` | Individual file parsing |
| GTIRB | `gtirb::IR::load()` | Direct loading | N/A |

Special handling occurs for ELF files without sections at [src/gtirb-builder/GtirbBuilder.cpp:49-53](), where the parser is invoked twice with different counting methods to handle sectionless binaries.

Sources: [src/gtirb-builder/GtirbBuilder.cpp:42-82]()

## LIEF Integration Architecture  

The pipeline leverages the LIEF library for binary parsing, providing a consistent interface across different binary formats while handling format-specific details.

```mermaid
flowchart LR
    subgraph "Input Layer"
        BinaryFile["Binary File<br/>(.exe, .elf, .o, .a)"]
    end
    
    subgraph "LIEF Parsing Layer"
        LiefBinary["LIEF::Binary<br/>(shared_ptr)"]
        LiefElf["LIEF::ELF::Binary"]
        LiefPe["LIEF::PE::Binary"] 
        LiefParser["LIEF::Parser"]
        ElfParser["LIEF::ELF::Parser"]
    end
    
    subgraph "ddisasm Processing Layer"
        GBuilder["GtirbBuilder"]
        EReader["ElfReader"] 
        PReader["PeReader"]
    end
    
    subgraph "GTIRB Output Layer"
        GtirbContext["gtirb::Context"]
        GtirbModule["gtirb::Module"]
        GtirbSections["gtirb::Section"]
        GtirbSymbols["gtirb::Symbol"]
        AuxDataTables["AuxData Tables"]
    end
    
    BinaryFile --> LiefParser
    BinaryFile --> ElfParser
    LiefParser --> LiefBinary
    ElfParser --> LiefBinary
    
    LiefBinary --> LiefElf
    LiefBinary --> LiefPe
    
    LiefElf --> EReader
    LiefPe --> PReader
    EReader --> GtirbModule
    PReader --> GtirbModule
    
    GtirbModule --> GtirbSections
    GtirbModule --> GtirbSymbols
    GtirbModule --> AuxDataTables
    
    GBuilder --> GtirbContext
```

Sources: [src/gtirb-builder/GtirbBuilder.cpp:46-48](), [src/gtirb-builder/ElfReader.cpp:55-56]()

## GTIRB Module Construction Process

Each binary format reader follows a standardized four-phase construction process implemented in the base `GtirbBuilder::build()` method:

1. **Module Initialization** (`initModule()`)
   - Sets binary path, file format, ISA, and byte order
   - Creates GTIRB Module and adds to IR

2. **Section Processing** (`buildSections()`) 
   - Converts LIEF sections to GTIRB sections
   - Handles special cases like TLS rebasing, relocatable objects
   - Creates ByteIntervals with appropriate content

3. **Symbol Processing** (`buildSymbols()`)
   - Processes symbol tables (dynsym, symtab)
   - Handles symbol versioning and deduplication  
   - Creates GTIRB symbols with correct addresses

4. **Auxiliary Data Creation** (`addAuxData()`)
   - Populates format-specific auxiliary data tables
   - Stores relocation information, dynamic entries, etc.

Sources: [src/gtirb-builder/GtirbBuilder.cpp:139-146](), [src/gtirb-builder/ElfReader.cpp:618-773]()

## AuxData Schema Registration

The pipeline uses a comprehensive set of auxiliary data schemas to store metadata that doesn't fit into the core GTIRB model. These schemas are registered at startup to enable serialization.

```mermaid
graph TB
    subgraph "Registration System"
        RegFunction["registerAuxDataTypes()"]
        RegLoaders["registerDatalogLoaders()"]
    end
    
    subgraph "Binary Format Schemas"
        ElfSymInfo["ElfSymbolInfo"]
        ElfDynEntries["DynamicEntries"] 
        ElfRelocations["Relocations"]
        PeDataDirs["PeDataDirectories"]
        PeImports["PeImportedSymbols"]
        PeExports["PeExportedSymbols"]
    end
    
    subgraph "Architecture Schemas"
        ArchInfo["ArchInfo"]
        SectionProps["SectionProperties"]
        SectionIndex["SectionIndex"]
        Alignment["Alignment"]
    end
    
    subgraph "Analysis Schemas"
        SCCs["Sccs"]
        FunctionEntries["FunctionEntries"]
        FunctionBlocks["FunctionBlocks"]
        SouffleFacts["SouffleFacts"]
        SouffleOutputs["SouffleOutputs"]
    end
    
    RegFunction --> ElfSymInfo
    RegFunction --> ElfDynEntries
    RegFunction --> ElfRelocations
    RegFunction --> PeDataDirs
    RegFunction --> PeImports
    RegFunction --> PeExports
    RegFunction --> ArchInfo
    RegFunction --> SectionProps
    RegFunction --> SectionIndex
    RegFunction --> Alignment
    RegFunction --> SCCs
    RegFunction --> FunctionEntries
    RegFunction --> FunctionBlocks
    RegFunction --> SouffleFacts
    RegFunction --> SouffleOutputs
```

The schema definitions provide type safety and serialization support for complex metadata structures like `ElfSymbolInfo` (Size, Type, Binding, Visibility, SectionIndex) and `PeImportEntry` (IAT address, Ordinal, Function, Library).

Sources: [src/Registration.cpp:40-85](), [src/AuxDataSchema.h:34-64]()

## Error Handling and Validation

The pipeline implements comprehensive error handling through the `gtirb::ErrorOr` pattern, providing specific error categories for different failure modes:

| Error Type | Condition | Error Code |
|------------|-----------|------------|
| `FileNotFound` | Input file path doesn't exist | `GtirbBuilder::build_error::FileNotFound` |
| `ParseError` | LIEF parsing fails or archive corruption | `GtirbBuilder::build_error::ParseError` |
| `NotSupported` | Unsupported binary format (e.g., Mach-O) | `GtirbBuilder::build_error::NotSupported` |

Archive processing includes additional validation for format compliance, extended filename handling, and member extraction as implemented in `ArchiveReaderFile::build()`.

Sources: [src/gtirb-builder/GtirbBuilder.cpp:208-236](), [src/gtirb-builder/ArchiveReader.cpp:61-76]()

---

