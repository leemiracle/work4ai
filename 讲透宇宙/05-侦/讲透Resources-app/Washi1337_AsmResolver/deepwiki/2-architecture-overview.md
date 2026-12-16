<!-- source: DeepWiki mcp.deepwiki.com · repo Washi1337/AsmResolver · page 2 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AsmResolver.slnx](AsmResolver.slnx)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Directory.Build.props](Directory.Build.props)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [docs/guides/showcase.md](docs/guides/showcase.md)
- [src/AsmResolver.DotNet.Dynamic/AsmResolver.DotNet.Dynamic.csproj](src/AsmResolver.DotNet.Dynamic/AsmResolver.DotNet.Dynamic.csproj)
- [src/AsmResolver.DotNet/AsmResolver.DotNet.csproj](src/AsmResolver.DotNet/AsmResolver.DotNet.csproj)
- [src/AsmResolver.PE.File/AsmResolver.PE.File.csproj](src/AsmResolver.PE.File/AsmResolver.PE.File.csproj)
- [src/AsmResolver.PE.Win32Resources/AsmResolver.PE.Win32Resources.csproj](src/AsmResolver.PE.Win32Resources/AsmResolver.PE.Win32Resources.csproj)
- [src/AsmResolver.PE/AsmResolver.PE.csproj](src/AsmResolver.PE/AsmResolver.PE.csproj)
- [src/AsmResolver.PE/DotNet/Metadata/MetadataHeap.cs](src/AsmResolver.PE/DotNet/Metadata/MetadataHeap.cs)
- [src/AsmResolver.PE/DotNet/Resources/DotNetResourcesDirectory.cs](src/AsmResolver.PE/DotNet/Resources/DotNetResourcesDirectory.cs)
- [src/AsmResolver.PE/DotNet/Resources/SerializedDotNetResourcesDirectory.cs](src/AsmResolver.PE/DotNet/Resources/SerializedDotNetResourcesDirectory.cs)
- [src/AsmResolver.Symbols.Pdb/AsmResolver.Symbols.Pdb.csproj](src/AsmResolver.Symbols.Pdb/AsmResolver.Symbols.Pdb.csproj)
- [src/AsmResolver/AsmResolver.csproj](src/AsmResolver/AsmResolver.csproj)
- [src/AsmResolver/ByteArrayEqualityComparer.cs](src/AsmResolver/ByteArrayEqualityComparer.cs)
- [src/AsmResolver/DataSegment.cs](src/AsmResolver/DataSegment.cs)
- [src/AsmResolver/IO/BinaryStreamReader.cs](src/AsmResolver/IO/BinaryStreamReader.cs)
- [src/AsmResolver/IO/BinaryStreamWriter.cs](src/AsmResolver/IO/BinaryStreamWriter.cs)
- [src/AsmResolver/IO/ByteArrayDataSource.cs](src/AsmResolver/IO/ByteArrayDataSource.cs)
- [src/AsmResolver/IO/DataSourceExtensions.cs](src/AsmResolver/IO/DataSourceExtensions.cs)
- [src/AsmResolver/IO/DataSourceSlice.cs](src/AsmResolver/IO/DataSourceSlice.cs)
- [src/AsmResolver/IO/DisplacedDataSource.cs](src/AsmResolver/IO/DisplacedDataSource.cs)
- [src/AsmResolver/IO/IDataSource.cs](src/AsmResolver/IO/IDataSource.cs)
- [src/AsmResolver/IO/ISpanDataSource.cs](src/AsmResolver/IO/ISpanDataSource.cs)
- [src/AsmResolver/IO/UnmanagedDataSource.cs](src/AsmResolver/IO/UnmanagedDataSource.cs)
- [src/AsmResolver/IOffsetConverter.cs](src/AsmResolver/IOffsetConverter.cs)
- [src/AsmResolver/IReadableSegment.cs](src/AsmResolver/IReadableSegment.cs)
- [src/AsmResolver/ISegment.cs](src/AsmResolver/ISegment.cs)
- [src/AsmResolver/Utf8String.cs](src/AsmResolver/Utf8String.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/Leaves/EnumTypeRecordTest.cs](test/AsmResolver.Symbols.Pdb.Tests/Leaves/EnumTypeRecordTest.cs)
- [test/AsmResolver.Tests/IO/UnmanagedDataSourceTest.cs](test/AsmResolver.Tests/IO/UnmanagedDataSourceTest.cs)
- [test/AsmResolver.Tests/Utf8StringTest.cs](test/AsmResolver.Tests/Utf8StringTest.cs)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the AsmResolver library architecture, explaining its structure, components, and how they interact. AsmResolver is a library for reading, modifying, and reconstructing Portable Executable (PE) files, supporting both native Windows images and those containing managed (.NET) metadata [README.md:1-11]().

## Layered Architecture

AsmResolver is built using a layered architecture where each layer provides progressively higher-level abstractions. This design enables both low-level manipulation of raw binary structures and high-level .NET metadata operations.

```mermaid
flowchart TD
    subgraph "External Files"
        PE["PE Files"]
        NET[".NET Assemblies"]
        PDB["PDB Debug Symbols"]
    end

    subgraph "Core Layer"
        A["AsmResolver"]
        B["AsmResolver.PE.File"]
        C["AsmResolver.PE"]
        
        A --> B
        B --> C
    end

    subgraph ".NET Metadata Layer"
        D["AsmResolver.DotNet"]
        F["AsmResolver.DotNet.Dynamic"]
        
        C --> D
        D --> F
    end

    subgraph "Extensions"
        E["AsmResolver.PE.Win32Resources"]
        G["AsmResolver.Symbols.Pdb"]
        
        C --> E
        C --> G
    end

    PE <--> B
    NET <--> D
    PDB <--> G
```

