<!-- source: DeepWiki mcp.deepwiki.com · repo revng/revng · page 3 Binary Import and Analysis · fetched 2026-11-16 -->

# Binary Import and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/Model/Importer/Binary/BinaryImporter.h](include/revng/Model/Importer/Binary/BinaryImporter.h)
- [include/revng/Model/Importer/Binary/BinaryImporterHelper.h](include/revng/Model/Importer/Binary/BinaryImporterHelper.h)
- [include/revng/Model/Importer/DebugInfo/DwarfImporter.h](include/revng/Model/Importer/DebugInfo/DwarfImporter.h)
- [include/revng/Model/Importer/DebugInfo/PDBImporter.h](include/revng/Model/Importer/DebugInfo/PDBImporter.h)
- [include/revng/Support/LDDTree.h](include/revng/Support/LDDTree.h)
- [lib/Model/Importer/Binary/BinaryImporter.cpp](lib/Model/Importer/Binary/BinaryImporter.cpp)
- [lib/Model/Importer/Binary/ELFImporter.cpp](lib/Model/Importer/Binary/ELFImporter.cpp)
- [lib/Model/Importer/Binary/ELFImporter.h](lib/Model/Importer/Binary/ELFImporter.h)
- [lib/Model/Importer/Binary/ImportBinaryAnalysis.cpp](lib/Model/Importer/Binary/ImportBinaryAnalysis.cpp)
- [lib/Model/Importer/Binary/Importers.h](lib/Model/Importer/Binary/Importers.h)
- [lib/Model/Importer/Binary/MIPSELFImporter.h](lib/Model/Importer/Binary/MIPSELFImporter.h)
- [lib/Model/Importer/Binary/MachOImporter.cpp](lib/Model/Importer/Binary/MachOImporter.cpp)
- [lib/Model/Importer/Binary/PECOFFImporter.cpp](lib/Model/Importer/Binary/PECOFFImporter.cpp)
- [lib/Model/Importer/DebugInfo/DwarfImporter.cpp](lib/Model/Importer/DebugInfo/DwarfImporter.cpp)
- [lib/Model/Importer/DebugInfo/DwarfToModelConverter.cpp](lib/Model/Importer/DebugInfo/DwarfToModelConverter.cpp)
- [lib/Model/Importer/DebugInfo/ImportDebugInfoHelper.h](lib/Model/Importer/DebugInfo/ImportDebugInfoHelper.h)
- [lib/Model/Importer/DebugInfo/PDBImporter.cpp](lib/Model/Importer/DebugInfo/PDBImporter.cpp)
- [lib/Model/Importer/DebugInfo/PDBImporterImpl.cpp](lib/Model/Importer/DebugInfo/PDBImporterImpl.cpp)

</details>



The purpose of this page is to document how `revng` imports binary executables, debug information, and analyzes Application Binary Interfaces (ABIs) to construct the central `model::Binary` representation [lib/Model/Importer/Binary/BinaryImporter.cpp:21-69](). 

