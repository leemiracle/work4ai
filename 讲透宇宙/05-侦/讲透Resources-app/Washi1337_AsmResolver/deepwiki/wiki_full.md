# Page: Introduction to AsmResolver

# Introduction to AsmResolver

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
- [src/AsmResolver.Symbols.Pdb/AsmResolver.Symbols.Pdb.csproj](src/AsmResolver.Symbols.Pdb/AsmResolver.Symbols.Pdb.csproj)
- [src/AsmResolver/AsmResolver.csproj](src/AsmResolver/AsmResolver.csproj)

</details>



## Purpose and Scope

AsmResolver is a comprehensive library designed for reading, modifying, and writing Portable Executable (PE) files. It provides a robust set of tools for working with both native Windows PE files and .NET assemblies. The library is released under the **MIT License** [LICENSE.md:1-25]() and supports a wide range of .NET runtimes including .NET 3.5, .NET Standard 2.0/2.1, and .NET 6.0 through .NET 10.0 [README.md:68-69]().

The library is particularly valuable for developers working on:
- Binary analysis tools and decompilers [docs/guides/showcase.md:23-32]()
- Code obfuscation or deobfuscation [docs/guides/showcase.md:13-21]()
- Assembly modification and patching [README.md:18-21]()
- .NET metadata manipulation and CIL editing [src/AsmResolver.DotNet/AsmResolver.DotNet.csproj:4-6]()
- Custom build and packing tooling [docs/guides/showcase.md:7-11]()

Sources: [README.md:8-11](), [src/AsmResolver/AsmResolver.csproj:4-6](), [Directory.Build.props:4-18]()

## Core Features

AsmResolver offers a rich set of features for working with executable files:

| Feature | Description |
|---------|-------------|
| **PE Manipulation** | Create, read, modify, and write PE files with full access to sections, headers, and data directories [README.md:18-21](). |
| **.NET Metadata** | Intuitive API for .NET metadata (Types, Methods, Fields) similar to `System.Reflection` [README.md:23](). |
| **CIL Support** | Full support for reading and writing Managed, Native, and Dynamic method bodies [README.md:24](). |
| **Win32 Resources** | Rich support for various Win32 resource types [README.md:22](). |
| **Debug Symbols** | Fully managed cross-platform API for PDB and PortablePdb symbols [README.md:30-31](). |
| **Advanced Tooling** | Support for AppHost/SingleFileHost bundles and ReadyToRun (R2R) binaries [README.md:27-28](). |

Sources: [README.md:14-35](), [src/AsmResolver.DotNet/AsmResolver.DotNet.csproj:4-8](), [src/AsmResolver.PE/AsmResolver.PE.csproj:3-7]()

## Project Structure and Layering

AsmResolver is organized into several specialized projects that build upon each other. This modularity allows users to include only the necessary components for their specific use case.

### Component Hierarchy

The following diagram maps the logical layers to the specific project entities in the codebase:

```mermaid
flowchart TD
    subgraph "Base Infrastructure"
        A["AsmResolver.csproj"]
    end

    subgraph "PE Layer (Native)"
        B["AsmResolver.PE.File.csproj"]
        C["AsmResolver.PE.csproj"]
        D["AsmResolver.PE.Win32Resources.csproj"]
    end

    subgraph ".NET Layer (Managed)"
        E["AsmResolver.DotNet.csproj"]
        F["AsmResolver.DotNet.Dynamic.csproj"]
    end

    subgraph "Symbol Layer"
        G["AsmResolver.Symbols.Pdb.csproj"]
    end

    A --> B
    B --> C
    B --> G
    C --> D
    C --> E
    E --> F

    style A stroke-width:2px
    style E stroke-width:2px
```
**AsmResolver Project Dependency Graph**

- **AsmResolver**: The base library containing core I/O abstractions like `IBinaryStreamReader` and `ISegment` [src/AsmResolver/AsmResolver.csproj:5]().
- **AsmResolver.PE.File**: Provides low-level models for raw PE headers and sections [src/AsmResolver.PE.File/AsmResolver.PE.File.csproj:5]().
- **AsmResolver.PE**: High-level image models for imports, exports, and data directories [src/AsmResolver.PE/AsmResolver.PE.csproj:5]().
- **AsmResolver.DotNet**: The primary entry point for .NET metadata manipulation [src/AsmResolver.DotNet/AsmResolver.DotNet.csproj:5]().

Sources: [src/AsmResolver.DotNet/AsmResolver.DotNet.csproj:12-19](), [src/AsmResolver.PE/AsmResolver.PE.csproj:10-17](), [src/AsmResolver.PE.File/AsmResolver.PE.File.csproj:12-19](), [src/AsmResolver.Symbols.Pdb/AsmResolver.Symbols.Pdb.csproj:10-18]()

## High-Level Data Flow

AsmResolver uses a "Read-Modify-Write" cycle. It is designed to be robust against malformed or obfuscated binaries by using lazy loading for metadata members.

```mermaid
sequenceDiagram
    participant File as "Physical File"
    participant ModDef as "ModuleDefinition"
    participant TypeDef as "TypeDefinition"
    participant Writer as "ManagedPEImageBuilder"

    File->>ModDef: "ModuleDefinition.FromFile()"
    Note over ModDef: "Metadata is indexed but not fully parsed"
    ModDef->>TypeDef: "Access module.TopLevelTypes"
    Note right of TypeDef: "Lazy loading of members on demand"
    TypeDef->>TypeDef: "Modify Name / Instructions"
    ModDef->>Writer: "module.Write()"
    Writer->>File: "Construct New PE Binary"
```
**Metadata Interaction and Serialization Flow**

The `ModuleDefinition` class serves as the root for most .NET-related operations. It manages the underlying `PEImage` and provides access to the metadata table streams [src/AsmResolver.DotNet/AsmResolver.DotNet.csproj:4-6]().

Sources: [README.md:23-25](), [README.md:29]()

## Development and Compatibility

The project maintains high standards for code quality and cross-platform compatibility:
- **Indentation**: 4 spaces [CONTRIBUTING.md:37]().
- **Naming**: `PascalCase` for classes/methods, `_camelCaseWithUnderscore` for private fields [CONTRIBUTING.md:48-61]().
- **CI/CD**: Automated testing via GitHub Actions across multiple .NET versions [README.md:3-5]().
- **Build System**: Centralized versioning and package configuration via `Directory.Build.props` [Directory.Build.props:1-18]().

Sources: [CONTRIBUTING.md:15-43](), [Directory.Build.props:1-24]()

---

# Page: Architecture Overview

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

# Page: Core Abstractions and I/O

# Core Abstractions and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AsmResolver.PE.File/PESegmentReference.cs](src/AsmResolver.PE.File/PESegmentReference.cs)
- [src/AsmResolver.PE/Code/AddressFixupPatch.cs](src/AsmResolver.PE/Code/AddressFixupPatch.cs)
- [src/AsmResolver.PE/DotNet/Metadata/MetadataDirectory.cs](src/AsmResolver.PE/DotNet/Metadata/MetadataDirectory.cs)
- [src/AsmResolver.PE/DotNet/Metadata/MetadataHeap.cs](src/AsmResolver.PE/DotNet/Metadata/MetadataHeap.cs)
- [src/AsmResolver.PE/DotNet/Metadata/TablesStream.cs](src/AsmResolver.PE/DotNet/Metadata/TablesStream.cs)
- [src/AsmResolver.PE/DotNet/Metadata/TablesStreamFlags.cs](src/AsmResolver.PE/DotNet/Metadata/TablesStreamFlags.cs)
- [src/AsmResolver.PE/DotNet/Resources/DotNetResourcesDirectory.cs](src/AsmResolver.PE/DotNet/Resources/DotNetResourcesDirectory.cs)
- [src/AsmResolver.PE/DotNet/Resources/SerializedDotNetResourcesDirectory.cs](src/AsmResolver.PE/DotNet/Resources/SerializedDotNetResourcesDirectory.cs)
- [src/AsmResolver.PE/Win32Resources/Builder/ResourceDataTableBuffer.cs](src/AsmResolver.PE/Win32Resources/Builder/ResourceDataTableBuffer.cs)
- [src/AsmResolver.PE/Win32Resources/Builder/ResourceDirectoryBuffer.cs](src/AsmResolver.PE/Win32Resources/Builder/ResourceDirectoryBuffer.cs)
- [src/AsmResolver.PE/Win32Resources/Builder/ResourceDirectoryTableBuffer.cs](src/AsmResolver.PE/Win32Resources/Builder/ResourceDirectoryTableBuffer.cs)
- [src/AsmResolver.PE/Win32Resources/Builder/ResourceNameTableBuffer.cs](src/AsmResolver.PE/Win32Resources/Builder/ResourceNameTableBuffer.cs)
- [src/AsmResolver/ByteArrayEqualityComparer.cs](src/AsmResolver/ByteArrayEqualityComparer.cs)
- [src/AsmResolver/Collections/BitList.cs](src/AsmResolver/Collections/BitList.cs)
- [src/AsmResolver/Collections/IOwnedCollectionElement.cs](src/AsmResolver/Collections/IOwnedCollectionElement.cs)
- [src/AsmResolver/Collections/LazyList.cs](src/AsmResolver/Collections/LazyList.cs)
- [src/AsmResolver/Collections/OneToManyRelation.cs](src/AsmResolver/Collections/OneToManyRelation.cs)
- [src/AsmResolver/Collections/OneToOneRelation.cs](src/AsmResolver/Collections/OneToOneRelation.cs)
- [src/AsmResolver/Collections/OwnedCollection.cs](src/AsmResolver/Collections/OwnedCollection.cs)
- [src/AsmResolver/Collections/RefList.cs](src/AsmResolver/Collections/RefList.cs)
- [src/AsmResolver/DataSegment.cs](src/AsmResolver/DataSegment.cs)
- [src/AsmResolver/DataSourceSegment.cs](src/AsmResolver/DataSourceSegment.cs)
- [src/AsmResolver/IO/BinaryStreamReader.cs](src/AsmResolver/IO/BinaryStreamReader.cs)
- [src/AsmResolver/IO/BinaryStreamWriter.cs](src/AsmResolver/IO/BinaryStreamWriter.cs)
- [src/AsmResolver/IO/ByteArrayDataSource.cs](src/AsmResolver/IO/ByteArrayDataSource.cs)
- [src/AsmResolver/IO/ByteArrayFileService.cs](src/AsmResolver/IO/ByteArrayFileService.cs)
- [src/AsmResolver/IO/ByteArrayInputFile.cs](src/AsmResolver/IO/ByteArrayInputFile.cs)
- [src/AsmResolver/IO/DataSourceExtensions.cs](src/AsmResolver/IO/DataSourceExtensions.cs)
- [src/AsmResolver/IO/DataSourceSlice.cs](src/AsmResolver/IO/DataSourceSlice.cs)
- [src/AsmResolver/IO/DisplacedDataSource.cs](src/AsmResolver/IO/DisplacedDataSource.cs)
- [src/AsmResolver/IO/IDataSource.cs](src/AsmResolver/IO/IDataSource.cs)
- [src/AsmResolver/IO/IFileService.cs](src/AsmResolver/IO/IFileService.cs)
- [src/AsmResolver/IO/IInputFile.cs](src/AsmResolver/IO/IInputFile.cs)
- [src/AsmResolver/IO/ISpanDataSource.cs](src/AsmResolver/IO/ISpanDataSource.cs)
- [src/AsmResolver/IO/MemoryMappedFileService.cs](src/AsmResolver/IO/MemoryMappedFileService.cs)
- [src/AsmResolver/IO/MemoryMappedInputFile.cs](src/AsmResolver/IO/MemoryMappedInputFile.cs)
- [src/AsmResolver/IO/UncachedFileService.cs](src/AsmResolver/IO/UncachedFileService.cs)
- [src/AsmResolver/IO/UnmanagedDataSource.cs](src/AsmResolver/IO/UnmanagedDataSource.cs)
- [src/AsmResolver/IOffsetConverter.cs](src/AsmResolver/IOffsetConverter.cs)
- [src/AsmResolver/IOffsetProvider.cs](src/AsmResolver/IOffsetProvider.cs)
- [src/AsmResolver/IReadableSegment.cs](src/AsmResolver/IReadableSegment.cs)
- [src/AsmResolver/ISegment.cs](src/AsmResolver/ISegment.cs)
- [src/AsmResolver/ISegmentReference.cs](src/AsmResolver/ISegmentReference.cs)
- [src/AsmResolver/ISegmentReferenceFactory.cs](src/AsmResolver/ISegmentReferenceFactory.cs)
- [src/AsmResolver/Patching/BytesPatch.cs](src/AsmResolver/Patching/BytesPatch.cs)
- [src/AsmResolver/Patching/IPatch.cs](src/AsmResolver/Patching/IPatch.cs)
- [src/AsmResolver/Patching/PatchContext.cs](src/AsmResolver/Patching/PatchContext.cs)
- [src/AsmResolver/Patching/PatchedSegment.cs](src/AsmResolver/Patching/PatchedSegment.cs)
- [src/AsmResolver/Patching/SegmentPatch.cs](src/AsmResolver/Patching/SegmentPatch.cs)
- [src/AsmResolver/SegmentBuilder.cs](src/AsmResolver/SegmentBuilder.cs)
- [src/AsmResolver/SegmentReference.cs](src/AsmResolver/SegmentReference.cs)
- [src/AsmResolver/Shims/MemoryMappedFileShim.Unix.cs](src/AsmResolver/Shims/MemoryMappedFileShim.Unix.cs)
- [src/AsmResolver/Shims/MemoryMappedFileShim.Windows.cs](src/AsmResolver/Shims/MemoryMappedFileShim.Windows.cs)
- [src/AsmResolver/Shims/MemoryMappedFileShim.cs](src/AsmResolver/Shims/MemoryMappedFileShim.cs)
- [src/AsmResolver/Shims/MemoryMappedFileShim.inbox.cs](src/AsmResolver/Shims/MemoryMappedFileShim.inbox.cs)
- [src/AsmResolver/Utf8String.cs](src/AsmResolver/Utf8String.cs)
- [src/AsmResolver/VirtualSegment.cs](src/AsmResolver/VirtualSegment.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/Leaves/EnumTypeRecordTest.cs](test/AsmResolver.Symbols.Pdb.Tests/Leaves/EnumTypeRecordTest.cs)
- [test/AsmResolver.Tests/Collections/LazyListTest.cs](test/AsmResolver.Tests/Collections/LazyListTest.cs)
- [test/AsmResolver.Tests/Collections/RefListTest.cs](test/AsmResolver.Tests/Collections/RefListTest.cs)
- [test/AsmResolver.Tests/IO/MemoryMappedIOTest.cs](test/AsmResolver.Tests/IO/MemoryMappedIOTest.cs)
- [test/AsmResolver.Tests/IO/UnmanagedDataSourceTest.cs](test/AsmResolver.Tests/IO/UnmanagedDataSourceTest.cs)
- [test/AsmResolver.Tests/Patching/PatchedSegmentTest.cs](test/AsmResolver.Tests/Patching/PatchedSegmentTest.cs)
- [test/AsmResolver.Tests/SegmentBuilderTest.cs](test/AsmResolver.Tests/SegmentBuilderTest.cs)
- [test/AsmResolver.Tests/Utf8StringTest.cs](test/AsmResolver.Tests/Utf8StringTest.cs)
- [tools/AsmResolver.SourceGenerators/EquatableArray.cs](tools/AsmResolver.SourceGenerators/EquatableArray.cs)
- [tools/AsmResolver.SourceGenerators/Extensions.cs](tools/AsmResolver.SourceGenerators/Extensions.cs)
- [tools/AsmResolver.SourceGenerators/LazyPropertyDiagnostics.cs](tools/AsmResolver.SourceGenerators/LazyPropertyDiagnostics.cs)
- [tools/AsmResolver.SourceGenerators/LazyPropertyGenerator.cs](tools/AsmResolver.SourceGenerators/LazyPropertyGenerator.cs)

</details>



The `AsmResolver` base library provides the foundational infrastructure used by all higher-level modules (PE, DotNet, Symbols). It defines how data is read from various sources, how binary structures are represented in memory, and how these structures are eventually serialized back to disk.

## Segment Abstraction

The core of AsmResolver's data model is the `ISegment` interface. A segment represents a discrete chunk of data that has a physical size, a virtual size, and can be mapped to a specific location in a file or memory space.

### Key Entities

| Entity | Description |
| :--- | :--- |
| `ISegment` | The base interface for any chunk of data. It inherits `IOffsetProvider` and `IWritable`. [src/AsmResolver/ISegment.cs:13-14]() |
| `IReadableSegment` | An `ISegment` that can be read back using a `BinaryStreamReader`. [src/AsmResolver/IReadableSegment.cs:8-9]() |
| `DataSegment` | A simple implementation of `IReadableSegment` backed by a `byte[]`. [src/AsmResolver/DataSegment.cs:10-11]() |
| `VirtualSegment` | A segment that occupies space in memory (virtual size) but may not occupy the same space on disk. [src/AsmResolver/VirtualSegment.cs:11-12]() |
| `SegmentBuilder` | A utility to concatenate multiple `ISegment` instances into a single contiguous block. [src/AsmResolver/SegmentBuilder.cs:13-14]() |

### Offset Management
Segments are responsible for updating their own offsets and the offsets of their sub-components via the `UpdateOffsets` method. This is crucial during the PE building process where the final file layout is determined.

```mermaid
graph TD
    subgraph "Code Entity Space"
    ISegment["ISegment"]
    ISegment -->|"UpdateOffsets(RelocationParameters)"| Update["Offset Calculation"]
    ISegment -->|"Write(BinaryStreamWriter)"| Serialization["Serialization"]
    
    DataSegment["DataSegment (byte[])"] --|> ISegment
    SegmentBuilder["SegmentBuilder (List&lt;ISegment&gt;)"] --|> ISegment
    PatchedSegment["PatchedSegment"] --|> ISegment
    end
    
    subgraph "Natural Language Space"
    Update -->|"Determines"| FileOffset["Physical File Position"]
    Update -->|"Determines"| RVA["Relative Virtual Address"]
    Serialization -->|"Produces"| Binary["Binary Output"]
    end
```

**Sources:** [src/AsmResolver/ISegment.cs:13-35](), [src/AsmResolver/DataSegment.cs:10-11](), [src/AsmResolver/SegmentBuilder.cs:13-14]().

---

## Binary I/O Infrastructure

AsmResolver uses a custom I/O stack designed for high-performance random access and memory efficiency. Unlike standard `BinaryReader`, `BinaryStreamReader` is a `ref struct` that operates on an `IDataSource`.

### Data Sources and Input Files
Data is abstracted through `IDataSource`, allowing the same reader logic to work on byte arrays, unmanaged memory, or memory-mapped files.

*   **`ByteArrayDataSource`**: Wraps a `byte[]`. [src/AsmResolver/IO/ByteArrayDataSource.cs:10-11]()
*   **`StreamDataSource`**: Wraps a standard `System.IO.Stream`. [src/AsmResolver/IO/StreamDataSource.cs:11-12]()
*   **`MemoryMappedInputFile`**: Provides high-performance access to large files on disk using OS memory mapping. [src/AsmResolver/IO/MemoryMappedInputFile.cs:13-14]()

### Reader and Writer
*   **`BinaryStreamReader`**: Provides methods like `ReadByte`, `ReadUInt32`, and `ReadSerializedString`. It tracks both physical `Offset` and `Rva` (Relative Virtual Address). [src/AsmResolver/IO/BinaryStreamReader.cs:17-18]()
*   **`BinaryStreamWriter`**: Handles serialization to a `Stream`. It includes optimizations for writing zeros and alignment. [src/AsmResolver/IO/BinaryStreamWriter.cs:19-20]()

```mermaid
sequenceDiagram
    participant App as Application Code
    participant BSR as BinaryStreamReader
    participant DS as IDataSource
    participant File as MemoryMappedInputFile

    App->>File: CreateReaderAtOffset(0x100)
    File->>BSR: new(DataSource, offset, rva, length)
    App->>BSR: ReadUInt32()
    BSR->>DS: this[offset] (Index access)
    DS->>BSR: byte data
    BSR->>App: 0x42424242
```

**Sources:** [src/AsmResolver/IO/BinaryStreamReader.cs:17-80](), [src/AsmResolver/IO/BinaryStreamWriter.cs:19-62](), [src/AsmResolver/IO/IDataSource.cs:8-9]().

---

## Lazy Loading and Collections

To support large assemblies without massive memory overhead, AsmResolver extensively uses lazy initialization.

### Lazy Properties
Many properties in the `DotNet` layer are marked with the `[LazyProperty]` attribute. A source generator (`LazyPropertyGenerator`) automatically produces the backing fields and thread-safe initialization logic.

*   **`LazyPropertyAttribute`**: Instructs the generator to create a private field and a bitmask in an `_initialized` vector. [tools/AsmResolver.SourceGenerators/LazyPropertyGenerator.cs:13-41]()
*   **`GetX()`**: The manual implementation provided by the developer to fetch the data when first accessed. [tools/AsmResolver.SourceGenerators/LazyPropertyGenerator.cs:27-27]()

### Lazy Collections
*   **`LazyList<T>`**: An abstract base for lists that populate themselves on the first access to `Count` or an indexer. It uses a thread-safe `EnsureIsInitialized` pattern. [src/AsmResolver/Collections/LazyList.cs:13-14]()
*   **`OwnedCollection<TOwner, TItem>`**: A collection where items are automatically assigned an "owner" when added, maintaining referential integrity. [src/AsmResolver/Collections/OwnedCollection.cs:13-14]()

**Sources:** [tools/AsmResolver.SourceGenerators/LazyPropertyGenerator.cs:11-43](), [src/AsmResolver/Collections/LazyList.cs:13-120](), [src/AsmResolver/Collections/OwnedCollection.cs:13-20]().

---

## Patching Utilities

The `AsmResolver.Patching` namespace provides tools to modify existing binary segments without completely rebuilding them.

| Class | Purpose |
| :--- | :--- |
| `PatchedSegment` | Wraps an existing `ISegment` and applies a list of patches during serialization. [src/AsmResolver/Patching/PatchedSegment.cs:12-13]() |
| `BytesPatch` | A simple patch that overwrites data at a specific offset with a `byte[]`. [src/AsmResolver/Patching/BytesPatch.cs:9-10]() |
| `SegmentPatch` | A patch that writes another `ISegment` into the target at a specific offset. [src/AsmResolver/Patching/SegmentPatch.cs:10-11]() |

**Sources:** [src/AsmResolver/Patching/PatchedSegment.cs:12-30](), [src/AsmResolver/Patching/BytesPatch.cs:9-25]().

---

## Specialized Data Types

### Utf8String
Since metadata (especially in .NET) is heavily reliant on UTF-8, AsmResolver uses a custom `Utf8String` class. Unlike `System.String` (which is UTF-16), `Utf8String` stores the raw bytes, preserving potentially invalid UTF-8 sequences often found in obfuscated binaries.

*   **Immutability**: Once created, the underlying `byte[]` cannot be changed. [src/AsmResolver/Utf8String.cs:16-34]()
*   **Caching**: It caches the UTF-16 `Value` string on demand. [src/AsmResolver/Utf8String.cs:106-106]()

### RefList
`RefList<T>` is a specialized collection for mutable structs. It allows accessing elements by reference (`ref T`), preventing expensive copies and allowing direct modification of struct fields within the list. [src/AsmResolver/Collections/RefList.cs:16-18]()

**Sources:** [src/AsmResolver/Utf8String.cs:16-106](), [src/AsmResolver/Collections/RefList.cs:16-136]().

---

# Page: Project Structure and Build System

# Project Structure and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-and-publish.yml](.github/workflows/test-and-publish.yml)
- [.github/workflows/test-results-publish.yml](.github/workflows/test-results-publish.yml)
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
- [src/AsmResolver.Symbols.Pdb/AsmResolver.Symbols.Pdb.csproj](src/AsmResolver.Symbols.Pdb/AsmResolver.Symbols.Pdb.csproj)
- [src/AsmResolver/AsmResolver.csproj](src/AsmResolver/AsmResolver.csproj)
- [src/Directory.Build.props](src/Directory.Build.props)
- [test/AsmResolver.Benchmarks/AsmResolver.Benchmarks.csproj](test/AsmResolver.Benchmarks/AsmResolver.Benchmarks.csproj)
- [test/AsmResolver.DotNet.Dynamic.Tests/AsmResolver.DotNet.Dynamic.Tests.csproj](test/AsmResolver.DotNet.Dynamic.Tests/AsmResolver.DotNet.Dynamic.Tests.csproj)
- [test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj](test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj)
- [test/AsmResolver.PE.File.Tests/AsmResolver.PE.File.Tests.csproj](test/AsmResolver.PE.File.Tests/AsmResolver.PE.File.Tests.csproj)
- [test/AsmResolver.PE.Tests/AsmResolver.PE.Tests.csproj](test/AsmResolver.PE.Tests/AsmResolver.PE.Tests.csproj)
- [test/AsmResolver.PE.Win32Resources.Tests/AsmResolver.PE.Win32Resources.Tests.csproj](test/AsmResolver.PE.Win32Resources.Tests/AsmResolver.PE.Win32Resources.Tests.csproj)
- [test/AsmResolver.Symbols.Pdb.Tests/AsmResolver.Symbols.Pdb.Tests.csproj](test/AsmResolver.Symbols.Pdb.Tests/AsmResolver.Symbols.Pdb.Tests.csproj)
- [test/AsmResolver.Tests/AsmResolver.Tests.csproj](test/AsmResolver.Tests/AsmResolver.Tests.csproj)
- [test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Resources/AsmResolver.DotNet.TestCases.Resources.csproj](test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Resources/AsmResolver.DotNet.TestCases.Resources.csproj)

</details>



AsmResolver is a modular suite of libraries designed for the inspection and manipulation of Portable Executable (PE) and .NET binaries. The project employs a multi-layered architecture, extensive multi-targeting for broad framework compatibility, and a robust CI/CD pipeline to ensure stability across multiple operating systems and architectures.

## Solution Layout

The codebase is organized into three primary directories: `src/` for core library components, `test/` for unit tests and benchmarks, and `tools/` for build-time utilities.

### Core Projects (`src/`)
The library follows a bottom-up approach where each layer builds upon the abstractions of the previous one:

| Project | Role |
| :--- | :--- |
| `AsmResolver` | Base library providing I/O abstractions, stream readers/writers, and segment management [src/AsmResolver/AsmResolver.csproj:4-5](). |
| `AsmResolver.PE.File` | Low-level PE structure parser (headers, sections, data directories) [src/AsmResolver.PE.File/AsmResolver.PE.File.csproj](). |
| `AsmResolver.PE` | High-level PE image model (imports, exports, resources) [src/AsmResolver.PE/AsmResolver.PE.csproj:4-5](). |
| `AsmResolver.DotNet` | Comprehensive .NET metadata and CIL method body support [src/AsmResolver.DotNet/AsmResolver.DotNet.csproj:4-5](). |
| `AsmResolver.Symbols.Pdb` | Cross-platform PDB and Portable PDB symbol support [src/AsmResolver.Symbols.Pdb/AsmResolver.Symbols.Pdb.csproj](). |

### Testing and Benchmarking (`test/`)
The testing infrastructure is divided into logic tests and binary test cases:
*   **Logic Tests**: Projects like `AsmResolver.DotNet.Tests` contain xUnit tests for library functionality [test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj:11]().
*   **Test Cases**: Sub-projects in `test/TestBinaries/` (e.g., `AsmResolver.DotNet.TestCases.Methods`) are compiled as actual PE files used as input for unit tests [test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj:28]().
*   **Benchmarks**: The `AsmResolver.Benchmarks` project uses `BenchmarkDotNet` to track performance [test/AsmResolver.Benchmarks/AsmResolver.Benchmarks.csproj:9]().

### Tooling (`tools/`)
*   **Source Generators**: `AsmResolver.SourceGenerators` is used as a C# analyzer to generate repetitive code patterns during the build [src/AsmResolver.PE/AsmResolver.PE.csproj:11-16]().

**Sources:** [src/AsmResolver/AsmResolver.csproj](), [src/AsmResolver.PE/AsmResolver.PE.csproj](), [src/AsmResolver.DotNet/AsmResolver.DotNet.csproj](), [test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj](), [README.md:18-30]().

## Build Configuration

The project uses a centralized `Directory.Build.props` file to enforce consistent build settings across all projects in the solution.

### Global Property Highlights
*   **Language Version**: Uses C# 14 [Directory.Build.props:10]().
*   **Safety**: Warnings are treated as errors, and nullable reference types are enabled globally [Directory.Build.props:16-17]().
*   **Output**: Artifacts are redirected to a centralized folder using `UseArtifactsOutput` [Directory.Build.props:14]().
*   **Licensing**: Standardized MIT license and repository metadata for NuGet packaging [Directory.Build.props:5-7]().

### Multi-Targeting Strategy
AsmResolver targets a wide range of .NET versions to maximize compatibility, ranging from legacy .NET Framework 3.5 to the latest .NET 10.0 [README.md:68]().
*   **Compatibility Shims**: For older frameworks, `MonoMod.Backports` is used to provide modern API surfaces [src/AsmResolver/AsmResolver.csproj:10-12]().
*   **Platform Specifics**: Certain projects like `AsmResolver.DotNet.Dynamic` may include specific dependencies for runtime metadata access.

**Sources:** [Directory.Build.props:1-24](), [src/AsmResolver/AsmResolver.csproj:10-17](), [README.md:68]().

## Dependency Graph

The following diagram illustrates the relationship between core library projects and external tools.

**Library Dependency Hierarchy**
```mermaid
graph TD
    subgraph "External"
        ["MonoMod.Backports"]
        ["BenchmarkDotNet"]
    end

    subgraph "Core Libraries"
        ["AsmResolver"] --> ["AsmResolver.PE.File"]
        ["AsmResolver.PE.File"] --> ["AsmResolver.PE"]
        ["AsmResolver.PE"] --> ["AsmResolver.DotNet"]
        ["AsmResolver.PE"] --> ["AsmResolver.PE.Win32Resources"]
        ["AsmResolver.DotNet"] --> ["AsmResolver.Symbols.Pdb"]
    end

    subgraph "Build Tooling"
        ["AsmResolver.SourceGenerators"] -.-> |"Analyzer"| ["AsmResolver.PE"]
        ["AsmResolver.SourceGenerators"] -.-> |"Analyzer"| ["AsmResolver.DotNet"]
    end

    ["AsmResolver"] -.-> |"Conditional"| ["MonoMod.Backports"]
    ["AsmResolver.Benchmarks"] --> ["AsmResolver.DotNet"]
    ["AsmResolver.Benchmarks"] --> ["BenchmarkDotNet"]
```
**Sources:** [src/AsmResolver/AsmResolver.csproj:11](), [src/AsmResolver.PE/AsmResolver.PE.csproj:10-16](), [src/AsmResolver.DotNet/AsmResolver.DotNet.csproj:12-18](), [test/AsmResolver.Benchmarks/AsmResolver.Benchmarks.csproj:9-18]().

## CI/CD Pipeline

The project uses GitHub Actions for continuous integration, defined in `.github/workflows/test-and-publish.yml`.

### Workflow Stages
1.  **Version Calculation**: Generates a version suffix based on the git branch and commit hash (e.g., `development.58+abcdef12`) [ .github/workflows/test-and-publish.yml:40-70]().
2.  **Build**: Compiles the solution using the `AsmResolver.slnx` file in `Release` configuration [ .github/workflows/test-and-publish.yml:73-108]().
3.  **Test Matrix**: Runs the test suite across a matrix of Operating Systems and Architectures:
    *   **OS**: Windows 2025, Ubuntu 24.04 [ .github/workflows/test-and-publish.yml:124-126]().
    *   **Runtime Requirements**: The CI installs multiple .NET runtimes (2.1 through 10.0) because tests verify binaries targeting specific legacy versions [ .github/workflows/test-and-publish.yml:152-161]().
    *   **Cross-Platform Tools**: On Linux, `wine` and `mono` are installed to execute and verify PE and .NET Framework binaries [ .github/workflows/test-and-publish.yml:171-187]().

### Build and Test Flow
The diagram below maps the CI workflow steps to the specific build commands and environments used.

**CI/CD Process Flow**
```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant ENV as Build Environment
    participant DOTNET as dotnet CLI
    participant ART as Artifact Storage

    GH->>ENV: Checkout Code
    GH->>ENV: Setup .NET (10.0.x)
    ENV->>DOTNET: dotnet restore AsmResolver.slnx
    ENV->>DOTNET: dotnet build --configuration Release
    DOTNET-->>ART: Upload build-artifacts
    
    loop Test Matrix (Win/Linux x64)
        GH->>ENV: Download build-artifacts
        GH->>ENV: Setup Wine/Mono (Linux only)
        ENV->>DOTNET: dotnet test --logger "trx"
    end
```
**Sources:** [.github/workflows/test-and-publish.yml:73-114](), [.github/workflows/test-and-publish.yml:117-210](), [README.md:75-80]().

## Developer Tooling

### Project Files
*   **AsmResolver.slnx**: The modern XML-based solution file used for building the entire project tree [ .github/workflows/test-and-publish.yml:91]().
*   **Source Generators**: Automate the creation of metadata members and repetitive patterns in the PE and DotNet layers [src/AsmResolver.DotNet/AsmResolver.DotNet.csproj:13-18]().

### Local Development
Developers are expected to have multiple .NET SDKs/Runtimes installed to pass all tests locally [README.md:79](). For non-Windows environments, `mono` and `wine` are required for full test coverage of native and managed PE interactions [README.md:80]().

**Sources:** [README.md:68-80](), [.github/workflows/test-and-publish.yml:148-161]().

---

# Page: Working with PE Files

# Working with PE Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AsmResolver.PE.File/PEFile.cs](src/AsmResolver.PE.File/PEFile.cs)
- [src/AsmResolver.PE.File/PESection.cs](src/AsmResolver.PE.File/PESection.cs)
- [src/AsmResolver.PE.File/SerializedPEFile.cs](src/AsmResolver.PE.File/SerializedPEFile.cs)
- [src/AsmResolver.PE/Builder/IPEFileBuilder.cs](src/AsmResolver.PE/Builder/IPEFileBuilder.cs)
- [src/AsmResolver.PE/Builder/ManagedPEFileBuilder.cs](src/AsmResolver.PE/Builder/ManagedPEFileBuilder.cs)
- [src/AsmResolver.PE/Builder/PEFileBuilder.cs](src/AsmResolver.PE/Builder/PEFileBuilder.cs)
- [src/AsmResolver.PE/Builder/TrampolineTableBuffer.cs](src/AsmResolver.PE/Builder/TrampolineTableBuffer.cs)
- [src/AsmResolver.PE/PEImage.cs](src/AsmResolver.PE/PEImage.cs)
- [src/AsmResolver.PE/Relocations/SerializedRelocationList.cs](src/AsmResolver.PE/Relocations/SerializedRelocationList.cs)
- [src/AsmResolver.PE/SerializedPEImage.cs](src/AsmResolver.PE/SerializedPEImage.cs)
- [src/AsmResolver/EmptyErrorListener.cs](src/AsmResolver/EmptyErrorListener.cs)
- [src/AsmResolver/ThrowErrorListener.cs](src/AsmResolver/ThrowErrorListener.cs)
- [test/AsmResolver.PE.File.Tests/PEFileTest.cs](test/AsmResolver.PE.File.Tests/PEFileTest.cs)

</details>



This page explains the fundamentals of working with Portable Executable (PE) files in AsmResolver. It covers how to read, manipulate, and write PE files at a low level using the `AsmResolver.PE.File` namespace, as well as the higher-level `PEImage` abstraction.

## What are PE Files?

Portable Executable (PE) is the standard executable file format used by Windows for EXEs, DLLs, and other executable files. The PE format organizes code, data, and resources into a structured file with headers that describe its contents and properties required for loading and execution.

AsmResolver provides a comprehensive API for working with PE files through the `PEFile` class [src/AsmResolver.PE.File/PEFile.cs:15-16](), which represents the raw structure of a PE file.

```mermaid
flowchart TD
    subgraph "PE File Structure"
        A["DosHeader"] --> B["PE Signature (0x4550)"]
        B --> C["FileHeader"]
        C --> D["OptionalHeader"]
        D --> E["Data Directories"]
        E --> F["PESection Headers"]
        F --> G["PESection 1 (.text)"]
        F --> H["PESection 2 (.data)"]
        F --> I["PESection 3 (.rsrc)"]
        F --> J["..."]
        G & H & I & J --> K["EofData (optional)"]
    end
```
Sources: [src/AsmResolver.PE.File/PEFile.cs:12-124](), [src/AsmResolver.PE.File/SerializedPEFile.cs:29-53]()

## Loading PE Files

AsmResolver provides several static factory methods for loading PE files from various sources:

| Method | Description |
|--------|-------------|
| `PEFile.FromFile(string path)` | Loads an unmapped PE file from disk [src/AsmResolver.PE.File/PEFile.cs:132-132]() |
| `PEFile.FromBytes(byte[] raw)` | Loads an unmapped PE file from a byte array [src/AsmResolver.PE.File/PEFile.cs:153-153]() |
| `PEFile.FromModuleBaseAddress(IntPtr hInstance)` | Loads a PE file from a loaded module in memory [src/AsmResolver.PE.File/PEFile.cs:170-180]() |
| `PEFile.FromStream(Stream raw)` | Loads an unmapped PE file from a stream [src/AsmResolver.PE.File/PEFile.cs:161-161]() |
| `PEFile.FromDataSource(IDataSource dataSource)` | Loads a PE file from a data source [src/AsmResolver.PE.File/PEFile.cs:189-189]() |

When loading, the `PEMappingMode` determines how offsets are interpreted. `PEMappingMode.Unmapped` treats offsets as file positions, while `PEMappingMode.Mapped` treats them as memory addresses (RVAs) [src/AsmResolver.PE.File/PEFile.cs:96-104]().

Sources: [src/AsmResolver.PE.File/PEFile.cs:127-202](), [src/AsmResolver.PE.File/SerializedPEFile.cs:23-53]()

## PE File Structure

The `PEFile` class provides access to the main components of the file format.

```mermaid
classDiagram
    class PEFile {
        +DosHeader DosHeader
        +FileHeader FileHeader
        +OptionalHeader OptionalHeader
        +IList~PESection~ Sections
        +ISegment? ExtraSectionData
        +ISegment? EofData
        +PEMappingMode MappingMode
        +RvaToFileOffset(uint rva)
        +FileOffsetToRva(ulong fileOffset)
    }
    class PESection {
        +Utf8String Name
        +SectionFlags Characteristics
        +ISegment? Contents
        +uint Rva
        +ulong Offset
        +bool IsContentCode
        +bool IsContentInitializedData
    }
    PEFile *-- DosHeader : [src/AsmResolver.PE.File/PEFile.cs:58-62]()
    PEFile *-- FileHeader : [src/AsmResolver.PE.File/PEFile.cs:67-71]()
    PEFile *-- OptionalHeader : [src/AsmResolver.PE.File/PEFile.cs:76-80]()
    PEFile *-- PESection : [src/AsmResolver.PE.File/PEFile.cs:85-93]()
```
Sources: [src/AsmResolver.PE.File/PEFile.cs:15-124](), [src/AsmResolver.PE.File/PESection.cs:10-121]()

### Headers and Sections
- **Headers**: Access to `DosHeader`, `FileHeader` (COFF), and `OptionalHeader` allows low-level modification of entry points, image bases, and machine types [src/AsmResolver.PE.File/PEFile.cs:58-80]().
- **Sections**: The `Sections` collection contains `PESection` objects. Each section has `Characteristics` (flags like `ContentCode` or `MemoryRead`) and `Contents` (the actual data segment) [src/AsmResolver.PE.File/PESection.cs:89-181]().

For details, see [PE File Structure](#3.1).

## Address Conversion and Data Access

`PEFile` implements `IOffsetConverter`, providing methods to translate between Relative Virtual Addresses (RVA) and File Offsets [src/AsmResolver.PE.File/PEFile.cs:15]().

- `RvaToFileOffset(uint rva)`: Calculates the physical file position for a given memory RVA [test/AsmResolver.PE.File.Tests/PEFileTest.cs:21-25]().
- `FileOffsetToRva(ulong fileOffset)`: Calculates the RVA for a physical file position [test/AsmResolver.PE.File.Tests/PEFileTest.cs:35-39]().
- `CreateDataDirectoryReader(DataDirectory directory)`: Creates a `BinaryStreamReader` specifically for a data directory entry [src/AsmResolver.PE/SerializedPEImage.cs:68-68]().

Sources: [src/AsmResolver.PE.File/PEFile.cs:15-16](), [test/AsmResolver.PE.File.Tests/PEFileTest.cs:21-46]()

## Higher-Level Abstraction: PEImage

While `PEFile` is a literal model of the file on disk, `PEImage` provides a semantic view of the PE file [src/AsmResolver.PE/PEImage.cs:23](). It parses data directories into mutable object models for:
- Imports (`ImportedModule`) [src/AsmResolver.PE/SerializedPEImage.cs:56-62]()
- Exports (`ExportDirectory`) [src/AsmResolver.PE/SerializedPEImage.cs:65-72]()
- Resources (`ResourceDirectory`) [src/AsmResolver.PE/SerializedPEImage.cs:75-82]()
- Relocations (`BaseRelocation`) [src/AsmResolver.PE/SerializedPEImage.cs:100-106]()
- .NET Metadata (`DotNetDirectory`) [src/AsmResolver.PE/SerializedPEImage.cs:109-116]()

For details, see [PE Images](#3.2).

## Building and Writing PE Files

To write a modified `PEImage` back to a `PEFile`, AsmResolver uses the `IPEFileBuilder` interface [src/AsmResolver.PE/Builder/IPEFileBuilder.cs:8]().

- **ManagedPEFileBuilder**: Specifically designed for .NET assemblies. It constructs standard sections like `.text`, `.sdata`, `.rsrc`, and `.reloc`, and handles CLR-specific requirements like the `_CorExeMain` import [src/AsmResolver.PE/Builder/ManagedPEFileBuilder.cs:43-96]().
- **UpdateHeaders()**: `PEFile` provides an `UpdateHeaders()` method to recalculate header fields (like `SizeOfImage` or `SizeOfHeaders`) based on the current sections before writing [src/AsmResolver.PE.File/PEFile.cs:125-125]().

```csharp
// Example: Adding a section and writing
var peFile = PEFile.FromBytes(data);
peFile.Sections.Add(new PESection(".test", SectionFlags.ContentInitializedData, new DataSegment(new byte[] { 1, 2, 3, 4 })));
peFile.UpdateHeaders();
peFile.Write("output.exe");
```

Sources: [src/AsmResolver.PE/Builder/ManagedPEFileBuilder.cs:15-42](), [src/AsmResolver.PE/Builder/PEFileBuilder.cs:28-41](), [test/AsmResolver.PE.File.Tests/PEFileTest.cs:58-90]()

## Low-Level Metadata Access

For .NET files, the `DotNetDirectory` within a `PEImage` provides access to the metadata tables. This allows for direct manipulation of the `TablesStream`, `MetadataTable`, and individual `MetadataToken` entries without the overhead of the full `DotNet` object model.

For details, see [Metadata Tables](#3.3).

---
**Child Pages:**
- [PE File Structure](#3.1)
- [PE Images](#3.2)
- [Metadata Tables](#3.3)

---

# Page: PE File Structure

# PE File Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AsmResolver.PE.File/PEFile.cs](src/AsmResolver.PE.File/PEFile.cs)
- [src/AsmResolver.PE.File/PESection.cs](src/AsmResolver.PE.File/PESection.cs)
- [src/AsmResolver.PE.File/PESegmentReference.cs](src/AsmResolver.PE.File/PESegmentReference.cs)
- [src/AsmResolver.PE.File/SerializedPEFile.cs](src/AsmResolver.PE.File/SerializedPEFile.cs)
- [src/AsmResolver.PE/Builder/IPEFileBuilder.cs](src/AsmResolver.PE/Builder/IPEFileBuilder.cs)
- [src/AsmResolver.PE/Relocations/SerializedRelocationList.cs](src/AsmResolver.PE/Relocations/SerializedRelocationList.cs)
- [src/AsmResolver/Collections/IOwnedCollectionElement.cs](src/AsmResolver/Collections/IOwnedCollectionElement.cs)
- [src/AsmResolver/Collections/LazyList.cs](src/AsmResolver/Collections/LazyList.cs)
- [src/AsmResolver/Collections/OneToManyRelation.cs](src/AsmResolver/Collections/OneToManyRelation.cs)
- [src/AsmResolver/Collections/OneToOneRelation.cs](src/AsmResolver/Collections/OneToOneRelation.cs)
- [src/AsmResolver/Collections/OwnedCollection.cs](src/AsmResolver/Collections/OwnedCollection.cs)
- [src/AsmResolver/DataSourceSegment.cs](src/AsmResolver/DataSourceSegment.cs)
- [src/AsmResolver/ISegmentReference.cs](src/AsmResolver/ISegmentReference.cs)
- [src/AsmResolver/ISegmentReferenceFactory.cs](src/AsmResolver/ISegmentReferenceFactory.cs)
- [src/AsmResolver/SegmentReference.cs](src/AsmResolver/SegmentReference.cs)
- [src/AsmResolver/VirtualSegment.cs](src/AsmResolver/VirtualSegment.cs)
- [test/AsmResolver.PE.File.Tests/PEFileTest.cs](test/AsmResolver.PE.File.Tests/PEFileTest.cs)

</details>



## Purpose and Scope

This document details the Portable Executable (PE) file structure in AsmResolver and how to work with PE files using the library. It covers loading, inspecting, manipulating, and saving PE files at the binary level. This page focuses on the low-level PE file format handling, which serves as the foundation for higher-level operations in AsmResolver. For information about working with .NET assemblies built on top of the PE format, see [Working with .NET Assemblies]().

## Overview of PE Files

Portable Executable (PE) is the file format used for executables, object code, DLLs, and other file types in Windows operating systems. AsmResolver's PE file handling is implemented in the `AsmResolver.PE.File` namespace, primarily through the `PEFile` class and related types.

### Code Entity Relationship

The following diagram maps the PE structure concepts to the specific classes used in the AsmResolver codebase.

```mermaid
classDiagram
    class PEFile {
        +DosHeader DosHeader
        +FileHeader FileHeader
        +OptionalHeader OptionalHeader
        +IList~PESection~ Sections
        +PEMappingMode MappingMode
        +ISegment ExtraSectionData
        +ISegment EofData
        +static FromFile(string path)
        +static FromBytes(byte[] raw)
        +Write(BinaryStreamWriter writer)
        +UpdateHeaders()
    }

    class PESection {
        +Utf8String Name
        +SectionFlags Characteristics
        +ISegment Contents
        +uint Rva
        +ulong Offset
        +BinaryStreamReader CreateReader()
    }

    class SerializedPEFile {
        -BinaryStreamReader _reader
        -List~SectionHeader~ _sectionHeaders
        #GetSections() IList~PESection~
    }

    class PESegmentReference {
        +uint Rva
        +ulong Offset
        +CreateReader() BinaryStreamReader
    }

    PEFile <|-- SerializedPEFile : Implementation
    PEFile "1" *-- "many" PESection : Sections
    PEFile ..> PESegmentReference : Creates via GetReferenceToRva
    PESection ..|> IReadableSegment : Implements
```

Sources: [src/AsmResolver.PE.File/PEFile.cs:15-124](), [src/AsmResolver.PE.File/PESection.cs:10-11](), [src/AsmResolver.PE.File/SerializedPEFile.cs:10-13](), [src/AsmResolver.PE.File/PESegmentReference.cs:10-12]().

## PE File Structure

The PE file format follows a specific structure with headers containing metadata and sections containing code and data. AsmResolver models this sequentially, allowing for both lazy loading and manual construction.

```mermaid
flowchart TD
    subgraph "PE File Binary Layout"
        direction TB
        A["DosHeader"] --> B["ExtraSectionData (Stub/Padding)"]
        B --> C["PE Signature (0x4550)"]
        C --> D["FileHeader (COFF)"]
        D --> E["OptionalHeader"]
        E --> F["Section Headers (Table)"]
        F --> G["PESection 1 Contents"]
        G --> H["PESection 2 Contents"]
        H --> I["..."]
        I --> J["EofData (Overlay)"]
    end
```

Sources: [src/AsmResolver.PE.File/PEFile.cs:20-22](), [src/AsmResolver.PE.File/SerializedPEFile.cs:23-53](), [src/AsmResolver.PE.File/SerializedPEFile.cs:89-101]().

### Headers

PE files contain several headers that define the structure and properties of the file:

1.  **DOS Header**: Represented by `DosHeader`, it contains the `e_lfanew` field (exposed as `NextHeaderOffset`) pointing to the NT headers [src/AsmResolver.PE.File/SerializedPEFile.cs:30-31]().
2.  **PE Signature**: A constant `ValidPESignature` (0x4550) [src/AsmResolver.PE.File/PEFile.cs:20-20]().
3.  **File Header**: Represented by `FileHeader`, containing machine type and `NumberOfSections` [src/AsmResolver.PE.File/SerializedPEFile.cs:38-38]().
4.  **Optional Header**: Represented by `OptionalHeader`, containing the `ImageBase`, `AddressOfEntryPoint`, and the `DataDirectories` array [src/AsmResolver.PE.File/SerializedPEFile.cs:39-41]().
5.  **Section Headers**: Low-level metadata for sections, read into a private list in `SerializedPEFile` before being encapsulated into `PESection` objects [src/AsmResolver.PE.File/SerializedPEFile.cs:44-47]().

### Sections

Sections contain the actual content of the PE file. In AsmResolver, a `PESection` links a `SectionHeader` with an `ISegment` (the `Contents`) [src/AsmResolver.PE.File/PESection.cs:54-59]().

| Property | Description |
|---|---|
| `Name` | A `Utf8String` (max 8 chars) identifying the section (e.g., `.text`, `.data`) [src/AsmResolver.PE.File/PESection.cs:76-84](). |
| `Characteristics` | `SectionFlags` defining if the section is readable, writable, or executable [src/AsmResolver.PE.File/PESection.cs:89-93](). |
| `Contents` | An `ISegment` containing the raw data. In `SerializedPEFile`, this is often a `VirtualSegment` wrapping a `DataSourceSegment` [src/AsmResolver.PE.File/SerializedPEFile.cs:71-75](). |

## Reading and Writing PE Files

### Loading PE Files

AsmResolver supports reading PE files from various sources via `PEFile` static factory methods.

*   **FromFile**: Reads from a file path [src/AsmResolver.PE.File/PEFile.cs:132-132]().
*   **FromBytes / FromStream**: Reads from memory or a generic stream [src/AsmResolver.PE.File/PEFile.cs:153-161]().
*   **FromModuleBaseAddress**: Reads a PE file directly from a loaded module in memory (HINSTANCE), useful for introspection of the current process [src/AsmResolver.PE.File/PEFile.cs:170-180]().

When reading, the library determines the `PEMappingMode`. If `Unmapped`, offsets correspond to file positions. If `Mapped`, offsets correspond to virtual memory addresses [src/AsmResolver.PE.File/PEFile.cs:96-104]().

### Writing PE Files

Writing is performed via the `Write` method, which accepts a `BinaryStreamWriter`.

```csharp
var peFile = PEFile.FromFile("input.exe");
// ... modifications ...
using var writer = new BinaryStreamWriter(File.OpenWrite("output.exe"));
peFile.Write(writer);
```

Sources: [src/AsmResolver.PE.File/PEFile.cs:588-615](), [test/AsmResolver.PE.File.Tests/PEFileTest.cs:107-107]().

## Address Translation

`PEFile` implements `IOffsetConverter`, providing translation between File Offsets and Relative Virtual Addresses (RVAs).

```mermaid
flowchart LR
    subgraph "Address Translation Logic"
        direction LR
        Offset["File Offset"] -- "FileOffsetToRva()" --> RVA["RVA"]
        RVA -- "RvaToFileOffset()" --> Offset
    end
    
    PEFile_Class["PEFile (IOffsetConverter)"] -.-> Offset
    PEFile_Class -.-> RVA
```

*   **RvaToFileOffset**: Finds the section containing the RVA and calculates the corresponding physical offset [test/AsmResolver.PE.File.Tests/PEFileTest.cs:21-25]().
*   **FileOffsetToRva**: Finds the section containing the file offset and calculates the corresponding RVA [test/AsmResolver.PE.File.Tests/PEFileTest.cs:35-39]().

Sources: [src/AsmResolver.PE.File/PEFile.cs:15-15](), [test/AsmResolver.PE.File.Tests/PEFileTest.cs:21-46]().

## Section Management

### Manipulation

The `Sections` property returns an `IList<PESection>`, allowing for standard collection operations [src/AsmResolver.PE.File/PEFile.cs:85-93]().

```csharp
// Adding a new section
var newSection = new PESection(".test", SectionFlags.MemoryRead | SectionFlags.ContentInitializedData)
{
    Contents = new DataSegment(new byte[] { 1, 3, 3, 7 })
};
peFile.Sections.Add(newSection); [test/AsmResolver.PE.File.Tests/PEFileTest.cs:67-70]()

// Recomputing headers (crucial after adding/removing sections)
peFile.UpdateHeaders(); [test/AsmResolver.PE.File.Tests/PEFileTest.cs:125-125]()
```

### Virtual Segments

When a PE is read from disk, sections are often represented as `VirtualSegment` instances. This allows the section to have a `VirtualSize` larger than its `PhysicalSize` (e.g., for `.bss` sections) [src/AsmResolver/VirtualSegment.cs:10-23]().

Sources: [src/AsmResolver/VirtualSegment.cs:10-41](), [src/AsmResolver.PE.File/SerializedPEFile.cs:75-82]().

## Advanced Data Handling

### EOF and Extra Data

*   **EofData**: Represents data appended after the last section (overlays). It is lazily loaded in `SerializedPEFile` if the `MappingMode` is `Unmapped` [src/AsmResolver.PE.File/PEFile.cs:120-124](), [src/AsmResolver.PE.File/SerializedPEFile.cs:89-101]().
*   **ExtraSectionData**: Represents data between the last section header and the first section's actual data [src/AsmResolver.PE.File/PEFile.cs:110-114](), [src/AsmResolver.PE.File/SerializedPEFile.cs:49-53]().

### PE Segment References

`PESegmentReference` is used to point to data within a `PEFile` using an RVA. It can lazily resolve to a `BinaryStreamReader` at the correct file offset [src/AsmResolver.PE.File/PESegmentReference.cs:10-58]().

Sources: [src/AsmResolver.PE.File/PESegmentReference.cs:10-68](), [src/AsmResolver.PE.Relocations/SerializedRelocationList.cs:60-60]().

---

# Page: PE Images

# PE Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/guides/dotnet/index.md](docs/guides/dotnet/index.md)
- [docs/guides/dotnet/unmanaged-method-bodies.md](docs/guides/dotnet/unmanaged-method-bodies.md)
- [docs/guides/faq.md](docs/guides/faq.md)
- [docs/guides/pefile/basics.md](docs/guides/pefile/basics.md)
- [docs/guides/pefile/sections.md](docs/guides/pefile/sections.md)
- [docs/guides/peimage/advanced-pe-reading.md](docs/guides/peimage/advanced-pe-reading.md)
- [docs/guides/peimage/basics.md](docs/guides/peimage/basics.md)
- [docs/guides/peimage/debug.md](docs/guides/peimage/debug.md)
- [docs/guides/peimage/dotnet.md](docs/guides/peimage/dotnet.md)
- [docs/guides/peimage/exceptions.md](docs/guides/peimage/exceptions.md)
- [docs/guides/peimage/exports.md](docs/guides/peimage/exports.md)
- [docs/guides/peimage/imports.md](docs/guides/peimage/imports.md)
- [docs/guides/peimage/index.md](docs/guides/peimage/index.md)
- [docs/guides/peimage/pe-building.md](docs/guides/peimage/pe-building.md)
- [docs/guides/peimage/ready-to-run.md](docs/guides/peimage/ready-to-run.md)
- [docs/my-template/public/main.css](docs/my-template/public/main.css)
- [src/AsmResolver.PE.Win32Resources/IWin32Resource.cs](src/AsmResolver.PE.Win32Resources/IWin32Resource.cs)
- [src/AsmResolver.PE.Win32Resources/Icon/IconEntry.cs](src/AsmResolver.PE.Win32Resources/Icon/IconEntry.cs)
- [src/AsmResolver.PE.Win32Resources/Icon/IconResource.cs](src/AsmResolver.PE.Win32Resources/Icon/IconResource.cs)
- [src/AsmResolver.PE.Win32Resources/Version/FixedVersionInfo.cs](src/AsmResolver.PE.Win32Resources/Version/FixedVersionInfo.cs)
- [src/AsmResolver.PE.Win32Resources/Version/StringFileInfo.cs](src/AsmResolver.PE.Win32Resources/Version/StringFileInfo.cs)
- [src/AsmResolver.PE.Win32Resources/Version/StringTable.cs](src/AsmResolver.PE.Win32Resources/Version/StringTable.cs)
- [src/AsmResolver.PE.Win32Resources/Version/VarFileInfo.cs](src/AsmResolver.PE.Win32Resources/Version/VarFileInfo.cs)
- [src/AsmResolver.PE.Win32Resources/Version/VarTable.cs](src/AsmResolver.PE.Win32Resources/Version/VarTable.cs)
- [src/AsmResolver.PE.Win32Resources/Version/VersionInfoResource.cs](src/AsmResolver.PE.Win32Resources/Version/VersionInfoResource.cs)
- [src/AsmResolver.PE.Win32Resources/Version/VersionTableEntry.cs](src/AsmResolver.PE.Win32Resources/Version/VersionTableEntry.cs)
- [src/AsmResolver.PE.Win32Resources/Version/VersionTableEntryHeader.cs](src/AsmResolver.PE.Win32Resources/Version/VersionTableEntryHeader.cs)
- [src/AsmResolver.PE.Win32Resources/Version/VersionTableValueType.cs](src/AsmResolver.PE.Win32Resources/Version/VersionTableValueType.cs)
- [src/AsmResolver.PE/Builder/ManagedPEFileBuilder.cs](src/AsmResolver.PE/Builder/ManagedPEFileBuilder.cs)
- [src/AsmResolver.PE/Builder/PEFileBuilder.cs](src/AsmResolver.PE/Builder/PEFileBuilder.cs)
- [src/AsmResolver.PE/Builder/TemplatedPEFileBuilder.cs](src/AsmResolver.PE/Builder/TemplatedPEFileBuilder.cs)
- [src/AsmResolver.PE/Builder/TrampolineTableBuffer.cs](src/AsmResolver.PE/Builder/TrampolineTableBuffer.cs)
- [src/AsmResolver.PE/Debug/Builder/DebugDirectoryBuffer.cs](src/AsmResolver.PE/Debug/Builder/DebugDirectoryBuffer.cs)
- [src/AsmResolver.PE/Debug/CustomDebugDataSegment.cs](src/AsmResolver.PE/Debug/CustomDebugDataSegment.cs)
- [src/AsmResolver.PE/Debug/DebugDataEntry.cs](src/AsmResolver.PE/Debug/DebugDataEntry.cs)
- [src/AsmResolver.PE/Debug/DebugDataType.cs](src/AsmResolver.PE/Debug/DebugDataType.cs)
- [src/AsmResolver.PE/Debug/DefaultDebugDataReader.cs](src/AsmResolver.PE/Debug/DefaultDebugDataReader.cs)
- [src/AsmResolver.PE/Debug/EmptyDebugDataSegment.cs](src/AsmResolver.PE/Debug/EmptyDebugDataSegment.cs)
- [src/AsmResolver.PE/Debug/IDebugDataReader.cs](src/AsmResolver.PE/Debug/IDebugDataReader.cs)
- [src/AsmResolver.PE/Debug/IDebugDataSegment.cs](src/AsmResolver.PE/Debug/IDebugDataSegment.cs)
- [src/AsmResolver.PE/Debug/SerializedDebugDataEntry.cs](src/AsmResolver.PE/Debug/SerializedDebugDataEntry.cs)
- [src/AsmResolver.PE/DotNet/ReadyToRun/ImportSection.cs](src/AsmResolver.PE/DotNet/ReadyToRun/ImportSection.cs)
- [src/AsmResolver.PE/DotNet/ReadyToRun/ImportSectionAttributes.cs](src/AsmResolver.PE/DotNet/ReadyToRun/ImportSectionAttributes.cs)
- [src/AsmResolver.PE/DotNet/ReadyToRun/ImportSectionType.cs](src/AsmResolver.PE/DotNet/ReadyToRun/ImportSectionType.cs)
- [src/AsmResolver.PE/DotNet/ReadyToRun/ImportSectionsSection.cs](src/AsmResolver.PE/DotNet/ReadyToRun/ImportSectionsSection.cs)
- [src/AsmResolver.PE/Exceptions/.gitignore](src/AsmResolver.PE/Exceptions/.gitignore)
- [src/AsmResolver.PE/Exports/Builder/ExportAddressTableBuffer.cs](src/AsmResolver.PE/Exports/Builder/ExportAddressTableBuffer.cs)
- [src/AsmResolver.PE/Exports/Builder/ExportDirectoryBuffer.cs](src/AsmResolver.PE/Exports/Builder/ExportDirectoryBuffer.cs)
- [src/AsmResolver.PE/Exports/Builder/NameTableBuffer.cs](src/AsmResolver.PE/Exports/Builder/NameTableBuffer.cs)
- [src/AsmResolver.PE/Exports/Builder/OrdinalNamePointerTableBuffer.cs](src/AsmResolver.PE/Exports/Builder/OrdinalNamePointerTableBuffer.cs)
- [src/AsmResolver.PE/Exports/ExportDirectory.cs](src/AsmResolver.PE/Exports/ExportDirectory.cs)
- [src/AsmResolver.PE/Exports/ExportedSymbol.cs](src/AsmResolver.PE/Exports/ExportedSymbol.cs)
- [src/AsmResolver.PE/Exports/ExportedSymbolCollection.cs](src/AsmResolver.PE/Exports/ExportedSymbolCollection.cs)
- [src/AsmResolver.PE/Exports/SerializedExportDirectory.cs](src/AsmResolver.PE/Exports/SerializedExportDirectory.cs)
- [src/AsmResolver.PE/Imports/Builder/HintNameTableBuffer.cs](src/AsmResolver.PE/Imports/Builder/HintNameTableBuffer.cs)
- [src/AsmResolver.PE/Imports/Builder/ImportAddressDirectoryBuffer.cs](src/AsmResolver.PE/Imports/Builder/ImportAddressDirectoryBuffer.cs)
- [src/AsmResolver.PE/Imports/Builder/ImportDirectoryBuffer.cs](src/AsmResolver.PE/Imports/Builder/ImportDirectoryBuffer.cs)
- [src/AsmResolver.PE/Imports/Builder/ImportDirectoryBufferBase.cs](src/AsmResolver.PE/Imports/Builder/ImportDirectoryBufferBase.cs)
- [src/AsmResolver.PE/Imports/Builder/ThunkTableBuffer.cs](src/AsmResolver.PE/Imports/Builder/ThunkTableBuffer.cs)
- [src/AsmResolver.PE/Imports/ImportedModule.cs](src/AsmResolver.PE/Imports/ImportedModule.cs)
- [src/AsmResolver.PE/Imports/ImportedSymbol.cs](src/AsmResolver.PE/Imports/ImportedSymbol.cs)
- [src/AsmResolver.PE/Imports/SerializedImportedModule.cs](src/AsmResolver.PE/Imports/SerializedImportedModule.cs)
- [src/AsmResolver.PE/Imports/SerializedImportedModuleList.cs](src/AsmResolver.PE/Imports/SerializedImportedModuleList.cs)
- [src/AsmResolver.PE/PEImage.cs](src/AsmResolver.PE/PEImage.cs)
- [src/AsmResolver.PE/Relocations/BaseRelocation.cs](src/AsmResolver.PE/Relocations/BaseRelocation.cs)
- [src/AsmResolver.PE/Relocations/Builder/RelocationBlock.cs](src/AsmResolver.PE/Relocations/Builder/RelocationBlock.cs)
- [src/AsmResolver.PE/Relocations/Builder/RelocationEntry.cs](src/AsmResolver.PE/Relocations/Builder/RelocationEntry.cs)
- [src/AsmResolver.PE/Relocations/Builder/RelocationsDirectoryBuffer.cs](src/AsmResolver.PE/Relocations/Builder/RelocationsDirectoryBuffer.cs)
- [src/AsmResolver.PE/SerializedPEImage.cs](src/AsmResolver.PE/SerializedPEImage.cs)
- [src/AsmResolver.PE/Tls/SerializedTlsDirectory.cs](src/AsmResolver.PE/Tls/SerializedTlsDirectory.cs)
- [src/AsmResolver.PE/Tls/TlsDirectory.cs](src/AsmResolver.PE/Tls/TlsDirectory.cs)
- [src/AsmResolver.PE/Win32Resources/IResourceEntry.cs](src/AsmResolver.PE/Win32Resources/IResourceEntry.cs)
- [src/AsmResolver.PE/Win32Resources/ResourceData.cs](src/AsmResolver.PE/Win32Resources/ResourceData.cs)
- [src/AsmResolver.PE/Win32Resources/ResourceDirectory.cs](src/AsmResolver.PE/Win32Resources/ResourceDirectory.cs)
- [src/AsmResolver.PE/Win32Resources/ResourceDirectoryEntry.cs](src/AsmResolver.PE/Win32Resources/ResourceDirectoryEntry.cs)
- [src/AsmResolver.PE/Win32Resources/ResourceType.cs](src/AsmResolver.PE/Win32Resources/ResourceType.cs)
- [src/AsmResolver.PE/Win32Resources/SerializedResourceData.cs](src/AsmResolver.PE/Win32Resources/SerializedResourceData.cs)
- [src/AsmResolver.PE/Win32Resources/SerializedResourceDirectory.cs](src/AsmResolver.PE/Win32Resources/SerializedResourceDirectory.cs)
- [src/AsmResolver/EmptyErrorListener.cs](src/AsmResolver/EmptyErrorListener.cs)
- [src/AsmResolver/IErrorListener.cs](src/AsmResolver/IErrorListener.cs)
- [src/AsmResolver/RelativeReference.cs](src/AsmResolver/RelativeReference.cs)
- [src/AsmResolver/ThrowErrorListener.cs](src/AsmResolver/ThrowErrorListener.cs)
- [test/AsmResolver.PE.Tests/Builder/TemplatedPEFileBuilderTest.cs](test/AsmResolver.PE.Tests/Builder/TemplatedPEFileBuilderTest.cs)
- [test/AsmResolver.PE.Tests/Debug/DebugDataEntryTest.cs](test/AsmResolver.PE.Tests/Debug/DebugDataEntryTest.cs)
- [test/AsmResolver.PE.Tests/Exports/ExportDirectoryTest.cs](test/AsmResolver.PE.Tests/Exports/ExportDirectoryTest.cs)
- [test/AsmResolver.PE.Tests/Imports/ModuleImportTest.cs](test/AsmResolver.PE.Tests/Imports/ModuleImportTest.cs)
- [test/AsmResolver.PE.Tests/Resources/HelloWorld.upx.exe](test/AsmResolver.PE.Tests/Resources/HelloWorld.upx.exe)
- [test/AsmResolver.PE.Tests/Resources/TlsTest.x64.exe](test/AsmResolver.PE.Tests/Resources/TlsTest.x64.exe)
- [test/AsmResolver.PE.Tests/Resources/TlsTest.x86.exe](test/AsmResolver.PE.Tests/Resources/TlsTest.x86.exe)
- [test/AsmResolver.PE.Tests/Tls/TlsDirectoryTest.cs](test/AsmResolver.PE.Tests/Tls/TlsDirectoryTest.cs)
- [test/AsmResolver.PE.Tests/Win32Resources/ResourceDataTest.cs](test/AsmResolver.PE.Tests/Win32Resources/ResourceDataTest.cs)
- [test/AsmResolver.PE.Tests/Win32Resources/ResourceDirectoryTest.cs](test/AsmResolver.PE.Tests/Win32Resources/ResourceDirectoryTest.cs)
- [test/AsmResolver.PE.Win32Resources.Tests/Icon/IconResourceTest.cs](test/AsmResolver.PE.Win32Resources.Tests/Icon/IconResourceTest.cs)
- [test/AsmResolver.PE.Win32Resources.Tests/Version/VersionInfoResourceTest.cs](test/AsmResolver.PE.Win32Resources.Tests/Version/VersionInfoResourceTest.cs)
- [test/AsmResolver.Tests/Runners/CorePERunner.cs](test/AsmResolver.Tests/Runners/CorePERunner.cs)
- [test/AsmResolver.Tests/Runners/FrameworkPERunner.cs](test/AsmResolver.Tests/Runners/FrameworkPERunner.cs)
- [test/AsmResolver.Tests/Runners/NativePERunner.cs](test/AsmResolver.Tests/Runners/NativePERunner.cs)
- [test/AsmResolver.Tests/Runners/PERunner.cs](test/AsmResolver.Tests/Runners/PERunner.cs)
- [test/AsmResolver.Tests/Runners/RunnerException.cs](test/AsmResolver.Tests/Runners/RunnerException.cs)
- [test/TestBinaries/Native/CallManagedExport/.gitignore](test/TestBinaries/Native/CallManagedExport/.gitignore)
- [test/TestBinaries/Native/TlsTest/TlsTest.cpp](test/TestBinaries/Native/TlsTest/TlsTest.cpp)

</details>



## Purpose and Scope

This document explains the `PEImage` abstraction layer in AsmResolver. While the `PEFile` layer (see [PE File Structure](#3.1)) provides a literal, structural view of a Portable Executable, `PEImage` provides a semantic, object-oriented model. It automatically parses and exposes data directories—such as imports, exports, resources, and debug information—as mutable high-level collections and objects.

## PE Image in the Architecture

The `PEImage` class acts as the intermediary between raw binary structures and high-level models like .NET modules.

Title: PE Data Flow Hierarchy
```mermaid
graph TD
    subgraph "Physical Layer"
        A["Binary Data / Disk File"] 
    end

    subgraph "Low-Level File Layer"
        B["PEFile (AsmResolver.PE.File)"]
        B1["PESection"]
        B2["DataDirectory"]
    end

    subgraph "Semantic Image Layer"
        C["PEImage (AsmResolver.PE)"]
        C1["ImportedModule"]
        C2["ExportDirectory"]
        C3["ResourceDirectory"]
    end

    subgraph "Managed Layer"
        D["ModuleDefinition (AsmResolver.DotNet)"]
    end

    A --> B
    B --> C
    C --> D
    
    C -- "IPEFileBuilder" --> B
    B -- "BinaryStreamWriter" --> A
```
Sources: [src/AsmResolver.PE/PEImage.cs:23-24](), [src/AsmResolver.PE/SerializedPEImage.cs:19-20]()

## Creating PE Images

The `PEImage` class provides several static factory methods to load images from various sources. Most of these internally leverage `PEFile` before wrapping it in a `SerializedPEImage`.

### Loading Existing Images
*   **FromFile**: Opens a PE from a file path [src/AsmResolver.PE/PEImage.cs:37-44]().
*   **FromBytes**: Interprets a byte array as a PE [src/AsmResolver.PE/PEImage.cs:53-59]().
*   **FromStream**: Reads from a `System.IO.Stream` [src/AsmResolver.PE/PEImage.cs:68-74]().
*   **FromModuleBaseAddress**: Reads a PE already mapped into the current process memory (e.g., via `GetModuleHandle`) [src/AsmResolver.PE/PEImage.cs:84-93]().
*   **FromDataSource**: Reads from an abstract `IDataSource` [src/AsmResolver.PE/PEImage.cs:103-112]().

### Constructing New Images
A new, empty `PEImage` can be instantiated directly. You must manually populate headers like `MachineType` and `Characteristics` before building [src/AsmResolver.PE/PEImage.cs:180-188]().

Sources: [src/AsmResolver.PE/PEImage.cs:31-155]()

## Implementation: SerializedPEImage

When an image is loaded from an existing file, AsmResolver uses `SerializedPEImage`. This subclass maintains a `PEReaderContext` [src/AsmResolver.PE/SerializedPEImage.cs:50-53]() and overrides property accessors to lazily parse data directories only when accessed.

Title: Lazy Data Directory Resolution
```mermaid
sequenceDiagram
    participant User as "Developer Code"
    participant Image as "SerializedPEImage"
    participant Header as "OptionalHeader"
    participant Reader as "DataDirectoryReader"

    User->>Image: get_Imports()
    Image->>Header: GetDataDirectory(ImportDirectory)
    Header-->>Image: Directory info (RVA/Size)
    Image->>Reader: TryCreateDataDirectoryReader()
    Reader-->>Image: BinaryStreamReader
    Image->>Image: Construct SerializedImportedModuleList
    Image-->>User: IList<ImportedModule>
```
Sources: [src/AsmResolver.PE/SerializedPEImage.cs:56-62](), [src/AsmResolver.PE/SerializedPEImage.cs:109-116]()

## Core Data Directories

`PEImage` provides semantic access to the most common PE data directories.

| Property | Description | Implementation Class |
| :--- | :--- | :--- |
| `Imports` | Modules and symbols imported by the PE. | `ImportedModule` [src/AsmResolver.PE/Imports/ImportedModule.cs:12]() |
| `Exports` | Symbols exported by the PE for use by others. | `ExportDirectory` [src/AsmResolver.PE/Exports/ExportDirectory.cs:12]() |
| `Resources` | The Win32 resource tree (Icons, Version Info, etc). | `ResourceDirectory` [src/AsmResolver.PE/Win32Resources/ResourceDirectory.cs:12]() |
| `Relocations` | Base relocations for rebasing the image. | `BaseRelocation` [src/AsmResolver.PE/Relocations/BaseRelocation.cs:11]() |
| `Exceptions` | Architecture-specific exception handling tables. | `IExceptionDirectory` [src/AsmResolver.PE/Exceptions/IExceptionDirectory.cs:9]() |
| `DebugData` | Entries pointing to PDBs or other debug info. | `DebugDataEntry` [src/AsmResolver.PE/Debug/DebugDataEntry.cs:11]() |
| `DotNetDirectory` | Entry point for the CLR header and metadata. | `DotNetDirectory` [src/AsmResolver.PE/DotNet/DotNetDirectory.cs:11]() |
| `TlsDirectory` | Thread-Local Storage initialization data. | `TlsDirectory` [src/AsmResolver.PE/Tls/TlsDirectory.cs:12]() |

### Imports and Symbols
Imports are organized by module. Each `ImportedModule` contains a list of `ImportedSymbol` objects, which can be imported by name or by ordinal [src/AsmResolver.PE/Imports/SerializedImportedModule.cs:92-110](). The IAT (Import Address Table) references are automatically resolved to `ISegmentReference` objects [src/AsmResolver.PE/Imports/SerializedImportedModule.cs:112]().

### Win32 Resources
Resources are represented as a tree of `ResourceDirectory` and `ResourceData` nodes. `SerializedResourceDirectory` includes a `MaxDepth` constant (default 10) to prevent infinite recursion in malformed files [src/AsmResolver.PE/Win32Resources/SerializedResourceDirectory.cs:23](). High-level wrappers like `VersionInfoResource` allow parsing specific resource types [src/AsmResolver.PE.Win32Resources/Version/VersionInfoResource.cs:11]().

Sources: [src/AsmResolver.PE/PEImage.cs:211-396](), [src/AsmResolver.PE/SerializedPEImage.cs:56-145]()

## Building PE Files from Images

The transition from the semantic `PEImage` back to a physical `PEFile` is handled by an implementation of `IPEFileBuilder`. 

Title: Image to File Construction
```mermaid
classDiagram
    class PEImage {
        +ToPEFile(IPEFileBuilder builder)
    }
    class IPEFileBuilder {
        <<interface>>
        +CreateFile(PEImage image) PEFile
    }
    class ManagedPEFileBuilder {
        +CreateFile(PEImage image) PEFile
    }
    class UnmanagedPEFileBuilder {
        +CreateFile(PEImage image) PEFile
    }

    PEImage ..> IPEFileBuilder : Uses
    IPEFileBuilder <|-- ManagedPEFileBuilder
    IPEFileBuilder <|-- UnmanagedPEFileBuilder
```

### ManagedPEFileBuilder
Optimized for .NET assemblies. It typically consolidates metadata, method bodies, and the .NET directory into a single `.text` section [src/AsmResolver.PE/Builder/ManagedPEFileBuilder.cs:43-60]().

### UnmanagedPEFileBuilder
Used for native or mixed-mode PEs where the original section layout must be preserved. It supports "Trampolining" to redirect existing calls to new locations without breaking hardcoded offsets in the original binary [src/AsmResolver.PE/Builder/TrampolineTableBuffer.cs:17-30]().

Sources: [src/AsmResolver.PE/PEImage.cs:398-403](), [src/AsmResolver.PE/Builder/PEFileBuilder.cs:24-39]()

## Error Handling
During the parsing of a `SerializedPEImage`, errors (such as invalid RVAs or truncated directories) are reported through the `IErrorListener` interface [src/AsmResolver/IErrorListener.cs:8](). The `PEReaderContext` captures these issues, allowing the library to continue parsing as much as possible rather than throwing an immediate exception [src/AsmResolver.PE/SerializedPEImage.cs:29]().

Sources: [src/AsmResolver/IErrorListener.cs:25-93](), [src/AsmResolver.PE/SerializedPEImage.cs:78-81]()

---

# Page: Metadata Tables

# Metadata Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [src/AsmResolver.DotNet/IMetadataMember.cs](src/AsmResolver.DotNet/IMetadataMember.cs)
- [src/AsmResolver.DotNet/TokenAllocator.cs](src/AsmResolver.DotNet/TokenAllocator.cs)
- [src/AsmResolver.PE/DotNet/DotNetDirectory.cs](src/AsmResolver.PE/DotNet/DotNetDirectory.cs)
- [src/AsmResolver.PE/DotNet/DotNetDirectoryFlags.cs](src/AsmResolver.PE/DotNet/DotNetDirectoryFlags.cs)
- [src/AsmResolver.PE/DotNet/Metadata/BlobStream.cs](src/AsmResolver.PE/DotNet/Metadata/BlobStream.cs)
- [src/AsmResolver.PE/DotNet/Metadata/CustomMetadataStream.cs](src/AsmResolver.PE/DotNet/Metadata/CustomMetadataStream.cs)
- [src/AsmResolver.PE/DotNet/Metadata/DefaultMetadataStreamReader.cs](src/AsmResolver.PE/DotNet/Metadata/DefaultMetadataStreamReader.cs)
- [src/AsmResolver.PE/DotNet/Metadata/GuidStream.cs](src/AsmResolver.PE/DotNet/Metadata/GuidStream.cs)
- [src/AsmResolver.PE/DotNet/Metadata/IMetadataStream.cs](src/AsmResolver.PE/DotNet/Metadata/IMetadataStream.cs)
- [src/AsmResolver.PE/DotNet/Metadata/IMetadataStreamReader.cs](src/AsmResolver.PE/DotNet/Metadata/IMetadataStreamReader.cs)
- [src/AsmResolver.PE/DotNet/Metadata/MetadataSignature.cs](src/AsmResolver.PE/DotNet/Metadata/MetadataSignature.cs)
- [src/AsmResolver.PE/DotNet/Metadata/MetadataStreamHeader.cs](src/AsmResolver.PE/DotNet/Metadata/MetadataStreamHeader.cs)
- [src/AsmResolver.PE/DotNet/Metadata/MetadataStreamList.cs](src/AsmResolver.PE/DotNet/Metadata/MetadataStreamList.cs)
- [src/AsmResolver.PE/DotNet/Metadata/MetadataStreamReaderFlags.cs](src/AsmResolver.PE/DotNet/Metadata/MetadataStreamReaderFlags.cs)
- [src/AsmResolver.PE/DotNet/Metadata/SerializedBlobStream.cs](src/AsmResolver.PE/DotNet/Metadata/SerializedBlobStream.cs)
- [src/AsmResolver.PE/DotNet/Metadata/SerializedGuidStream.cs](src/AsmResolver.PE/DotNet/Metadata/SerializedGuidStream.cs)
- [src/AsmResolver.PE/DotNet/Metadata/SerializedStringsStream.cs](src/AsmResolver.PE/DotNet/Metadata/SerializedStringsStream.cs)
- [src/AsmResolver.PE/DotNet/Metadata/SerializedUserStringsStream.cs](src/AsmResolver.PE/DotNet/Metadata/SerializedUserStringsStream.cs)
- [src/AsmResolver.PE/DotNet/Metadata/StringsStream.cs](src/AsmResolver.PE/DotNet/Metadata/StringsStream.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/CodedIndex.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/CodedIndex.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/ColumnLayout.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/ColumnLayout.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/ColumnType.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/ColumnType.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/IMetadataTable.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/IMetadataTable.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/IndexEncoder.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/IndexEncoder.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/MetadataRange.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/MetadataRange.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/MetadataTable.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/MetadataTable.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/MetadataToken.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/MetadataToken.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/SerializedMetadataTable.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/SerializedMetadataTable.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/TableIndex.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/TableIndex.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/TableIndexExtensions.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/TableIndexExtensions.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/TableLayout.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/TableLayout.cs)
- [src/AsmResolver.PE/DotNet/Metadata/UserStringsStream.cs](src/AsmResolver.PE/DotNet/Metadata/UserStringsStream.cs)
- [src/AsmResolver.PE/DotNet/SerializedDotNetDirectory.cs](src/AsmResolver.PE/DotNet/SerializedDotNetDirectory.cs)
- [test/AsmResolver.DotNet.Tests/Resources/HelloWorld.exe](test/AsmResolver.DotNet.Tests/Resources/HelloWorld.exe)
- [test/AsmResolver.PE.Tests/DotNet/Metadata/BlobStreamTest.cs](test/AsmResolver.PE.Tests/DotNet/Metadata/BlobStreamTest.cs)
- [test/AsmResolver.PE.Tests/DotNet/Metadata/GuidStreamTest.cs](test/AsmResolver.PE.Tests/DotNet/Metadata/GuidStreamTest.cs)
- [test/AsmResolver.PE.Tests/DotNet/Metadata/StringStreamTest.cs](test/AsmResolver.PE.Tests/DotNet/Metadata/StringStreamTest.cs)
- [test/AsmResolver.PE.Tests/DotNet/Metadata/Tables/MetadataRangeTest.cs](test/AsmResolver.PE.Tests/DotNet/Metadata/Tables/MetadataRangeTest.cs)
- [test/AsmResolver.PE.Tests/DotNet/Metadata/UserStringsStreamTest.cs](test/AsmResolver.PE.Tests/DotNet/Metadata/UserStringsStreamTest.cs)
- [test/AsmResolver.PE.Tests/DotNet/Resources/DotNetResourcesDirectoryTest.cs](test/AsmResolver.PE.Tests/DotNet/Resources/DotNetResourcesDirectoryTest.cs)
- [test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Resources/Resources.cs](test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Resources/Resources.cs)

</details>



## Purpose and Scope

This document describes the low-level .NET metadata table system in AsmResolver. It explains the structure of the `TablesStream`, the implementation of `MetadataTable<TRow>`, and how these components interact with heap streams, coded indices, and metadata tokens at the PE layer. This layer provides direct, row-based access to the structured data defined in the ECMA-335 standard.

For higher-level abstractions like types and methods, see [Working with .NET Assemblies](4).

## Metadata Tables Overview

Metadata tables in .NET are organized collections of structured data that define all elements of an assembly. These tables are contained within the metadata directory of a PE file, specifically in the tables stream (commonly named `#~` or `#-`).

The following diagram illustrates the relationship between the PE file structure and the metadata table system:

**Metadata Hierarchy: From PE to Tables**
```mermaid
flowchart TD
    subgraph "Code Entity Space (AsmResolver.PE)"
        PE["PEFile / PEImage"]
        DND["SerializedDotNetDirectory"]
        MDD["MetadataDirectory"]
        TS["SerializedTableStream (#~)"]
        TBL["MetadataTable&lt;TRow&gt;"]
    end

    PE -- "GetDotNetDirectory()" --> DND
    DND -- "GetMetadata()" --> MDD
    MDD -- "GetStream&lt;TablesStream&gt;()" --> TS
    TS -- "GetTable(TableIndex)" --> TBL
    
    subgraph "Logical Metadata Tables"
        T0["Module (0x00)"]
        T1["TypeRef (0x01)"]
        T2["TypeDef (0x02)"]
        T3["Field (0x04)"]
        TN["..."]
    end

    TBL --> T0
    TBL --> T1
    TBL --> T2
    TBL --> T3
    TBL --> TN
```
Sources: [src/AsmResolver.PE/DotNet/SerializedDotNetDirectory.cs:58-70](), [src/AsmResolver.PE/DotNet/Metadata/DefaultMetadataStreamReader.cs:32-39](), [src/AsmResolver.PE/DotNet/Metadata/Tables/TableIndex.cs:9-56]()

## Table Structure and Implementation

Each metadata table has a specific structure defined by its `TableLayout`, which describes the columns. The `MetadataTable<TRow>` class provides the base implementation, while `SerializedMetadataTable<TRow>` handles lazy-loading from a physical PE file.

**Class Relationship: Metadata Table Infrastructure**
```mermaid
classDiagram
    class IMetadataTable {
        <<interface>>
        +TableLayout Layout
        +bool IsSorted
        +GetByRid(uint rid) IMetadataRow
        +TryGetCell(uint rid, int column, out uint value) bool
    }
    
    class MetadataTable~TRow~ {
        +TableIndex TableIndex
        +RefList~TRow~ Rows
        +int Count
        +GetRowRef(uint rid) TRow&
    }
    
    class SerializedMetadataTable~TRow~ {
        -BinaryStreamReader _reader
        -ReadRowDelegate _readRow
        +GetRows() RefList~TRow~
    }
    
    IMetadataTable <|-- MetadataTable~TRow~
    MetadataTable~TRow~ <|-- SerializedMetadataTable~TRow~
    MetadataTable~TRow~ ..> TableLayout : uses
```
Sources: [src/AsmResolver.PE/DotNet/Metadata/Tables/IMetadataTable.cs:9-117](), [src/AsmResolver.PE/DotNet/Metadata/Tables/MetadataTable.cs:14-183](), [src/AsmResolver.PE/DotNet/Metadata/Tables/SerializedMetadataTable.cs:11-60]()

### Table Layout and Columns
A `TableLayout` consists of multiple `ColumnLayout` objects. The `ColumnType` determines how the data in a cell is interpreted:
*   **Constant**: Primitive types like `Byte`, `UInt16`, or `UInt32` [src/AsmResolver.PE/DotNet/Metadata/Tables/ColumnType.cs:90-92]().
*   **Heap Index**: Offsets into the `#Strings`, `#Blob`, or `#Guid` streams [src/AsmResolver.PE/DotNet/Metadata/Tables/ColumnType.cs:85-87]().
*   **Table Reference**: A simple Row ID (RID) pointing to another table [src/AsmResolver.PE/DotNet/Metadata/Tables/ColumnType.cs:12-56]().
*   **Coded Index**: A bit-packed value pointing to one of several possible tables [src/AsmResolver.PE/DotNet/Metadata/Tables/ColumnType.cs:69-83]().

## Metadata Tokens and Coded Indices

### Metadata Tokens
A `MetadataToken` is a 32-bit handle where the top 8 bits represent the `TableIndex` and the bottom 24 bits represent the Row ID (RID) [src/AsmResolver.PE/DotNet/Metadata/Tables/MetadataToken.cs](). RIDs are 1-based; a RID of 0 typically represents a null reference.

### Coded Indices
Coded indices are used when a column can refer to multiple tables (e.g., `TypeDefOrRef`). The `IndexEncoder` class handles the bit-shifting logic required to convert between a raw `uint` and a `MetadataToken`.

**Encoding Logic: IndexEncoder**
```mermaid
flowchart LR
    Token["MetadataToken\n(Table + RID)"] -- "EncodeToken()" --> Raw["Raw uint\n(Coded Index)"]
    Raw -- "DecodeIndex()" --> Token
    
    subgraph "Encoding Details"
        direction TB
        L["Log2(TableCount) bits for Table Tag"]
        R["Remaining bits for RID"]
    end
    Raw -.-> L
    Raw -.-> R
```
Sources: [src/AsmResolver.PE/DotNet/Metadata/Tables/IndexEncoder.cs:60-89](), [src/AsmResolver.PE/DotNet/Metadata/Tables/CodedIndex.cs]()

## Data Flow: Reading and Allocation

### Reading Metadata
When a PE file is loaded, the `MetadataStreamList` populates the available streams. The `DefaultMetadataStreamReader` identifies the `#~` stream and instantiates a `SerializedTableStream` [src/AsmResolver.PE/DotNet/Metadata/DefaultMetadataStreamReader.cs:32-39](). Individual tables are then lazily read via `SerializedMetadataTable<TRow>.GetRows()` when first accessed [src/AsmResolver.PE/DotNet/Metadata/Tables/SerializedMetadataTable.cs:87-96]().

### Token Allocation
When adding new members to a module, AsmResolver must assign unique tokens. The `TokenAllocator` manages "buckets" for each table to track the next available RID.

**Token Allocation Workflow**
```mermaid
sequenceDiagram
    participant Mod as ModuleDefinition
    participant Alloc as TokenAllocator
    participant Buck as TokenBucket
    participant Mem as MetadataMember

    Mod->>Alloc: AssignNextAvailableToken(member)
    Alloc->>Buck: GetNextAvailableToken(TableIndex)
    Buck-->>Alloc: MetadataToken (RID = Count + 1)
    Alloc->>Mem: Set MetadataToken
    Alloc->>Buck: Add to AssignedMembers
```
Sources: [src/AsmResolver.DotNet/TokenAllocator.cs:76-87](), [src/AsmResolver.DotNet/TokenAllocator.cs:114-116]()

## Working with Tables at the PE Layer

### Accessing Rows and Cells
The `IMetadataTable` interface provides low-level methods to interact with raw table data:
*   `GetByRid(uint rid)`: Returns a row by its 1-based index [src/AsmResolver.PE/DotNet/Metadata/Tables/IMetadataTable.cs:44]().
*   `TryGetCell(uint rid, int column, out uint value)`: Extracts the raw integer value of a specific cell [src/AsmResolver.PE/DotNet/Metadata/Tables/IMetadataTable.cs:53]().
*   `TryGetRidByKey(int keyColumnIndex, uint key, out uint rid)`: Performs a search (binary search if `IsSorted` is true) to find a row by a specific column value [src/AsmResolver.PE/DotNet/Metadata/Tables/IMetadataTable.cs:75]().

### Metadata Heaps
Tables often contain indices into heaps rather than raw data. AsmResolver provides specialized stream classes for these:
*   `StringsStream`: Null-terminated UTF-8 strings (`#Strings`) [src/AsmResolver.PE/DotNet/Metadata/StringsStream.cs]().
*   `BlobStream`: Length-prefixed binary data (`#Blob`) [src/AsmResolver.PE/DotNet/Metadata/BlobStream.cs]().
*   `GuidStream`: 128-bit identifiers (`#Guid`) [src/AsmResolver.PE/DotNet/Metadata/GuidStream.cs]().
*   `UserStringsStream`: UTF-16 strings used in CIL `ldstr` instructions (`#US`) [src/AsmResolver.PE/DotNet/Metadata/UserStringsStream.cs]().

Sources: [src/AsmResolver.PE/DotNet/Metadata/DefaultMetadataStreamReader.cs:40-47]()

---

# Page: Working with .NET Assemblies

# Working with .NET Assemblies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AsmResolver.DotNet/AssemblyDefinition.cs](src/AsmResolver.DotNet/AssemblyDefinition.cs)
- [src/AsmResolver.DotNet/AssemblyDescriptor.cs](src/AsmResolver.DotNet/AssemblyDescriptor.cs)
- [src/AsmResolver.DotNet/AssemblyReference.cs](src/AsmResolver.DotNet/AssemblyReference.cs)
- [src/AsmResolver.DotNet/AssemblyResolverBase.cs](src/AsmResolver.DotNet/AssemblyResolverBase.cs)
- [src/AsmResolver.DotNet/Bundles/BundleAssemblyResolver.cs](src/AsmResolver.DotNet/Bundles/BundleAssemblyResolver.cs)
- [src/AsmResolver.DotNet/DotNetCoreAssemblyResolver.cs](src/AsmResolver.DotNet/DotNetCoreAssemblyResolver.cs)
- [src/AsmResolver.DotNet/DotNetCorePathProvider.cs](src/AsmResolver.DotNet/DotNetCorePathProvider.cs)
- [src/AsmResolver.DotNet/IAssemblyResolver.cs](src/AsmResolver.DotNet/IAssemblyResolver.cs)
- [src/AsmResolver.DotNet/ModuleDefinition.cs](src/AsmResolver.DotNet/ModuleDefinition.cs)
- [src/AsmResolver.DotNet/MonoPathProvider.cs](src/AsmResolver.DotNet/MonoPathProvider.cs)
- [src/AsmResolver.DotNet/NativeMethods.cs](src/AsmResolver.DotNet/NativeMethods.cs)
- [src/AsmResolver.DotNet/ReflectionAssemblyDescriptor.cs](src/AsmResolver.DotNet/ReflectionAssemblyDescriptor.cs)
- [src/AsmResolver.DotNet/RuntimeContext.cs](src/AsmResolver.DotNet/RuntimeContext.cs)
- [src/AsmResolver.DotNet/Serialized/CachedSerializedMemberFactory.cs](src/AsmResolver.DotNet/Serialized/CachedSerializedMemberFactory.cs)
- [src/AsmResolver.DotNet/Serialized/INetModuleResolver.cs](src/AsmResolver.DotNet/Serialized/INetModuleResolver.cs)
- [src/AsmResolver.DotNet/Serialized/ModuleReaderParameters.cs](src/AsmResolver.DotNet/Serialized/ModuleReaderParameters.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedAssemblyDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedAssemblyDefinition.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedMethodDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedMethodDefinition.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.Metadata.cs](src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.Metadata.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedTypeDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedTypeDefinition.cs)
- [test/AsmResolver.Benchmarks/TypeResolutionBenchmark.cs](test/AsmResolver.Benchmarks/TypeResolutionBenchmark.cs)
- [test/AsmResolver.DotNet.Tests/AssemblyDefinitionTest.cs](test/AsmResolver.DotNet.Tests/AssemblyDefinitionTest.cs)
- [test/AsmResolver.DotNet.Tests/AssemblyReferenceTest.cs](test/AsmResolver.DotNet.Tests/AssemblyReferenceTest.cs)
- [test/AsmResolver.DotNet.Tests/AssemblyResolverTest.cs](test/AsmResolver.DotNet.Tests/AssemblyResolverTest.cs)
- [test/AsmResolver.DotNet.Tests/ModuleDefinitionTest.cs](test/AsmResolver.DotNet.Tests/ModuleDefinitionTest.cs)
- [test/AsmResolver.DotNet.Tests/Resources/Manifest.exe](test/AsmResolver.DotNet.Tests/Resources/Manifest.exe)
- [test/AsmResolver.DotNet.Tests/Resources/MyModel.netmodule](test/AsmResolver.DotNet.Tests/Resources/MyModel.netmodule)
- [test/AsmResolver.DotNet.Tests/RuntimeContextTest.cs](test/AsmResolver.DotNet.Tests/RuntimeContextTest.cs)
- [test/AsmResolver.DotNet.Tests/TypeDefinitionTest.cs](test/AsmResolver.DotNet.Tests/TypeDefinitionTest.cs)

</details>



This page provides a high-level overview of working with .NET assemblies and modules at the `AsmResolver.DotNet` layer. It covers the object model, loading mechanisms, and basic navigation of metadata members.

For information about working with the underlying PE file format (headers, sections, and raw data), see [Working with PE Files](#3).

## Assembly Structure in AsmResolver

.NET assemblies in AsmResolver are represented by a hierarchical object model that mirrors the structure of .NET metadata. The root of this model is typically an `AssemblyDefinition` or `ModuleDefinition`.

Title: .NET Metadata Object Hierarchy
```mermaid
classDiagram
    AssemblyDefinition *-- "1..*" ModuleDefinition : contains
    ModuleDefinition *-- "many" TypeDefinition : defines
    ModuleDefinition *-- "many" AssemblyReference : references
    TypeDefinition *-- "many" MethodDefinition : contains
    TypeDefinition *-- "many" FieldDefinition : contains
    TypeDefinition *-- "many" PropertyDefinition : contains
    TypeDefinition *-- "many" EventDefinition : contains
    TypeDefinition *-- "many" TypeDefinition : contains nested types
    
    class AssemblyDefinition["AssemblyDefinition"] {
        +string Name
        +Version Version
        +ModuleDefinition ManifestModule
        +IList~ModuleDefinition~ Modules
        +Write(string path)
    }
    
    class ModuleDefinition["ModuleDefinition"] {
        +string Name
        +Guid Mvid
        +IList~TypeDefinition~ TopLevelTypes
        +IList~AssemblyReference~ AssemblyReferences
        +LookupMember(MetadataToken token)
    }
    
    class TypeDefinition["TypeDefinition"] {
        +string Name
        +string Namespace
        +string FullName
        +IList~MethodDefinition~ Methods
        +IList~FieldDefinition~ Fields
    }
    
    class MethodDefinition["MethodDefinition"] {
        +string Name
        +MethodSignature Signature
        +MethodBody MethodBody
    }
```
Sources: [src/AsmResolver.DotNet/AssemblyDefinition.cs:20-26](), [src/AsmResolver.DotNet/ModuleDefinition.cs:28-46](), [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:78-89]()

## Loading Assemblies and Modules

AsmResolver provides several entry points for reading .NET binaries. The library supports loading from files, streams, byte arrays, or existing `PEImage` objects.

Title: Loading Entry Points
```mermaid
flowchart LR
    File["File Path"] -->|FromFile| ModDef["ModuleDefinition"]
    Bytes["byte[]"] -->|FromBytes| ModDef
    Stream["Stream"] -->|FromStream| ModDef
    PEImg["PEImage"] -->|FromImage| ModDef
    
    ModDef -->|Assembly| AsmDef["AssemblyDefinition"]
    
    subgraph "Code Entities"
    ModDef
    AsmDef
    end
```

### Module and Assembly Loading
While `AssemblyDefinition` represents the logical assembly, most metadata is contained within `ModuleDefinition`. In most single-module assemblies, these are often accessed interchangeably.

*   **AssemblyDefinition**: Use this when you need to manage assembly-level metadata like versions, public keys, or multi-module manifests. [src/AsmResolver.DotNet/AssemblyDefinition.cs:40-141]()
*   **ModuleDefinition**: Use this for inspecting types, methods, and CIL code. [src/AsmResolver.DotNet/ModuleDefinition.cs:59-158]()

For detailed information on loading, saving, and the `RuntimeContext`, see [Modules and Assemblies](#4.1).

## Navigating Metadata

Once a module is loaded, you can access its contents through various collections. AsmResolver uses lazy loading, meaning metadata is only read from the underlying binary when first accessed.

### Types and Members
The `ModuleDefinition.TopLevelTypes` collection contains all types defined at the root of the module. Each `TypeDefinition` then contains collections for its members.

*   **Types**: Accessible via `TopLevelTypes` and `NestedTypes`. [src/AsmResolver.DotNet/ModuleDefinition.cs:35-35]()
*   **Methods**: Accessible via `TypeDefinition.Methods`. [src/AsmResolver.DotNet/Serialized/SerializedTypeDefinition.cs:133-134]()
*   **Fields**: Accessible via `TypeDefinition.Fields`. [src/AsmResolver.DotNet/Serialized/SerializedTypeDefinition.cs:129-130]()

For details on member ownership, accessibility, and lazy loading, see [Types and Members](#4.2).

### Method Bodies and CIL
Methods that are not abstract or P/Invoke usually contain a `MethodBody`. In .NET, this is typically a `CilMethodBody` containing instructions, local variables, and exception handlers.

For details on reading and writing CIL, see [CIL Method Bodies](#4.3).

## Resolution and References

Modules rarely exist in isolation. They refer to other types and methods via references.

*   **AssemblyReference**: A reference to an external assembly (e.g., `mscorlib`). [src/AsmResolver.DotNet/AssemblyReference.cs:10-15]()
*   **TypeReference**: A reference to a type defined in another module or assembly.
*   **MemberReference**: A reference to a field or method in another type. [src/AsmResolver.DotNet/Serialized/SerializedMethodDefinition.cs:110-116]()

### Assembly Resolution
AsmResolver includes a powerful resolution system to locate the physical files for these references. The `IAssemblyResolver` interface (and implementations like `DotNetCoreAssemblyResolver` or `DotNetFxAssemblyResolver`) handles probing directories and GACs. [src/AsmResolver.DotNet/AssemblyResolverBase.cs:13-14](), [src/AsmResolver.DotNet/RuntimeContext.cs:47-53]()

For more information on signatures and type names, see [Type Names and References](#4.5).

## Custom Attributes
Most metadata members in AsmResolver implement `IHasCustomAttribute`, allowing them to hold `CustomAttribute` objects. These attributes provide declarative information used by the runtime or compilers. [src/AsmResolver.DotNet/ModuleDefinition.cs:31-31](), [src/AsmResolver.DotNet/Serialized/SerializedMethodDefinition.cs:36-38]()

For details on reading and constructing attributes, see [Custom Attributes](#4.4).

Sources:
- [src/AsmResolver.DotNet/AssemblyDefinition.cs:20-141]()
- [src/AsmResolver.DotNet/ModuleDefinition.cs:28-158]()
- [src/AsmResolver.DotNet/AssemblyReference.cs:10-173]()
- [src/AsmResolver.DotNet/AssemblyResolverBase.cs:13-115]()
- [src/AsmResolver.DotNet/RuntimeContext.cs:21-138]()
- [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:20-89]()
- [src/AsmResolver.DotNet/Serialized/SerializedTypeDefinition.cs:13-134]()
- [src/AsmResolver.DotNet/Serialized/SerializedMethodDefinition.cs:14-116]()

---

# Page: Modules and Assemblies

# Modules and Assemblies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AsmResolver.DotNet/AssemblyDefinition.cs](src/AsmResolver.DotNet/AssemblyDefinition.cs)
- [src/AsmResolver.DotNet/AssemblyDescriptor.cs](src/AsmResolver.DotNet/AssemblyDescriptor.cs)
- [src/AsmResolver.DotNet/AssemblyReference.cs](src/AsmResolver.DotNet/AssemblyReference.cs)
- [src/AsmResolver.DotNet/AssemblyResolverBase.cs](src/AsmResolver.DotNet/AssemblyResolverBase.cs)
- [src/AsmResolver.DotNet/Bundles/BundleAssemblyResolver.cs](src/AsmResolver.DotNet/Bundles/BundleAssemblyResolver.cs)
- [src/AsmResolver.DotNet/Code/MethodBody.cs](src/AsmResolver.DotNet/Code/MethodBody.cs)
- [src/AsmResolver.DotNet/Code/Native/NativeMethodBody.cs](src/AsmResolver.DotNet/Code/Native/NativeMethodBody.cs)
- [src/AsmResolver.DotNet/Code/UnresolvedMethodBody.cs](src/AsmResolver.DotNet/Code/UnresolvedMethodBody.cs)
- [src/AsmResolver.DotNet/Config/Json/RuntimeConfiguration.cs](src/AsmResolver.DotNet/Config/Json/RuntimeConfiguration.cs)
- [src/AsmResolver.DotNet/Config/Json/RuntimeConfigurationSerializerContext.cs](src/AsmResolver.DotNet/Config/Json/RuntimeConfigurationSerializerContext.cs)
- [src/AsmResolver.DotNet/Config/Json/RuntimeFramework.cs](src/AsmResolver.DotNet/Config/Json/RuntimeFramework.cs)
- [src/AsmResolver.DotNet/Config/Json/RuntimeOptions.cs](src/AsmResolver.DotNet/Config/Json/RuntimeOptions.cs)
- [src/AsmResolver.DotNet/Config/Json/SimpleJson.cs](src/AsmResolver.DotNet/Config/Json/SimpleJson.cs)
- [src/AsmResolver.DotNet/DotNetCoreAssemblyResolver.cs](src/AsmResolver.DotNet/DotNetCoreAssemblyResolver.cs)
- [src/AsmResolver.DotNet/DotNetCorePathProvider.cs](src/AsmResolver.DotNet/DotNetCorePathProvider.cs)
- [src/AsmResolver.DotNet/DotNetRuntimeInfo.cs](src/AsmResolver.DotNet/DotNetRuntimeInfo.cs)
- [src/AsmResolver.DotNet/IAssemblyResolver.cs](src/AsmResolver.DotNet/IAssemblyResolver.cs)
- [src/AsmResolver.DotNet/KnownCorLibs.cs](src/AsmResolver.DotNet/KnownCorLibs.cs)
- [src/AsmResolver.DotNet/ModuleDefinition.cs](src/AsmResolver.DotNet/ModuleDefinition.cs)
- [src/AsmResolver.DotNet/MonoPathProvider.cs](src/AsmResolver.DotNet/MonoPathProvider.cs)
- [src/AsmResolver.DotNet/NativeMethods.cs](src/AsmResolver.DotNet/NativeMethods.cs)
- [src/AsmResolver.DotNet/ReflectionAssemblyDescriptor.cs](src/AsmResolver.DotNet/ReflectionAssemblyDescriptor.cs)
- [src/AsmResolver.DotNet/RuntimeContext.cs](src/AsmResolver.DotNet/RuntimeContext.cs)
- [src/AsmResolver.DotNet/Serialized/CachedSerializedMemberFactory.cs](src/AsmResolver.DotNet/Serialized/CachedSerializedMemberFactory.cs)
- [src/AsmResolver.DotNet/Serialized/DefaultMethodBodyReader.cs](src/AsmResolver.DotNet/Serialized/DefaultMethodBodyReader.cs)
- [src/AsmResolver.DotNet/Serialized/IMethodBodyReader.cs](src/AsmResolver.DotNet/Serialized/IMethodBodyReader.cs)
- [src/AsmResolver.DotNet/Serialized/INetModuleResolver.cs](src/AsmResolver.DotNet/Serialized/INetModuleResolver.cs)
- [src/AsmResolver.DotNet/Serialized/ModuleReaderParameters.cs](src/AsmResolver.DotNet/Serialized/ModuleReaderParameters.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedAssemblyDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedAssemblyDefinition.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedMethodDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedMethodDefinition.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.Metadata.cs](src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.Metadata.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedTypeDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedTypeDefinition.cs)
- [test/AsmResolver.Benchmarks/TypeResolutionBenchmark.cs](test/AsmResolver.Benchmarks/TypeResolutionBenchmark.cs)
- [test/AsmResolver.DotNet.Tests/AssemblyDefinitionTest.cs](test/AsmResolver.DotNet.Tests/AssemblyDefinitionTest.cs)
- [test/AsmResolver.DotNet.Tests/AssemblyReferenceTest.cs](test/AsmResolver.DotNet.Tests/AssemblyReferenceTest.cs)
- [test/AsmResolver.DotNet.Tests/AssemblyResolverTest.cs](test/AsmResolver.DotNet.Tests/AssemblyResolverTest.cs)
- [test/AsmResolver.DotNet.Tests/Config/Json/RuntimeConfigurationTest.cs](test/AsmResolver.DotNet.Tests/Config/Json/RuntimeConfigurationTest.cs)
- [test/AsmResolver.DotNet.Tests/DotNetRuntimeInfoTest.cs](test/AsmResolver.DotNet.Tests/DotNetRuntimeInfoTest.cs)
- [test/AsmResolver.DotNet.Tests/ModuleDefinitionTest.cs](test/AsmResolver.DotNet.Tests/ModuleDefinitionTest.cs)
- [test/AsmResolver.DotNet.Tests/Resources/Manifest.exe](test/AsmResolver.DotNet.Tests/Resources/Manifest.exe)
- [test/AsmResolver.DotNet.Tests/Resources/MyModel.netmodule](test/AsmResolver.DotNet.Tests/Resources/MyModel.netmodule)
- [test/AsmResolver.DotNet.Tests/RuntimeContextTest.cs](test/AsmResolver.DotNet.Tests/RuntimeContextTest.cs)
- [test/AsmResolver.DotNet.Tests/TypeDefinitionTest.cs](test/AsmResolver.DotNet.Tests/TypeDefinitionTest.cs)
- [test/AsmResolver.DotNet.Tests/TypeReferenceTest.cs](test/AsmResolver.DotNet.Tests/TypeReferenceTest.cs)

</details>



## Purpose and Scope

This document explains how AsmResolver represents and manages .NET modules and assemblies, which are the fundamental building blocks of .NET applications. It covers loading, creating, modifying, and saving these components, as well as the relationships between them, assembly resolution strategies, and the `RuntimeContext`. For information about specific members contained in modules (like types, methods, etc.), see [Types and Members (4.2)](4.2).

## Understanding .NET Modules and Assemblies

In .NET, modules and assemblies are the core components that organize code:

- **Module**: A single file (.dll or .exe) containing code, metadata, and resources. Represented by `ModuleDefinition` [src/AsmResolver.DotNet/ModuleDefinition.cs:28-34]().
- **Assembly**: A logical unit of deployment that consists of one or more modules. Represented by `AssemblyDefinition` [src/AsmResolver.DotNet/AssemblyDefinition.cs:20-25]().

### Module and Assembly Structure

```mermaid
flowchart TD
    A["AssemblyDefinition"] --> B["ManifestModule (ModuleDefinition)"]
    A --> C["Modules (IList<ModuleDefinition>)"]
    C --> B
    C --> D["Secondary Module (optional)"]
    B --> E["TopLevelTypes"]
    B --> F["AssemblyReferences"]
    B --> G["Resources"]
    D --> H["TopLevelTypes"]
```

Sources: [src/AsmResolver.DotNet/ModuleDefinition.cs:28-45](), [src/AsmResolver.DotNet/AssemblyDefinition.cs:20-26]()

## Module Representation in AsmResolver

The `ModuleDefinition` class is the root object for a .NET module. It implements `IResolutionScope`, allowing it to serve as a scope for identifying types [src/AsmResolver.DotNet/ModuleDefinition.cs:30-30]().

```mermaid
classDiagram
    class ModuleDefinition {
        +Utf8String Name
        +Guid Mvid
        +AssemblyDefinition? Assembly
        +IList~TypeDefinition~ TopLevelTypes
        +IList~AssemblyReference~ AssemblyReferences
        +CorLibTypeFactory CorLibTypeFactory
        +RuntimeContext RuntimeContext
        +static FromFile(string filePath) ModuleDefinition
        +Write(string filePath)
    }
    ModuleDefinition *-- "many" TypeDefinition : _topLevelTypes
    ModuleDefinition *-- "many" AssemblyReference : _assemblyReferences
    ModuleDefinition --> AssemblyDefinition : Assembly
```

Sources: [src/AsmResolver.DotNet/ModuleDefinition.cs:28-49](), [src/AsmResolver.DotNet/ModuleDefinition.cs:99-109]()

### Key Module Properties

| Property | Description |
|----------|-------------|
| `Name` | The name of the module as stored in the Metadata [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:153-153](). |
| `Mvid` | Module Version ID, a unique GUID for the module [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:156-156](). |
| `Assembly` | The parent `AssemblyDefinition` [src/AsmResolver.DotNet/ModuleDefinition.cs:372-376](). |
| `TopLevelTypes` | Types that are not nested within other types [src/AsmResolver.DotNet/ModuleDefinition.cs:35-35](). |
| `CorLibTypeFactory` | Provides easy access to common types in the CorLib (e.g., `System.Object`) [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:76-76](). |
| `RuntimeContext` | The context providing assembly resolution and type caching [src/AsmResolver.DotNet/RuntimeContext.cs:21-21](). |

Sources: [src/AsmResolver.DotNet/ModuleDefinition.cs:35-50](), [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:51-77]()

## Assembly Representation in AsmResolver

`AssemblyDefinition` inherits from `AssemblyDescriptor` and manages the assembly's identity and its constituent modules [src/AsmResolver.DotNet/AssemblyDefinition.cs:20-21]().

| Property | Description |
|----------|-------------|
| `Name` | The simple name of the assembly [src/AsmResolver.DotNet/AssemblyDescriptor.cs:36-39](). |
| `Version` | The assembly version [src/AsmResolver.DotNet/AssemblyDescriptor.cs:41-44](). |
| `Modules` | All modules belonging to this assembly [src/AsmResolver.DotNet/AssemblyDefinition.cs:26-26](). |
| `ManifestModule` | The main module containing the assembly manifest [src/AsmResolver.DotNet/AssemblyDefinition.cs:171-174](). |
| `PublicKey` | The full public key for strong-naming [src/AsmResolver.DotNet/AssemblyDefinition.cs:27-27](). |

Sources: [src/AsmResolver.DotNet/AssemblyDefinition.cs:20-30](), [src/AsmResolver.DotNet/AssemblyDescriptor.cs:16-17]()

## Loading and Saving

### Loading Modules and Assemblies
AsmResolver provides static factory methods for reading from files, bytes, or streams. By default, these methods create a `RuntimeContext` [src/AsmResolver.DotNet/ModuleDefinition.cs:59-62]().

```csharp
// Load a module
var module = ModuleDefinition.FromFile(@"C:\Path\To\Binary.dll");

// Load an assembly
var assembly = AssemblyDefinition.FromFile(@"C:\Path\To\Binary.exe");
```

Sources: [src/AsmResolver.DotNet/ModuleDefinition.cs:99-109](), [src/AsmResolver.DotNet/AssemblyDefinition.cs:80-90]()

### Saving
Modules can be written back to disk or a stream. This triggers the PE building process [src/AsmResolver.DotNet/ModuleDefinition.cs:659-668]().

```csharp
module.Write(@"C:\Path\To\Output.dll");
```

Sources: [src/AsmResolver.DotNet/ModuleDefinition.cs:659-700]()

## Assembly Resolution and RuntimeContext

The `RuntimeContext` describes the environment in which a .NET runtime is active, facilitating assembly resolution and type caching [src/AsmResolver.DotNet/RuntimeContext.cs:19-21]().

### The Resolution Process
When a module references another assembly via an `AssemblyReference`, the `IAssemblyResolver` associated with the `RuntimeContext` is used to locate the actual `AssemblyDefinition` [src/AsmResolver.DotNet/AssemblyResolverBase.cs:49-50]().

```mermaid
sequenceDiagram
    participant Ref as AssemblyReference
    participant RC as RuntimeContext
    participant Res as IAssemblyResolver
    Ref->>RC: Resolve()
    RC->>Res: Resolve(descriptor, origin)
    Res->>Res: ProbeSearchDirectories()
    Res-->>RC: AssemblyDefinition
    RC-->>Ref: AssemblyDefinition
```

Sources: [src/AsmResolver.DotNet/AssemblyReference.cs:106-120](), [src/AsmResolver.DotNet/AssemblyResolverBase.cs:49-70](), [src/AsmResolver.DotNet/AssemblyResolverBase.cs:100-126]()

### Built-in Resolvers
AsmResolver includes specialized resolvers for different .NET flavors:
- `DotNetFxAssemblyResolver`: For .NET Framework (uses GAC and framework install paths) [src/AsmResolver.DotNet.Tests/AssemblyResolverTest.cs:35-35]().
- `DotNetCoreAssemblyResolver`: For .NET Core / .NET 5+ (uses `.runtimeconfig.json` and shared runtime folders) [src/AsmResolver.DotNet/DotNetCoreAssemblyResolver.cs:18-20]().

Sources: [src/AsmResolver.DotNet/DotNetCoreAssemblyResolver.cs:18-25](), [src/AsmResolver.DotNet/AssemblyResolverBase.cs:13-15]()

## Serialization and Lazy Loading

When loading a module from a PE image, AsmResolver uses `SerializedModuleDefinition`. This implementation lazily initializes its collections (types, references, etc.) only when they are accessed [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:20-22]().

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        SMD["SerializedModuleDefinition"]
        Context["ModuleReaderContext"]
        Tables["TablesStream"]
    end
    
    subgraph "Data Flow"
        PE["PEImage"] --> SMD
        SMD --> Context
        Context --> Tables
        Tables -->|"GetTable<ModuleDefinitionRow>"| Row["ModuleDefinitionRow"]
    end
```

Sources: [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:29-49](), [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:71-72]()

### Implementation Detail: Member Factory
The `CachedSerializedMemberFactory` is responsible for translating metadata tokens into high-level `MetadataMember` objects, ensuring that the same token always results in the same object instance within a module [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:72-72](), [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:114-115]().

Sources: [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:108-115](), [src/AsmResolver.DotNet/Serialized/CachedSerializedMemberFactory.cs:16-20]()

## Multi-Module Assemblies

While rare in modern development, .NET supports assemblies split across multiple files. The `ManifestModule` contains the `Assembly` table row, while secondary modules are linked via `FileReference` entries in the manifest module [src/AsmResolver.DotNet/AssemblyDefinition.cs:171-174]().

- **Adding a Module**: Use `assembly.Modules.Add(newModule)`.
- **Secondary Modules**: Are typically `.netmodule` files.

Sources: [src/AsmResolver.DotNet/AssemblyDefinition.cs:26-26](), [src/AsmResolver.DotNet/AssemblyDefinition.cs:171-183](), [test/AsmResolver.DotNet.Tests/AssemblyDefinitionTest.cs:68-79]()

---

# Page: Types and Members

# Types and Members

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AsmResolver.DotNet/ClassLayout.cs](src/AsmResolver.DotNet/ClassLayout.cs)
- [src/AsmResolver.DotNet/Collections/MethodSemanticsCollection.cs](src/AsmResolver.DotNet/Collections/MethodSemanticsCollection.cs)
- [src/AsmResolver.DotNet/Collections/Parameter.cs](src/AsmResolver.DotNet/Collections/Parameter.cs)
- [src/AsmResolver.DotNet/Collections/ParameterCollection.cs](src/AsmResolver.DotNet/Collections/ParameterCollection.cs)
- [src/AsmResolver.DotNet/Constant.cs](src/AsmResolver.DotNet/Constant.cs)
- [src/AsmResolver.DotNet/CustomAttribute.cs](src/AsmResolver.DotNet/CustomAttribute.cs)
- [src/AsmResolver.DotNet/EventDefinition.cs](src/AsmResolver.DotNet/EventDefinition.cs)
- [src/AsmResolver.DotNet/ExportedType.cs](src/AsmResolver.DotNet/ExportedType.cs)
- [src/AsmResolver.DotNet/FieldDefinition.cs](src/AsmResolver.DotNet/FieldDefinition.cs)
- [src/AsmResolver.DotNet/FileReference.cs](src/AsmResolver.DotNet/FileReference.cs)
- [src/AsmResolver.DotNet/GenericParameter.cs](src/AsmResolver.DotNet/GenericParameter.cs)
- [src/AsmResolver.DotNet/GenericParameterConstraint.cs](src/AsmResolver.DotNet/GenericParameterConstraint.cs)
- [src/AsmResolver.DotNet/HasCustomAttributeExtensions.cs](src/AsmResolver.DotNet/HasCustomAttributeExtensions.cs)
- [src/AsmResolver.DotNet/IFieldDescriptor.cs](src/AsmResolver.DotNet/IFieldDescriptor.cs)
- [src/AsmResolver.DotNet/IHasCustomAttribute.cs](src/AsmResolver.DotNet/IHasCustomAttribute.cs)
- [src/AsmResolver.DotNet/IMethodDescriptor.cs](src/AsmResolver.DotNet/IMethodDescriptor.cs)
- [src/AsmResolver.DotNet/INameProvider.cs](src/AsmResolver.DotNet/INameProvider.cs)
- [src/AsmResolver.DotNet/ITypeDefOrRef.cs](src/AsmResolver.DotNet/ITypeDefOrRef.cs)
- [src/AsmResolver.DotNet/InvalidTypeDefOrRef.cs](src/AsmResolver.DotNet/InvalidTypeDefOrRef.cs)
- [src/AsmResolver.DotNet/ManifestResource.cs](src/AsmResolver.DotNet/ManifestResource.cs)
- [src/AsmResolver.DotNet/MemberReference.cs](src/AsmResolver.DotNet/MemberReference.cs)
- [src/AsmResolver.DotNet/MethodDefinition.cs](src/AsmResolver.DotNet/MethodDefinition.cs)
- [src/AsmResolver.DotNet/MethodExtensions.cs](src/AsmResolver.DotNet/MethodExtensions.cs)
- [src/AsmResolver.DotNet/MethodSpecification.cs](src/AsmResolver.DotNet/MethodSpecification.cs)
- [src/AsmResolver.DotNet/ModuleReference.cs](src/AsmResolver.DotNet/ModuleReference.cs)
- [src/AsmResolver.DotNet/ParameterDefinition.cs](src/AsmResolver.DotNet/ParameterDefinition.cs)
- [src/AsmResolver.DotNet/PropertyDefinition.cs](src/AsmResolver.DotNet/PropertyDefinition.cs)
- [src/AsmResolver.DotNet/SecurityDeclaration.cs](src/AsmResolver.DotNet/SecurityDeclaration.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedClassLayout.cs](src/AsmResolver.DotNet/Serialized/SerializedClassLayout.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedConstant.cs](src/AsmResolver.DotNet/Serialized/SerializedConstant.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedEventDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedEventDefinition.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedFieldDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedFieldDefinition.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedGenericParameter.cs](src/AsmResolver.DotNet/Serialized/SerializedGenericParameter.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedGenericParameterConstraint.cs](src/AsmResolver.DotNet/Serialized/SerializedGenericParameterConstraint.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedInterfaceImplementation.cs](src/AsmResolver.DotNet/Serialized/SerializedInterfaceImplementation.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedManifestResource.cs](src/AsmResolver.DotNet/Serialized/SerializedManifestResource.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedMemberReference.cs](src/AsmResolver.DotNet/Serialized/SerializedMemberReference.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedMethodSemantics.cs](src/AsmResolver.DotNet/Serialized/SerializedMethodSemantics.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedMethodSpecification.cs](src/AsmResolver.DotNet/Serialized/SerializedMethodSpecification.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedParameterDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedParameterDefinition.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedPropertyDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedPropertyDefinition.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedSecurityDeclaration.cs](src/AsmResolver.DotNet/Serialized/SerializedSecurityDeclaration.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedStandAloneSignature.cs](src/AsmResolver.DotNet/Serialized/SerializedStandAloneSignature.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedTypeSpecification.cs](src/AsmResolver.DotNet/Serialized/SerializedTypeSpecification.cs)
- [src/AsmResolver.DotNet/Signatures/DataBlobSignature.cs](src/AsmResolver.DotNet/Signatures/DataBlobSignature.cs)
- [src/AsmResolver.DotNet/Signatures/GenericContext.cs](src/AsmResolver.DotNet/Signatures/GenericContext.cs)
- [src/AsmResolver.DotNet/TypeDefinition.cs](src/AsmResolver.DotNet/TypeDefinition.cs)
- [src/AsmResolver.DotNet/TypeReference.cs](src/AsmResolver.DotNet/TypeReference.cs)
- [src/AsmResolver.DotNet/TypeSpecification.cs](src/AsmResolver.DotNet/TypeSpecification.cs)
- [test/AsmResolver.DotNet.Tests/Collections/MethodSemanticsCollectionTest.cs](test/AsmResolver.DotNet.Tests/Collections/MethodSemanticsCollectionTest.cs)
- [test/AsmResolver.DotNet.Tests/Collections/ParameterCollectionTest.cs](test/AsmResolver.DotNet.Tests/Collections/ParameterCollectionTest.cs)
- [test/AsmResolver.DotNet.Tests/ConstantTest.FromValue.cs](test/AsmResolver.DotNet.Tests/ConstantTest.FromValue.cs)
- [test/AsmResolver.DotNet.Tests/ConstantTest.cs](test/AsmResolver.DotNet.Tests/ConstantTest.cs)
- [test/AsmResolver.DotNet.Tests/EventDefinitionTest.cs](test/AsmResolver.DotNet.Tests/EventDefinitionTest.cs)
- [test/AsmResolver.DotNet.Tests/MethodDefinitionTest.cs](test/AsmResolver.DotNet.Tests/MethodDefinitionTest.cs)
- [test/AsmResolver.DotNet.Tests/MethodSpecificationTest.cs](test/AsmResolver.DotNet.Tests/MethodSpecificationTest.cs)
- [test/AsmResolver.DotNet.Tests/PropertyDefinitionTest.cs](test/AsmResolver.DotNet.Tests/PropertyDefinitionTest.cs)
- [test/AsmResolver.DotNet.Tests/Signatures/GenericContextTest.cs](test/AsmResolver.DotNet.Tests/Signatures/GenericContextTest.cs)
- [test/AsmResolver.DotNet.Tests/Signatures/SignatureComparerTest.cs](test/AsmResolver.DotNet.Tests/Signatures/SignatureComparerTest.cs)
- [test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Fields/Constants.cs](test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Fields/Constants.cs)

</details>



This page documents the core components of AsmResolver that represent .NET types and their members (methods, fields, properties, and events). Understanding these components is essential for reading, modifying, and creating .NET assemblies programmatically using AsmResolver.

For information about working with modules and assemblies, see [Modules and Assemblies](4.1). For details on CIL method bodies, see [CIL Method Bodies](4.3).

## Type System Overview

AsmResolver's type system provides a comprehensive representation of .NET types through a hierarchy of interfaces and classes. This system allows you to work with type definitions, references, and specifications in a unified way.

### Natural Language to Code Entity Mapping: Types
The following diagram maps high-level .NET type concepts to their specific implementation classes in the `AsmResolver.DotNet` namespace.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Class["Class/Struct Definition"]
        ExternalRef["External Type Reference"]
        GenericInst["Generic Instantiation (e.g. List<int>)"]
        Forwarded["Type Forwarder / Exported Type"]
    end

    subgraph "Code Entity Space"
        TD["TypeDefinition"]
        TR["TypeReference"]
        TS["TypeSpecification"]
        ET["ExportedType"]
    end

    Class --> TD
    ExternalRef --> TR
    GenericInst --> TS
    Forwarded --> ET

    TD -- implements --> ITypeDefOrRef["ITypeDefOrRef"]
    TR -- implements --> ITypeDefOrRef
    TS -- implements --> ITypeDefOrRef
    ET -- implements --> ITypeDescriptor["ITypeDescriptor"]
```

Sources: [src/AsmResolver.DotNet/TypeDefinition.cs:17-24](), [src/AsmResolver.DotNet/TypeReference.cs:13-17](), [src/AsmResolver.DotNet/TypeSpecification.cs:13-16](), [src/AsmResolver.DotNet/ExportedType.cs:12-17]()

## Member System Overview

AsmResolver represents type members (methods, fields, properties, and events) through a similar hierarchical structure. These components allow you to work with member definitions and references.

### Natural Language to Code Entity Mapping: Members
This diagram associates logical .NET members with the classes used to manipulate them.

```mermaid
graph LR
    subgraph "Logical Member"
        Func["Method"]
        Var["Field"]
        Prop["Property"]
        Ev["Event"]
        Gen["Generic Param"]
    end

    subgraph "AsmResolver Entity"
        MD["MethodDefinition"]
        FD["FieldDefinition"]
        PD["PropertyDefinition"]
        ED["EventDefinition"]
        GP["GenericParameter"]
    end

    Func --> MD
    Var --> FD
    Prop --> PD
    Ev --> ED
    Gen --> GP

    MD -- implements --> IMemberDefinition["IMemberDefinition"]
    FD -- implements --> IMemberDefinition
    PD -- implements --> IMemberDefinition
    ED -- implements --> IMemberDefinition
```

Sources: [src/AsmResolver.DotNet/MethodDefinition.cs:20-30](), [src/AsmResolver.DotNet/FieldDefinition.cs:12-21](), [src/AsmResolver.DotNet/PropertyDefinition.cs:15-21](), [src/AsmResolver.DotNet/EventDefinition.cs:14-19](), [src/AsmResolver.DotNet/GenericParameter.cs:14-20]()

## Type Definitions and References

### TypeDefinition
A `TypeDefinition` represents a type defined within the current module [src/AsmResolver.DotNet/TypeDefinition.cs:15-16](). It acts as a container for members and nested types.

| Property | Description | Source |
|----------|-------------|--------|
| `Namespace` | The namespace string (e.g., "System") | [src/AsmResolver.DotNet/TypeDefinition.cs:114-119]() |
| `Name` | The name of the type (e.g., "String") | [src/AsmResolver.DotNet/TypeDefinition.cs:130-134]() |
| `Attributes` | Flags defining visibility and layout | [src/AsmResolver.DotNet/TypeDefinition.cs:146-150]() |
| `BaseType` | The parent class (extends) | [src/AsmResolver.DotNet/TypeDefinition.cs:220-224]() |
| `Methods` | Collection of `MethodDefinition` | [src/AsmResolver.DotNet/TypeDefinition.cs:313-322]() |
| `Fields` | Collection of `FieldDefinition` | [src/AsmResolver.DotNet/TypeDefinition.cs:296-305]() |

### TypeReference
A `TypeReference` refers to a type defined in an external assembly or module [src/AsmResolver.DotNet/TypeReference.cs:11-12](). It uses a `Scope` to identify where the type resides [src/AsmResolver.DotNet/TypeReference.cs:103-107]().

### TypeSpecification
A `TypeSpecification` assigns a metadata token to a complex type signature (like `int[]` or `List<string>`) stored in the blob stream [src/AsmResolver.DotNet/TypeSpecification.cs:11-12](). It wraps a `TypeSignature` [src/AsmResolver.DotNet/TypeSpecification.cs:44-48]().

## Member Definitions

### MethodDefinition
Represents a method in a type [src/AsmResolver.DotNet/MethodDefinition.cs:18-19](). It contains the `Signature` (return type and parameters) and the `CilMethodBody` (if managed).

*   **Parameters**: Accessed via the `Parameters` property, which manages both the `MethodSignature` indices and the `ParameterDefinition` metadata [src/AsmResolver.DotNet/MethodDefinition.cs:511-520]().
*   **Accessors**: Used as `GetMethod` or `SetMethod` in properties [src/AsmResolver.DotNet/PropertyDefinition.cs:179-192]().

### FieldDefinition
Represents a field in a type [src/AsmResolver.DotNet/FieldDefinition.cs:10-11](). It holds a `FieldSignature` [src/AsmResolver.DotNet/FieldDefinition.cs:84-88]() and can optionally have a `Constant` value [src/AsmResolver.DotNet/FieldDefinition.cs:281-285]().

### PropertyDefinition and EventDefinition
These are high-level members that group methods together using `MethodSemantics`.
*   **PropertyDefinition**: Groups a `Getter` and `Setter` [src/AsmResolver.DotNet/PropertyDefinition.cs:179-192]().
*   **EventDefinition**: Groups `AddOn`, `RemoveOn`, and `Fire` methods [src/AsmResolver.DotNet/EventDefinition.cs:141-165]().

## Member References

### MemberReference
A `MemberReference` is a reference to a method or field in an external assembly [src/AsmResolver.DotNet/MemberReference.cs:12-13]().
*   **IsMethod / IsField**: Use these properties to determine the nature of the reference based on its `Signature` [src/AsmResolver.DotNet/MemberReference.cs:91-97]().
*   **Resolution**: Call `Resolve()` to attempt to find the actual `MethodDefinition` or `FieldDefinition` in the target assembly [src/AsmResolver.DotNet/MemberReference.cs:180-190]().

### MethodSpecification
Represents a generic method instantiation (e.g., `MyMethod<int>()`) [src/AsmResolver.DotNet/MethodSpecification.cs:11-12](). it points to a base `Method` and provides a `GenericInstanceMethodSignature` containing the type arguments [src/AsmResolver.DotNet/MethodSpecification.cs:64-80]().

## Implementation Details

### Ownership and Collections
Most members implement `IOwnedCollectionElement<T>`. This ensures that when a member is added to a collection (e.g., `TypeDefinition.Methods`), its `DeclaringType` property is automatically updated [src/AsmResolver.DotNet/MethodDefinition.cs:23](), [src/AsmResolver.DotNet/TypeDefinition.cs:22]().

### Lazy Loading
AsmResolver uses `LazyVariable<T>` and internal lists (e.g., `FieldsInternal`) to defer the loading of metadata until it is explicitly requested [src/AsmResolver.DotNet/TypeDefinition.cs:27-68](). Properties marked with `[LazyProperty]` are typically initialized via `Interlocked.CompareExchange` to ensure thread-safe initialization from the underlying serialized data [src/AsmResolver.DotNet/TypeDefinition.cs:129-134](), [src/AsmResolver.DotNet/MethodDefinition.cs:115-120]().

### Metadata Tokens
Every definition and reference inherits from `MetadataMember`, which provides a `MetadataToken` [src/AsmResolver.DotNet/TypeDefinition.cs:74-79](). For newly created members, the RID (Relative Index) of the token is 0 until the module is written to disk [src/AsmResolver.DotNet/TypeDefinition.cs:100]().

Sources:
- `src/AsmResolver.DotNet/TypeDefinition.cs`
- `src/AsmResolver.DotNet/MethodDefinition.cs`
- `src/AsmResolver.DotNet/FieldDefinition.cs`
- `src/AsmResolver.DotNet/PropertyDefinition.cs`
- `src/AsmResolver.DotNet/EventDefinition.cs`
- `src/AsmResolver.DotNet/MemberReference.cs`
- `src/AsmResolver.DotNet/TypeReference.cs`
- `src/AsmResolver.DotNet/TypeSpecification.cs`
- `src/AsmResolver.DotNet/MethodSpecification.cs`
- `src/AsmResolver.DotNet/ExportedType.cs`
- `src/AsmResolver.DotNet/GenericParameter.cs`

---

# Page: CIL Method Bodies

# CIL Method Bodies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/toc.yml](docs/api/toc.yml)
- [docs/guides/dotnet/advanced-module-reading.md](docs/guides/dotnet/advanced-module-reading.md)
- [docs/guides/dotnet/basics.md](docs/guides/dotnet/basics.md)
- [docs/guides/dotnet/bundles.md](docs/guides/dotnet/bundles.md)
- [docs/guides/dotnet/cloning.md](docs/guides/dotnet/cloning.md)
- [docs/guides/dotnet/dynamic-methods.md](docs/guides/dotnet/dynamic-methods.md)
- [docs/guides/dotnet/managed-method-bodies.md](docs/guides/dotnet/managed-method-bodies.md)
- [docs/guides/dotnet/metadata-definitions.md](docs/guides/dotnet/metadata-definitions.md)
- [docs/guides/dotnet/metadata-references.md](docs/guides/dotnet/metadata-references.md)
- [docs/guides/dotnet/metadata-signatures.md](docs/guides/dotnet/metadata-signatures.md)
- [docs/guides/dotnet/runtime-contexts.md](docs/guides/dotnet/runtime-contexts.md)
- [docs/guides/dotnet/type-memory-layout.md](docs/guides/dotnet/type-memory-layout.md)
- [docs/guides/toc.yml](docs/guides/toc.yml)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.CodedIndices.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.CodedIndices.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.MemberTree.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.MemberTree.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.TokenProvider.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.TokenProvider.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs)
- [src/AsmResolver.DotNet/Builder/IDotNetDirectoryFactory.cs](src/AsmResolver.DotNet/Builder/IDotNetDirectoryFactory.cs)
- [src/AsmResolver.DotNet/Builder/ITokenMapping.cs](src/AsmResolver.DotNet/Builder/ITokenMapping.cs)
- [src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs](src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs)
- [src/AsmResolver.DotNet/Builder/Metadata/MemberNotImportedException.cs](src/AsmResolver.DotNet/Builder/Metadata/MemberNotImportedException.cs)
- [src/AsmResolver.DotNet/Builder/MetadataBuilderException.cs](src/AsmResolver.DotNet/Builder/MetadataBuilderException.cs)
- [src/AsmResolver.DotNet/Builder/MetadataBuilderFlags.cs](src/AsmResolver.DotNet/Builder/MetadataBuilderFlags.cs)
- [src/AsmResolver.DotNet/Builder/TokenMapping.cs](src/AsmResolver.DotNet/Builder/TokenMapping.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilExceptionHandler.cs](src/AsmResolver.DotNet/Code/Cil/CilExceptionHandler.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilExceptionHandlerType.cs](src/AsmResolver.DotNet/Code/Cil/CilExceptionHandlerType.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilInstructionCollection.Add.cs](src/AsmResolver.DotNet/Code/Cil/CilInstructionCollection.Add.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilInstructionCollection.Insert.cs](src/AsmResolver.DotNet/Code/Cil/CilInstructionCollection.Insert.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilInstructionCollection.cs](src/AsmResolver.DotNet/Code/Cil/CilInstructionCollection.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilInstructionExtensions.cs](src/AsmResolver.DotNet/Code/Cil/CilInstructionExtensions.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilLabelVerifier.cs](src/AsmResolver.DotNet/Code/Cil/CilLabelVerifier.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilMaxStackCalculator.cs](src/AsmResolver.DotNet/Code/Cil/CilMaxStackCalculator.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs](src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilMethodBodyBuildFlags.cs](src/AsmResolver.DotNet/Code/Cil/CilMethodBodyBuildFlags.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilMethodBodySerializer.cs](src/AsmResolver.DotNet/Code/Cil/CilMethodBodySerializer.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilOperandBuilder.cs](src/AsmResolver.DotNet/Code/Cil/CilOperandBuilder.cs)
- [src/AsmResolver.DotNet/Code/Cil/IMetadataTokenProvider.cs](src/AsmResolver.DotNet/Code/Cil/IMetadataTokenProvider.cs)
- [src/AsmResolver.DotNet/Code/Cil/InvalidCilInstructionException.cs](src/AsmResolver.DotNet/Code/Cil/InvalidCilInstructionException.cs)
- [src/AsmResolver.DotNet/Code/Cil/OriginalMetadataTokenProvider.cs](src/AsmResolver.DotNet/Code/Cil/OriginalMetadataTokenProvider.cs)
- [src/AsmResolver.DotNet/Code/Cil/SerializedCilMethodBody.cs](src/AsmResolver.DotNet/Code/Cil/SerializedCilMethodBody.cs)
- [src/AsmResolver.DotNet/Code/MethodBodySerializationContext.cs](src/AsmResolver.DotNet/Code/MethodBodySerializationContext.cs)
- [src/AsmResolver.DotNet/Memory/CyclicStructureException.cs](src/AsmResolver.DotNet/Memory/CyclicStructureException.cs)
- [src/AsmResolver.DotNet/SafeExtensions.cs](src/AsmResolver.DotNet/SafeExtensions.cs)
- [src/AsmResolver.DotNet/Serialized/ModuleReaderContext.cs](src/AsmResolver.DotNet/Serialized/ModuleReaderContext.cs)
- [src/AsmResolver.DotNet/Signatures/ITypeCodedIndexProvider.cs](src/AsmResolver.DotNet/Signatures/ITypeCodedIndexProvider.cs)
- [src/AsmResolver.PE/DotNet/Cil/CilAssembler.cs](src/AsmResolver.PE/DotNet/Cil/CilAssembler.cs)
- [src/AsmResolver.PE/DotNet/Cil/CilCode.cs](src/AsmResolver.PE/DotNet/Cil/CilCode.cs)
- [src/AsmResolver.PE/DotNet/Cil/CilDisassembler.cs](src/AsmResolver.PE/DotNet/Cil/CilDisassembler.cs)
- [src/AsmResolver.PE/DotNet/Cil/CilExtraSection.cs](src/AsmResolver.PE/DotNet/Cil/CilExtraSection.cs)
- [src/AsmResolver.PE/DotNet/Cil/CilFlowControl.cs](src/AsmResolver.PE/DotNet/Cil/CilFlowControl.cs)
- [src/AsmResolver.PE/DotNet/Cil/CilInstruction.cs](src/AsmResolver.PE/DotNet/Cil/CilInstruction.cs)
- [src/AsmResolver.PE/DotNet/Cil/CilInstructionCollectionExtensions.cs](src/AsmResolver.PE/DotNet/Cil/CilInstructionCollectionExtensions.cs)
- [src/AsmResolver.PE/DotNet/Cil/CilInstructionFormatter.cs](src/AsmResolver.PE/DotNet/Cil/CilInstructionFormatter.cs)
- [src/AsmResolver.PE/DotNet/Cil/CilInstructionLabel.cs](src/AsmResolver.PE/DotNet/Cil/CilInstructionLabel.cs)
- [src/AsmResolver.PE/DotNet/Cil/CilOffsetLabel.cs](src/AsmResolver.PE/DotNet/Cil/CilOffsetLabel.cs)
- [src/AsmResolver.PE/DotNet/Cil/CilOpCode.cs](src/AsmResolver.PE/DotNet/Cil/CilOpCode.cs)
- [src/AsmResolver.PE/DotNet/Cil/CilOpCodeNames.cs](src/AsmResolver.PE/DotNet/Cil/CilOpCodeNames.cs)
- [src/AsmResolver.PE/DotNet/Cil/CilOpCodeType.cs](src/AsmResolver.PE/DotNet/Cil/CilOpCodeType.cs)
- [src/AsmResolver.PE/DotNet/Cil/CilOpCodes.cs](src/AsmResolver.PE/DotNet/Cil/CilOpCodes.cs)
- [src/AsmResolver.PE/DotNet/Cil/CilOperandType.cs](src/AsmResolver.PE/DotNet/Cil/CilOperandType.cs)
- [src/AsmResolver.PE/DotNet/Cil/CilRawFatMethodBody.cs](src/AsmResolver.PE/DotNet/Cil/CilRawFatMethodBody.cs)
- [src/AsmResolver.PE/DotNet/Cil/CilRawMethodBody.cs](src/AsmResolver.PE/DotNet/Cil/CilRawMethodBody.cs)
- [src/AsmResolver.PE/DotNet/Cil/CilRawTinyMethodBody.cs](src/AsmResolver.PE/DotNet/Cil/CilRawTinyMethodBody.cs)
- [src/AsmResolver.PE/DotNet/Cil/CilStackBehaviour.cs](src/AsmResolver.PE/DotNet/Cil/CilStackBehaviour.cs)
- [src/AsmResolver.PE/DotNet/Cil/FastCilReassembler.cs](src/AsmResolver.PE/DotNet/Cil/FastCilReassembler.cs)
- [src/AsmResolver.PE/DotNet/Cil/ICilLabel.cs](src/AsmResolver.PE/DotNet/Cil/ICilLabel.cs)
- [src/AsmResolver.PE/DotNet/Cil/ICilOperandBuilder.cs](src/AsmResolver.PE/DotNet/Cil/ICilOperandBuilder.cs)
- [test/AsmResolver.Benchmarks/ModuleReadWriteBenchmark.cs](test/AsmResolver.Benchmarks/ModuleReadWriteBenchmark.cs)
- [test/AsmResolver.DotNet.Tests/Builder/ManagedPEImageBuilderTest.cs](test/AsmResolver.DotNet.Tests/Builder/ManagedPEImageBuilderTest.cs)
- [test/AsmResolver.DotNet.Tests/Code/Cil/CilInstructionCollectionTest.cs](test/AsmResolver.DotNet.Tests/Code/Cil/CilInstructionCollectionTest.cs)
- [test/AsmResolver.DotNet.Tests/Code/Cil/CilInstructionExtensionsTest.cs](test/AsmResolver.DotNet.Tests/Code/Cil/CilInstructionExtensionsTest.cs)
- [test/AsmResolver.DotNet.Tests/Code/Cil/CilMethodBodyTest.cs](test/AsmResolver.DotNet.Tests/Code/Cil/CilMethodBodyTest.cs)
- [test/AsmResolver.PE.Tests/DotNet/Cil/CilAssemblerTest.cs](test/AsmResolver.PE.Tests/DotNet/Cil/CilAssemblerTest.cs)
- [test/AsmResolver.PE.Tests/DotNet/Cil/CilDisassemblerTest.cs](test/AsmResolver.PE.Tests/DotNet/Cil/CilDisassemblerTest.cs)
- [test/AsmResolver.PE.Tests/DotNet/Cil/CilRawMethodBodyTest.cs](test/AsmResolver.PE.Tests/DotNet/Cil/CilRawMethodBodyTest.cs)
- [test/AsmResolver.PE.Tests/DotNet/Cil/FastCilReassemblerTest.cs](test/AsmResolver.PE.Tests/DotNet/Cil/FastCilReassemblerTest.cs)
- [test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Methods/MethodBodyTypes.cs](test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Methods/MethodBodyTypes.cs)

</details>



This page documents how to work with CIL (Common Intermediate Language) method bodies in AsmResolver. CIL method bodies represent the actual implementation of methods in .NET assemblies, containing instructions, local variables, exception handlers, and stack management information.

## Overview

In AsmResolver, CIL method bodies are represented by the `CilMethodBody` class, which provides a comprehensive API for reading, creating, modifying, and validating method implementations.

### CIL Method Body Structure

The following diagram shows the relationship between a `MethodDefinition` and its CIL implementation details.

```mermaid
classDiagram
    direction TB
    class MethodDefinition {
        +CilMethodBody CilMethodBody
    }
    class MethodBody {
        <<abstract>>
    }
    class CilMethodBody {
        +CilInstructionCollection Instructions
        +CilLocalVariableCollection LocalVariables
        +IList~CilExceptionHandler~ ExceptionHandlers
        +int MaxStack
        +bool InitializeLocals
        +CilMethodBodyBuildFlags BuildFlags
    }
    class CilInstructionCollection {
        +int Size
        +ICilLabel EndLabel
        +Add(CilInstruction item)
        +CalculateOffsets()
    }
    class CilExceptionHandler {
        +CilExceptionHandlerType HandlerType
        +ITypeDefOrRef ExceptionType
        +ICilLabel TryStart
        +ICilLabel TryEnd
        +ICilLabel HandlerStart
        +ICilLabel HandlerEnd
        +ICilLabel FilterStart
    }

    MethodDefinition --> CilMethodBody : "contains"
    MethodBody <|-- CilMethodBody
    CilMethodBody *-- CilInstructionCollection : "Instructions"
    CilMethodBody *-- CilExceptionHandler : "ExceptionHandlers"
```

Sources: [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs:14-105](), [src/AsmResolver.DotNet/Code/Cil/CilInstructionCollection.cs:15-71]().

## Method Body Types

In .NET assemblies, method bodies come in two formats: **Tiny** and **Fat**. AsmResolver abstracts these into the `CilMethodBody` class but provides the `IsFat` property to determine which header type will be used during serialization.

### Tiny Method Bodies
- No local variables.
- No exception handlers.
- Maximum stack depth $\le$ 8.
- Total code size < 64 bytes.

### Fat Method Bodies
- Contains local variables.
- Contains exception handlers.
- Maximum stack depth > 8.
- Total code size $\ge$ 64 bytes.

The `IsFat` logic is implemented as follows:

```mermaid
flowchart TD
    Start["Check IsFat"] --> Exc{"ExceptionHandlers > 0?"}
    Exc -- Yes --> Fat[Fat Body]
    Exc -- No --> Loc{"LocalVariables > 0?"}
    Loc -- Yes --> Fat
    Loc -- No --> Stack{"MaxStack > 8?"}
    Stack -- Yes --> Fat
    Stack -- No --> Empty{"Instructions == 0?"}
    Empty -- Yes --> Tiny[Tiny Body]
    Empty -- No --> Size{"Offset + Size >= 64?"}
    Size -- Yes --> Fat
    Size -- No --> Tiny
```

Sources: [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs:68-85](), [test/AsmResolver.DotNet.Tests/Code/Cil/CilMethodBodyTest.cs:50-54]().

## Working with Instructions

The `Instructions` property is a `CilInstructionCollection` that holds `CilInstruction` objects.

### Adding and Modifying Instructions
Instructions consist of an `OpCode` (defined in `CilOpCodes`) and an optional operand (e.g., a string, a metadata member, or a label).

```csharp
var body = new CilMethodBody(method);
body.Instructions.Add(CilOpCodes.Ldstr, "Hello World");
body.Instructions.Add(CilOpCodes.Call, writeLineMethod);
body.Instructions.Add(CilOpCodes.Ret);
```

### Instruction Labels
Control flow (branches, switches, and exception regions) uses `ICilLabel`. The most common implementation is `CilInstructionLabel`, which points to a specific instruction in the collection.

```csharp
var label = new CilInstructionLabel();
body.Instructions.Add(CilOpCodes.Br, label);
// ...
var target = body.Instructions.Add(CilOpCodes.Nop);
label.Instruction = target; // Link label to target instruction
```

Sources: [src/AsmResolver.DotNet/Code/Cil/CilInstructionCollection.cs:74-87](), [test/AsmResolver.DotNet.Tests/Code/Cil/CilMethodBodyTest.cs:100-111]().

## Local Variables

Local variables are stored in the `LocalVariables` collection. Each `CilLocalVariable` requires a `TypeSignature`.

| Property | Description |
|---|---|
| `VariableType` | The `TypeSignature` of the variable. |
| `Index` | The zero-based index of the variable in the local signature. |

```csharp
var localVar = new CilLocalVariable(module.CorLibTypeFactory.Int32);
body.LocalVariables.Add(localVar);
body.Instructions.Add(CilOpCodes.Ldloc, localVar);
```

Sources: [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs:90-93](), [test/AsmResolver.DotNet.Tests/Code/Cil/CilMethodBodyTest.cs:90-93]().

## Exception Handling

Exception handlers protect regions of code. They are defined by a type and four to five labels marking the boundaries of the `try` and `handler` blocks.

| Handler Type | Purpose |
|---|---|
| `Exception` | Catch a specific `ExceptionType`. |
| `Filter` | Execute a filter block to determine if the handler should run. |
| `Finally` | Always execute when leaving the try block. |
| `Fault` | Execute only if an exception occurred. |

Sources: [src/AsmResolver.DotNet/Code/Cil/CilExceptionHandler.cs:1-50](), [test/AsmResolver.DotNet.Tests/Code/Cil/CilMethodBodyTest.cs:128-133]().

## Serialization and Building

When a module is written, the `CilMethodBodySerializer` converts the high-level `CilMethodBody` into a `CilRawMethodBody`.

### Serialization Data Flow

```mermaid
graph LR
    subgraph "Domain Model"
        A["CilMethodBody"]
    end

    subgraph "Serialization Logic"
        B["CilMethodBodySerializer"]
        C["CilOperandBuilder"]
        D["CilMaxStackCalculator"]
    end

    subgraph "PE Layer"
        E["CilRawTinyMethodBody"]
        F["CilRawFatMethodBody"]
    end

    A --> B
    B --> C -->|"Token Mapping"| B
    B --> D -->|"MaxStack"| B
    B -->|"Size < 64 & no locals"| E
    B -->|"Large or has locals"| F
```

### Build Flags
The `BuildFlags` property on `CilMethodBody` (using `CilMethodBodyBuildFlags`) controls automatic behavior during the build process:
- `ComputeMaxStack`: Automatically calculates the required stack depth.
- `VerifyLabels`: Validates that all branch targets are within the method bounds.
- `SortExceptionHandlers`: Reorders handlers according to ECMA-335 requirements (nesting order).

Sources: [src/AsmResolver.DotNet/Code/Cil/CilMethodBodySerializer.cs:14-111](), [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs:108-150](), [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs:58-61]().

## Analysis Utilities

### Stack Analysis
AsmResolver can calculate the stack contribution of individual instructions. This is used by the `CilMaxStackCalculator`.

- `GetStackPopCount(CilMethodBody)`: Calculates how many items an instruction removes from the stack.
- `GetStackPushCount()`: Calculates how many items an instruction adds to the stack.

Sources: [src/AsmResolver.DotNet/Code/Cil/CilInstructionExtensions.cs:23-158]().

### Label Verification
The `CilLabelVerifier` ensures that:
- All branch targets point to instructions inside the same method.
- Exception handler boundaries do not overlap in invalid ways.

Sources: [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs:134-139]().

---

# Page: Custom Attributes

# Custom Attributes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AsmResolver.DotNet/ClassLayout.cs](src/AsmResolver.DotNet/ClassLayout.cs)
- [src/AsmResolver.DotNet/Constant.cs](src/AsmResolver.DotNet/Constant.cs)
- [src/AsmResolver.DotNet/CustomAttribute.cs](src/AsmResolver.DotNet/CustomAttribute.cs)
- [src/AsmResolver.DotNet/HasCustomAttributeExtensions.cs](src/AsmResolver.DotNet/HasCustomAttributeExtensions.cs)
- [src/AsmResolver.DotNet/IHasCustomAttribute.cs](src/AsmResolver.DotNet/IHasCustomAttribute.cs)
- [src/AsmResolver.DotNet/IHasSecurityDeclaration.cs](src/AsmResolver.DotNet/IHasSecurityDeclaration.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedAssemblyReference.cs](src/AsmResolver.DotNet/Serialized/SerializedAssemblyReference.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedClassLayout.cs](src/AsmResolver.DotNet/Serialized/SerializedClassLayout.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedConstant.cs](src/AsmResolver.DotNet/Serialized/SerializedConstant.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedCustomAttribute.cs](src/AsmResolver.DotNet/Serialized/SerializedCustomAttribute.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedTypeReference.cs](src/AsmResolver.DotNet/Serialized/SerializedTypeReference.cs)
- [src/AsmResolver.DotNet/Signatures/BoxedArgument.cs](src/AsmResolver.DotNet/Signatures/BoxedArgument.cs)
- [src/AsmResolver.DotNet/Signatures/CustomAttributeArgument.cs](src/AsmResolver.DotNet/Signatures/CustomAttributeArgument.cs)
- [src/AsmResolver.DotNet/Signatures/CustomAttributeNamedArgument.cs](src/AsmResolver.DotNet/Signatures/CustomAttributeNamedArgument.cs)
- [src/AsmResolver.DotNet/Signatures/CustomAttributeSignature.cs](src/AsmResolver.DotNet/Signatures/CustomAttributeSignature.cs)
- [src/AsmResolver.DotNet/Signatures/DataBlobSignature.cs](src/AsmResolver.DotNet/Signatures/DataBlobSignature.cs)
- [src/AsmResolver.DotNet/Signatures/SerializedCustomAttributeSignature.cs](src/AsmResolver.DotNet/Signatures/SerializedCustomAttributeSignature.cs)
- [test/AsmResolver.DotNet.Tests/ConstantTest.FromValue.cs](test/AsmResolver.DotNet.Tests/ConstantTest.FromValue.cs)
- [test/AsmResolver.DotNet.Tests/ConstantTest.cs](test/AsmResolver.DotNet.Tests/ConstantTest.cs)
- [test/AsmResolver.DotNet.Tests/CustomAttributeTest.cs](test/AsmResolver.DotNet.Tests/CustomAttributeTest.cs)
- [test/AsmResolver.DotNet.Tests/SecurityDeclarationTest.cs](test/AsmResolver.DotNet.Tests/SecurityDeclarationTest.cs)
- [test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.CustomAttributes/AsmResolver.DotNet.TestCases.CustomAttributes.csproj](test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.CustomAttributes/AsmResolver.DotNet.TestCases.CustomAttributes.csproj)
- [test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.CustomAttributes/CustomAttributesTestClass.cs](test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.CustomAttributes/CustomAttributesTestClass.cs)
- [test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.CustomAttributes/TestCaseAttribute.Generic.cs](test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.CustomAttributes/TestCaseAttribute.Generic.cs)
- [test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.CustomAttributes/TestCaseAttribute.cs](test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.CustomAttributes/TestCaseAttribute.cs)
- [test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.CustomAttributes/TestEnum.cs](test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.CustomAttributes/TestEnum.cs)
- [test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Fields/Constants.cs](test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Fields/Constants.cs)

</details>



## Purpose and Scope

This document explains how to work with .NET custom attributes and security declarations using AsmResolver. It covers reading, creating, modifying, and writing custom attributes, including the construction of `CustomAttributeSignature`, `CustomAttributeArgument`, and `CustomAttributeNamedArgument`. For information about working with method bodies, see [CIL Method Bodies](4.3).

## Introduction to Custom Attributes

Custom attributes in .NET provide a mechanism to declaratively add metadata to code elements. In AsmResolver, any metadata member that can host an attribute implements `IHasCustomAttribute` [src/AsmResolver.DotNet/IHasCustomAttribute.cs:8-20](). This includes types, methods, fields, properties, and even assemblies themselves.

### Core Classes and Relationships

The following diagram illustrates the relationship between the primary classes used to represent custom attribute data in the `AsmResolver.DotNet.Signatures` namespace.

**Custom Attribute Signature Model**
```mermaid
classDiagram
    class IHasCustomAttribute {
        <<interface>>
        +IList~CustomAttribute~ CustomAttributes
        +bool HasCustomAttributes
    }

    class CustomAttribute {
        +ICustomAttributeType? Constructor
        +CustomAttributeSignature? Signature
        +IHasCustomAttribute? Parent
    }
    
    class CustomAttributeSignature {
        +IList~CustomAttributeArgument~ FixedArguments
        +IList~CustomAttributeNamedArgument~ NamedArguments
        +bool IsCompatibleWith(ICustomAttributeType constructor)
    }
    
    class CustomAttributeArgument {
        +TypeSignature ArgumentType
        +object? Element
        +IList~object?~ Elements
        +bool IsNullArray
    }
    
    class CustomAttributeNamedArgument {
        +CustomAttributeArgumentMemberType MemberType
        +Utf8String? MemberName
        +TypeSignature ArgumentType
        +CustomAttributeArgument Argument
    }
    
    IHasCustomAttribute "1" *-- "many" CustomAttribute : owns
    CustomAttribute "1" --> "1" CustomAttributeSignature : contains
    CustomAttributeSignature "1" o-- "many" CustomAttributeArgument : FixedArguments
    CustomAttributeSignature "1" o-- "many" CustomAttributeNamedArgument : NamedArguments
    CustomAttributeNamedArgument "1" --> "1" CustomAttributeArgument : wraps
```

Sources:
- [src/AsmResolver.DotNet/IHasCustomAttribute.cs:8-20]()
- [src/AsmResolver.DotNet/CustomAttribute.cs:11-16]()
- [src/AsmResolver.DotNet/Signatures/CustomAttributeSignature.cs:14-180]()
- [src/AsmResolver.DotNet/Signatures/CustomAttributeArgument.cs:14-141]()
- [src/AsmResolver.DotNet/Signatures/CustomAttributeNamedArgument.cs:9-94]()

## Reading Custom Attributes

Custom attributes are stored in the `CustomAttribute` metadata table [src/AsmResolver.PE.DotNet.Metadata.Tables/TableIndex.cs](). AsmResolver provides high-level access through the `CustomAttributes` property.

### Accessing Attributes on Members
The `HasCustomAttributeExtensions` class provides utility methods to quickly check for or find specific attributes without manually iterating the collection, which helps avoid unnecessary allocations [src/AsmResolver.DotNet/HasCustomAttributeExtensions.cs:9-114]().

```csharp
// Check if a member has a specific attribute by name
bool isCompilerGenerated = member.IsCompilerGenerated(); 

// Find all attributes of a specific type
var attributes = member.FindCustomAttributes("System.Runtime.CompilerServices", "RequiredMemberAttribute");
```

### Lazy Loading and Serialization
When a module is loaded from disk, AsmResolver uses `SerializedCustomAttribute` to lazily resolve the parent, constructor, and signature blob only when accessed [src/AsmResolver.DotNet/Serialized/SerializedCustomAttribute.cs:11-66](). The signature is parsed using `CustomAttributeSignature.FromReader`, which requires the constructor's signature to determine the types of the fixed arguments [src/AsmResolver.DotNet/Signatures/CustomAttributeSignature.cs:88-96]().

Sources:
- [src/AsmResolver.DotNet/HasCustomAttributeExtensions.cs:18-114]()
- [src/AsmResolver.DotNet/Serialized/SerializedCustomAttribute.cs:30-65]()
- [src/AsmResolver.DotNet/Signatures/CustomAttributeSignature.cs:88-96]()

## Custom Attribute Signatures

The `CustomAttributeSignature` represents the binary blob associated with an attribute. It starts with a prologue (0x0001) [src/AsmResolver.DotNet/Signatures/CustomAttributeSignature.cs:19-19](), followed by fixed arguments, and finally a count and list of named arguments.

### Fixed Arguments
Fixed arguments correspond to the parameters of the attribute's constructor. Their types are not stored in the blob; they are inferred from the `MethodSignature` of the constructor [src/AsmResolver.DotNet/Signatures/CustomAttributeSignature.cs:94-95]().

### Named Arguments
Named arguments represent fields or properties explicitly set in the attribute declaration (e.g., `[MyAttr(NamedArg = 1)]`). Each `CustomAttributeNamedArgument` contains:
1. **MemberType**: Whether it targets a Field (0x53) or Property (0x54) [src/AsmResolver.DotNet/Signatures/CustomAttributeNamedArgument.cs:70-70]().
2. **ArgumentType**: The type of the value [src/AsmResolver.DotNet/Signatures/CustomAttributeNamedArgument.cs:71-71]().
3. **MemberName**: The name of the field or property [src/AsmResolver.DotNet/Signatures/CustomAttributeNamedArgument.cs:72-72]().
4. **Argument**: The actual value [src/AsmResolver.DotNet/Signatures/CustomAttributeNamedArgument.cs:73-73]().

**Data Flow: Parsing a Custom Attribute Blob**
```mermaid
flowchart TD
    Start["BinaryStreamReader (Blob)"] --> Prologue["Read UInt16 (0x0001)"]
    Prologue --> Fixed["Read Fixed Arguments<br/>(Based on Ctor Param Types)"]
    Fixed --> NamedCount["Read UInt16 (NumNamed)"]
    NamedCount --> NamedLoop{"For each NamedArg"}
    NamedLoop --> NamedType["Read Byte (Field/Prop)"]
    NamedType --> FieldPropType["Read FieldOrPropType"]
    FieldPropType --> Name["Read SerString (Name)"]
    Name --> Value["Read Argument Value"]
    Value --> NamedLoop
```

Sources:
- [src/AsmResolver.DotNet/Signatures/CustomAttributeSignature.cs:148-158]()
- [src/AsmResolver.DotNet/Signatures/CustomAttributeNamedArgument.cs:68-76]()
- [src/AsmResolver.DotNet/Signatures/CustomAttributeArgument.cs:23-35]()

## Working with Argument Values

The `CustomAttributeArgument` class handles the actual data values. Supported types include primitives, strings, enums, types (`System.Type`), and single-dimensional arrays (`SZARRAY`) [test/AsmResolver.DotNet.Tests/CustomAttributeTest.cs:136-231]().

### Array Arguments
Arrays are handled by the `Elements` collection [src/AsmResolver.DotNet/Signatures/CustomAttributeArgument.cs:97-100](). If an array is null, the `IsNullArray` property is set to `true` [src/AsmResolver.DotNet/Signatures/CustomAttributeArgument.cs:105-109]().

### Boxed Arguments
When an attribute parameter is of type `object`, the value is wrapped in a `BoxedArgument`. This ensures that the underlying type information (like whether the object is an `Int32` or a `String`) is preserved in the metadata blob [src/AsmResolver.DotNet/Signatures/BoxedArgument.cs:8-60]().

Sources:
- [src/AsmResolver.DotNet/Signatures/CustomAttributeArgument.cs:41-109]()
- [test/AsmResolver.DotNet.Tests/CustomAttributeTest.cs:140-166]()
- [test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.CustomAttributes/CustomAttributesTestClass.cs:127-155]()

## Constants and Default Values

Metadata members like fields, parameters, and properties can have default values (constants). These are represented by the `Constant` class [src/AsmResolver.DotNet/Constant.cs]().

- **Interpretation**: Use `InterpretData()` to convert the raw `DataBlobSignature` into a managed object (e.g., `int`, `string`, `null`) [test/AsmResolver.DotNet.Tests/ConstantTest.cs:49-53]().
- **Defaulting**: `Constant.FromDefault(TypeSignature)` creates a zero-initialized constant for a given type [test/AsmResolver.DotNet.Tests/ConstantTest.cs:124-139]().

Sources:
- [src/AsmResolver.DotNet/Serialized/SerializedConstant.cs:11-55]()
- [test/AsmResolver.DotNet.Tests/ConstantTest.cs:49-53]()
- [test/AsmResolver.DotNet.Tests/ConstantTest.cs:124-139]()

## Security Declarations

Security declarations (`.permissionset`) are specialized attributes used for Declarative Security [src/AsmResolver.DotNet/IHasSecurityDeclaration.cs]().

- **Action**: Every declaration has a `SecurityAction` (e.g., `Request`, `Demand`, `Assert`) [test/AsmResolver.DotNet.Tests/SecurityDeclarationTest.cs:28-32]().
- **PermissionSet**: Contains a collection of security attributes. Unlike standard custom attributes, these are often encoded as XML or a specialized binary format in newer .NET versions [test/AsmResolver.DotNet.Tests/SecurityDeclarationTest.cs:41-48]().

Sources:
- [test/AsmResolver.DotNet.Tests/SecurityDeclarationTest.cs:9-96]()
- [src/AsmResolver.PE.DotNet.Metadata.Tables/SecurityAction.cs]()

---

# Page: Type Names and References

# Type Names and References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AsmResolver.DotNet/Builder/Metadata/BlobStreamBuffer.cs](src/AsmResolver.DotNet/Builder/Metadata/BlobStreamBuffer.cs)
- [src/AsmResolver.DotNet/ITypeDescriptor.cs](src/AsmResolver.DotNet/ITypeDescriptor.cs)
- [src/AsmResolver.DotNet/MemberNameGenerator.cs](src/AsmResolver.DotNet/MemberNameGenerator.cs)
- [src/AsmResolver.DotNet/Signatures/BlobSerializationContext.cs](src/AsmResolver.DotNet/Signatures/BlobSerializationContext.cs)
- [src/AsmResolver.DotNet/Signatures/CallingConventionAttributes.cs](src/AsmResolver.DotNet/Signatures/CallingConventionAttributes.cs)
- [src/AsmResolver.DotNet/Signatures/CallingConventionSignature.cs](src/AsmResolver.DotNet/Signatures/CallingConventionSignature.cs)
- [src/AsmResolver.DotNet/Signatures/CorLibTypeSignature.cs](src/AsmResolver.DotNet/Signatures/CorLibTypeSignature.cs)
- [src/AsmResolver.DotNet/Signatures/CustomMarshalDescriptor.cs](src/AsmResolver.DotNet/Signatures/CustomMarshalDescriptor.cs)
- [src/AsmResolver.DotNet/Signatures/FieldSignature.cs](src/AsmResolver.DotNet/Signatures/FieldSignature.cs)
- [src/AsmResolver.DotNet/Signatures/FixedArrayMarshalDescriptor.cs](src/AsmResolver.DotNet/Signatures/FixedArrayMarshalDescriptor.cs)
- [src/AsmResolver.DotNet/Signatures/FunctionPointerTypeSignature.cs](src/AsmResolver.DotNet/Signatures/FunctionPointerTypeSignature.cs)
- [src/AsmResolver.DotNet/Signatures/GenericInstanceMethodSignature.cs](src/AsmResolver.DotNet/Signatures/GenericInstanceMethodSignature.cs)
- [src/AsmResolver.DotNet/Signatures/GenericInstanceTypeSignature.cs](src/AsmResolver.DotNet/Signatures/GenericInstanceTypeSignature.cs)
- [src/AsmResolver.DotNet/Signatures/GenericParameterSignature.cs](src/AsmResolver.DotNet/Signatures/GenericParameterSignature.cs)
- [src/AsmResolver.DotNet/Signatures/LPArrayFlags.cs](src/AsmResolver.DotNet/Signatures/LPArrayFlags.cs)
- [src/AsmResolver.DotNet/Signatures/LPArrayMarshalDescriptor.cs](src/AsmResolver.DotNet/Signatures/LPArrayMarshalDescriptor.cs)
- [src/AsmResolver.DotNet/Signatures/LocalVariablesSignature.cs](src/AsmResolver.DotNet/Signatures/LocalVariablesSignature.cs)
- [src/AsmResolver.DotNet/Signatures/MarshalDescriptor.cs](src/AsmResolver.DotNet/Signatures/MarshalDescriptor.cs)
- [src/AsmResolver.DotNet/Signatures/MemberSignature.cs](src/AsmResolver.DotNet/Signatures/MemberSignature.cs)
- [src/AsmResolver.DotNet/Signatures/MethodSignature.cs](src/AsmResolver.DotNet/Signatures/MethodSignature.cs)
- [src/AsmResolver.DotNet/Signatures/MethodSignatureBase.cs](src/AsmResolver.DotNet/Signatures/MethodSignatureBase.cs)
- [src/AsmResolver.DotNet/Signatures/NativeType.cs](src/AsmResolver.DotNet/Signatures/NativeType.cs)
- [src/AsmResolver.DotNet/Signatures/Parsing/CustomAttributeArgumentWriter.cs](src/AsmResolver.DotNet/Signatures/Parsing/CustomAttributeArgumentWriter.cs)
- [src/AsmResolver.DotNet/Signatures/Parsing/TypeName.cs](src/AsmResolver.DotNet/Signatures/Parsing/TypeName.cs)
- [src/AsmResolver.DotNet/Signatures/Parsing/TypeNameBuilder.cs](src/AsmResolver.DotNet/Signatures/Parsing/TypeNameBuilder.cs)
- [src/AsmResolver.DotNet/Signatures/PropertySignature.cs](src/AsmResolver.DotNet/Signatures/PropertySignature.cs)
- [src/AsmResolver.DotNet/Signatures/SafeArrayMarshalDescriptor.cs](src/AsmResolver.DotNet/Signatures/SafeArrayMarshalDescriptor.cs)
- [src/AsmResolver.DotNet/Signatures/SafeArrayTypeFlags.cs](src/AsmResolver.DotNet/Signatures/SafeArrayTypeFlags.cs)
- [src/AsmResolver.DotNet/Signatures/SafeArrayVariantType.cs](src/AsmResolver.DotNet/Signatures/SafeArrayVariantType.cs)
- [src/AsmResolver.DotNet/Signatures/SecurityAttribute.cs](src/AsmResolver.DotNet/Signatures/SecurityAttribute.cs)
- [src/AsmResolver.DotNet/Signatures/SentinelTypeSignature.cs](src/AsmResolver.DotNet/Signatures/SentinelTypeSignature.cs)
- [src/AsmResolver.DotNet/Signatures/SimpleMarshalDescriptor.cs](src/AsmResolver.DotNet/Signatures/SimpleMarshalDescriptor.cs)
- [src/AsmResolver.DotNet/Signatures/TypeDefOrRefSignature.cs](src/AsmResolver.DotNet/Signatures/TypeDefOrRefSignature.cs)
- [src/AsmResolver.DotNet/Signatures/TypeSignature.cs](src/AsmResolver.DotNet/Signatures/TypeSignature.cs)
- [src/AsmResolver.DotNet/Signatures/TypeSpecificationSignature.cs](src/AsmResolver.DotNet/Signatures/TypeSpecificationSignature.cs)
- [src/AsmResolver.DotNet/TypeDescriptorExtensions.cs](src/AsmResolver.DotNet/TypeDescriptorExtensions.cs)
- [test/AsmResolver.DotNet.Tests/ExportedTypeTest.cs](test/AsmResolver.DotNet.Tests/ExportedTypeTest.cs)
- [test/AsmResolver.DotNet.Tests/ImplementationMapTest.cs](test/AsmResolver.DotNet.Tests/ImplementationMapTest.cs)
- [test/AsmResolver.DotNet.Tests/MemberReferenceTest.cs](test/AsmResolver.DotNet.Tests/MemberReferenceTest.cs)
- [test/AsmResolver.DotNet.Tests/Signatures/GenericTypeActivatorTest.cs](test/AsmResolver.DotNet.Tests/Signatures/GenericTypeActivatorTest.cs)
- [test/AsmResolver.DotNet.Tests/Signatures/MarshalDescriptorTest.cs](test/AsmResolver.DotNet.Tests/Signatures/MarshalDescriptorTest.cs)
- [test/AsmResolver.DotNet.Tests/Signatures/MethodSignatureTest.cs](test/AsmResolver.DotNet.Tests/Signatures/MethodSignatureTest.cs)
- [test/AsmResolver.DotNet.Tests/Signatures/TypeNameBuilderTest.cs](test/AsmResolver.DotNet.Tests/Signatures/TypeNameBuilderTest.cs)
- [test/AsmResolver.DotNet.Tests/Signatures/TypeNameParserTest.cs](test/AsmResolver.DotNet.Tests/Signatures/TypeNameParserTest.cs)
- [test/AsmResolver.DotNet.Tests/Signatures/TypeSignatureTest.cs](test/AsmResolver.DotNet.Tests/Signatures/TypeSignatureTest.cs)
- [test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Fields/Marshalling.cs](test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Fields/Marshalling.cs)
- [test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Methods/PlatformInvoke.cs](test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Methods/PlatformInvoke.cs)

</details>



## Purpose and Scope

This document explains how AsmResolver handles .NET type names and references. It covers parsing and building of type names in various formats, the full signature type hierarchy, calling convention signatures, and the resolution of type descriptors to definitions. This page details the technical implementation of classes like `TypeNameParser`, `TypeNameBuilder`, and the base `TypeSignature` hierarchy used throughout the `AsmResolver.DotNet` namespace.

## .NET Type Name Formats

.NET uses a standardized format for representing type names in metadata and reflection. AsmResolver handles these formats through specialized parsing and building logic.

### Simple and Nested Type Names
The simplest form consists of a namespace and name. Nested types use the plus symbol (`+`) as a separator.
*   **Simple:** `System.String`
*   **Nested:** `MyNamespace.OuterClass+NestedClass`

### Generic Types
Generic types can be represented using backtick notation (arity) or bracket notation (instantiation):
*   **Definition:** `System.Collections.Generic.List`1`
*   **Instantiation:** `System.Collections.Generic.List[System.String]`

### Array and Pointer Types
*   **SZArray:** `System.Int32[]`
*   **Multi-dimensional:** `System.Int32[,,]`
*   **Pointer:** `System.Int32*`
*   **By-Reference:** `System.Int32&`

Sources: [src/AsmResolver.DotNet/Signatures/Parsing/TypeNameBuilder.cs:11-20]() | [test/AsmResolver.DotNet.Tests/Signatures/TypeNameParserTest.cs:40-91]()

## Type Name Parsing and Building

AsmResolver provides a robust infrastructure for converting between string representations and object-oriented signatures.

### TypeNameParser
The `TypeNameParser` is responsible for converting string-based type names into `TypeSignature` objects. It handles complex recursive structures like nested generics and multi-dimensional arrays.

```mermaid
flowchart TD
    Input["String: 'Namespace.Type[,,], Assembly'"] --> Parser["TypeNameParser.Parse(Module, String)"]
    Parser --> Lexer["Internal Lexer/Tokenizer"]
    Lexer --> Tree["TypeName AST"]
    Tree --> Resolver["Signature Construction"]
    Resolver --> Output["ArrayTypeSignature"]
```
Sources: [test/AsmResolver.DotNet.Tests/Signatures/TypeNameParserTest.cs:46-47](), [test/AsmResolver.DotNet.Tests/Signatures/TypeNameParserTest.cs:173-176]()

### TypeNameBuilder
The `TypeNameBuilder` performs the inverse operation, generating assembly-qualified names or full names from a `TypeSignature`. It specifically handles escaping of special characters like dots in type names (e.g., `Class\.Name`).

| Feature | Method | Output Example |
| :--- | :--- | :--- |
| **Full Name** | `type.FullName` | `System.Collections.Generic.List`1` |
| **Assembly Qualified** | `TypeNameBuilder.GetAssemblyQualifiedName(type)` | `System.Object, System.Private.CoreLib, Version=4.0.0.0...` |

Sources: [src/AsmResolver.DotNet/Signatures/Parsing/TypeNameBuilder.cs:88-90](), [test/AsmResolver.DotNet.Tests/Signatures/TypeNameBuilderTest.cs:21-23]()

## Signature Type Hierarchy

At the core of AsmResolver's type system is the `TypeSignature` class, which implements `ITypeDescriptor`. This hierarchy represents types as they appear in the .NET Metadata Blob stream.

### TypeSignature Implementation
`TypeSignature` is an abstract base for all types that can appear in signatures (fields, methods, locals).

```mermaid
classDiagram
    class ITypeDescriptor {
        <<interface>>
        +string Name
        +string Namespace
        +IResolutionScope Scope
        +Resolve(RuntimeContext) TypeDefinition
    }
    class TypeSignature {
        <<abstract>>
        +ElementType ElementType
        +bool IsValueType
        +FromReader(context, reader)* TypeSignature
    }
    class TypeDefOrRefSignature {
        +ITypeDefOrRef Type
    }
    class GenericInstanceTypeSignature {
        +ITypeDefOrRef GenericType
        +IList~TypeSignature~ TypeArguments
    }
    class CorLibTypeSignature {
        +ElementType Type
    }

    ITypeDescriptor <|-- TypeSignature
    TypeSignature <|-- TypeDefOrRefSignature
    TypeSignature <|-- GenericInstanceTypeSignature
    TypeSignature <|-- CorLibTypeSignature
    TypeSignature <|-- SzArrayTypeSignature
    TypeSignature <|-- PointerTypeSignature
```
Sources: [src/AsmResolver.DotNet/Signatures/TypeSignature.cs:13-58](), [src/AsmResolver.DotNet/Signatures/GenericInstanceTypeSignature.cs:13-17]()

### Parsing from Blob
The `FromReader` method in `TypeSignature` acts as a factory, branching based on the `ElementType` byte read from the blob.
*   **Primitive Types:** Dispatched to `CorLibTypeFactory` [src/AsmResolver.DotNet/Signatures/TypeSignature.cs:73-91]().
*   **Object/ValueTypes:** Parsed as `TypeDefOrRefSignature` [src/AsmResolver.DotNet/Signatures/TypeSignature.cs:93-97]().
*   **Generics:** Dispatched to `GenericInstanceTypeSignature.FromReader` [src/AsmResolver.DotNet/Signatures/TypeSignature.cs:118-119]().

## Calling Convention Signatures

Signatures for members (methods, fields, properties) inherit from `CallingConventionSignature`. These define how a member is called or accessed.

### Method and Property Signatures
Both `MethodSignature` and `PropertySignature` derive from `MethodSignatureBase`, which manages parameter and return types.

```mermaid
flowchart LR
    subgraph "Signature Hierarchy"
        CC["CallingConventionSignature"] --> MSB["MethodSignatureBase"]
        MSB --> MS["MethodSignature"]
        MSB --> PS["PropertySignature"]
        CC --> FS["FieldSignature"]
    end

    subgraph "Data Flow (MethodSignature.FromReader)"
        Reader["BinaryStreamReader"] --> Attr["Read CallingConventionAttributes"]
        Attr --> GPC["Read GenericParamCount (if IsGeneric)"]
        GPC --> Params["Read ReturnType & ParameterTypes"]
    end
```
Sources: [src/AsmResolver.DotNet/Signatures/MethodSignature.cs:11-41](), [src/AsmResolver.DotNet/Signatures/PropertySignature.cs:12-37](), [src/AsmResolver.DotNet/Signatures/MethodSignatureBase.cs:10-25]()

### Field Signatures
Field signatures are simpler, containing only the `CallingConventionAttributes.Field` flag and the `FieldType`.
Sources: [src/AsmResolver.DotNet/Signatures/FieldSignature.cs:9-66]()

## Type Resolution and Descriptors

The `ITypeDescriptor` interface allows treating `TypeDefinition`, `TypeReference`, and `TypeSignature` uniformly. Extension methods in `TypeDescriptorExtensions` provide high-level resolution logic.

### The Resolution Process
When `Resolve(RuntimeContext)` is called on a descriptor:
1.  If it's a `TypeDefinition`, it returns itself.
2.  If it's a `TypeReference`, it uses the `RuntimeContext` to look up the assembly in the `AssemblyResolver` and then finds the type by name/namespace [src/AsmResolver.DotNet/TypeDescriptorExtensions.cs:59-74]().
3.  If it's a `TypeSignature`, it resolves its underlying `ITypeDefOrRef` [src/AsmResolver.DotNet/Signatures/TypeSignature.cs:228-229]().

### Convenience Methods
*   **MakeGenericInstanceType:** Wraps a type into a `GenericInstanceTypeSignature` [src/AsmResolver.DotNet/TypeDescriptorExtensions.cs:24-39]().
*   **GetIsValueType:** Determines if a descriptor represents a value type, often requiring resolution if the information isn't present in the signature [src/AsmResolver.DotNet/TypeDescriptorExtensions.cs:95-99]().

Sources: [src/AsmResolver.DotNet/TypeDescriptorExtensions.cs:12-100](), [src/AsmResolver.DotNet/Signatures/GenericInstanceTypeSignature.cs:104-118]()

## Native Marshalling (Marshal Descriptors)

AsmResolver supports complex native interoperability signatures via `MarshalDescriptor`. These describe how managed types are marshalled to unmanaged code (e.g., for P/Invoke).

| Class | Native Type | Description |
| :--- | :--- | :--- |
| `SimpleMarshalDescriptor` | `NativeType` | Basic types (Boolean, I4, etc.) |
| `LPArrayMarshalDescriptor` | `NativeType.LPArray` | C-style arrays with optional size metadata |
| `SafeArrayMarshalDescriptor` | `NativeType.SafeArray` | COM SafeArrays with variant types |
| `FixedArrayMarshalDescriptor` | `NativeType.FixedArray` | Fixed-size buffers inside structs |

Sources: [src/AsmResolver.DotNet/Signatures/MarshalDescriptor.cs:11-15](), [test/AsmResolver.DotNet.Tests/Signatures/MarshalDescriptorTest.cs:58-123](), [src/AsmResolver.DotNet/Signatures/LPArrayMarshalDescriptor.cs:11-20]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.CodedIndices.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.CodedIndices.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.MemberTree.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.MemberTree.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.TokenProvider.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.TokenProvider.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs)
- [src/AsmResolver.DotNet/Builder/IDotNetDirectoryFactory.cs](src/AsmResolver.DotNet/Builder/IDotNetDirectoryFactory.cs)
- [src/AsmResolver.DotNet/Builder/ITokenMapping.cs](src/AsmResolver.DotNet/Builder/ITokenMapping.cs)
- [src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs](src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs)
- [src/AsmResolver.DotNet/Builder/MetadataBuilderFlags.cs](src/AsmResolver.DotNet/Builder/MetadataBuilderFlags.cs)
- [src/AsmResolver.DotNet/Builder/TokenMapping.cs](src/AsmResolver.DotNet/Builder/TokenMapping.cs)
- [src/AsmResolver.DotNet/Cloning/AssignTokensClonerListener.cs](src/AsmResolver.DotNet/Cloning/AssignTokensClonerListener.cs)
- [src/AsmResolver.DotNet/Cloning/CallbackClonerListener.cs](src/AsmResolver.DotNet/Cloning/CallbackClonerListener.cs)
- [src/AsmResolver.DotNet/Cloning/CloneContextAwareReferenceImporter.cs](src/AsmResolver.DotNet/Cloning/CloneContextAwareReferenceImporter.cs)
- [src/AsmResolver.DotNet/Cloning/IMemberClonerListener.cs](src/AsmResolver.DotNet/Cloning/IMemberClonerListener.cs)
- [src/AsmResolver.DotNet/Cloning/InjectTypeClonerListener.cs](src/AsmResolver.DotNet/Cloning/InjectTypeClonerListener.cs)
- [src/AsmResolver.DotNet/Cloning/MemberCloneContext.cs](src/AsmResolver.DotNet/Cloning/MemberCloneContext.cs)
- [src/AsmResolver.DotNet/Cloning/MemberCloneResult.cs](src/AsmResolver.DotNet/Cloning/MemberCloneResult.cs)
- [src/AsmResolver.DotNet/Cloning/MemberCloner.Fields.cs](src/AsmResolver.DotNet/Cloning/MemberCloner.Fields.cs)
- [src/AsmResolver.DotNet/Cloning/MemberCloner.Methods.cs](src/AsmResolver.DotNet/Cloning/MemberCloner.Methods.cs)
- [src/AsmResolver.DotNet/Cloning/MemberCloner.Semantics.cs](src/AsmResolver.DotNet/Cloning/MemberCloner.Semantics.cs)
- [src/AsmResolver.DotNet/Cloning/MemberCloner.cs](src/AsmResolver.DotNet/Cloning/MemberCloner.cs)
- [src/AsmResolver.DotNet/Cloning/MemberClonerListener.cs](src/AsmResolver.DotNet/Cloning/MemberClonerListener.cs)
- [src/AsmResolver.DotNet/Cloning/MemberClonerListenerList.cs](src/AsmResolver.DotNet/Cloning/MemberClonerListenerList.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilInstructionExtensions.cs](src/AsmResolver.DotNet/Code/Cil/CilInstructionExtensions.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs](src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilMethodBodyBuildFlags.cs](src/AsmResolver.DotNet/Code/Cil/CilMethodBodyBuildFlags.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilMethodBodySerializer.cs](src/AsmResolver.DotNet/Code/Cil/CilMethodBodySerializer.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilOperandBuilder.cs](src/AsmResolver.DotNet/Code/Cil/CilOperandBuilder.cs)
- [src/AsmResolver.DotNet/Code/Cil/IMetadataTokenProvider.cs](src/AsmResolver.DotNet/Code/Cil/IMetadataTokenProvider.cs)
- [src/AsmResolver.DotNet/Code/Cil/OriginalMetadataTokenProvider.cs](src/AsmResolver.DotNet/Code/Cil/OriginalMetadataTokenProvider.cs)
- [src/AsmResolver.DotNet/Code/MethodBodySerializationContext.cs](src/AsmResolver.DotNet/Code/MethodBodySerializationContext.cs)
- [src/AsmResolver.DotNet/DotNetFxAssemblyResolver.cs](src/AsmResolver.DotNet/DotNetFxAssemblyResolver.cs)
- [src/AsmResolver.DotNet/Serialized/ModuleReaderContext.cs](src/AsmResolver.DotNet/Serialized/ModuleReaderContext.cs)
- [src/AsmResolver.DotNet/Signatures/ITypeCodedIndexProvider.cs](src/AsmResolver.DotNet/Signatures/ITypeCodedIndexProvider.cs)
- [test/AsmResolver.DotNet.Tests/Builder/ManagedPEImageBuilderTest.cs](test/AsmResolver.DotNet.Tests/Builder/ManagedPEImageBuilderTest.cs)
- [test/AsmResolver.DotNet.Tests/Cloning/MetadataClonerTest.cs](test/AsmResolver.DotNet.Tests/Cloning/MetadataClonerTest.cs)
- [test/AsmResolver.DotNet.Tests/Code/Cil/CilInstructionExtensionsTest.cs](test/AsmResolver.DotNet.Tests/Code/Cil/CilInstructionExtensionsTest.cs)
- [test/AsmResolver.DotNet.Tests/Code/Cil/CilMethodBodyTest.cs](test/AsmResolver.DotNet.Tests/Code/Cil/CilMethodBodyTest.cs)

</details>



The Advanced Features section of AsmResolver documents mechanisms for sophisticated metadata manipulation, assembly construction, and cross-module operations. This page provides a high-level overview of these capabilities, ranging from building PE files to cloning complex metadata structures.

## Building PE Files

AsmResolver provides a robust pipeline for transforming a high-level `ModuleDefinition` back into a valid PE file. This process involves the `ManagedPEImageBuilder`, which orchestrates the creation of .NET metadata tables, heap streams, and CIL method bodies.

```mermaid
flowchart TD
    Module["ModuleDefinition"] --> Builder["ManagedPEImageBuilder"]
    Builder --> Factory["IDotNetDirectoryFactory"]
    Factory --> Buffer["DotNetDirectoryBuffer"]
    
    subgraph "Metadata Construction"
        Buffer --> Tables["Metadata Table Streams"]
        Buffer --> Heaps["Blob, Guid, String Heaps"]
        Buffer --> MethodSerial["IMethodBodySerializer"]
    end
    
    MethodSerial --> CIL["CilMethodBodySerializer"]
    MethodSerial --> Native["NativeMethodBodySerializer"]
    
    Buffer --> PEImage["PEImage"]
    PEImage --> PEFile["PEFile / Disk"]
```

The build process uses a `DotNetDirectoryBuffer` to allocate metadata rows and assign new tokens via a `TokenMapping` [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs:19-21](). It supports advanced scenarios like strong-name signing [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs:129-135]() and preserving original metadata stream order [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs:139-143]().

For details, see [Building PE Files](#5.1).

Sources: [src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs:79-145](), [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs:141-161](), [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs:72-152]()

## Reference Importing

Reference importing enables creating references to members defined in external .NET modules. The `ReferenceImporter` ensures that when a member from Assembly A is used in Assembly B, all necessary `TypeReference`, `MemberReference`, and `AssemblyReference` rows are correctly created in Assembly B's metadata.

| Feature | Description |
|---------|-------------|
| **Type Import** | Converts `TypeDefinition` to `TypeReference` with appropriate `ResolutionScope` [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.TokenProvider.cs:45-78](). |
| **Member Import** | Imports methods and fields, ensuring their signatures and declaring types are also imported [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.TokenProvider.cs:114-161](). |
| **Reflection Support** | Allows importing types and members directly from .NET `System.Type` and `MemberInfo` objects. |

For details, see [Reference Importing](#5.3).

Sources: [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.TokenProvider.cs:14-132](), [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.CodedIndices.cs:38-57]()

## Member Cloning

Member cloning performs deep copies of metadata members (types, methods, fields) from one module to another. Unlike reference importing, which creates a link, cloning creates a new, independent definition.

```mermaid
classDiagram
    class MemberCloner {
        +Include(IMemberDefinition member)
        +Clone() MemberCloneResult
    }
    class MemberCloneContext {
        +ModuleDefinition TargetModule
        +CloneContextAwareReferenceImporter Importer
        +IDictionary ClonedMembers
    }
    class MemberCloneResult {
        +ClonedMembers
        +GetClonedMember(original)
    }

    MemberCloner ..> MemberCloneContext : creates
    MemberCloner ..> MemberCloneResult : produces
    MemberCloneContext --> "1" MemberCloneResult : populates
```

The `MemberCloner` uses a `CloneContextAwareReferenceImporter` to ensure that if two related members (e.g., a class and its method) are cloned together, the cloned method points to the cloned class rather than the original [src/AsmResolver.DotNet/Cloning/MemberCloner.cs:9-15]().

For details, see [Member Cloning](#5.2).

Sources: [src/AsmResolver.DotNet/Cloning/MemberCloner.cs:16-121](), [test/AsmResolver.DotNet.Tests/Cloning/MetadataClonerTest.cs:45-58]()

## Signature Comparison and Resolution

AsmResolver provides tools to compare metadata signatures (e.g., checking if two `MethodSignature` objects are semantically equivalent) and to resolve references to their actual definitions.

- **SignatureComparer**: Checks for equality between types and signatures, accounting for generic parameters and module boundaries.
- **MetadataResolver**: Locates the `TypeDefinition` or `MethodDefinition` corresponding to a `TypeReference` or `MemberReference` by searching through assembly dependencies.

For details, see [Signature Comparison and Resolution](#5.4).

## CIL Method Bodies and Serialization

The `CilMethodBody` represents the executable code of a method. During the build process, the `CilMethodBodySerializer` converts these high-level instruction collections into raw bytes [src/AsmResolver.DotNet/Code/Cil/CilMethodBodySerializer.cs:94-111]().

- **MaxStack Calculation**: Can be automatically computed during build [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs:120-125]().
- **Label Verification**: Ensures branch targets are valid [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs:134-139]().
- **Stack Analysis**: Extensions like `GetStackPopCount` and `GetStackPushCount` help analyze stack behavior [src/AsmResolver.DotNet/Code/Cil/CilInstructionExtensions.cs:23-39]().

Sources: [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs:30-105](), [src/AsmResolver.DotNet/Code/Cil/CilInstructionExtensions.cs:134-158]()

## Single-File Bundles

AsmResolver supports the .NET "Single-File" AppHost format. This allows reading and writing the bundle manifest that contains embedded assemblies and native libraries.

For details, see [Single-File Bundles](#5.5).

## Type Memory Layout

The library can compute the exact memory layout of .NET value types (structs), including field offsets and total size, mimicking the behavior of the CLR's `LayoutKind.Sequential` and `LayoutKind.Explicit`.

For details, see [Type Memory Layout](#5.6).

## PDB Symbol Support

AsmResolver includes support for reading both legacy Windows PDBs and modern Portable PDBs, allowing developers to map CIL instructions back to source code locations.

For details, see [PDB Symbol Support](#5.7).

---

# Page: Building PE Files

# Building PE Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AsmResolver.DotNet/Builder/Discovery/MemberDiscoverer.cs](src/AsmResolver.DotNet/Builder/Discovery/MemberDiscoverer.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.CodedIndices.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.CodedIndices.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.MemberTree.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.MemberTree.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.TokenProvider.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.TokenProvider.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuildResult.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuildResult.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs)
- [src/AsmResolver.DotNet/Builder/IDotNetDirectoryFactory.cs](src/AsmResolver.DotNet/Builder/IDotNetDirectoryFactory.cs)
- [src/AsmResolver.DotNet/Builder/IPEImageBuilder.cs](src/AsmResolver.DotNet/Builder/IPEImageBuilder.cs)
- [src/AsmResolver.DotNet/Builder/ITokenMapping.cs](src/AsmResolver.DotNet/Builder/ITokenMapping.cs)
- [src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs](src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs)
- [src/AsmResolver.DotNet/Builder/Metadata/MetadataBuffer.cs](src/AsmResolver.DotNet/Builder/Metadata/MetadataBuffer.cs)
- [src/AsmResolver.DotNet/Builder/Metadata/MetadataStreamBufferHelper.cs](src/AsmResolver.DotNet/Builder/Metadata/MetadataStreamBufferHelper.cs)
- [src/AsmResolver.DotNet/Builder/MetadataBuilderFlags.cs](src/AsmResolver.DotNet/Builder/MetadataBuilderFlags.cs)
- [src/AsmResolver.DotNet/Builder/PEImageBuildContext.cs](src/AsmResolver.DotNet/Builder/PEImageBuildContext.cs)
- [src/AsmResolver.DotNet/Builder/PEImageBuildResult.cs](src/AsmResolver.DotNet/Builder/PEImageBuildResult.cs)
- [src/AsmResolver.DotNet/Builder/Resources/DotNetResourcesDirectoryBuffer.cs](src/AsmResolver.DotNet/Builder/Resources/DotNetResourcesDirectoryBuffer.cs)
- [src/AsmResolver.DotNet/Builder/TokenMapping.cs](src/AsmResolver.DotNet/Builder/TokenMapping.cs)
- [src/AsmResolver.DotNet/Builder/VTableFixups/VTableFixupsBuffer.cs](src/AsmResolver.DotNet/Builder/VTableFixups/VTableFixupsBuffer.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilInstructionExtensions.cs](src/AsmResolver.DotNet/Code/Cil/CilInstructionExtensions.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs](src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilMethodBodyBuildFlags.cs](src/AsmResolver.DotNet/Code/Cil/CilMethodBodyBuildFlags.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilMethodBodySerializer.cs](src/AsmResolver.DotNet/Code/Cil/CilMethodBodySerializer.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilOperandBuilder.cs](src/AsmResolver.DotNet/Code/Cil/CilOperandBuilder.cs)
- [src/AsmResolver.DotNet/Code/Cil/IMetadataTokenProvider.cs](src/AsmResolver.DotNet/Code/Cil/IMetadataTokenProvider.cs)
- [src/AsmResolver.DotNet/Code/Cil/OriginalMetadataTokenProvider.cs](src/AsmResolver.DotNet/Code/Cil/OriginalMetadataTokenProvider.cs)
- [src/AsmResolver.DotNet/Code/MethodBodySerializationContext.cs](src/AsmResolver.DotNet/Code/MethodBodySerializationContext.cs)
- [src/AsmResolver.DotNet/Code/Native/INativeSymbolsProvider.cs](src/AsmResolver.DotNet/Code/Native/INativeSymbolsProvider.cs)
- [src/AsmResolver.DotNet/Code/Native/NativeLocalSymbol.cs](src/AsmResolver.DotNet/Code/Native/NativeLocalSymbol.cs)
- [src/AsmResolver.DotNet/Code/Native/NativeMethodBodySerializer.cs](src/AsmResolver.DotNet/Code/Native/NativeMethodBodySerializer.cs)
- [src/AsmResolver.DotNet/Code/Native/NativeSymbolsProvider.cs](src/AsmResolver.DotNet/Code/Native/NativeSymbolsProvider.cs)
- [src/AsmResolver.DotNet/Serialized/ModuleReaderContext.cs](src/AsmResolver.DotNet/Serialized/ModuleReaderContext.cs)
- [src/AsmResolver.DotNet/Signatures/ITypeCodedIndexProvider.cs](src/AsmResolver.DotNet/Signatures/ITypeCodedIndexProvider.cs)
- [src/AsmResolver.DotNet/UnmanagedExportInfo.cs](src/AsmResolver.DotNet/UnmanagedExportInfo.cs)
- [src/AsmResolver.PE.File/MachineType.cs](src/AsmResolver.PE.File/MachineType.cs)
- [src/AsmResolver.PE/Builder/PEFileBuilderContext.cs](src/AsmResolver.PE/Builder/PEFileBuilderContext.cs)
- [src/AsmResolver.PE/Code/AddressFixup.cs](src/AsmResolver.PE/Code/AddressFixup.cs)
- [src/AsmResolver.PE/Code/AddressFixupExtensions.cs](src/AsmResolver.PE/Code/AddressFixupExtensions.cs)
- [src/AsmResolver.PE/Code/AddressFixupType.cs](src/AsmResolver.PE/Code/AddressFixupType.cs)
- [src/AsmResolver.PE/Code/CodeSegment.cs](src/AsmResolver.PE/Code/CodeSegment.cs)
- [src/AsmResolver.PE/DotNet/Metadata/FieldRvaDataReader.cs](src/AsmResolver.PE/DotNet/Metadata/FieldRvaDataReader.cs)
- [src/AsmResolver.PE/DotNet/Metadata/IFieldRvaDataReader.cs](src/AsmResolver.PE/DotNet/Metadata/IFieldRvaDataReader.cs)
- [src/AsmResolver.PE/DotNet/StrongName/RsaPublicKeyMagic.cs](src/AsmResolver.PE/DotNet/StrongName/RsaPublicKeyMagic.cs)
- [src/AsmResolver.PE/DotNet/StrongName/SignatureAlgorithm.cs](src/AsmResolver.PE/DotNet/StrongName/SignatureAlgorithm.cs)
- [src/AsmResolver.PE/DotNet/StrongName/StrongNameDataHashBuilder.cs](src/AsmResolver.PE/DotNet/StrongName/StrongNameDataHashBuilder.cs)
- [src/AsmResolver.PE/DotNet/StrongName/StrongNameKeyStructure.cs](src/AsmResolver.PE/DotNet/StrongName/StrongNameKeyStructure.cs)
- [src/AsmResolver.PE/DotNet/StrongName/StrongNameKeyStructureType.cs](src/AsmResolver.PE/DotNet/StrongName/StrongNameKeyStructureType.cs)
- [src/AsmResolver.PE/DotNet/StrongName/StrongNamePrivateKey.cs](src/AsmResolver.PE/DotNet/StrongName/StrongNamePrivateKey.cs)
- [src/AsmResolver.PE/DotNet/StrongName/StrongNamePublicKey.cs](src/AsmResolver.PE/DotNet/StrongName/StrongNamePublicKey.cs)
- [src/AsmResolver.PE/DotNet/StrongName/StrongNameSigner.cs](src/AsmResolver.PE/DotNet/StrongName/StrongNameSigner.cs)
- [src/AsmResolver.PE/DotNet/VTableFixups/VTableFixup.cs](src/AsmResolver.PE/DotNet/VTableFixups/VTableFixup.cs)
- [src/AsmResolver.PE/DotNet/VTableFixups/VTableFixupsDirectory.cs](src/AsmResolver.PE/DotNet/VTableFixups/VTableFixupsDirectory.cs)
- [src/AsmResolver.PE/DotNet/VTableFixups/VTableTokenCollection.cs](src/AsmResolver.PE/DotNet/VTableFixups/VTableTokenCollection.cs)
- [src/AsmResolver.PE/DotNet/VTableFixups/VTableType.cs](src/AsmResolver.PE/DotNet/VTableFixups/VTableType.cs)
- [src/AsmResolver.PE/Platforms/Amd64Platform.cs](src/AsmResolver.PE/Platforms/Amd64Platform.cs)
- [src/AsmResolver.PE/Platforms/Arm32Platform.cs](src/AsmResolver.PE/Platforms/Arm32Platform.cs)
- [src/AsmResolver.PE/Platforms/Arm64Platform.cs](src/AsmResolver.PE/Platforms/Arm64Platform.cs)
- [src/AsmResolver.PE/Platforms/GenericPlatform.cs](src/AsmResolver.PE/Platforms/GenericPlatform.cs)
- [src/AsmResolver.PE/Platforms/I386Platform.cs](src/AsmResolver.PE/Platforms/I386Platform.cs)
- [src/AsmResolver.PE/Platforms/Platform.cs](src/AsmResolver.PE/Platforms/Platform.cs)
- [src/AsmResolver.PE/Relocations/RelocatableSegment.cs](src/AsmResolver.PE/Relocations/RelocatableSegment.cs)
- [src/AsmResolver/OffsetRange.cs](src/AsmResolver/OffsetRange.cs)
- [test/AsmResolver.DotNet.Tests/Builder/BlobStreamBufferTest.cs](test/AsmResolver.DotNet.Tests/Builder/BlobStreamBufferTest.cs)
- [test/AsmResolver.DotNet.Tests/Builder/CilMethodBodySerializerTest.cs](test/AsmResolver.DotNet.Tests/Builder/CilMethodBodySerializerTest.cs)
- [test/AsmResolver.DotNet.Tests/Builder/GuidStreamBufferTest.cs](test/AsmResolver.DotNet.Tests/Builder/GuidStreamBufferTest.cs)
- [test/AsmResolver.DotNet.Tests/Builder/ManagedPEImageBuilderTest.cs](test/AsmResolver.DotNet.Tests/Builder/ManagedPEImageBuilderTest.cs)
- [test/AsmResolver.DotNet.Tests/Builder/StringsStreamBufferTest.cs](test/AsmResolver.DotNet.Tests/Builder/StringsStreamBufferTest.cs)
- [test/AsmResolver.DotNet.Tests/Builder/TokenMappingTest.cs](test/AsmResolver.DotNet.Tests/Builder/TokenMappingTest.cs)
- [test/AsmResolver.DotNet.Tests/Builder/TokenPreservation/AssemblyRefTokenPreservationTest.cs](test/AsmResolver.DotNet.Tests/Builder/TokenPreservation/AssemblyRefTokenPreservationTest.cs)
- [test/AsmResolver.DotNet.Tests/Builder/TokenPreservation/EventTokenPreservationTest.cs](test/AsmResolver.DotNet.Tests/Builder/TokenPreservation/EventTokenPreservationTest.cs)
- [test/AsmResolver.DotNet.Tests/Builder/TokenPreservation/FieldTokenPreservationTest.cs](test/AsmResolver.DotNet.Tests/Builder/TokenPreservation/FieldTokenPreservationTest.cs)
- [test/AsmResolver.DotNet.Tests/Builder/TokenPreservation/MemberRefTokenPreservationTest.cs](test/AsmResolver.DotNet.Tests/Builder/TokenPreservation/MemberRefTokenPreservationTest.cs)
- [test/AsmResolver.DotNet.Tests/Builder/TokenPreservation/MethodTokenPreservationTest.cs](test/AsmResolver.DotNet.Tests/Builder/TokenPreservation/MethodTokenPreservationTest.cs)
- [test/AsmResolver.DotNet.Tests/Builder/TokenPreservation/ParameterTokenPreservationTest.cs](test/AsmResolver.DotNet.Tests/Builder/TokenPreservation/ParameterTokenPreservationTest.cs)
- [test/AsmResolver.DotNet.Tests/Builder/TokenPreservation/TokenPreservationTestBase.cs](test/AsmResolver.DotNet.Tests/Builder/TokenPreservation/TokenPreservationTestBase.cs)
- [test/AsmResolver.DotNet.Tests/Builder/TokenPreservation/TypeDefTokenPreservationTest.cs](test/AsmResolver.DotNet.Tests/Builder/TokenPreservation/TypeDefTokenPreservationTest.cs)
- [test/AsmResolver.DotNet.Tests/Builder/TokenPreservation/TypeRefTokenPreservationTest.cs](test/AsmResolver.DotNet.Tests/Builder/TokenPreservation/TypeRefTokenPreservationTest.cs)
- [test/AsmResolver.DotNet.Tests/Builder/UserStringsStreamBufferTest.cs](test/AsmResolver.DotNet.Tests/Builder/UserStringsStreamBufferTest.cs)
- [test/AsmResolver.DotNet.Tests/Code/Cil/CilInstructionExtensionsTest.cs](test/AsmResolver.DotNet.Tests/Code/Cil/CilInstructionExtensionsTest.cs)
- [test/AsmResolver.DotNet.Tests/Code/Cil/CilMethodBodyTest.cs](test/AsmResolver.DotNet.Tests/Code/Cil/CilMethodBodyTest.cs)
- [test/AsmResolver.DotNet.Tests/Code/Native/NativeMethodBodyTest.cs](test/AsmResolver.DotNet.Tests/Code/Native/NativeMethodBodyTest.cs)
- [test/AsmResolver.DotNet.Tests/Resources/HelloWorld.UnusualNestedTypeRefOrder.exe](test/AsmResolver.DotNet.Tests/Resources/HelloWorld.UnusualNestedTypeRefOrder.exe)
- [test/AsmResolver.DotNet.Tests/Resources/HelloWorld_NoUSStream.exe](test/AsmResolver.DotNet.Tests/Resources/HelloWorld_NoUSStream.exe)
- [test/AsmResolver.DotNet.Tests/TokenAllocatorTest.cs](test/AsmResolver.DotNet.Tests/TokenAllocatorTest.cs)
- [test/AsmResolver.PE.Tests/Code/AddressFixupTest.cs](test/AsmResolver.PE.Tests/Code/AddressFixupTest.cs)
- [test/AsmResolver.PE.Tests/DotNet/StrongName/StrongNamePublicKeyTest.cs](test/AsmResolver.PE.Tests/DotNet/StrongName/StrongNamePublicKeyTest.cs)
- [test/AsmResolver.PE.Tests/Resources/HelloWorld.Arm64.exe](test/AsmResolver.PE.Tests/Resources/HelloWorld.Arm64.exe)
- [test/AsmResolver.Tests/OffsetRangeTest.cs](test/AsmResolver.Tests/OffsetRangeTest.cs)
- [test/TestBinaries/DotNet/Directory.Build.props](test/TestBinaries/DotNet/Directory.Build.props)

</details>



This page documents how AsmResolver constructs Portable Executable (PE) files from .NET assemblies. It covers the PE image building pipeline, key components involved in the process, and how to customize the building behavior.

## Overview of PE Building

AsmResolver provides a flexible architecture for converting high-level .NET metadata models (like `ModuleDefinition`, `TypeDefinition`, etc.) into PE files. The building process handles everything from metadata tables to PE headers, sections, and imports.

Title: PE Building Process Overview
```mermaid
flowchart LR
    A["ModuleDefinition"] --> B["IPEImageBuilder.CreateImage()"]
    B --> C["PEImage"]
    C --> D["PEFile.Write()"]
    D --> E["PE File on Disk"]

    subgraph "PE Building Pipeline"
        B
        F["ManagedPEImageBuilder"] --> G["DotNetDirectoryFactory"]
        G --> H["DotNetDirectoryBuffer"]
        H --> I["MetadataBuffer"]
    end
```

Sources: 
- [src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs:79-145]()
- [src/AsmResolver.DotNet/Builder/IDotNetDirectoryFactory.cs:19-21]()

## The PE Building Process

### High-Level Architecture

Title: PE Building Architecture
```mermaid
classDiagram
    class IPEImageBuilder {
        <<interface>>
        +CreateImage(ModuleDefinition) PEImageBuildResult
    }
    
    class ManagedPEImageBuilder {
        +IDotNetDirectoryFactory DotNetDirectoryFactory
        +IErrorListener ErrorListener
        +CreateImage(ModuleDefinition) PEImageBuildResult
    }
    
    class DotNetDirectoryFactory {
        +MetadataBuilderFlags MetadataBuilderFlags
        +IMethodBodySerializer MethodBodySerializer
        +CreateDotNetDirectory(ModuleDefinition, INativeSymbolsProvider, IErrorListener) DotNetDirectoryBuildResult
    }
    
    class DotNetDirectoryBuffer {
        +ModuleDefinition Module
        +IMetadataBuffer Metadata
        +DotNetResourcesDirectoryBuffer Resources
        +VTableFixupsBuffer VTableFixups
        +DefineModule(ModuleDefinition)
        +DefineTypes(IEnumerable~TypeDefinition~)
        +DefineFields(IEnumerable~FieldDefinition~)
        +DefineMethods(IEnumerable~MethodDefinition~)
        +CreateDirectory() DotNetDirectoryBuildResult
    }

    IPEImageBuilder <|-- ManagedPEImageBuilder
    ManagedPEImageBuilder --> DotNetDirectoryFactory : uses
    DotNetDirectoryFactory --> DotNetDirectoryBuffer : creates
```

Sources:
- [src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs:12-146]()
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs:19-75]()
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs:19-111]()

### Detailed Building Flow

The PE building process involves several key steps that transform a high-level `ModuleDefinition` into a PE file:

1. **Create PEImage skeleton**: Initialize a new `PEImage` with basic characteristics from the module [src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs:89-98]().
2. **Discover members**: Find all type, method, field, property, and event definitions [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs:78-78]().
3. **Build metadata**: Construct metadata tables and streams via `DotNetDirectoryBuffer` [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs:81-127]().
4. **Populate resources**: Add managed resources [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs:121-123]().
5. **Add imports and exports**: Set up necessary native imports/exports [src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs:110-126]().
6. **Finalize PE structure**: Arrange sections and finalize PE headers.

Title: Detailed PE Building Flow
```mermaid
flowchart TD
    A["ModuleDefinition"] --> B["ManagedPEImageBuilder.CreateImage()"]
    B --> C["Create PEImage skeleton"]
    C --> D["DotNetDirectoryFactory.CreateDotNetDirectory()"]
    D --> E["MemberDiscoverer.DiscoverMembersInModule()"]
    E --> F["Create DotNetDirectoryBuffer"]
    
    subgraph "Metadata Building"
        F --> G["DefineModule"]
        G --> H["DefineTypes"]
        H --> I["DefineMethods"]
        I --> J["DefineFields, DefineProperties, etc."]
        J --> K["FinalizeTypes"]
        K --> L["DefineManifestResources"]
        L --> M["FinalizeModule"]
    end
    
    M --> N["DotNetDirectoryBuffer.CreateDirectory()"]
    N --> O["Add native imports/exports/relocations"]
    O --> P["Return PEImageBuildResult"]
```

Sources:
- [src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs:79-145]()
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs:72-152]()
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs:141-161]()
- [src/AsmResolver.DotNet/Builder/Discovery/MemberDiscoverer.cs:74-104]()

## Key Components

### ManagedPEImageBuilder

The `ManagedPEImageBuilder` class is the main entry point for building PE images. It implements the `IPEImageBuilder` interface and orchestrates the process.

Title: ManagedPEImageBuilder Workflow
```mermaid
sequenceDiagram
    participant Client
    participant ManagedPEImageBuilder
    participant DotNetDirectoryFactory
    participant NativeSymbolsProvider
    participant PEImage
    
    Client->>ManagedPEImageBuilder: CreateImage(module)
    ManagedPEImageBuilder->>PEImage: new PEImage()
    ManagedPEImageBuilder->>NativeSymbolsProvider: new NativeSymbolsProvider()
    ManagedPEImageBuilder->>DotNetDirectoryFactory: CreateDotNetDirectory(module, symbols, errors)
    DotNetDirectoryFactory-->>ManagedPEImageBuilder: result (directory, tokenMapping)
    ManagedPEImageBuilder->>PEImage: DotNetDirectory = result.Directory
    ManagedPEImageBuilder->>PEImage: Add imports from symbolProvider
    ManagedPEImageBuilder->>PEImage: Add exports from symbolProvider
    ManagedPEImageBuilder->>PEImage: Add relocations from symbolProvider
    ManagedPEImageBuilder->>PEImage: Copy debug data
    ManagedPEImageBuilder-->>Client: PEImageBuildResult
```

Sources:
- [src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs:79-145]()

### DotNetDirectoryFactory

The `DotNetDirectoryFactory` class creates the .NET metadata directory. It manages the high-level order of metadata creation and handles the discovery of members via `MemberDiscoverer` [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs:78-78](). It also manages `MethodBodySerializer` [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs:38-41]() and strong-name signing requirements [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs:129-134]().

### DotNetDirectoryBuffer

The `DotNetDirectoryBuffer` class is a mutable buffer for building a .NET data directory. It maintains a `TokenMapping` [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs:21-21]() to track assigned `MetadataToken` values for all members.

The buffer handles:
- **Coded Indices**: Encoding tokens into coded indices like `TypeDefOrRef` or `HasCustomAttribute` [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.CodedIndices.cs:60-76]().
- **Token Allocation**: Assigning tokens to types, methods, and fields [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.TokenProvider.cs:37-161]().
- **Method Body Serialization**: Using an `IMethodBodySerializer` to convert CIL into raw bytes [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs:58-61]().

Sources:
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs:19-45]()
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.MemberTree.cs:13-164]()

### Method Body Serialization

The `CilMethodBodySerializer` converts `CilMethodBody` objects into `CilRawMethodBody` segments [src/AsmResolver.DotNet/Code/Cil/CilMethodBodySerializer.cs:14-111](). It supports a "Fast Path" for reassembling method bodies that haven't changed, preserving existing tokens where possible [src/AsmResolver.DotNet/Code/Cil/CilMethodBodySerializer.cs:113-145]().

Title: Method Body Serialization Logic
```mermaid
flowchart TD
    A["CilMethodBodySerializer.SerializeMethodBody()"] --> B{ForceFullReassemble?}
    B -- No --> C{Is SerializedCilMethodBody and Uninitialized?}
    C -- Yes --> D["FastPatchMethodBody()"]
    C -- No --> E["BuildMethodBody()"]
    B -- Yes --> E
    D --> F["FastCilReassembler.RewriteCode()"]
    E --> G["CilAssembler.Assemble()"]
```

Sources:
- [src/AsmResolver.DotNet/Code/Cil/CilMethodBodySerializer.cs:94-111]()
- [src/AsmResolver.DotNet/Code/Cil/CilMethodBodySerializer.cs:113-145]()

## Customizing the Building Process

### MetadataBuilderFlags

The `MetadataBuilderFlags` enum provides options to customize the metadata building process, particularly for preserving information from existing metadata.

| Flag | Description |
|------|-------------|
| `PreserveBlobIndices` | Preserve indices into the #Blob stream [src/AsmResolver.DotNet/Builder/MetadataBuilderFlags.cs:20-20](). |
| `PreserveTableIndices` | Preserve indices in all metadata tables [src/AsmResolver.DotNet/Builder/MetadataBuilderFlags.cs:122-126](). |
| `PreserveStreamOrder` | Preserve unconventional metadata stream order [src/AsmResolver.DotNet/Builder/MetadataBuilderFlags.cs:138-138](). |
| `NoStringsStreamOptimization` | Disable string suffix deduplication [src/AsmResolver.DotNet/Builder/MetadataBuilderFlags.cs:157-157](). |

Sources:
- [src/AsmResolver.DotNet/Builder/MetadataBuilderFlags.cs:9-177]()

### Member Discovery and Preservation

The `MemberDiscoverer` collects members while optionally preserving their original Relative Index (RID) if `PreserveTableIndices` is set [src/AsmResolver.DotNet/Builder/Discovery/MemberDiscoverer.cs:74-104](). It uses placeholders to fill gaps in tables to maintain specific RIDs [src/AsmResolver.DotNet/Builder/Discovery/MemberDiscoverer.cs:101-101]().

Sources:
- [src/AsmResolver.DotNet/Builder/Discovery/MemberDiscoverer.cs:14-104]()

## Summary

The PE building process in AsmResolver is a multi-stage pipeline:
1. **Discovery**: Identifying all members and their required tokens.
2. **Definition**: Allocating metadata rows and tokens in `DotNetDirectoryBuffer`.
3. **Serialization**: Converting high-level code (CIL/Native) and signatures into binary blobs.
4. **Finalization**: Sorting tables, computing offsets, and generating the final `PEImage`.

Sources:
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs:72-152]()
- [src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs:79-145]()

---

# Page: Member Cloning

# Member Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AsmResolver.DotNet/Cloning/AssignTokensClonerListener.cs](src/AsmResolver.DotNet/Cloning/AssignTokensClonerListener.cs)
- [src/AsmResolver.DotNet/Cloning/CallbackClonerListener.cs](src/AsmResolver.DotNet/Cloning/CallbackClonerListener.cs)
- [src/AsmResolver.DotNet/Cloning/CloneContextAwareReferenceImporter.cs](src/AsmResolver.DotNet/Cloning/CloneContextAwareReferenceImporter.cs)
- [src/AsmResolver.DotNet/Cloning/IMemberClonerListener.cs](src/AsmResolver.DotNet/Cloning/IMemberClonerListener.cs)
- [src/AsmResolver.DotNet/Cloning/InjectTypeClonerListener.cs](src/AsmResolver.DotNet/Cloning/InjectTypeClonerListener.cs)
- [src/AsmResolver.DotNet/Cloning/MemberCloneContext.cs](src/AsmResolver.DotNet/Cloning/MemberCloneContext.cs)
- [src/AsmResolver.DotNet/Cloning/MemberCloneResult.cs](src/AsmResolver.DotNet/Cloning/MemberCloneResult.cs)
- [src/AsmResolver.DotNet/Cloning/MemberCloner.Fields.cs](src/AsmResolver.DotNet/Cloning/MemberCloner.Fields.cs)
- [src/AsmResolver.DotNet/Cloning/MemberCloner.Methods.cs](src/AsmResolver.DotNet/Cloning/MemberCloner.Methods.cs)
- [src/AsmResolver.DotNet/Cloning/MemberCloner.Semantics.cs](src/AsmResolver.DotNet/Cloning/MemberCloner.Semantics.cs)
- [src/AsmResolver.DotNet/Cloning/MemberCloner.cs](src/AsmResolver.DotNet/Cloning/MemberCloner.cs)
- [src/AsmResolver.DotNet/Cloning/MemberClonerListener.cs](src/AsmResolver.DotNet/Cloning/MemberClonerListener.cs)
- [src/AsmResolver.DotNet/Cloning/MemberClonerListenerList.cs](src/AsmResolver.DotNet/Cloning/MemberClonerListenerList.cs)
- [src/AsmResolver.DotNet/DotNetFxAssemblyResolver.cs](src/AsmResolver.DotNet/DotNetFxAssemblyResolver.cs)
- [test/AsmResolver.DotNet.Tests/Cloning/MetadataClonerTest.cs](test/AsmResolver.DotNet.Tests/Cloning/MetadataClonerTest.cs)

</details>



## Overview

Member Cloning in AsmResolver provides a powerful mechanism for deep-copying metadata members from one .NET module to another. This process handles the complexities of copying types, methods, fields, properties, and events while maintaining their structure and fixing up references between them.

For importing references without performing a deep copy, see [Reference Importing](5.3).

Sources: [src/AsmResolver.DotNet/Cloning/MemberCloner.cs:8-16]()

## Core Concepts

The member cloning system maintains a mapping between original members and their cloned counterparts. When multiple members are cloned in a single operation, any references between them are automatically updated to point to the cloned versions rather than the originals.

### Cloneable Members

The following types of members can be cloned:

| Member Type      | Description                                  | Implementation                                   |
|------------------|----------------------------------------------|-------------------------------------------------|
| `TypeDefinition`   | Class, interface, struct, or enum definition | [src/AsmResolver.DotNet/Cloning/MemberCloner.cs:154-197]() |
| `MethodDefinition` | Method implementation                       | [src/AsmResolver.DotNet/Cloning/MemberCloner.Methods.cs:11-43]() |
| `FieldDefinition`  | Field declaration                           | [src/AsmResolver.DotNet/Cloning/MemberCloner.Fields.cs:7-37]() |
| `PropertyDefinition` | Property with getters/setters             | [src/AsmResolver.DotNet/Cloning/MemberCloner.Semantics.cs:7-43]() |
| `EventDefinition`  | Event with add/remove methods               | [src/AsmResolver.DotNet/Cloning/MemberCloner.Semantics.cs:45-80]() |

Sources: [src/AsmResolver.DotNet/Cloning/MemberCloner.cs:113-121]()

### Clone Context

The `MemberCloneContext` serves as the workspace for the cloning operation, maintaining:
- The target `ModuleDefinition` to clone into.
- A `CloneContextAwareReferenceImporter` for handling external references.
- A mapping of original members to their cloned counterparts (`ClonedMembers`).
- A type-specific mapping used for signature-based resolution (`ClonedTypes`).

Sources: [src/AsmResolver.DotNet/Cloning/MemberCloneContext.cs:10-65]()

## Member Cloning Architecture

The following diagram maps the high-level cloning components to their specific code entities.

```mermaid
classDiagram
    class MemberCloner {
        -ModuleDefinition _targetModule
        -MemberClonerListenerList _listeners
        -HashSet<TypeDefinition> _typesToClone
        -HashSet<MethodDefinition> _methodsToClone
        -HashSet<FieldDefinition> _fieldsToClone
        -HashSet<PropertyDefinition> _propertiesToClone
        -HashSet<EventDefinition> _eventsToClone
        +Include(IMemberDefinition member)
        +Clone() MemberCloneResult
    }

    class MemberCloneContext {
        +ModuleDefinition Module
        +CloneContextAwareReferenceImporter Importer
        +IDictionary<IMemberDescriptor, IMemberDescriptor> ClonedMembers
        +IDictionary<ITypeDescriptor, ITypeDescriptor> ClonedTypes
    }

    class CloneContextAwareReferenceImporter {
        -MemberCloneContext _context
        +ImportType(TypeDefinition type)
        +ImportField(IFieldDescriptor field)
        +ImportMethod(IMethodDefOrRef method)
    }

    class MemberCloneResult {
        -IDictionary<IMemberDescriptor, IMemberDescriptor> _clonedMembers
        +ICollection<TypeDefinition> ClonedTopLevelTypes
        +ContainsClonedMember(IMemberDescriptor originalMember)
        +GetClonedMember<T>(T originalMember)
    }

    class IMemberClonerListener {
        <<interface>>
        +OnClonedMember(IMemberDefinition original, IMemberDefinition cloned)
        +OnClonedType(TypeDefinition original, TypeDefinition cloned)
        +OnClonedMethod(MethodDefinition original, MethodDefinition cloned)
        +OnClonedField(FieldDefinition original, FieldDefinition cloned)
        +OnClonedProperty(PropertyDefinition original, PropertyDefinition cloned)
        +OnClonedEvent(EventDefinition original, EventDefinition cloned)
    }

    MemberCloner -- MemberCloneContext : "creates"
    MemberCloner -- MemberCloneResult : "produces"
    MemberCloner -- IMemberClonerListener : "notifies"
    MemberCloneContext -- CloneContextAwareReferenceImporter : "uses"
    MemberCloneResult -- MemberCloneContext : "gets data from"
```

Sources: 
- [src/AsmResolver.DotNet/Cloning/MemberCloner.cs:16-93]()
- [src/AsmResolver.DotNet/Cloning/MemberCloneContext.cs:10-66]()
- [src/AsmResolver.DotNet/Cloning/MemberCloneResult.cs:9-66]()
- [src/AsmResolver.DotNet/Cloning/CloneContextAwareReferenceImporter.cs:7-65]()

## Member Cloning Process

The cloning process is split into two phases: stub creation (to populate the lookup maps) and deep copying (to populate the bodies and metadata of those stubs).

```mermaid
flowchart TD
    A["MemberCloner.Clone()"] --> B["Create MemberCloneContext"]
    B --> C["Phase 1: Create Stubs"]
    C --> D["Phase 2: Deep Copy"]
    D --> E["Return MemberCloneResult"]

    subgraph "Phase 1: Create Stubs"
        C1["CreateTypeStubs(context)"] --> C2["CreateMethodStubs(context)"]
        C2 --> C3["CreateFieldStubs(context)"]
    end

    subgraph "Phase 2: Deep Copy"
        D1["DeepCopyTypes(context)"] --> D2["DeepCopyMethods(context)"]
        D2 --> D3["DeepCopyFields(context)"]
        D3 --> D4["DeepCopyProperties(context)"]
        D4 --> D5["DeepCopyEvents(context)"]
    end

    C --> C1
    D --> D1
```

Sources: 
- [src/AsmResolver.DotNet/Cloning/MemberCloner.cs:320-328]()
- [src/AsmResolver.DotNet/Cloning/MemberCloner.cs:330-336]()
- [src/AsmResolver.DotNet/Cloning/MemberCloner.cs:353-360]()

## Using MemberCloner

### Basic Usage

The typical usage pattern involves:
1. Creating a `MemberCloner` with a target `ModuleDefinition`.
2. Including members to clone via `Include`.
3. Calling `Clone()` to perform the cloning.
4. Using the returned `MemberCloneResult` to access cloned members.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant MC as "MemberCloner"
    participant CT as "Target Module"
    participant CR as "MemberCloneResult"
    
    App->>CT: Create/Get target module
    App->>MC: new MemberCloner(targetModule)
    App->>MC: Include(memberToClone)
    App->>MC: Clone()
    MC->>MC: Create member stubs
    MC->>MC: Deep copy members
    MC->>CR: Create result
    MC->>App: Return result
    App->>CR: GetClonedMember(originalMember)
    CR->>App: clonedMember
    App->>CT: Add top-level types
```

### Including Members

The `MemberCloner` provides several `Include` methods for specifying which members to clone. By default, including a `TypeDefinition` includes all its nested types recursively.

| Method | Description |
|--------|-------------|
| `Include(IMemberDefinition)` | Includes a single member. |
| `Include(IMemberDefinition, bool)` | Control whether to include nested types if the member is a `TypeDefinition`. |
| `Include(params IMemberDefinition[])` | Includes multiple members at once. |
| `Include(IEnumerable<IMemberDefinition>)` | Includes a collection of members. |

Sources: 
- [src/AsmResolver.DotNet/Cloning/MemberCloner.cs:96-147]()

### Working with Clone Results

The `MemberCloneResult` provides methods to access the cloned members:

```csharp
// Check if a member was cloned
bool wasCloned = result.ContainsClonedMember(originalMember);

// Get the cloned version of a member
TypeDefinition clonedType = result.GetClonedMember(originalType);

// Access all top-level cloned types (useful for adding to target module)
foreach (var type in result.ClonedTopLevelTypes)
{
    targetModule.TopLevelTypes.Add(type);
}
```

Sources:
- [src/AsmResolver.DotNet/Cloning/MemberCloneResult.cs:52-65]()
- [test/AsmResolver.DotNet.Tests/Cloning/MetadataClonerTest.cs:120-150]()

## Type References and Resolution

A key aspect of the cloning process is how references between members are handled. This is managed by the `CloneContextAwareReferenceImporter`.

1. **Internal References**: When a cloned member references another member that is also part of the current cloning batch, the reference is updated to point to the cloned version.
2. **External References**: When a cloned member references a member not included in the batch, the reference is imported into the target module via standard `ReferenceImporter` logic.

```mermaid
flowchart TD
    A["Member references another member"] --> B{"Is referenced member in ClonedMembers map?"}
    B -->|Yes| C["Return Cloned Member"]
    B -->|No| D["Base ReferenceImporter.Import..."]
    
    subgraph "CloneContextAwareReferenceImporter"
        B
        C
        D
    end
```

Sources:
- [src/AsmResolver.DotNet/Cloning/CloneContextAwareReferenceImporter.cs:27-64]()
- [src/AsmResolver.DotNet/Cloning/MemberCloner.cs:12-15]()

## Components That Get Cloned

The cloning process performs a deep copy of various metadata components:

### For Types
- Base type references and Interface implementations.
- Custom attributes, Generic parameters, and Security declarations.
- Class layout (packing size and class size).

### For Methods
- Parameter definitions (including names, attributes, and constants).
- `CilMethodBody` (including instructions, exception handlers, and local variables).
- Implementation map (P/Invoke data).

### For Fields
- `FieldRva` (initialization data), handled by `IFieldRvaCloner`.
- Constant values and Marshal descriptors.
- Field offsets for explicit layout.

### For Properties and Events
- `MethodSemantics` (associating getter/setter or add/remove methods).

Sources:
- [src/AsmResolver.DotNet/Cloning/MemberCloner.cs:366-411]()
- [src/AsmResolver.DotNet/Cloning/MemberCloner.Methods.cs:54-79]()
- [src/AsmResolver.DotNet/Cloning/MemberCloner.Fields.cs:39-59]()
- [src/AsmResolver.DotNet/Cloning/MemberCloner.Semantics.cs:27-42](), [src/AsmResolver.DotNet/Cloning/MemberCloner.Semantics.cs:65-79]()

## Advanced Features

### Listener System

The `MemberCloner` includes a listener system that allows registering callbacks for various cloning events.

- `IMemberClonerListener`: Interface for receiving callbacks after a member is cloned.
- `MemberClonerListener`: Abstract base class with empty virtual methods.
- `AssignTokensClonerListener`: Preemptively assigns metadata tokens using the target module's `TokenAllocator`.
- `InjectTypeClonerListener`: Automatically adds cloned top-level types to the target module's `TopLevelTypes` collection.

Sources:
- [src/AsmResolver.DotNet/Cloning/IMemberClonerListener.cs:6-44]()
- [src/AsmResolver.DotNet/Cloning/AssignTokensClonerListener.cs:7-33]()
- [src/AsmResolver.DotNet/Cloning/InjectTypeClonerListener.cs:9-34]()

### Customizing the Reference Importer

The `MemberCloner` allows providing a custom reference importer factory to control how references are imported. This is passed via the constructor.

```csharp
public MemberCloner(ModuleDefinition targetModule,
    Func<MemberCloneContext, CloneContextAwareReferenceImporter>? importerFactory)
```

Sources:
- [src/AsmResolver.DotNet/Cloning/MemberCloner.cs:42-46](), [src/AsmResolver.DotNet/Cloning/MemberCloner.cs:72-82]()
- [src/AsmResolver.DotNet/Cloning/MemberCloneContext.cs:26-32]()

### Field RVA Cloning

For fields with initialization data (Field RVA), the `MemberCloner` uses an `IFieldRvaCloner`. The default implementation is `FieldRvaCloner`, but it can be replaced via the `FieldRvaCloner` property.

Sources:
- [src/AsmResolver.DotNet/Cloning/MemberCloner.cs:88-92]()
- [src/AsmResolver.DotNet/Cloning/MemberCloner.Fields.cs:56-56]()

---

# Page: Reference Importing

# Reference Importing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/toc.yml](docs/api/toc.yml)
- [docs/guides/dotnet/advanced-module-reading.md](docs/guides/dotnet/advanced-module-reading.md)
- [docs/guides/dotnet/basics.md](docs/guides/dotnet/basics.md)
- [docs/guides/dotnet/bundles.md](docs/guides/dotnet/bundles.md)
- [docs/guides/dotnet/cloning.md](docs/guides/dotnet/cloning.md)
- [docs/guides/dotnet/dynamic-methods.md](docs/guides/dotnet/dynamic-methods.md)
- [docs/guides/dotnet/managed-method-bodies.md](docs/guides/dotnet/managed-method-bodies.md)
- [docs/guides/dotnet/metadata-definitions.md](docs/guides/dotnet/metadata-definitions.md)
- [docs/guides/dotnet/metadata-references.md](docs/guides/dotnet/metadata-references.md)
- [docs/guides/dotnet/metadata-signatures.md](docs/guides/dotnet/metadata-signatures.md)
- [docs/guides/dotnet/runtime-contexts.md](docs/guides/dotnet/runtime-contexts.md)
- [docs/guides/dotnet/type-memory-layout.md](docs/guides/dotnet/type-memory-layout.md)
- [docs/guides/toc.yml](docs/guides/toc.yml)
- [src/AsmResolver.DotNet.Dynamic/DynamicCilOperandResolver.cs](src/AsmResolver.DotNet.Dynamic/DynamicCilOperandResolver.cs)
- [src/AsmResolver.DotNet.Dynamic/DynamicMethodDefinition.cs](src/AsmResolver.DotNet.Dynamic/DynamicMethodDefinition.cs)
- [src/AsmResolver.DotNet.Dynamic/DynamicMethodHelper.cs](src/AsmResolver.DotNet.Dynamic/DynamicMethodHelper.cs)
- [src/AsmResolver.DotNet.Dynamic/DynamicTypeSignatureReader.cs](src/AsmResolver.DotNet.Dynamic/DynamicTypeSignatureReader.cs)
- [src/AsmResolver.DotNet.Dynamic/FieldReader.cs](src/AsmResolver.DotNet.Dynamic/FieldReader.cs)
- [src/AsmResolver.DotNet/Code/Cil/PhysicalCilOperandResolver.cs](src/AsmResolver.DotNet/Code/Cil/PhysicalCilOperandResolver.cs)
- [src/AsmResolver.DotNet/ReferenceImporter.cs](src/AsmResolver.DotNet/ReferenceImporter.cs)
- [src/AsmResolver.DotNet/RequiresUnreferencedCodeAttribute.cs](src/AsmResolver.DotNet/RequiresUnreferencedCodeAttribute.cs)
- [test/AsmResolver.DotNet.Dynamic.Tests/DynamicMethodDefinitionTest.cs](test/AsmResolver.DotNet.Dynamic.Tests/DynamicMethodDefinitionTest.cs)
- [test/AsmResolver.DotNet.Tests/ReferenceImporterTest.cs](test/AsmResolver.DotNet.Tests/ReferenceImporterTest.cs)
- [test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Methods/TDynamicMethod.cs](test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Methods/TDynamicMethod.cs)

</details>



## Purpose and Scope

This document explains the reference importing mechanism in AsmResolver, which is a crucial component for working with references between .NET assemblies. Reference importing enables you to correctly create references to members defined in external .NET modules when building or modifying assemblies.

The `ReferenceImporter` class provides functionality to import various metadata entities such as types, methods, fields, and their signatures from external modules into a target module. This process ensures proper metadata representation and resolution of cross-assembly references.

For information about cloning entire members between assemblies, see [Member Cloning](5.2).

Sources: [src/AsmResolver.DotNet/ReferenceImporter.cs:8-11]()

## Reference Importing Overview

Reference importing enables your code to reference types and members from other assemblies. Without proper importing, metadata references would be incorrect, leading to runtime errors when trying to resolve types and members.

### Data Flow: External to Target Module

```mermaid
flowchart TD
    subgraph "External Metadata Space"
        ExternalModule["ModuleDefinition (External)"]
        TypeDefs["TypeDefinition"]
        MethodDefs["MethodDefinition"]
        FieldDefs["FieldDefinition"]
    end
    
    subgraph "Code Entity Space"
        Importer["ReferenceImporter (TargetModule)"]
    end

    subgraph "Target Metadata Space"
        TargetModule["ModuleDefinition (Target)"]
        TypeRefs["TypeReference / TypeSpecification"]
        MethodRefs["MemberReference / MethodSpecification"]
        FieldRefs["MemberReference"]
    end

    ExternalModule --> TypeDefs
    ExternalModule --> MethodDefs
    ExternalModule --> FieldDefs
    
    TypeDefs --> |"ImportType()"| Importer
    MethodDefs --> |"ImportMethod()"| Importer
    FieldDefs --> |"ImportField()"| Importer
    
    Importer --> |"Creates/Finds"| TypeRefs
    Importer --> |"Creates/Finds"| MethodRefs
    Importer --> |"Creates/Finds"| FieldRefs
    
    TypeRefs -.-> |"Added to"| TargetModule
    MethodRefs -.-> |"Added to"| TargetModule
    FieldRefs -.-> |"Added to"| TargetModule
```

Sources: [src/AsmResolver.DotNet/ReferenceImporter.cs:8-30](), [src/AsmResolver.DotNet/ReferenceImporter.cs:149-159](), [src/AsmResolver.DotNet/ReferenceImporter.cs:400-410]()

## The ReferenceImporter Class

The `ReferenceImporter` class is the core component for handling reference imports. It takes a target module in its constructor and provides methods for importing various types of metadata elements.

```mermaid
classDiagram
    class ReferenceImporter {
        +ReferenceImporter(ModuleDefinition module)
        +ModuleDefinition TargetModule
        +IResolutionScope ImportScope(IResolutionScope)
        +IImplementation ImportImplementation(IImplementation)
        +ITypeDefOrRef ImportType(ITypeDefOrRef)
        +TypeSignature ImportTypeSignature(TypeSignature)
        +IMethodDescriptor ImportMethod(IMethodDescriptor)
        +IFieldDescriptor ImportField(IFieldDescriptor)
        +MethodSignature ImportMethodSignature(MethodSignature)
        +FieldSignature ImportFieldSignature(FieldSignature)
    }
    
    class ITypeSignatureVisitor {
        <<interface>>
        +TypeSignature VisitArrayType(ArrayTypeSignature)
        +TypeSignature VisitByReferenceType(ByReferenceTypeSignature)
        +TypeSignature VisitCorLibType(CorLibTypeSignature)
        +TypeSignature VisitGenericInstanceType(GenericInstanceTypeSignature)
    }
    
    ReferenceImporter --|> ITypeSignatureVisitor
```

The `ReferenceImporter` implements the `ITypeSignatureVisitor<TypeSignature>` interface, allowing it to handle the import of various types of type signatures through the visitor pattern.

Sources: [src/AsmResolver.DotNet/ReferenceImporter.cs:11-22](), [src/AsmResolver.DotNet/ReferenceImporter.cs:679-749]()

## Import Process

The reference importing process follows a consistent pattern across all types of imports to maintain referential integrity and avoid duplicate metadata entries.

```mermaid
flowchart TD
    Start["Start Import"] --> NullCheck["Check if input is null"]
    NullCheck --> AlreadyImported["IsImportedInModule(TargetModule)"]
    AlreadyImported -- "Yes" --> ReturnSame["Return original instance"]
    AlreadyImported -- "No" --> ExistingRef["Check for existing reference via SignatureComparer"]
    ExistingRef -- "Found" --> ReturnExisting["Return existing reference"]
    ExistingRef -- "Not Found" --> CreateNew["Create new reference (TypeRef/MemberRef)"]
    CreateNew --> AddToTarget["Add to TargetModule collections"]
    AddToTarget --> ReturnNew["Return new reference"]
```

The importer uses a `SignatureComparer` [src/AsmResolver.DotNet/ReferenceImporter.cs:13]() to check if an equivalent reference already exists in the `TargetModule`'s metadata tables (e.g., `AssemblyReferences`, `TypeReferences`).

Sources: [src/AsmResolver.DotNet/ReferenceImporter.cs:37-52](), [src/AsmResolver.DotNet/ReferenceImporter.cs:80-96](), [test/AsmResolver.DotNet.Tests/ReferenceImporterTest.cs:36-47]()

## Supported Import Types

The `ReferenceImporter` supports importing a wide range of .NET metadata elements:

| Category | Supported Types | Import Methods |
|----------|----------------|----------------|
| Resolution Scopes | `AssemblyReference`, `ModuleReference`, `TypeReference` | `ImportScope` |
| Implementations | `AssemblyReference`, `ExportedType`, `FileReference` | `ImportImplementation` |
| Types | `TypeDefinition`, `TypeReference`, `TypeSpecification` | `ImportType` |
| Methods | `MethodDefinition`, `MemberReference`, `MethodSpecification` | `ImportMethod` |
| Fields | `FieldDefinition`, `MemberReference` | `ImportField` |
| Signatures | `TypeSignature`, `MethodSignature`, `FieldSignature` | `ImportTypeSignature`, `ImportMethodSignature` |

Sources: [src/AsmResolver.DotNet/ReferenceImporter.cs:37-73](), [src/AsmResolver.DotNet/ReferenceImporter.cs:149-159](), [src/AsmResolver.DotNet/ReferenceImporter.cs:400-410]()

## Dynamic Method Support

AsmResolver provides specialized support for importing `System.Reflection.Emit.DynamicMethod` objects via the `DynamicMethodDefinition` class.

When a `DynamicMethodDefinition` is created, it uses the module's `DefaultImporter` to bring the dynamic method's signature and instructions into the target module's scope.

```mermaid
flowchart LR
    DM["System.Reflection.Emit.DynamicMethod"] --> DMDef["DynamicMethodDefinition"]
    DMDef --> |"Uses"| Importer["ReferenceImporter"]
    Importer --> |"ImportMethodSignature"| Target["Target Module"]
    Importer --> |"ImportType"| Target
```

Key implementation details for dynamic methods:
- `DynamicMethodDefinition` constructor extracts the underlying `MethodBase` and signature [src/AsmResolver.DotNet.Dynamic/DynamicMethodDefinition.cs:24-40]().
- `DynamicMethodHelper` interprets local variables and exception handlers using the `ReferenceImporter` [src/AsmResolver.DotNet.Dynamic/DynamicMethodHelper.cs:16-31]().
- Operands within the dynamic method's CIL are resolved and imported using `DynamicCilOperandResolver` [src/AsmResolver.DotNet.Dynamic/DynamicMethodDefinition.cs:128-131]().

Sources: [src/AsmResolver.DotNet.Dynamic/DynamicMethodDefinition.cs:24-40](), [src/AsmResolver.DotNet.Dynamic/DynamicMethodHelper.cs:82](), [test/AsmResolver.DotNet.Dynamic.Tests/DynamicMethodDefinitionTest.cs:20-46]()

## Common Use Cases

### Example 1: Importing a Type from Reflection
To import a standard .NET type into a module:
```csharp
var importer = new ReferenceImporter(targetModule);
ITypeDefOrRef importedType = importer.ImportType(typeof(System.Console));
```
Sources: [test/AsmResolver.DotNet.Tests/ReferenceImporterTest.cs:168-177]()

### Example 2: Importing a Method for CIL Injection
When injecting a call to an external method:
```csharp
IMethodDescriptor importedMethod = importer.ImportMethod(externalMethodInfo);
body.Instructions.Add(CilOpCodes.Call, importedMethod);
```
Sources: [docs/guides/dotnet/managed-method-bodies.md:88](), [test/AsmResolver.DotNet.Tests/ReferenceImporterTest.cs:212-222]()

### Example 3: Handling Generic Instantiations
The importer automatically handles `TypeSpecification` and `MethodSpecification` for generics:
```csharp
// Import List<int>
var type = typeof(List<int>);
ITypeDefOrRef imported = importer.ImportType(type); 
// Results in a TypeSpecification with GenericInstanceTypeSignature
```
Sources: [test/AsmResolver.DotNet.Tests/ReferenceImporterTest.cs:194-208]()

## Best Practices

1. **Context Persistence**: Re-use the same `ReferenceImporter` instance for a single `ModuleDefinition` to benefit from internal caching and consistent `SignatureComparer` usage [src/AsmResolver.DotNet/ReferenceImporter.cs:13-22]().
2. **Recursive Imports**: When importing a nested type, the importer automatically imports the declaring type recursively [test/AsmResolver.DotNet.Tests/ReferenceImporterTest.cs:110-120]().
3. **Scope Validation**: Ensure the `TargetModule` is correctly set; the importer uses this to determine if an assembly reference needs to be added to the module's `AssemblyReferences` collection [src/AsmResolver.DotNet/ReferenceImporter.cs:87-93]().

Sources: [src/AsmResolver.DotNet/ReferenceImporter.cs:19-30](), [test/AsmResolver.DotNet.Tests/ReferenceImporterTest.cs:20-24]()

---

# Page: Signature Comparison and Resolution

# Signature Comparison and Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AsmResolver.DotNet/IMetadataResolver.cs](src/AsmResolver.DotNet/IMetadataResolver.cs)
- [src/AsmResolver.DotNet/MethodExtensions.cs](src/AsmResolver.DotNet/MethodExtensions.cs)
- [src/AsmResolver.DotNet/Signatures/GenericContext.cs](src/AsmResolver.DotNet/Signatures/GenericContext.cs)
- [src/AsmResolver.DotNet/Signatures/SignatureComparer.CallingConventionSignature.cs](src/AsmResolver.DotNet/Signatures/SignatureComparer.CallingConventionSignature.cs)
- [src/AsmResolver.DotNet/Signatures/SignatureComparer.MemberReferences.cs](src/AsmResolver.DotNet/Signatures/SignatureComparer.MemberReferences.cs)
- [src/AsmResolver.DotNet/Signatures/SignatureComparer.ResolutionScope.cs](src/AsmResolver.DotNet/Signatures/SignatureComparer.ResolutionScope.cs)
- [src/AsmResolver.DotNet/Signatures/SignatureComparer.TypeDefOrRef.cs](src/AsmResolver.DotNet/Signatures/SignatureComparer.TypeDefOrRef.cs)
- [src/AsmResolver.DotNet/Signatures/SignatureComparer.TypeSignature.cs](src/AsmResolver.DotNet/Signatures/SignatureComparer.TypeSignature.cs)
- [src/AsmResolver.DotNet/Signatures/SignatureComparer.cs](src/AsmResolver.DotNet/Signatures/SignatureComparer.cs)
- [src/AsmResolver.DotNet/Signatures/SignatureComparisonFlags.cs](src/AsmResolver.DotNet/Signatures/SignatureComparisonFlags.cs)
- [test/AsmResolver.DotNet.Tests/Collections/MethodSemanticsCollectionTest.cs](test/AsmResolver.DotNet.Tests/Collections/MethodSemanticsCollectionTest.cs)
- [test/AsmResolver.DotNet.Tests/EventDefinitionTest.cs](test/AsmResolver.DotNet.Tests/EventDefinitionTest.cs)
- [test/AsmResolver.DotNet.Tests/MetadataResolverTest.cs](test/AsmResolver.DotNet.Tests/MetadataResolverTest.cs)
- [test/AsmResolver.DotNet.Tests/MethodDefinitionTest.cs](test/AsmResolver.DotNet.Tests/MethodDefinitionTest.cs)
- [test/AsmResolver.DotNet.Tests/MethodSpecificationTest.cs](test/AsmResolver.DotNet.Tests/MethodSpecificationTest.cs)
- [test/AsmResolver.DotNet.Tests/PropertyDefinitionTest.cs](test/AsmResolver.DotNet.Tests/PropertyDefinitionTest.cs)
- [test/AsmResolver.DotNet.Tests/Signatures/GenericContextTest.cs](test/AsmResolver.DotNet.Tests/Signatures/GenericContextTest.cs)
- [test/AsmResolver.DotNet.Tests/Signatures/SignatureComparerTest.cs](test/AsmResolver.DotNet.Tests/Signatures/SignatureComparerTest.cs)

</details>



## Overview

This document describes the signature comparison and resolution system in AsmResolver, which is essential for comparing .NET metadata components and resolving references between assemblies. While [Reference Importing](5.3) deals with importing references between modules, this system focuses on determining if two signatures are equivalent and resolving references to their definitions.

The signature comparison and resolution system sits at the core of AsmResolver's .NET metadata processing capabilities, enabling operations like member resolution, reference mapping, and type equality verification.

Sources: [src/AsmResolver.DotNet/Signatures/SignatureComparer.cs:1-49](), [src/AsmResolver.DotNet/IMetadataResolver.cs:1-38]()

## SignatureComparer

`SignatureComparer` is the primary class responsible for comparing various .NET metadata elements for structural equality. It implements multiple `IEqualityComparer<T>` interfaces to support different types of metadata components, including types, methods, fields, and assembly descriptors.

### Key Implementation Details
The comparer is implemented as a `partial` class across several files, each specializing in a specific metadata category:
*   **Types**: Handles `ITypeDescriptor`, `TypeDefinition`, `TypeReference`, and `ExportedType` [src/AsmResolver.DotNet/Signatures/SignatureComparer.TypeDefOrRef.cs:6-14]().
*   **Signatures**: Compares `TypeSignature` objects and their specialized variants (e.g., `CorLibTypeSignature`, `GenericInstanceTypeSignature`) [src/AsmResolver.DotNet/Signatures/SignatureComparer.TypeSignature.cs:8-25]().
*   **Members**: Compares `IMethodDescriptor`, `IFieldDescriptor`, and `MethodSpecification` [src/AsmResolver.DotNet/Signatures/SignatureComparer.MemberReferences.cs:6-12]().
*   **Scopes**: Compares `IResolutionScope` and `AssemblyDescriptor` [src/AsmResolver.DotNet/Signatures/SignatureComparer.ResolutionScope.cs:6-10]().

### Signature Comparison Architecture
The following diagram illustrates how `SignatureComparer` bridges high-level metadata interfaces to specific implementation logic.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Compare["Compare Metadata Entities"]
        Resolve["Resolve References"]
    end

    subgraph "Code Entity Space"
        SC["SignatureComparer"]
        IMR["IMetadataResolver"]
        DMR["DefaultMetadataResolver"]
        
        SC -- "implements" --> IEC["IEqualityComparer&lt;T&gt;"]
        SC -- "uses" --> SCF["SignatureComparisonFlags"]
        
        DMR -- "implements" --> IMR
        DMR -- "uses" --> SC
        
        SC -- "handles" --> TS["TypeSignature"]
        SC -- "handles" --> MD["IMethodDescriptor"]
        SC -- "handles" --> FD["IFieldDescriptor"]
    end

    Compare --> SC
    Resolve --> DMR
```
Sources: [src/AsmResolver.DotNet/Signatures/SignatureComparer.cs:5-48](), [src/AsmResolver.DotNet/Signatures/SignatureComparer.TypeSignature.cs:8-24](), [src/AsmResolver.DotNet/IMetadataResolver.cs:6-37]()

### Comparison Flags

The `SignatureComparisonFlags` enum controls how signatures are compared, particularly regarding assembly versions and strong names [src/AsmResolver.DotNet/Signatures/SignatureComparisonFlags.cs:1-45]().

| Flag | Description |
| ---- | ----------- |
| `ExactVersion` | Assembly versions must match exactly (default) [src/AsmResolver.DotNet/Signatures/SignatureComparisonFlags.cs:12-12](). |
| `AcceptOlderVersions` | Allow references to older assembly versions [src/AsmResolver.DotNet/Signatures/SignatureComparisonFlags.cs:17-17](). |
| `AcceptNewerVersions` | Allow references to newer assembly versions [src/AsmResolver.DotNet/Signatures/SignatureComparisonFlags.cs:22-22](). |
| `VersionAgnostic` | Ignore version numbers completely in comparison [src/AsmResolver.DotNet/Signatures/SignatureComparisonFlags.cs:27-27](). |
| `IgnoreStrongNames` | Ignore public key tokens during assembly comparison [src/AsmResolver.DotNet/Signatures/SignatureComparisonFlags.cs:32-32](). |

Sources: [src/AsmResolver.DotNet/Signatures/SignatureComparisonFlags.cs:1-45](), [src/AsmResolver.DotNet/Signatures/SignatureComparer.ResolutionScope.cs:11-22]()

## Comparison Process

### Type Signatures and Descriptors
The comparison logic for types involves a "reduction" phase where complex descriptors (like `TypeDefOrRefSignature` or `TypeSpecification`) are simplified to their underlying type or signature [src/AsmResolver.DotNet/Signatures/SignatureComparer.TypeDefOrRef.cs:35-52]().

1.  **Reduction**: `TypeDefOrRefSignature` is reduced to its inner `ITypeDefOrRef`. `TypeSpecification` is reduced to its signature [src/AsmResolver.DotNet/Signatures/SignatureComparer.TypeDefOrRef.cs:37-46]().
2.  **Structural Check**: For `TypeSignature`, the `ElementType` must match [src/AsmResolver.DotNet/Signatures/SignatureComparer.TypeSignature.cs:35-36]().
3.  **Recursive Comparison**: Composite types (Arrays, Pointers, ByRef) recursively compare their base signatures [src/AsmResolver.DotNet/Signatures/SignatureComparer.TypeSignature.cs:51-58]().
4.  **Simple Comparison**: If structural matches fail, it falls back to `SimpleTypeEquals`, comparing Name, Namespace, and Scope [src/AsmResolver.DotNet/Signatures/SignatureComparer.TypeDefOrRef.cs:94-109]().

Sources: [src/AsmResolver.DotNet/Signatures/SignatureComparer.TypeDefOrRef.cs:16-52](), [src/AsmResolver.DotNet/Signatures/SignatureComparer.TypeSignature.cs:29-73]()

### Assembly and Scope Comparison
Assembly comparison logic is governed by the `SignatureComparisonFlags`. It checks the Name and Culture, then applies version logic based on the flags [src/AsmResolver.DotNet/Signatures/SignatureComparer.ResolutionScope.cs:52-73]().

```mermaid
flowchart TD
    Start["Compare AssemblyDescriptor x, y"] --> Name["x.Name == y.Name?"]
    Name -- No --> False["Return False"]
    Name -- Yes --> Culture["Culture Match?"]
    Culture -- Yes --> VersionFlags{"Check Version Flags"}
    
    VersionFlags -- "VersionAgnostic" --> PKT["Check Public Key Token"]
    VersionFlags -- "AcceptNewer" --> Newer["x.Version <= y.Version?"]
    VersionFlags -- "AcceptOlder" --> Older["x.Version >= y.Version?"]
    VersionFlags -- "Exact" --> Exact["x.Version == y.Version?"]
    
    Newer -- Yes --> PKT
    Older -- Yes --> PKT
    Exact -- Yes --> PKT
    
    PKT --> Result["Return Result"]
```
Sources: [src/AsmResolver.DotNet/Signatures/SignatureComparer.ResolutionScope.cs:52-73]()

## Generic Context

`GenericContext` provides the necessary type arguments to resolve `GenericParameterSignature` objects (e.g., `!0` or `!!0`) encountered during signature traversal [src/AsmResolver.DotNet/Signatures/GenericContext.cs:8-9]().

*   **Type Arguments**: Provided by `IGenericArgumentsProvider` (usually a `GenericInstanceTypeSignature`) [src/AsmResolver.DotNet/Signatures/GenericContext.cs:24-27]().
*   **Method Arguments**: Provided by `GenericInstanceMethodSignature` [src/AsmResolver.DotNet/Signatures/GenericContext.cs:32-35]().
*   **Resolution**: `GetTypeArgument` maps a `GenericParameterSignature` to a concrete `TypeSignature` using the index and parameter type [src/AsmResolver.DotNet/Signatures/GenericContext.cs:66-82]().

Sources: [src/AsmResolver.DotNet/Signatures/GenericContext.cs:15-82](), [test/AsmResolver.DotNet.Tests/Signatures/GenericContextTest.cs:30-51]()

## Metadata Resolution

The `IMetadataResolver` interface defines the contract for resolving references to their definitions [src/AsmResolver.DotNet/IMetadataResolver.cs:6-37](). The `DefaultMetadataResolver` implementation uses the `SignatureComparer` and an `IAssemblyResolver` to locate members across assembly boundaries.

### Resolution Logic
1.  **Type Resolution**:
    *   `TypeReference`: Resolved by looking up the type in the assembly identified by its `Scope` [src/AsmResolver.DotNet/DefaultMetadataResolver.cs:60-106]().
    *   `ExportedType`: Resolved by following the implementation link to another assembly or file [src/AsmResolver.DotNet/DefaultMetadataResolver.cs:166-203]().
2.  **Method/Field Resolution**:
    *   First, the declaring type is resolved [src/AsmResolver.DotNet/DefaultMetadataResolver.cs:112-113]().
    *   Then, the member list is searched for a name and signature match using `SignatureComparer` [src/AsmResolver.DotNet/DefaultMetadataResolver.cs:122-127]().

Sources: [src/AsmResolver.DotNet/DefaultMetadataResolver.cs:12-151](), [test/AsmResolver.DotNet.Tests/MetadataResolverTest.cs:35-55]()

### Cache and Protection
The `DefaultMetadataResolver` utilizes a `ConcurrentDictionary` to cache resolved types, significantly improving performance for repetitive lookups [src/AsmResolver.DotNet/DefaultMetadataResolver.cs:14-14](). It also employs stacks to detect and prevent infinite recursion during circular resolution of exported types [src/AsmResolver.DotNet/DefaultMetadataResolver.cs:153-163]().

Sources: [src/AsmResolver.DotNet/DefaultMetadataResolver.cs:14-58](), [src/AsmResolver.DotNet/DefaultMetadataResolver.cs:153-163]()

## Usage Examples

### Comparing Methods and Specifications
`SignatureComparer` correctly distinguishes between a generic method definition and its instantiation (`MethodSpecification`) [test/AsmResolver.DotNet.Tests/Signatures/SignatureComparerTest.cs:129-139]().

```csharp
var comparer = SignatureComparer.Default;
bool match = comparer.Equals(methodDefinition, methodSpecification); // Returns false
```

### Resolving Type References
Resolving a reference to `System.Object` across different runtime contexts:

```csharp
var context = new RuntimeContext(DotNetRuntimeInfo.NetFramework(4, 0));
var reference = module.CorLibTypeFactory.CorLibScope.CreateTypeReference("System", "Object");
var definition = reference.Resolve(context); 
// definition now contains the TypeDefinition from mscorlib.dll
```
Sources: [test/AsmResolver.DotNet.Tests/MetadataResolverTest.cs:35-43](), [test/AsmResolver.DotNet.Tests/MethodSpecificationTest.cs:67-88]()

---

# Page: Single-File Bundles

# Single-File Bundles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AsmResolver.DotNet/Bundles/BundleFile.cs](src/AsmResolver.DotNet/Bundles/BundleFile.cs)
- [src/AsmResolver.DotNet/Bundles/BundleFileType.cs](src/AsmResolver.DotNet/Bundles/BundleFileType.cs)
- [src/AsmResolver.DotNet/Bundles/BundleManifest.cs](src/AsmResolver.DotNet/Bundles/BundleManifest.cs)
- [src/AsmResolver.DotNet/Bundles/BundleManifestFlags.cs](src/AsmResolver.DotNet/Bundles/BundleManifestFlags.cs)
- [src/AsmResolver.DotNet/Bundles/BundlerParameters.cs](src/AsmResolver.DotNet/Bundles/BundlerParameters.cs)
- [src/AsmResolver.DotNet/Bundles/SerializedBundleFile.cs](src/AsmResolver.DotNet/Bundles/SerializedBundleFile.cs)
- [src/AsmResolver.DotNet/Bundles/SerializedBundleManifest.cs](src/AsmResolver.DotNet/Bundles/SerializedBundleManifest.cs)
- [test/AsmResolver.DotNet.Tests/Bundles/BundleFileTest.cs](test/AsmResolver.DotNet.Tests/Bundles/BundleFileTest.cs)
- [test/AsmResolver.DotNet.Tests/Bundles/BundleManifestTest.cs](test/AsmResolver.DotNet.Tests/Bundles/BundleManifestTest.cs)
- [test/AsmResolver.DotNet.Tests/Resources/HelloWorld.SingleFile.v1.exe](test/AsmResolver.DotNet.Tests/Resources/HelloWorld.SingleFile.v1.exe)
- [test/AsmResolver.DotNet.Tests/Resources/HelloWorld.SingleFile.v6.WithResources.exe](test/AsmResolver.DotNet.Tests/Resources/HelloWorld.SingleFile.v6.WithResources.exe)

</details>



The .NET AppHost and Single-File bundle formats allow developers to package an application and its dependencies into a single executable. AsmResolver provides a comprehensive API for reading, modifying, and creating these bundles through the `AsmResolver.DotNet.Bundles` namespace.

## Overview of Bundle Structures

A .NET single-file bundle consists of a native executable (the AppHost) followed by a bundle manifest and the actual file contents. AsmResolver abstracts these components into three primary classes:

*   **`BundleManifest`**: Represents the header and the collection of files within the bundle. [src/AsmResolver.DotNet/Bundles/BundleManifest.cs:20-21]()
*   **`BundleFile`**: Represents an individual entry (e.g., a DLL, JSON config, or native library) stored within the bundle. [src/AsmResolver.DotNet/Bundles/BundleFile.cs:12-13]()
*   **`BundlerParameters`**: Contains the metadata and templates required to write a manifest back into an executable AppHost. [src/AsmResolver.DotNet/Bundles/BundlerParameters.cs:14-15]()

### Relationship Diagram: Code Entities to Bundle Concepts

The following diagram maps the logical structure of a .NET Single-File executable to the corresponding classes in AsmResolver.

"Bundle Structure to Code Mapping"
```mermaid
graph TD
    subgraph "Native Executable (AppHost)"
        PE["PEFile / PEImage"]
        Stub[".NET Runtime Bootstrapper"]
    end

    subgraph "Bundle Payload"
        Sign["Bundle Signature"]
        Manifest["BundleManifest"]
        Files["List of BundleFile"]
    end

    PE -->|Contains| Sign
    Sign -->|Points to| Manifest
    Manifest -->|Manages| Files
    
    class Manifest "BundleManifest"
    class Files "BundleFile"
```
Sources: [src/AsmResolver.DotNet/Bundles/BundleManifest.cs:20-30](), [src/AsmResolver.DotNet/Bundles/BundleFile.cs:12-13]()

## Reading a Bundle

AsmResolver can automatically locate the bundle signature within a file. The signature is a specific 32-byte sequence used by the .NET runtime to identify the start of the bundle manifest. [src/AsmResolver.DotNet/Bundles/BundleManifest.cs:24-30]()

### Loading Methods
| Method | Description |
| --- | --- |
| `BundleManifest.FromFile(path)` | Reads a bundle from a file path. [src/AsmResolver.DotNet/Bundles/BundleManifest.cs:132-135]() |
| `BundleManifest.FromBytes(data)` | Reads a bundle from a byte array. [src/AsmResolver.DotNet/Bundles/BundleManifest.cs:142-145]() |
| `BundleManifest.FromStream(stream)` | Reads a bundle from an arbitrary stream. [src/AsmResolver.DotNet/Bundles/BundleManifest.cs:163-166]() |

When a bundle is loaded, it is typically instantiated as a `SerializedBundleManifest`, which lazily initializes the `Files` collection. [src/AsmResolver.DotNet/Bundles/SerializedBundleManifest.cs:10-20]()

### Bundle Versions
The `MajorVersion` property indicates the .NET version the bundle was targeting:
*   **Version 1**: .NET Core 3.1 [src/AsmResolver.DotNet/Bundles/BundleManifest.cs:69]()
*   **Version 2**: .NET 5.0 [src/AsmResolver.DotNet/Bundles/BundleManifest.cs:70]()
*   **Version 6**: .NET 6.0 and later [src/AsmResolver.DotNet/Bundles/BundleManifest.cs:71]()

Sources: [src/AsmResolver.DotNet/Bundles/BundleManifest.cs:129-191](), [src/AsmResolver.DotNet/Bundles/SerializedBundleManifest.cs:21-34]()

## Working with Bundle Files

Each `BundleFile` represents a physical file embedded in the bundle. Files are identified by their `RelativePath` and a `BundleFileType`. [src/AsmResolver.DotNet/Bundles/BundleFile.cs:66-79]()

### File Types
Common types defined in `BundleFileType` include:
*   `Assembly`: A managed .NET DLL or EXE.
*   `NativeBinary`: A native library (e.g., `.so` or `.dll`).
*   `DepsJson`: The dependency configuration file.
*   `RuntimeConfigJson`: The runtime configuration file.
*   `Symbols`: PDB files.

Sources: [src/AsmResolver.DotNet/Bundles/BundleFileType.cs:6-37]()

### Accessing Contents
To retrieve the data of a file, use the `GetData()` method. This method automatically handles decompression if the `IsCompressed` flag is set. [src/AsmResolver.DotNet/Bundles/BundleFile.cs:142-171]()

```csharp
var manifest = BundleManifest.FromFile("app.exe");
var assemblyFile = manifest.Files.First(f => f.Type == BundleFileType.Assembly);
byte[] rawData = assemblyFile.GetData();
```

### Compression
Starting with .NET 6 (Manifest Version 6), individual files can be compressed using the Deflate algorithm. [src/AsmResolver.DotNet/Bundles/SerializedBundleFile.cs:23-31]() You can compress a file programmatically using the `Compress()` method. [src/AsmResolver.DotNet/Bundles/BundleFile.cs:185-200]()

Sources: [src/AsmResolver.DotNet/Bundles/BundleFile.cs:142-200](), [test/AsmResolver.DotNet.Tests/Bundles/BundleFileTest.cs:34-39]()

## Writing and Bundling

Writing a bundle requires an **AppHost Template**. This is a native executable provided by the .NET SDK that acts as the "shell" for the bundle.

### BundlerParameters
The `BundlerParameters` struct defines how the manifest is embedded into the AppHost:
*   **`ApplicationHostTemplate`**: The raw bytes of the AppHost executable. [src/AsmResolver.DotNet/Bundles/BundlerParameters.cs:45]()
*   **`ApplicationBinaryPath`**: The relative path of the entry-point DLL within the bundle. [src/AsmResolver.DotNet/Bundles/BundlerParameters.cs:46]()
*   **`Resources`**: Win32 resources to be injected into the final executable. [src/AsmResolver.DotNet/Bundles/BundlerParameters.cs:175]()

### The Bundling Process
The `BundleManifest.WriteUsingTemplate` method performs the following steps:
1.  Reads the AppHost template.
2.  Locates a specific placeholder GUID (`c3ab8ff1...`) within the template and replaces it with the `ApplicationBinaryPath`. [src/AsmResolver.DotNet/Bundles/BundlerParameters.cs:16]()
3.  Updates the PE headers (e.g., SubSystem). [src/AsmResolver.DotNet/Bundles/BundleManifest.cs:337-340]()
4.  Appends the bundle manifest and file data to the end of the executable. [src/AsmResolver.DotNet/Bundles/BundleManifest.cs:347-353]()

"Bundling Data Flow"
```mermaid
graph LR
    Template["AppHost Template"] -->|Update Path Placeholder| PEBuilder["PE Builder"]
    Params["BundlerParameters"] --> PEBuilder
    Manifest["BundleManifest"] -->|Serialize| Payload["Bundle Payload"]
    PEBuilder --> FinalExe["Final Executable"]
    Payload --> FinalExe
    
    subgraph "WriteUsingTemplate Logic"
        PEBuilder
        Payload
    end
```
Sources: [src/AsmResolver.DotNet/Bundles/BundleManifest.cs:319-355](), [src/AsmResolver.DotNet/Bundles/BundlerParameters.cs:150-179]()

## Assembly Resolution in Bundles

When working with `ModuleDefinition` objects extracted from a bundle, references to other assemblies within the same bundle will not be resolved by the standard `DirectoryAssemblyResolver`.

AsmResolver provides the `BundleAssemblyResolver` (referenced in tests and common usage) to handle this. It maps the `RelativePath` of files in a `BundleManifest` to their contents, allowing the `DefaultMetadataResolver` to locate dependencies stored inside the bundle payload.

Sources: [test/AsmResolver.DotNet.Tests/Bundles/BundleManifestTest.cs:140-154](), [src/AsmResolver.DotNet/Bundles/BundleManifest.cs:202-214]()

---

# Page: Type Memory Layout

# Type Memory Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AsmResolver.DotNet/Memory/FieldMemoryLayout.cs](src/AsmResolver.DotNet/Memory/FieldMemoryLayout.cs)
- [src/AsmResolver.DotNet/Memory/MemoryLayoutAttributes.cs](src/AsmResolver.DotNet/Memory/MemoryLayoutAttributes.cs)
- [src/AsmResolver.DotNet/Memory/TypeAlignmentDetector.cs](src/AsmResolver.DotNet/Memory/TypeAlignmentDetector.cs)
- [src/AsmResolver.DotNet/Memory/TypeMemoryLayout.cs](src/AsmResolver.DotNet/Memory/TypeMemoryLayout.cs)
- [src/AsmResolver.DotNet/Memory/TypeMemoryLayoutDetection.cs](src/AsmResolver.DotNet/Memory/TypeMemoryLayoutDetection.cs)
- [src/AsmResolver.DotNet/Memory/TypeMemoryLayoutDetector.cs](src/AsmResolver.DotNet/Memory/TypeMemoryLayoutDetector.cs)
- [test/AsmResolver.Benchmarks/FullNameGeneratorBenchmark.cs](test/AsmResolver.Benchmarks/FullNameGeneratorBenchmark.cs)
- [test/AsmResolver.DotNet.Tests/Memory/FindFieldsByOffsetTest.cs](test/AsmResolver.DotNet.Tests/Memory/FindFieldsByOffsetTest.cs)
- [test/AsmResolver.DotNet.Tests/Memory/MiscellaneousStructTest.cs](test/AsmResolver.DotNet.Tests/Memory/MiscellaneousStructTest.cs)
- [test/AsmResolver.DotNet.Tests/Memory/SequentialStructLayoutTest.cs](test/AsmResolver.DotNet.Tests/Memory/SequentialStructLayoutTest.cs)
- [test/AsmResolver.DotNet.Tests/Memory/SequentialTestStructs.cs](test/AsmResolver.DotNet.Tests/Memory/SequentialTestStructs.cs)
- [test/AsmResolver.DotNet.Tests/Memory/StructLayoutTestBase.cs](test/AsmResolver.DotNet.Tests/Memory/StructLayoutTestBase.cs)

</details>



The `AsmResolver.DotNet.Memory` namespace provides tools for calculating the in-memory size and field offsets of .NET types. This is particularly useful for low-level binary manipulation, such as calculating the size of a structure for interop or analyzing the memory footprint of a value type.

The layout engine accounts for platform bitness (32-bit vs 64-bit), packing sizes defined in metadata, and recursive structure nesting.

## Core Components

The memory layout system is built around three primary classes that work together to traverse type signatures and definitions.

| Class | Role |
|-------|------|
| `TypeMemoryLayoutDetector` | The main visitor that computes the total size and field offsets of a type. |
| `TypeAlignmentDetector` | A specialized visitor used to determine the alignment requirements (packing) of a type. |
| `TypeMemoryLayout` | A data structure that stores the results of a layout calculation, including total size and individual field offsets. |

### Data Flow Overview

The following diagram illustrates how a type is processed to produce a memory layout.

**Type Layout Process**
```mermaid
graph TD
    A["ITypeDescriptor (TypeSignature/TypeDefinition)"] --> B["TypeMemoryLayoutDetection Extension"]
    B --> C["TypeMemoryLayoutDetector"]
    C --> D["TypeAlignmentDetector (Get Alignment)"]
    D --> C
    C --> E["TypeMemoryLayout (Result)"]
    E --> F["FieldMemoryLayout (Per Field)"]
```

**Sources:**
- [src/AsmResolver.DotNet/Memory/TypeMemoryLayoutDetector.cs:12-16]()
- [src/AsmResolver.DotNet/Memory/TypeAlignmentDetector.cs:8-13]()
- [src/AsmResolver.DotNet/Memory/TypeMemoryLayout.cs:11-14]()
- [src/AsmResolver.DotNet/Memory/TypeMemoryLayoutDetection.cs:10-24]()

---

## TypeMemoryLayoutDetector

The `TypeMemoryLayoutDetector` implements `ITypeSignatureVisitor<TypeMemoryLayout>` [src/AsmResolver.DotNet/Memory/TypeMemoryLayoutDetector.cs:12-12](). It recursively visits type signatures to calculate their size and internal field offsets.

### Key Logic
1.  **Bitness Support**: It accepts a `bool is32Bit` parameter to determine the size of pointers (`IntPtr`, `UIntPtr`, and object references) [src/AsmResolver.DotNet/Memory/TypeMemoryLayoutDetector.cs:39-52]().
2.  **Reference Types**: Arrays and object references are always treated as a single pointer size (4 or 8 bytes) [src/AsmResolver.DotNet/Memory/TypeMemoryLayoutDetector.cs:55-64]().
3.  **Primitive Types**: Core library types (like `int`, `long`, `float`) are assigned their natural sizes [src/AsmResolver.DotNet/Memory/TypeMemoryLayoutDetector.cs:69-89]().
4.  **Value Types**: For `struct` definitions, it iterates through all non-static fields, calculates their individual layouts, and aligns them according to the rules of the `TypeAlignmentDetector` [src/AsmResolver.DotNet/Memory/TypeAlignmentDetector.cs:130-161]().

**Type Visitor Entity Map**
```mermaid
classDiagram
    class ITypeSignatureVisitor~TypeMemoryLayout~ {
        <<interface>>
    }
    class TypeMemoryLayoutDetector {
        -_runtimeContext: RuntimeContext
        -_traversedTypes: Stack~TypeDefinition~
        -_currentGenericContext: GenericContext
        +VisitCorLibType(signature)
        +VisitGenericInstanceType(signature)
        +VisitTypeDefOrRef(signature)
    }
    ITypeSignatureVisitor <|-- TypeMemoryLayoutDetector
```

**Sources:**
- [src/AsmResolver.DotNet/Memory/TypeMemoryLayoutDetector.cs:12-42]()
- [src/AsmResolver.DotNet/Memory/TypeMemoryLayoutDetector.cs:67-89]()

---

## TypeAlignmentDetector

Alignment is crucial for calculating correct offsets in structures. The `TypeAlignmentDetector` determines the "alignment" or "packing" requirement of a type [src/AsmResolver.DotNet/Memory/TypeAlignmentDetector.cs:8-9]().

The alignment of a structure is generally the size of its largest field, unless a specific packing size is defined in the metadata via `ClassLayout` [src/AsmResolver.DotNet/Memory/TypeAlignmentDetector.cs:126-155]().

### Alignment Rules
- **Pointer Size**: In 32-bit mode, alignment defaults to 4; in 64-bit mode, it defaults to 8 [src/AsmResolver.DotNet/Memory/TypeAlignmentDetector.cs:22-22]().
- **Largest Field**: The detector iterates through `type.Fields` (skipping `IsStatic`) and takes the maximum alignment of any field's type [src/AsmResolver.DotNet/Memory/TypeAlignmentDetector.cs:130-141]().
- **Metadata Packing**: If `type.ClassLayout.PackingSize` is non-zero, the alignment is the minimum of the largest field size and the packing size [src/AsmResolver.DotNet/Memory/TypeAlignmentDetector.cs:145-155]().

**Sources:**
- [src/AsmResolver.DotNet/Memory/TypeAlignmentDetector.cs:130-155]()
- [src/AsmResolver.DotNet/Memory/TypeAlignmentDetector.cs:22-22]()

---

## TypeMemoryLayout and FieldMemoryLayout

The results are stored in a hierarchical structure.

### TypeMemoryLayout
This class contains the total `Size` and a collection of `FieldMemoryLayout` objects [src/AsmResolver.DotNet/Memory/TypeMemoryLayout.cs:11-13](). It also provides properties to check if the type is platform-dependent or contains managed references [src/AsmResolver.DotNet/Memory/TypeMemoryLayout.cs:80-91]().

- `IsPlatformDependent`: True if the size changes between 32-bit and 64-bit [src/AsmResolver.DotNet/Memory/TypeMemoryLayout.cs:82-82]().
- `IsReferenceOrContainsReferences`: Equivalent to `RuntimeHelpers.IsReferenceOrContainsReferences` [src/AsmResolver.DotNet/Memory/TypeMemoryLayout.cs:85-91]().

### FieldMemoryLayout
Stores the `Offset` of a field relative to its parent type and the `ContentsLayout` (the layout of the field's own type) [src/AsmResolver.DotNet/Memory/FieldMemoryLayout.cs:8-16]().

### Querying Layouts
`TypeMemoryLayout` provides helper methods to find fields at specific offsets:
- `TryGetFieldAtOffset(uint offset, out FieldMemoryLayout field)`: Finds a field starting exactly at the offset [src/AsmResolver.DotNet/Memory/TypeMemoryLayout.cs:111-123]().
- `TryGetFieldPath(uint offset, out IList<FieldMemoryLayout> path)`: Traverses nested structures to find the path of fields leading to a specific offset [src/AsmResolver.DotNet/Memory/TypeMemoryLayout.cs:131-166]().

**Sources:**
- [src/AsmResolver.DotNet/Memory/TypeMemoryLayout.cs:11-167]()
- [src/AsmResolver.DotNet/Memory/FieldMemoryLayout.cs:8-46]()

---

## Usage Example

To determine the layout of a type, use the `GetImpliedMemoryLayout` extension method.

```csharp
TypeDefinition myStruct = ...;
bool is32Bit = false; // Target 64-bit

TypeMemoryLayout layout = myStruct.GetImpliedMemoryLayout(myModule.RuntimeContext, is32Bit);

Console.WriteLine($"Total Size: {layout.Size}");
foreach (var field in myStruct.Fields.Where(f => !f.IsStatic))
{
    var fieldLayout = layout[field];
    Console.WriteLine($"{field.Name} is at offset {fieldLayout.Offset}");
}
```

**Sources:**
- [src/AsmResolver.DotNet/Memory/TypeMemoryLayoutDetection.cs:19-24]()
- [test/AsmResolver.DotNet.Tests/Memory/MiscellaneousStructTest.cs:45-52]()

---

## Limitations and Edge Cases

### Cyclic Dependencies
The layout engine detects illegal cyclic dependencies (e.g., a struct containing itself as a field) and throws a `CyclicStructureException` [src/AsmResolver.DotNet/Memory/TypeAlignmentDetector.cs:117-118]().

### Generic Types
The detector requires a concrete `GenericContext` to resolve type arguments. Attempting to calculate the layout of an uninstantiated generic type (e.g., `MyStruct<T>`) will result in an `ArgumentException` [src/AsmResolver.DotNet/Memory/TypeMemoryLayoutDetector.cs:119-129]().

### Static Fields
Static fields do not contribute to the instance memory layout and are ignored by the `TypeMemoryLayoutDetector` [src/AsmResolver.DotNet/Memory/TypeAlignmentDetector.cs:134-140]().

**Sources:**
- [src/AsmResolver.DotNet/Memory/TypeAlignmentDetector.cs:117-118]()
- [src/AsmResolver.DotNet/Memory/TypeMemoryLayoutDetector.cs:119-129]()
- [test/AsmResolver.DotNet.Tests/Memory/MiscellaneousStructTest.cs:45-52]()

---

# Page: PDB Symbol Support

# PDB Symbol Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AsmResolver.Symbols.Pdb/ICodeViewSymbolProvider.cs](src/AsmResolver.Symbols.Pdb/ICodeViewSymbolProvider.cs)
- [src/AsmResolver.Symbols.Pdb/Leaves/CodeViewDataField.cs](src/AsmResolver.Symbols.Pdb/Leaves/CodeViewDataField.cs)
- [src/AsmResolver.Symbols.Pdb/Leaves/CodeViewField.cs](src/AsmResolver.Symbols.Pdb/Leaves/CodeViewField.cs)
- [src/AsmResolver.Symbols.Pdb/Leaves/CodeViewLeaf.cs](src/AsmResolver.Symbols.Pdb/Leaves/CodeViewLeaf.cs)
- [src/AsmResolver.Symbols.Pdb/Leaves/CodeViewLeafKind.cs](src/AsmResolver.Symbols.Pdb/Leaves/CodeViewLeafKind.cs)
- [src/AsmResolver.Symbols.Pdb/Leaves/CodeViewNamedField.cs](src/AsmResolver.Symbols.Pdb/Leaves/CodeViewNamedField.cs)
- [src/AsmResolver.Symbols.Pdb/Leaves/CodeViewTypeRecord.cs](src/AsmResolver.Symbols.Pdb/Leaves/CodeViewTypeRecord.cs)
- [src/AsmResolver.Symbols.Pdb/Leaves/EnumerateField.cs](src/AsmResolver.Symbols.Pdb/Leaves/EnumerateField.cs)
- [src/AsmResolver.Symbols.Pdb/Leaves/FieldListLeaf.cs](src/AsmResolver.Symbols.Pdb/Leaves/FieldListLeaf.cs)
- [src/AsmResolver.Symbols.Pdb/Leaves/MethodListLeaf.cs](src/AsmResolver.Symbols.Pdb/Leaves/MethodListLeaf.cs)
- [src/AsmResolver.Symbols.Pdb/Leaves/NestedTypeField.cs](src/AsmResolver.Symbols.Pdb/Leaves/NestedTypeField.cs)
- [src/AsmResolver.Symbols.Pdb/Leaves/NonOverloadedMethod.cs](src/AsmResolver.Symbols.Pdb/Leaves/NonOverloadedMethod.cs)
- [src/AsmResolver.Symbols.Pdb/Leaves/OverloadedMethod.cs](src/AsmResolver.Symbols.Pdb/Leaves/OverloadedMethod.cs)
- [src/AsmResolver.Symbols.Pdb/Leaves/Serialized/SerializedNonOverloadedMethod.cs](src/AsmResolver.Symbols.Pdb/Leaves/Serialized/SerializedNonOverloadedMethod.cs)
- [src/AsmResolver.Symbols.Pdb/Leaves/Serialized/SerializedVBaseClassField.cs](src/AsmResolver.Symbols.Pdb/Leaves/Serialized/SerializedVBaseClassField.cs)
- [src/AsmResolver.Symbols.Pdb/Leaves/Serialized/SerializedVTableField.cs](src/AsmResolver.Symbols.Pdb/Leaves/Serialized/SerializedVTableField.cs)
- [src/AsmResolver.Symbols.Pdb/Leaves/VBaseClassField.cs](src/AsmResolver.Symbols.Pdb/Leaves/VBaseClassField.cs)
- [src/AsmResolver.Symbols.Pdb/Leaves/VTableField.cs](src/AsmResolver.Symbols.Pdb/Leaves/VTableField.cs)
- [src/AsmResolver.Symbols.Pdb/Leaves/VTableShapeLeaf.cs](src/AsmResolver.Symbols.Pdb/Leaves/VTableShapeLeaf.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Dbi/DbiAttributes.cs](src/AsmResolver.Symbols.Pdb/Metadata/Dbi/DbiAttributes.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Dbi/DbiStream.cs](src/AsmResolver.Symbols.Pdb/Metadata/Dbi/DbiStream.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Dbi/DbiStreamVersion.cs](src/AsmResolver.Symbols.Pdb/Metadata/Dbi/DbiStreamVersion.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Dbi/ModuleDescriptor.cs](src/AsmResolver.Symbols.Pdb/Metadata/Dbi/ModuleDescriptor.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Dbi/ModuleDescriptorAttributes.cs](src/AsmResolver.Symbols.Pdb/Metadata/Dbi/ModuleDescriptorAttributes.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Dbi/SectionContribution.cs](src/AsmResolver.Symbols.Pdb/Metadata/Dbi/SectionContribution.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Dbi/SectionContributionStreamVersion.cs](src/AsmResolver.Symbols.Pdb/Metadata/Dbi/SectionContributionStreamVersion.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Dbi/SectionMap.cs](src/AsmResolver.Symbols.Pdb/Metadata/Dbi/SectionMap.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Dbi/SectionMapAttributes.cs](src/AsmResolver.Symbols.Pdb/Metadata/Dbi/SectionMapAttributes.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Dbi/SerializedDbiStream.cs](src/AsmResolver.Symbols.Pdb/Metadata/Dbi/SerializedDbiStream.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Dbi/SourceFileCollection.cs](src/AsmResolver.Symbols.Pdb/Metadata/Dbi/SourceFileCollection.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Info/InfoStream.cs](src/AsmResolver.Symbols.Pdb/Metadata/Info/InfoStream.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Info/InfoStreamVersion.cs](src/AsmResolver.Symbols.Pdb/Metadata/Info/InfoStreamVersion.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Info/PdbFeature.cs](src/AsmResolver.Symbols.Pdb/Metadata/Info/PdbFeature.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Info/SerializedInfoStream.cs](src/AsmResolver.Symbols.Pdb/Metadata/Info/SerializedInfoStream.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Modi/ModiStream.cs](src/AsmResolver.Symbols.Pdb/Metadata/Modi/ModiStream.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Modi/SerializedModiStream.cs](src/AsmResolver.Symbols.Pdb/Metadata/Modi/SerializedModiStream.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/PdbHash.cs](src/AsmResolver.Symbols.Pdb/Metadata/PdbHash.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/PdbHashTable.cs](src/AsmResolver.Symbols.Pdb/Metadata/PdbHashTable.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Tpi/SerializedTpiStream.cs](src/AsmResolver.Symbols.Pdb/Metadata/Tpi/SerializedTpiStream.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Tpi/TpiStream.cs](src/AsmResolver.Symbols.Pdb/Metadata/Tpi/TpiStream.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Tpi/TpiStreamVersion.cs](src/AsmResolver.Symbols.Pdb/Metadata/Tpi/TpiStreamVersion.cs)
- [src/AsmResolver.Symbols.Pdb/PdbImage.cs](src/AsmResolver.Symbols.Pdb/PdbImage.cs)
- [src/AsmResolver.Symbols.Pdb/PdbModule.cs](src/AsmResolver.Symbols.Pdb/PdbModule.cs)
- [src/AsmResolver.Symbols.Pdb/PdbReaderContext.cs](src/AsmResolver.Symbols.Pdb/PdbReaderContext.cs)
- [src/AsmResolver.Symbols.Pdb/PdbReaderParameters.cs](src/AsmResolver.Symbols.Pdb/PdbReaderParameters.cs)
- [src/AsmResolver.Symbols.Pdb/PdbSourceFile.cs](src/AsmResolver.Symbols.Pdb/PdbSourceFile.cs)
- [src/AsmResolver.Symbols.Pdb/Records/CodeViewSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/CodeViewSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/ConstantSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/ConstantSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/EnvironmentBlockSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/EnvironmentBlockSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/FileStaticSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/FileStaticSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/ICodeViewSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/ICodeViewSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/IRegisterRelativeSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/IRegisterRelativeSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/IScopeCodeViewSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/IScopeCodeViewSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/IVariableSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/IVariableSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/LocalSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/LocalSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/PublicSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/PublicSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/PublicSymbolAttributes.cs](src/AsmResolver.Symbols.Pdb/Records/PublicSymbolAttributes.cs)
- [src/AsmResolver.Symbols.Pdb/Records/RegisterSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/RegisterSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedConstantSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedConstantSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedDataSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedDataSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedEnvironmentBlockSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedEnvironmentBlockSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedFileStaticSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedFileStaticSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedPublicSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedPublicSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedRegisterSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedRegisterSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedThreadStorageSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedThreadStorageSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedTrampolineSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedTrampolineSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedUserDefinedTypeSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedUserDefinedTypeSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedUsingNamespaceSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/Serialized/SerializedUsingNamespaceSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/ThreadStorageSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/ThreadStorageSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/ThunkOrdinal.cs](src/AsmResolver.Symbols.Pdb/Records/ThunkOrdinal.cs)
- [src/AsmResolver.Symbols.Pdb/Records/TrampolineSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/TrampolineSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/UnknownSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/UnknownSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/UserDefinedTypeSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/UserDefinedTypeSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/UsingNamespaceSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/UsingNamespaceSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/SerializedPdbImage.cs](src/AsmResolver.Symbols.Pdb/SerializedPdbImage.cs)
- [src/AsmResolver.Symbols.Pdb/SerializedPdbModule.cs](src/AsmResolver.Symbols.Pdb/SerializedPdbModule.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/Leaves/FieldListLeafTest.cs](test/AsmResolver.Symbols.Pdb.Tests/Leaves/FieldListLeafTest.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/Metadata/Dbi/DbiStreamTest.cs](test/AsmResolver.Symbols.Pdb.Tests/Metadata/Dbi/DbiStreamTest.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/Metadata/Info/InfoStreamTest.cs](test/AsmResolver.Symbols.Pdb.Tests/Metadata/Info/InfoStreamTest.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/Metadata/PdbHashTest.cs](test/AsmResolver.Symbols.Pdb.Tests/Metadata/PdbHashTest.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/MockPdbFixture.cs](test/AsmResolver.Symbols.Pdb.Tests/MockPdbFixture.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/Msf/MsfFileTest.cs](test/AsmResolver.Symbols.Pdb.Tests/Msf/MsfFileTest.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/PdbImageTest.cs](test/AsmResolver.Symbols.Pdb.Tests/PdbImageTest.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/PdbModuleTest.cs](test/AsmResolver.Symbols.Pdb.Tests/PdbModuleTest.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/Properties/Resources.Designer.cs](test/AsmResolver.Symbols.Pdb.Tests/Properties/Resources.Designer.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/Properties/Resources.resx](test/AsmResolver.Symbols.Pdb.Tests/Properties/Resources.resx)
- [test/AsmResolver.Symbols.Pdb.Tests/Records/ConstantTypeTest.cs](test/AsmResolver.Symbols.Pdb.Tests/Records/ConstantTypeTest.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/Records/DataSymbolTest.cs](test/AsmResolver.Symbols.Pdb.Tests/Records/DataSymbolTest.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/Records/EnvironmentBlockTest.cs](test/AsmResolver.Symbols.Pdb.Tests/Records/EnvironmentBlockTest.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/Records/FileStaticSymbolTest.cs](test/AsmResolver.Symbols.Pdb.Tests/Records/FileStaticSymbolTest.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/Records/RegisterSymbolTest.cs](test/AsmResolver.Symbols.Pdb.Tests/Records/RegisterSymbolTest.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/Records/ThreadStorageSymbolTest.cs](test/AsmResolver.Symbols.Pdb.Tests/Records/ThreadStorageSymbolTest.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/Records/TrampolineSymbolTest.cs](test/AsmResolver.Symbols.Pdb.Tests/Records/TrampolineSymbolTest.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/Records/UsingNamespaceTest.cs](test/AsmResolver.Symbols.Pdb.Tests/Records/UsingNamespaceTest.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/Resources/MyTestApplication.pdb](test/AsmResolver.Symbols.Pdb.Tests/Resources/MyTestApplication.pdb)
- [test/AsmResolver.Symbols.Pdb.Tests/Resources/ThreadLocalPdb.pdb](test/AsmResolver.Symbols.Pdb.Tests/Resources/ThreadLocalPdb.pdb)
- [test/AsmResolver.Symbols.Pdb.Tests/Resources/TrampolinePdb.pdb](test/AsmResolver.Symbols.Pdb.Tests/Resources/TrampolinePdb.pdb)

</details>



The `AsmResolver.Symbols.Pdb` module provides comprehensive support for reading and manipulating Program Database (PDB) files. It supports the legacy MSF-based PDB format (used by C++ and managed languages via Windows PDBs) and provides abstractions for the underlying streams, symbol records, and type leaves.

## The PDB Image Model

The central entry point for PDB manipulation is the `PdbImage` class. It abstracts the complex Multi-Stream Format (MSF) into a semantic model containing modules, symbols, and type information.

### Key Components of PdbImage
| Class | Role |
|-------|------|
| `PdbImage` | The high-level representation of a PDB file, providing access to metadata like `UniqueId`, `Age`, and `Machine` [src/AsmResolver.Symbols.Pdb/PdbImage.cs:20-97](). |
| `SerializedPdbImage` | An MSF-backed implementation that lazily parses DBI, TPI, IPI, and INFO streams [src/AsmResolver.Symbols.Pdb/SerializedPdbImage.cs:20-61](). |
| `PdbModule` | Represents a compilation unit (e.g., an `.obj` file) and its associated symbols and source files [src/AsmResolver.Symbols.Pdb/PdbModule.cs:11-105](). |
| `PdbReaderContext` | Carries state (like the parent image and parameters) through the recursive parsing of symbols and types [src/AsmResolver.Symbols.Pdb/SerializedPdbImage.cs:46-46](). |

### PDB Data Flow Diagram
The following diagram illustrates how a raw `MsfFile` is transformed into a structured `PdbImage` and how its internal streams are mapped to semantic properties.

Title: PDB Loading and Stream Mapping
```mermaid
graph TD
    subgraph "MSF Layer"
        MSF["MsfFile"]
        S1["Stream 1: PDB Info"]
        S2["Stream 2: TPI"]
        S3["Stream 3: DBI"]
        S4["Stream 4: IPI"]
    end

    subgraph "Metadata Layer"
        INFO["InfoStream"]
        TPI["TpiStream"]
        DBI["DbiStream"]
        IPI["TpiStream (IPI)"]
    end

    subgraph "Semantic Model"
        IMG["SerializedPdbImage"]
        MODS["PdbModule Collection"]
        SYMS["Global Symbols"]
        TYPES["Type Leaves (TPI/IPI)"]
    end

    MSF -->|Index 1| S1
    MSF -->|Index 2| S2
    MSF -->|Index 3| S3
    MSF -->|Index 4| S4

    S1 -->|Read| INFO
    S2 -->|Read| TPI
    S3 -->|Read| DBI
    S4 -->|Read| IPI

    INFO -->|UniqueId/Age| IMG
    DBI -->|Machine/Version| IMG
    DBI -->|ModuleDescriptors| MODS
    DBI -->|SymbolRecordStreamIndex| SYMS
    TPI -->|Leaf Records| TYPES
    IPI -->|ID Leaf Records| TYPES
```
**Sources:** [src/AsmResolver.Symbols.Pdb/SerializedPdbImage.cs:32-61](), [src/AsmResolver.Symbols.Pdb/Metadata/Dbi/DbiStream.cs:15-18](), [src/AsmResolver.Symbols.Pdb/PdbImage.cs:100-121]()

---

## DBI Stream and Modules

The Debug Information (DBI) stream is the "backbone" of the PDB. It contains the list of modules, section contributions, and indices to other streams.

### Module Resolution
Modules are represented by `PdbModule`. In a `SerializedPdbImage`, modules are constructed by pairing a `ModuleDescriptor` from the DBI stream with its corresponding `ModiStream` (which contains module-local symbols) and source file information [src/AsmResolver.Symbols.Pdb/SerializedPdbImage.cs:130-146]().

### DBI Structure Entity Mapping
Title: DBI Stream to Code Entity Space
```mermaid
graph LR
    subgraph "Code Entities"
        DBI_C["DbiStream"]
        MD_C["ModuleDescriptor"]
        SC_C["SectionContribution"]
        PM_C["PdbModule"]
    end

    subgraph "Data Fields"
        V_SIG["VersionSignature (-1)"]
        V_HDR["VersionHeader (V70)"]
        M_LIST["_modules (List)"]
        S_LIST["_sectionContributions"]
    end

    DBI_C --> V_SIG
    DBI_C --> V_HDR
    DBI_C --> M_LIST
    DBI_C --> S_LIST
    M_LIST --> MD_C
    S_LIST --> SC_C
    MD_C -->|Descriptor| PM_C
```
**Sources:** [src/AsmResolver.Symbols.Pdb/Metadata/Dbi/DbiStream.cs:20-56](), [src/AsmResolver.Symbols.Pdb/Metadata/Dbi/SerializedDbiStream.cs:73-82](), [src/AsmResolver.Symbols.Pdb/SerializedPdbModule.cs:25-40]()

---

## CodeView Symbols and Leaves

PDB files store debug information using CodeView records. AsmResolver categorizes these into two main types:
1.  **Symbols (`CodeViewSymbol`):** Describe executable entities like procedures, data, labels, and thunks.
2.  **Leaves (`CodeViewLeaf`):** Describe type information like classes, pointers, and argument lists.

### Symbol Records
Symbol records are found in the Global Symbol Stream or within individual module streams. The `CodeViewSymbol.FromReader` method acts as a factory, dispatching to specific implementations based on the `CodeViewSymbolType` [src/AsmResolver.Symbols.Pdb/Records/CodeViewSymbol.cs:26-76]().

Common symbol types include:
*   `PublicSymbol`: Symbols exported or visible globally [src/AsmResolver.Symbols.Pdb/Records/CodeViewSymbol.cs:64-64]().
*   `ProcedureSymbol`: Functions and methods (`GProc32`, `LProc32`) [src/AsmResolver.Symbols.Pdb/Records/CodeViewSymbol.cs:53-54]().
*   `LocalSymbol`: Local variables within a scope [src/AsmResolver.Symbols.Pdb/Records/CodeViewSymbol.cs:57-57]().

### Type Leaves
Type leaves are stored in the TPI (Type Program Interface) and IPI (Item Program Interface) streams. They are indexed by a `TypeIndex`. Indices below `0x1000` represent "Simple Types" (e.g., `void`, `int`), while indices above `0x1000` refer to user-defined types or complex structures [src/AsmResolver.Symbols.Pdb/Leaves/CodeViewLeafKind.cs:11-69]().

Title: CodeView Leaf Factory Logic
```mermaid
graph TD
    Reader["BinaryStreamReader"] --> CVL_FR["CodeViewLeaf.FromReaderNoHeader"]
    CVL_FR --> Kind{"Read CodeViewLeafKind"}
    
    Kind -->|0x1503| Array["SerializedArrayTypeRecord"]
    Kind -->|0x1504| Class["SerializedClassTypeRecord"]
    Kind -->|0x1201| ArgList["SerializedArgumentListLeaf"]
    Kind -->|0x1507| Enum["SerializedEnumTypeRecord"]
    Kind -->|0x1002| Pointer["SerializedPointerTypeRecord"]
    Kind -->|Default| Unknown["UnknownCodeViewLeaf"]
```
**Sources:** [src/AsmResolver.Symbols.Pdb/Leaves/CodeViewLeaf.cs:43-79](), [src/AsmResolver.Symbols.Pdb/Leaves/CodeViewLeafKind.cs:68-142]()

---

## Implementation Details: Lazy Loading and Caching

To maintain performance when dealing with large PDB files (which can be hundreds of megabytes), AsmResolver employs extensive lazy loading and internal caching.

### TPI/IPI Caching
The `SerializedPdbImage` uses an internal `LeafStreamCache` to ensure that each type record is only parsed once. When `GetLeafRecord(typeIndex)` is called, the image checks the cache before invoking the `CodeViewLeaf` factory [src/AsmResolver.Symbols.Pdb/SerializedPdbImage.cs:158-210]().

### Simple Type Records
Simple types are not explicitly stored in the MSF streams but are synthesized on-the-fly. The `PdbImage` maintains a `_simpleTypes` dictionary to cache these virtual records, ensuring reference equality for types like `int` or `void*` [src/AsmResolver.Symbols.Pdb/PdbImage.cs:22-22](), [test/AsmResolver.Symbols.Pdb.Tests/PdbImageTest.cs:43-51]().

### Symbol Stream Reading
Global symbols are read from the stream index specified in `DbiStream.SymbolRecordStreamIndex`. The `SymbolStreamReader` iterates through the stream, using the length prefix of each record to fork the reader for individual symbol parsing [src/AsmResolver.Symbols.Pdb/Records/CodeViewSymbol.cs:28-31](), [src/AsmResolver.Symbols.Pdb/SerializedPdbImage.cs:119-127]().

**Sources:** [src/AsmResolver.Symbols.Pdb/SerializedPdbImage.cs:88-116](), [src/AsmResolver.Symbols.Pdb/PdbImage.cs:100-121](), [src/AsmResolver.Symbols.Pdb/Metadata/Dbi/DbiStream.cs:131-137]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-and-publish.yml](.github/workflows/test-and-publish.yml)
- [.github/workflows/test-results-publish.yml](.github/workflows/test-results-publish.yml)
- [src/Directory.Build.props](src/Directory.Build.props)
- [test/AsmResolver.Benchmarks/AsmResolver.Benchmarks.csproj](test/AsmResolver.Benchmarks/AsmResolver.Benchmarks.csproj)
- [test/AsmResolver.Benchmarks/DotNetBundleBenchmark.cs](test/AsmResolver.Benchmarks/DotNetBundleBenchmark.cs)
- [test/AsmResolver.Benchmarks/LargeMethodBodiesBenchmark.cs](test/AsmResolver.Benchmarks/LargeMethodBodiesBenchmark.cs)
- [test/AsmResolver.Benchmarks/PEFileReadWriteBenchmark.cs](test/AsmResolver.Benchmarks/PEFileReadWriteBenchmark.cs)
- [test/AsmResolver.Benchmarks/PEImageReadWriteBenchmark.cs](test/AsmResolver.Benchmarks/PEImageReadWriteBenchmark.cs)
- [test/AsmResolver.Benchmarks/Program.cs](test/AsmResolver.Benchmarks/Program.cs)
- [test/AsmResolver.Benchmarks/Properties/Resources.Designer.cs](test/AsmResolver.Benchmarks/Properties/Resources.Designer.cs)
- [test/AsmResolver.Benchmarks/Properties/Resources.resx](test/AsmResolver.Benchmarks/Properties/Resources.resx)
- [test/AsmResolver.Benchmarks/Resources/HelloWorld.ManyMethods.deflate](test/AsmResolver.Benchmarks/Resources/HelloWorld.ManyMethods.deflate)
- [test/AsmResolver.Benchmarks/Resources/HelloWorld.SingleFile.v6.exe](test/AsmResolver.Benchmarks/Resources/HelloWorld.SingleFile.v6.exe)
- [test/AsmResolver.Benchmarks/Resources/HelloWorld.pumped.deflate](test/AsmResolver.Benchmarks/Resources/HelloWorld.pumped.deflate)
- [test/AsmResolver.Benchmarks/Resources/Test.dll](test/AsmResolver.Benchmarks/Resources/Test.dll)
- [test/AsmResolver.Benchmarks/Utilities.cs](test/AsmResolver.Benchmarks/Utilities.cs)
- [test/AsmResolver.DotNet.Dynamic.Tests/AsmResolver.DotNet.Dynamic.Tests.csproj](test/AsmResolver.DotNet.Dynamic.Tests/AsmResolver.DotNet.Dynamic.Tests.csproj)
- [test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj](test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj)
- [test/AsmResolver.DotNet.Tests/Resources/CallManagedExport.x64.exe](test/AsmResolver.DotNet.Tests/Resources/CallManagedExport.x64.exe)
- [test/AsmResolver.DotNet.Tests/Resources/CallManagedExport.x86.exe](test/AsmResolver.DotNet.Tests/Resources/CallManagedExport.x86.exe)
- [test/AsmResolver.PE.File.Tests/AsmResolver.PE.File.Tests.csproj](test/AsmResolver.PE.File.Tests/AsmResolver.PE.File.Tests.csproj)
- [test/AsmResolver.PE.Tests/AsmResolver.PE.Tests.csproj](test/AsmResolver.PE.Tests/AsmResolver.PE.Tests.csproj)
- [test/AsmResolver.PE.Win32Resources.Tests/AsmResolver.PE.Win32Resources.Tests.csproj](test/AsmResolver.PE.Win32Resources.Tests/AsmResolver.PE.Win32Resources.Tests.csproj)
- [test/AsmResolver.Symbols.Pdb.Tests/AsmResolver.Symbols.Pdb.Tests.csproj](test/AsmResolver.Symbols.Pdb.Tests/AsmResolver.Symbols.Pdb.Tests.csproj)
- [test/AsmResolver.Tests/AsmResolver.Tests.csproj](test/AsmResolver.Tests/AsmResolver.Tests.csproj)
- [test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Resources/AsmResolver.DotNet.TestCases.Resources.csproj](test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Resources/AsmResolver.DotNet.TestCases.Resources.csproj)
- [test/TestBinaries/DotNet/HelloWorld/HelloWorld.csproj](test/TestBinaries/DotNet/HelloWorld/HelloWorld.csproj)
- [test/TestBinaries/DotNet/TheAnswer/TheAnswer.csproj](test/TestBinaries/DotNet/TheAnswer/TheAnswer.csproj)
- [test/TestBinaries/Native/CallManagedExport/CallManagedExport.vcxproj](test/TestBinaries/Native/CallManagedExport/CallManagedExport.vcxproj)
- [test/TestBinaries/Native/SimpleDll/SimpleDll.vcxproj](test/TestBinaries/Native/SimpleDll/SimpleDll.vcxproj)
- [test/TestBinaries/Native/TlsTest/TlsTest.vcxproj](test/TestBinaries/Native/TlsTest/TlsTest.vcxproj)

</details>



This page provides a high-level overview of the development lifecycle, build systems, and verification strategies used in AsmResolver. It serves as the entry point for understanding how the codebase is maintained, tested, and released.

## Build System and Multi-Targeting

AsmResolver utilizes the .NET SDK build system with a sophisticated multi-targeting strategy to ensure compatibility across a vast range of .NET ecosystems, from legacy .NET Framework 3.5 to the latest .NET 10.0 releases.

Global build configurations are centralized in `Directory.Build.props` files. The root [Directory.Build.props:1-21]() defines versioning and common metadata, while [src/Directory.Build.props:5-12]() specifies the target frameworks for the library projects.

| Category | Target Frameworks |
| :--- | :--- |
| **Modern .NET** | `net10.0`, `net9.0`, `net8.0`, `net6.0` |
| **Legacy .NET** | `net462`, `net472`, `net35`, `netcoreapp3.1` |
| **Standard** | `netstandard2.0`, `netstandard2.1` |

Sources: [src/Directory.Build.props:6-6](), [Directory.Build.props:1-21]()

## Testing Approach

AsmResolver employs a rigorous testing methodology centered around **xUnit**. The test suite is divided into functional units that mirror the library's architectural layers. 

For a deep dive into how tests are structured and how to run them locally, see **[Test Infrastructure](#6.1)**.

### Test Projects Hierarchy
The following diagram maps the relationship between library projects and their corresponding test suites.

**Library to Test Mapping**
```mermaid
graph LR
    subgraph "Source Code (src/)"
        A["AsmResolver.dll"]
        B["AsmResolver.PE.File.dll"]
        C["AsmResolver.PE.dll"]
        D["AsmResolver.DotNet.dll"]
    end

    subgraph "Test Suites (test/)"
        TA["AsmResolver.Tests.csproj"]
        TB["AsmResolver.PE.File.Tests.csproj"]
        TC["AsmResolver.PE.Tests.csproj"]
        TD["AsmResolver.DotNet.Tests.csproj"]
    end

    TA -.->|Tests| A
    TB -.->|Tests| B
    TC -.->|Tests| C
    TD -.->|Tests| D
```

### Test Binaries (TestCases)
Unlike standard unit tests that use mocks, AsmResolver tests against real-world binaries. The `test/TestBinaries` directory contains source code for various .NET and Native "TestCases" (e.g., [test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Methods/AsmResolver.DotNet.TestCases.Methods.csproj:1-10]()). These are compiled during the build and loaded by the test runners to verify metadata reading and writing accuracy.

Sources: [test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj:24-32](), [test/AsmResolver.PE.File.Tests/AsmResolver.PE.File.Tests.csproj:20-23]()

## CI/CD and Quality Assurance

The project uses **GitHub Actions** for its primary CI/CD pipeline, replacing older AppVeyor configurations. The pipeline automates building, cross-platform testing, and NuGet package publishing.

For details on the pipeline stages and performance monitoring, see **[CI/CD and Benchmarking](#6.2)**.

### CI Pipeline Overview
The workflow defined in [.github/workflows/test-and-publish.yml:1-215]() handles the lifecycle of a contribution.

**GitHub Actions Workflow**
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GHA as GitHub Actions
    participant Env as Test Environment (Win/Linux)

    Dev->>GHA: Push to master/development
    activate GHA
    GHA->>GHA: "Calculating Version Suffix"
    GHA->>GHA: "Build" (Release Config)
    GHA->>Env: Matrix Spawn (x64)
    activate Env
    Env->>Env: "Setup .NET" (Multi-version)
    Env->>Env: "Setup Wine/Mono" (if Linux)
    Env->>Env: "Run Tests"
    Env-->>GHA: Upload .trx Results
    deactivate Env
    GHA->>GHA: "Publish Test Results"
    deactivate GHA
```

### Performance Benchmarking
AsmResolver includes a dedicated benchmarking project [test/AsmResolver.Benchmarks/AsmResolver.Benchmarks.csproj:1-38]() using **BenchmarkDotNet**. It tracks performance regressions in critical paths like PE image reading and large method body serialization [test/AsmResolver.Benchmarks/LargeMethodBodiesBenchmark.cs:1-10]().

Sources: [.github/workflows/test-and-publish.yml:73-135](), [.github/workflows/test-results-publish.yml:1-58](), [test/AsmResolver.Benchmarks/AsmResolver.Benchmarks.csproj:9-10]()

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Directory.Build.props](src/Directory.Build.props)
- [test/AsmResolver.Benchmarks/AsmResolver.Benchmarks.csproj](test/AsmResolver.Benchmarks/AsmResolver.Benchmarks.csproj)
- [test/AsmResolver.DotNet.Dynamic.Tests/AsmResolver.DotNet.Dynamic.Tests.csproj](test/AsmResolver.DotNet.Dynamic.Tests/AsmResolver.DotNet.Dynamic.Tests.csproj)
- [test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj](test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj)
- [test/AsmResolver.DotNet.Tests/FieldDefinitionTest.cs](test/AsmResolver.DotNet.Tests/FieldDefinitionTest.cs)
- [test/AsmResolver.DotNet.Tests/Properties/Resources.Designer.cs](test/AsmResolver.DotNet.Tests/Properties/Resources.Designer.cs)
- [test/AsmResolver.DotNet.Tests/Properties/Resources.resx](test/AsmResolver.DotNet.Tests/Properties/Resources.resx)
- [test/AsmResolver.DotNet.Tests/Resources/MetadataUnsortedTable.dll](test/AsmResolver.DotNet.Tests/Resources/MetadataUnsortedTable.dll)
- [test/AsmResolver.PE.File.Tests/AsmResolver.PE.File.Tests.csproj](test/AsmResolver.PE.File.Tests/AsmResolver.PE.File.Tests.csproj)
- [test/AsmResolver.PE.Tests/AsmResolver.PE.Tests.csproj](test/AsmResolver.PE.Tests/AsmResolver.PE.Tests.csproj)
- [test/AsmResolver.PE.Tests/DotNet/Metadata/FieldRvaDataReaderTest.cs](test/AsmResolver.PE.Tests/DotNet/Metadata/FieldRvaDataReaderTest.cs)
- [test/AsmResolver.PE.Tests/DotNet/Metadata/Tables/MetadataTableTest.cs](test/AsmResolver.PE.Tests/DotNet/Metadata/Tables/MetadataTableTest.cs)
- [test/AsmResolver.PE.Tests/DotNet/Metadata/Tables/TablesStreamTest.cs](test/AsmResolver.PE.Tests/DotNet/Metadata/Tables/TablesStreamTest.cs)
- [test/AsmResolver.PE.Tests/Properties/Resources.Designer.cs](test/AsmResolver.PE.Tests/Properties/Resources.Designer.cs)
- [test/AsmResolver.PE.Tests/Properties/Resources.resx](test/AsmResolver.PE.Tests/Properties/Resources.resx)
- [test/AsmResolver.PE.Tests/Resources/FieldRvaTest.exe](test/AsmResolver.PE.Tests/Resources/FieldRvaTest.exe)
- [test/AsmResolver.PE.Tests/Resources/MetadataUnsortedTable.dll](test/AsmResolver.PE.Tests/Resources/MetadataUnsortedTable.dll)
- [test/AsmResolver.PE.Win32Resources.Tests/AsmResolver.PE.Win32Resources.Tests.csproj](test/AsmResolver.PE.Win32Resources.Tests/AsmResolver.PE.Win32Resources.Tests.csproj)
- [test/AsmResolver.Symbols.Pdb.Tests/AsmResolver.Symbols.Pdb.Tests.csproj](test/AsmResolver.Symbols.Pdb.Tests/AsmResolver.Symbols.Pdb.Tests.csproj)
- [test/AsmResolver.Tests/AsmResolver.Tests.csproj](test/AsmResolver.Tests/AsmResolver.Tests.csproj)
- [test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Resources/AsmResolver.DotNet.TestCases.Resources.csproj](test/TestBinaries/DotNet/AsmResolver.DotNet.TestCases.Resources/AsmResolver.DotNet.TestCases.Resources.csproj)
- [test/TestBinaries/DotNet/HelloWorld/HelloWorld.csproj](test/TestBinaries/DotNet/HelloWorld/HelloWorld.csproj)
- [test/TestBinaries/DotNet/TheAnswer/TheAnswer.csproj](test/TestBinaries/DotNet/TheAnswer/TheAnswer.csproj)

</details>



The AsmResolver test infrastructure is designed to provide comprehensive coverage across multiple binary formats (PE, .NET, PDB) and execution environments. It utilizes xUnit as the primary testing framework and employs a "TestCases" strategy where real-world binary scenarios are compiled from source and then analyzed or modified by the test suite.

## Project Structure

The testing ecosystem is partitioned into several projects that mirror the library's modular architecture. This ensures that tests for low-level PE structures remain isolated from high-level .NET metadata tests.

| Project | Purpose |
| --- | --- |
| `AsmResolver.Tests` | Shared testing utilities and base classes used by other test projects [test/AsmResolver.Tests/AsmResolver.Tests.csproj:1-29](). |
| `AsmResolver.PE.File.Tests` | Validates low-level PE structure parsing and writing [test/AsmResolver.PE.File.Tests/AsmResolver.PE.File.Tests.csproj:1-41](). |
| `AsmResolver.PE.Tests` | Validates the semantic PE image model, including imports, exports, and metadata streams [test/AsmResolver.PE.Tests/AsmResolver.PE.Tests.csproj:1-51](). |
| `AsmResolver.DotNet.Tests` | The largest test suite, covering .NET assembly manipulation, CIL, and metadata tables [test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj:1-61](). |
| `AsmResolver.Symbols.Pdb.Tests` | Validates PDB and Portable PDB symbol support [test/AsmResolver.Symbols.Pdb.Tests/AsmResolver.Symbols.Pdb.Tests.csproj:1-38](). |
| `AsmResolver.Benchmarks` | Performance regression testing using BenchmarkDotNet [test/AsmResolver.Benchmarks/AsmResolver.Benchmarks.csproj:1-38](). |

### Dependency Graph

The following diagram illustrates how test projects depend on the core library and each other.

**Test Project Hierarchy**
```mermaid
graph TD
    subgraph "Test Space"
        Tests["AsmResolver.Tests"]
        PETests["AsmResolver.PE.Tests"]
        DotNetTests["AsmResolver.DotNet.Tests"]
        PdbTests["AsmResolver.Symbols.Pdb.Tests"]
    end

    subgraph "Code Entity Space (Source)"
        Core["AsmResolver"]
        PEFile["AsmResolver.PE.File"]
        PE["AsmResolver.PE"]
        DotNet["AsmResolver.DotNet"]
        Pdb["AsmResolver.Symbols.Pdb"]
    end

    PETests --> Tests
    DotNetTests --> Tests
    DotNetTests --> PETests
    PdbTests --> Pdb
    
    Tests --> Core
    Tests --> PEFile
    PETests --> PE
    DotNetTests --> DotNet
```
Sources: [test/AsmResolver.Tests/AsmResolver.Tests.csproj:20-23](), [test/AsmResolver.PE.Tests/AsmResolver.PE.Tests.csproj:28-33](), [test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj:20-35]().

## Test Binary Strategy

AsmResolver uses two primary methods for obtaining test binaries:

1.  **Embedded Resources**: Small, specialized, or "malicious" (corrupt) binaries are stored as byte arrays in `.resx` files. This is common for testing edge cases like infinite loops in metadata or unaligned headers [test/AsmResolver.DotNet.Tests/Properties/Resources.Designer.cs:69-123]().
2.  **TestCases Projects**: For testing standard .NET features (Generics, Custom Attributes, etc.), the solution includes dedicated C# and VB.NET projects under `test/TestBinaries/`. These projects are referenced by the test projects, ensuring they are compiled during the build process [test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj:24-34]().

### Data Flow: From Source to Assertion

The following diagram shows how a test case like `ReadFieldSignature` uses a compiled `TestCase` to validate the library.

**Binary Test Data Flow**
```mermaid
sequenceDiagram
    participant S as Source (SingleField.cs)
    participant C as MSBuild (Compiler)
    participant T as FieldDefinitionTest
    participant L as ModuleDefinition (Library)
    
    S->>C: Compile TestCases project
    C->>T: Produce Assembly Location
    T->>L: ModuleDefinition.FromFile(location)
    L->>T: Return ModuleDefinition
    T->>T: Assert.Equal("IntField", field.Name)
```
Sources: [test/AsmResolver.DotNet.Tests/FieldDefinitionTest.cs:27-33](), [test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj:26-26]().

## Multi-Targeting and Environment

Tests are configured to run against modern .NET runtimes (currently targeting `net10.0`) to ensure compatibility with the latest framework features [test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj:4]().

### Key Frameworks and Extensions
*   **xUnit**: The core test runner [test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj:11]().
*   **Xunit.SkippableFact**: Used for tests that require specific environment conditions (like Windows-only features or specific SDKs), allowing them to be skipped dynamically rather than failing [test/AsmResolver.DotNet.Tests/AsmResolver.DotNet.Tests.csproj:17]().
*   **AllowUnsafeBlocks**: Enabled across test projects to allow for direct memory manipulation and verification of raw binary data [test/AsmResolver.PE.Tests/AsmResolver.PE.Tests.csproj:6]().

## Running Tests Locally

Tests can be executed via the .NET CLI or integrated IDE runners (Visual Studio, Rider).

### Using .NET CLI
To run all tests in the solution:
```bash
dotnet test
```

To run a specific test project (e.g., PE tests):
```bash
dotnet test test/AsmResolver.PE.Tests/AsmResolver.PE.Tests.csproj
```

### Configuration-Based Tests
Some tests behave differently based on the build configuration. For instance, `TRACECOREAPP` and `XUNIT_NULLABLE` constants are defined in `Debug` and `Release` modes to enable specific validation logic within the test suites [test/AsmResolver.PE.Tests/AsmResolver.PE.Tests.csproj:9-15]().

## Rebuild and Lookup Pattern

A common pattern in `AsmResolver.DotNet.Tests` is the "Rebuild and Lookup" strategy. This ensures that modifications made to a module are correctly persisted to disk and can be read back without loss of information.

1.  Load a module from a `TestCase` or resource.
2.  Modify a metadata member (e.g., change a field name or signature).
3.  Write the module to a `MemoryStream`.
4.  Reload the module from the stream.
5.  Locate the modified member in the new module and assert its properties.

This pattern is implemented in helper methods like `RebuildAndLookup` in `FieldDefinitionTest.cs` [test/AsmResolver.DotNet.Tests/FieldDefinitionTest.cs:16-25]().

Sources: [test/AsmResolver.DotNet.Tests/FieldDefinitionTest.cs:16-25](), [test/AsmResolver.DotNet.Tests/FieldDefinitionTest.cs:35-48]().

---

# Page: CI/CD and Benchmarking

# CI/CD and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-and-publish.yml](.github/workflows/test-and-publish.yml)
- [.github/workflows/test-results-publish.yml](.github/workflows/test-results-publish.yml)
- [src/AsmResolver.PE/DotNet/Metadata/MetadataDirectory.cs](src/AsmResolver.PE/DotNet/Metadata/MetadataDirectory.cs)
- [src/AsmResolver.PE/DotNet/Metadata/TablesStream.cs](src/AsmResolver.PE/DotNet/Metadata/TablesStream.cs)
- [src/AsmResolver.PE/DotNet/Metadata/TablesStreamFlags.cs](src/AsmResolver.PE/DotNet/Metadata/TablesStreamFlags.cs)
- [test/AsmResolver.Benchmarks/DotNetBundleBenchmark.cs](test/AsmResolver.Benchmarks/DotNetBundleBenchmark.cs)
- [test/AsmResolver.Benchmarks/LargeMethodBodiesBenchmark.cs](test/AsmResolver.Benchmarks/LargeMethodBodiesBenchmark.cs)
- [test/AsmResolver.Benchmarks/PEFileReadWriteBenchmark.cs](test/AsmResolver.Benchmarks/PEFileReadWriteBenchmark.cs)
- [test/AsmResolver.Benchmarks/PEImageReadWriteBenchmark.cs](test/AsmResolver.Benchmarks/PEImageReadWriteBenchmark.cs)
- [test/AsmResolver.Benchmarks/Program.cs](test/AsmResolver.Benchmarks/Program.cs)
- [test/AsmResolver.Benchmarks/Properties/Resources.Designer.cs](test/AsmResolver.Benchmarks/Properties/Resources.Designer.cs)
- [test/AsmResolver.Benchmarks/Properties/Resources.resx](test/AsmResolver.Benchmarks/Properties/Resources.resx)
- [test/AsmResolver.Benchmarks/Resources/HelloWorld.ManyMethods.deflate](test/AsmResolver.Benchmarks/Resources/HelloWorld.ManyMethods.deflate)
- [test/AsmResolver.Benchmarks/Resources/HelloWorld.SingleFile.v6.exe](test/AsmResolver.Benchmarks/Resources/HelloWorld.SingleFile.v6.exe)
- [test/AsmResolver.Benchmarks/Resources/HelloWorld.pumped.deflate](test/AsmResolver.Benchmarks/Resources/HelloWorld.pumped.deflate)
- [test/AsmResolver.Benchmarks/Resources/Test.dll](test/AsmResolver.Benchmarks/Resources/Test.dll)
- [test/AsmResolver.Benchmarks/Utilities.cs](test/AsmResolver.Benchmarks/Utilities.cs)
- [test/AsmResolver.DotNet.Tests/Resources/CallManagedExport.x64.exe](test/AsmResolver.DotNet.Tests/Resources/CallManagedExport.x64.exe)
- [test/AsmResolver.DotNet.Tests/Resources/CallManagedExport.x86.exe](test/AsmResolver.DotNet.Tests/Resources/CallManagedExport.x86.exe)
- [test/TestBinaries/Native/CallManagedExport/CallManagedExport.vcxproj](test/TestBinaries/Native/CallManagedExport/CallManagedExport.vcxproj)
- [test/TestBinaries/Native/SimpleDll/SimpleDll.vcxproj](test/TestBinaries/Native/SimpleDll/SimpleDll.vcxproj)
- [test/TestBinaries/Native/TlsTest/TlsTest.vcxproj](test/TestBinaries/Native/TlsTest/TlsTest.vcxproj)
- [tools/AsmResolver.SourceGenerators/EquatableArray.cs](tools/AsmResolver.SourceGenerators/EquatableArray.cs)
- [tools/AsmResolver.SourceGenerators/Extensions.cs](tools/AsmResolver.SourceGenerators/Extensions.cs)
- [tools/AsmResolver.SourceGenerators/LazyPropertyDiagnostics.cs](tools/AsmResolver.SourceGenerators/LazyPropertyDiagnostics.cs)
- [tools/AsmResolver.SourceGenerators/LazyPropertyGenerator.cs](tools/AsmResolver.SourceGenerators/LazyPropertyGenerator.cs)

</details>



AsmResolver utilizes a robust CI/CD pipeline and performance benchmarking suite to ensure code quality, cross-platform compatibility, and regression tracking. The infrastructure is built primarily on GitHub Actions and BenchmarkDotNet.

## GitHub Actions CI/CD Pipeline

The CI/CD pipeline is split into two primary workflows: `Test and Publish` and `Publish Test Results`. These workflows automate the build, testing, and artifact management processes for every push and pull request to the `master` and `development` branches [ .github/workflows/test-and-publish.yml:3-13 ]().

### Build and Test Workflow

The `Test and Publish` workflow is the core of the automation suite. It manages versioning, multi-platform builds, and architectural testing.

**Workflow Stages:**
1.  **Version Calculation**: Generates a version suffix based on the git branch, run number, and commit hash (e.g., `development.58+abcdef12`) [ .github/workflows/test-and-publish.yml:39-70 ]().
2.  **Compilation**: Builds the solution (`AsmResolver.slnx`) in `Release` configuration using the calculated version suffix for non-master branches [ .github/workflows/test-and-publish.yml:73-108 ]().
3.  **Matrix Testing**: Executes tests across multiple operating systems and architectures.
    *   **Runners**: Currently tests on `windows-2025` and `ubuntu-24.04` [ .github/workflows/test-and-publish.yml:124-126 ]().
    *   **Runtime Dependencies**: Installs multiple .NET versions (from 2.1 to 10.0) to support legacy and modern test cases [ .github/workflows/test-and-publish.yml:152-161 ]().
    *   **Cross-Platform Support**: On Linux, the workflow sets up `Wine` for running native PE files and `Mono` for executing .NET Framework binaries [ .github/workflows/test-and-publish.yml:171-187 ]().

### Test Result Processing

The `Publish Test Results` workflow handles the ingestion of `.trx` files generated during the test phase [ .github/workflows/test-results-publish.yml:1-7 ](). It uses `nike4613/actions-test-results` to post summaries and failure details directly to the GitHub Check and Pull Request interfaces [ .github/workflows/test-results-publish.yml:44-58 ]().

### CI/CD Data Flow

The following diagram illustrates the flow of artifacts and information through the GitHub Actions environment.

**CI/CD Pipeline Architecture**
```mermaid
graph TD
    subgraph "Build_Phase"
        A["git push/PR"] --> B["get-version"]
        B --> C["build (Windows)"]
        C --> D["Upload build-artifacts"]
    end

    subgraph "Test_Phase"
        D --> E["Test Matrix"]
        E --> F["Windows x64"]
        E --> G["Ubuntu x64 (Wine/Mono)"]
        F --> H["Upload test-results-*.trx"]
        G --> H
    end

    subgraph "Publish_Phase"
        H --> I["test-results-publish.yml"]
        I --> J["GitHub Checks / PR Comments"]
    end
```
Sources: [ .github/workflows/test-and-publish.yml:1-115 ](), [ .github/workflows/test-results-publish.yml:1-58 ]()

## Benchmarking with BenchmarkDotNet

AsmResolver includes a dedicated benchmarking project located in `test/AsmResolver.Benchmarks`. This project uses **BenchmarkDotNet** to track performance across different library versions and implementation strategies.

### Benchmark Configuration
The benchmarking tool is implemented as a command-line application using `System.CommandLine` [ test/AsmResolver.Benchmarks/Program.cs:15-17 ](). It supports comparing the current build against a baseline version from NuGet [ test/AsmResolver.Benchmarks/Program.cs:22-23 ]().

**Key Features:**
*   **NuGet Baselines**: Automatically downloads and compares the current local build against specific NuGet versions of `AsmResolver`, `AsmResolver.PE`, and `AsmResolver.DotNet` [ test/AsmResolver.Benchmarks/Program.cs:35-48 ]().
*   **Memory Diagnostics**: Most benchmarks are decorated with `[MemoryDiagnoser]` to track allocations [ test/AsmResolver.Benchmarks/LargeMethodBodiesBenchmark.cs:7 ]().
*   **Targeted Execution**: Allows running specific benchmark types via the `--type` flag [ test/AsmResolver.Benchmarks/Program.cs:58-59 ]().

### Included Benchmarks
| Benchmark Class | Focus Area |
| --- | --- |
| `LargeMethodBodiesBenchmark` | Reading and writing modules with significant CIL code [ test/AsmResolver.Benchmarks/LargeMethodBodiesBenchmark.cs:8-9 ](). |
| `PEFileReadWriteBenchmark` | Low-level `PEFile` I/O performance [ test/AsmResolver.Benchmarks/PEFileReadWriteBenchmark.cs ](). |
| `PEImageReadWriteBenchmark` | High-level `PEImage` model construction and serialization [ test/AsmResolver.Benchmarks/PEImageReadWriteBenchmark.cs ](). |
| `DotNetBundleBenchmark` | Performance of single-file bundle extraction and manifest reading [ test/AsmResolver.Benchmarks/DotNetBundleBenchmark.cs ](). |

**Benchmark Execution Flow**
```mermaid
graph LR
    subgraph "BenchmarkDotNet Runner"
        P["Program.Main"] -->|"run --baseline X.Y.Z"| MC["ManualConfig"]
        MC -->|"AddJob"| NR["NuGetReferenceList"]
        NR -->|"Baseline"| BR["BenchmarkRunner.Run"]
    end

    subgraph "Benchmarks"
        BR --> LMB["LargeMethodBodiesBenchmark"]
        BR --> PEB["PEFileReadWriteBenchmark"]
    end

    subgraph "Resources"
        LMB --> HW["HelloWorld_Pumped"]
        PEB --> TD["Test.dll"]
    end
```
Sources: [ test/AsmResolver.Benchmarks/Program.cs:15-65 ](), [ test/AsmResolver.Benchmarks/LargeMethodBodiesBenchmark.cs:1-26 ](), [ test/AsmResolver.Benchmarks/Properties/Resources.Designer.cs:48-81 ]()

## Source Generators

AsmResolver utilizes C# Source Generators to reduce boilerplate and ensure consistency in the codebase, particularly for lazy-loading patterns.

### LazyPropertyGenerator
The `LazyPropertyGenerator` is an `IIncrementalGenerator` that automates the implementation of thread-safe lazy properties [ tools/AsmResolver.SourceGenerators/LazyPropertyGenerator.cs:10-11 ]().

**Implementation Details:**
*   **Attribute**: It looks for properties marked with `AsmResolver.LazyPropertyAttribute` [ tools/AsmResolver.SourceGenerators/LazyPropertyGenerator.cs:13-43 ]().
*   **Requirements**: The target property must be `partial` and not `abstract` [ tools/AsmResolver.SourceGenerators/LazyPropertyGenerator.cs:68-77 ]().
*   **Generation**: It generates a private backing field, an initialization bitmask, and a call to a `GetX()` method to populate the value [ tools/AsmResolver.SourceGenerators/LazyPropertyGenerator.cs:23-28 ]().
*   **Ownership**: Supports `OwnerProperty` logic to ensure values are exclusively owned by one instance [ tools/AsmResolver.SourceGenerators/LazyPropertyGenerator.cs:29-30 ]().

**Source Generation Logic**
```mermaid
classDiagram
    class LazyPropertyGenerator {
        +Initialize(context)
    }
    class LazyPropertyAttribute {
        +string OwnerProperty
    }
    class LazyPropertyInfo {
        +string PropertyName
        +string PropertyType
        +GenerateSourceCode()
    }

    LazyPropertyGenerator ..> LazyPropertyAttribute : "Scans for"
    LazyPropertyGenerator --> LazyPropertyInfo : "Creates"
    LazyPropertyInfo --> "Generated Code" : "Emits partial property"
```
Sources: [ tools/AsmResolver.SourceGenerators/LazyPropertyGenerator.cs:11-135 ](), [ tools/AsmResolver.SourceGenerators/LazyPropertyDiagnostics.cs:5-24 ]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [AsmResolver.slnx](AsmResolver.slnx)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Directory.Build.props](Directory.Build.props)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [docs/guides/showcase.md](docs/guides/showcase.md)
- [src/AsmResolver.DotNet/AssemblyDefinition.cs](src/AsmResolver.DotNet/AssemblyDefinition.cs)
- [src/AsmResolver.DotNet/AssemblyDescriptor.cs](src/AsmResolver.DotNet/AssemblyDescriptor.cs)
- [src/AsmResolver.DotNet/AssemblyReference.cs](src/AsmResolver.DotNet/AssemblyReference.cs)
- [src/AsmResolver.DotNet/AssemblyResolverBase.cs](src/AsmResolver.DotNet/AssemblyResolverBase.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.CodedIndices.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.CodedIndices.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.MemberTree.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.MemberTree.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.TokenProvider.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.TokenProvider.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs)
- [src/AsmResolver.DotNet/Builder/IDotNetDirectoryFactory.cs](src/AsmResolver.DotNet/Builder/IDotNetDirectoryFactory.cs)
- [src/AsmResolver.DotNet/Builder/ITokenMapping.cs](src/AsmResolver.DotNet/Builder/ITokenMapping.cs)
- [src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs](src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs)
- [src/AsmResolver.DotNet/Builder/MetadataBuilderFlags.cs](src/AsmResolver.DotNet/Builder/MetadataBuilderFlags.cs)
- [src/AsmResolver.DotNet/Builder/TokenMapping.cs](src/AsmResolver.DotNet/Builder/TokenMapping.cs)
- [src/AsmResolver.DotNet/Bundles/BundleAssemblyResolver.cs](src/AsmResolver.DotNet/Bundles/BundleAssemblyResolver.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilInstructionExtensions.cs](src/AsmResolver.DotNet/Code/Cil/CilInstructionExtensions.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs](src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilMethodBodyBuildFlags.cs](src/AsmResolver.DotNet/Code/Cil/CilMethodBodyBuildFlags.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilMethodBodySerializer.cs](src/AsmResolver.DotNet/Code/Cil/CilMethodBodySerializer.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilOperandBuilder.cs](src/AsmResolver.DotNet/Code/Cil/CilOperandBuilder.cs)
- [src/AsmResolver.DotNet/Code/Cil/IMetadataTokenProvider.cs](src/AsmResolver.DotNet/Code/Cil/IMetadataTokenProvider.cs)
- [src/AsmResolver.DotNet/Code/Cil/OriginalMetadataTokenProvider.cs](src/AsmResolver.DotNet/Code/Cil/OriginalMetadataTokenProvider.cs)
- [src/AsmResolver.DotNet/Code/MethodBodySerializationContext.cs](src/AsmResolver.DotNet/Code/MethodBodySerializationContext.cs)
- [src/AsmResolver.DotNet/DotNetCoreAssemblyResolver.cs](src/AsmResolver.DotNet/DotNetCoreAssemblyResolver.cs)
- [src/AsmResolver.DotNet/DotNetCorePathProvider.cs](src/AsmResolver.DotNet/DotNetCorePathProvider.cs)
- [src/AsmResolver.DotNet/IAssemblyResolver.cs](src/AsmResolver.DotNet/IAssemblyResolver.cs)
- [src/AsmResolver.DotNet/IMetadataMember.cs](src/AsmResolver.DotNet/IMetadataMember.cs)
- [src/AsmResolver.DotNet/ModuleDefinition.cs](src/AsmResolver.DotNet/ModuleDefinition.cs)
- [src/AsmResolver.DotNet/MonoPathProvider.cs](src/AsmResolver.DotNet/MonoPathProvider.cs)
- [src/AsmResolver.DotNet/NativeMethods.cs](src/AsmResolver.DotNet/NativeMethods.cs)
- [src/AsmResolver.DotNet/ReflectionAssemblyDescriptor.cs](src/AsmResolver.DotNet/ReflectionAssemblyDescriptor.cs)
- [src/AsmResolver.DotNet/RuntimeContext.cs](src/AsmResolver.DotNet/RuntimeContext.cs)
- [src/AsmResolver.DotNet/Serialized/CachedSerializedMemberFactory.cs](src/AsmResolver.DotNet/Serialized/CachedSerializedMemberFactory.cs)
- [src/AsmResolver.DotNet/Serialized/INetModuleResolver.cs](src/AsmResolver.DotNet/Serialized/INetModuleResolver.cs)
- [src/AsmResolver.DotNet/Serialized/ModuleReaderContext.cs](src/AsmResolver.DotNet/Serialized/ModuleReaderContext.cs)
- [src/AsmResolver.DotNet/Serialized/ModuleReaderParameters.cs](src/AsmResolver.DotNet/Serialized/ModuleReaderParameters.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedAssemblyDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedAssemblyDefinition.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedMethodDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedMethodDefinition.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.Metadata.cs](src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.Metadata.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedTypeDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedTypeDefinition.cs)
- [src/AsmResolver.DotNet/Signatures/ITypeCodedIndexProvider.cs](src/AsmResolver.DotNet/Signatures/ITypeCodedIndexProvider.cs)
- [src/AsmResolver.DotNet/TokenAllocator.cs](src/AsmResolver.DotNet/TokenAllocator.cs)
- [src/AsmResolver.PE.File/PEFile.cs](src/AsmResolver.PE.File/PEFile.cs)
- [src/AsmResolver.PE.File/PESection.cs](src/AsmResolver.PE.File/PESection.cs)
- [src/AsmResolver.PE.File/SerializedPEFile.cs](src/AsmResolver.PE.File/SerializedPEFile.cs)
- [src/AsmResolver.PE/Builder/IPEFileBuilder.cs](src/AsmResolver.PE/Builder/IPEFileBuilder.cs)
- [src/AsmResolver.PE/DotNet/Metadata/MetadataStreamHeader.cs](src/AsmResolver.PE/DotNet/Metadata/MetadataStreamHeader.cs)
- [src/AsmResolver.PE/DotNet/Metadata/MetadataStreamReaderFlags.cs](src/AsmResolver.PE/DotNet/Metadata/MetadataStreamReaderFlags.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/CodedIndex.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/CodedIndex.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/ColumnLayout.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/ColumnLayout.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/ColumnType.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/ColumnType.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/IMetadataTable.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/IMetadataTable.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/IndexEncoder.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/IndexEncoder.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/MetadataRange.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/MetadataRange.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/MetadataTable.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/MetadataTable.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/MetadataToken.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/MetadataToken.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/SerializedMetadataTable.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/SerializedMetadataTable.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/TableIndex.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/TableIndex.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/TableIndexExtensions.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/TableIndexExtensions.cs)
- [src/AsmResolver.PE/DotNet/Metadata/Tables/TableLayout.cs](src/AsmResolver.PE/DotNet/Metadata/Tables/TableLayout.cs)
- [src/AsmResolver.PE/Relocations/SerializedRelocationList.cs](src/AsmResolver.PE/Relocations/SerializedRelocationList.cs)
- [src/AsmResolver.Symbols.Pdb/ICodeViewSymbolProvider.cs](src/AsmResolver.Symbols.Pdb/ICodeViewSymbolProvider.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Modi/ModiStream.cs](src/AsmResolver.Symbols.Pdb/Metadata/Modi/ModiStream.cs)
- [src/AsmResolver.Symbols.Pdb/Metadata/Modi/SerializedModiStream.cs](src/AsmResolver.Symbols.Pdb/Metadata/Modi/SerializedModiStream.cs)
- [src/AsmResolver.Symbols.Pdb/PdbImage.cs](src/AsmResolver.Symbols.Pdb/PdbImage.cs)
- [src/AsmResolver.Symbols.Pdb/PdbModule.cs](src/AsmResolver.Symbols.Pdb/PdbModule.cs)
- [src/AsmResolver.Symbols.Pdb/PdbReaderContext.cs](src/AsmResolver.Symbols.Pdb/PdbReaderContext.cs)
- [src/AsmResolver.Symbols.Pdb/PdbReaderParameters.cs](src/AsmResolver.Symbols.Pdb/PdbReaderParameters.cs)
- [src/AsmResolver.Symbols.Pdb/PdbSourceFile.cs](src/AsmResolver.Symbols.Pdb/PdbSourceFile.cs)
- [src/AsmResolver.Symbols.Pdb/Records/ICodeViewSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/ICodeViewSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/Records/IScopeCodeViewSymbol.cs](src/AsmResolver.Symbols.Pdb/Records/IScopeCodeViewSymbol.cs)
- [src/AsmResolver.Symbols.Pdb/SerializedPdbImage.cs](src/AsmResolver.Symbols.Pdb/SerializedPdbImage.cs)
- [src/AsmResolver.Symbols.Pdb/SerializedPdbModule.cs](src/AsmResolver.Symbols.Pdb/SerializedPdbModule.cs)
- [test/AsmResolver.Benchmarks/TypeResolutionBenchmark.cs](test/AsmResolver.Benchmarks/TypeResolutionBenchmark.cs)
- [test/AsmResolver.DotNet.Tests/AssemblyDefinitionTest.cs](test/AsmResolver.DotNet.Tests/AssemblyDefinitionTest.cs)
- [test/AsmResolver.DotNet.Tests/AssemblyReferenceTest.cs](test/AsmResolver.DotNet.Tests/AssemblyReferenceTest.cs)
- [test/AsmResolver.DotNet.Tests/AssemblyResolverTest.cs](test/AsmResolver.DotNet.Tests/AssemblyResolverTest.cs)
- [test/AsmResolver.DotNet.Tests/Builder/ManagedPEImageBuilderTest.cs](test/AsmResolver.DotNet.Tests/Builder/ManagedPEImageBuilderTest.cs)
- [test/AsmResolver.DotNet.Tests/Code/Cil/CilInstructionExtensionsTest.cs](test/AsmResolver.DotNet.Tests/Code/Cil/CilInstructionExtensionsTest.cs)
- [test/AsmResolver.DotNet.Tests/Code/Cil/CilMethodBodyTest.cs](test/AsmResolver.DotNet.Tests/Code/Cil/CilMethodBodyTest.cs)
- [test/AsmResolver.DotNet.Tests/ModuleDefinitionTest.cs](test/AsmResolver.DotNet.Tests/ModuleDefinitionTest.cs)
- [test/AsmResolver.DotNet.Tests/Resources/HelloWorld.exe](test/AsmResolver.DotNet.Tests/Resources/HelloWorld.exe)
- [test/AsmResolver.DotNet.Tests/Resources/Manifest.exe](test/AsmResolver.DotNet.Tests/Resources/Manifest.exe)
- [test/AsmResolver.DotNet.Tests/Resources/MyModel.netmodule](test/AsmResolver.DotNet.Tests/Resources/MyModel.netmodule)
- [test/AsmResolver.DotNet.Tests/RuntimeContextTest.cs](test/AsmResolver.DotNet.Tests/RuntimeContextTest.cs)
- [test/AsmResolver.DotNet.Tests/TypeDefinitionTest.cs](test/AsmResolver.DotNet.Tests/TypeDefinitionTest.cs)
- [test/AsmResolver.PE.File.Tests/PEFileTest.cs](test/AsmResolver.PE.File.Tests/PEFileTest.cs)
- [test/AsmResolver.PE.Tests/DotNet/Metadata/Tables/MetadataRangeTest.cs](test/AsmResolver.PE.Tests/DotNet/Metadata/Tables/MetadataRangeTest.cs)
- [test/AsmResolver.Symbols.Pdb.Tests/PdbModuleTest.cs](test/AsmResolver.Symbols.Pdb.Tests/PdbModuleTest.cs)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used throughout AsmResolver. It serves as a technical reference for onboarding engineers to understand the mapping between abstract concepts and their concrete implementations.

## Core Concepts

### PE (Portable Executable)
The standard file format for executables, object code, and DLLs on Windows. AsmResolver divides the PE handling into two distinct layers:
*   **PE File Layer**: A low-level representation focusing on the physical layout, headers, and raw section data [src/AsmResolver.PE.File/PEFile.cs:12-15]().
*   **PE Image Layer**: A higher-level, semantic representation that interprets data directories (e.g., Imports, Exports, Resources) [src/AsmResolver.PE/PEImage.cs]().

### Metadata Token
A 4-byte identifier used in .NET to uniquely identify a row in a metadata table. It consists of a 1-byte `TableIndex` and a 3-byte Relative Index (RID) [src/AsmResolver.PE/DotNet/Metadata/Tables/MetadataToken.cs]().

### CIL (Common Intermediate Language)
The instruction set for the .NET runtime. Method bodies containing CIL are represented by the `CilMethodBody` class [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs:14-15](), which manages a collection of `CilInstruction` objects [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs:30-37]().

---

## Domain Terminology

| Term | Definition | Key Class / Interface |
| :--- | :--- | :--- |
| **Module** | A single executable or DLL within an assembly. In .NET, it is the root container for types [src/AsmResolver.DotNet/ModuleDefinition.cs:25-27](). | `ModuleDefinition` |
| **Assembly** | A logical grouping of one or more modules, forming a versionable unit of deployment [src/AsmResolver.DotNet/AssemblyDefinition.cs](). | `AssemblyDefinition` |
| **Fat Method Body** | A method body that requires more than the minimum header (e.g., has locals, exception handlers, or large stack) [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs:68-85](). | `CilMethodBody.IsFat` |
| **MVID** | Module Version Identifier. A unique GUID for a module, typically regenerated on every build [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:156-156](). | `ModuleDefinition.Mvid` |
| **RID** | Relative Index. The 1-based index of a row within a specific metadata table [src/AsmResolver.PE/DotNet/Metadata/Tables/MetadataToken.cs](). | `MetadataToken.Rid` |
| **CorLib** | The Core Library (e.g., `mscorlib.dll` or `System.Private.CoreLib.dll`) providing fundamental types like `System.Object` [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:76-76](). | `CorLibTypeFactory` |

**Sources:** [src/AsmResolver.DotNet/ModuleDefinition.cs:24-34](), [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs:68-85](), [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:156-156]().

---

## Data Flow & Architecture Diagrams

### From Bytes to Object Model
This diagram illustrates the "Natural Language" process of loading a file and how it maps to the "Code Entity Space" across the different layers of AsmResolver.

**Title: Loading Process Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw Byte Array / File Stream"]
        ParsePE["Parse PE Structure"]
        InterpretNet["Interpret .NET Metadata"]
        ObjectModel["High-level Object Model"]
    end

    subgraph "Code Entity Space"
        BinaryReader["BinaryStreamReader"]
        PEFile_Class["PEFile::FromBytes()"]
        PEImage_Class["PEImage::FromFile()"]
        ModuleDef["ModuleDefinition::FromImage()"]
        SerializedModule["SerializedModuleDefinition"]
    end

    Input --> BinaryReader
    BinaryReader --> PEFile_Class
    PEFile_Class --> PEImage_Class
    PEImage_Class --> ModuleDef
    ModuleDef --> SerializedModule
    SerializedModule --> ObjectModel
```
**Sources:** [src/AsmResolver.DotNet/ModuleDefinition.cs:59-109](), [src/AsmResolver.PE.File/PEFile.cs:140-161](), [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:29-89]().

---

### The Building Pipeline
The process of turning an object model back into a binary file involves several "Buffers" that manage the translation from high-level objects to metadata rows and stream offsets.

**Title: Assembly Building Pipeline**
```mermaid
graph LR
    subgraph "Object Model"
        MD["ModuleDefinition"]
        TD["TypeDefinition"]
    end

    subgraph "Building Space"
        Builder["ManagedPEImageBuilder"]
        DirBuffer["DotNetDirectoryBuffer"]
        TokenMap["TokenMapping"]
        TableStream["MetadataTable"]
    end

    subgraph "Output"
        FinalPE["PEImage / PEFile"]
    end

    MD --> Builder
    Builder --> DirBuffer
    DirBuffer -- "Assigns Tokens" --> TokenMap
    DirBuffer -- "Adds Rows" --> TableStream
    TableStream --> FinalPE
```
**Sources:** [src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs:79-145](), [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs:141-161](), [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.MemberTree.cs:43-58]().

---

## Implementation Details

### Lazy Loading
AsmResolver uses lazy initialization for most collections and properties to minimize memory overhead when reading large assemblies.
*   **Serialized Members**: Classes prefixed with `Serialized` (e.g., `SerializedModuleDefinition` [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:20]()) implement lazy loading by storing a reference to the original `ModuleReaderContext` [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:97-100]().
*   **Lazy RID Lists**: Used to map relationships between tables (like Fields belonging to a Type) without loading all members upfront [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:79-88]().

### Token Mapping
During the build process, `TokenMapping` [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs:21]() is critical. It acts as a dictionary that maps high-level `IMetadataMember` instances to their newly assigned `MetadataToken` in the output binary [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.MemberTree.cs:29]().

### Coded Indices
In .NET metadata, some columns can point to multiple tables. These are "Coded Indices". AsmResolver handles the encoding/decoding of these indices via the `IndexEncoder` class [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:137-138]().

**Sources:** [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:20-89](), [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs:21-45](), [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.MemberTree.cs:28-32]().