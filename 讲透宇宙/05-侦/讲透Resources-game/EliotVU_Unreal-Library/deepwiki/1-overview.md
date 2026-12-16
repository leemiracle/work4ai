<!-- source: DeepWiki mcp.deepwiki.com · repo EliotVU/Unreal-Library · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Benchmark/Eliot.UELib.Benchmark.csproj](Benchmark/Eliot.UELib.Benchmark.csproj)
- [CHANGELOG.md](CHANGELOG.md)
- [CLI/Eliot.UELib.CLI.csproj](CLI/Eliot.UELib.CLI.csproj)
- [README.md](README.md)
- [Test/Eliot.UELib.Test.csproj](Test/Eliot.UELib.Test.csproj)
- [src/Core/Classes/Props/UProperty.cs](src/Core/Classes/Props/UProperty.cs)
- [src/Core/Classes/UClass.cs](src/Core/Classes/UClass.cs)
- [src/Core/Classes/UFunction.cs](src/Core/Classes/UFunction.cs)
- [src/Core/Classes/UState.cs](src/Core/Classes/UState.cs)
- [src/Core/Classes/UStruct.cs](src/Core/Classes/UStruct.cs)
- [src/Eliot.UELib.csproj](src/Eliot.UELib.csproj)
- [src/GlobalSuppressions.cs](src/GlobalSuppressions.cs)
- [src/Properties/AssemblyInfo.cs](src/Properties/AssemblyInfo.cs)
- [src/UnrealBuild.cs](src/UnrealBuild.cs)
- [src/UnrealPackage.cs](src/UnrealPackage.cs)

</details>



## Purpose and Scope

UELib (Unreal Library) is a .NET library that provides an API to read, parse, deserialize, and decompile Unreal Engine game package files. It supports packages from Unreal Engine 1 through early Unreal Engine 4, spanning file formats including `.upk`, `.u`, `.udk`, `.uasset`, and related extensions.

The primary capability of UELib is **UnrealScript bytecode decompilation**: reconstructing human-readable UnrealScript source code from the compiled bytecode stored in package files. Additionally, the library deserializes and provides programmatic access to all package contents including textures, sounds, fonts, and metadata.

