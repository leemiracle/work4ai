<!-- source: DeepWiki mcp.deepwiki.com · repo Washi1337/AsmResolver · page 1 Introduction to AsmResolver · fetched 2026-11-16 -->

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

