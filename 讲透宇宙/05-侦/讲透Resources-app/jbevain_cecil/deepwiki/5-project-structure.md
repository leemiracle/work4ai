<!-- source: DeepWiki mcp.deepwiki.com · repo jbevain/cecil · page 5 Project Structure · fetched 2026-11-16 -->

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mono.Cecil.csproj](Mono.Cecil.csproj)
- [Mono.Cecil.nuspec](Mono.Cecil.nuspec)
- [Mono.Cecil.sln](Mono.Cecil.sln)
- [ProjectInfo.cs](ProjectInfo.cs)

</details>



This document explains how the Mono.Cecil project is organized, including its solution structure, project dependencies, build configuration, and distribution packaging. It covers the physical organization of the codebase and how the various components are built and packaged for distribution.

For information about NuGet package distribution and versioning details, see [Packages and Distribution](#5.1). For build system configuration and MSBuild project details, see [Build Configuration](#5.2).

## Solution Organization

The Mono.Cecil project is organized as a multi-project Visual Studio solution containing the core library, extension packages, symbol format support, and comprehensive test suites.

### Solution Structure

```mermaid
graph TB
    subgraph "Core Projects"
        Cecil["Mono.Cecil<br/>{16C3FA32-4775-497F-8794-DD5AF13CFE22}"]
        Rocks["Mono.Cecil.Rocks<br/>{70E05599-64EE-4C11-A2F8-EE4113309039}"]
    end
    
    subgraph "Symbol Format Support"
        Pdb["Mono.Cecil.Pdb<br/>{4D22D51C-4230-46AF-8657-4FD757D9C8BC}"]
        Mdb["Mono.Cecil.Mdb<br/>{5A5F84B1-DD1A-4134-932C-C3AF5BDAD391}"]
    end
    
    subgraph "Test Projects"
        CecilTests["Mono.Cecil.Tests<br/>{EA7ADB7D-9FC1-4B4C-BBE9-359DD5B2E345}"]
        RocksTests["Mono.Cecil.Rocks.Tests<br/>{EF768F7A-3C08-45EE-8A7E-BB5A81BADB7B}"]
        PdbTests["Mono.Cecil.Pdb.Tests<br/>{50FC1815-A653-48D0-95E2-DB48CB01F4E1}"]
        MdbTests["Mono.Cecil.Mdb.Tests<br/>{901E005D-CD64-4DC5-8CD0-4A49A7B0AF71}"]
    end
    
    Cecil --> Rocks
    Cecil --> Pdb
    Cecil --> Mdb
    Cecil --> CecilTests
    Rocks --> RocksTests
    Pdb --> PdbTests
    Mdb --> MdbTests
```

**Sources:** [Mono.Cecil.sln:1-67]()

### Project Dependencies

The solution follows a clear dependency hierarchy where all extension and symbol format projects depend on the core `Mono.Cecil` assembly:

| Project | Dependencies | Purpose |
|---------|-------------|---------|
| `Mono.Cecil` | None | Core assembly manipulation library |
| `Mono.Cecil.Rocks` | `Mono.Cecil` | Utility extensions and helper methods |
| `Mono.Cecil.Pdb` | `Mono.Cecil` | Windows PDB debug symbol support |
| `Mono.Cecil.Mdb` | `Mono.Cecil` | Mono MDB debug symbol support |

## Physical Directory Structure

The project follows a logical directory structure that mirrors the solution organization:

```mermaid
graph TD
    Root["/"] --> Cecil["Mono.Cecil.csproj<br/>Core library"]
    Root --> Rocks["rocks/<br/>Extensions"]
    Root --> Symbols["symbols/<br/>Debug formats"]
    Root --> Test["Test/<br/>Core tests"]
    Root --> ProjectInfo["ProjectInfo.cs<br/>Assembly metadata"]
    Root --> Nuspec["Mono.Cecil.nuspec<br/>Package definition"]
    
    Rocks --> RocksProj["Mono.Cecil.Rocks.csproj"]
    Rocks --> RocksTest["Test/Mono.Cecil.Rocks.Tests.csproj"]
    
    Symbols --> Pdb["pdb/Mono.Cecil.Pdb.csproj"]
    Symbols --> PdbTest["pdb/Test/Mono.Cecil.Pdb.Tests.csproj"]
    Symbols --> Mdb["mdb/Mono.Cecil.Mdb.csproj"]
    Symbols --> MdbTest["mdb/Test/Mono.Cecil.Mdb.Tests.csproj"]
    
    Test --> TestProj["Mono.Cecil.Tests.csproj"]
```

**Sources:** [Mono.Cecil.sln:1-67](), [Mono.Cecil.nuspec:21-41]()

## Core Project Configuration

The main `Mono.Cecil` project uses modern SDK-style project format with multi-targeting support for both .NET Framework 4.0 and .NET Standard 2.0.

### Source Organization

The core project includes source files from multiple namespace directories:

```mermaid
graph LR
    CecilProj["Mono.Cecil.csproj"] --> Includes["Source Includes"]
    
    Includes --> ProjectInfoCs["ProjectInfo.cs<br/>Assembly metadata"]
    Includes --> MonoCs["Mono/*.cs<br/>Shared utilities"]
    Includes --> CecilCs["Mono.Cecil/*.cs<br/>Core types"]
    Includes --> CilCs["Mono.Cecil.Cil/*.cs<br/>IL processing"]
    Includes --> MetadataCs["Mono.Cecil.Metadata/*.cs<br/>Metadata tables"]
    Includes --> PECs["Mono.Cecil.PE/*.cs<br/>PE file format"]
    Includes --> CollectionsCs["Mono.Collections.Generic/*.cs<br/>Collections"]
    Includes --> CryptoCs["Mono.Security.Cryptography/*.cs<br/>Cryptography"]
```

**Sources:** [Mono.Cecil.csproj:5-14]()

### Target Frameworks

The project targets multiple frameworks to provide broad compatibility:

| Framework | Purpose | Binary Location |
|-----------|---------|-----------------|
| `netstandard2.0` | Cross-platform .NET Standard support | `bin\Release\netstandard2.0\` |
| `net40` | Legacy .NET Framework support | `bin\Release\net40\` |

**Sources:** [Mono.Cecil.csproj:3](), [Mono.Cecil.nuspec:17-18]()

## Assembly Metadata and Versioning

Project-wide assembly metadata is centralized in the `ProjectInfo.cs` file, which is included by all projects in the solution:

```mermaid
graph TB
    ProjectInfo["ProjectInfo.cs"] --> Metadata["Assembly Metadata"]
    
    Metadata --> Product["AssemblyProduct: Consts.AssemblyName"]
    Metadata --> Copyright["AssemblyCopyright: © 2008 - 2018 Jb Evain"]
    Metadata --> Version["AssemblyVersion: 0.11.6.0"]
    Metadata --> FileVersion["AssemblyFileVersion: 0.11.6.0"]
    Metadata --> InfoVersion["AssemblyInformationalVersion: 0.11.6.0"]
    Metadata --> ComVisible["ComVisible: false"]
```

All projects in the solution reference this shared metadata file to ensure consistent versioning across all assemblies.

**Sources:** [ProjectInfo.cs:13-20]()

## Package Distribution Structure

The NuGet package bundles all core assemblies and their symbol format extensions into a single distribution package:

### Package Metadata

| Property | Value |
|----------|-------|
| Package ID | `Mono.Cecil` |
| Version | `0.11.6.0` |
| Author | Jb Evain |
| License | MIT |
| Target Frameworks | .NET Framework 4.0, .NET Standard 2.0 |

**Sources:** [Mono.Cecil.nuspec:4-19]()

### Assembly Distribution Layout

```mermaid
graph TB
    Package["Mono.Cecil NuGet Package"] --> Net40["lib/net40/"]
    Package --> NetStandard["lib/netstandard2.0/"]
    
    Net40 --> CecilNet40["Mono.Cecil.dll + .pdb"]
    Net40 --> RocksNet40["Mono.Cecil.Rocks.dll + .pdb"]
    Net40 --> PdbNet40["Mono.Cecil.Pdb.dll + .pdb"]
    Net40 --> MdbNet40["Mono.Cecil.Mdb.dll + .pdb"]
    
    NetStandard --> CecilStandard["Mono.Cecil.dll + .pdb"]
    NetStandard --> RocksStandard["Mono.Cecil.Rocks.dll + .pdb"]
    NetStandard --> PdbStandard["Mono.Cecil.Pdb.dll + .pdb"]
    NetStandard --> MdbStandard["Mono.Cecil.Mdb.dll + .pdb"]
```

The package includes both release binaries and debugging symbols (`.pdb` files) for all assemblies across both target frameworks, providing a complete development and debugging experience.

**Sources:** [Mono.Cecil.nuspec:21-41]()

---