This overview introduces the library's architecture, capabilities, and basic usage patterns. For detailed information on specific subsystems, see:
- Package loading and initialization: [Package Loading System](#2.1)
- Object model and class hierarchy: [Object Model and Hierarchy](#2.2)
- Bytecode decompilation: [Decompilation System](#4)
- Game-specific support: [Game-Specific Support](#5)
- Supported games and versions: [Supported Games and Engine Versions](#1.2)

**Sources:** [README.md:1-70](), [src/Eliot.UELib.csproj:84]()

---

## Core Capabilities

### Package Operations

UELib provides three primary operations on Unreal package files:

| Operation | Description | Primary Classes |
|-----------|-------------|-----------------|
| **Deserialization** | Parse binary package data into structured objects | `UnrealPackage`, `UPackageStream`, `UObject` hierarchy |
| **Decompilation** | Reconstruct UnrealScript source from bytecode | `UByteCodeDecompiler`, `UClass.Decompile()`, token system |
| **Export** | Extract raw asset data (textures, sounds) | `UTexture`, `USound`, `SerializeExport()` |

### Supported Data Classes

The library deserializes and represents the following Unreal classes:

**Script Classes** (lines 11-12 in README.md):
- `UObject`, `UField`, `UConst`, `UEnum`, `UProperty`
- `UStruct`, `UFunction`, `UState`, `UClass`
- `UTextBuffer`, `UMetaData`, `UPackage`

**Asset Classes** (lines 16-21 in README.md):
- `UFont`, `UMultiFont`
- `USound`, `UMusic`
- `UTexture`, `UTexture2D`, `UTexture3D`, `UTextureCube`, `UTextureFlipBook`, `UTextureMovie`
- `UPalette`, `UPrimitive`, `UPolys`, `UComponent`

### Engine Support

UELib supports packages from the following engine generations:

- **Unreal Engine 1** (versions 61-436): Unreal, Unreal Tournament, Deus Ex, Rune
- **Unreal Engine 2** (versions 100-159): Splinter Cell series, Rainbow Six, UT2003/2004, Republic Commando
- **Unreal Engine 2.5** (versions 128-159): America's Army, Tribes: Vengeance, BioShock, Swat4
- **Unreal Engine 3** (versions 369-893): Gears of War, Mass Effect, Borderlands, Batman: Arkham series, UDK
- **Unreal Engine 4** (early versions): Basic `.uasset` support

Over 100 specific game builds are auto-detected and supported with game-specific customizations.

**Sources:** [README.md:70-277](), [src/Eliot.UELib.csproj:3](), [src/UnrealPackage.cs:177-916]()

---

## Entry Points and Basic Usage

### Installation

UELib is distributed via NuGet:

```
Install-Package Eliot.UELib
```

**Sources:** [README.md:22-26](), [src/Eliot.UELib.csproj:80]()

### API Entry Point

The primary entry point is `UnrealLoader.LoadPackage()`, which handles package loading, version detection, and initialization:

```csharp
using UELib;

// Load package with automatic build detection
var package = UnrealLoader.LoadPackage(@"C:\Path\Package.upk", System.IO.FileAccess.Read);

// Initialize objects (deserialize export table entries)
package.InitializePackage();

// Access deserialized objects
foreach (var obj in package.Objects)
{
    Console.WriteLine($"Name: {obj.Name}, Class: {obj.Class?.Name}");
}
```

**Sources:** [README.md:34-66]()

### Package Loading Pipeline

```mermaid
flowchart LR
    File["Package File<br/>(.upk, .u, .uasset)"]
    Load["UnrealLoader.LoadPackage()"]
    Stream["UPackageStream"]
    Summary["PackageFileSummary"]
    Build["GameBuild Detection"]
    Branch["EngineBranch Setup"]
    Init["InitializePackage()"]
    Objects["UObject Instances"]
    
    File --> Load
    Load --> Stream
    Stream --> Summary
    Summary --> Build
    Build --> Branch
    Branch --> Init
    Init --> Objects
```

**Diagram: Package Loading Flow** - Shows the sequence from file to initialized objects.

**Sources:** [src/UnrealPackage.cs:1-100](), [README.md:37-45]()

### Decompilation Example

For classes with bytecode (UClass, UFunction, UStruct), decompile to UnrealScript:

```csharp
// Find a class object
var myClass = package.Objects.FirstOrDefault(o => o is UClass && o.Name == "MyClass") as UClass;

if (myClass != null)
{
    // Decompile to UnrealScript source
    string unrealScript = myClass.Decompile();
    Console.WriteLine(unrealScript);
}
```

**Sources:** [README.md:9-10](), Diagram 3 analysis

---

## System Architecture

### High-Level Component Organization

```mermaid
graph TB
    subgraph "Public API"
        UnrealLoader["UnrealLoader<br/>LoadPackage()"]
        UnrealPackage["UnrealPackage<br/>Central coordinator"]
    end
    
    subgraph "Deserialization Layer"
        Stream["UPackageStream<br/>Binary I/O"]
        Summary["PackageFileSummary<br/>Header metadata"]
        Tables["Table Items<br/>UNameTableItem<br/>UImportTableItem<br/>UExportTableItem"]
        UObject["UObject Hierarchy<br/>Base representation"]
        Properties["Property System<br/>UDefaultProperty"]
    end
    
    subgraph "Game Adaptation"
        GameBuild["GameBuild System<br/>~100 game identifiers<br/>Version detection"]
        EngineBranch["EngineBranch<br/>Game-specific behavior<br/>DefaultEngineBranch<br/>EngineBranchWillow<br/>etc."]
        Flags["UnrealFlags<br/>Version-agnostic flags<br/>ObjectFlags<br/>PropertyFlags<br/>FunctionFlags"]
    end
    
    subgraph "Decompilation Layer"
        ByteCode["UByteCodeDecompiler<br/>Token stream processor"]
        TokenFactory["TokenFactory<br/>Opcode to Token mapping"]
        Decompilers["Decompilers<br/>UClass.Decompile()<br/>UFunction.Decompile()<br/>UProperty.Decompile()"]
        NestManager["NestManager<br/>Control flow reconstruction"]
    end
    
    UnrealLoader --> UnrealPackage
    UnrealPackage --> Stream
    UnrealPackage --> GameBuild
    Stream --> Summary
    Stream --> Tables
    Tables --> UObject
    UObject --> Properties
    
    GameBuild --> EngineBranch
    EngineBranch --> Flags
    EngineBranch --> TokenFactory
    
    UObject --> ByteCode
    ByteCode --> TokenFactory
    ByteCode --> NestManager
    UObject --> Decompilers
    Decompilers --> ByteCode
```

**Diagram: UELib Architecture** - Shows the three-layer architecture with core classes and their relationships.

The architecture is organized into three primary layers:

1. **Deserialization Layer**: Reads binary package data and constructs in-memory object representations
2. **Game Adaptation Layer**: Handles version detection and game-specific variations through the `GameBuild` and `EngineBranch` systems
3. **Decompilation Layer**: Converts bytecode and object structures back to human-readable UnrealScript

**Sources:** [src/UnrealPackage.cs:86-105](), Diagram 1 analysis

---

## Package Data Model

### Package Structure

```mermaid
graph TB
    Package["UnrealPackage<br/>Root container"]
    Summary["PackageFileSummary<br/>Version: uint<br/>LicenseeVersion: uint<br/>NameCount, ExportCount, ImportCount"]
    
    subgraph "Lookup Tables"
        NameTable["Name Table<br/>UNameTableItem[]<br/>String pool"]
        ImportTable["Import Table<br/>UImportTableItem[]<br/>External references"]
        ExportTable["Export Table<br/>UExportTableItem[]<br/>Package-defined objects"]
    end
    
    subgraph "Object Instances"
        UObject["UObject<br/>Base class"]
        UField["UField<br/>Named members"]
        UStruct["UStruct<br/>Container + bytecode"]
        UClass["UClass<br/>Type definitions"]
        UFunction["UFunction<br/>Callable methods"]
        UProperty["UProperty<br/>Variables"]
        Assets["Asset Types<br/>UTexture2D<br/>USound<br/>UFont"]
    end
    
    Package --> Summary
    Package --> NameTable
    Package --> ImportTable
    Package --> ExportTable
    
    ExportTable --> UObject
    UObject --> UField
    UField --> UStruct
    UField --> UProperty
    UStruct --> UClass
    UStruct --> UFunction
    UObject --> Assets
    
    NameTable -.resolves.-> UObject
    ImportTable -.resolves.-> UObject
```

**Diagram: Package Object Model** - Shows the container structure and object hierarchy.

**Sources:** [src/UnrealPackage.cs:86-105](), [src/Core/Classes/UClass.cs:1-14](), [src/Core/Classes/Props/UProperty.cs:1-14](), [src/Core/Classes/UStruct.cs:1-73]()

### Key Structures

**UnrealPackage** ([src/UnrealPackage.cs:86-105]()):
- Central coordinator for all package operations
- Maintains `Stream` (UPackageStream), `Summary` (PackageFileSummary), and object tables
- Exposes `Objects` collection for iteration
- Associated `GameBuild` for version-specific behavior

**UObject** ([src/Core/Classes/UObject.cs]()):
- Base class for all deserialized objects
- Properties: `Name`, `Class`, `Outer`, `ObjectFlags`
- Methods: `Load()` for deserialization, `GetReferencePath()` for fully qualified name
- Identified by index in export/import tables (positive = export, negative = import)

**UStruct** ([src/Core/Classes/UStruct.cs:17-73]()):
- Extends `UField`, represents structures containing fields and executable code
- Contains `Children` field chain (constants, enums, properties, functions)
- Has `ByteCodeManager` (UByteCodeDecompiler) for bytecode-containing objects
- `ScriptOffset` and `ScriptSize` identify bytecode location in package

**UClass** ([src/Core/Classes/UClass.cs:13-133]()):
- Extends `UState`, represents UnrealScript class definitions
- Contains `ClassFlags`, `Within`, `ConfigName`
- Has child collections: properties, functions, states, enums, constants
- `Decompile()` reconstructs full class source code

**Sources:** [src/UnrealPackage.cs:86-105](), [src/Core/Classes/UStruct.cs:17-73](), [src/Core/Classes/UClass.cs:13-133]()

---

## Game-Specific Support System

UELib handles variations across 100+ games through a multi-dimensional versioning system:

```mermaid
graph LR
    Summary["PackageFileSummary<br/>Version: 832<br/>LicenseeVersion: 46"]
    
    Detection["Build Detection<br/>BuildAttribute matching"]
    
    BuildName["BuildName Enum<br/>Borderlands2"]
    
    BuildGen["BuildGeneration<br/>GB (Gearbox)"]
    
    Branch["EngineBranch<br/>EngineBranchWillow"]
    
    subgraph "Branch Configures"
        Flags["Flag Mappings<br/>ObjectFlags<br/>PropertyFlags<br/>FunctionFlags"]
        Tokens["Token Map<br/>Opcode → Token types"]
        Classes["Custom Classes<br/>ByteAttributeProperty<br/>etc."]
    end
    
    Summary --> Detection
    Detection --> BuildName
    BuildName --> BuildGen
    BuildName --> Branch
    Branch --> Flags
    Branch --> Tokens
    Branch --> Classes
```

**Diagram: Game Build Customization** - Shows how package versions map to game-specific behaviors.

The `GameBuild` system ([src/UnrealPackage.cs:108-916]()) identifies games using `BuildAttribute` annotations that match version number ranges. Each identified build is assigned to an `EngineBranch` subclass that configures:

- **Flag mappings**: Game-specific bit positions for ObjectFlags, PropertyFlags, etc. (normalized through `UnrealFlags<T>`)
- **Token maps**: Bytecode opcode to token type mappings, including custom game-specific tokens
- **Custom classes**: Game-specific property types and serialization logic

For example, Borderlands 2 uses `EngineBranchWillow` which includes `AttributeDefinitionProperty`, `AttributeInitializerProperty`, and other Willow engine extensions.

**Sources:** [src/UnrealPackage.cs:108-916](), [src/Branch/EngineBranch.cs](), Diagram 4 analysis

---

## Distribution and Testing

### NuGet Package

UELib is published to NuGet as `Eliot.UELib`. The package includes:
- Multi-targeted for .NET Framework 4.8, .NET Standard 2.0/2.1, .NET 8.0, .NET 9.0
- Strong-named assembly with symbol package (.snupkg)
- XML documentation file for IntelliSense
- MIT licensed

**Sources:** [src/Eliot.UELib.csproj:1-102](), [README.md:1-3]()

### Alternative Entry Points

Beyond programmatic API usage, UELib provides:

**CLI Application** ([CLI/Eliot.UELib.CLI.csproj:1-27]()):
- Command-line interface for batch operations
- Decompilation of packages to `.uc` files

**Test Suite** ([Test/Eliot.UELib.Test.csproj:1-70]()):
- MSTest-based unit tests against synthetic packages (`TestUC1.u`, `TestUC2.u`, `TestUC3.u`)
- Game-specific test suites validating branch behavior
- Tests for Borderlands, Batman, UDK, and 40+ game builds

**Benchmark Suite** ([Benchmark/Eliot.UELib.Benchmark.csproj:1-22]()):
- BenchmarkDotNet integration for performance monitoring
- Stream read/write benchmarks
- Package load benchmarks

**Sources:** [Test/Eliot.UELib.Test.csproj:1-70](), [Benchmark/Eliot.UELib.Benchmark.csproj:1-22](), [CLI/Eliot.UELib.CLI.csproj:1-27](), Diagram 5 analysis

---

## Next Steps

This overview provides the foundational context for UELib. To continue:

- For step-by-step usage examples: [Getting Started](#1.1)
- For detailed list of supported games: [Supported Games and Engine Versions](#1.2)
- For understanding the architecture in depth: [Core Architecture](#2)
- For working with specific subsystems:
  - Package loading: [Package Loading System](#2.1)
  - Objects and hierarchy: [Object Model and Hierarchy](#2.2)
  - Bytecode: [Bytecode Deserialization](#3.4) and [Bytecode Token System](#4.4)
  - Game support: [Game-Specific Support](#5)

**Sources:** [README.md:1-307](), Table of contents JSON

---