The architecture consists of three main tiers:
1.  **Core Tier**: Foundational I/O and raw PE structures.
2.  **.NET Tier**: High-level models for .NET assemblies and CIL.
3.  **Specialized Tier**: Extensions for PDB symbols, Win32 resources, and dynamic methods.

Sources: [README.md:14-36](), [AsmResolver.slnx:1-20]()

## Project Structure and Build System

The solution is organized into several projects targeting multiple .NET versions, ranging from .NET 3.5 to .NET 10.0 [README.md:68-69](). Global build configurations, such as versioning and compiler warnings, are managed via a centralized file [Directory.Build.props:1-18]().

For details, see [Project Structure and Build System](#2.2).

### Core Layer Components

*   **AsmResolver**: The base library containing fundamental abstractions like `ISegment` [src/AsmResolver/ISegment.cs:13-14]() and binary I/O utilities like `BinaryStreamReader` [src/AsmResolver/IO/BinaryStreamReader.cs:17-18]() and `BinaryStreamWriter` [src/AsmResolver/IO/BinaryStreamWriter.cs:19-20]().
*   **AsmResolver.PE.File**: Provides raw models for PE headers and sections [src/AsmResolver.PE.File/AsmResolver.PE.File.csproj:4-6]().
*   **AsmResolver.PE**: Builds upon the raw file models to provide an image-based abstraction of data directories [src/AsmResolver.PE/AsmResolver.PE.csproj:4-6]().

Sources: [src/AsmResolver/AsmResolver.csproj:1-18](), [src/AsmResolver.PE.File/AsmResolver.PE.File.csproj:1-21](), [src/AsmResolver.PE/AsmResolver.PE.csproj:1-19]()

## Core Abstractions and I/O

The entire library relies on a set of core abstractions for representing and navigating binary data. The `IDataSource` interface and its implementations (e.g., `ByteArrayDataSource`, `StreamDataSource`) allow AsmResolver to read from various memory or file-backed sources [src/AsmResolver/IO/BinaryStreamReader.cs:26-47]().

For details, see [Core Abstractions and I/O](#2.1).

### The Segment Model

Data in AsmResolver is represented by the `ISegment` interface [src/AsmResolver/ISegment.cs:13-35](). This allows for a flexible layout engine where different parts of a file (headers, metadata tables, method bodies) can be moved and re-aligned during the building process.

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Reader** | Consumes data from a source | `BinaryStreamReader` |
| **Writer** | Produces data to a stream | `BinaryStreamWriter` |
| **Segment** | Represents a chunk of data | `ISegment` |
| **Data Source** | Abstracted memory/file access | `IDataSource` |

Sources: [src/AsmResolver/ISegment.cs:1-180](), [src/AsmResolver/IO/BinaryStreamReader.cs:17-80]()

## .NET Metadata Layer

The `AsmResolver.DotNet` project provides a high-level API similar to `System.Reflection` for inspecting and manipulating .NET assemblies [README.md:23](). It handles the complexities of the ECMA-335 metadata tables and CIL instruction streams [src/AsmResolver.DotNet/AsmResolver.DotNet.csproj:4-6]().

```mermaid
flowchart LR
    subgraph "AsmResolver.DotNet"
        MD["ModuleDefinition"]
        TD["TypeDefinition"]
        METD["MethodDefinition"]
        CIL["CilMethodBody"]
    end

    subgraph "AsmResolver.PE"
        IMG["PEImage"]
        DOTNET["DotNetDirectory"]
    end

    MD -- "wraps" --> IMG
    METD -- "contains" --> CIL
    TD -- "contains" --> METD
    MD -- "contains" --> TD
```

### Key Features:
*   **Lazy Loading**: Metadata is only read when accessed, keeping memory usage low for large binaries.
*   **Strongly Typed Signatures**: Comprehensive support for parsing and building complex type signatures [src/AsmResolver/Utf8String.cs:16-106]().
*   **CIL Assembler**: A built-in engine for assembling and disassembling CIL instructions.

Sources: [src/AsmResolver.DotNet/AsmResolver.DotNet.csproj:1-21](), [README.md:14-36]()

## Extension Modules

AsmResolver is extensible through specialized modules that handle specific data formats:

*   **AsmResolver.Symbols.Pdb**: A fully managed, cross-platform API for reading PDB and Portable PDB symbols without requiring native dependencies like DIA [README.md:30-31]().
*   **AsmResolver.PE.Win32Resources**: Provides specialized models for Win32 resource directories, including icons, version info, and manifests [src/AsmResolver.PE.Win32Resources/AsmResolver.PE.Win32Resources.csproj:4-5]().
*   **AsmResolver.DotNet.Dynamic**: Supports reading metadata from `System.Reflection.Emit` dynamic methods at runtime.

Sources: [src/AsmResolver.Symbols.Pdb/AsmResolver.Symbols.Pdb.csproj:1-10](), [src/AsmResolver.PE.Win32Resources/AsmResolver.PE.Win32Resources.csproj:1-19]()

---