As a PARENT page, this document provides a high-level architectural overview of the import and ABI analysis pipeline. For low-level details, refer to the child pages:
- **Binary Importers** ([Binary Importers](#3.1)) — Format-specific parsing via `ELFImporter`, `PECOFFImporter`, and `MachOImporter`.
- **Debug Information Import** ([Debug Information Import](#3.2)) — Symbol and type extraction via `DwarfImporter`, `PDBImporter`, and `fetch-debuginfo` tooling.
- **ABI System and Function Types** ([ABI System and Function Types](#3.3)) — ABI definitions, function type layouts, and Raw/CABI conversions.

## Import Pipeline Overview

The import subsystem ingests binary files and optional debug files, dispatching them through specialized format importers and debug readers into a unified `model::Binary` tuple-tree model [lib/Model/Importer/Binary/BinaryImporter.cpp:71-101]().

Title: Binary Import Pipeline Architecture
```mermaid
flowchart TD
    BinaryFile["object::ObjectFile"] --> BinaryImporter["BinaryImporter::importBinary()"]
    BinaryImporter --> ELF["ELFObjectFileBase"]
    BinaryImporter --> COFF["COFFObjectFile"]
    BinaryImporter --> MachO["MachOObjectFile"]
    
    ELF --> ELFImp["ELFImporter<T, HasAddend>"]
    COFF --> COFFImp["PECOFFImporter"]
    MachO --> MachOImp["MachOImporter"]
    
    ELFImp --> Model["TupleTree<model::Binary>"]
    COFFImp --> Model
    MachOImp --> Model
    
    DebugFile["DWARF / PDB"] --> Dwarf["DwarfImporter"]
    DebugFile --> PDB["PDBImporter"]
    
    Dwarf --> Model
    PDB --> Model
```
Sources: [lib/Model/Importer/Binary/BinaryImporter.cpp:21-101](), [lib/Model/Importer/Binary/ELFImporter.h:73-110](), [lib/Model/Importer/Binary/PECOFFImporter.cpp:37-54](), [lib/Model/Importer/Binary/MachOImporter.cpp:169-192]()

## Binary Importers

Binary importers subclass `BinaryImporterHelper` to populate segments, entry points, and symbol tables from raw binaries [include/revng/Model/Importer/Binary/BinaryImporterHelper.h:20-33](). 

- **`ELFImporter`**: Handles ELF binaries, parsing program headers (`PT_LOAD`), static and dynamic symbol tables, `.eh_frame` exception info, and target-specific extensions such as MIPS GOT fixing [lib/Model/Importer/Binary/ELFImporter.h:73-195](), [lib/Model/Importer/MIPSELFImporter.h:10-134]().
- **`PECOFFImporter`**: Parses Windows PE/COFF files, calculating `ImageBase`, reading section headers into `model::Segment` objects, and recording imported/delay-imported functions [lib/Model/Importer/Binary/PECOFFImporter.cpp:37-172]().
- **`MachOImporter`**: Processes macOS Mach-O binaries, inspecting load commands (`LC_SEGMENT`, `LC_SEGMENT_64`, `LC_UNIXTHREAD`) to establish memory layouts and entry points [lib/Model/Importer/MachOImporter.cpp:169-228]().

For detailed parsing logic and format specifics, see [Binary Importers](#3.1).

Title: Binary Importer Entity Mapping
```mermaid
classDiagram
    class BinaryImporterHelper {
        +TupleTree~model::Binary~ Binary
        +uint64_t BaseAddress
        +relocate(MetaAddress) MetaAddress
        +registerFunctionEntry(MetaAddress)
        +setEntryPoint(MetaAddress)
    }
    
    class ELFImporter {
        +import(ImporterOptions) Error
        -parseSegments(ELFFile)
        -parseSymbols(ELFFile, Elf_Shdr)
    }
    
    class PECOFFImporter {
        +import(ImporterOptions) Error
        -parseSectionsHeaders()
        -parseSymbols()
    }
    
    class MachOImporter {
        +import() Error
        -parseMachOSegment()
    }
    
    BinaryImporterHelper <|-- ELFImporter
    BinaryImporterHelper <|-- PECOFFImporter
    BinaryImporterHelper <|-- MachOImporter
```
Sources: [include/revng/Model/Importer/Binary/BinaryImporterHelper.h:20-33](), [lib/Model/Importer/Binary/ELFImporter.h:73-110](), [lib/Model/Importer/Binary/PECOFFImporter.cpp:37-54](), [lib/Model/Importer/MachOImporter.cpp:169-192]()

## Debug Information Import

Debug information integration enriches the binary model with precise type definitions, function signatures, and source-level mappings.

- **`DwarfImporter`**: Parses DWARF debugging sections from ELF/Mach-O objects using LLVM's `DWARFContext`, building types and subprograms via `DwarfToModelConverter` [lib/Model/Importer/DebugInfo/DwarfImporter.cpp:20-78]().
- **`PDBImporter`**: Processes Microsoft Program Database (PDB) files for PE/COFF binaries utilizing CodeView stream collections and native sessions [include/revng/Model/Importer/DebugInfo/PDBImporter.h:24-63](), [lib/Model/Importer/DebugInfo/PDBImporter.cpp:33-45]().
- **`fetch-debuginfo`**: Utility integration via `runFetchDebugInfo()` to automatically locate or download missing debugging symbols [lib/Model/Importer/DebugInfo/ImportDebugInfoHelper.h:16-25]().

For detailed workflows on type materialization and symbol visitors, see [Debug Information Import](#3.2).

Title: Debug Importer Subsystem Architecture
```mermaid
flowchart TD
    DwarfFile["DWARF Debug Sections"] --> DwarfImp["DwarfImporter::import()"]
    PDBFile["PDB / CodeView Stream"] --> PDBImp["PDBImporter::importPDB()"]
    
    DwarfImp --> Conv["DwarfToModelConverter"]
    PDBImp --> Impl["PDBImporterImpl"]
    
    Conv --> ModelUpd["model::Binary Type Definitions"]
    Impl --> ModelUpd
    
    Fetch["runFetchDebugInfo()"] -.-> DwarfImp
    Fetch -.-> PDBImp
```
Sources: [lib/Model/Importer/DebugInfo/DwarfImporter.cpp:20-78](), [lib/Model/Importer/DebugInfo/ImportDebugInfoHelper.h:16-25](), [include/revng/Model/Importer/DebugInfo/PDBImporter.h:24-63]()

## ABI System and Function Types

The ABI subsystem manages calling conventions, register assignments, stack layouts, and function signature conversions.

- **`abi::Definition`**: Defines architecture and ABI-specific parameters such as argument registers, return value locations, callee-saved registers, and stack alignment rules.
- **Raw / CABI Conversion**: Bridges low-level register-based function definitions (`RawFunctionDefinition`) with high-level C-style function prototypes (`CABIFunctionDefinition`).
- **`ValueDistributor`**: Implements packing, alignment, and distribution algorithms for complex aggregates across registers and the stack.

For detailed layout computations and YAML definitions, see [ABI System and Function Types](#3.3).

Sources: [lib/ABI/FunctionType/Conversion.cpp:22-223](), [lib/ABI/FunctionType/Layout.cpp:24-495]()

---

